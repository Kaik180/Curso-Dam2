"""Memoria del Proyecto Intermodular (Hito 1 revisado + Hito 2) -> DOCX.

Uso: python build_memoria.py
Salida: ../Memoria_LeadCraft_Hito2_Kevin.docx  (los campos de índice se actualizan luego con Word).
"""
import os
import re

import docx
from docx.enum.section import WD_ORIENT, WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_COLOR_INDEX
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt, RGBColor
from PIL import Image

BASE = os.path.dirname(os.path.abspath(__file__))
DIAG = os.path.join(BASE, "..", "diagramas")
OUT = os.path.join(BASE, "..", "Memoria_LeadCraft_Hito2_Kevin.docx")

NAVY = RGBColor(10, 25, 47)
GREY = RGBColor(90, 100, 115)

import json
TABLES = []
doc = docx.Document()

# ------------------------------------------------------------------ página y estilos
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21), Cm(29.7)
sec.left_margin = sec.right_margin = Cm(2.5)
sec.top_margin, sec.bottom_margin = Cm(2.5), Cm(2.2)
TEXT_W = 16.0


def set_font(style, size, bold=False, italic=False, color=None):
    style.font.name = "Calibri"
    style.font.size = Pt(size)
    style.font.bold = bold
    style.font.italic = italic
    rpr = style.element.get_or_add_rPr()
    rf = rpr.find(qn("w:rFonts"))
    if rf is None:
        rf = parse_xml(f'<w:rFonts {nsdecls("w")}/>')
        rpr.append(rf)
    for a in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rf.set(qn(a), "Calibri")
    for a in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
        if rf.get(qn(a)) is not None:
            del rf.attrib[qn(a)]
    if color is not None:
        style.font.color.rgb = color


normal = doc.styles["Normal"]
set_font(normal, 11, color=RGBColor(0, 0, 0))
normal.paragraph_format.line_spacing = 1.5
normal.paragraph_format.space_after = Pt(6)
normal.paragraph_format.first_line_indent = Cm(0)
normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

for name, size in (("Heading 1", 14), ("Heading 2", 12), ("Heading 3", 12)):
    st = doc.styles[name]
    set_font(st, size, bold=True, color=NAVY)
    st.paragraph_format.line_spacing = 1.15
    st.paragraph_format.space_before = Pt(14 if name == "Heading 1" else 10)
    st.paragraph_format.space_after = Pt(6)
    st.paragraph_format.keep_with_next = True
    st.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
doc.styles["Heading 3"].font.italic = True

cap = doc.styles["Caption"]
set_font(cap, 10, bold=False, italic=False, color=RGBColor(0, 0, 0))
cap.paragraph_format.line_spacing = 1.0
cap.paragraph_format.space_before = Pt(6)
cap.paragraph_format.space_after = Pt(6)
cap.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT

for name in ("List Bullet", "List Number", "TOC 1", "TOC 2", "Table of Figures"):
    try:
        set_font(doc.styles[name], 11 if name.startswith("List") else 10.5, color=RGBColor(0, 0, 0))
    except KeyError:
        pass
doc.styles["List Bullet"].paragraph_format.line_spacing = 1.5
doc.styles["List Bullet"].paragraph_format.space_after = Pt(3)


# ------------------------------------------------------------------ utilidades
def field(par, instr, placeholder="1", size=None, bold=None):
    """Inserta un campo de Word (PAGE, SEQ, TOC...)."""
    def mk(xml):
        return parse_xml(xml % nsdecls("w"))
    r1 = par.add_run()
    r1._r.append(mk('<w:fldChar %s w:fldCharType="begin"/>'))
    r2 = par.add_run()
    it = mk('<w:instrText %s xml:space="preserve"/>')
    it.text = f" {instr} "
    r2._r.append(it)
    r3 = par.add_run()
    r3._r.append(mk('<w:fldChar %s w:fldCharType="separate"/>'))
    r4 = par.add_run(placeholder)
    r5 = par.add_run()
    r5._r.append(mk('<w:fldChar %s w:fldCharType="end"/>'))
    for r in (r1, r2, r3, r4, r5):
        if size:
            r.font.size = Pt(size)
        if bold is not None:
            r.font.bold = bold
    return r4


def rich(par, text, size=None, color=None):
    """**negrita**, _cursiva_ y [[pendiente]] (resaltado amarillo)."""
    tokens = re.split(r"(\*\*.+?\*\*|\[\[.+?\]\]|__.+?__)", text)
    for t in tokens:
        if not t:
            continue
        if t.startswith("**"):
            r = par.add_run(t[2:-2]); r.bold = True
        elif t.startswith("[["):
            r = par.add_run("[" + t[2:-2] + "]"); r.font.highlight_color = WD_COLOR_INDEX.YELLOW
        elif t.startswith("__"):
            r = par.add_run(t[2:-2]); r.italic = True
        else:
            r = par.add_run(t)
        if size:
            r.font.size = Pt(size)
        if color is not None:
            r.font.color.rgb = color
    return par


def P(text, align=None, after=None, keep=False):
    p = doc.add_paragraph()
    rich(p, text)
    if align is not None:
        p.alignment = align
    if after is not None:
        p.paragraph_format.space_after = Pt(after)
    if keep:
        p.paragraph_format.keep_with_next = True
    return p


def B(text):
    p = doc.add_paragraph(style="List Bullet")
    rich(p, text)
    return p


def H1(text, page_break=False):
    p = doc.add_heading(text, level=1)
    if page_break:
        p.paragraph_format.page_break_before = True
    return p


def H2(text):
    return doc.add_heading(text, level=2)


def caption(kind, text, keep_next=False, center=False):
    p = doc.add_paragraph(style="Caption")
    r = p.add_run(f"{kind} "); r.bold = True
    field(p, f"SEQ {kind} \\* ARABIC", "1", bold=True)
    p.add_run(". ").bold = True
    r = p.add_run(text); r.italic = True
    p.paragraph_format.keep_with_next = keep_next
    if center:
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    return p


def shade(cell, hex_color):
    tcPr = cell._tc.get_or_add_tcPr()
    tcPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:val="clear" w:color="auto" w:fill="{hex_color}"/>'))


def table(headers, rows, widths, title, header_fill="D9E2F3"):
    TABLES.append({"title": title, "headers": headers, "rows": rows})
    caption("Tabla", title, keep_next=True)
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False

    def fill(cell, text, bold=False):
        cell.paragraphs[0].text = ""
        par = cell.paragraphs[0]
        par.paragraph_format.line_spacing = 1.0
        par.paragraph_format.space_after = Pt(0)
        par.alignment = WD_ALIGN_PARAGRAPH.LEFT
        rich(par, text, size=9)
        if bold:
            for r in par.runs:
                r.bold = True

    for i, h in enumerate(headers):
        c = t.rows[0].cells[i]
        fill(c, h, bold=True)
        shade(c, header_fill)
    # cabecera repetida en cada página
    trPr = t.rows[0]._tr.get_or_add_trPr()
    trPr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            fill(cells[i], v)
    for row in t.rows:
        trPr = row._tr.get_or_add_trPr()
        trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        for i, w in enumerate(widths):
            row.cells[i].width = Cm(w)
        for c in row.cells:
            tcPr = c._tc.get_or_add_tcPr()
            tcPr.append(parse_xml(
                f'<w:tcMar {nsdecls("w")}><w:top w:w="40" w:type="dxa"/><w:left w:w="70" w:type="dxa"/>'
                f'<w:bottom w:w="40" w:type="dxa"/><w:right w:w="70" w:type="dxa"/></w:tcMar>'))
    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(4)
    sp.paragraph_format.line_spacing = 1.0
    return t


