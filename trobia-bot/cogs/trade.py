"""Intercambio de Trobimons y monedas entre usuarios (/intercambio)."""
import asyncio
from typing import Optional

import discord
from discord import app_commands
from discord.ext import commands

import config
from cards import render_trade_banner
from data.creatures import CREATURES
from utils import check_achievements, error_embed, fmt

PROPOSAL_TTL = 300  # segundos


def pet_label(pet: dict) -> str:
    sp = CREATURES[pet["species_id"]]
    stars = f" ★{pet['stars']}" if pet.get("stars") else ""
    name = pet.get("nickname") or sp["name"]
    return f"{sp['emoji']} {name} · Nv {pet['level']}{stars} · #{pet['pet_uid']}"


def side_text(db, uid: int, pet_uid: Optional[int], coins: int) -> str:
    parts = []
    if pet_uid is not None:
        pet = db.get_pet(uid, pet_uid)
        if pet:
            parts.append(pet_label(pet))
    if coins:
        parts.append(fmt(coins))
    return "\n".join(parts) or "*Nada (es un regalo)*"


class TradeView(discord.ui.View):
    def __init__(self, cog: "Trade", proposer: discord.Member, target: discord.Member, offer: dict, ask: dict):
        super().__init__(timeout=PROPOSAL_TTL)
        self.cog, self.proposer, self.target = cog, proposer, target
        self.offer, self.ask = offer, ask          # {"pet": uid|None, "coins": int}
        self.message: Optional[discord.Message] = None
        self.finished = False

    # ------------------------------------------------------------ utilidades
    def _close(self):
        self.finished = True
        if self.cog.pending.get(self.proposer.id) is self:
            del self.cog.pending[self.proposer.id]
        self.stop()
        for child in self.children:
            child.disabled = True

    def _embed(self, title: str, color: int, note: str = "") -> discord.Embed:
        db = self.cog.db
        embed = discord.Embed(title=title, color=color)
        embed.description = (note + "\n\n" if note else "") + (
            f"**{self.proposer.display_name}** da:\n{side_text(db, self.proposer.id, self.offer['pet'], self.offer['coins'])}\n\n"
            f"**{self.target.display_name}** da:\n{side_text(db, self.target.id, self.ask['pet'], self.ask['coins'])}"
        )
        embed.set_image(url="attachment://intercambio.jpg")
        return embed

    async def _finish(self, interaction: discord.Interaction, title: str, color: int, note: str):
        self._close()
        await interaction.response.edit_message(embed=self._embed(title, color, note), content=None, view=self)

    async def on_timeout(self):
        if self.finished:
            return
        self._close()
        if self.message:
            try:
                await self.message.edit(embed=self._embed("⌛ Propuesta caducada", 0x95A5A6,
                                                          "Nadie respondió a tiempo. No se ha movido nada."),
                                        content=None, view=self)
            except discord.HTTPException:
                pass

    # --------------------------------------------------------------- botones
    @discord.ui.button(label="Aceptar", emoji="🤝", style=discord.ButtonStyle.success)
    async def accept(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.target.id:
            await interaction.response.send_message(
                embed=error_embed(f"Solo {self.target.mention} puede aceptar este trato."), ephemeral=True)
            return
        if self.finished:
            await interaction.response.send_message(embed=error_embed("Esta propuesta ya terminó."), ephemeral=True)
            return
        db = self.cog.db
        problem = db.execute_trade(self.proposer.id, self.target.id, self.offer["pet"], self.ask["pet"],
                                   self.offer["coins"], self.ask["coins"])
        if problem:
            await self._finish(interaction, "⚠️ Intercambio cancelado", config.COLOR_ERROR, f"{problem} No se ha movido nada.")
            return
        for u in (self.proposer, self.target):
            db.incr_stat(u.id, "trades_done")
        await self._finish(interaction, "✅ ¡Trato hecho!", config.COLOR_OK,
                           f"{self.proposer.mention} y {self.target.mention} han intercambiado.")
        for u in (self.proposer, self.target):
            await check_achievements(self.cog.bot, u, interaction.channel)

    @discord.ui.button(label="Rechazar", emoji="✖️", style=discord.ButtonStyle.danger)
    async def decline(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.target.id:
            await interaction.response.send_message(
                embed=error_embed(f"Solo {self.target.mention} puede rechazar este trato."), ephemeral=True)
            return
        await self._finish(interaction, "❌ Propuesta rechazada", config.COLOR_ERROR,
                           f"{self.target.mention} ha rechazado el trato.")

    @discord.ui.button(label="Cancelar", style=discord.ButtonStyle.secondary)
    async def cancel(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.proposer.id:
            await interaction.response.send_message(
                embed=error_embed("Solo quien propuso el trato puede cancelarlo."), ephemeral=True)
            return
        await self._finish(interaction, "🚫 Propuesta cancelada", 0x95A5A6,
                           f"{self.proposer.mention} ha retirado la propuesta.")


class Trade(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.db = bot.db
        self.pending: dict[int, TradeView] = {}

    # --------------------------------------------------------- autocompletar
    def _choices(self, uid: int, current: str):
        cur = current.lower()
        out = []
        for p in self.db.tradeable_pets(uid):
            label = pet_label(p)
            if cur in label.lower():
                out.append(app_commands.Choice(name=label[:100], value=int(p["pet_uid"])))
        return out[:25]

    async def tu_mascota_ac(self, interaction: discord.Interaction, current: str):
        return self._choices(interaction.user.id, current)

    async def su_mascota_ac(self, interaction: discord.Interaction, current: str):
        target = interaction.namespace.usuario
        try:
            tid = int(getattr(target, "id", target))
        except (TypeError, ValueError):
            return []
        return self._choices(tid, current)

    # --------------------------------------------------------------- comando
    @app_commands.command(
        name="intercambio",
        description="Propón un intercambio de Trobimons y/o monedas a otra persona 🔁",
    )
    @app_commands.describe(
        usuario="Con quién quieres hacer el trato",
        tu_mascota="Trobimon que das (no vale el activo ni los del equipo)",
        tus_monedas="Monedas que das",
        su_mascota="Trobimon que pides a cambio",
        sus_monedas="Monedas que pides a cambio",
    )
    @app_commands.autocomplete(tu_mascota=tu_mascota_ac, su_mascota=su_mascota_ac)
    async def intercambio(
        self, interaction: discord.Interaction, usuario: discord.Member,
        tu_mascota: Optional[int] = None,
        tus_monedas: app_commands.Range[int, 0, 10_000_000] = 0,
        su_mascota: Optional[int] = None,
        sus_monedas: app_commands.Range[int, 0, 10_000_000] = 0,
    ):
        me = interaction.user
        if usuario.bot or usuario.id == me.id:
            await interaction.response.send_message(
                embed=error_embed("No puedes intercambiar contigo mismo ni con un bot."), ephemeral=True)
            return
        if tu_mascota is None and not tus_monedas and su_mascota is None and not sus_monedas:
            await interaction.response.send_message(
                embed=error_embed("Indica qué das y/o qué pides: una mascota, monedas o ambas."), ephemeral=True)
            return
        if me.id in self.pending:
            await interaction.response.send_message(
                embed=error_embed("Ya tienes una propuesta pendiente. Cancélala o espera a que caduque."), ephemeral=True)
            return
        self.db.ensure_user(me.id)
        problem = self.db.trade_problem(me.id, usuario.id, tu_mascota, su_mascota, tus_monedas, sus_monedas)
        if problem:
            await interaction.response.send_message(embed=error_embed(problem), ephemeral=True)
            return

        await interaction.response.defer()
        offer = {"pet": tu_mascota, "coins": tus_monedas}
        ask = {"pet": su_mascota, "coins": sus_monedas}
        a_side = {"pet": self.db.get_pet(me.id, tu_mascota) if tu_mascota is not None else None, "coins": tus_monedas}
        b_side = {"pet": self.db.get_pet(usuario.id, su_mascota) if su_mascota is not None else None, "coins": sus_monedas}
        file, _ = await asyncio.to_thread(render_trade_banner, me.display_name, usuario.display_name, a_side, b_side)

        view = TradeView(self, me, usuario, offer, ask)
        embed = view._embed("🔁 Propuesta de intercambio", config.COLOR_MAIN,
                            f"{me.mention} propone un trato a {usuario.mention}.")
        embed.set_footer(text="Caduca en 5 min · El Trobimon activo o del equipo no se puede intercambiar · "
                              "Los objetos equipados vuelven a su dueño")
        self.pending[me.id] = view
        view.message = await interaction.followup.send(
            content=usuario.mention, embed=embed, file=file, view=view, wait=True,
            allowed_mentions=discord.AllowedMentions(users=[usuario, me]),
        )


async def setup(bot):
    await bot.add_cog(Trade(bot))
