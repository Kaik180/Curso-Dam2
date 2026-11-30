"""Tarjetas de presentación: el usuario rellena un formulario y el bot publica una tarjeta gráfica en el canal de presentaciones.

Flujo:
  /presentacion  (o botón del panel)  →  formulario  →  vista previa privada  →  Publicar
Los datos se guardan, así que al volver a ejecutarlo el formulario sale rellenado y la tarjeta anterior se reemplaza.
"""
import asyncio
import logging
from typing import Optional

import discord
from discord import app_commands
from discord.ext import commands

import config
from cards import _int_to_rgb, render_intro_card
from cogs.growth import INTRO_CHANNEL_ID
from utils import check_achievements, error_embed, fmt, ok_embed, user_color

log = logging.getLogger("trobia")

MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]
DEFAULT_ACCENT = (150, 110, 255)
INTRO_REWARD = 150  # monedas por publicar tu primera presentación


# ------------------------------------------------------------------ utilidades
def member_since(member: discord.abc.User) -> Optional[str]:
    joined = getattr(member, "joined_at", None)
    return f"{MESES[joined.month - 1]} {joined.year}" if joined else None


def accent_for(db, uid: int) -> tuple[int, int, int]:
    """Usa el color de perfil si el usuario lo personalizó; si no, el cian de KIZUNA."""
    col = user_color(db, uid, default=-1)
    return _int_to_rgb(col) if col >= 0 else DEFAULT_ACCENT


async def build_card(cog, member: discord.abc.User, guild: Optional[discord.Guild]):
    """Renderiza la tarjeta con los datos guardados del usuario (en un hilo para no bloquear el bot)."""
    data = cog.db.get_intro(member.id)
    try:
        avatar = await asyncio.wait_for(member.display_avatar.replace(size=256, format="png", static_format="png").read(), timeout=4)
    except Exception:  # sin avatar, lento o error de red: se usa la inicial
        avatar = None
    uid = member.id
    level = cog.db.get_user(uid)["level"]
    pet = cog.db.get_active_pet(uid)
    companion = ({"species_id": pet["species_id"], "name": pet.get("nickname"), "level": pet["level"], "stars": pet.get("stars", 0)}
                 if pet else None)
    fields = [
        ("cake", "EDAD", data["age"]),
        ("pin", "CIUDAD", data["city"]),
        ("mask", "¿EMO, OTAKU, GAMER?", data["style"]),
        ("note", "MÚSICA", data["music"]),
        ("tv", "ANIME / SERIE", data["anime"]),
        ("gamepad", "JUEGO FAVORITO", data["game"]),
    ]
    return await asyncio.to_thread(
        render_intro_card,
        display_name=member.display_name,
        guild_name=guild.name if guild else "KIZUNA",
        member_since=member_since(member),
        fields=fields,
        accent=accent_for(cog.db, member.id),
        avatar_bytes=avatar,
        quote=data["quote"],
        about=data["about"],
        level=level,
        companion=companion,
    )


def preview_embed(card_url: str, filled: int) -> discord.Embed:
    e = discord.Embed(
        description=(
            "### 👀 Vista previa de tu presentación\n"
            "Solo tú puedes verla. Cuando te guste, pulsa **Publicar**.\n"
            f"-# {filled}/6 casillas rellenas · añade tu juego y una frase con **Juego y frase**, "
            "o cuenta lo que quieras de ti con **Algo de mí**"
        ),
        color=config.COLOR_MAIN,
    )
    e.set_image(url=card_url)
    return e


def filled_count(data: dict) -> int:
    return sum(1 for k in ("age", "city", "style", "music", "anime", "game") if data[k])


def has_content(data: dict) -> bool:
    """Hay algo que publicar: alguna casilla, la frase o el texto libre."""
    return bool(filled_count(data) or data["quote"] or data["about"])