def figure(filename, title, width_cm=TEXT_W, max_h_cm=None):
    path = os.path.join(DIAG, filename)
    with Image.open(path) as im:
        w, h = im.size
    wcm = width_cm
    if max_h_cm and wcm * h / w > max_h_cm:
        wcm = max_h_cm * w / h
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.line_spacing = 1.0
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(path, width=Cm(wcm))
    caption("Figura", title, center=True)


def placeholder_box(text):
    t = doc.add_table(rows=1, cols=1)
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    c = t.rows[0].cells[0]
    c.width = Cm(TEXT_W)
    shade(c, "FFF8DC")
    par = c.paragraphs[0]
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    par.paragraph_format.line_spacing = 1.0
    par.paragraph_format.space_before = Pt(18)
    par.paragraph_format.space_after = Pt(18)
    r = par.add_run(text)
    r.font.size = Pt(10)
    r.font.color.rgb = GREY
    r.italic = True
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def code_block(lines):
    t = doc.add_table(rows=1, cols=1)
    t.style = "Table Grid"
    c = t.rows[0].cells[0]
    c.width = Cm(TEXT_W)
    shade(c, "F3F4F6")
    par = c.paragraphs[0]
    par.paragraph_format.line_spacing = 1.0
    par.paragraph_format.space_after = Pt(0)
    par.alignment = WD_ALIGN_PARAGRAPH.LEFT
    for i, ln in enumerate(lines):
        r = par.add_run(ln)
        r.font.name = "Consolas"
        r._r.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), "Consolas")
        r.font.size = Pt(9)
        if i < len(lines) - 1:
            r.add_break()
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


# ------------------------------------------------------------------ cabecera y pie
def style_hf(par, size=9):
    for r in par.runs:
        r.font.size = Pt(size)
        r.font.name = "Calibri"
        r.font.color.rgb = GREY


hp = sec.header.paragraphs[0]
hp.alignment = WD_ALIGN_PARAGRAPH.LEFT
hp.paragraph_format.line_spacing = 1.0
r = hp.add_run("[IMAGEN INSTITUCIONAL DEL CENTRO · pendiente de insertar]")
r.font.highlight_color = WD_COLOR_INDEX.YELLOW
r.font.size = Pt(9)

fp = sec.footer.paragraphs[0]
fp.alignment = WD_ALIGN_PARAGRAPH.LEFT
fp.paragraph_format.line_spacing = 1.0
fp.paragraph_format.tab_stops.add_tab_stop(Cm(TEXT_W), alignment=2)  # derecha
fp.add_run("Módulo: Proyecto Intermodular · 2º DAM · LeadCraft AI\tPágina ")
field(fp, "PAGE", "1")
fp.add_run(" de ")
field(fp, "NUMPAGES", "1")
style_hf(fp)

# ------------------------------------------------------------------ PORTADA
def center(text, size, bold=False, italic=False, color=None, after=6, before=0):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.line_spacing = 1.15
    r = p.add_run(text)
    r.font.size = Pt(size)
    r.bold = bold
    r.italic = italic
    if color is not None:
        r.font.color.rgb = color
    return p


center("PROYECTO INTERMODULAR", 12, True, color=GREY, before=60, after=30)
center("LeadCraft AI", 34, True, color=NAVY, after=8)
center("Web con IA y app de citas para pequeños negocios locales", 15, italic=True, color=NAVY, after=40)
center("Memoria del proyecto", 13, True, after=2)
center("Hito 1 (revisado) y Hito 2: diseño técnico y planificación", 12, after=50)
center("Ciclo Formativo de Grado Superior en Desarrollo de Aplicaciones Multiplataforma (2º DAM)", 12, after=30)
center("Muñoz Córcoles, Kevin", 13, True, after=4)
p = center("", 12, after=4)
rich(p, "DNI: [[pendiente: DNI con letra]]")
center("Convocatoria 2026/2027", 12, after=4)
center("Fecha de entrega del Hito 2: 18 de diciembre de 2026", 12, after=4)

# ------------------------------------------------------------------ ÍNDICES
doc.add_page_break()
p = doc.add_paragraph()
r = p.add_run("Índice general"); r.bold = True; r.font.size = Pt(14); r.font.color.rgb = NAVY
p.alignment = WD_ALIGN_PARAGRAPH.LEFT
tp = doc.add_paragraph()
tp.alignment = WD_ALIGN_PARAGRAPH.LEFT
field(tp, 'TOC \\o "1-2" \\h \\z \\u', "Pulsa F9 en Word para actualizar el índice.")

p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(18)
r = p.add_run("Índice de figuras"); r.bold = True; r.font.size = Pt(14); r.font.color.rgb = NAVY
p.alignment = WD_ALIGN_PARAGRAPH.LEFT
tp = doc.add_paragraph()
tp.alignment = WD_ALIGN_PARAGRAPH.LEFT
field(tp, 'TOC \\h \\z \\c "Figura"', "Pulsa F9 en Word para actualizar el índice de figuras.")

p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(18)
r = p.add_run("Índice de tablas"); r.bold = True; r.font.size = Pt(14); r.font.color.rgb = NAVY
p.alignment = WD_ALIGN_PARAGRAPH.LEFT
tp = doc.add_paragraph()
tp.alignment = WD_ALIGN_PARAGRAPH.LEFT
field(tp, 'TOC \\h \\z \\c "Tabla"', "Pulsa F9 en Word para actualizar el índice de tablas.")

# ------------------------------------------------------------------ 0. FEEDBACK
H1("0. Revisión del feedback del Hito 1", page_break=True)
P("Antes de empezar con los contenidos nuevos he leído el feedback de la docente y lo he tomado como lista de "
  "cosas que arreglar. Lo principal que me decía es que el proyecto era demasiado grande, que no quedaba claro qué "
  "iba a programar yo y que el texto sonaba poco personal. Estoy de acuerdo: en el Hito 1 quise meter demasiadas "
  "ideas a la vez. Esta memoria es la misma del Hito 1, pero con esos apartados corregidos y con los contenidos "
  "del Hito 2 añadidos a continuación.")
table(
    ["Observación de la docente", "Qué he cambiado", "Dónde"],
    [
        ["Documento poco personal, con redacción comercial y aspecto de generado con IA.",
         "He vuelto a escribir los apartados del Hito 1 con mis propias palabras y de forma más sencilla. He quitado las "
         "frases de marketing y las cifras que no puedo justificar.", "Apartado 1"],
        ["El MVP abarca demasiado (buscador, auditorías, web con IA, reservas y panel).",
         "El MVP pasa a ser la web del negocio generada con IA y una aplicación de citas, con su API y su base de datos. La importación desde Google Maps, la "
         "auditoría y el bot de WhatsApp pasan a ampliaciones futuras. La web con IA se queda porque es el núcleo de la idea.", "2.2"],
        ["No se sabe qué programo yo y qué delego en herramientas o servicios de IA.",
         "Añado un apartado que lo explica y una columna «quién lo hace» en la tabla de tecnologías. El backend, la "
         "base de datos y la app los programo yo.", "1.6 y 4.2"],
        ["Objetivos poco realistas (web en menos de 60 segundos) y cifras comerciales sin justificar.",
         "He eliminado esas cifras (60 segundos, 25 €/mes, 800–2.500 € de agencia). Los objetivos nuevos son "
         "comprobables con pruebas.", "2.1"],
        ["No existe caso de uso ni diagrama UML.",
         "He hecho el diagrama de casos de uso y he descrito el caso principal y dos más.", "3"],
        ["Riesgos: revisar protección de datos, información de Google Maps y límites de las API externas.",
         "He añadido riesgos sobre protección de datos (R4), condiciones de uso de Google Maps (R5) y APIs externas (R6).", "2.5"],
    ],
    [5.2, 8.6, 2.2],
    "Feedback del Hito 1 y cambios realizados",
)

