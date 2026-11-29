"""Eventos con tarjeta y confirmación de asistencia, y anuncios con tarjeta (/evento, /eventos, /anuncio)."""
import asyncio
import re
import time
from datetime import datetime, timedelta
from typing import Optional

import discord
from discord import app_commands
from discord.ext import commands, tasks

import config
from cards import ANNOUNCE_KINDS, render_announcement_card, render_event_card
from cogs.security import is_staff
from data.quests import TZ
from utils import error_embed, ok_embed

REMIND_BEFORE = 3600        # aviso 1 hora antes
LIVE_DURATION = 3 * 3600    # el evento se cierra 3 h después de empezar
LATE_LIMIT = 2 * 3600       # si el bot estuvo caído y el evento ya pasó hace más de esto, no se anuncia
STATUS = {
    "yes":   ("Asistiré", "✅", discord.ButtonStyle.success),
    "maybe": ("Quizá", "❓", discord.ButtonStyle.secondary),
    "no":    ("No puedo", "✖️", discord.ButtonStyle.danger),
}
EVENT_ACCENT = (150, 110, 255)


# ----------------------------------------------------------------- fechas
def parse_when(text: str, now: Optional[datetime] = None) -> Optional[datetime]:
    """Acepta 'hoy 21:30', 'mañana 21:30', '24/12 21:30', '24/12/2026 21:30' o solo '21:30'. Hora de Madrid."""
    now = now or datetime.now(TZ)
    t = text.strip().lower().replace("mañana", "manana")
    m = re.search(r"(\d{1,2})[:.h](\d{2})\s*$", t)
    if not m:
        return None
    hh, mm = int(m.group(1)), int(m.group(2))
    if not (0 <= hh < 24 and 0 <= mm < 60):
        return None
    rest = t[:m.start()].strip()
    try:
        if rest in ("", "hoy"):
            day = now.date()
            dt = datetime(day.year, day.month, day.day, hh, mm, tzinfo=TZ)
            if rest == "" and dt <= now:
                dt += timedelta(days=1)
        elif rest == "manana":
            day = now.date() + timedelta(days=1)
            dt = datetime(day.year, day.month, day.day, hh, mm, tzinfo=TZ)
        else:
            d = re.fullmatch(r"(\d{1,2})[/\-.](\d{1,2})(?:[/\-.](\d{2,4}))?", rest)
            if not d:
                return None
            dd, mo = int(d.group(1)), int(d.group(2))
            if d.group(3):
                yy = int(d.group(3))
                yy += 2000 if yy < 100 else 0
                dt = datetime(yy, mo, dd, hh, mm, tzinfo=TZ)
            else:
                dt = datetime(now.year, mo, dd, hh, mm, tzinfo=TZ)
                if dt <= now:
                    dt = datetime(now.year + 1, mo, dd, hh, mm, tzinfo=TZ)
    except ValueError:
        return None
    return dt


# --------------------------------------------------------- botones de asistencia
class RSVPButton(discord.ui.DynamicItem[discord.ui.Button], template=r"evt:(?P<id>\d+):(?P<st>yes|maybe|no)"):
    def __init__(self, event_id: int, status: str):
        label, emoji, style = STATUS[status]
        super().__init__(discord.ui.Button(label=label, emoji=emoji, style=style, custom_id=f"evt:{event_id}:{status}"))
        self.event_id, self.status = event_id, status

    @classmethod
    async def from_custom_id(cls, interaction: discord.Interaction, item: discord.ui.Button, match: re.Match):
        return cls(int(match["id"]), match["st"])

    async def callback(self, interaction: discord.Interaction):
        cog: Optional["Events"] = interaction.client.get_cog("Events")
        if cog:
            await cog.rsvp(interaction, self.event_id, self.status)


def event_view(event_id: int) -> discord.ui.View:
    view = discord.ui.View(timeout=None)
    for st in STATUS:
        view.add_item(RSVPButton(event_id, st))
    return view


