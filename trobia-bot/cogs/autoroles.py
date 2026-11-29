"""Sistema interactivo y persistente de autoroles para KIZUNA // Cyber Lounge & Gaming.
Menús desplegables para:
1. 🎨 Colores de Nombre (exclusivos)
2. 🎮 Videojuegos (multi-select)
3. 💻 Plataformas (multi-select)
4. 🔔 Notificaciones & Pings (multi-select)
5. 🌍 Región / Comunidad (exclusivo)
"""
import logging
from typing import Optional

import discord
from discord import app_commands
from discord.ext import commands

import config
from utils import error_embed, ok_embed

log = logging.getLogger("trobia")

# Mapeo de IDs de Roles (IDs oficiales sincronizados en el servidor)
COLOR_ROLES = {
    "1576627268774797336": "🌸 Sakura",
    "1576627270280552530": "💜 Amatista",
    "1576627271735971926": "⚡ Neón Cyan",
    "1576627274176925847": "🌿 Esmeralda",
    "1576627276005646457": "🔥 Carmesí",
    "1576627278283145266": "🌅 Sunset Orange",
    "1576627279449165884": "⭐ Oro Solar",
    "1576627280728559828": "❄️ Glaciar",
    "1576627282116739207": "🖤 Obsidiana",
    "1576627283303862404": "🌌 Lavanda Neón",
}

GAME_ROLES = {
    "1565494696069828680": "🎯 Valorant",
    "1565494698737406073": "⚔️ League of Legends",
    "1565494702428389418": "⛏️ Minecraft",
    "1565494705565999177": "🔫 CS2",
    "1565494708522983535": "🚀 Rocket League",
    "1569863697256550431": "🎲 Party Games",
    "1569863700272123917": "🎬 Cine & Series",
}

PLATFORM_ROLES = {
    "1572582408081907793": "🖥️ PC",
    "1572582496644628601": "🎮 PlayStation",
    "1572582656686952579": "🟢 Xbox",
    "1572582781756776488": "🔴 Nintendo Switch",
    "1572582818188492850": "📱 Móvil",
}

PING_ROLES = {
    "1565494714151469206": "🔔 Ping Partidas",
    "1569863703698866257": "🍿 Ping Cine",
    "1569863706605658192": "🎲 Ping Eventos",
    "1565494716991148123": "📢 Ping Anuncios",
    "1574142259274850394": "⭐ Ping Bump",
}

REGION_ROLES = {
    "1574142258075275446": "🍊 Valencia",
    "1572582903601430558": "🏖️ Alicante",
    "1572582980147220550": "🌴 Elche",
    "1572729455825133708": "⛪ Castellón",
    "1572582932072243220": "🌞 Murcia",
    "1572583022312824832": "🌊 Vega Baja / Torrevieja",
    "1569863721885638816": "🍊 Comunitat Valenciana",
    "1569863725392068760": "🌍 Otras Zonas",
}