# ------------------------------------------------------------------ 1. DESCRIPCIÓN (Hito 1 revisado)
H1("1. Descripción del proyecto (Hito 1 revisado)")
H2("1.1 Qué quiero desarrollar")
P("LeadCraft AI es una plataforma para que un negocio pequeño (barbería, peluquería, fisioterapia o taller) tenga su "
  "identidad digital sin saber programar ni diseñar: a partir de los datos del negocio (nombre, servicios, precios y "
  "horario), una IA genera su página web, y la aplicación le da una herramienta para trabajar, la gestión de citas. "
  "Nuestro cliente es el **comerciante**, que contrata el servicio. Hay dos tipos de usuario: el **comerciante** introduce "
  "los datos de su negocio, genera y publica su web y ve su agenda, donde puede confirmar, cancelar o marcar como "
  "completadas las citas; el **cliente final** es quien acude al negocio, mira los servicios, elige un día y un hueco "
  "libre y reserva su cita.")
P("El proyecto está formado por una app móvil hecha con Flutter, una API REST hecha con Spring Boot, una base de datos "
  "MySQL y la integración con un modelo de IA que redacta la web. En el Hito 1 propuse también buscar comercios en "
  "Google Maps y auditar su presencia digital. Eso lo he quitado del MVP porque eran varios proyectos en uno y no me "
  "daría tiempo a hacerlos bien. La generación de la web con IA sí se queda, porque es el núcleo de la idea. Mantengo "
  "el nombre LeadCraft AI para no perder la continuidad con el Hito 1.")
H2("1.2 Problema que quiero resolver")
P("Muchos negocios pequeños gestionan las citas por teléfono, por WhatsApp o en una agenda de papel, y muchos no tienen "
  "web o la tienen desactualizada. Eso obliga a interrumpir el trabajo para contestar, es fácil que se solapen dos citas "
  "o que se olvide una, y contratar la web y las herramientas por separado exige tiempo, dinero y conocimientos que no "
  "siempre tienen. Mi idea de partida es que, si la IA genera la web a partir de los datos del negocio y la misma "
  "aplicación gestiona las citas con los huecos libres siempre actualizados, digitalizarse les resulta más fácil. Es una "
  "hipótesis basada en lo que se ve en negocios de barrio; **no la he validado todavía con encuestas ni con datos "
  "reales**, y en el Hito 3 intentaré probar la app con algún comerciante o con personas de mi entorno.")
H2("1.3 Usuarios")
B("**Comerciante (nuestro cliente):** dueño o encargado del negocio, que contrata el servicio de LeadCraft. Necesita definir sus servicios y su horario, generar y publicar la web de su negocio y ver su agenda del día de un vistazo.")
B("**Cliente final:** persona que acude al negocio del comerciante y reserva desde el móvil. Necesita ver los servicios, los precios y los huecos libres, y poder consultar o cancelar sus citas.")
P("En el Hito 1 incluí un tercer perfil, el operador comercial que prospecta negocios. Desaparece del MVP junto con la parte de Google Maps.")
H2("1.4 Soluciones parecidas")
P("He mirado cuatro alternativas para saber qué ofrece cada una y qué me diferencia. Lo que escribo se basa en lo que "
  "he visto en sus webs, no he probado todas sus funciones.", keep=True)
table(
    ["Alternativa", "Qué hace", "Diferencia con mi proyecto"],
    [
        ["Agenda en papel o WhatsApp", "Es lo que usan muchos negocios pequeños hoy. No cuesta nada.",
         "No muestra huecos libres ni evita solapamientos; el comerciante contesta a mano."],
        ["Calendly", "Herramienta general para reservar reuniones con huecos libres.",
         "No está pensada para un catálogo de servicios con duración y precio de un comercio."],
        ["Treatwell", "Plataforma de reservas de belleza y bienestar con muchos negocios.",
         "El negocio depende de la plataforma y de sus condiciones. Mi proyecto es una app propia y pequeña, "
         "y además es una aplicación para aprender y demostrar lo programado en el ciclo."],
        ["Wix", "Creación de páginas web.",
         "Parte de los datos del negocio y añade sus herramientas de trabajo, como la app de citas."],
    ],
    [3.6, 5.6, 6.8],
    "Comparación con soluciones parecidas",
)
H2("1.5 Objetivos de Desarrollo Sostenible")
B("**ODS 8 (trabajo decente y crecimiento económico, meta 8.3):** una herramienta sencilla puede ayudar a que un negocio pequeño organice mejor su trabajo (Naciones Unidas, 2015).")
B("**ODS 9 (industria, innovación e infraestructura):** el proyecto aplica tecnología digital a un negocio tradicional.")
B("**ODS 11 (ciudades y comunidades sostenibles):** apoyar al comercio de proximidad.")
P("Son vínculos modestos: el proyecto no pretende medir un impacto real, sino orientarse hacia ellos.")
H2("1.6 Qué programo yo y qué no")
P("Esta es la parte que más me pedía la docente, así que la separo claramente.")
P("**Lo programo yo:**", after=2, keep=True)
B("La API REST: entidades, repositorios, servicios con las reglas de negocio, controladores, validaciones y gestión de errores.")
B("La seguridad: registro, login con JWT, contraseñas cifradas y control de permisos por rol.")
B("El cálculo de huecos libres y el control de reservas simultáneas.")
B("La integración con el modelo de IA: preparar los datos del negocio, enviarlos a la API del modelo, guardar la web generada y publicarla.")
B("El diseño de la base de datos MySQL, con sus restricciones y scripts.")
B("La app Flutter: pantallas, navegación, formularios y conexión con la API.")
B("Las pruebas unitarias y de integración, y el despliegue de la API en la nube.")
P("**Lo que utilizo ya hecho (no lo programo):**", after=2, keep=True)
B("Frameworks y librerías: Spring Boot, Spring Security, Spring Data JPA, Flutter y sus paquetes.")
B("MySQL como sistema gestor, el modelo de IA (por ejemplo Gemini) a través de su API, el proveedor de la nube, y Git, GitHub, Trello y Figma como herramientas de trabajo.")
P("**Inteligencia artificial:** en el MVP la IA se usa dentro de la aplicación para una sola cosa: redactar la web del "
  "negocio a partir de los datos que introduce el comerciante. No entreno ningún modelo: uso uno ya hecho, y programo "
  "yo cómo se le piden los datos y qué se hace con el resultado. El comerciante revisa el texto antes de publicarlo. "
  "Como apoyo al estudio también puedo usar asistentes de IA para resolver dudas o revisar textos, pero las decisiones "
  "de diseño y el código los decido, reviso y entiendo yo.")

# ------------------------------------------------------------------ 2. REQUISITOS (Hito 2 · 01)
H1("2. Requisitos y alcance del proyecto")
H2("2.1 Objetivos SMART")
P("Tras el feedback he rehecho los objetivos. Son seis, y cada uno se puede comprobar con una prueba o con algo "
  "que se pueda enseñar. Las fechas se refieren a los hitos del curso; ajustaré el día exacto al calendario de Aules.", keep=True)
