# Lo que falta del Hito 2 (solo lo puedes hacer tú)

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
cd "ruta\a\repo_inicial"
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
