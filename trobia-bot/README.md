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

## Persistencia en Render (plan gratuito)
El disco de Render gratis se borra en cada despliegue. Para no perder los datos, el bot guarda copias de
la base de datos en un **canal privado de Discord** y las restaura solo al arrancar:
1. Crea un canal privado (p. ej. `#bot-backups`) donde solo vea el bot (permisos: ver canal, enviar mensajes,
   adjuntar archivos, leer historial).
2. Copia su ID (modo desarrollador → clic derecho → *Copiar ID del canal*).
3. En Render → *Environment* añade `BACKUP_CHANNEL_ID` con ese ID.
4. Comprueba con `/admin backup`.

Opcional: `ERROR_LOG_CHANNEL_ID` (canal privado donde el bot avisa de arranques y errores). Los IDs de los
canales del servidor (`WELCOME_CHANNEL_ID`, `BOT_COMMANDS_CHANNEL_ID`, `CHAT_GENERAL_CHANNEL_ID`,
`ROLES_CHANNEL_ID`, `INTRO_CHANNEL_ID`) también se pueden cambiar por variables de entorno.

Se sube una copia cada 5 min (solo si hubo cambios) y otra al apagarse; se conservan las últimas 10
(`BACKUP_INTERVAL_MIN`, `BACKUP_KEEP`). **No pongas `BACKUP_CHANNEL_ID` en tu `.env` local**: el bot local y
el de Render se pisarían las copias. Un despliegue puede perder como mucho los cambios de los últimos minutos.

## Comandos
| Categoría | Comandos |
|---|---|
| Economía | `/saldo` `/diario` `/trabajar` `/pagar` `/ranking` |
| Perfil | `/perfil` `/logros` `/misiones` `/personalizar bio/color/titulo/insignia` `/presentacion` |
| Tienda | `/tienda` `/comprar` `/inventario` `/usar` `/cajas` `/abrir` |
| Casino | `/moneda` `/dados` `/tragaperras` `/blackjack` `/ppt` `/duelo` |
| Mascotas | `/cazar` `/mascota …` `/equipo …` `/intercambio` |
| Gratis | `/trivia` `/adivina` `/ppt` |
| Admin | `/admin monedas` `/admin objeto` `/admin evento` `/admin backup` |
| Ayuda | `/ayuda` |
