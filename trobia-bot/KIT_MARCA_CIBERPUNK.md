# 🔷 Kit de marca KIZUNA · estilo ciberpunk corporativo (cian)

Imágenes en `assets/brand/`. Se regeneran con otro nombre o color (solo desarrollo, necesita Pillow):
```bash
python tools/make_brand.py --name KIZUNA --color cian
python tools/make_brand.py --compare          # hoja con 6 colores para elegir
```
`--color` acepta `rojo`, `cian`, `magenta`, `violeta`, `verde`, `ámbar`, un hex (`#00C8FF`) o `R,G,B`.

| Archivo | Para qué |
|---|---|
| `icono_servidor_512.png` / `_1024.png` | Icono del servidor y del bot |
| `banner_servidor_960x540.jpg` / `_1920x1080.jpg` | Banner del servidor (960×540) y fondo de invitación (1920×1080) |
| `tiktok_avatar_400.png` | Foto de perfil de TikTok |
| `tiktok_portada_1080x1920.jpg` | Plantilla vertical para portadas y fondo de vídeos |
| `anuncio_actualizacion.jpg` | Vista previa de la tarjeta del anuncio de abajo |

> **Sobre "estilo Arasaka":** Arasaka es una marca ficticia de CD Projekt Red. Este kit toma la *estética* (negro y neón,
> corporación distópica, HUD, skyline) con **logotipo y nombre propios**. No uses el nombre "Arasaka", sus kanji ni su logo
> en el servidor o en TikTok: puede acarrear reportes por suplantación de marca.

---

## 1. Anuncio de las mejoras (listo para publicar)

Ejecuta **`/anuncio`**, elige el tipo **Actualización**, el canal de anuncios y, si quieres, un rol. En el formulario:

**Título**
```
KIZUNA se actualiza: todo lo nuevo
```

**Mensaje** (el primer párrafo sale en la tarjeta; la lista completa va en el mensaje)
```
Hemos renovado el servidor y el bot: tarjetas holográficas, misiones diarias, intercambios entre jugadores, eventos con tarjeta y más seguridad. Todo disponible ya.

🎴 Tarjetas nuevas en perfil, capturas, combates y bienvenida.
🐾 11 Trobimons con ilustraciones nuevas.
📜 /misiones: 3 diarias y 3 semanales con premios y bonus.
🔁 /intercambio: cambia Trobimons y monedas con otros jugadores.
🪪 /presentacion: crea tu tarjeta y gana 150 🪙 la primera vez.
🗓️ /eventos: eventos con tarjeta, asistencia y aviso 1 h antes.
🛡️ Anti-raid y anti-spam para cuidar la comunidad.
💾 Tus datos ahora tienen copia de seguridad automática.

Pruébalo todo en <#1565494754006007808> y cuéntanos qué te parece.
```

---

## 2. Identidad del servidor

**Nombre elegido: `KIZUNA`** (絆, *kizuna*): en japonés, el vínculo o lazo que une a las personas. Encaja con una
comunidad de amigos y con la estética ciberpunk japonesa. Nombre completo del servidor:
`KIZUNA // Cyber Lounge & Gaming`.

Alternativas con significado, por si prefieres otra (se regenera con un comando):
- `LUMEN` — unidad de luz: "luz en la red".
- `AURORA` — el amanecer: empezar de nuevo, juntos.
- `NAKAMA` — compañeros de confianza (muy usado en otros servidores).
- Si prefieres mantener `NEXUS`: `NEXUS // Cyber Lounge & Gaming`.

**Paleta**: negro `#08080C` · cian `#00C8FF` · cian claro `#4DD9FF` · blanco `#F4F6FA` · rosa neón `#FF3C78` (solo detalles, aberración cromática).
**Tipografía**: Inter Black con mucho espaciado entre letras, textos pequeños en mayúsculas con `//`.
**Tono**: corporativo distópico con humor ("ACCESS GRANTED", "SECTOR 01", "NETRUNNER").

> Si adoptas el nombre nuevo, hay textos del bot que aún dicen NEXUS (bienvenida, estados, ayuda). Avísame y los cambio
> todos a la vez para que no queden mezclados.

