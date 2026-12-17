"""Contenido único de la memoria Hito 1 + Hito 2 (lo usan el generador de PDF y el de DOCX).

Texto en HTML mínimo: <b>, <i> y <a href='...'>.
Elementos: ("part", clave) · ("sec", clave) · ("p", html) · ("bullets", [(negrita, texto)])
           ("table", cabecera, filas, anchos_pt) · ("fig", ruta, pie, ancho_pt) · ("pagebreak",)
"""
import os

BASE = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
DIAG = os.path.join(BASE, "diagramas")
IMG = os.path.join(BASE, "img")

TITLE = "LeadCraft AI: memoria Hito 1 y Hito 2"
AUTHOR = "Kevin Muñoz Córcoles"

TOC = [
    ("part", "h1", "Hito 1: la idea del proyecto"),
    ("sec", "1.1", "Qué quiero desarrollar"),
    ("sec", "1.2", "Problema que quiero resolver"),
    ("sec", "1.3", "Usuarios"),
    ("sec", "1.4", "Soluciones parecidas"),
    ("sec", "1.5", "Objetivos de Desarrollo Sostenible"),
    ("sec", "1.6", "Fases del proyecto"),
    ("sec", "1.7", "Qué programo yo y qué no"),
    ("part", "h2", "Hito 2: diseño técnico y planificación"),
    ("sec", "2.1", "Objetivos SMART"),
    ("sec", "2.2", "Requisitos funcionales"),
    ("sec", "2.3", "Requisitos no funcionales"),
    ("sec", "2.4", "Riesgos"),
    ("sec", "2.5", "Casos de uso"),
    ("sec", "2.6", "Arquitectura y tecnologías"),
    ("sec", "2.7", "Modelo de datos"),
    ("sec", "2.8", "Pantallas"),
    ("sec", "2.9", "Planificación"),
    ("sec", "2.10", "Plan de pruebas"),
    ("sec", "2.11", "Referencias"),
]
TITLES = {k: t for _, k, t in TOC}

COVER = {
    "badge": "PROYECTO INTERMODULAR • 2º DAM",
    "title": "LeadCraft AI",
    "subtitle": "Plataforma para crear la identidad digital de un negocio, con web y herramientas de trabajo "
                "como una app de citas",
    "hito": "HITO 1 Y HITO 2: MEMORIA DEL PROYECTO",
    "hito_sub": "La idea del proyecto, diseño técnico y planificación",
    "meta": [
        ("Alumno", "Kevin Muñoz Córcoles"),
        ("Curso", "2º Desarrollo de Aplicaciones Multiplataforma (DAM)"),
        ("Módulo", "Proyecto Intermodular | Convocatoria 2026/2027"),
        ("Fechas de entrega", "Hito 1, 23 de octubre de 2026 · Hito 2, 18 de diciembre de 2026"),
    ],
    "toc_title": "Índice de la memoria",
}
HEADER_TEXT = "Proyecto Intermodular - 2º DAM  |  Hito 1 y Hito 2: LeadCraft AI"
FOOTER_LEFT = "LeadCraft AI  •  Kevin Muñoz Córcoles"

REFS = [
    ("Naciones Unidas. (2015). <i>Transformar nuestro mundo: la Agenda 2030 para el Desarrollo Sostenible</i>.",
     "https://sdgs.un.org/es/2030agenda"),
    ("Parlamento Europeo y Consejo de la UE. (2016). <i>Reglamento (UE) 2016/679</i>.",
     "https://eur-lex.europa.eu/eli/reg/2016/679/oj"),
    ("Schwaber, K. y Sutherland, J. (2020). <i>La Guía Scrum</i>.", "https://scrumguides.org/"),
    ("Spring. (s. f.). <i>Spring Boot reference documentation</i>.", "https://docs.spring.io/spring-boot/"),
    ("Flutter. (s. f.). <i>Flutter documentation</i>.", "https://docs.flutter.dev/"),
    ("W3C. (2018). <i>Web Content Accessibility Guidelines (WCAG) 2.1</i>.", "https://www.w3.org/TR/WCAG21/"),
]


