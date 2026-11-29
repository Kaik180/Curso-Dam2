"""Misiones diarias y semanales (/misiones)."""
import asyncio

import discord
from discord import app_commands
from discord.ext import commands

import config
from cards import _int_to_rgb, render_quests_card
from data import quests as Q
from utils import check_achievements, fmt, multiplier, user_color

ACCENT_DEFAULT = (255, 150, 40)


class QuestView(discord.ui.View):
    def __init__(self, cog: "Quests", owner_id: int, claimable: int):
        super().__init__(timeout=300)
        self.cog = cog
        self.owner_id = owner_id
        self.claim_btn.disabled = claimable == 0
        self.claim_btn.label = f"Reclamar recompensas ({claimable})" if claimable else "Nada que reclamar"

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if interaction.user.id != self.owner_id:
            await interaction.response.send_message("Estas son las misiones de otra persona. Usa `/misiones`.", ephemeral=True)
            return False
        return True

    @discord.ui.button(label="Reclamar recompensas", emoji="🎁", style=discord.ButtonStyle.success)
    async def claim_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.defer()
        summary = self.cog.claim_all(interaction.user.id)
        embed, file, claimable = await self.cog.build(interaction.user, summary)
        await interaction.edit_original_response(
            embed=embed, attachments=[file], view=QuestView(self.cog, self.owner_id, claimable)
        )
        await check_achievements(self.cog.bot, interaction.user, interaction.channel)


class Quests(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.db = bot.db

    # ------------------------------------------------------------- lógica
    def state(self, uid: int) -> dict:
        day, week = Q.day_key(), Q.week_key()
        d_stats = self.db.period_stats(uid, [day])
        w_stats = self.db.period_stats(uid, Q.week_days())
        d_claimed = self.db.claimed_quests(uid, "d", day)
        w_claimed = self.db.claimed_quests(uid, "w", week)
        daily = [dict(q, progress=d_stats.get(q["stat"], 0), claimed=q["id"] in d_claimed) for q in Q.daily_quests(day)]
        weekly = [dict(q, progress=w_stats.get(q["stat"], 0), claimed=q["id"] in w_claimed) for q in Q.weekly_quests(week)]
        return {"day": day, "week": week, "daily": daily, "weekly": weekly,
                "d_bonus_claimed": "bonus" in d_claimed, "w_bonus_claimed": "bonus" in w_claimed}

    @staticmethod
    def _claimable(quests_: list) -> int:
        return sum(1 for q in quests_ if q["progress"] >= q["goal"] and not q["claimed"])

    def claimable_count(self, st: dict) -> int:
        n = self._claimable(st["daily"]) + self._claimable(st["weekly"])
        if all(q["progress"] >= q["goal"] for q in st["daily"]) and not st["d_bonus_claimed"]:
            n += 1
        if all(q["progress"] >= q["goal"] for q in st["weekly"]) and not st["w_bonus_claimed"]:
            n += 1
        return n

    def claim_all(self, uid: int) -> dict:
        """Cobra todo lo completado (cada misión solo una vez). Devuelve un resumen."""
        st = self.state(uid)
        coins, lines, boxes = 0, [], 0
        for period, key, qs, bonus_coins, bonus_done in (
            ("d", st["day"], st["daily"], Q.DAILY_BONUS_COINS, st["d_bonus_claimed"]),
            ("w", st["week"], st["weekly"], Q.WEEKLY_BONUS_COINS, st["w_bonus_claimed"]),
        ):
            for q in qs:
                if q["progress"] >= q["goal"] and self.db.claim_quest(uid, period, key, q["id"]):
                    coins += q["reward"]
                    lines.append(f"✅ {q['text']} · +{q['reward']}")
            if all(q["progress"] >= q["goal"] for q in qs) and not bonus_done \
                    and self.db.claim_quest(uid, period, key, "bonus"):
                coins += bonus_coins
                lines.append(f"🎉 ¡Todas las {'diarias' if period == 'd' else 'semanales'} completadas! · +{bonus_coins}")
                if period == "w":
                    self.db.add_item(uid, Q.WEEKLY_BONUS_ITEM, 1)
                    boxes += 1
        if coins:
            coins *= multiplier(self.db, uid, "coins")
            self.db.add_coins(uid, coins)
        return {"coins": coins, "boxes": boxes, "lines": lines}

    async def build(self, member: discord.abc.User, summary: dict | None = None):
        st = self.state(member.id)
        col = user_color(self.db, member.id, default=-1)
        accent = _int_to_rgb(col) if col >= 0 else ACCENT_DEFAULT
        file, url = await asyncio.to_thread(
            render_quests_card, member.display_name, st["daily"], st["weekly"],
            Q.DAILY_BONUS_COINS, Q.WEEKLY_BONUS_COINS, accent,
        )
        embed = discord.Embed(color=col if col >= 0 else config.COLOR_MAIN)
        if summary and summary["lines"]:
            extra = f"\n🎁 +1 **Caja Rara**" if summary["boxes"] else ""
            embed.description = (
                f"### 🎉 ¡Recompensas cobradas!\n" + "\n".join(summary["lines"])
                + f"\n\nTotal: {fmt(summary['coins'])}{extra}"
            )
        else:
            embed.description = (
                f"Diarias: se reinician <t:{Q.next_day_ts()}:R> · Semanales: <t:{Q.next_week_ts()}:R>\n"
                "-# Cobra las misiones completadas antes del reinicio o se pierden."
            )
        embed.set_image(url=url)
        return embed, file, self.claimable_count(self.state(member.id))

    # ------------------------------------------------------------ comando
    @app_commands.command(name="misiones", description="Tus misiones diarias y semanales con premios 📜")
    async def misiones(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True)
        self.db.ensure_user(interaction.user.id)
        embed, file, claimable = await self.build(interaction.user)
        await interaction.followup.send(
            embed=embed, file=file, view=QuestView(self, interaction.user.id, claimable), ephemeral=True
        )


async def setup(bot):
    await bot.add_cog(Quests(bot))