# ==============================================================================
# SELECT 1: COLORES DE NOMBRE (Exclusivo)
# ==============================================================================
class ColorSelect(discord.ui.Select):
    def __init__(self):
        options = [
            discord.SelectOption(label="Sakura", value="1576627268774797336", description="Rosa pastel aesthetic", emoji="🌸"),
            discord.SelectOption(label="Amatista", value="1576627270280552530", description="Púrpura real vibrante", emoji="💜"),
            discord.SelectOption(label="Neón Cyan", value="1576627271735971926", description="Cian eléctrico cyberpunk", emoji="⚡"),
            discord.SelectOption(label="Esmeralda", value="1576627274176925847", description="Verde esmeralda fresco", emoji="🌿"),
            discord.SelectOption(label="Carmesí", value="1576627276005646457", description="Rojo intenso y ardiente", emoji="🔥"),
            discord.SelectOption(label="Sunset Orange", value="1576627278283145266", description="Naranja cálido atardecer", emoji="🌅"),
            discord.SelectOption(label="Oro Solar", value="1576627279449165884", description="Dorado brillante radiante", emoji="⭐"),
            discord.SelectOption(label="Glaciar", value="1576627280728559828", description="Azul hielo polar", emoji="❄️"),
            discord.SelectOption(label="Obsidiana", value="1576627282116739207", description="Gris oscuro sigiloso", emoji="🖤"),
            discord.SelectOption(label="Lavanda Neón", value="1576627283303862404", description="Lila cósmico suave", emoji="🌌"),
            discord.SelectOption(label="Quitar Color de Nombre", value="remove", description="Restablecer al color por defecto", emoji="❌"),
        ]
        super().__init__(
            placeholder="🎨 Elige tu Color de Nombre (Aesthetic)...",
            min_values=1,
            max_values=1,
            custom_id="nexus:autoroles:color_select",
            row=0,
            options=options,
        )

    async def callback(self, interaction: discord.Interaction):
        guild = interaction.guild
        member = interaction.user
        if not guild or not isinstance(member, discord.Member):
            return

        selected = self.values[0]
        color_ids = set(int(rid) for rid in COLOR_ROLES.keys())
        current_color_roles = [r for r in member.roles if r.id in color_ids]

        if selected == "remove":
            if current_color_roles:
                await member.remove_roles(*current_color_roles, reason="Autoroles: Usuario quitó su color de nombre")
            embed = ok_embed("❌ **Color eliminado**\nTu nombre en el chat vuelve a tener el tono normal por defecto.")
            await interaction.response.send_message(embed=embed, ephemeral=True)
            return

        target_role_id = int(selected)
        target_role = guild.get_role(target_role_id)
        if not target_role:
            await interaction.response.send_message(embed=error_embed("No se encontró el rol seleccionado."), ephemeral=True)
            return

        roles_to_remove = [r for r in current_color_roles if r.id != target_role_id]
        if roles_to_remove:
            await member.remove_roles(*roles_to_remove, reason="Autoroles: Cambio de color de nombre")
        if target_role not in member.roles:
            await member.add_roles(target_role, reason="Autoroles: Selección de color de nombre")

        embed = ok_embed(
            f"🎨 **¡Color de Nombre Actualizado!**\n\n"
            f"Tu nombre ahora luce con el rol {target_role.mention}.\n"
            f"-# El color se verá reflejado directamente en tus mensajes del chat y en la lista de miembros."
        )
        await interaction.response.send_message(embed=embed, ephemeral=True)


# ==============================================================================
# SELECT 2: VIDEOJUEGOS (Multi-select)
# ==============================================================================
class GameSelect(discord.ui.Select):
    def __init__(self):
        options = [
            discord.SelectOption(label="Valorant", value="1565494696069828680", description="Táctico 5v5 de Riot Games", emoji="🎯"),
            discord.SelectOption(label="League of Legends", value="1565494698737406073", description="MOBA clásico y ARAMs", emoji="⚔️"),
            discord.SelectOption(label="Minecraft", value="1565494702428389418", description="Supervivencia, técnico y creativo", emoji="⛏️"),
            discord.SelectOption(label="Counter-Strike 2", value="1565494705565999177", description="FPS competitivo", emoji="🔫"),
            discord.SelectOption(label="Rocket League", value="1565494708522983535", description="Fútbol con coches", emoji="🚀"),
            discord.SelectOption(label="Party Games", value="1569863697256550431", description="Fall Guys, Among Us, Lethal Company...", emoji="🎲"),
            discord.SelectOption(label="Cine & Series", value="1569863700272123917", description="Películas, maratones y transmisiones", emoji="🎬"),
            discord.SelectOption(label="Quitar Todos los Juegos", value="clear_all", description="Elimina todos tus roles de juegos", emoji="❌"),
        ]
        super().__init__(
            placeholder="🎮 Selecciona tus Videojuegos...",
            min_values=1,
            max_values=len(options),
            custom_id="nexus:autoroles:game_select",
            row=1,
            options=options,
        )

    async def callback(self, interaction: discord.Interaction):
        guild = interaction.guild
        member = interaction.user
        if not guild or not isinstance(member, discord.Member):
            return

        all_game_ids = set(int(rid) for rid in GAME_ROLES.keys())
        current_game_roles = [r for r in member.roles if r.id in all_game_ids]

        if "clear_all" in self.values:
            if current_game_roles:
                await member.remove_roles(*current_game_roles, reason="Autoroles: Limpiar roles de juegos")
            embed = ok_embed("❌ Se han quitado todos tus roles de **Videojuegos**.")
            await interaction.response.send_message(embed=embed, ephemeral=True)
            return

        selected_ids = set(int(v) for v in self.values if v != "clear_all")
        to_add = [guild.get_role(rid) for rid in selected_ids if rid not in {r.id for r in member.roles}]
        to_remove = [r for r in current_game_roles if r.id not in selected_ids]

        to_add = [r for r in to_add if r is not None]

        if to_remove:
            await member.remove_roles(*to_remove, reason="Autoroles: Actualizar juegos")
        if to_add:
            await member.add_roles(*to_add, reason="Autoroles: Actualizar juegos")

        active_mentions = [f"<@&{rid}>" for rid in selected_ids]
        active_str = ", ".join(active_mentions) if active_mentions else "*Ninguno*"

        embed = ok_embed(
            f"🎮 **Roles de Videojuegos Actualizados**\n\n"
            f"Tus juegos activos: {active_str}\n"
            f"-# Ahora tienes acceso a los canales de búsqueda de partida de tus juegos."
        )
        await interaction.response.send_message(embed=embed, ephemeral=True)


