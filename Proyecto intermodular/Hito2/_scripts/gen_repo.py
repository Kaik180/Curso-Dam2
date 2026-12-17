"""Genera el esqueleto del repositorio privado (Hito 2) en ../repo_inicial a partir de las tablas de la memoria."""
import json
import os
import shutil

BASE = os.path.dirname(os.path.abspath(__file__))
HITO = os.path.join(BASE, "..")
REPO = os.path.join(HITO, "repo_inicial")
tables = {t["title"]: t for t in json.load(open(os.path.join(BASE, "tablas.json"), encoding="utf-8"))}


def md_table(t):
    h = t["headers"]
    out = ["| " + " | ".join(h) + " |", "|" + "|".join("---" for _ in h) + "|"]
    for r in t["rows"]:
        out.append("| " + " | ".join(c.replace("|", "\\|").replace("**", "") for c in r) + " |")
    return "\n".join(out)


def write(rel, text):
    p = os.path.join(REPO, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


write("README.md", """# LeadCraft AI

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
""")

write(".gitignore", """# --- Java / Maven / Gradle ---
target/
build/
*.class
*.jar
*.war
.gradle/

# --- Flutter / Dart ---
.dart_tool/
.flutter-plugins
.flutter-plugins-dependencies
.packages
**/android/.gradle/
**/android/local.properties
**/ios/Pods/

# --- IDEs ---
.idea/
*.iml
.vscode/
*.swp

# --- Secretos y configuración local (nunca subir) ---
.env
.env.*
application-local.properties
application-local.yml
*.keystore
*.jks
key.properties

# --- Sistema operativo ---
.DS_Store
Thumbs.db
~$*
""")

write("docs/requisitos.md", "# Requisitos\n\n## Requisitos funcionales\n\n"
      + md_table(tables["Requisitos funcionales"]) + "\n\n## Requisitos no funcionales\n\n"
      + md_table(tables["Requisitos no funcionales"]) + "\n")

write("docs/plan_pruebas.md", "# Plan de pruebas inicial\n\nPruebas previstas para el MVP. Todavía no están ejecutadas ni programadas.\n\n"
      + md_table(tables["Plan de pruebas previsto del MVP"]) + "\n")

for f in ("casos_uso.png", "arquitectura.png", "modelo_er.png"):
    os.makedirs(os.path.join(REPO, "diagrams"), exist_ok=True)
    shutil.copy(os.path.join(HITO, "diagramas", f), os.path.join(REPO, "diagrams", f))

for d in ("backend", "app"):
    write(f"{d}/.gitkeep", "")

# --- guion de pendientes para Kevin ---
write("../PENDIENTE_Kevin.md", """# Lo que falta del Hito 2 (solo lo puedes hacer tú)

Entrega: viernes 18 de diciembre de 2026, en Aules (PDF + DOCX de la memoria y anexos).

## 1. Normas de redacción de Aules
- [ ] Copia aquí el documento «Normas para la Redacción del Proyecto» y la imagen institucional.
- [ ] Insertar la imagen en la cabecera (hoy hay un aviso amarillo) y escribir el DNI con letra en la portada.
- [ ] Revisar portada: título original, título descriptivo, titulación, apellidos y nombre, DNI, convocatoria y fecha.

## 2. Figma
- [ ] Crear el prototipo con las pantallas P1 a P12 de la tabla 11 y conectarlas (flujos del apartado 6.2).
- [ ] Compartir en modo presentación, con enlace accesible **sin pedir permisos**.
- [ ] Pegar el enlace y las capturas en el apartado 6 de la memoria.

## 3. Trello
- [ ] Crear el tablero con las listas: Product Backlog, Sprint Backlog, Pendiente, En curso, Hecho.
- [ ] Crear una tarjeta por cada fila de la tabla 13 (B1 a B15) con etiqueta MoSCoW y fecha.
- [ ] Dar acceso a la docente (s.dianezjuan@edu.gva.es), pegar el enlace y una captura en el apartado 7.3.

## 4. GitHub (repositorio privado)
La carpeta `repo_inicial/` ya contiene README, .gitignore, docs/ y diagrams/. Desde una terminal:

```powershell
cd "ruta\\a\\repo_inicial"
git init -b main
git add README.md .gitignore backend app
git commit -m "Añadir estructura inicial y README"
git add docs/requisitos.md
git commit -m "Añadir requisitos funcionales y no funcionales"
git add diagrams
git commit -m "Añadir diagramas de casos de uso, arquitectura y modelo E-R"
git add docs/plan_pruebas.md
git commit -m "Añadir plan de pruebas inicial"
```

- [ ] Crear el repositorio **privado** en GitHub (por ejemplo `leadcraft-app`) y enlazarlo: `git remote add origin <url>` y `git push -u origin main`.
- [ ] Añadir a la docente como colaboradora (Settings > Collaborators).
- [ ] Pegar el enlace y una captura del historial de commits en el apartado 7.4.

## 5. Antes de entregar
- [ ] Abrir el DOCX en Word, pulsar Ctrl+A y F9 para actualizar índices, y exportar de nuevo el PDF.
- [ ] Leer la memoria entera y cambiar lo que no sea como lo harías tú (la docente quiere ver tus decisiones).
- [ ] Comprobar que la docente puede abrir los enlaces de Figma, Trello y GitHub.
""")
print("repo ok")
