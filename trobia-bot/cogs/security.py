"""Seguridad del servidor: anti-raid, anti-spam y registro de moderación (/seguridad).

Las entradas se detectan de dos formas: con el mensaje de sistema de "nuevo miembro" (no necesita
intents privilegiados, requiere que el canal de sistema tenga activados los mensajes de bienvenida)
y con `on_member_join` si el bot arranca con ENABLE_MEMBERS_INTENT=1. Se deduplican entre sí.
"""
import asyncio
import time
from collections import defaultdict, deque
from datetime import timedelta
from types import SimpleNamespace
from typing import Optional

import discord
from discord import app_commands
from discord.ext import commands, tasks

import config
from utils import error_embed, ok_embed

DEFAULTS = {
    "sec_antiraid": "1",        # detección de oleadas de entradas
    "sec_raid_joins": "5",      # entradas...
    "sec_raid_window": "15",    # ...en estos segundos = raid
    "sec_raid_action": "timeout",  # aviso | timeout | kick
    "sec_raid_minutes": "10",   # duración del modo raid (se alarga mientras sigan entrando)
    "sec_lockdown": "1",        # subir el nivel de verificación del servidor durante el raid
    "sec_young_days": "0",      # avisar de cuentas más nuevas que X días (0 = no)
    "sec_automod": "1",         # anti-spam y menciones masivas
    "sec_spam_msgs": "6",
    "sec_spam_secs": "5",
    "sec_mentions": "6",
    "sec_log_channel": "0",
    "sec_raid_until": "0",      # estado persistente del modo raid
    "sec_prev_verification": "",
}
RAID_TIMEOUT_MIN = 60
SPAM_TIMEOUT_MIN = 5
MENTION_TIMEOUT_MIN = 10
ACTIONS = {"aviso": "Solo avisar", "timeout": "Aislar 1 h (timeout)", "kick": "Expulsar"}


class JoinTracker:
    """Ventana deslizante de entradas."""

    def __init__(self):
        self.items: deque = deque()   # (timestamp, user_id)

    def add(self, uid: int, now: float, window: int) -> list[int]:
        self.items.append((now, uid))
        self.trim(now, window)
        seen = []
        for _, u in self.items:
            if u not in seen:
                seen.append(u)
        return seen

    def trim(self, now: float, window: int):
        while self.items and now - self.items[0][0] > window:
            self.items.popleft()


def is_staff(member) -> bool:
    perms = getattr(member, "guild_permissions", None)
    if perms is None:
        return False
    return bool(perms.administrator or perms.manage_guild or perms.moderate_members
                or getattr(getattr(member, "guild", None), "owner_id", None) == member.id)