# ------------------------------------------------------------------ modales
class EventModal(discord.ui.Modal, title="Crear evento"):
    name = discord.ui.TextInput(label="Título", max_length=80, placeholder="Noche de torneo 3v3")
    when = discord.ui.TextInput(label="Fecha y hora (Madrid)", max_length=30, placeholder="24/12 21:30 · mañana 20:00 · hoy 22:00")
    desc = discord.ui.TextInput(label="Descripción", style=discord.TextStyle.paragraph, required=False, max_length=400)
    place = discord.ui.TextInput(label="Dónde (canal, voz, lugar…)", required=False, max_length=40)

    def __init__(self, cog: "Events", channel: Optional[discord.abc.Messageable], role: Optional[discord.Role]):
        super().__init__()
        self.cog, self.channel, self.role = cog, channel, role

    async def on_submit(self, interaction: discord.Interaction):
        when = parse_when(str(self.when))
        now = datetime.now(TZ)
        if when is None:
            await interaction.response.send_message(embed=error_embed(
                "No entendí la fecha. Ejemplos: `24/12 21:30`, `24/12/2026 21:30`, `mañana 20:00`, `hoy 22:00`."), ephemeral=True)
            return
        if when <= now + timedelta(minutes=1):
            await interaction.response.send_message(embed=error_embed("La fecha tiene que ser futura."), ephemeral=True)
            return
        if when > now + timedelta(days=366):
            await interaction.response.send_message(embed=error_embed("Máximo un año vista."), ephemeral=True)
            return
        await self.cog.publish_event(interaction, str(self.name).strip(), when, str(self.desc).strip(),
                                     str(self.place).strip(), self.channel, self.role)


class AnnounceModal(discord.ui.Modal, title="Nuevo anuncio"):
    name = discord.ui.TextInput(label="Título", max_length=90)
    text = discord.ui.TextInput(label="Mensaje", style=discord.TextStyle.paragraph, max_length=1000)

    def __init__(self, cog: "Events", kind: str, channel, role, everyone: bool):
        super().__init__()
        self.cog, self.kind, self.channel, self.role, self.everyone = cog, kind, channel, role, everyone

    async def on_submit(self, interaction: discord.Interaction):
        await self.cog.publish_announcement(interaction, self.kind, str(self.name).strip(), str(self.text).strip(),
                                            self.channel, self.role, self.everyone)