table(
    ["ID", "Objetivo (específico)", "Cómo se mide", "Alcanzable y relevante", "Plazo"],
    [
        ["O1", "Programar una API REST con Spring Boot con CRUD de servicios, horarios y citas, y con registro y login con JWT para dos roles.",
         "Todos los endpoints del plan están en Swagger y devuelven los códigos HTTP correctos en las pruebas.",
         "Es lo visto en Acceso a Datos y es el núcleo del proyecto.", "Hito 3"],
        ["O2", "Guardar los datos en MySQL con las seis tablas del modelo y pruebas de persistencia.",
         "Las pruebas T1 a T22 del plan se ejecutan y pasan.",
         "Tamaño de modelo pequeño; practica integridad referencial.", "Hito 3"],
        ["O3", "Evitar que dos clientes finales reserven el mismo hueco.",
         "Una prueba lanza varias reservas simultáneas a la misma franja y solo una se confirma (T12).",
         "Requisito real de una agenda y encaja con Programación de Servicios y Procesos.", "Hito 3"],
        ["O4", "Hacer una app Flutter con login, servicios, reserva, mis citas, agenda del comerciante y pantallas para generar y publicar la web.",
         "Los dos flujos principales (el cliente final reserva y el comerciante confirma, y el comerciante genera y publica su web) se completan de principio a fin en un móvil o emulador Android.",
         "Parto de la app de demostración del Hito 1, que tiene pantallas con datos de ejemplo.", "Entrega final"],
        ["O5", "Desplegar la API en la nube y mantener el trabajo en un repositorio de GitHub con commits regulares.",
         "La API responde por HTTPS desde fuera de mi ordenador; el historial muestra commits repartidos por semanas.",
         "Hay proveedores con plan gratuito; se prueba pronto para evitar sorpresas.", "Entrega final"],
        ["O6", "Generar con IA la web de un negocio a partir de sus datos y publicarla para que se pueda ver por su enlace.",
         "Con los datos de un negocio de prueba, la API devuelve una web con sus servicios y precios que se puede publicar y ver sin iniciar sesión (T19 a T22).",
         "Un modelo de IA ya hecho redacta el texto y yo programo la integración. Se prueba pronto por los límites de la API.", "Entrega final"],
    ],
    [0.9, 4.4, 4.6, 4.3, 1.8],
    "Objetivos SMART revisados",
)
H2("2.2 MVP y ampliaciones")
P("El MVP es lo mínimo que tiene que funcionar para que la aplicación sirva. Para simplificarlo asumo que cada negocio "
  "tiene **una sola agenda** (un profesional) y que cada negocio tiene **un comerciante**.")
P("**Funcionalidades del MVP:**", after=2, keep=True)
B("Registro e inicio de sesión con dos roles: comerciante y cliente final.")
B("El comerciante crea su negocio, sus servicios (nombre, duración, precio) y su horario semanal.")
B("El comerciante genera con IA la web de su negocio a partir de esos datos, la revisa, la edita o la regenera y la publica.")
B("Cualquier persona puede ver la web publicada de un negocio por su enlace.")
B("El cliente final consulta los servicios y los huecos libres de un día.")
B("El cliente final reserva una cita y puede cancelarla; también consulta sus citas.")
B("El comerciante ve su agenda por día y cambia el estado de las citas (confirmar, cancelar, completar).")
P("**Ampliaciones (no entran en el MVP):** importar los datos del negocio desde Google Maps, recordatorios por "
  "notificación o email, varios profesionales por negocio, pago de señal, auditoría de comercios con Google Maps y bot de "
  "WhatsApp. Varias eran parte del Hito 1; las dejo apuntadas porque me siguen pareciendo interesantes, pero solo las "
  "haré si el MVP está terminado y probado.")
H2("2.3 Requisitos funcionales")
table(
    ["ID", "Tipo", "Requisito", "Prioridad"],
    [
        ["RF-01", "Funcional", "El sistema permitirá registrar usuarios con email y contraseña, con rol comerciante o cliente final.", "Alta"],
        ["RF-02", "Funcional", "El sistema permitirá iniciar sesión y devolverá un token JWT con caducidad.", "Alta"],
        ["RF-03", "Funcional", "El sistema permitirá al comerciante crear y editar los datos de su negocio.", "Alta"],
        ["RF-04", "Funcional", "El sistema permitirá al comerciante crear, editar y eliminar servicios con nombre, descripción, duración y precio.", "Alta"],
        ["RF-05", "Funcional", "El sistema permitirá al comerciante definir su horario semanal de atención.", "Alta"],
        ["RF-06", "Funcional", "El sistema permitirá al cliente final consultar los servicios de un negocio.", "Alta"],
        ["RF-07", "Funcional", "El sistema permitirá al cliente final consultar los huecos libres de un servicio en un día.", "Alta"],
        ["RF-08", "Funcional", "El sistema permitirá al cliente final reservar una cita en un hueco libre.", "Alta"],
        ["RF-09", "Funcional", "El sistema impedirá reservar un hueco ya ocupado, también cuando lleguen peticiones simultáneas.", "Alta"],
        ["RF-10", "Funcional", "El sistema permitirá al cliente final consultar y cancelar sus propias citas.", "Media"],
        ["RF-11", "Funcional", "El sistema permitirá al comerciante consultar su agenda por día y cambiar el estado de una cita.", "Alta"],
        ["RF-12", "Funcional", "El sistema cancelará de forma automática las citas pendientes que el comerciante no confirme en un plazo configurable.", "Baja"],
        ["RF-13", "Funcional", "El sistema permitirá al comerciante generar con IA la web de su negocio a partir de sus datos (nombre, dirección, servicios con precio y horario).", "Alta"],
        ["RF-14", "Funcional", "El sistema permitirá al comerciante revisar y editar la web generada, volver a generarla y publicarla; una web publicada se podrá ver por su enlace sin iniciar sesión.", "Alta"],
    ],
    [1.4, 1.9, 10.9, 1.8],
    "Requisitos funcionales",
)
H2("2.4 Requisitos no funcionales")
table(
    ["ID", "Tipo", "Requisito", "Prioridad"],
    [
        ["RNF-01", "Seguridad", "Las contraseñas se guardarán cifradas con BCrypt y nunca en texto claro.", "Alta"],
        ["RNF-02", "Seguridad", "Un cliente final solo podrá ver sus citas y un comerciante solo las de su negocio; el acceso a datos ajenos estará bloqueado.", "Alta"],
        ["RNF-03", "Protección de datos", "Solo se guardarán los datos necesarios (nombre, email y teléfono) y el usuario podrá borrar su cuenta. Las pruebas usarán datos ficticios. A la IA solo se enviarán los datos públicos del negocio, nunca datos personales de los clientes finales.", "Alta"],
        ["RNF-04", "Rendimiento", "La consulta de huecos libres responderá en menos de 2 segundos en el entorno de pruebas. Es un valor objetivo que mediré; si no se cumple, lo revisaré. La generación de la web puede tardar más, así que la app mostrará un aviso de carga.", "Media"],
        ["RNF-05", "Usabilidad", "Reservar una cita requerirá pocos pasos y los errores se explicarán con mensajes comprensibles.", "Media"],
        ["RNF-06", "Accesibilidad", "La app cuidará el contraste, el tamaño del texto y las etiquetas, siguiendo los criterios WCAG 2.1 AA (W3C, 2018).", "Media"],
        ["RNF-07", "Mantenibilidad", "El backend tendrá arquitectura por capas, la API estará documentada con OpenAPI y habrá pruebas automáticas.", "Media"],
        ["RNF-08", "Configuración", "Las claves y datos de conexión (también la clave de la API de IA) irán en variables de entorno y no se subirán al repositorio.", "Alta"],
        ["RNF-09", "Sostenibilidad", "Las listas se paginarán, las respuestas llevarán solo los datos necesarios y la app no cargará imágenes pesadas.", "Baja"],
        ["RNF-10", "Uso de la IA", "El comerciante podrá revisar y editar el texto generado antes de publicarlo, y la web generada se guardará para no repetir llamadas innecesarias a la IA.", "Media"],
    ],
    [1.5, 2.8, 10.0, 1.7],
    "Requisitos no funcionales",
)
H2("2.5 Riesgos")
P("Revisé los riesgos del Hito 1, que eran pocos y muy generales, y he añadido los que me señaló la docente. "
  "Cada riesgo tiene una gravedad (baja, media o alta) y una medida preventiva.", keep=True)
