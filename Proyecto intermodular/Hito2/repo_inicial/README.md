# LeadCraft AI

Aplicación móvil de reservas de citas para pequeños negocios locales. Proyecto Intermodular de 2º DAM (curso 2026/2027).

**Autor:** Muñoz Córcoles, Kevin

## Objetivo

Que un negocio con cita previa (barbería, peluquería, fisioterapia, taller) pueda mostrar sus servicios y que sus clientes
reserven un hueco libre desde el móvil. El comerciante ve su agenda y confirma, cancela o completa las citas.

## Alcance (MVP)

- Registro e inicio de sesión con dos roles: cliente y comerciante.
- El comerciante gestiona su negocio, sus servicios y su horario semanal.
- El cliente consulta servicios y huecos libres, reserva, cancela y ve sus citas.
- El comerciante ve su agenda y cambia el estado de las citas.
- Control de reservas simultáneas: un hueco no puede reservarse dos veces.

Quedan fuera del MVP (ampliaciones): auditoría de comercios con Google Maps, generación de webs con IA, bot de WhatsApp,
recordatorios, varios profesionales por negocio y pagos.

## Tecnologías previstas

| Parte | Tecnología |
|---|---|
| App móvil | Flutter (Dart) |
| API REST | Java + Spring Boot, Spring Security (JWT), Spring Data JPA |
| Base de datos | MySQL |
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
