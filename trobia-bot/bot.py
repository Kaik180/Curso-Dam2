"""Bot de trobia: economía, minijuegos, logros, cajas y personalización."""
import asyncio
import itertools
import logging
import os
import signal
import sys
import time
import traceback

import aiohttp
from aiohttp import web
import discord
from discord import app_commands
from discord.ext import commands, tasks

import backup
import config
from database import Database
from utils import error_embed

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

EXTENSIONS = ["cogs.economy", "cogs.profile", "cogs.shop", "cogs.boxes", "cogs.games", "cogs.fun", "cogs.pets", "cogs.growth", "cogs.admin", "cogs.autoroles", "cogs.intro", "cogs.quests", "cogs.trade", "cogs.security", "cogs.events"]
PID_FILE = os.path.join(config.BASE_DIR, "data", "bot.pid")

log = logging.getLogger("trobia")


STATUS_CYCLE = itertools.cycle([
    ("playing", "✦ /ayuda · /guia · KIZUNA"),
    ("playing", "🐾 Cazando 48 Trobimons con /cazar"),
    ("playing", "🛡️ Equipos 3v3 en /equipo ver"),
    ("playing", "🏯 Torre de Campeones en /mascota torre"),
    ("playing", "🚀 /bump y /invitar para ganar premios"),
    ("playing", "🎰 /blackjack · /tragaperras"),
    ("playing", "🎁 Abriendo cajas con /abrir"),
    ("competing", "⚔️ Duelos en /duelo y /mascota combatir"),
    ("watching", "📖 El /trobidex de KIZUNA"),
])


def ensure_single_instance():
    """Mata cualquier instancia previa de bot.py (y su árbol de procesos) para evitar cobros duplicados."""
    import subprocess
    os.makedirs(os.path.dirname(PID_FILE), exist_ok=True)
    my_pid = os.getpid()
    if os.path.isfile(PID_FILE):
        try:
            with open(PID_FILE, "r", encoding="utf-8") as f:
                old_pid = int(f.read().strip())
            if old_pid != my_pid:
                if sys.platform == "win32":
                    subprocess.run(["taskkill", "/PID", str(old_pid), "/T", "/F"], capture_output=True)
                else:
                    os.kill(old_pid, signal.SIGTERM)
        except Exception:
            pass
    try:
        with open(PID_FILE, "w", encoding="utf-8") as f:
            f.write(str(my_pid))
    except Exception:
        pass


class DeduplicatedTree(app_commands.CommandTree):
    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        # Evita atómicamente que una misma interacción se ejecute más de 1 vez
        return self.client.db.claim_interaction(interaction.id)