table(
    ["ID", "Tipo", "Riesgo", "Grav.", "Motivo", "Medida preventiva"],
    [
        ["R1", "Técnico", "Dos clientes finales reservan el mismo hueco.", "Alta",
         "Dos peticiones a la vez pueden pasar la comprobación antes de que se guarde ninguna.",
         "Transacción con bloqueo al reservar y prueba con varios hilos (T12)."],
        ["R2", "Técnico", "Errores al calcular los huecos libres.", "Media",
         "Hay muchos casos límite: fin de jornada, duraciones que no caben, citas contiguas.",
         "Pruebas unitarias de los casos límite antes de conectar la app."],
        ["R3", "Técnico", "Fallos en la autenticación y los permisos.", "Alta",
         "Hay datos personales y un error deja ver citas de otros.",
         "Usar Spring Security y BCrypt, sin inventar criptografía; pruebas de permisos (T5, T6, T13, T15)."],
        ["R4", "Protección de datos", "Tratamiento de datos personales de clientes finales y comerciantes.", "Alta",
         "Se guardan nombre, email y teléfono, que son datos personales según el RGPD (Reglamento 2016/679).",
         "Guardar solo lo necesario, usar HTTPS, permitir borrar la cuenta, incluir un aviso de privacidad básico y probar solo con datos ficticios."],
        ["R5", "API externa", "Condiciones de uso de Google Maps.", "Media",
         "Si en el futuro uso Places, sus condiciones limitan cómo se pueden guardar sus datos y hay cuotas de uso.",
         "Queda fuera del MVP. Antes de usarla revisaré las condiciones, limitaré la clave y no guardaré datos que no pueda guardar."],
        ["R6", "API externa", "Fallos, límites o coste de la API del modelo de IA.", "Media",
         "Es un servicio externo con cuotas y precios que cambian, y puede fallar o tardar.",
         "Usar el plan gratuito, guardar la web generada para no repetir llamadas, poner la IA detrás de una interfaz propia para poder cambiar de modelo, probar con la IA simulada y devolver un error controlado si falla (T21)."],
        ["R7", "Gestión", "No llegar a tiempo.", "Alta",
         "El proyecto convive con otros módulos y yo trabajo solo.",
         "MVP pequeño, sprints cortos, prioridades MoSCoW y lo no esencial al final."],
        ["R8", "Gestión", "Curva de aprendizaje de Spring Security y de conectar Flutter con la API.", "Media",
         "Son partes nuevas para mí.",
         "Hacer pronto un flujo completo de punta a punta (por ejemplo login) y ampliar a partir de ahí."],
        ["R9", "Técnico", "Límites del plan gratuito de la nube.", "Media",
         "La base de datos o el servidor gratuito pueden dormirse o tener límites.",
         "Probar el despliegue pronto y tener un plan B (ejecutar en local para la demo)."],
        ["R10", "Calidad", "La IA inventa o redacta mal el contenido de la web.", "Media",
         "Un modelo puede añadir datos que el negocio no tiene o usar un tono que no encaja.",
         "Enviar solo los datos del negocio, pedir que no invente información y que el comerciante revise y edite antes de publicar."],
        ["R11", "API externa", "Coste o cambios de la API de WhatsApp.", "Baja",
         "Tiene cuotas, precios y condiciones que cambian.",
         "Queda fuera del MVP; si se añade, irá detrás de una interfaz propia."],
    ],
    [0.9, 1.7, 2.7, 1.1, 4.8, 4.8],
    "Riesgos del proyecto",
)

# ------------------------------------------------------------------ 3. CASOS DE USO (02)
H1("3. Diseño funcional y casos de uso")
H2("3.1 Caso de uso principal revisado")
P("El caso de uso del Hito 1 era un flujo largo de prospección, venta e implantación que mezclaba Google Maps, IA y "
  "contratación. Al reducir el MVP ya no es representativo, así que lo sustituyo por dos casos que definen la "
  "aplicación: **reservar una cita** (el del cliente final), que describo aquí con todo detalle, y **generar la web del "
  "negocio** (el del comerciante, CU-04), en el apartado 3.3.")
table(
    ["Campo", "Descripción"],
    [
        ["Caso de uso", "CU-01 Reservar cita"],
        ["Actor", "Cliente final"],
        ["Precondición", "El cliente final tiene sesión iniciada y el negocio tiene al menos un servicio y un horario definidos."],
        ["Flujo principal",
         "1) El cliente final abre un negocio y ve sus servicios. 2) Elige un servicio. 3) Elige un día. 4) El sistema muestra los huecos libres. "
         "5) El cliente final elige un hueco y confirma. 6) El sistema guarda la cita como PENDIENTE y la muestra en «Mis citas»."],
        ["Flujos alternativos",
         "A) Otro cliente final reserva el mismo hueco antes: el sistema responde con un error 409 y la app propone elegir otro hueco. "
         "B) No quedan huecos ese día: se muestra un mensaje y se puede elegir otro día. C) La sesión ha caducado: se pide iniciar sesión de nuevo."],
        ["Postcondición", "Existe una cita en estado PENDIENTE y ese hueco deja de aparecer como libre."],
    ],
    [3.4, 12.6],
    "Descripción del caso de uso CU-01 Reservar cita",
)
H2("3.2 Diagrama de casos de uso")
P("El diagrama muestra los dos actores y los casos de uso del MVP. Las ampliaciones aparecen aparte con línea discontinua para diferenciarlas de lo imprescindible.", keep=True)
figure("casos_uso.png", "Diagrama de casos de uso del MVP y ampliaciones futuras", max_h_cm=11.5)
H2("3.3 Tres casos de uso adicionales")
P("**CU-02 Gestionar agenda (actor: comerciante).** El comerciante abre su agenda y elige un día. El sistema le muestra "
  "las citas ordenadas por hora con el nombre del cliente final, el servicio y el estado. Al abrir una cita puede confirmarla, "
  "cancelarla o marcarla como completada. Si cancela, el hueco vuelve a estar libre.")
P("**CU-03 Gestionar servicios y horarios (actor: comerciante).** El comerciante crea, edita o elimina los servicios de su "
  "negocio (nombre, duración y precio) y define los días y las horas en los que atiende. El sistema valida los datos, "
  "por ejemplo que la duración sea positiva y que la hora de fin sea posterior a la de inicio. Estos datos son los que "
  "se usan para calcular los huecos libres del cliente final y para generar la web del negocio.")
P("**CU-04 Generar la web del negocio (actor: comerciante).** Con su negocio, sus servicios y su horario ya dados de alta, "
  "el comerciante pulsa «Generar mi web». La API reúne esos datos (nombre, dirección, teléfono, servicios con precio y "
  "horario) y se los envía al modelo de IA, que redacta el contenido de la web. La app muestra una vista previa y la web "
  "queda en estado BORRADOR. El comerciante puede editarla, volver a generarla o publicarla; una web PUBLICADA se puede "
  "ver por su enlace sin iniciar sesión. Si la IA falla o tarda demasiado, la API devuelve un error controlado, no se "
  "pierde la web anterior y el comerciante puede reintentarlo.")

# ------------------------------------------------------------------ 4. ARQUITECTURA (03)
H1("4. Arquitectura y tecnologías")
H2("4.1 Diagrama de arquitectura")
P("Parto del diagrama del Hito 1 y lo he simplificado. Ahora hay tres bloques que programo yo (app, API y base de datos); "
  "el modelo de IA es un servicio externo que la API llama para generar la web, y Google Maps y WhatsApp aparecen como "
  "ampliaciones, no como parte del sistema.", keep=True)
