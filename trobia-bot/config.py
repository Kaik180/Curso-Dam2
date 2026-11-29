"""Configuración general del bot de trobia."""
import os

from dotenv import load_dotenv

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(BASE_DIR, ".env"))

TOKEN = os.getenv("DISCORD_TOKEN", "")
GUILD_ID = int(os.getenv("GUILD_ID", "0") or 0)
APPLICATION_ID = os.getenv("APPLICATION_ID", "")

DB_PATH = os.path.join(BASE_DIR, "data", "trobia.db")

def _env_id(name: str, default: int = 0) -> int:
    try:
        return int(os.getenv(name, "") or default)
    except ValueError:
        return default


# Canales y roles del servidor (se pueden cambiar con variables de entorno, sin tocar código).
WELCOME_CHANNEL_ID = _env_id("WELCOME_CHANNEL_ID", 1565494728898646157)
BOT_COMMANDS_CHANNEL_ID = _env_id("BOT_COMMANDS_CHANNEL_ID", 1565494754006007808)
CHAT_GENERAL_CHANNEL_ID = _env_id("CHAT_GENERAL_CHANNEL_ID", 1565494744560173096)
ROLES_CHANNEL_ID = _env_id("ROLES_CHANNEL_ID", 1565494731931386037)
INTRO_CHANNEL_ID = _env_id("INTRO_CHANNEL_ID", 1569863781033582704)
BUMP_ROLE_ID = _env_id("BUMP_ROLE_ID", 1574142259274850394)

# Canal privado donde el bot publica errores y arranques (vacío = solo log de consola).
ERROR_LOG_CHANNEL_ID = _env_id("ERROR_LOG_CHANNEL_ID")

# Canal de registro de seguridad (anti-raid, spam). Si no se pone, se usa ERROR_LOG_CHANNEL_ID.
MOD_LOG_CHANNEL_ID = _env_id("MOD_LOG_CHANNEL_ID")
# Canal por defecto de anuncios y eventos (si no, se usa el canal donde se ejecuta el comando).
ANNOUNCE_CHANNEL_ID = _env_id("ANNOUNCE_CHANNEL_ID")
# Recibir el evento de entrada de miembros (requiere activar "Server Members Intent" en el portal de Discord).
ENABLE_MEMBERS_INTENT = os.getenv("ENABLE_MEMBERS_INTENT", "0") == "1"

# Copias de seguridad de la BD en un canal privado de Discord (vacío = desactivado).
# Ponlo SOLO en Render: si lo usas también en local, ambos se pisarían las copias.
BACKUP_CHANNEL_ID = int(os.getenv("BACKUP_CHANNEL_ID", "0") or 0)
BACKUP_INTERVAL_MIN = int(os.getenv("BACKUP_INTERVAL_MIN", "5") or 5)
BACKUP_KEEP = int(os.getenv("BACKUP_KEEP", "10") or 10)

# Moneda
CURRENCY = "🪙"
CURRENCY_NAME = "trobicoins"
STARTING_COINS = 500

# Colores (KIZUNA Cyberpunk)
COLOR_MAIN = 0x00C8FF     # Cian Neón KIZUNA
COLOR_OK = 0x2ECC71
COLOR_ERROR = 0xFF3C78   # Rosa Neón de Alerta KIZUNA
COLOR_INFO = 0x00C8FF

# Economía
DAILY_BASE = 200
DAILY_STREAK_BONUS = 25     # por día de racha
DAILY_STREAK_CAP = 30       # máximo de días que suman bonus
WORK_COOLDOWN = 3600        # 1 hora
WORK_MIN, WORK_MAX = 80, 220

# XP por mensajes
MSG_COOLDOWN = 60           # segundos entre mensajes que dan XP
MSG_XP_MIN, MSG_XP_MAX = 15, 25
MSG_COINS_MIN, MSG_COINS_MAX = 3, 8

# Apuestas
BET_MIN = 10
BET_MAX = 100_000