class Security(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.db = bot.db
        self.joins = JoinTracker()
        self.recent_members: dict[int, discord.Member] = {}
        self._seen_join: dict[int, float] = {}
        self.bursts: dict[int, deque] = defaultdict(deque)
        self.raid_victims: list[int] = []
        self.raid_started_at = 0.0
        self.raid_joined = 0
        self.tick.start()

    def cog_unload(self):
        self.tick.cancel()

    # ------------------------------------------------------------ ajustes
    def cfg(self) -> SimpleNamespace:
        g = lambda k: self.db.get_setting(k, DEFAULTS[k])  # noqa: E731
        return SimpleNamespace(
            antiraid=g("sec_antiraid") == "1", joins=int(g("sec_raid_joins")), window=int(g("sec_raid_window")),
            action=g("sec_raid_action"), minutes=int(g("sec_raid_minutes")), lockdown=g("sec_lockdown") == "1",
            young_days=int(g("sec_young_days")), automod=g("sec_automod") == "1",
            spam_msgs=int(g("sec_spam_msgs")), spam_secs=int(g("sec_spam_secs")), mentions=int(g("sec_mentions")),
        )

    @property
    def raid_until(self) -> float:
        return float(self.db.get_setting("sec_raid_until", "0") or 0)

    @property
    def raid_active(self) -> bool:
        return self.raid_until > time.time()

    def guild(self) -> Optional[discord.Guild]:
        return self.bot.get_guild(config.GUILD_ID)

    def log_channel_id(self) -> int:
        return (int(self.db.get_setting("sec_log_channel", "0") or 0) or config.MOD_LOG_CHANNEL_ID
                or config.ERROR_LOG_CHANNEL_ID or int(self.db.get_setting("log_channel", "0") or 0))

    async def log(self, embed: discord.Embed, ping: bool = False):
        ch_id = self.log_channel_id()
        if not ch_id:
            print(f"🛡️ {embed.title}: {embed.description}")
            return
        try:
            ch = self.bot.get_channel(ch_id) or await self.bot.fetch_channel(ch_id)
            await ch.send(content="@here" if ping else None, embed=embed,
                          allowed_mentions=discord.AllowedMentions(everyone=ping))
        except discord.HTTPException as e:
            print(f"⚠️ No pude escribir en el canal de seguridad: {e}")

    # ------------------------------------------------------------ castigos
    async def punish(self, member: discord.Member, action: str, minutes: int, reason: str) -> str:
        """Aplica la acción. Devuelve una descripción corta del resultado."""
        try:
            if action == "kick":
                await member.kick(reason=reason)
                return "expulsado"
            if action == "timeout":
                await member.timeout(timedelta(minutes=minutes), reason=reason)
                return f"aislado {minutes} min"
            return "avisado"
        except discord.Forbidden:
            return "sin permisos (¿rol más alto?)"
        except discord.HTTPException as e:
            return f"error: {e}"

    # --------------------------------------------------------------- raid
    async def on_join(self, member: discord.Member, source: str):
        if member.bot or member.guild.id != config.GUILD_ID:
            return
        now = time.time()
        if now - self._seen_join.get(member.id, 0) < 60:
            return
        self._seen_join[member.id] = now
        if len(self._seen_join) > 500:
            self._seen_join = {u: t for u, t in self._seen_join.items() if now - t < 60}
        cfg = self.cfg()
        if not cfg.antiraid:
            return
        recent = self.joins.add(member.id, now, cfg.window)
        self.recent_members[member.id] = member
        age_days = (discord.utils.utcnow() - member.created_at).days

        if self.raid_active:
            self.db.set_setting("sec_raid_until", now + cfg.minutes * 60)   # sigue entrando gente: se alarga
            self.raid_joined += 1
            res = await self.punish(member, cfg.action, RAID_TIMEOUT_MIN, "Anti-raid: entrada durante un raid")
            if cfg.action != "aviso":
                self.raid_victims.append(member.id)
            await self.log(discord.Embed(
                title="🛡️ Entrada durante el raid",
                description=f"{member.mention} (`{member.id}`) · cuenta de {age_days} días · **{res}**",
                color=config.COLOR_ERROR))
            return

        if len(recent) >= cfg.joins:
            await self.start_raid(member.guild, recent, cfg)
            return
        if cfg.young_days and age_days < cfg.young_days:
            await self.log(discord.Embed(
                title="🆕 Cuenta muy nueva",
                description=f"{member.mention} (`{member.id}`) se unió con una cuenta de **{age_days}** días "
                            f"(límite de aviso: {cfg.young_days}).",
                color=0xF1C40F))

    async def start_raid(self, guild: discord.Guild, recent_ids: list[int], cfg):
        now = time.time()
        self.db.set_setting("sec_raid_until", now + cfg.minutes * 60)
        self.raid_started_at = now
        self.raid_joined = len(recent_ids)
        self.raid_victims = []
        lock_note = ""
        if cfg.lockdown and guild.verification_level < discord.VerificationLevel.high:
            self.db.set_setting("sec_prev_verification", guild.verification_level.value)
            try:
                await guild.edit(verification_level=discord.VerificationLevel.high, reason="Anti-raid: bloqueo temporal")
                lock_note = "\n🔒 Verificación del servidor subida a **Alta** hasta que termine el raid."
            except discord.HTTPException:
                self.db.set_setting("sec_prev_verification", "")
                lock_note = "\n⚠️ No pude subir la verificación (falta *Gestionar servidor*)."
        results = []
        for uid in recent_ids:
            m = self.recent_members.get(uid)
            if m is None:
                continue
            res = await self.punish(m, cfg.action, RAID_TIMEOUT_MIN, "Anti-raid: oleada de entradas")
            if cfg.action != "aviso":
                self.raid_victims.append(uid)
            results.append(f"{m.mention} · {res}")
        await self.log(discord.Embed(
            title="🚨 RAID DETECTADO",
            description=(
                f"**{len(recent_ids)}** cuentas han entrado en menos de **{cfg.window} s**.\n"
                f"Acción: **{ACTIONS.get(cfg.action, cfg.action)}** · modo raid durante **{cfg.minutes} min**."
                f"{lock_note}\n\n" + "\n".join(results[:15]) +
                "\n\n-# Falsos positivos: `/seguridad liberar` · terminar antes: `/seguridad terminar_raid`"
            ),
            color=config.COLOR_ERROR), ping=True)

    async def end_raid(self, reason: str = "Fin del modo raid"):
        self.db.set_setting("sec_raid_until", 0)
        note = ""
        prev = self.db.get_setting("sec_prev_verification", "")
        if prev != "":
            guild = self.guild()
            if guild:
                try:
                    await guild.edit(verification_level=discord.VerificationLevel(int(prev)), reason="Anti-raid: fin del bloqueo")
                    note = "\n🔓 Verificación del servidor restaurada."
                except (discord.HTTPException, ValueError):
                    note = "\n⚠️ No pude restaurar la verificación; revísala en Ajustes del servidor."
            self.db.set_setting("sec_prev_verification", "")
        await self.log(discord.Embed(
            title="✅ Modo raid terminado",
            description=f"{reason}. Cuentas que entraron durante el raid: **{self.raid_joined}**."
                        f"{note}\n-# Si alguien legítimo quedó aislado: `/seguridad liberar_todos`.",
            color=config.COLOR_OK))

    @tasks.loop(seconds=30)
    async def tick(self):
        if self.db.get_setting("sec_raid_until", "0") not in ("0", "0.0") and not self.raid_active:
            await self.end_raid("El tiempo de raid ha expirado")

    @tick.before_loop
    async def _before_tick(self):
        await self.bot.wait_until_ready()

    # ----------------------------------------------------------- listeners
    @commands.Cog.listener()
    async def on_member_join(self, member: discord.Member):
        await self.on_join(member, "evento")

    @commands.Cog.listener()
    async def on_message(self, message: discord.Message):
        if not message.guild or message.guild.id != config.GUILD_ID:
            return
        if message.type == discord.MessageType.new_member:
            if isinstance(message.author, discord.Member):
                await self.on_join(message.author, "sistema")
            return
        if message.author.bot or not isinstance(message.author, discord.Member):
            return
        cfg = self.cfg()
        if not cfg.automod or is_staff(message.author):
            return
        member = message.author
        now = time.time()

        mentions = len(message.mentions) + len(message.role_mentions) + (5 if message.mention_everyone else 0)
        if mentions >= cfg.mentions:
            await self._delete(message)
            res = await self.punish(member, "timeout", MENTION_TIMEOUT_MIN, "Anti-spam: menciones masivas")
            await self.log(discord.Embed(
                title="📢 Menciones masivas",
                description=f"{member.mention} mencionó a **{mentions}** a la vez en {message.channel.mention} · **{res}**",
                color=0xF1C40F))
            return

        dq = self.bursts[member.id]
        dq.append((now, message))
        while dq and now - dq[0][0] > cfg.spam_secs:
            dq.popleft()
        if len(dq) >= cfg.spam_msgs:
            msgs = [m for _, m in dq]
            dq.clear()
            await asyncio.gather(*(self._delete(m) for m in msgs))
            res = await self.punish(member, "timeout", SPAM_TIMEOUT_MIN, "Anti-spam: mensajes en ráfaga")
            try:
                await message.channel.send(f"⚠️ {member.mention} ha sido aislado por spam.", delete_after=10)
            except discord.HTTPException:
                pass
            await self.log(discord.Embed(
                title="🛑 Spam detectado",
                description=f"{member.mention} envió **{len(msgs)}** mensajes en menos de {cfg.spam_secs} s "
                            f"en {message.channel.mention} · **{res}** · mensajes borrados.",
                color=0xF1C40F))

    @staticmethod
    async def _delete(message: discord.Message):
        try:
            await message.delete()
        except discord.HTTPException:
            pass

    # ------------------------------------------------------------ comandos
    seguridad = app_commands.Group(
        name="seguridad", description="Anti-raid, anti-spam y registro de moderación",
        default_permissions=discord.Permissions(administrator=True), guild_only=True,
    )

    async def _staff_only(self, interaction: discord.Interaction) -> bool:
        if is_staff(interaction.user):
            return True
        await interaction.response.send_message(embed=error_embed("Solo el staff puede usar esto."), ephemeral=True)
        return False

    @seguridad.command(name="estado", description="Muestra la configuración y el estado de la seguridad 🛡️")
    async def estado(self, interaction: discord.Interaction):
        if not await self._staff_only(interaction):
            return
        c = self.cfg()
        on = lambda b: "🟢 activado" if b else "⚫ desactivado"  # noqa: E731
        log_id = self.log_channel_id()
        raid = (f"🔴 **MODO RAID** hasta <t:{int(self.raid_until)}:R>" if self.raid_active else "🟢 Normal")
        e = discord.Embed(title="🛡️ Seguridad del servidor", color=config.COLOR_ERROR if self.raid_active else config.COLOR_MAIN)
        e.add_field(name="Estado", value=raid, inline=False)
        e.add_field(name="Anti-raid", value=f"{on(c.antiraid)}\n{c.joins} entradas en {c.window} s\n"
                    f"Acción: {ACTIONS.get(c.action, c.action)}\nDuración: {c.minutes} min\n"
                    f"Bloqueo de verificación: {on(c.lockdown)}", inline=True)
        e.add_field(name="Anti-spam", value=f"{on(c.automod)}\n{c.spam_msgs} mensajes en {c.spam_secs} s\n"
                    f"Menciones masivas: ≥ {c.mentions}", inline=True)
        e.add_field(name="Cuentas nuevas", value=f"Aviso si < {c.young_days} días" if c.young_days else "Sin aviso", inline=True)
        e.add_field(name="Canal de registro", value=f"<#{log_id}>" if log_id else "⚠️ sin configurar (`/seguridad canal_logs`)", inline=True)
        members_on = bool(self.bot.intents.members)
        e.add_field(name="Detección de entradas",
                    value=("Evento de miembros ✅ + mensaje de sistema" if members_on else
                           "Mensaje de sistema de Discord (activa los mensajes de bienvenida del canal de sistema).\n"
                           "-# Más fiable: activa *Server Members Intent* en el portal y pon `ENABLE_MEMBERS_INTENT=1`."),
                    inline=False)
        await interaction.response.send_message(embed=e, ephemeral=True)

    @seguridad.command(name="configurar", description="Cambia la configuración de seguridad (solo lo que indiques)")
    @app_commands.describe(
        antiraid="Activar o desactivar el anti-raid", entradas="Entradas que disparan el raid (2-50)",
        segundos="Ventana de tiempo en segundos (5-120)", accion="Qué hacer con los que entran durante el raid",
        minutos="Duración del modo raid (1-120)", bloqueo="Subir la verificación del servidor durante el raid",
        cuentas_nuevas_dias="Avisar de cuentas con menos de X días (0 = no)", antispam="Activar anti-spam y menciones masivas",
        spam_mensajes="Mensajes en ráfaga para contar como spam (3-20)", spam_segundos="Ventana del spam (2-30)",
        menciones="Menciones en un mensaje para considerarlo masivo (3-30)",
    )
    @app_commands.choices(accion=[app_commands.Choice(name=v, value=k) for k, v in ACTIONS.items()])
    async def configurar(
        self, interaction: discord.Interaction,
        antiraid: Optional[bool] = None, entradas: Optional[app_commands.Range[int, 2, 50]] = None,
        segundos: Optional[app_commands.Range[int, 5, 120]] = None, accion: Optional[app_commands.Choice[str]] = None,
        minutos: Optional[app_commands.Range[int, 1, 120]] = None, bloqueo: Optional[bool] = None,
        cuentas_nuevas_dias: Optional[app_commands.Range[int, 0, 90]] = None, antispam: Optional[bool] = None,
        spam_mensajes: Optional[app_commands.Range[int, 3, 20]] = None,
        spam_segundos: Optional[app_commands.Range[int, 2, 30]] = None,
        menciones: Optional[app_commands.Range[int, 3, 30]] = None,
    ):
        if not await self._staff_only(interaction):
            return
        updates = {
            "sec_antiraid": None if antiraid is None else int(antiraid), "sec_raid_joins": entradas,
            "sec_raid_window": segundos, "sec_raid_action": accion.value if accion else None,
            "sec_raid_minutes": minutos, "sec_lockdown": None if bloqueo is None else int(bloqueo),
            "sec_young_days": cuentas_nuevas_dias, "sec_automod": None if antispam is None else int(antispam),
            "sec_spam_msgs": spam_mensajes, "sec_spam_secs": spam_segundos, "sec_mentions": menciones,
        }
        changed = {k: v for k, v in updates.items() if v is not None}
        if not changed:
            await interaction.response.send_message(
                embed=error_embed("No indicaste nada que cambiar. Mira `/seguridad estado`."), ephemeral=True)
            return
        for k, v in changed.items():
            self.db.set_setting(k, v)
        await interaction.response.send_message(
            embed=ok_embed(f"Guardado ({len(changed)} ajuste{'s' if len(changed) != 1 else ''}). Revisa `/seguridad estado`."),
            ephemeral=True)

    @seguridad.command(name="canal_logs", description="Elige el canal privado donde se avisa de raids y sanciones")
    async def canal_logs(self, interaction: discord.Interaction, canal: discord.TextChannel):
        if not await self._staff_only(interaction):
            return
        self.db.set_setting("sec_log_channel", canal.id)
        await interaction.response.send_message(embed=ok_embed(f"Los avisos de seguridad irán a {canal.mention}."), ephemeral=True)

    @seguridad.command(name="probar", description="Envía un aviso de prueba al canal de registro")
    async def probar(self, interaction: discord.Interaction):
        if not await self._staff_only(interaction):
            return
        await self.log(discord.Embed(title="🧪 Prueba de seguridad",
                                     description=f"Aviso de prueba pedido por {interaction.user.mention}. Si ves esto, funciona.",
                                     color=config.COLOR_INFO))
        await interaction.response.send_message(embed=ok_embed("Aviso de prueba enviado."), ephemeral=True)

    @seguridad.command(name="terminar_raid", description="Termina el modo raid ahora y restaura la verificación")
    async def terminar_raid(self, interaction: discord.Interaction):
        if not await self._staff_only(interaction):
            return
        if not self.raid_active and self.db.get_setting("sec_prev_verification", "") == "":
            await interaction.response.send_message(embed=error_embed("No hay ningún raid activo."), ephemeral=True)
            return
        await interaction.response.defer(ephemeral=True)
        await self.end_raid(f"Terminado a mano por {interaction.user.display_name}")
        await interaction.followup.send(embed=ok_embed("Modo raid terminado."), ephemeral=True)

    @seguridad.command(name="liberar", description="Quita el aislamiento (timeout) a una persona")
    async def liberar(self, interaction: discord.Interaction, usuario: discord.Member):
        if not await self._staff_only(interaction):
            return
        try:
            await usuario.timeout(None, reason=f"Liberado por {interaction.user}")
        except discord.HTTPException as e:
            await interaction.response.send_message(embed=error_embed(f"No pude liberar a {usuario.mention}: {e}"), ephemeral=True)
            return
        await interaction.response.send_message(embed=ok_embed(f"{usuario.mention} ya puede hablar."), ephemeral=True)

    @seguridad.command(name="liberar_todos", description="Quita el aislamiento a todos los que el anti-raid sancionó")
    async def liberar_todos(self, interaction: discord.Interaction):
        if not await self._staff_only(interaction):
            return
        await interaction.response.defer(ephemeral=True)
        ok = 0
        for uid in list(self.raid_victims):
            m = self.recent_members.get(uid)
            if m is None:
                continue
            try:
                await m.timeout(None, reason=f"Liberado por {interaction.user}")
                ok += 1
            except discord.HTTPException:
                pass
        self.raid_victims.clear()
        await interaction.followup.send(embed=ok_embed(f"Liberados **{ok}** miembros."), ephemeral=True)


async def setup(bot):
    await bot.add_cog(Security(bot))