# ==============================================================================
# SELECT 3: PLATAFORMAS (Multi-select)
# ==============================================================================
class PlatformSelect(discord.ui.Select):
    def __init__(self):
        options = [
            discord.SelectOption(label="PC / Steam / Epic", value="1572582408081907793", description="Juegos en ordenador", emoji="🖥️"),
            discord.SelectOption(label="PlayStation", value="1572582496644628601", description="PS4 / PS5", emoji="🎮"),
            discord.SelectOption(label="Xbox", value="1572582656686952579", description="Xbox One / Series X|S", emoji="🟢"),
            discord.SelectOption(label="Nintendo Switch", value="1572582781756776488", description="Consola híbrida Nintendo", emoji="🔴"),
            discord.SelectOption(label="Móvil / Tablet", value="1572582818188492850", description="iOS / Android", emoji="📱"),
            discord.SelectOption(label="Quitar Todas las Plataformas", value="clear_all", description="Elimina todos tus roles de plataformas", emoji="❌"),
        ]
        super().__init__(
            placeholder="💻 Selecciona tus Plataformas de Juego...",
            min_values=1,
            max_values=len(options),
            custom_id="nexus:autoroles:platform_select",
            row=2,
            options=options,
        )

    async def callback(self, interaction: discord.Interaction):
        guild = interaction.guild
        member = interaction.user
        if not guild or not isinstance(member, discord.Member):
            return

        all_plat_ids = set(int(rid) for rid in PLATFORM_ROLES.keys())
        current_plat_roles = [r for r in member.roles if r.id in all_plat_ids]

        if "clear_all" in self.values:
            if current_plat_roles:
                await member.remove_roles(*current_plat_roles, reason="Autoroles: Limpiar plataformas")
            embed = ok_embed("❌ Se han quitado todos tus roles de **Plataformas**.")
            await interaction.response.send_message(embed=embed, ephemeral=True)
            return

        selected_ids = set(int(v) for v in self.values if v != "clear_all")
        to_add = [guild.get_role(rid) for rid in selected_ids if rid not in {r.id for r in member.roles}]
        to_remove = [r for r in current_plat_roles if r.id not in selected_ids]

        to_add = [r for r in to_add if r is not None]

        if to_remove:
            await member.remove_roles(*to_remove, reason="Autoroles: Actualizar plataformas")
        if to_add:
            await member.add_roles(*to_add, reason="Autoroles: Actualizar plataformas")

        active_mentions = [f"<@&{rid}>" for rid in selected_ids]
        active_str = ", ".join(active_mentions) if active_mentions else "*Ninguna*"

        embed = ok_embed(
            f"💻 **Plataformas Actualizadas**\n\n"
            f"Tus plataformas activas: {active_str}"
        )
        await interaction.response.send_message(embed=embed, ephemeral=True)


