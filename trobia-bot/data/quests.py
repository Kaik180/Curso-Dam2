"""Misiones diarias y semanales.

Cada misión mide una estadística (`stat`) acumulada durante el día o la semana
(zona horaria de Madrid). Las misiones de cada periodo se eligen al azar, pero con
una semilla fija por fecha: todo el mundo tiene las mismas y no hace falta guardarlas.
"""
import random
from datetime import date, datetime, timedelta, timezone

try:
    from zoneinfo import ZoneInfo
    TZ = ZoneInfo("Europe/Madrid")
except Exception:  # sin base de datos de zonas horarias: UTC+1 fijo
    TZ = timezone(timedelta(hours=1))

# (id, estadística, icono, texto singular, texto plural, [(objetivo, recompensa), ...])
DAILY_POOL = [
    ("msgs",   "messages",        "note",    "Envía {n} mensaje",              "Envía {n} mensajes",              [(15, 150), (30, 250), (50, 400)]),
    ("work",   "works",           "coin",    "Trabaja {n} vez con /trabajar",  "Trabaja {n} veces con /trabajar", [(1, 120), (2, 220)]),
    ("daily",  "daily_count",     "star",    "Reclama tu /diario",             "Reclama tu /diario",              [(1, 100)]),
    ("catch",  "pets_caught",     "paw",     "Captura {n} Trobimon",           "Captura {n} Trobimons",           [(1, 200), (2, 300), (3, 450)]),
    ("battle", "pet_battles_won", "sword",   "Gana {n} combate de mascotas",   "Gana {n} combates de mascotas",   [(1, 250), (2, 400), (3, 600)]),
    ("play",   "games_played",    "gamepad", "Juega {n} partida con apuesta",  "Juega {n} partidas con apuesta",  [(3, 150), (5, 250)]),
    ("win",    "games_won",       "trophy",  "Gana {n} partida con apuesta",   "Gana {n} partidas con apuesta",   [(1, 200), (2, 350)]),
    ("trivia", "trivia_correct",  "book",    "Acierta {n} pregunta de /trivia", "Acierta {n} preguntas de /trivia", [(1, 150), (2, 250), (3, 350)]),
    ("box",    "boxes_opened",    "diamond", "Abre {n} caja",                  "Abre {n} cajas",                  [(1, 200), (2, 350)]),
    ("guess",  "guesses_won",     "sparkle", "Gana {n} /adivina",              "Gana {n} /adivina",               [(1, 200)]),
]

WEEKLY_POOL = [
    ("msgs",   "messages",        "note",    "Envía {n} mensajes",                "Envía {n} mensajes",                [(150, 800), (300, 1500)]),
    ("work",   "works",           "coin",    "Trabaja {n} veces con /trabajar",   "Trabaja {n} veces con /trabajar",   [(8, 900), (15, 1500)]),
    ("daily",  "daily_count",     "star",    "Reclama el /diario {n} días",       "Reclama el /diario {n} días",       [(5, 900), (7, 1400)]),
    ("catch",  "pets_caught",     "paw",     "Captura {n} Trobimons",             "Captura {n} Trobimons",             [(8, 1200), (15, 2200)]),
    ("battle", "pet_battles_won", "sword",   "Gana {n} combates de mascotas",     "Gana {n} combates de mascotas",     [(5, 1200), (10, 2200)]),
    ("win",    "games_won",       "trophy",  "Gana {n} partidas con apuesta",     "Gana {n} partidas con apuesta",     [(8, 1100), (15, 2000)]),
    ("trivia", "trivia_correct",  "book",    "Acierta {n} preguntas de /trivia",  "Acierta {n} preguntas de /trivia",  [(8, 1000), (15, 1800)]),
    ("box",    "boxes_opened",    "diamond", "Abre {n} cajas",                    "Abre {n} cajas",                    [(5, 1200), (10, 2200)]),
]

DAILY_COUNT = 3
WEEKLY_COUNT = 3
DAILY_BONUS_COINS = 300
WEEKLY_BONUS_COINS = 1000
WEEKLY_BONUS_ITEM = "caja_rara"

# Estadísticas que hay que registrar día a día (las usa Database.incr_stat).
TRACKED_STATS = frozenset(q[1] for q in DAILY_POOL + WEEKLY_POOL)


def now() -> datetime:
    return datetime.now(TZ)


def day_key(dt: datetime | None = None) -> str:
    return (dt or now()).strftime("%Y-%m-%d")


def week_start(dt: datetime | None = None) -> date:
    d = (dt or now()).date()
    return d - timedelta(days=d.weekday())


def week_key(dt: datetime | None = None) -> str:
    return week_start(dt).isoformat()


def week_days(dt: datetime | None = None) -> list[str]:
    start = week_start(dt)
    return [(start + timedelta(days=i)).isoformat() for i in range(7)]


def next_day_ts(dt: datetime | None = None) -> int:
    dt = dt or now()
    nxt = datetime.combine(dt.date() + timedelta(days=1), datetime.min.time(), tzinfo=TZ)
    return int(nxt.timestamp())


def next_week_ts(dt: datetime | None = None) -> int:
    dt = dt or now()
    nxt = datetime.combine(week_start(dt) + timedelta(days=7), datetime.min.time(), tzinfo=TZ)
    return int(nxt.timestamp())


def _pick(pool, count: int, seed: str, prefix: str) -> list[dict]:
    rng = random.Random(seed)
    quests = []
    for qid, stat, icon, one, many, tiers in rng.sample(pool, count):
        goal, reward = rng.choice(tiers)
        quests.append({
            "id": f"{prefix}:{qid}", "stat": stat, "icon": icon, "goal": goal, "reward": reward,
            "text": (one if goal == 1 else many).format(n=goal),
        })
    return quests


def daily_quests(day: str | None = None) -> list[dict]:
    day = day or day_key()
    return _pick(DAILY_POOL, DAILY_COUNT, f"daily:{day}", "d")


def weekly_quests(week: str | None = None) -> list[dict]:
    week = week or week_key()
    return _pick(WEEKLY_POOL, WEEKLY_COUNT, f"weekly:{week}", "w")