class TrobiaBot(commands.Bot):
    def __init__(self, restore_status: str = "disabled", members_intent: bool = False):
        intents = discord.Intents.default()  # sin intents privilegiados salvo que se pida
        intents.members = members_intent
        super().__init__(
            command_prefix=commands.when_mentioned,
            intents=intents,
            help_command=None,
            tree_cls=DeduplicatedTree,
        )
        self.db = Database(config.DB_PATH)
        self.backups = backup.BackupManager(
            self, config.BACKUP_CHANNEL_ID, restore_status,
            interval_min=config.BACKUP_INTERVAL_MIN, keep=config.BACKUP_KEEP,
        )
        self._web_runner = None
        self._final_backup_done = False
        self._announced = False
        self._recent_errors: dict[str, float] = {}

    async def _start_http_server(self):
        """Inicia un micro-servidor HTTP para responder a los health checks de Render y mantenerlo despierto."""
        app = web.Application()

        async def handle_ping(request):
            return web.json_response({
                "status": "ok",
                "service": "trobia-bot",
                "uptime_ready": self.is_ready(),
                "latency_ms": round(self.latency * 1000, 1) if self.is_ready() else 0,
                "guilds": len(self.guilds),
                "timestamp": int(time.time()),
            })

        app.router.add_get("/", handle_ping)
        app.router.add_get("/ping", handle_ping)
        app.router.add_get("/health", handle_ping)

        port = int(os.getenv("PORT", "8080"))
        runner = web.AppRunner(app)
        await runner.setup()
        site = web.TCPSite(runner, "0.0.0.0", port)
        await site.start()
        self._web_runner = runner
        print(f"🌐 Servidor web keep-alive escuchando en http://0.0.0.0:{port} (/health, /ping)")

    async def close(self):
        # Última copia antes de apagar (la conexión con Discord sigue abierta en este punto).
        if not self._final_backup_done:
            self._final_backup_done = True
            self.backups.stop()
            if self.is_ready():
                try:
                    if await asyncio.wait_for(self.backups.backup("apagado"), timeout=20):
                        print("💾 Copia final subida antes de apagar.")
                except Exception as e:  # noqa: BLE001
                    print(f"⚠️ No se pudo subir la copia final: {e}")
        if self._web_runner:
            await self._web_runner.cleanup()
        await super().close()

    def _install_sigterm_handler(self):
        """Render apaga el servicio con SIGTERM: lo convertimos en un cierre ordenado."""
        if sys.platform == "win32":
            return
        try:
            asyncio.get_running_loop().add_signal_handler(
                signal.SIGTERM, lambda: asyncio.ensure_future(self.close())
            )
        except (NotImplementedError, RuntimeError):
            pass

    async def setup_hook(self):
        self._install_sigterm_handler()
        await self._start_http_server()
        for ext in EXTENSIONS:
            await self.load_extension(ext)
        self.tree.on_error = self.on_app_command_error

        guild = discord.Object(id=config.GUILD_ID)
        self.tree.copy_global_to(guild=guild)
        try:
            synced = await self.tree.sync(guild=guild)
            print(f"✅ {len(synced)} comandos slash sincronizados en el servidor.")
        except discord.Forbidden:
            print("❌ El bot no tiene permiso para registrar comandos slash.")
            print("   Vuelve a invitarlo con este enlace (no hace falta echarlo antes):")
            print(f"   https://discord.com/oauth2/authorize?client_id={config.APPLICATION_ID}"
                  "&permissions=8&scope=bot%20applications.commands")

    @tasks.loop(minutes=3)
    async def rotate_status(self):
        kind, text = next(STATUS_CYCLE)
        act_type = {
            "playing": discord.ActivityType.playing,
            "watching": discord.ActivityType.watching,
            "competing": discord.ActivityType.competing,
        }[kind]
        await self.change_presence(activity=discord.Activity(type=act_type, name=text))

    @tasks.loop(minutes=9)
    async def keep_alive_pinger(self):
        """Auto-ping periódico cada 9 min para evitar el sleep del tier Free de Render (umbral: 15 min)."""
        host = os.getenv("RENDER_EXTERNAL_HOSTNAME") or os.getenv("RENDER_EXTERNAL_URL")
        if not host:
            return
        target = f"https://{host}/health" if not host.startswith("http") else f"{host.rstrip('/')}/health"
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(target, timeout=10) as resp:
                    if resp.status == 200:
                        log.info(f"💓 Keep-alive exitoso a {target}")
        except Exception as e:
            log.warning(f"⚠️ Error en ping keep-alive a {target}: {e}")

    @keep_alive_pinger.before_loop
    async def before_keep_alive(self):
        await self.wait_until_ready()

    async def on_ready(self):
        if not self.rotate_status.is_running():
            self.rotate_status.start()
        if not self.keep_alive_pinger.is_running():
            self.keep_alive_pinger.start()
        self.backups.start()
        print(f"🍊 Conectado como {self.user} — ¡listo para jugar! (Ctrl+C para apagar)")
        if not self._announced:
            self._announced = True
            commit = (os.getenv("RENDER_GIT_COMMIT") or "local")[:7]
            await self.post_log(discord.Embed(
                title="🟢 Bot arrancado",
                description=f"Versión `{commit}` · base de datos: **{self.backups.status}**\n"
                            f"Copias de seguridad: {'activas' if self.backups.enabled else 'desactivadas'}",
                color=config.COLOR_OK,
            ))

    async def post_log(self, embed: discord.Embed):
        """Publica un embed en el canal de logs (si está configurado). Nunca lanza excepciones."""
        ch_id = config.ERROR_LOG_CHANNEL_ID or int(self.db.get_setting("log_channel", "0") or 0)
        if not ch_id:
            return
        try:
            ch = self.get_channel(ch_id) or await self.fetch_channel(ch_id)
            await ch.send(embed=embed)
        except Exception as e:  # noqa: BLE001
            print(f"⚠️ No pude escribir en el canal de logs: {e}")

    async def report_error(self, title: str, exc: BaseException):
        """Imprime el traceback y lo manda al canal de logs (sin repetir el mismo error en 60 s)."""
        traceback.print_exception(type(exc), exc, exc.__traceback__)
        key = f"{title}|{type(exc).__name__}|{exc}"
        now = time.time()
        if now - self._recent_errors.get(key, 0) < 60:
            return
        self._recent_errors = {k: t for k, t in self._recent_errors.items() if now - t < 60}
        self._recent_errors[key] = now
        tb = "".join(traceback.format_exception(type(exc), exc, exc.__traceback__))[-1500:]
        await self.post_log(discord.Embed(
            title=f"🔴 {title}"[:256], description=f"```py\n{tb}\n```", color=config.COLOR_ERROR
        ))

    async def on_error(self, event_method: str, *args, **kwargs):
        exc = sys.exc_info()[1]
        if exc is not None:
            await self.report_error(f"Error en evento {event_method}", exc)

    async def on_app_command_error(self, interaction: discord.Interaction, error: app_commands.AppCommandError):
        if isinstance(error, app_commands.CheckFailure):
            return
        original = getattr(error, "original", error)
        if isinstance(original, discord.NotFound):
            return
        cmd = interaction.command.qualified_name if interaction.command else "?"
        await self.report_error(f"Error en /{cmd} (usuario {interaction.user.id})", original)
        msg = error_embed("Ha ocurrido un error inesperado. Inténtalo de nuevo.")
        try:
            if interaction.response.is_done():
                await interaction.followup.send(embed=msg, ephemeral=True)
            else:
                await interaction.response.send_message(embed=msg, ephemeral=True)
        except discord.HTTPException:
            pass


