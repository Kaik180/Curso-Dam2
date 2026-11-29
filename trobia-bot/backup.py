"""Copias de seguridad de la base de datos SQLite en un canal privado de Discord.

Render (plan gratuito) borra el disco en cada despliegue o reinicio. Para no perder
monedas, mascotas ni presentaciones:

* Al arrancar, si NO existe ``data/trobia.db``, se descarga la última copia del canal.
* Mientras corre, cada pocos minutos (y solo si hubo cambios) se sube una copia nueva.
* Al apagarse (SIGTERM/Ctrl+C) se sube una última copia.
* Se conservan solo las últimas N copias.

Se activa con la variable de entorno ``BACKUP_CHANNEL_ID``. Sin ella no hace nada.
"""
import asyncio
import gzip
import io
import json
import logging
import os
import sqlite3
import tempfile
import time
import urllib.error
import urllib.request

import discord
from discord.ext import tasks

log = logging.getLogger("trobia.backup")

API = "https://discord.com/api/v10"
USER_AGENT = "DiscordBot (https://github.com/Kaik180/Curso-Dam2, 1.0)"
CHANNEL_NAME = "bot-backups"
PREFIX = "trobia-backup-"
SUFFIX = ".db.gz"


# ─────────────────────────── Restauración (síncrona, antes de abrir la BD) ───────────────────────────

def _http_get(url: str, token: str | None = None, retries: int = 4) -> bytes:
    headers = {"User-Agent": USER_AGENT}
    if token:
        headers["Authorization"] = f"Bot {token}"
    last: Exception | None = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=30) as resp:
                return resp.read()
        except urllib.error.HTTPError as e:
            if e.code == 429:
                try:
                    wait = float(json.loads(e.read()).get("retry_after", 2))
                except Exception:
                    wait = 2.0
                time.sleep(min(wait, 15))
            elif e.code >= 500:
                time.sleep(2 ** attempt)
            else:
                raise
            last = e
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            last = e
            time.sleep(2 ** attempt)
    raise RuntimeError(f"no se pudo contactar con Discord: {last}")


def _valid_sqlite(path: str) -> bool:
    try:
        conn = sqlite3.connect(path)
        try:
            ok = conn.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
            has_users = conn.execute(
                "SELECT 1 FROM sqlite_master WHERE type='table' AND name='users'"
            ).fetchone() is not None
            return ok and has_users
        finally:
            conn.close()
    except sqlite3.Error:
        return False


def find_channel_by_name(token: str, guild_id: int, name: str = CHANNEL_NAME) -> tuple[int, bool]:
    """Busca un canal de texto por nombre. Devuelve (id, consulta_ok); id 0 si no existe."""
    try:
        chans = json.loads(_http_get(f"{API}/guilds/{guild_id}/channels", token))
    except Exception as e:  # noqa: BLE001
        print(f"⚠️ Backup: no pude listar los canales del servidor ({e}).")
        return 0, False
    for c in chans:
        if c.get("type") == 0 and c.get("name") == name:
            return int(c["id"]), True
    return 0, True


def restore_if_missing(db_path: str, token: str, channel_id: int) -> str:
    """Devuelve: 'disabled' | 'present' | 'restored' | 'empty' (no hay copias) | 'failed'."""
    if not channel_id:
        return "disabled"
    if os.path.isfile(db_path) and os.path.getsize(db_path) > 0:
        return "present"
    try:
        me = json.loads(_http_get(f"{API}/users/@me", token))
        messages = json.loads(_http_get(f"{API}/channels/{channel_id}/messages?limit=100", token))
        candidates = []
        for m in messages:  # vienen de la más nueva a la más antigua
            if m["author"]["id"] != me["id"]:
                continue
            for att in m.get("attachments", []):
                if att["filename"].startswith(PREFIX) and att["filename"].endswith(SUFFIX):
                    candidates.append(att)
        if not candidates:
            print("💾 Backup: el canal no tiene copias todavía; se empieza con una base de datos nueva.")
            return "empty"
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        for att in candidates:
            tmp = db_path + ".restore"
            try:
                raw = gzip.decompress(_http_get(att["url"]))
                with open(tmp, "wb") as f:
                    f.write(raw)
                if not _valid_sqlite(tmp):
                    print(f"⚠️ Backup: {att['filename']} está dañada, pruebo con la anterior.")
                    continue
                os.replace(tmp, db_path)
                print(f"💾 Backup: base de datos restaurada desde {att['filename']} ({len(raw) // 1024} KB).")
                return "restored"
            except Exception as e:  # noqa: BLE001
                print(f"⚠️ Backup: no pude usar {att['filename']}: {e}")
            finally:
                if os.path.exists(tmp):
                    os.remove(tmp)
        print("❌ Backup: ninguna copia era utilizable. Las copias automáticas quedan desactivadas "
              "para no pisarlas con una base vacía.")
        return "failed"
    except Exception as e:  # noqa: BLE001
        print(f"❌ Backup: no se pudo restaurar ({e}). Las copias automáticas quedan desactivadas "
              "para no pisar las existentes.")
        return "failed"