**Cómo aplicarlo** (Ajustes del servidor → Resumen): nombre e icono (`icono_servidor_512.png`). El **banner**
(`banner_servidor_960x540.jpg`) necesita **Nivel 2 de boosts**, y el fondo de invitación (`banner_servidor_1920x1080.jpg`)
**Nivel 1**. Cambia también la foto del bot en el portal de desarrolladores (Aplicación → General → App Icon).

### Canales y categorías (propuesta)
Renombrar no rompe el bot, que usa IDs. **Excepciones: no renombres `bot-logs` ni `bot-backups`** (el bot encuentra
las copias por ese nombre) y deja la palabra *anuncios* en el canal de anuncios.

| Categoría | Canales |
|---|---|
| `▌ ACCESO` | `🚪┃acceso` (bienvenida) · `📜┃protocolo` (normas) · `🎭┃roles` · `🪪┃presentaciones` |
| `▌ RED` | `📡┃anuncios` · `🗓️┃eventos` · `🛰️┃chat-general` · `🎬┃sala-de-cine` |
| `▌ ARENA` | un canal por juego (`⚔️┃valorant`, `⚔️┃lol`…) y voces `🔊┃Squad-01`, `🔊┃Squad-02` |
| `▌ ZONA BOT` | `🤖┃comandos-bot` · `🐾┃trobimons` · `🎰┃casino` |
| `🤖 Bot (privado)` | `bot-logs` · `bot-backups` (los crea `/admin configurar`) |

### Roles (propuesta)
`◤ CORPO` (admins, cian) · `◤ SEGURIDAD` (moderación, rosa neón) · `◤ FIXER` (organiza eventos) ·
`NETRUNNER` (miembros) · `ACCESO RESTRINGIDO` (nuevos, sin permisos hasta leer las normas).

---

## 3. TikTok del servidor

**Qué no puedo hacer yo:** crear la cuenta (pide tu email o teléfono y verificación). Pasos:
1. Descarga TikTok → *Registrarse* con el email del servidor (no el personal).
2. Usuario (comprueba que esté libre): `@kizuna.cyberlounge`, `@kizunanet.es` o `@kizuna.gg.es`.
3. Foto: `tiktok_avatar_400.png`. Nombre visible: `KIZUNA // Cyber Lounge`.
4. *Perfil → Menú → Cuenta → Cambiar a cuenta de empresa* (categoría Videojuegos): permite poner el enlace de Discord
   en la bio desde el primer día, y obliga a usar música de la Biblioteca de música comercial.
5. Bio (80 caracteres): `Comunidad gamer 🇪🇸 Bot RPG propio · Eventos · Cero toxicidad ⚡ Entra 👇`
6. Enlace: tu invitación permanente de Discord.

**Ritmo:** 3 vídeos por semana, 12–25 s, vertical 9:16, gancho en el primer segundo y subtítulos grandes.
Hashtags: `#discord #comunidadgamer #gamingespañol #discordserver #trobimons #ciberpunk` (3–5 por vídeo).

**12 ideas de vídeo**
1. "Capturé un legendario con 1 orbe" (grabación de pantalla de `/cazar`).
2. Antes/después del servidor: del naranja al ciberpunk.
3. "Mi equipo 3v3 vs el de un seguidor" (combate con el banner de arena).
4. Trobimon de la semana: ficha holográfica + dato curioso.
5. "Intenté vaciar la Torre de Campeones" (progreso por pisos).
6. Presentación de la semana: la mejor tarjeta de `/presentacion`.
7. Abrimos 10 cajas raras en directo.
8. "Así paramos un raid" (pantalla de `#bot-logs`, sin datos personales).
9. Resumen del evento del finde (clips + asistentes).
10. Tutorial en 15 s: `/misiones` en 15 segundos.
11. Intercambio imposible: "te doy mi épico por 2.000 monedas" (quién acepta).
12. Pregunta del día en pantalla: "¿Qué Trobimon te falta?" con respuesta en comentarios.

**Guion modelo (vídeo 1, 15 s)**
- 0–2 s, texto grande: «Tengo UN orbe y quiero un legendario».
- 2–10 s: grabación de `/cazar`, tensión, resultado.
- 10–15 s: «Entra en KIZUNA, el bot es gratis. Enlace en la bio».

**Consejos:** no uses datos de miembros sin permiso (nombres, avatares); pide permiso para enseñar presentaciones;
fija un vídeo de bienvenida; responde cada comentario las primeras 2 h; enlaza con `/invitar` para premiar a quien traiga gente.