def main():
    if not config.TOKEN or not config.GUILD_ID:
        print("❌ Falta DISCORD_TOKEN o GUILD_ID en el archivo .env")
        sys.exit(1)
    ensure_single_instance()
    # Antes de abrir la BD: si el disco está vacío (Render), recupera la última copia de Discord.
    # En Render no hace falta BACKUP_CHANNEL_ID: se usa el canal privado "bot-backups" si existe
    # (se crea con /admin configurar). En local no se autodescubre para no pisar las copias de Render.
    lookup_ok = True
    if not config.BACKUP_CHANNEL_ID and os.getenv("RENDER"):
        config.BACKUP_CHANNEL_ID, lookup_ok = backup.find_channel_by_name(config.TOKEN, config.GUILD_ID)
    restore_status = (backup.restore_if_missing(config.DB_PATH, config.TOKEN, config.BACKUP_CHANNEL_ID)
                      if lookup_ok else "failed")
    use_members = config.ENABLE_MEMBERS_INTENT
    while True:
        bot = TrobiaBot(restore_status, members_intent=use_members)
        try:
            bot.run(config.TOKEN, log_level=logging.WARNING)
            break
        except discord.PrivilegedIntentsRequired:
            if not use_members:
                raise
            print("⚠️ ENABLE_MEMBERS_INTENT=1 pero el intent no está activado en el portal de Discord "
                  "(Bot → Privileged Gateway Intents → Server Members Intent). Arranco sin él.")
            use_members = False
            bot.db.conn.close()


if __name__ == "__main__":
    main()