# ─────────────────────────── Copias periódicas ───────────────────────────

def snapshot_db(conn: sqlite3.Connection) -> bytes:
    """Copia consistente de la BD en caliente (API de backup de SQLite), en bytes."""
    fd, tmp = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    try:
        dst = sqlite3.connect(tmp)
        try:
            conn.backup(dst)
        finally:
            dst.close()
        with open(tmp, "rb") as f:
            return f.read()
    finally:
        os.remove(tmp)


class BackupManager:
    def __init__(self, bot, channel_id: int, status: str = "disabled",
                 interval_min: int = 5, keep: int = 10):
        self.bot = bot
        self.channel_id = channel_id
        self.status = status
        self.keep = max(2, keep)
        self.enabled = bool(channel_id) and status != "disabled" and status != "failed"
        self.last_backup_at: float | None = None
        self.last_error: str | None = None
        self._last_changes: int | None = None
        self._lock = asyncio.Lock()
        self._loop = tasks.loop(minutes=max(1, interval_min))(self._tick)

    def start(self):
        if not self.enabled:
            if self.status == "failed":
                print("⚠️ Backup desactivado: la restauración falló (revisa el canal y el token).")
            return
        if self.status == "restored":
            # Lo restaurado ya está en el canal: no hace falta volver a subirlo.
            self._last_changes = self.bot.db.conn.total_changes
        if not self._loop.is_running():
            self._loop.start()
        print(f"💾 Backup activo: canal {self.channel_id}, cada {self._loop.minutes:g} min, últimas {self.keep} copias.")

    def activate(self, channel_id: int):
        """Activa las copias en caliente (tras crear el canal con /admin configurar)."""
        self.channel_id = channel_id
        self.status = "empty"      # primera copia: se sube sin esperar a que haya cambios
        self._last_changes = None
        self.enabled = True
        self.start()

    def stop(self):
        if self._loop.is_running():
            self._loop.cancel()

    async def _tick(self):
        await self.backup("auto")

    async def _channel(self):
        ch = self.bot.get_channel(self.channel_id)
        if ch is None:
            ch = await self.bot.fetch_channel(self.channel_id)
        return ch

    async def backup(self, reason: str = "auto", force: bool = False) -> bool:
        """Sube una copia. Devuelve True si se subió. No hace nada si no hubo cambios (salvo force)."""
        if not self.enabled:
            return False
        async with self._lock:
            conn = self.bot.db.conn
            changes = conn.total_changes
            if not force and changes == self._last_changes:
                return False
            try:
                raw = snapshot_db(conn)
                data = await asyncio.to_thread(gzip.compress, raw, 6)
                channel = await self._channel()
                limit = getattr(getattr(channel, "guild", None), "filesize_limit", 10 * 1024 * 1024)
                if len(data) > limit - 4096:
                    raise RuntimeError(
                        f"la copia ({len(data) // 1024} KB) supera el límite de subida del servidor ({limit // 1024} KB)"
                    )
                stamp = time.strftime("%Y%m%d-%H%M%S", time.gmtime())
                name = f"{PREFIX}{stamp}{SUFFIX}"
                await channel.send(
                    content=f"💾 Copia `{stamp}` UTC · {len(raw) // 1024} KB · motivo: {reason}",
                    file=discord.File(io.BytesIO(data), filename=name),
                    silent=True,
                )
            except Exception as e:  # noqa: BLE001
                self.last_error = f"{type(e).__name__}: {e}"
                log.warning("Backup fallido (%s): %s", reason, self.last_error)
                print(f"⚠️ Backup fallido ({reason}): {self.last_error}")
                return False
            self._last_changes = changes
            self.last_backup_at = time.time()
            self.last_error = None
            await self._prune(channel)
            return True

    async def _prune(self, channel):
        """Borra las copias propias más antiguas, dejando solo las `keep` últimas."""
        try:
            mine = []
            async for m in channel.history(limit=100):
                if m.author.id == self.bot.user.id and any(
                    a.filename.startswith(PREFIX) and a.filename.endswith(SUFFIX) for a in m.attachments
                ):
                    mine.append(m)
            for old in mine[self.keep:]:
                await old.delete()
        except discord.HTTPException as e:
            log.warning("No pude limpiar copias antiguas: %s", e)