# ----------------------------------------------------------------- formularios
class MainModal(discord.ui.Modal):
    """Formulario 1: edad, ciudad, estilo, música y anime/serie."""

    def __init__(self, cog, data: dict):
        super().__init__(title="Tu tarjeta de presentación", timeout=600)
        self.cog = cog
        self.age = discord.ui.TextInput(label="Edad", placeholder="17", default=data["age"] or None, max_length=12, required=False)
        self.city = discord.ui.TextInput(label="Ciudad", placeholder="A Coruña, Galicia", default=data["city"] or None, max_length=40, required=False)
        self.style = discord.ui.TextInput(label="¿Emo, otaku, gamer…?", placeholder="gamer y un poco otaku", default=data["style"] or None, max_length=40, required=False)
        self.music = discord.ui.TextInput(label="Música", placeholder="Ado, k-pop, rock…", default=data["music"] or None, max_length=80, required=False)
        self.anime = discord.ui.TextInput(
            label="Anime / Serie", placeholder="Tus favoritos, separados por comas", default=data["anime"] or None,
            max_length=120, required=False, style=discord.TextStyle.paragraph,
        )
        for item in (self.age, self.city, self.style, self.music, self.anime):
            self.add_item(item)

    async def on_submit(self, interaction: discord.Interaction):
        self.cog.db.save_intro(
            interaction.user.id,
            age=self.age.value, city=self.city.value, style=self.style.value,
            music=self.music.value, anime=self.anime.value,
        )
        await self.cog.show_preview(interaction)

    async def on_error(self, interaction: discord.Interaction, error: Exception):
        log.exception("Error en el formulario de presentación", exc_info=error)
        if not interaction.response.is_done():
            await interaction.response.send_message(embed=error_embed("No pude guardar tu formulario. Inténtalo de nuevo."), ephemeral=True)


class ExtraModal(discord.ui.Modal):
    """Formulario 2: juego favorito y frase personal."""

    def __init__(self, cog, data: dict):
        super().__init__(title="Juego favorito y frase", timeout=600)
        self.cog = cog
        self.game = discord.ui.TextInput(label="Juego favorito", placeholder="Valorant", default=data["game"] or None, max_length=60, required=False)
        self.quote = discord.ui.TextInput(
            label="Sobre mí (opcional)", placeholder="Una frase corta para que te conozcan", default=data["quote"] or None,
            max_length=160, required=False, style=discord.TextStyle.paragraph,
        )
        self.add_item(self.game)
        self.add_item(self.quote)

    async def on_submit(self, interaction: discord.Interaction):
        self.cog.db.save_intro(interaction.user.id, game=self.game.value, quote=self.quote.value)
        await self.cog.show_preview(interaction)

    async def on_error(self, interaction: discord.Interaction, error: Exception):
        log.exception("Error en el formulario extra de presentación", exc_info=error)
        if not interaction.response.is_done():
            await interaction.response.send_message(embed=error_embed("No pude guardar tus datos. Inténtalo de nuevo."), ephemeral=True)


class AboutModal(discord.ui.Modal):
    """Formulario 3: texto libre para contar lo que quieras de ti."""

    def __init__(self, cog, data: dict):
        super().__init__(title="Algo que quieras contar de ti", timeout=600)
        self.cog = cog
        self.about = discord.ui.TextInput(
            label="Cuéntanos lo que quieras", style=discord.TextStyle.paragraph, required=False, max_length=400,
            default=data["about"] or None,
            placeholder="Tus aficiones, qué buscas en el server, algo curioso de ti…",
        )
        self.add_item(self.about)

    async def on_submit(self, interaction: discord.Interaction):
        self.cog.db.save_intro(interaction.user.id, about=self.about.value)
        await self.cog.show_preview(interaction)

    async def on_error(self, interaction: discord.Interaction, error: Exception):
        log.exception("Error en el formulario 'algo de mí' de presentación", exc_info=error)
        if not interaction.response.is_done():
            await interaction.response.send_message(embed=error_embed("No pude guardar tu texto. Inténtalo de nuevo."), ephemeral=True)