# ==============================================================================
# SELECT 4: NOTIFICACIONES & PINGS (Multi-select)
# ==============================================================================
class PingSelect(discord.ui.Select):
    def __init__(self):
        options = [
            discord.SelectOption(label="Ping Partidas", value="1565494714151469206", description="Avisos cuando la gente busca squad o dúo", emoji="🔔"),
            discord.SelectOption(label="Ping Cine", value="1569863703698866257", description="Noches de cine, series y cartelera", emoji="🍿"),
            discord.SelectOption(label="Ping Eventos", value="1569863706605658192", description="Torneos, dinámicas y sorteos", emoji="🎲"),
            discord.SelectOption(label="Ping Anuncios", value="1565494716991148123", description="Novedades y mejoras del servidor", emoji="📢"),
            discord.SelectOption(label="Ping Bump", value="1574142259274850394", description="Aviso cada 2h para ganar +250 🪙 y Orbes", emoji="⭐"),
            discord.SelectOption(label="Quitar Todas las Notificaciones", value="clear_all", description="Desactivar todos los pings", emoji="❌"),
        ]
        super().__init__(
            placeholder="🔔 Configura tus Notificaciones & Pings...",
            min_values=1,
            max_values=len(options),
            custom_id="nexus:autoroles:ping_select",
            row=3,
            options=options,
        )

    async def callback(self, interaction: discord.Interaction):
        guild = interaction.guild
        member = interaction.user
        if not guild or not isinstance(member, discord.Member):
            return

        all_ping_ids = set(int(rid) for rid in PING_ROLES.keys())
        current_ping_roles = [r for r in member.roles if r.id in all_ping_ids]

        if "clear_all" in self.values:
            if current_ping_roles:
                await member.remove_roles(*current_ping_roles, reason="Autoroles: Desactivar pings")
            embed = ok_embed("🔕 Has desactivado todas las **Notificaciones**.")
            await interaction.response.send_message(embed=embed, ephemeral=True)
            return

        selected_ids = set(int(v) for v in self.values if v != "clear_all")
        to_add = [guild.get_role(rid) for rid in selected_ids if rid not in {r.id for r in member.roles}]
        to_remove = [r for r in current_ping_roles if r.id not in selected_ids]

        to_add = [r for r in to_add if r is not None]

        if to_remove:
            await member.remove_roles(*to_remove, reason="Autoroles: Actualizar pings")
        if to_add:
            await member.add_roles(*to_add, reason="Autoroles: Actualizar pings")

        active_mentions = [f"<@&{rid}>" for rid in selected_ids]
        active_str = ", ".join(active_mentions) if active_mentions else "*Ninguno*"

        embed = ok_embed(
            f"🔔 **Notificaciones Actualizadas**\n\n"
            f"Pings activados: {active_str}\n"
            f"-# Solo te mencionaremos cuando haya actividad real que hayas seleccionado."
        )
        await interaction.response.send_message(embed=embed, ephemeral=True)


# ==============================================================================
# SELECT 5: REGIÓN / COMUNIDAD (Exclusivo)
# ==============================================================================
class RegionSelect(discord.ui.Select):
    def __init__(self):
        options = [
            discord.SelectOption(label="Valencia", value="1574142258075275446", description="Capital y comarcas valencianas", emoji="🍊"),
            discord.SelectOption(label="Alicante", value="1572582903601430558", description="Provincia de Alicante y costa", emoji="🏖️"),
            discord.SelectOption(label="Elche", value="1572582980147220550", description="Elche y comarca del Baix Vinalopó", emoji="🌴"),
            discord.SelectOption(label="Castellón", value="1572729455825133708", description="Castellón de la Plana y norte", emoji="⛪"),
            discord.SelectOption(label="Murcia", value="1572582932072243220", description="Región de Murcia y alrededores", emoji="🌞"),
            discord.SelectOption(label="Vega Baja / Torrevieja", value="1572583022312824832", description="Vega Baja, Torrevieja y Orihuela", emoji="🌊"),
            discord.SelectOption(label="Comunitat Valenciana", value="1569863721885638816", description="Ámbito general de la Comunitat", emoji="🍊"),
            discord.SelectOption(label="Otras Zonas / Internacional", value="1569863725392068760", description="Resto de España, Latinoamérica y mundo", emoji="🌍"),
            discord.SelectOption(label="Quitar Rol de Región", value="remove", description="No mostrar zona geográfica", emoji="❌"),
        ]
        super().__init__(
            placeholder="🌍 Selecciona tu Región / Comunidad...",
            min_values=1,
            max_values=1,
            custom_id="nexus:autoroles:region_select",
            row=4,
            options=options,
        )

    async def callback(self, interaction: discord.Interaction):
        guild = interaction.guild
        member = interaction.user
        if not guild or not isinstance(member, discord.Member):
            return

        selected = self.values[0]
        all_region_ids = set(int(rid) for rid in REGION_ROLES.keys())
        current_region_roles = [r for r in member.roles if r.id in all_region_ids]

        if selected == "remove":
            if current_region_roles:
                await member.remove_roles(*current_region_roles, reason="Autoroles: Quitar región")
            embed = ok_embed("❌ Rol de **Región** eliminado.")
            await interaction.response.send_message(embed=embed, ephemeral=True)
            return

        target_role_id = int(selected)
        target_role = guild.get_role(target_role_id)
        if not target_role:
            await interaction.response.send_message(embed=error_embed("No se encontró el rol de región."), ephemeral=True)
            return

        roles_to_remove = [r for r in current_region_roles if r.id != target_role_id]
        if roles_to_remove:
            await member.remove_roles(*roles_to_remove, reason="Autoroles: Cambio de región")
        if target_role not in member.roles:
            await member.add_roles(target_role, reason="Autoroles: Selección de región")

        embed = ok_embed(
            f"🌍 **Región Actualizada**\n\n"
            f"Tu comunidad asignada: {target_role.mention}\n"
            f"-# Te facilitará conectar con gente de tu misma zona horaria y área."
        )
        await interaction.response.send_message(embed=embed, ephemeral=True)


