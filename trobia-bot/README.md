# 🍊 Bot de trobia

Bot de Discord con economía, minijuegos, casino, logros, cajas de botín y personalización de perfil.

## Arrancar
Doble clic en **`iniciar.bat`** (instala dependencias, arranca el bot y lo reinicia si se cae).
Funciona mientras la ventana esté abierta y el ordenador encendido.

**Que arranque solo al encender el PC:** `Win + R` → `shell:startup` → crea ahí un acceso directo a `iniciar.bat`.

## Configuración
- `.env` → token, ID del servidor e ID de la aplicación (**nunca lo subas a GitHub**; ya está en `.gitignore`).
- `config.py` → recompensas, tiempos de espera, límites de apuesta.
- `data/items.py` → objetos, precios y probabilidades de las cajas.
- `data/achievements.py` → logros.
- `data/trivia.py` → preguntas de trivia.
- `data/trobia.db` → base de datos (se crea sola).

## Configuración rápida (un solo comando)
Tras desplegar, un administrador ejecuta **`/admin configurar`** una vez. El bot:
- crea la categoría privada **🤖 Bot (privado)** con `#bot-logs` y `#bot-backups` (ocultos a @everyone; si ya existen
  y son visibles para todos, no los usa y avisa),
- envía ahí los arranques, errores, raids y spam (`/seguridad` usa el mismo canal),
- activa las copias de seguridad y sube la primera,
- detecta un canal de anuncios por su nombre (*anuncios*, *novedades*…) para `/evento` y `/anuncio`.

Necesita el permiso **Gestionar canales** (la invitación con `permissions=8` ya lo incluye).

## Persistencia en Render (plan gratuito)
El disco de Render gratis se borra en cada despliegue. El bot guarda copias de la base de datos en `#bot-backups`
y las restaura solo al arrancar (en Render localiza el canal por su nombre; en local nunca lo usa, para no pisarlas).
Se sube una copia cada 5 min (solo si hubo cambios) y otra al apagarse; se conservan las últimas 10
(`BACKUP_INTERVAL_MIN`, `BACKUP_KEEP`). Un despliegue puede perder como mucho los cambios de los últimos minutos.
Comprueba con `/admin backup`.

Variables de entorno opcionales (todo lo anterior también se puede forzar por ID): `BACKUP_CHANNEL_ID`,
`ERROR_LOG_CHANNEL_ID`, `MOD_LOG_CHANNEL_ID`, `ANNOUNCE_CHANNEL_ID`, `WELCOME_CHANNEL_ID`, `BOT_COMMANDS_CHANNEL_ID`,
`CHAT_GENERAL_CHANNEL_ID`, `ROLES_CHANNEL_ID`, `INTRO_CHANNEL_ID` y `ENABLE_MEMBERS_INTENT=1` (recibir las entradas por
evento; exige activar *Server Members Intent* en el portal de Discord; si no está activado, el bot arranca igual sin él).
**No pongas `BACKUP_CHANNEL_ID` en tu `.env` local**: el bot local y el de Render se pisarían las copias.

## Comandos
| Categoría | Comandos |
|---|---|
| Economía | `/saldo` `/diario` `/trabajar` `/pagar` `/ranking` |
| Perfil | `/perfil` `/logros` `/misiones` `/personalizar bio/color/titulo/insignia` `/presentacion` (casillas, frase y texto libre «Algo de mí») |
| Tienda | `/tienda` `/comprar` `/inventario` `/usar` `/cajas` `/abrir` |
| Casino | `/moneda` `/dados` `/tragaperras` `/blackjack` `/ppt` `/duelo` |
| Mascotas | `/cazar` `/mascota …` `/equipo …` `/intercambio` |
| Gratis | `/trivia` `/adivina` `/ppt` |
| Servidor | `/eventos` · staff: `/evento crear/cancelar/canal_anuncios` `/anuncio` `/seguridad estado/configurar/canal_logs/probar/terminar_raid/liberar` |
| Admin | `/admin monedas` `/admin objeto` `/admin evento` `/admin backup` `/admin configurar` |
| Ayuda | `/ayuda` |
