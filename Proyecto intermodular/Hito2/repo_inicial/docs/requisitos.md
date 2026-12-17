# Requisitos

## Requisitos funcionales

| ID | Tipo | Requisito | Prioridad |
|---|---|---|---|
| RF-01 | Funcional | El sistema permitirá registrar usuarios con email y contraseña, con rol comerciante o cliente final. | Alta |
| RF-02 | Funcional | El sistema permitirá iniciar sesión y devolverá un token JWT con caducidad. | Alta |
| RF-03 | Funcional | El sistema permitirá al comerciante crear y editar los datos de su negocio. | Alta |
| RF-04 | Funcional | El sistema permitirá al comerciante crear, editar y eliminar servicios con nombre, descripción, duración y precio. | Alta |
| RF-05 | Funcional | El sistema permitirá al comerciante definir su horario semanal de atención. | Alta |
| RF-06 | Funcional | El sistema permitirá al cliente final consultar los servicios de un negocio. | Alta |
| RF-07 | Funcional | El sistema permitirá al cliente final consultar los huecos libres de un servicio en un día. | Alta |
| RF-08 | Funcional | El sistema permitirá al cliente final reservar una cita en un hueco libre. | Alta |
| RF-09 | Funcional | El sistema impedirá reservar un hueco ya ocupado, también cuando lleguen peticiones simultáneas. | Alta |
| RF-10 | Funcional | El sistema permitirá al cliente final consultar y cancelar sus propias citas. | Media |
| RF-11 | Funcional | El sistema permitirá al comerciante consultar su agenda por día y cambiar el estado de una cita. | Alta |
| RF-12 | Funcional | El sistema cancelará de forma automática las citas pendientes que el comerciante no confirme en un plazo configurable. | Baja |
| RF-13 | Funcional | El sistema permitirá al comerciante generar con IA la web de su negocio a partir de sus datos (nombre, dirección, servicios con precio y horario). | Alta |
| RF-14 | Funcional | El sistema permitirá al comerciante revisar y editar la web generada, volver a generarla y publicarla; una web publicada se podrá ver por su enlace sin iniciar sesión. | Alta |

## Requisitos no funcionales

| ID | Tipo | Requisito | Prioridad |
|---|---|---|---|
| RNF-01 | Seguridad | Las contraseñas se guardarán cifradas con BCrypt y nunca en texto claro. | Alta |
| RNF-02 | Seguridad | Un cliente final solo podrá ver sus citas y un comerciante solo las de su negocio; el acceso a datos ajenos estará bloqueado. | Alta |
| RNF-03 | Protección de datos | Solo se guardarán los datos necesarios (nombre, email y teléfono) y el usuario podrá borrar su cuenta. Las pruebas usarán datos ficticios. A la IA solo se enviarán los datos públicos del negocio, nunca datos personales de los clientes finales. | Alta |
| RNF-04 | Rendimiento | La consulta de huecos libres responderá en menos de 2 segundos en el entorno de pruebas. Es un valor objetivo que mediré; si no se cumple, lo revisaré. La generación de la web puede tardar más, así que la app mostrará un aviso de carga. | Media |
| RNF-05 | Usabilidad | Reservar una cita requerirá pocos pasos y los errores se explicarán con mensajes comprensibles. | Media |
| RNF-06 | Accesibilidad | La app cuidará el contraste, el tamaño del texto y las etiquetas, siguiendo los criterios WCAG 2.1 AA (W3C, 2018). | Media |
| RNF-07 | Mantenibilidad | El backend tendrá arquitectura por capas, la API estará documentada con OpenAPI y habrá pruebas automáticas. | Media |
| RNF-08 | Configuración | Las claves y datos de conexión (también la clave de la API de IA) irán en variables de entorno y no se subirán al repositorio. | Alta |
| RNF-09 | Sostenibilidad | Las listas se paginarán, las respuestas llevarán solo los datos necesarios y la app no cargará imágenes pesadas. | Baja |
| RNF-10 | Uso de la IA | El comerciante podrá revisar y editar el texto generado antes de publicarlo, y la web generada se guardará para no repetir llamadas innecesarias a la IA. | Media |
