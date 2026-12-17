# Plan de pruebas inicial

Pruebas previstas para el MVP. Todavía no están ejecutadas ni programadas.

| ID | Tipo | Acción / datos de entrada | Resultado esperado |
|---|---|---|---|
| T1 | Integración | Registrar un usuario con datos válidos. | Respuesta 201; el usuario se guarda y la contraseña no se guarda en claro. |
| T2 | Integración | Registrar un email que ya existe. | Error 409 con mensaje claro. |
| T3 | Integración | Iniciar sesión con credenciales correctas. | Respuesta 200 con token JWT. |
| T4 | Integración | Iniciar sesión con contraseña incorrecta. | Error 401 sin indicar qué dato falla. |
| T5 | Integración | Pedir un endpoint protegido sin token. | Error 401. |
| T6 | Integración | Un cliente final intenta crear un servicio. | Error 403 (rol no permitido). |
| T7 | Unitaria | Crear un servicio con duración 0 o precio negativo. | Error 400 con el campo incorrecto indicado. |
| T8 | Unitaria | Calcular huecos libres de un día con horario y citas existentes. | Lista de huecos que respeta el horario, la duración y las citas. |
| T9 | Unitaria | Calcular huecos de un día en el que el negocio cierra. | Lista vacía. |
| T10 | Integración | Reservar un hueco libre. | Respuesta 201; cita en estado PENDIENTE. |
| T11 | Integración | Reservar un hueco ya ocupado. | Error 409; no se crea la cita. |
| T12 | Concurrencia | Lanzar varias reservas a la vez para el mismo hueco. | Solo una se crea; las demás reciben 409. |
| T13 | Integración | Un cliente final consulta una cita de otro cliente final. | Acceso denegado (403 o 404). |
| T14 | Integración | El cliente final cancela su cita. | Estado CANCELADA y el hueco vuelve a estar libre. |
| T15 | Integración | Un comerciante confirma una cita de su negocio y otra de un negocio ajeno. | La suya pasa a CONFIRMADA; la ajena da 403. |
| T16 | Unitaria | Reservar un hueco en una fecha pasada. | Error 400. |
| T17 | Integración | Ejecutar la tarea programada con una cita pendiente caducada. | La cita pasa a CANCELADA. |
| T18 | Fallo de servicio | Parar la base de datos y pedir una reserva desde la app. | La app muestra un error controlado y conserva lo que el usuario había escrito; la API no se cae. |
| T19 | Integración | Generar la web de un negocio con servicios y horario (con la IA simulada). | Respuesta 200; la web queda en BORRADOR y su contenido incluye los servicios y los precios del negocio. |
| T20 | Integración | Un comerciante intenta generar o publicar la web de un negocio ajeno. | Error 403. |
| T21 | Fallo de servicio | Generar la web con la API de IA caída o con el tiempo de espera agotado. | Error controlado; la API no se cae y se conserva la web anterior. |
| T22 | Integración | Ver la web de un negocio sin iniciar sesión, publicada y en borrador. | La publicada devuelve 200; la que está en BORRADOR devuelve 404. |
