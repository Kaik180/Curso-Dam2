# LeadCraft AI

Plataforma para que un negocio pequeño tenga su web generada con IA y su app de citas. Proyecto Intermodular de 2º DAM (curso 2026/2027).

**Autor:** Muñoz Córcoles, Kevin

## Objetivo

Que un negocio con cita previa (barbería, peluquería, fisioterapia, taller) tenga su página web generada con IA a partir de
sus datos y una app para gestionar sus citas. El comerciante (quien contrata el servicio) publica su web y ve su agenda; sus
clientes finales consultan los servicios y reservan un hueco libre desde el móvil.

## Alcance (MVP)

- Registro e inicio de sesión con dos roles: comerciante y cliente final.
- El comerciante gestiona su negocio, sus servicios y su horario semanal.
- El comerciante genera con IA la web de su negocio, la revisa, la edita y la publica; cualquiera puede verla por su enlace.
- El cliente final consulta servicios y huecos libres, reserva, cancela y ve sus citas.
- El comerciante ve su agenda y cambia el estado de las citas.
- Control de reservas simultáneas: un hueco no puede reservarse dos veces.

Quedan fuera del MVP (ampliaciones): importar datos desde Google Maps, auditoría de comercios, bot de WhatsApp,
recordatorios, varios profesionales por negocio y pagos.

## Tecnologías previstas

| Parte | Tecnología |
|---|---|
| App móvil | Flutter (Dart) |
| API REST | Java + Spring Boot, Spring Security (JWT), Spring Data JPA |
| Base de datos | MySQL |
| IA | API de un modelo de IA (por ejemplo Gemini), detrás de una interfaz propia |
| Documentación de la API | OpenAPI / Swagger UI |
| Pruebas | JUnit 5, Mockito, MockMvc |
| Despliegue | Proveedor cloud por decidir |

## Organización del repositorio

```
leadcraft-app/
├── docs/        requisitos y plan de pruebas
├── diagrams/    casos de uso, arquitectura y modelo E-R
├── backend/     API Spring Boot (se crea en el Sprint 1)
├── app/         app Flutter (se crea en el Sprint 3)
├── README.md
└── .gitignore
```

## Forma de trabajo

- Metodología Scrum ligera con sprints de dos semanas y tablero Kanban en Trello.
- `main` siempre contiene algo que funciona; cada funcionalidad va en una rama `feature/...` y se une con Pull Request.
- Commits pequeños con mensaje en español que explique el cambio.

## Estado

Hito 2: análisis y diseño completados (documentación y diagramas). Todavía no hay código de la aplicación.