figure("arquitectura.png", "Arquitectura general actualizada de LeadCraft AI", max_h_cm=10.5)
P("La app Flutter se comunica con la API mediante HTTPS y JSON, enviando el token JWT en cada petición. En la API, "
  "la petición pasa por la capa de seguridad, llega a un controlador, que llama a un servicio con las reglas de negocio, "
  "y este usa los repositorios para leer y guardar en MySQL. Una tarea programada cancela las citas pendientes caducadas (RF-12).")
P("Para generar la web, el cliente de IA de la API reúne los datos del negocio, los envía por HTTPS a la API del modelo de IA "
  "y guarda el resultado en la tabla pagina_web. La web publicada se sirve desde la propia API, sin iniciar sesión.")
H2("4.2 Tecnologías elegidas")
table(
    ["Componente", "Tecnología", "Para qué la uso", "Quién lo hace"],
    [
        ["App móvil", "Flutter (Dart)", "Pantallas, navegación, formularios y llamadas a la API.", "Lo programo yo"],
        ["Backend", "Java con Spring Boot", "API REST, reglas de negocio y validaciones.", "Lo programo yo"],
        ["Seguridad", "Spring Security, JWT y BCrypt", "Login, roles y cifrado de contraseñas.", "Lo configuro y programo yo con la librería"],
        ["Persistencia", "Spring Data JPA (Hibernate)", "Acceso a la base de datos desde Java.", "Lo programo yo (entidades y repositorios)"],
        ["Base de datos", "MySQL", "Guardar usuarios, negocios, servicios, horarios, citas y páginas web.", "La diseño yo; el gestor es MySQL"],
        ["Inteligencia artificial", "API de un modelo de IA (por ejemplo Gemini)", "Redactar el contenido de la web a partir de los datos del negocio.", "Lo uso ya hecho; programo yo la integración"],
        ["Documentación de la API", "OpenAPI / Swagger UI (springdoc)", "Describir y probar los endpoints.", "Se genera a partir de mi código"],
        ["Pruebas", "JUnit 5, Mockito y MockMvc", "Pruebas unitarias y de integración.", "Las programo yo"],
        ["Control de versiones", "Git y GitHub", "Historial del proyecto y copia en la nube.", "Lo uso yo"],
        ["Despliegue", "Proveedor cloud por decidir", "Publicar la API y la base de datos.", "Lo configuro yo"],
    ],
    [3.0, 3.8, 5.6, 3.6],
    "Tecnologías del proyecto",
)
H2("4.3 Por qué estas tecnologías")
P("**Spring Boot y MySQL.** En el Hito 1 puse FastAPI y SQLite o PostgreSQL. Lo cambio porque en Acceso a Datos "
  "trabajo con Java y bases de datos relacionales, y quiero que el backend sea justo lo que se evalúa en el ciclo. Un "
  "modelo relacional es además el adecuado para citas, servicios y usuarios, que están muy relacionados entre sí.")
P("**Flutter.** Es el framework de Programación Multimedia y Dispositivos Móviles. Ya tengo una app de demostración del "
  "Hito 1 con pantallas y datos de ejemplo, de la que aprovecho el estilo y parte de la pantalla de agenda.")
P("**Modelo de IA.** Uso un modelo ya hecho a través de su API en lugar de entrenar uno propio, porque lo que me "
  "interesa es integrarlo en la aplicación. Gemini es la opción que barajo; antes de decidir revisaré sus límites y "
  "condiciones, y la integración irá detrás de una interfaz propia para poder cambiar de modelo.")
P("**Reservas simultáneas.** Para el control de concurrencia, al reservar la API bloquea la fila del negocio dentro de una "
  "transacción, comprueba que el hueco sigue libre y guarda la cita. Así, dos peticiones a la vez para el mismo hueco "
  "se atienden una detrás de otra y la segunda recibe un error. Es lo que prueba T12.")
P("**Alcance.** No uso microservicios, colas ni más servicios en la nube de los necesarios: para un MVP de un solo "
  "desarrollador una API monolítica por capas es más fácil de entender, de probar y de desplegar.")
P("**Mejoras respecto al Hito 1:** concreto el backend y la base de datos, saco Google Maps y WhatsApp del núcleo y dejo solo la IA que genera la web, añado "
  "seguridad y la tarea programada, y represento con más detalle la comunicación entre componentes.")

# ------------------------------------------------------------------ 5. MODELO DE DATOS (04)
H1("5. Modelo de datos inicial")
H2("5.1 Diagrama entidad-relación")
figure("modelo_er.png", "Diagrama entidad-relación del MVP", max_h_cm=12.5)
H2("5.2 Explicación del modelo")
P("El modelo tiene seis entidades. **Usuario** guarda a comerciantes y clientes finales y se distingue por el campo rol "
  "(COMERCIANTE o CLIENTE_FINAL). **Negocio** pertenece a un usuario comerciante. **Servicio**, **Horario** y "
  "**PaginaWeb** pertenecen a un negocio. **Cita** une a un cliente final con un servicio y guarda cuándo empieza y "
  "termina, y su estado (PENDIENTE, CONFIRMADA, CANCELADA o COMPLETADA). La página web guarda el contenido generado y su "
  "estado (BORRADOR o PUBLICADA).")
table(
    ["Relación", "Cardinalidad", "Explicación"],
    [
        ["Usuario – Negocio", "1:N", "Un comerciante puede ser propietario de varios negocios, aunque en el MVP uso uno."],
        ["Negocio – Servicio", "1:N", "Un negocio ofrece varios servicios y cada servicio es de un solo negocio."],
        ["Negocio – Horario", "1:N", "Un negocio tiene varios tramos horarios, por ejemplo uno por día."],
        ["Usuario – Cita", "1:N", "Un cliente final puede reservar muchas citas; cada cita es de un solo cliente final."],
        ["Servicio – Cita", "1:N", "Un servicio puede estar en muchas citas; cada cita es de un solo servicio."],
        ["Negocio – Página web", "1:1", "Un negocio tiene una página web y cada página web es de un solo negocio."],
    ],
    [4.0, 2.6, 9.4],
    "Relaciones y cardinalidades",
)
P("**Decisiones del modelo.** La cita no guarda el negocio porque se obtiene a través del servicio y así evito datos "
  "repetidos. El email del usuario es único. El precio será un decimal exacto (DECIMAL) y no un número de coma flotante. "
  "En el MVP las fechas se guardan en la hora local del negocio, sin tratar zonas horarias. El diseño físico "
  "(tipos exactos, índices y restricciones) lo cerraré en el Hito 3. La web generada se guarda como texto en pagina_web, "
  "con un solo registro por negocio.")
P("**Comprobación frente a las funcionalidades.**", after=2, keep=True)
table(
    ["Funcionalidad", "Tablas que intervienen"],
    [
        ["Registro y login (RF-01, RF-02)", "usuario"],
        ["Negocio, servicios y horario (RF-03 a RF-05)", "negocio, servicio, horario"],
        ["Consultar servicios y huecos libres (RF-06, RF-07)", "servicio, horario, cita (para ver las ocupadas)"],
        ["Reservar y cancelar (RF-08 a RF-10)", "cita, servicio, usuario"],
        ["Agenda del comerciante (RF-11, RF-12)", "cita, servicio, negocio"],
        ["Generar, editar y publicar la web (RF-13, RF-14)", "pagina_web, negocio, servicio, horario"],
    ],
    [8.0, 8.0],
    "Funcionalidades y tablas necesarias",
)

# ------------------------------------------------------------------ 6. INTERFACES (05)
H1("6. Diseño de interfaces y prototipo")
P("El prototipo del Hito 1 eran mockups sueltos del proyecto grande. Para este hito lo rehago en Figma centrado en el "
  "MVP: pantallas completas, con elementos y conectadas entre sí, de manera que pueda programar la app a partir de ellas.")
