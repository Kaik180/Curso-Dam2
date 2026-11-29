"""Capa de base de datos (SQLite) del bot."""
import os
import sqlite3
import time
from datetime import datetime, timedelta

import config
from data.quests import TRACKED_STATS, TZ, day_key


class Database:
    def __init__(self, path: str):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        self.conn = sqlite3.connect(path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA journal_mode=WAL")
        self._init_schema()
        self.prune_quest_data()
        self.prune_events()

    def _init_schema(self):
        self.conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                user_id    INTEGER PRIMARY KEY,
                coins      INTEGER NOT NULL DEFAULT 0,
                xp         INTEGER NOT NULL DEFAULT 0,
                level      INTEGER NOT NULL DEFAULT 0,
                bio        TEXT,
                color      TEXT,
                title      TEXT,
                badge      TEXT,
                daily_last TEXT,
                created_at REAL NOT NULL DEFAULT 0
            );
            CREATE TABLE IF NOT EXISTS stats (
                user_id INTEGER NOT NULL,
                key     TEXT    NOT NULL,
                value   INTEGER NOT NULL DEFAULT 0,
                PRIMARY KEY (user_id, key)
            );
            CREATE TABLE IF NOT EXISTS inventory (
                user_id INTEGER NOT NULL,
                item_id TEXT    NOT NULL,
                qty     INTEGER NOT NULL DEFAULT 0,
                PRIMARY KEY (user_id, item_id)
            );
            CREATE TABLE IF NOT EXISTS achievements (
                user_id     INTEGER NOT NULL,
                ach_id      TEXT    NOT NULL,
                unlocked_at REAL    NOT NULL,
                PRIMARY KEY (user_id, ach_id)
            );
            CREATE TABLE IF NOT EXISTS user_pets (
                pet_uid     INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id     INTEGER NOT NULL,
                species_id  TEXT    NOT NULL,
                nickname    TEXT,
                level       INTEGER NOT NULL DEFAULT 1,
                xp          INTEGER NOT NULL DEFAULT 0,
                held_item   TEXT,
                stars       INTEGER NOT NULL DEFAULT 0,
                extra_skill TEXT,
                team_slot   INTEGER NOT NULL DEFAULT 0,
                is_active   INTEGER NOT NULL DEFAULT 0,
                caught_at   REAL    NOT NULL DEFAULT 0
            );
            CREATE TABLE IF NOT EXISTS trobidex (
                user_id    INTEGER NOT NULL,
                species_id TEXT    NOT NULL,
                first_at   REAL    NOT NULL DEFAULT 0,
                PRIMARY KEY (user_id, species_id)
            );
            CREATE TABLE IF NOT EXISTS intros (
                user_id    INTEGER PRIMARY KEY,
                age        TEXT NOT NULL DEFAULT '',
                city       TEXT NOT NULL DEFAULT '',
                style      TEXT NOT NULL DEFAULT '',
                music      TEXT NOT NULL DEFAULT '',
                anime      TEXT NOT NULL DEFAULT '',
                game       TEXT NOT NULL DEFAULT '',
                quote      TEXT NOT NULL DEFAULT '',
                about      TEXT NOT NULL DEFAULT '',
                channel_id INTEGER NOT NULL DEFAULT 0,
                message_id INTEGER NOT NULL DEFAULT 0,
                updated_at REAL NOT NULL DEFAULT 0
            );
            CREATE TABLE IF NOT EXISTS daily_stats (
                user_id INTEGER NOT NULL,
                day     TEXT    NOT NULL,
                key     TEXT    NOT NULL,
                value   INTEGER NOT NULL DEFAULT 0,
                PRIMARY KEY (user_id, day, key)
            );
            CREATE TABLE IF NOT EXISTS quest_claims (
                user_id    INTEGER NOT NULL,
                period     TEXT    NOT NULL,
                period_key TEXT    NOT NULL,
                quest_id   TEXT    NOT NULL,
                claimed_at REAL    NOT NULL DEFAULT 0,
                PRIMARY KEY (user_id, period, period_key, quest_id)
            );
            CREATE TABLE IF NOT EXISTS settings (
                key   TEXT PRIMARY KEY,
                value TEXT NOT NULL DEFAULT ''
            );
            CREATE TABLE IF NOT EXISTS events (
                event_id    INTEGER PRIMARY KEY AUTOINCREMENT,
                title       TEXT    NOT NULL,
                description TEXT    NOT NULL DEFAULT '',
                place       TEXT    NOT NULL DEFAULT '',
                starts_at   REAL    NOT NULL,
                channel_id  INTEGER NOT NULL DEFAULT 0,
                message_id  INTEGER NOT NULL DEFAULT 0,
                host_id     INTEGER NOT NULL DEFAULT 0,
                role_id     INTEGER NOT NULL DEFAULT 0,
                state       TEXT    NOT NULL DEFAULT 'scheduled',
                created_at  REAL    NOT NULL DEFAULT 0
            );
            CREATE TABLE IF NOT EXISTS event_rsvp (
                event_id INTEGER NOT NULL,
                user_id  INTEGER NOT NULL,
                status   TEXT    NOT NULL,
                PRIMARY KEY (event_id, user_id)
            );
            CREATE TABLE IF NOT EXISTS processed_interactions (
                interaction_id INTEGER PRIMARY KEY,
                created_at     REAL NOT NULL
            );
            """
        )
        intro_cols = {r["name"] for r in self.conn.execute("PRAGMA table_info(intros)")}
        if "about" not in intro_cols:
            self.conn.execute("ALTER TABLE intros ADD COLUMN about TEXT NOT NULL DEFAULT ''")
        cols = {r["name"] for r in self.conn.execute("PRAGMA table_info(user_pets)")}
        if "held_item" not in cols:
            self.conn.execute("ALTER TABLE user_pets ADD COLUMN held_item TEXT")
        if "stars" not in cols:
            self.conn.execute("ALTER TABLE user_pets ADD COLUMN stars INTEGER NOT NULL DEFAULT 0")
        if "extra_skill" not in cols:
            self.conn.execute("ALTER TABLE user_pets ADD COLUMN extra_skill TEXT")
        if "team_slot" not in cols:
            self.conn.execute("ALTER TABLE user_pets ADD COLUMN team_slot INTEGER NOT NULL DEFAULT 0")
            self.conn.execute("UPDATE user_pets SET team_slot = 1 WHERE is_active = 1 AND team_slot = 0")
        self.conn.commit()

    # ------------------------------------------------------------------ users
    def ensure_user(self, uid: int):
        self.conn.execute(
            "INSERT OR IGNORE INTO users (user_id, coins, created_at) VALUES (?, ?, ?)",
            (uid, config.STARTING_COINS, time.time()),
        )
        self.conn.commit()

    def get_user(self, uid: int) -> dict:
        self.ensure_user(uid)
        row = self.conn.execute("SELECT * FROM users WHERE user_id = ?", (uid,)).fetchone()
        return dict(row)

    _PROFILE_FIELDS = {"bio", "color", "title", "badge", "daily_last"}

    def set_field(self, uid: int, field: str, value):
        if field not in self._PROFILE_FIELDS:
            raise ValueError(f"Campo no permitido: {field}")
        self.ensure_user(uid)
        self.conn.execute(f"UPDATE users SET {field} = ? WHERE user_id = ?", (value, uid))
        self.conn.commit()

    # ------------------------------------------------------------------ coins
    def get_coins(self, uid: int) -> int:
        return self.get_user(uid)["coins"]

    def add_coins(self, uid: int, amount: int):
        self.ensure_user(uid)
        self.conn.execute("UPDATE users SET coins = coins + ? WHERE user_id = ?", (int(amount), uid))
        self.conn.commit()

    def remove_coins(self, uid: int, amount: int) -> bool:
        """Resta monedas solo si hay saldo suficiente. Devuelve True si se pudo."""
        self.ensure_user(uid)
        cur = self.conn.execute(
            "UPDATE users SET coins = coins - ? WHERE user_id = ? AND coins >= ?",
            (int(amount), uid, int(amount)),
        )
        self.conn.commit()
        return cur.rowcount == 1

    # --------------------------------------------------------------------- xp
    @staticmethod
    def xp_needed(level: int) -> int:
        return 5 * level * level + 50 * level + 100

    def add_xp(self, uid: int, amount: int) -> tuple[int, int]:
        """Añade XP. Devuelve (nivel_actual, niveles_subidos)."""
        user = self.get_user(uid)
        xp, level = user["xp"] + int(amount), user["level"]
        gained = 0
        while xp >= self.xp_needed(level):
            xp -= self.xp_needed(level)
            level += 1
            gained += 1
        self.conn.execute("UPDATE users SET xp = ?, level = ? WHERE user_id = ?", (xp, level, uid))
        self.conn.commit()
        return level, gained

    # ------------------------------------------------------------------ stats
    def get_stat(self, uid: int, key: str) -> int:
        row = self.conn.execute(
            "SELECT value FROM stats WHERE user_id = ? AND key = ?", (uid, key)
        ).fetchone()
        return row["value"] if row else 0

    def incr_stat(self, uid: int, key: str, amount: int = 1):
        self.conn.execute(
            """INSERT INTO stats (user_id, key, value) VALUES (?, ?, ?)
               ON CONFLICT(user_id, key) DO UPDATE SET value = value + excluded.value""",
            (uid, key, int(amount)),
        )
        if key in TRACKED_STATS and amount > 0:  # para las misiones diarias/semanales
            self.conn.execute(
                """INSERT INTO daily_stats (user_id, day, key, value) VALUES (?, ?, ?, ?)
                   ON CONFLICT(user_id, day, key) DO UPDATE SET value = value + excluded.value""",
                (uid, day_key(), key, int(amount)),
            )
        self.conn.commit()

    def set_stat(self, uid: int, key: str, value: int):
        self.conn.execute(
            """INSERT INTO stats (user_id, key, value) VALUES (?, ?, ?)
               ON CONFLICT(user_id, key) DO UPDATE SET value = excluded.value""",
            (uid, key, int(value)),
        )
        self.conn.commit()

    def max_stat(self, uid: int, key: str, value: int):
        self.conn.execute(
            """INSERT INTO stats (user_id, key, value) VALUES (?, ?, ?)
               ON CONFLICT(user_id, key) DO UPDATE SET value = MAX(value, excluded.value)""",
            (uid, key, int(value)),
        )
        self.conn.commit()

    def get_stats(self, uid: int) -> dict:
        user = self.get_user(uid)
        stats = {r["key"]: r["value"] for r in self.conn.execute(
            "SELECT key, value FROM stats WHERE user_id = ?", (uid,)
        )}
        stats["coins"] = user["coins"]
        stats["level"] = user["level"]
        dex_row = self.conn.execute(
            "SELECT COUNT(*) AS c FROM trobidex WHERE user_id = ?", (uid,)
        ).fetchone()
        stats["trobidex"] = dex_row["c"] if dex_row else 0
        return stats

    # -------------------------------------------------------------- inventory
    def get_inventory(self, uid: int) -> dict:
        return {r["item_id"]: r["qty"] for r in self.conn.execute(
            "SELECT item_id, qty FROM inventory WHERE user_id = ? AND qty > 0", (uid,)
        )}

    def item_qty(self, uid: int, item_id: str) -> int:
        row = self.conn.execute(
            "SELECT qty FROM inventory WHERE user_id = ? AND item_id = ?", (uid, item_id)
        ).fetchone()
        return row["qty"] if row else 0

    def add_item(self, uid: int, item_id: str, qty: int = 1):
        self.conn.execute(
            """INSERT INTO inventory (user_id, item_id, qty) VALUES (?, ?, ?)
               ON CONFLICT(user_id, item_id) DO UPDATE SET qty = qty + excluded.qty""",
            (uid, item_id, int(qty)),
        )
        self.conn.commit()

    def remove_item(self, uid: int, item_id: str, qty: int = 1) -> bool:
        cur = self.conn.execute(
            "UPDATE inventory SET qty = qty - ? WHERE user_id = ? AND item_id = ? AND qty >= ?",
            (int(qty), uid, item_id, int(qty)),
        )
        self.conn.execute("DELETE FROM inventory WHERE qty <= 0")
        self.conn.commit()
        return cur.rowcount == 1

    # ----------------------------------------------------------- achievements
    def get_achievements(self, uid: int) -> dict:
        return {r["ach_id"]: r["unlocked_at"] for r in self.conn.execute(
            "SELECT ach_id, unlocked_at FROM achievements WHERE user_id = ?", (uid,)
        )}

    def unlock_achievement(self, uid: int, ach_id: str) -> bool:
        cur = self.conn.execute(
            "INSERT OR IGNORE INTO achievements (user_id, ach_id, unlocked_at) VALUES (?, ?, ?)",
            (uid, ach_id, time.time()),
        )
        self.conn.commit()
        return cur.rowcount == 1

    # ------------------------------------------------------------ leaderboard
    def leaderboard(self, kind: str, limit: int = 10) -> list[dict]:
        bot_uid = int(config.APPLICATION_ID or 0)
        if kind == "nivel":
            sql = "SELECT user_id, level, xp, coins FROM users WHERE user_id != ? ORDER BY level DESC, xp DESC LIMIT ?"
        else:
            sql = "SELECT user_id, level, xp, coins FROM users WHERE user_id != ? ORDER BY coins DESC LIMIT ?"
        return [dict(r) for r in self.conn.execute(sql, (bot_uid, limit))]

    def coin_rank(self, uid: int) -> int:
        self.ensure_user(uid)
        bot_uid = int(config.APPLICATION_ID or 0)
        row = self.conn.execute(
            "SELECT COUNT(*) + 1 AS pos FROM users WHERE user_id != ? AND coins > (SELECT coins FROM users WHERE user_id = ?)",
            (bot_uid, uid),
        ).fetchone()
        return row["pos"]

    # --------------------------------------------------------- pets / trobidex
    def register_trobidex(self, uid: int, species_id: str) -> bool:
        cur = self.conn.execute(
            "INSERT OR IGNORE INTO trobidex (user_id, species_id, first_at) VALUES (?, ?, ?)",
            (uid, species_id, time.time()),
        )
        self.conn.commit()
        return cur.rowcount == 1

    def get_trobidex(self, uid: int) -> set[str]:
        return {
            r["species_id"]
            for r in self.conn.execute("SELECT species_id FROM trobidex WHERE user_id = ?", (uid,))
        }

    def add_pet(self, uid: int, species_id: str, level: int = 1) -> tuple[dict, bool]:
        self.ensure_user(uid)
        has_active = self.get_active_pet(uid) is not None
        is_active = 0 if has_active else 1
        cur = self.conn.execute(
            """INSERT INTO user_pets (user_id, species_id, level, xp, is_active, caught_at)
               VALUES (?, ?, ?, 0, ?, ?)""",
            (uid, species_id, int(level), is_active, time.time()),
        )
        pet_uid = cur.lastrowid
        self.conn.commit()
        is_new_dex = self.register_trobidex(uid, species_id)
        return self.get_pet(uid, pet_uid), is_new_dex

    def get_pets(self, uid: int) -> list[dict]:
        return [
            dict(r)
            for r in self.conn.execute(
                "SELECT * FROM user_pets WHERE user_id = ? ORDER BY is_active DESC, stars DESC, level DESC, pet_uid ASC",
                (uid,),
            )
        ]

    def get_pet(self, uid: int, pet_uid: int) -> dict | None:
        row = self.conn.execute(
            "SELECT * FROM user_pets WHERE user_id = ? AND pet_uid = ?",
            (uid, int(pet_uid)),
        ).fetchone()
        return dict(row) if row else None

    def get_active_pet(self, uid: int) -> dict | None:
        row = self.conn.execute(
            "SELECT * FROM user_pets WHERE user_id = ? AND is_active = 1 LIMIT 1",
            (uid,),
        ).fetchone()
        if not row:
            row = self.conn.execute(
                "SELECT * FROM user_pets WHERE user_id = ? ORDER BY stars DESC, level DESC, pet_uid ASC LIMIT 1",
                (uid,),
            ).fetchone()
            if row:
                self.set_active_pet(uid, row["pet_uid"])
                return dict(row) | {"is_active": 1}
        return dict(row) if row else None

    def set_active_pet(self, uid: int, pet_uid: int) -> bool:
        pet = self.get_pet(uid, pet_uid)
        if not pet:
            return False
        self.conn.execute("UPDATE user_pets SET is_active = 0 WHERE user_id = ?", (uid,))
        self.conn.execute("UPDATE user_pets SET team_slot = 0 WHERE user_id = ? AND team_slot = 1", (uid,))
        self.conn.execute(
            "UPDATE user_pets SET is_active = 1, team_slot = 1 WHERE user_id = ? AND pet_uid = ?",
            (uid, int(pet_uid)),
        )
        self.conn.commit()
        return True

    def set_team_slot(self, uid: int, slot: int, pet_uid: int | None) -> bool:
        if slot not in (1, 2, 3):
            return False
        if pet_uid is not None:
            pet = self.get_pet(uid, pet_uid)
            if not pet:
                return False
            self.conn.execute(
                "UPDATE user_pets SET team_slot = 0, is_active = CASE WHEN team_slot = 1 THEN 0 ELSE is_active END WHERE user_id = ? AND (team_slot = ? OR pet_uid = ?)",
                (uid, int(slot), int(pet_uid)),
            )
            is_act = 1 if slot == 1 else 0
            if slot == 1:
                self.conn.execute("UPDATE user_pets SET is_active = 0 WHERE user_id = ?", (uid,))
            self.conn.execute(
                "UPDATE user_pets SET team_slot = ?, is_active = CASE WHEN ? = 1 THEN 1 ELSE is_active END WHERE user_id = ? AND pet_uid = ?",
                (int(slot), is_act, uid, int(pet_uid)),
            )
        else:
            if slot == 1:
                return False
            self.conn.execute(
                "UPDATE user_pets SET team_slot = 0 WHERE user_id = ? AND team_slot = ?",
                (uid, int(slot)),
            )
        self.conn.commit()
        return True

    def get_team(self, uid: int, auto_fill: bool = True) -> list[dict]:
        """Devuelve el equipo de hasta 3 Trobimons del usuario ordenado por puesto (1, 2, 3)."""
        all_pets = self.get_pets(uid)
        if not all_pets:
            return []
        by_slot: dict[int, dict] = {}
        for p in all_pets:
            s = int(p.get("team_slot") or 0)
            if s in (1, 2, 3) and s not in by_slot:
                by_slot[s] = p
        if 1 not in by_slot:
            active = self.get_active_pet(uid)
            if active:
                by_slot[1] = active
        if auto_fill:
            used_ids = {p["pet_uid"] for p in by_slot.values()}
            for s in (1, 2, 3):
                if s not in by_slot:
                    for p in all_pets:
                        if p["pet_uid"] not in used_ids:
                            by_slot[s] = p
                            used_ids.add(p["pet_uid"])
                            break
        return [by_slot[s] for s in (1, 2, 3) if s in by_slot]

    def rename_pet(self, uid: int, pet_uid: int, nickname: str | None):
        self.conn.execute(
            "UPDATE user_pets SET nickname = ? WHERE user_id = ? AND pet_uid = ?",
            (nickname, uid, int(pet_uid)),
        )
        self.conn.commit()

    def update_pet(self, uid: int, pet_uid: int, species_id: str, level: int, xp: int):
        self.conn.execute(
            "UPDATE user_pets SET species_id = ?, level = ?, xp = ? WHERE user_id = ? AND pet_uid = ?",
            (species_id, int(level), int(xp), uid, int(pet_uid)),
        )
        self.conn.commit()

    def set_pet_item(self, uid: int, pet_uid: int, item_id: str | None):
        self.conn.execute(
            "UPDATE user_pets SET held_item = ? WHERE user_id = ? AND pet_uid = ?",
            (item_id, uid, int(pet_uid)),
        )
        self.conn.commit()

    def set_pet_stars(self, uid: int, pet_uid: int, stars: int):
        self.conn.execute(
            "UPDATE user_pets SET stars = ? WHERE user_id = ? AND pet_uid = ?",
            (int(stars), uid, int(pet_uid)),
        )
        self.conn.commit()

    def set_pet_extra_skill(self, uid: int, pet_uid: int, skill_id: str | None):
        self.conn.execute(
            "UPDATE user_pets SET extra_skill = ? WHERE user_id = ? AND pet_uid = ?",
            (skill_id, uid, int(pet_uid)),
        )
        self.conn.commit()

    def delete_pet(self, uid: int, pet_uid: int) -> bool:
        cur = self.conn.execute(
            "DELETE FROM user_pets WHERE user_id = ? AND pet_uid = ?",
            (uid, int(pet_uid)),
        )
        self.conn.commit()
        return cur.rowcount == 1

    def transfer_pet(self, from_uid: int, to_uid: int, pet_uid: int) -> bool:
        self.ensure_user(to_uid)
        cur = self.conn.execute(
            "UPDATE user_pets SET user_id = ?, is_active = 0, team_slot = 0 WHERE user_id = ? AND pet_uid = ?",
            (to_uid, from_uid, int(pet_uid)),
        )
        self.conn.commit()
        if cur.rowcount == 1:
            row = self.get_pet(to_uid, pet_uid)
            if row:
                self.register_trobidex(to_uid, row["species_id"])
            return True
        return False

    # ------------------------------------------------------------ ajustes
    def get_setting(self, key: str, default: str = "") -> str:
        row = self.conn.execute("SELECT value FROM settings WHERE key = ?", (key,)).fetchone()
        return row["value"] if row else default

    def set_setting(self, key: str, value) -> None:
        self.conn.execute(
            "INSERT INTO settings (key, value) VALUES (?, ?) ON CONFLICT(key) DO UPDATE SET value = excluded.value",
            (key, str(value)),
        )
        self.conn.commit()

    # ------------------------------------------------------------- eventos
    def create_event(self, title: str, description: str, place: str, starts_at: float, host_id: int,
                     channel_id: int = 0, role_id: int = 0) -> int:
        cur = self.conn.execute(
            """INSERT INTO events (title, description, place, starts_at, host_id, channel_id, role_id, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (title, description, place, starts_at, host_id, channel_id, role_id, time.time()),
        )
        self.conn.commit()
        return cur.lastrowid

    def get_event(self, event_id: int) -> dict | None:
        row = self.conn.execute("SELECT * FROM events WHERE event_id = ?", (int(event_id),)).fetchone()
        return dict(row) if row else None

    def set_event_message(self, event_id: int, channel_id: int, message_id: int):
        self.conn.execute("UPDATE events SET channel_id = ?, message_id = ? WHERE event_id = ?",
                          (channel_id, message_id, int(event_id)))
        self.conn.commit()

    def set_event_state(self, event_id: int, state: str):
        self.conn.execute("UPDATE events SET state = ? WHERE event_id = ?", (state, int(event_id)))
        self.conn.commit()

    def active_events(self) -> list[dict]:
        """Eventos que aún hay que vigilar (recordatorios, inicio, cierre)."""
        rows = self.conn.execute(
            "SELECT * FROM events WHERE state IN ('scheduled', 'reminded', 'live') ORDER BY starts_at"
        )
        return [dict(r) for r in rows]

    def set_rsvp(self, event_id: int, uid: int, status: str | None):
        """status: 'yes' | 'maybe' | 'no' | None (quitar). Devuelve nada."""
        if status is None:
            self.conn.execute("DELETE FROM event_rsvp WHERE event_id = ? AND user_id = ?", (int(event_id), uid))
        else:
            self.conn.execute(
                """INSERT INTO event_rsvp (event_id, user_id, status) VALUES (?, ?, ?)
                   ON CONFLICT(event_id, user_id) DO UPDATE SET status = excluded.status""",
                (int(event_id), uid, status),
            )
        self.conn.commit()

    def get_rsvp(self, event_id: int, uid: int) -> str | None:
        row = self.conn.execute("SELECT status FROM event_rsvp WHERE event_id = ? AND user_id = ?",
                                (int(event_id), uid)).fetchone()
        return row["status"] if row else None

    def event_rsvps(self, event_id: int) -> dict[str, list[int]]:
        out = {"yes": [], "maybe": [], "no": []}
        for r in self.conn.execute("SELECT user_id, status FROM event_rsvp WHERE event_id = ? ORDER BY rowid",
                                   (int(event_id),)):
            out.setdefault(r["status"], []).append(r["user_id"])
        return out

    def prune_events(self, keep_days: int = 60):
        cutoff = time.time() - keep_days * 86400
        ids = [r["event_id"] for r in self.conn.execute(
            "SELECT event_id FROM events WHERE state IN ('done', 'cancelled') AND starts_at < ?", (cutoff,))]
        for eid in ids:
            self.conn.execute("DELETE FROM event_rsvp WHERE event_id = ?", (eid,))
            self.conn.execute("DELETE FROM events WHERE event_id = ?", (eid,))
        self.conn.commit()

    def tradeable_pets(self, uid: int) -> list[dict]:
        """Mascotas que se pueden intercambiar: ni compañero activo ni en el equipo."""
        return [p for p in self.get_pets(uid) if not p["is_active"] and not p["team_slot"]]

    def trade_problem(self, a: int, b: int, a_pet: int | None, b_pet: int | None,
                      a_coins: int = 0, b_coins: int = 0) -> str | None:
        """Comprueba si el intercambio es posible. Devuelve el motivo si no lo es."""
        if a == b:
            return "No puedes intercambiar contigo mismo."
        self.ensure_user(a)
        self.ensure_user(b)
        for uid, pet_uid in ((a, a_pet), (b, b_pet)):
            if pet_uid is None:
                continue
            row = self.get_pet(uid, pet_uid)
            if row is None:
                return f"<@{uid}> ya no tiene ese Trobimon."
            if row["is_active"] or row["team_slot"]:
                return f"<@{uid}> tiene ese Trobimon en su equipo o como compañero activo."
            if len(self.get_pets(uid)) <= 1:
                return f"<@{uid}> no puede quedarse sin Trobimons."
        for uid, coins in ((a, a_coins), (b, b_coins)):
            if coins < 0 or self.get_coins(uid) < coins:
                return f"<@{uid}> no tiene monedas suficientes."
        return None

    def execute_trade(self, a: int, b: int, a_pet: int | None, b_pet: int | None,
                      a_coins: int = 0, b_coins: int = 0) -> str | None:
        """Intercambio atómico entre `a` y `b` (a da a_pet+a_coins; b da b_pet+b_coins).

        Devuelve None si salió bien o el motivo del fallo (en ese caso no cambia nada).
        Los objetos y habilidades equipados vuelven al inventario de su dueño anterior.
        """
        problem = self.trade_problem(a, b, a_pet, b_pet, a_coins, b_coins)
        if problem:
            return problem
        pets = {uid: self.get_pet(uid, pet_uid) for uid, pet_uid in ((a, a_pet), (b, b_pet)) if pet_uid is not None}
        try:
            for uid, other in ((a, b), (b, a)):
                row = pets.get(uid)
                if not row:
                    continue
                for it in (row["held_item"], row["extra_skill"]):
                    if it:
                        self.conn.execute(
                            """INSERT INTO inventory (user_id, item_id, qty) VALUES (?, ?, 1)
                               ON CONFLICT(user_id, item_id) DO UPDATE SET qty = qty + 1""",
                            (uid, it),
                        )
                self.conn.execute(
                    """UPDATE user_pets SET user_id = ?, is_active = 0, team_slot = 0,
                       held_item = NULL, extra_skill = NULL WHERE user_id = ? AND pet_uid = ?""",
                    (other, uid, row["pet_uid"]),
                )
                self.conn.execute(
                    "INSERT OR IGNORE INTO trobidex (user_id, species_id, first_at) VALUES (?, ?, ?)",
                    (other, row["species_id"], time.time()),
                )
            for uid, other, coins in ((a, b, a_coins), (b, a, b_coins)):
                if coins:
                    self.conn.execute("UPDATE users SET coins = coins - ? WHERE user_id = ?", (coins, uid))
                    self.conn.execute("UPDATE users SET coins = coins + ? WHERE user_id = ?", (coins, other))
            self.conn.commit()
        except Exception:
            self.conn.rollback()
            raise
        return None

    # ------------------------------------------------------------ presentaciones
    INTRO_FIELDS = ("age", "city", "style", "music", "anime", "game", "quote", "about")

    def get_intro(self, uid: int) -> dict:
        """Devuelve la tarjeta de presentación guardada (vacía si no existe)."""
        row = self.conn.execute("SELECT * FROM intros WHERE user_id = ?", (uid,)).fetchone()
        if row:
            return dict(row)
        return {"user_id": uid, **{f: "" for f in self.INTRO_FIELDS}, "channel_id": 0, "message_id": 0, "updated_at": 0}

    def save_intro(self, uid: int, **fields):
        """Crea o actualiza solo los campos indicados (age, city, style, music, anime, game, quote, about)."""
        clean = {k: str(v).strip() for k, v in fields.items() if k in self.INTRO_FIELDS}
        self.conn.execute("INSERT OR IGNORE INTO intros (user_id) VALUES (?)", (uid,))
        if clean:
            sets = ", ".join(f"{k} = ?" for k in clean)
            self.conn.execute(
                f"UPDATE intros SET {sets}, updated_at = ? WHERE user_id = ?",
                (*clean.values(), time.time(), uid),
            )
        self.conn.commit()

    def set_intro_message(self, uid: int, channel_id: int, message_id: int):
        self.conn.execute("INSERT OR IGNORE INTO intros (user_id) VALUES (?)", (uid,))
        self.conn.execute(
            "UPDATE intros SET channel_id = ?, message_id = ? WHERE user_id = ?",
            (int(channel_id), int(message_id), uid),
        )
        self.conn.commit()

    # ------------------------------------------------------------- misiones
    def period_stats(self, uid: int, days: list[str]) -> dict:
        """Suma de cada estadística registrada en los días indicados."""
        marks = ",".join("?" * len(days))
        rows = self.conn.execute(
            f"SELECT key, SUM(value) AS v FROM daily_stats WHERE user_id = ? AND day IN ({marks}) GROUP BY key",
            (uid, *days),
        )
        return {r["key"]: r["v"] for r in rows}

    def claimed_quests(self, uid: int, period: str, period_key: str) -> set:
        rows = self.conn.execute(
            "SELECT quest_id FROM quest_claims WHERE user_id = ? AND period = ? AND period_key = ?",
            (uid, period, period_key),
        )
        return {r["quest_id"] for r in rows}

    def claim_quest(self, uid: int, period: str, period_key: str, quest_id: str) -> bool:
        """Marca la misión como cobrada. True solo la primera vez (atómico)."""
        cur = self.conn.execute(
            "INSERT OR IGNORE INTO quest_claims (user_id, period, period_key, quest_id, claimed_at) VALUES (?, ?, ?, ?, ?)",
            (uid, period, period_key, quest_id, time.time()),
        )
        self.conn.commit()
        return cur.rowcount == 1

    def prune_quest_data(self, keep_days: int = 21):
        """Borra contadores diarios y cobros antiguos para que las tablas no crezcan sin límite."""
        cutoff = day_key(datetime.now(TZ) - timedelta(days=keep_days))
        self.conn.execute("DELETE FROM daily_stats WHERE day < ?", (cutoff,))
        self.conn.execute("DELETE FROM quest_claims WHERE claimed_at < ?", (time.time() - 60 * 86400,))
        self.conn.commit()

    def claim_interaction(self, interaction_id: int) -> bool:
        """Garantiza atómicamente que cada interacción de Discord se procese exactamente 1 sola vez."""
        now = time.time()
        cur = self.conn.execute(
            "INSERT OR IGNORE INTO processed_interactions (interaction_id, created_at) VALUES (?, ?)",
            (int(interaction_id), now),
        )
        if int(interaction_id) % 50 == 0:
            self.conn.execute("DELETE FROM processed_interactions WHERE created_at < ?", (now - 600,))
        self.conn.commit()
        return cur.rowcount == 1
