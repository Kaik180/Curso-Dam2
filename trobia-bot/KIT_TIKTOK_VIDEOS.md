# 🎬 Vídeos de TikTok · comunidad valenciana

5 vídeos verticales (1080×1920, 30 fps, 15–19 s) con música original sintetizada (sin derechos de autor).
Se generan con `python tools/make_videos.py` (ver abajo) y se guardan en `promo_videos/` (no se sube a GitHub, pesa).

**Importante antes de publicar**
- Las tarjetas son **ejemplos** con jugadores y datos inventados (Marina, Pau…), no miembros reales.
- El evento del vídeo 2 lleva una fecha de ejemplo (tres días después de generar el vídeo): **vuelve a generarlo** si
  pasa más de una semana (`python tools/make_videos.py --only 2`).
- "Enlace en la bio": pon el enlace de invitación de Discord en el perfil de TikTok antes de subir el primero.
- El regalo de bienvenida (**+150 monedas y 1 orbe**) es real y lo entrega el bot a quien entra.
- Los vídeos dicen **KIZUNA**. Si el servidor se queda con otro nombre: `python tools/make_videos.py --name NEXUS`.

## Orden de publicación y descripciones

| Día | Vídeo | Descripción (copiar y pegar) |
|---|---|---|
| 1 | `01_gancho_comunitat_valenciana.mp4` | ¿Buscas un server de la Comunitat Valenciana con buen rollo? 🍊 Ací tens casa: bot RPG propio, eventos y gente de verdad. Enlace en la bio 👇 #comunitatvalenciana #valencia #discord #comunidadgamer #gamingespañol |
| 3 | `03_captura_legendaria.mp4` | 22% de probabilidad… ¿lo consigo? 😱 En nuestro server puedes cazar 48 criaturas con el bot. Enlace en la bio #trobimons #discordserver #comunidadgamer #valencia #bot |
| 5 | `02_que_hay_dentro.mp4` | Esto es lo que encontrarás dentro 👀 Eventos, bot RPG, misiones diarias e intercambios. ¿Qué te apetece más? #discord #comunitatvalenciana #gamingespañol #comunidad #ciberpunk |
| 7 | `05_duelo_3v3.mp4` | ¿Te atreves a un duelo 3v3? ⚔️ Monta tu equipo, sube la Torre de Campeones y reta a la comunidad. Enlace en la bio #discordserver #gamingespañol #valencia #rpg #comunitatvalenciana |
| 9 | `04_empieza_en_3_pasos.mp4` | Entrar es facilísimo: 3 pasos y ya estás dentro 👇 Enlace en la bio #discord #comunitatvalenciana #comunidadgamer #tutorial #valencia |

**Horas con más tráfico en España:** 13:30–15:00 y 20:30–22:30 (los fines de semana, mediodía). Prueba dos semanas y
quédate con la franja que mejor funcione en las estadísticas de TikTok Studio.

## Consejos para que funcionen
- Fija el vídeo 1 en el perfil. Responde cada comentario las primeras 2 horas.
- Si quieres un sonido en tendencia: en el editor de TikTok sube su volumen y baja el del vídeo (los vídeos llevan
  música propia, así que no hay problema de derechos si la dejas).
- Cuenta de **empresa**: solo puede usar la Biblioteca de música comercial de TikTok para sonidos de terceros; la música de
  estos vídeos es original y vale siempre.
- Sube también el audio sin música si prefieres: `python tools/make_videos.py --no-audio`.
- Pide comentarios con una pregunta en la descripción ("¿cuál es tu Trobimon favorito?").

## Cómo regenerarlos
```bash
python tools/make_videos.py                          # los 5
python tools/make_videos.py --only 1,3               # solo algunos
python tools/make_videos.py --name LUMEN --color violeta
python tools/make_videos.py --still 1:9.0 --out /tmp # imagen fija para revisar (vídeo 1, segundo 9)
```
Necesita Pillow y `ffmpeg` instalados (solo desarrollo).