# --------------------------------------------------------------------- cog
class Events(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.db = bot.db

    async def cog_load(self):
        self.bot.add_dynamic_items(RSVPButton)
        self.scheduler.start()

    def cog_unload(self):
        self.scheduler.cancel()

    # ----------------------------------------------------------- utilidades
    def default_channel(self, guild: discord.Guild, fallback):
        for cid in (int(self.db.get_setting("announce_channel", "0") or 0), config.ANNOUNCE_CHANNEL_ID):
            ch = guild.get_channel(cid) if cid else None
            if ch:
                return ch
        return fallback

    def event_embed(self, ev: dict) -> discord.Embed:
        rs = self.db.event_rsvps(ev["event_id"])
        state = ev["state"]
        color = {"live": 0xE74C3C, "done": 0x7F8C8D, "cancelled": 0x7F8C8D}.get(state, 0x9B6BFF)
        head = {"live": "🔴 **¡EN DIRECTO AHORA!**\n", "done": "✔️ **Evento finalizado**\n",
                "cancelled": "🚫 **Evento cancelado**\n"}.get(state, "")
        ts = int(ev["starts_at"])
        lines = [f"{head}🗓️ <t:{ts}:F> · <t:{ts}:R>"]
        if ev["place"]:
            lines.append(f"📍 {ev['place']}")
        if ev["host_id"]:
            lines.append(f"🎤 Organiza <@{ev['host_id']}>")
        e = discord.Embed(description="\n".join(lines), color=color)
        yes = rs["yes"]
        shown = " ".join(f"<@{u}>" for u in yes[:15]) + (f" +{len(yes) - 15}" if len(yes) > 15 else "")
        e.add_field(name=f"✅ Asistirán ({len(yes)})", value=shown or "*Nadie todavía*", inline=False)
        e.add_field(name=f"❓ Quizá ({len(rs['maybe'])})", value="​", inline=True)
        e.add_field(name=f"✖️ No ({len(rs['no'])})", value="​", inline=True)
        e.set_image(url="attachment://evento.jpg")
        e.set_footer(text=f"Evento #{ev['event_id']}")
        return e

    async def _channel_message(self, ev: dict) -> Optional[discord.Message]:
        if not ev["channel_id"] or not ev["message_id"]:
            return None
        ch = self.bot.get_channel(ev["channel_id"])
        if ch is None:
            try:
                ch = await self.bot.fetch_channel(ev["channel_id"])
            except discord.HTTPException:
                return None
        try:
            return await ch.fetch_message(ev["message_id"])
        except discord.HTTPException:
            return None

    async def _refresh(self, ev: dict, remove_view: bool = False):
        msg = await self._channel_message(ev)
        if msg is None:
            return
        try:
            kwargs = {"embed": self.event_embed(ev)}
            if remove_view:
                kwargs["view"] = None
            await msg.edit(**kwargs)
        except discord.HTTPException:
            pass

    # ---------------------------------------------------------- publicación
    async def publish_event(self, interaction: discord.Interaction, title: str, when: datetime, desc: str,
                            place: str, channel, role: Optional[discord.Role]):
        guild = interaction.guild
        channel = channel or self.default_channel(guild, interaction.channel)
        perms = channel.permissions_for(guild.me)
        if not (perms.send_messages and perms.attach_files and perms.embed_links):
            await interaction.response.send_message(embed=error_embed(
                f"No puedo publicar en {channel.mention} (necesito enviar mensajes, adjuntar archivos e insertar enlaces)."),
                ephemeral=True)
            return
        await interaction.response.defer(ephemeral=True)
        file, _ = await asyncio.to_thread(render_event_card, title, when, desc, place,
                                          interaction.user.display_name, EVENT_ACCENT)
        eid = self.db.create_event(title, desc, place, when.timestamp(), interaction.user.id, channel.id,
                                   role.id if role else 0)
        ev = self.db.get_event(eid)
        if when.timestamp() - time.time() <= REMIND_BEFORE:
            self.db.set_event_state(eid, "reminded")   # ya queda menos de 1 h: no hace falta recordatorio
            ev = self.db.get_event(eid)
        try:
            msg = await channel.send(
                content=role.mention if role else None, embed=self.event_embed(ev), file=file, view=event_view(eid),
                allowed_mentions=discord.AllowedMentions(roles=[role] if role else []),
            )
        except discord.HTTPException as e:
            self.db.set_event_state(eid, "cancelled")
            await interaction.followup.send(embed=error_embed(f"No pude publicar el evento: {e}"), ephemeral=True)
            return
        self.db.set_event_message(eid, channel.id, msg.id)
        await interaction.followup.send(embed=ok_embed(f"Evento **#{eid}** publicado en {channel.mention}: {msg.jump_url}"),
                                        ephemeral=True)

    async def publish_announcement(self, interaction: discord.Interaction, kind: str, title: str, text: str,
                                   channel, role: Optional[discord.Role], everyone: bool):
        guild = interaction.guild
        channel = channel or self.default_channel(guild, interaction.channel)
        perms = channel.permissions_for(guild.me)
        if not (perms.send_messages and perms.attach_files and perms.embed_links):
            await interaction.response.send_message(embed=error_embed(
                f"No puedo publicar en {channel.mention} (necesito enviar mensajes, adjuntar archivos e insertar enlaces)."),
                ephemeral=True)
            return
        await interaction.response.defer(ephemeral=True)
        card_text = text.split("\n\n", 1)[0]   # la tarjeta muestra solo el primer párrafo
        file, _ = await asyncio.to_thread(render_announcement_card, kind, title, card_text, interaction.user.display_name)
        embed = discord.Embed(color=ANNOUNCE_COLOR(kind))
        if card_text != text or len(text) > 330:  # el texto completo (listas, enlaces, menciones) va en el mensaje
            embed.description = text[:4000]
        embed.set_image(url="attachment://anuncio.jpg")
        mention = "@everyone" if everyone else (role.mention if role else None)
        try:
            msg = await channel.send(
                content=mention, embed=embed, file=file,
                allowed_mentions=discord.AllowedMentions(everyone=everyone, roles=[role] if role else []),
            )
        except discord.HTTPException as e:
            await interaction.followup.send(embed=error_embed(f"No pude publicar el anuncio: {e}"), ephemeral=True)
            return
        await interaction.followup.send(embed=ok_embed(f"Anuncio publicado en {channel.mention}: {msg.jump_url}"), ephemeral=True)

    # --------------------------------------------------------- asistencia
    async def rsvp(self, interaction: discord.Interaction, event_id: int, status: str):
        ev = self.db.get_event(event_id)
        if ev is None or ev["state"] in ("done", "cancelled"):
            await interaction.response.send_message(embed=error_embed("Este evento ya no está activo."), ephemeral=True)
            return
        current = self.db.get_rsvp(event_id, interaction.user.id)
        self.db.set_rsvp(event_id, interaction.user.id, None if current == status else status)
        await interaction.response.edit_message(embed=self.event_embed(ev))

    # ------------------------------------------------------- planificador
    @tasks.loop(seconds=30)
    async def scheduler(self):
        now = time.time()
        for ev in self.db.active_events():
            until = ev["starts_at"] - now
            try:
                if ev["state"] == "scheduled" and 0 < until <= REMIND_BEFORE:
                    self.db.set_event_state(ev["event_id"], "reminded")
                    await self._announce(ev, "⏰ ¡Falta 1 hora!", f"**{ev['title']}** empieza <t:{int(ev['starts_at'])}:R>.")
                elif ev["state"] in ("scheduled", "reminded") and until <= 0:
                    if -until > LATE_LIMIT:
                        self.db.set_event_state(ev["event_id"], "done")
                        ev = self.db.get_event(ev["event_id"])
                        await self._refresh(ev, remove_view=True)
                        continue
                    self.db.set_event_state(ev["event_id"], "live")
                    ev = self.db.get_event(ev["event_id"])
                    await self._refresh(ev)
                    await self._announce(ev, "🔴 ¡Empieza ya!", f"**{ev['title']}** ha comenzado.")
                elif ev["state"] == "live" and -until >= LIVE_DURATION:
                    self.db.set_event_state(ev["event_id"], "done")
                    ev = self.db.get_event(ev["event_id"])
                    await self._refresh(ev, remove_view=True)
            except Exception as e:  # noqa: BLE001
                await self.bot.report_error(f"Error en el planificador de eventos (#{ev['event_id']})", e)

    @scheduler.before_loop
    async def _before_scheduler(self):
        await self.bot.wait_until_ready()
        # los botones de los eventos activos siguen funcionando tras un reinicio gracias a DynamicItem

    async def _announce(self, ev: dict, title: str, text: str):
        ch = self.bot.get_channel(ev["channel_id"]) if ev["channel_id"] else None
        if ch is None:
            return
        yes = self.db.event_rsvps(ev["event_id"])["yes"][:50]
        mentions = " ".join(f"<@{u}>" for u in yes)
        embed = discord.Embed(title=title, description=text, color=0x9B6BFF)
        ref = discord.MessageReference(message_id=ev["message_id"], channel_id=ev["channel_id"], fail_if_not_exists=False)
        try:
            await ch.send(content=mentions or None, embed=embed, reference=ref,
                          allowed_mentions=discord.AllowedMentions(users=True))
        except discord.HTTPException:
            pass

    # ------------------------------------------------------------- comandos
    evento = app_commands.Group(
        name="evento", description="Crea y gestiona eventos del servidor",
        default_permissions=discord.Permissions(manage_guild=True), guild_only=True,
    )

    async def _staff_only(self, interaction: discord.Interaction) -> bool:
        if is_staff(interaction.user):
            return True
        await interaction.response.send_message(embed=error_embed("Solo el staff puede usar esto."), ephemeral=True)
        return False

    @evento.command(name="crear", description="Crea un evento con tarjeta y botones de asistencia 🎉")
    @app_commands.describe(canal="Canal donde publicarlo (por defecto, el de anuncios)", avisar="Rol al que mencionar")
    async def crear(self, interaction: discord.Interaction, canal: Optional[discord.TextChannel] = None,
                    avisar: Optional[discord.Role] = None):
        if not await self._staff_only(interaction):
            return
        await interaction.response.send_modal(EventModal(self, canal, avisar))

    @evento.command(name="cancelar", description="Cancela un evento")
    @app_commands.describe(evento="Evento a cancelar")
    async def cancelar(self, interaction: discord.Interaction, evento: int):
        if not await self._staff_only(interaction):
            return
        ev = self.db.get_event(evento)
        if ev is None or ev["state"] in ("done", "cancelled"):
            await interaction.response.send_message(embed=error_embed("Ese evento no existe o ya terminó."), ephemeral=True)
            return
        await interaction.response.defer(ephemeral=True)
        self.db.set_event_state(evento, "cancelled")
        ev = self.db.get_event(evento)
        await self._refresh(ev, remove_view=True)
        await self._announce(ev, "🚫 Evento cancelado", f"**{ev['title']}** se ha cancelado.")
        await interaction.followup.send(embed=ok_embed(f"Evento **#{evento}** cancelado."), ephemeral=True)

    @cancelar.autocomplete("evento")
    async def _evento_ac(self, interaction: discord.Interaction, current: str):
        out = []
        for ev in self.db.active_events():
            label = f"#{ev['event_id']} · {ev['title']}"
            if current.lower() in label.lower():
                out.append(app_commands.Choice(name=label[:100], value=ev["event_id"]))
        return out[:25]

    @evento.command(name="canal_anuncios", description="Elige el canal por defecto para eventos y anuncios")
    async def canal_anuncios(self, interaction: discord.Interaction, canal: discord.TextChannel):
        if not await self._staff_only(interaction):
            return
        self.db.set_setting("announce_channel", canal.id)
        await interaction.response.send_message(embed=ok_embed(f"Eventos y anuncios irán a {canal.mention}."), ephemeral=True)

    @app_commands.command(name="eventos", description="Mira los próximos eventos del servidor 🗓️")
    async def eventos(self, interaction: discord.Interaction):
        evs = self.db.active_events()
        if not evs:
            await interaction.response.send_message(
                embed=discord.Embed(description="### 🗓️ Sin eventos programados\nAvisaremos aquí cuando haya uno nuevo.",
                                    color=config.COLOR_INFO), ephemeral=True)
            return
        lines = []
        for ev in evs[:10]:
            n = len(self.db.event_rsvps(ev["event_id"])["yes"])
            link = (f"https://discord.com/channels/{interaction.guild_id}/{ev['channel_id']}/{ev['message_id']}"
                    if ev["message_id"] else "")
            live = "🔴 **EN DIRECTO** · " if ev["state"] == "live" else ""
            title = f"[{ev['title']}]({link})" if link else ev["title"]
            lines.append(f"{live}**{title}**\n<t:{int(ev['starts_at'])}:F> (<t:{int(ev['starts_at'])}:R>) · ✅ {n}")
        await interaction.response.send_message(
            embed=discord.Embed(title="🗓️ Próximos eventos", description="\n\n".join(lines), color=0x9B6BFF), ephemeral=True)

    @app_commands.command(name="anuncio", description="Publica un anuncio con tarjeta 📢")
    @app_commands.describe(tipo="Estilo del anuncio", canal="Canal donde publicarlo", mencionar="Rol al que mencionar",
                           todos="Mencionar a @everyone")
    @app_commands.choices(tipo=[app_commands.Choice(name=v[0].title(), value=k) for k, v in ANNOUNCE_KINDS.items()])
    @app_commands.default_permissions(manage_guild=True)
    @app_commands.guild_only()
    async def anuncio(self, interaction: discord.Interaction, tipo: Optional[app_commands.Choice[str]] = None,
                      canal: Optional[discord.TextChannel] = None, mencionar: Optional[discord.Role] = None,
                      todos: bool = False):
        if not await self._staff_only(interaction):
            return
        await interaction.response.send_modal(
            AnnounceModal(self, tipo.value if tipo else "anuncio", canal, mencionar, todos))


def ANNOUNCE_COLOR(kind: str) -> int:
    r, g, b = ANNOUNCE_KINDS.get(kind, ANNOUNCE_KINDS["anuncio"])[2]
    return (r << 16) | (g << 8) | b


async def setup(bot):
    await bot.add_cog(Events(bot))