def content():
    c = []
    P, S = (lambda t: ("p", t)), (lambda k: ("sec", k))

    # ---------------- HITO 1 ----------------
    c += [("part", "h1"), S("1.1"),
          P("LeadCraft AI es una plataforma para que cualquier persona pueda registrarse y crear la "
            "<b>identidad digital de su negocio</b> sin saber programar ni diseñar."),
          P("La información puede llegar de dos formas: se obtiene de la ficha del negocio en Google Maps o la "
            "introduce el propio comerciante (nombre, servicios, precios, horario, fotos). A partir de esos datos, "
            "la IA crea de forma automatizada su <b>página web</b> y las <b>herramientas que necesita para "
            "trabajar</b>, como una app de citas."),
          P("Por ejemplo, un barbero se registra, indica cuál es su barbería en Google Maps, revisa los datos y "
            "añade sus servicios. LeadCraft le genera una web con su información y una agenda donde sus clientes "
            "finales pueden reservar."),
          S("1.2"),
          P("Muchos negocios pequeños no tienen web o la tienen desactualizada, y gestionan las citas por "
            "teléfono, por WhatsApp o en papel. Contratar la web por un lado y las herramientas por otro exige "
            "tiempo, dinero y conocimientos que no siempre tienen."),
          P("Mi hipótesis es que, si todo sale de una misma ficha del negocio y la IA hace el trabajo repetitivo, "
            "digitalizarse les resultará mucho más fácil. Todavía no la he validado con datos reales; en el Hito 3 "
            "intentaré probar la app con algún comerciante o con personas de mi entorno."),
          S("1.3"),
          ("bullets", [
              ("Comerciante (nuestro cliente)", "contrata el servicio de LeadCraft: crea la identidad digital de su negocio, configura sus servicios y su horario, genera su web con IA y gestiona sus citas."),
              ("Cliente final", "es quien acude al negocio del comerciante: descubre el negocio, ve sus servicios y precios y reserva una cita desde el móvil."),
          ]),
          S("1.4"),
          ("table", ["Alternativa", "Qué ofrece", "Qué aporta LeadCraft"],
           [["Papel o WhatsApp", "Gestión manual y gratuita", "Huecos libres a la vista y sin citas solapadas"],
            ["Calendly", "Reservas de reuniones", "Pensado para un negocio con servicios, duración y precio"],
            ["Treatwell o Booksy", "Reservas dentro de su plataforma", "El negocio tiene su propia identidad digital y su web"],
            ["Wix", "Creación de páginas web", "Parte de los datos del negocio y añade sus herramientas de trabajo"]],
           [105, 150, 260]),
          S("1.5"),
          ("bullets", [
              ("ODS 8, trabajo decente y crecimiento económico", "ayuda a que un negocio pequeño organice mejor su trabajo."),
              ("ODS 9, industria, innovación e infraestructura", "lleva tecnología digital e IA a negocios tradicionales."),
              ("ODS 11, ciudades y comunidades sostenibles", "apoya al comercio de proximidad."),
          ]),
          S("1.6"),
          P("La idea completa es grande, así que la construyo por fases."),
          P("<b>1) Fase 1, MVP de este curso:</b> registro del negocio con sus datos, generación de su página web con IA y su primera herramienta, la app de citas."),
          P("<b>2) Fase 2:</b> importar la información del negocio desde Google Maps."),
          P("<b>3) Fase 3:</b> nuevas herramientas automatizadas, como recordatorios o un bot de WhatsApp."),
          S("1.7"),
          P("<b>Lo programo yo:</b> la app en Flutter, la API REST en Spring Boot, la seguridad con JWT y roles, el "
            "diseño de la base de datos MySQL, el cálculo de huecos libres, la integración con el modelo de IA que genera la web, las pruebas y el despliegue."),
          P("<b>Lo utilizo ya hecho:</b> Spring Boot, Spring Security, Spring Data JPA, Flutter y sus paquetes, "
            "MySQL, un modelo de IA como Gemini a través de su API, Git, GitHub, Trello y Figma. En las fases futuras "
            "usaría la API de Google Places y WhatsApp Business."),
          P("En el MVP la IA se usa para generar la web del negocio a partir de los datos que introduce el comerciante; "
            "importar esos datos desde Google Maps queda para la Fase 2."),
          ("pagebreak",)]

    # ---------------- HITO 2 ----------------
    c += [("part", "h2"), P("El Hito 2 diseña la Fase 1: el registro del negocio, la generación de su web con IA y la app de citas."),
          S("2.1"),
          ("table", ["Objetivo", "Cómo se mide", "Plazo"],
           [["API REST con registro, login, servicios, horarios y citas", "Los endpoints están en Swagger y pasan sus pruebas", "Hito 3"],
            ["Persistencia en MySQL con seis tablas", "Las pruebas de persistencia pasan", "Hito 3"],
            ["Evitar reservas duplicadas", "Con varias reservas simultáneas al mismo hueco, solo se crea una", "Hito 3"],
            ["Web del negocio generada con IA", "Con los datos de un negocio de prueba se genera una web con sus servicios y precios, que se puede publicar y ver por su enlace", "Entrega final"],
            ["App Flutter para comerciante y cliente final", "Los dos flujos principales funcionan en Android", "Entrega final"],
            ["API desplegada y código en GitHub", "Responde por HTTPS y hay commits regulares", "Entrega final"]],
           [190, 235, 90]),
          S("2.2"),
          ("table", ["ID", "El sistema permitirá", "Prioridad"],
           [["RF-01", "Registrarse con email, contraseña y rol", "Alta"],
            ["RF-02", "Iniciar sesión y recibir un token JWT con caducidad", "Alta"],
            ["RF-03", "Al comerciante, crear y editar su negocio", "Alta"],
            ["RF-04", "Al comerciante, crear, editar y eliminar servicios", "Alta"],
            ["RF-05", "Al comerciante, definir su horario semanal", "Alta"],
            ["RF-06", "Al cliente final, encontrar un negocio y ver sus servicios", "Alta"],
            ["RF-07", "Al cliente final, ver los huecos libres de un día", "Alta"],
            ["RF-08", "Al cliente final, reservar una cita en un hueco libre", "Alta"],
            ["RF-09", "Impedir dos reservas en el mismo hueco, incluso simultáneas", "Alta"],
            ["RF-10", "Al cliente final, consultar y cancelar sus citas", "Media"],
            ["RF-11", "Al comerciante, ver su agenda y cambiar el estado de las citas", "Alta"],
            ["RF-12", "Cancelar automáticamente las citas pendientes sin confirmar en plazo", "Baja"],
            ["RF-13", "Al comerciante, generar con IA la web de su negocio a partir de sus datos", "Alta"],
            ["RF-14", "Al comerciante, revisar, regenerar y publicar su web; cualquier persona podrá verla por su enlace", "Media"]],
           [45, 380, 90]),
          S("2.3"),
          ("bullets", [
              ("Seguridad", "contraseñas con BCrypt, acceso solo a los datos propios y claves (también la de la IA) en variables de entorno."),
              ("Protección de datos", "se guardan solo los datos necesarios y el usuario puede borrar su cuenta (RGPD). A la IA solo se envían los datos públicos del negocio, nunca datos personales de los clientes finales."),
              ("Rendimiento", "la consulta de huecos libres debe responder en menos de 2 segundos en pruebas. La generación de la web puede tardar más, así que la app muestra un aviso de carga."),
              ("Usabilidad y accesibilidad", "pocos pasos para reservar, errores claros y criterios WCAG 2.1 AA."),
              ("Mantenibilidad", "arquitectura por capas, documentación OpenAPI y pruebas automáticas."),
              ("Uso de la IA", "el comerciante revisa y puede editar el texto generado antes de publicar su web."),
          ]),
          S("2.4"),
          ("table", ["Riesgo", "Gravedad", "Medida preventiva"],
           [["Dos clientes finales reservan el mismo hueco", "Alta", "Transacción con bloqueo y prueba con varios hilos"],
            ["Fallos de autenticación o permisos", "Alta", "Spring Security y pruebas de permisos"],
            ["Tratamiento de datos personales", "Alta", "Datos mínimos, HTTPS y datos ficticios en pruebas"],
            ["No llegar a tiempo", "Alta", "MVP pequeño, sprints cortos y MoSCoW"],
            ["Errores al calcular huecos libres", "Media", "Pruebas unitarias de los casos límite"],
            ["Curva de aprendizaje", "Media", "Hacer pronto un flujo completo, empezando por el login"],
            ["Límites del plan gratuito en la nube", "Media", "Probar pronto el despliegue y tener demo en local"],
            ["Condiciones de Google Maps", "Media", "Fuera del MVP; revisar términos antes de integrarlo"],
            ["Fallos, límites o coste de la API de IA", "Media", "Plan gratuito, guardar la web generada para no repetir llamadas, usar la IA detrás de una interfaz propia y probar con la IA simulada"],
            ["La IA inventa o redacta mal el contenido", "Media", "Enviar solo los datos del negocio y que el comerciante revise y edite antes de publicar"],
            ["Coste o cambios en las API de Google Maps y WhatsApp", "Baja", "Fuera del MVP; usarlas detrás de una interfaz propia"]],
           [170, 60, 285]),
          S("2.5"),
          P("<b>CU-01 Reservar cita (cliente final).</b> El cliente final, con sesión iniciada, elige un negocio, un servicio y un "
            "día. El sistema muestra los huecos libres, el cliente final confirma uno y la cita queda PENDIENTE. Si otra "
            "persona se adelanta, la API devuelve un error 409 y la app propone otro hueco."),
          P("<b>CU-02 Gestionar agenda (comerciante).</b> El comerciante elige un día, ve sus citas por hora y puede "
            "confirmarlas, cancelarlas o marcarlas como completadas. Si cancela, el hueco vuelve a estar libre."),
          P("<b>CU-03 Configurar el negocio (comerciante).</b> El comerciante da de alta su negocio, sus servicios "
            "con duración y precio y su horario semanal. El sistema valida los datos y los usa para calcular los "
            "huecos libres."),
          P("<b>CU-04 Generar la web del negocio (comerciante).</b> Con su negocio, servicios y horario ya dados de alta, "
            "el comerciante pulsa generar. La API envía esos datos al modelo de IA, que redacta el contenido de la web, y la "
            "app muestra una vista previa en estado BORRADOR. El comerciante puede editarla, volver a generarla o "
            "publicarla; una web PUBLICADA se puede ver por su enlace sin iniciar sesión. Si la IA falla, la API devuelve "
            "un error y el comerciante puede reintentarlo."),
          ("fig", os.path.join(DIAG, "casos_uso.png"), "Figura 1. Diagrama de casos de uso del MVP.", 330),
          S("2.6"),
          P("Una sola app móvil habla por HTTPS con una API monolítica por capas, que guarda los datos en MySQL y llama a un modelo de IA externo para generar la web."),
          ("table", ["Componente", "Tecnología", "Responsabilidad"],
           [["App móvil", "Flutter, Provider", "Pantallas de comerciante y cliente final según el rol"],
            ["Seguridad", "Spring Security, JWT, BCrypt", "Login y control de permisos"],
            ["API REST", "Java con Spring Boot", "Controladores, reglas de negocio y validaciones"],
            ["Persistencia", "Spring Data JPA, MySQL", "Acceso y almacenamiento de datos"],
            ["Tareas", "Spring @Scheduled", "Cancelar citas pendientes caducadas"],
            ["IA", "API de un modelo de IA (Gemini)", "Redactar el contenido de la web a partir de los datos del negocio"],
            ["Documentación y pruebas", "Swagger, JUnit 5, Mockito, MockMvc", "Describir y comprobar la API"]],
           [105, 160, 250]),
          ("fig", os.path.join(DIAG, "arquitectura.png"), "Figura 2. Arquitectura del sistema.", 430),
          S("2.7"),
          ("table", ["Tabla", "Campos principales", "Relaciones"],
           [["usuario", "id, nombre, email, password_hash, telefono, rol", "Un comerciante tiene negocios; un cliente final tiene citas"],
            ["negocio", "id, propietario_id, nombre, direccion, telefono", "Tiene muchos servicios y horarios, y una página web"],
            ["servicio", "id, negocio_id, nombre, descripcion, duracion_min, precio", "Tiene muchas citas"],
            ["horario", "id, negocio_id, dia_semana, hora_inicio, hora_fin", "Pertenece a un negocio"],
            ["cita", "id, cliente_final_id, servicio_id, inicio, fin, estado, notas, creada_en", "Une un cliente final con un servicio"],
            ["pagina_web", "id, negocio_id, contenido, estado, generada_en", "Pertenece a un negocio (una por negocio)"]],
           [60, 240, 215]),
          P("Los estados de una cita son PENDIENTE, CONFIRMADA, CANCELADA y COMPLETADA; los de una página web, BORRADOR y PUBLICADA. "
            "El rol de un usuario es COMERCIANTE o CLIENTE_FINAL."),
          ("fig", os.path.join(DIAG, "modelo_er.png"), "Figura 3. Modelo entidad-relación de la base de datos.", 340),
          S("2.8"),
          ("table", ["Pantalla", "Rol", "Contenido"],
           [["Inicio de sesión", "Ambos", "Email, contraseña y enlace a registro"],
            ["Registro", "Ambos", "Datos personales y elección de rol"],
            ["Buscar negocio", "Cliente final", "Lista y buscador de negocios"],
            ["Servicios del negocio", "Cliente final", "Servicios con duración y precio"],
            ["Elegir día y hueco", "Cliente final", "Selector de día y huecos libres"],
            ["Confirmar reserva", "Cliente final", "Resumen y notas"],
            ["Mis citas", "Cliente final", "Citas con su estado y opción de cancelar"],
            ["Mi negocio", "Comerciante", "Alta y edición de los datos del negocio"],
            ["Agenda", "Comerciante", "Citas del día por hora"],
            ["Detalle de cita", "Comerciante", "Confirmar, cancelar o completar"],
            ["Mis servicios", "Comerciante", "Alta y edición de servicios"],
            ["Horario semanal", "Comerciante", "Horas de atención por día"],
            ["Generar mi web", "Comerciante", "Botón de generar, vista previa, edición y publicación"],
            ["Web del negocio", "Cualquiera", "Página publicada con la información, los servicios y los precios del negocio"]],
           [120, 75, 320]),
          P("La app usa azul marino (#0A192F) y verde azulado (#00B496), tipografía Roboto y estados indicados con "
            "texto además de color."),
          P("Prototipo en Figma: [pendiente: enlace]"),
          ("fig", os.path.join(IMG, "Captura de pantalla 2026-12-16 180709.png"),
           "Figura 4. Capturas del prototipo en Figma.", 150),
          S("2.9"),
          P("Uso Scrum ligero, con sprints de dos semanas, prioridades MoSCoW y un tablero Kanban en Trello. En "
            "Navidad cierro el prototipo y preparo el entorno."),
          ("table", ["Sprint", "Periodo", "Contenido"],
           [["1", "Enero", "Proyecto, base de datos, login, negocio, servicios y horario"],
            ["2", "Enero y febrero", "Huecos libres, reservas, agenda, pruebas y Swagger"],
            ["3", "Febrero y marzo", "Generación de la web con IA y app Flutter del cliente final"],
            ["4", "Marzo y abril", "App del comerciante, despliegue y pruebas finales"]],
           [50, 100, 365]),
          P("Tablero de Trello: [pendiente: enlace y captura]"),
          P("Repositorio de GitHub, con ramas por funcionalidad y Pull Requests a main: "
            "[pendiente: enlace y captura de commits]"),
          S("2.10"),
          P("Las pruebas están planificadas y todavía no se han ejecutado."),
          ("table", ["ID", "Prueba", "Resultado esperado"],
           [["T1", "Registro con datos válidos", "201 y contraseña cifrada"],
            ["T2", "Registro con un email existente", "409"],
            ["T3", "Login correcto", "200 con token JWT"],
            ["T4", "Login con contraseña incorrecta", "401"],
            ["T5", "Endpoint protegido sin token", "401"],
            ["T6", "Un cliente final intenta crear un servicio", "403"],
            ["T7", "Servicio con duración 0 o precio negativo", "400"],
            ["T8", "Huecos de un día con citas", "Respeta horario, duración y citas"],
            ["T9", "Huecos de un día cerrado", "Lista vacía"],
            ["T10", "Reservar un hueco libre", "201, cita PENDIENTE"],
            ["T11", "Reservar un hueco ocupado", "409"],
            ["T12", "Varias reservas a la vez para el mismo hueco", "Solo se crea una"],
            ["T13", "Consultar la cita de otro cliente final", "403 o 404"],
            ["T14", "Cancelar una cita propia", "CANCELADA y hueco libre"],
            ["T15", "Confirmar una cita de un negocio ajeno", "403"],
            ["T16", "Reservar en una fecha pasada", "400"],
            ["T17", "Tarea programada con una cita caducada", "Pasa a CANCELADA"],
            ["T18", "Reservar con la base de datos parada", "Error controlado; la API no se cae"],
            ["T19", "Generar la web de un negocio con servicios (IA simulada)", "200; el contenido incluye sus servicios y precios"],
            ["T20", "Generar la web de un negocio ajeno", "403"],
            ["T21", "Generar la web con la IA caída", "Error controlado; la API no se cae"],
            ["T22", "Ver una web publicada sin iniciar sesión", "200; si está en BORRADOR, 404"]],
           [35, 280, 200]),
          S("2.11"),
          ("refs", REFS)]
    return c