P("**Enlace al prototipo en Figma (modo presentación, sin pedir permisos):** [[pendiente: pegar enlace]]")
H2("6.1 Pantallas")
table(
    ["ID", "Pantalla", "Rol", "Elementos principales"],
    [
        ["P1", "Inicio de sesión", "Ambos", "Email, contraseña, botón Entrar, enlace a registro, mensaje de error."],
        ["P2", "Registro", "Ambos", "Nombre, email, teléfono, contraseña, elección de rol, botón Crear cuenta."],
        ["P3", "Servicios del negocio", "Cliente final", "Lista de tarjetas con nombre, duración y precio; botón Reservar."],
        ["P4", "Elegir día y hueco", "Cliente final", "Selector de día, lista de huecos libres, botón Continuar."],
        ["P5", "Confirmar reserva", "Cliente final", "Resumen de servicio, día y hora; campo de notas; botón Confirmar."],
        ["P6", "Mis citas", "Cliente final", "Lista de citas con estado, botón Cancelar con confirmación."],
        ["P7", "Agenda", "Comerciante", "Selector de día, citas por hora con estado."],
        ["P8", "Detalle de cita", "Comerciante", "Datos del cliente final y botones Confirmar, Cancelar y Completar."],
        ["P9", "Mis servicios", "Comerciante", "Lista de servicios, botón Añadir, formulario de servicio."],
        ["P10", "Horario semanal", "Comerciante", "Un tramo por día con hora de inicio y de fin."],
        ["P11", "Generar mi web", "Comerciante", "Botón Generar con aviso de carga, vista previa, edición del texto y botones Regenerar y Publicar."],
        ["P12", "Web del negocio", "Cualquiera", "Página publicada con la información, los servicios y los precios del negocio; se ve en el navegador sin iniciar sesión."],
    ],
    [1.1, 3.8, 2.6, 8.5],
    "Pantallas del prototipo",
)
H2("6.2 Navegación y flujos")
B("**Cliente final:** Inicio de sesión → Servicios → Elegir día y hueco → Confirmar reserva → Mis citas.")
B("**Comerciante:** Inicio de sesión → Agenda → Detalle de cita → cambiar estado.")
B("**Comerciante (configuración):** Agenda → Mis servicios → formulario de servicio, y Agenda → Horario semanal.")
B("**Comerciante (web):** Agenda → Generar mi web → vista previa → Publicar; la web publicada se abre desde su enlace (Web del negocio).")
P("La app mostrará una barra de navegación inferior distinta según el rol: Servicios y Mis citas para el cliente final; Agenda, Servicios, Horario y Mi web para el comerciante.")
H2("6.3 Coherencia visual y usabilidad")
B("**Color:** azul marino (#0A192F) para texto y barras y verde azulado (#00B496) para la acción principal. El texto de los botones verdes es azul marino, no blanco, para mantener el contraste (aproximadamente 6,7:1, por encima del 4,5:1 de WCAG 2.1 AA).")
B("**Tipografía:** Roboto, la de Flutter por defecto, para no cargar fuentes extra.")
B("**Componentes:** botones, tarjetas, campos de formulario con validación y etiquetas de estado reutilizadas en todas las pantallas.")
B("**Estados:** el estado de una cita se muestra con texto además de color, para que no dependa solo del color.")
B("**Mensajes:** los errores explican qué ha pasado y qué hacer («Ese hueco ya no está libre, elige otro»), y se pide confirmación antes de cancelar una cita.")
H2("6.4 Capturas del prototipo")
placeholder_box("[PENDIENTE: insertar aquí capturas de las pantallas P1 a P12 desde Figma, con su pie de figura]")
P("**Mejora respecto al Hito 1:** paso de bocetos del proyecto grande a pantallas del MVP, conectadas y definidas con suficiente detalle para implementarlas.")

# ------------------------------------------------------------------ 7. PLANIFICACIÓN (06)
H1("7. Planificación, metodología, Trello y GitHub")
H2("7.1 Metodología")
P("Trabajo solo, así que uso Scrum de forma ligera: sprints de dos semanas, un Product Backlog ordenado por prioridad y "
  "una revisión al final de cada sprint, sin repartir roles. El seguimiento lo llevo con un tablero Kanban en Trello. "
  "Para decidir qué va antes uso MoSCoW (imprescindible, importante, opcional).")
P("Durante Navidad no programo la app: cierro el prototipo de Figma, preparo el entorno (proyecto Spring Boot, MySQL y repositorio) "
  "y reorganizo esta memoria según el índice final.")
H2("7.2 Sprints y primeras funcionalidades")
P("Las fechas son orientativas y las ajustaré al calendario del módulo.", keep=True)
table(
    ["Sprint", "Periodo", "Contenido"],
    [
        ["Sprint 1", "Enero", "Proyecto Spring Boot, base de datos, registro y login con JWT, negocio, servicios y horario (B1 a B3)."],
        ["Sprint 2", "Enero – febrero", "Huecos libres, reservar con control de concurrencia, mis citas, cancelar y agenda en la API; pruebas y Swagger (B4 a B7, B10, B11)."],
        ["Sprint 3", "Febrero – marzo", "Generación de la web con IA en la API (B14) y app Flutter del cliente final: login, servicios, reserva y mis citas (B8)."],
        ["Sprint 4", "Marzo – abril", "App del comerciante con las pantallas de la web (B9, B15), tarea programada, despliegue en la nube y pruebas finales (B12, B13)."],
    ],
    [2.0, 3.0, 11.0],
    "Sprints previstos",
)
table(
    ["ID", "Tarjeta del Product Backlog", "Prioridad", "Sprint"],
    [
        ["B1", "Registro y login con JWT y dos roles", "Imprescindible", "1"],
        ["B2", "CRUD de negocio y servicios", "Imprescindible", "1"],
        ["B3", "Horario semanal del negocio", "Imprescindible", "1"],
        ["B4", "Cálculo de huecos libres de un día", "Imprescindible", "2"],
        ["B5", "Reservar cita con control de reservas simultáneas", "Imprescindible", "2"],
        ["B6", "Mis citas y cancelar cita", "Imprescindible", "2"],
        ["B7", "Agenda del comerciante y cambio de estado", "Imprescindible", "2"],
        ["B8", "App Flutter del cliente final", "Imprescindible", "3"],
        ["B9", "App Flutter del comerciante", "Imprescindible", "4"],
        ["B10", "Documentación OpenAPI", "Importante", "2"],
        ["B11", "Pruebas unitarias y de integración (continuo)", "Imprescindible", "1 a 4"],
        ["B12", "Despliegue de la API en la nube", "Importante", "4"],
        ["B13", "Tarea programada de citas caducadas", "Opcional", "4"],
        ["B14", "Generación de la web con IA en la API (integración, borrador, publicar y ver)", "Imprescindible", "3"],
        ["B15", "Pantallas Flutter para generar, editar y publicar la web", "Imprescindible", "4"],
    ],
    [1.2, 9.2, 3.4, 2.2],
    "Product Backlog inicial",
)
H2("7.3 Trello")
P("El tablero tiene las listas **Product Backlog**, **Sprint Backlog**, **Pendiente**, **En curso** y **Hecho**. Cada "
  "tarjeta de la tabla anterior tiene etiqueta de prioridad, fecha prevista y una lista de comprobación con sus pasos. Al "
  "empezar un sprint muevo las tarjetas elegidas al Sprint Backlog, y de ahí van pasando a En curso y Hecho. Como trabajo "
  "solo, no asigno responsables.")
P("**Enlace al tablero (acceso para la docente):** [[pendiente: pegar enlace]]")
placeholder_box("[PENDIENTE: insertar captura del tablero de Trello con fechas y estados]")
H2("7.4 GitHub y control de versiones")
P("Tengo preparado un repositorio privado con un README (objetivo, alcance, tecnologías y organización), un .gitignore para "
  "Java, Maven, Flutter y editores, y una estructura inicial de carpetas. La docente tendrá acceso como colaboradora.")