# ------------------------------------------------------------------- vistas
class PreviewView(discord.ui.View):
    """Botones de la vista previa privada."""

    def __init__(self, cog, owner_id: int):
        super().__init__(timeout=600)
        self.cog = cog
        self.owner_id = owner_id

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if interaction.user.id != self.owner_id:
            await interaction.response.send_message("Esta vista previa es de otra persona.", ephemeral=True)
            return False
        return True

    @discord.ui.button(label="Publicar", emoji="✅", style=discord.ButtonStyle.success, row=0)
    async def publish(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.cog.publish(interaction)

    @discord.ui.button(label="Editar datos", emoji="✏️", style=discord.ButtonStyle.primary, row=0)
    async def edit_main(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(MainModal(self.cog, self.cog.db.get_intro(interaction.user.id)))

    @discord.ui.button(label="Juego y frase", emoji="🎮", style=discord.ButtonStyle.secondary, row=0)
    async def edit_extra(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(ExtraModal(self.cog, self.cog.db.get_intro(interaction.user.id)))

    @discord.ui.button(label="Algo de mí", emoji="📝", style=discord.ButtonStyle.secondary, row=0)
    async def edit_about(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(AboutModal(self.cog, self.cog.db.get_intro(interaction.user.id)))

    @discord.ui.button(label="Cancelar", emoji="✖️", style=discord.ButtonStyle.danger, row=0)
    async def cancel(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.edit_message(
            embed=discord.Embed(description="Presentación cancelada. Tus datos se han guardado por si quieres retomarla con `/presentacion`.", color=config.COLOR_ERROR),
            attachments=[], view=None,
        )
        self.stop()


class IntroPanelView(discord.ui.View):
    """Panel persistente con un botón para crear la tarjeta (sobrevive a reinicios)."""

    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="Crear mi presentación", emoji="✨", style=discord.ButtonStyle.primary, custom_id="nexus:intro:create")
    async def create(self, interaction: discord.Interaction, button: discord.ui.Button):
        cog: "Intro" = interaction.client.get_cog("Intro")
        if cog is None:
            await interaction.response.send_message(embed=error_embed("El sistema de presentaciones no está disponible ahora mismo."), ephemeral=True)
            return
        await interaction.response.send_modal(MainModal(cog, cog.db.get_intro(interaction.user.id)))


# --------------------------------------------------------------------- cog
class Intro(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.db = bot.db
        bot.add_view(IntroPanelView())

    async def show_preview(self, interaction: discord.Interaction):
        """Muestra (o actualiza) la vista previa privada de la tarjeta.

        Se responde a Discord ANTES de dibujar: la tarjeta tarda unos segundos en servidores lentos y
        Discord solo da 3 s para contestar a una interacción.
        """
        edit_existing = interaction.message is not None and interaction.message.flags.ephemeral
        if edit_existing:
            await interaction.response.defer()               # actualizar la vista previa existente
        else:
            await interaction.response.defer(ephemeral=True)  # primera vista previa: mensaje nuevo, privado
        try:
            data = self.db.get_intro(interaction.user.id)
            card_file, card_url = await build_card(self, interaction.user, interaction.guild)
            embed = preview_embed(card_url, filled_count(data))
            view = PreviewView(self, interaction.user.id)
            if edit_existing:
                await interaction.edit_original_response(embed=embed, attachments=[card_file], view=view)
            else:
                await interaction.followup.send(embed=embed, file=card_file, view=view, ephemeral=True)
        except Exception:
            log.exception("No se pudo generar la vista previa de la presentación")
            msg = error_embed("No pude dibujar tu tarjeta ahora mismo. Tus datos están guardados: vuelve a usar `/presentacion`.")
            try:
                if edit_existing:
                    await interaction.edit_original_response(embed=msg, attachments=[], view=None)
                else:
                    await interaction.followup.send(embed=msg, ephemeral=True)
            except discord.HTTPException:
                pass

    async def publish(self, interaction: discord.Interaction):
        guild = interaction.guild
        member = interaction.user
        data = self.db.get_intro(member.id)
        if not has_content(data):
            await interaction.response.send_message(embed=error_embed("Rellena al menos una casilla antes de publicar."), ephemeral=True)
            return

        await interaction.response.defer()  # renderizar + subir puede tardar
        channel = guild.get_channel(INTRO_CHANNEL_ID) if guild else None
        channel = channel or interaction.channel

        card_file, card_url = await build_card(self, member, guild)
        embed = discord.Embed(color=accent_color_int(self.db, member.id))
        embed.set_image(url=card_url)

        # Sustituye la presentación anterior (si existe y sigue en el servidor)
        if data["message_id"] and data["channel_id"]:
            old_ch = guild.get_channel(data["channel_id"]) if guild else None
            if old_ch is not None:
                try:
                    await old_ch.get_partial_message(data["message_id"]).delete()
                except (discord.NotFound, discord.Forbidden, discord.HTTPException):
                    pass

        try:
            msg = await channel.send(
                content=f"✨ ¡{member.mention} se ha presentado!",
                embed=embed,
                file=card_file,
                allowed_mentions=discord.AllowedMentions(users=[member]),
            )
        except (discord.Forbidden, discord.HTTPException):
            await interaction.edit_original_response(
                embed=error_embed(f"No tengo permisos para publicar en {channel.mention}. Avisa al staff."), attachments=[], view=None,
            )
            return

        self.db.set_intro_message(member.id, channel.id, msg.id)

        reward_txt = ""
        if self.db.get_stat(member.id, "intro_done") == 0:
            self.db.set_stat(member.id, "intro_done", 1)
            self.db.add_coins(member.id, INTRO_REWARD)
            reward_txt = f"\n🎁 Premio por tu primera presentación: **{fmt(INTRO_REWARD)}**"

        await interaction.edit_original_response(
            embed=ok_embed(f"Tu presentación ya está en {channel.mention}: [ver mensaje]({msg.jump_url}).{reward_txt}"),
            attachments=[], view=None,
        )
        await check_achievements(self.bot, member, interaction.channel)

    # ---------------------------------------------------------------- comandos
    @app_commands.command(name="presentacion", description="Crea tu tarjeta de presentación y publícala en el canal de presentaciones ✨")
    @app_commands.guild_only()
    async def presentacion(self, interaction: discord.Interaction):
        await interaction.response.send_modal(MainModal(self, self.db.get_intro(interaction.user.id)))

    @app_commands.command(name="panel_presentacion", description="(Admin) Publica el panel con el botón para crear presentaciones")
    @app_commands.describe(canal="Canal donde publicar el panel (por defecto, el canal de presentaciones)")
    @app_commands.guild_only()
    @app_commands.default_permissions(administrator=True)
    async def panel_presentacion(self, interaction: discord.Interaction, canal: Optional[discord.TextChannel] = None):
        target = canal or interaction.guild.get_channel(INTRO_CHANNEL_ID) or interaction.channel
        embed = discord.Embed(
            description=(
                "### 🌐 Preséntate en KIZUNA // Cyber Lounge\n"
                "Rellena un breve formulario y el bot publicará **tu tarjeta de presentación** aquí mismo.\n\n"
                "- Edad, ciudad y estilo\n- Música, anime y series\n- Juego favorito y una frase sobre ti\n\n"
                f"-# Pulsa el botón · también puedes usar /presentacion · premio de {INTRO_REWARD} {config.CURRENCY} la primera vez"
            ),
            color=config.COLOR_MAIN,
        )
        try:
            msg = await target.send(embed=embed, view=IntroPanelView())
        except (discord.Forbidden, discord.HTTPException):
            await interaction.response.send_message(embed=error_embed(f"No puedo escribir en {target.mention}."), ephemeral=True)
            return
        await interaction.response.send_message(embed=ok_embed(f"Panel publicado en {target.mention} (ID `{msg.id}`)."), ephemeral=True)


def accent_color_int(db, uid: int) -> int:
    r, g, b = accent_for(db, uid)
    return (r << 16) | (g << 8) | b


async def setup(bot):
    await bot.add_cog(Intro(bot))