# ==============================================================================
# VISTA PERSISTENTE PRINCIPAL
# ==============================================================================
class AutorolesView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
        self.add_item(ColorSelect())
        self.add_item(GameSelect())
        self.add_item(PlatformSelect())
        self.add_item(PingSelect())
        self.add_item(RegionSelect())


# ==============================================================================
# COG AUTOROLES
# ==============================================================================
class Autoroles(commands.Cog):
    """Gestor de autoroles interactivos y publicación de paneles."""

    def __init__(self, bot: commands.Bot):
        self.bot = bot
        # Registramos la vista persistente para que responda tras reinicios
        self.bot.add_view(AutorolesView())

    def build_autoroles_embed(self) -> discord.Embed:
        embed = discord.Embed(
            title="✦ PANEL DE PERSONALIZACIÓN Y AUTOROLES // KIZUNA ✦",
            description=(
                "Bienvenido/a a la central de personalización de **KIZUNA // Cyber Lounge & Gaming**.\n"
                "Usa los menús desplegables inferiores para configurar tu perfil, tus juegos y las notificaciones que deseas recibir.\n\n"
                "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
            ),
            color=0x00C8FF,
        )

        embed.add_field(
            name="🎨 1. Colores de Nombre (Aesthetic)",
            value=(
                "¡Dale vida a tu usuario en el chat y la lista de miembros!\n"
                "Elige entre tonos como **Sakura**, **Neón Cyan**, **Carmesí**, **Amatista** o **Glaciar**.\n"
                "-# *Es exclusivo: elegir uno sustituye automáticamente al anterior.*"
            ),
            inline=False,
        )

        embed.add_field(
            name="🎮 2. Videojuegos",
            value=(
                "Selecciona los títulos a los que juegas para que otros miembros puedan invitarte a jugar:\n"
                "**Valorant**, **League of Legends**, **Minecraft**, **CS2**, **Rocket League**, **Party Games** o **Cine & Series**."
            ),
            inline=False,
        )

        embed.add_field(
            name="💻 3. Plataformas",
            value="Indica si juegas en **PC**, **PlayStation**, **Xbox**, **Nintendo Switch** o **Móvil**.",
            inline=True,
        )

        embed.add_field(
            name="🔔 4. Notificaciones & Pings",
            value="Activa los avisos de **Partidas**, **Noches de Cine**, **Torneos & Eventos**, **Anuncios** o **Bump diario**.",
            inline=True,
        )

        embed.add_field(
            name="🌍 5. Región / Comunidad",
            value="Conecta con miembros de tu misma zona geográfica (Valencia, Alicante, Castellón, Murcia, etc. o Internacional).",
            inline=False,
        )

        embed.set_footer(
            text="KIZUNA // Cyber Lounge · Puedes cambiar o quitar tus roles en cualquier momento",
            icon_url=self.bot.user.display_avatar.url if self.bot.user else None,
        )
        return embed

    @app_commands.command(
        name="autoroles_publicar",
        description="[Staff] Publica el panel interactivo y visual de autoroles con menús desplegables 🎭"
    )
    @app_commands.default_permissions(administrator=True)
    @app_commands.describe(
        canal="Canal donde publicar el panel (por defecto #🎭・roles)",
        limpiar="Si es True, purga mensajes anteriores en el canal para dejarlo limpio"
    )
    async def autoroles_publicar(
        self,
        interaction: discord.Interaction,
        canal: Optional[discord.TextChannel] = None,
        limpiar: bool = False,
    ):
        target_channel = canal or interaction.guild.get_channel(config.ROLES_CHANNEL_ID) or interaction.channel
        if not target_channel:
            await interaction.response.send_message(embed=error_embed("No se encontró el canal de roles."), ephemeral=True)
            return

        await interaction.response.defer(ephemeral=True)

        if limpiar:
            try:
                await target_channel.purge(limit=25)
            except Exception as e:
                log.warning(f"No se pudieron purgar mensajes: {e}")

        view = AutorolesView()
        embed = self.build_autoroles_embed()

        msg = await target_channel.send(embed=embed, view=view)
        await interaction.followup.send(
            embed=ok_embed(f"✨ ¡Panel de autoroles publicado con éxito en {target_channel.mention}!\nID del mensaje: `{msg.id}`"),
            ephemeral=True,
        )


async def setup(bot: commands.Bot):
    await bot.add_cog(Autoroles(bot))