code_block([
    "leadcraft-app/",
    "├── docs/          (requisitos, plan de pruebas, decisiones)",
    "├── diagrams/      (casos de uso, arquitectura y modelo E-R)",
    "├── backend/       (API Spring Boot; se crea en el Sprint 1)",
    "├── app/           (app Flutter; se crea en el Sprint 3)",
    "├── README.md",
    "└── .gitignore",
])
P("**Cómo uso Git:** la rama main siempre tiene algo que funciona. Cada funcionalidad se desarrolla en una rama "
  "propia (por ejemplo feature/reservar-cita) y se une a main con una Pull Request cuando está probada, aunque "
  "trabaje solo, para que quede el historial. Hago commits pequeños y con un mensaje que explique el cambio. Los "
  "primeros son de documentación y diseño:")
B("«Añadir estructura inicial y README».")
B("«Añadir requisitos funcionales y no funcionales».")
B("«Añadir diagramas de casos de uso, arquitectura y modelo E-R».")
B("«Añadir plan de pruebas inicial».")
P("**Enlace al repositorio (privado):** [[pendiente: pegar enlace]]")
placeholder_box("[PENDIENTE: insertar captura del historial de commits en GitHub]")

# ------------------------------------------------------------------ 8. PRUEBAS (07)
H1("8. Plan de pruebas inicial")
P("Esta tabla recoge las pruebas que haré sobre el MVP. Todavía **no están ejecutadas ni programadas**; los resultados "
  "son lo que espero que pase. Incluye casos correctos, errores, permisos y fallos del servicio. En las pruebas la IA "
  "se simula con Mockito, para no depender del servicio externo ni gastar cuota.", keep=True)
table(
    ["ID", "Tipo", "Acción / datos de entrada", "Resultado esperado"],
    [
        ["T1", "Integración", "Registrar un usuario con datos válidos.", "Respuesta 201; el usuario se guarda y la contraseña no se guarda en claro."],
        ["T2", "Integración", "Registrar un email que ya existe.", "Error 409 con mensaje claro."],
        ["T3", "Integración", "Iniciar sesión con credenciales correctas.", "Respuesta 200 con token JWT."],
        ["T4", "Integración", "Iniciar sesión con contraseña incorrecta.", "Error 401 sin indicar qué dato falla."],
        ["T5", "Integración", "Pedir un endpoint protegido sin token.", "Error 401."],
        ["T6", "Integración", "Un cliente final intenta crear un servicio.", "Error 403 (rol no permitido)."],
        ["T7", "Unitaria", "Crear un servicio con duración 0 o precio negativo.", "Error 400 con el campo incorrecto indicado."],
        ["T8", "Unitaria", "Calcular huecos libres de un día con horario y citas existentes.", "Lista de huecos que respeta el horario, la duración y las citas."],
        ["T9", "Unitaria", "Calcular huecos de un día en el que el negocio cierra.", "Lista vacía."],
        ["T10", "Integración", "Reservar un hueco libre.", "Respuesta 201; cita en estado PENDIENTE."],
        ["T11", "Integración", "Reservar un hueco ya ocupado.", "Error 409; no se crea la cita."],
        ["T12", "Concurrencia", "Lanzar varias reservas a la vez para el mismo hueco.", "Solo una se crea; las demás reciben 409."],
        ["T13", "Integración", "Un cliente final consulta una cita de otro cliente final.", "Acceso denegado (403 o 404)."],
        ["T14", "Integración", "El cliente final cancela su cita.", "Estado CANCELADA y el hueco vuelve a estar libre."],
        ["T15", "Integración", "Un comerciante confirma una cita de su negocio y otra de un negocio ajeno.", "La suya pasa a CONFIRMADA; la ajena da 403."],
        ["T16", "Unitaria", "Reservar un hueco en una fecha pasada.", "Error 400."],
        ["T17", "Integración", "Ejecutar la tarea programada con una cita pendiente caducada.", "La cita pasa a CANCELADA."],
        ["T18", "Fallo de servicio", "Parar la base de datos y pedir una reserva desde la app.", "La app muestra un error controlado y conserva lo que el usuario había escrito; la API no se cae."],
        ["T19", "Integración", "Generar la web de un negocio con servicios y horario (con la IA simulada).", "Respuesta 200; la web queda en BORRADOR y su contenido incluye los servicios y los precios del negocio."],
        ["T20", "Integración", "Un comerciante intenta generar o publicar la web de un negocio ajeno.", "Error 403."],
        ["T21", "Fallo de servicio", "Generar la web con la API de IA caída o con el tiempo de espera agotado.", "Error controlado; la API no se cae y se conserva la web anterior."],
        ["T22", "Integración", "Ver la web de un negocio sin iniciar sesión, publicada y en borrador.", "La publicada devuelve 200; la que está en BORRADOR devuelve 404."],
    ],
    [1.1, 2.3, 6.3, 6.3],
    "Plan de pruebas previsto del MVP",
)

# ------------------------------------------------------------------ 9. REFERENCIAS
H1("9. Referencias")
refs = [
    "Naciones Unidas. (2015). __Transformar nuestro mundo: la Agenda 2030 para el Desarrollo Sostenible__ (A/RES/70/1). https://sdgs.un.org/es/2030agenda",
    "Parlamento Europeo y Consejo de la Unión Europea. (2016). __Reglamento (UE) 2016/679, de 27 de abril de 2016, relativo a la protección de las personas físicas en lo que respecta al tratamiento de datos personales__. Diario Oficial de la Unión Europea, L 119. https://eur-lex.europa.eu/eli/reg/2016/679/oj",
    "Schwaber, K. y Sutherland, J. (2020). __La Guía Scrum__. https://scrumguides.org/",
    "Spring. (s. f.). __Spring Boot reference documentation__. https://docs.spring.io/spring-boot/",
    "Flutter. (s. f.). __Flutter documentation__. https://docs.flutter.dev/",
    "World Wide Web Consortium. (2018). __Web Content Accessibility Guidelines (WCAG) 2.1__. https://www.w3.org/TR/WCAG21/",
]
for rf in refs:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.left_indent = Cm(1.0)
    p.paragraph_format.first_line_indent = Cm(-1.0)
    p.paragraph_format.line_spacing = 1.5
    rich(p, rf)

# ------------------------------------------------------------------ ANEXO A (apaisado)
new = doc.add_section(WD_SECTION.NEW_PAGE)
new.orientation = WD_ORIENT.LANDSCAPE
new.page_width, new.page_height = Cm(29.7), Cm(21)
new.left_margin = new.right_margin = Cm(2.0)
new.top_margin, new.bottom_margin = Cm(2.2), Cm(1.8)
fpp = new.footer.paragraphs[0]
H1("Anexo A. Versiones ampliadas de los diagramas")
P("Incluyo los tres diagramas a tamaño de página completa para que se lean bien.", after=2)
figure("casos_uso.png", "Diagrama de casos de uso (versión ampliada)", width_cm=25.5, max_h_cm=13.2)
doc.add_page_break()
figure("arquitectura.png", "Arquitectura general (versión ampliada)", width_cm=25.5, max_h_cm=14.5)
doc.add_page_break()
figure("modelo_er.png", "Modelo entidad-relación (versión ampliada)", width_cm=25.5, max_h_cm=14.5)

doc.core_properties.title = "LeadCraft AI - Memoria del Proyecto Intermodular (Hito 2)"
doc.core_properties.author = "Muñoz Córcoles, Kevin"
doc.save(OUT)
with open(os.path.join(BASE, "tablas.json"), "w", encoding="utf-8") as fh:
    json.dump(TABLES, fh, ensure_ascii=False, indent=1)
print("ok", OUT)
