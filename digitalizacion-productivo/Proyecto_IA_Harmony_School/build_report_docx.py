import json
import os
import shutil
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FRAMES_DIR = os.path.join(BASE_DIR, "assets", "frames")
TIMELINE_PATH = os.path.join(BASE_DIR, "storyboard_final.json")
OUT_DOCX = os.path.join(BASE_DIR, "Informe_IA_Harmony_School_Kevin.docx")

C_PRIMARY = RGBColor(0x2E, 0x10, 0x65)
C_SECONDARY = RGBColor(0x6D, 0x28, 0xD9)
C_TEXT = RGBColor(0x1F, 0x24, 0x30)
C_MUTED = RGBColor(0x5A, 0x62, 0x75)

HEX_PRIMARY = "2E1065"
HEX_SECONDARY = "6D28D9"
HEX_LIGHT = "F5F3FF"
HEX_BORDER = "D8CCF0"


def set_cell_bg(cell, fill_hex):
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_pr.append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>'))


def set_cell_margins(cell, top=90, bottom=90, left=120, right=120):
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_pr.append(parse_xml(
        f'<w:tcMar {nsdecls("w")}>'
        f'<w:top w:w="{top}" w:type="dxa"/>'
        f'<w:bottom w:w="{bottom}" w:type="dxa"/>'
        f'<w:left w:w="{left}" w:type="dxa"/>'
        f'<w:right w:w="{right}" w:type="dxa"/>'
        f'</w:tcMar>'
    ))


def set_table_borders(table, color=HEX_BORDER, sz="4"):
    tbl_pr = table._tbl.tblPr
    tbl_pr.append(parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:bottom w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideH w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideV w:val="single" w:sz="{sz}" w:space="0" w:color="ECE7F8"/>'
        f'<w:left w:val="none"/><w:right w:val="none"/>'
        f'</w:tblBorders>'
    ))


def add_page_number_field(run):
    run._r.append(parse_xml(r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls('w')))
    run._r.append(parse_xml(r'<w:instrText %s xml:space="preserve"> PAGE </w:instrText>' % nsdecls('w')))
    run._r.append(parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls('w')))
    run._r.append(parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls('w')))


def add_toc_field(doc):
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.5
    run = p.add_run()
    run._r.append(parse_xml(r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls('w')))
    run._r.append(parse_xml(r'<w:instrText %s xml:space="preserve"> TOC \o "1-2" \h \z \u </w:instrText>' % nsdecls('w')))
    run._r.append(parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls('w')))
    placeholder = p.add_run("Actualice los campos en Word (F9) si los números de página no aparecen.")
    placeholder.font.name = "Calibri"
    placeholder.font.size = Pt(10)
    placeholder.font.italic = True
    placeholder.font.color.rgb = C_MUTED
    run_end = p.add_run()
    run_end._r.append(parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls('w')))

    settings = doc.settings.element
    update_fields = OxmlElement('w:updateFields')
    update_fields.set(qn('w:val'), 'true')
    settings.append(update_fields)


def format_time(sec: float) -> str:
    m = int(sec // 60)
    s = sec - m * 60
    return f"{m:02d}:{s:04.1f}"


def create_report():
    with open(TIMELINE_PATH, "r", encoding="utf-8") as f:
        timeline = json.load(f)

    total_s = timeline.get("total_duration_s", 42.34)
    doc = Document()

    # A4, 2.5 cm margins
    for section in doc.sections:
        section.page_width = Inches(8.27)
        section.page_height = Inches(11.69)
        section.top_margin = Inches(0.984)
        section.bottom_margin = Inches(0.984)
        section.left_margin = Inches(0.984)
        section.right_margin = Inches(0.984)
        section.different_first_page_header_footer = True

        hp = section.header.paragraphs[0]
        hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        hr = hp.add_run("Implementación de IA en Microempresas Locales · Harmony School")
        hr.font.name = "Calibri"
        hr.font.size = Pt(9)
        hr.font.color.rgb = C_MUTED

        fp = section.footer.paragraphs[0]
        fp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        fr1 = fp.add_run("Digitalización (2º DAM) · Kevin  |  Página ")
        fr1.font.name = "Calibri"
        fr1.font.size = Pt(9)
        fr1.font.color.rgb = C_MUTED
        fr2 = fp.add_run()
        fr2.font.name = "Calibri"
        fr2.font.size = Pt(9)
        fr2.font.bold = True
        fr2.font.color.rgb = C_PRIMARY
        add_page_number_field(fr2)

    # Required base style: Calibri 11, Justified, 1.5 line spacing
    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(11)
    normal.font.color.rgb = C_TEXT
    normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    normal.paragraph_format.line_spacing = 1.5
    normal.paragraph_format.space_after = Pt(6)

    h1 = doc.styles["Heading 1"]
    h1.font.name = "Calibri"
    h1.font.size = Pt(15)
    h1.font.bold = True
    h1.font.color.rgb = C_PRIMARY
    h1.paragraph_format.space_before = Pt(14)
    h1.paragraph_format.space_after = Pt(5)
    h1.paragraph_format.line_spacing = 1.2
    h1.paragraph_format.keep_with_next = True

    h2 = doc.styles["Heading 2"]
    h2.font.name = "Calibri"
    h2.font.size = Pt(12.5)
    h2.font.bold = True
    h2.font.color.rgb = C_SECONDARY
    h2.paragraph_format.space_before = Pt(10)
    h2.paragraph_format.space_after = Pt(3)
    h2.paragraph_format.line_spacing = 1.2
    h2.paragraph_format.keep_with_next = True

    def add_p(text, bold_prefix=""):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.space_after = Pt(6)
        if bold_prefix:
            rb = p.add_run(bold_prefix)
            rb.font.name = "Calibri"
            rb.font.size = Pt(11)
            rb.font.bold = True
            rb.font.color.rgb = C_PRIMARY
        r = p.add_run(text)
        r.font.name = "Calibri"
        r.font.size = Pt(11)
        r.font.color.rgb = C_TEXT
        return p

    def add_bullet(text, bold_prefix=""):
        p = doc.add_paragraph(style="List Bullet")
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.space_after = Pt(3)
        if bold_prefix:
            rb = p.add_run(bold_prefix)
            rb.font.name = "Calibri"
            rb.font.size = Pt(11)
            rb.font.bold = True
            rb.font.color.rgb = C_PRIMARY
        r = p.add_run(text)
        r.font.name = "Calibri"
        r.font.size = Pt(11)
        r.font.color.rgb = C_TEXT
        return p

    def add_table(headers, rows, col_widths):
        tbl = doc.add_table(rows=len(rows) + 1, cols=len(headers))
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        set_table_borders(tbl)

        hdr_trPr = tbl.rows[0]._tr.get_or_add_trPr()
        hdr_trPr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
        hdr_trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))

        for idx, title in enumerate(headers):
            c = tbl.rows[0].cells[idx]
            c.width = Inches(col_widths[idx])
            set_cell_bg(c, HEX_PRIMARY)
            set_cell_margins(c, top=100, bottom=100, left=120, right=120)
            c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            p = c.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.line_spacing = 1.15
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.keep_with_next = True
            r = p.add_run(title)
            r.font.name = "Calibri"
            r.font.size = Pt(10.5)
            r.font.bold = True
            r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

        for r_idx, row in enumerate(rows):
            row_trPr = tbl.rows[r_idx + 1]._tr.get_or_add_trPr()
            row_trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
            bg = HEX_LIGHT if r_idx % 2 == 1 else "FFFFFF"
            for c_idx, val in enumerate(row):
                c = tbl.rows[r_idx + 1].cells[c_idx]
                c.width = Inches(col_widths[c_idx])
                set_cell_bg(c, bg)
                set_cell_margins(c, top=85, bottom=85, left=120, right=120)
                c.vertical_alignment = WD_ALIGN_VERTICAL.TOP
                use_justify = (c_idx > 0 and col_widths[c_idx] >= 2.4)
                for l_idx, line in enumerate(val.split("\n")):
                    p = c.paragraphs[0] if l_idx == 0 else c.add_paragraph()
                    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY if use_justify else WD_ALIGN_PARAGRAPH.LEFT
                    p.paragraph_format.line_spacing = 1.25
                    p.paragraph_format.space_after = Pt(2 if l_idx < len(val.split("\n")) - 1 else 0)
                    r = p.add_run(line)
                    r.font.name = "Calibri"
                    r.font.size = Pt(10)
                    if c_idx == 0:
                        r.font.bold = True
                        r.font.color.rgb = C_PRIMARY
                    else:
                        r.font.color.rgb = C_TEXT

        sp = doc.add_paragraph()
        sp.paragraph_format.space_after = Pt(4)
        return tbl

    # =========================================================================
    # PORTADA
    # =========================================================================
    banner = doc.add_table(rows=1, cols=1)
    banner.alignment = WD_TABLE_ALIGNMENT.CENTER
    bc = banner.cell(0, 0)
    bc.width = Inches(6.3)
    set_cell_bg(bc, HEX_PRIMARY)
    set_cell_margins(bc, top=110, bottom=110, left=140, right=140)
    bp = bc.paragraphs[0]
    bp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    bp.paragraph_format.space_after = Pt(0)
    br = bp.add_run("DIGITALIZACIÓN APLICADA AL SISTEMA PRODUCTIVO  ·  2º DAM")
    br.font.name = "Calibri"
    br.font.size = Pt(11)
    br.font.bold = True
    br.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    p_sp = doc.add_paragraph()
    p_sp.paragraph_format.space_before = Pt(24)
    p_sp.paragraph_format.space_after = Pt(0)

    p_t = doc.add_paragraph()
    p_t.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_t.paragraph_format.line_spacing = 1.2
    p_t.paragraph_format.space_after = Pt(10)
    r1 = p_t.add_run("IMPLEMENTACIÓN DE IA EN MICROEMPRESAS LOCALES\n")
    r1.font.name = "Calibri"
    r1.font.size = Pt(23)
    r1.font.bold = True
    r1.font.color.rgb = C_PRIMARY
    r2 = p_t.add_run("Creación de Vídeo Publicitario con IA para Harmony School")
    r2.font.name = "Calibri"
    r2.font.size = Pt(15)
    r2.font.bold = True
    r2.font.color.rgb = C_SECONDARY

    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sub.paragraph_format.space_after = Pt(18)
    rs = p_sub.add_run("Informe del proceso de creación audiovisual, toma de datos y herramientas empleadas.")
    rs.font.name = "Calibri"
    rs.font.size = Pt(11)
    rs.font.italic = True
    rs.font.color.rgb = C_MUTED

    cover_frames = [
        os.path.join(FRAMES_DIR, "frame_scene_1.jpg"),
        os.path.join(FRAMES_DIR, "frame_scene_3.jpg"),
        os.path.join(FRAMES_DIR, "frame_scene_6.jpg"),
    ]
    if all(os.path.exists(fp) for fp in cover_frames):
        tbl_vis = doc.add_table(rows=1, cols=3)
        tbl_vis.alignment = WD_TABLE_ALIGNMENT.CENTER
        for idx, fp in enumerate(cover_frames):
            cell = tbl_vis.cell(0, idx)
            set_cell_margins(cell, top=20, bottom=20, left=55, right=55)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_after = Pt(0)
            p.add_run().add_picture(fp, width=Inches(1.48))
        p_cap = doc.add_paragraph()
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.space_before = Pt(4)
        p_cap.paragraph_format.space_after = Pt(18)
        rc = p_cap.add_run("Vista previa del vídeo de muestra generado para Harmony School (formato 9:16).")
        rc.font.name = "Calibri"
        rc.font.size = Pt(9.5)
        rc.font.italic = True
        rc.font.color.rgb = C_MUTED

    tbl_meta = doc.add_table(rows=1, cols=1)
    tbl_meta.alignment = WD_TABLE_ALIGNMENT.CENTER
    cm = tbl_meta.cell(0, 0)
    cm.width = Inches(6.0)
    set_cell_bg(cm, HEX_LIGHT)
    set_cell_margins(cm, top=130, bottom=130, left=200, right=200)
    set_table_borders(tbl_meta, color=HEX_SECONDARY, sz="8")

    meta_rows = [
        ("Alumno:", "Kevin"),
        ("Módulo:", "Digitalización Aplicada al Sistema Productivo (2º DAM)"),
        ("Rol:", "Sofía (creadora de contenido digital con IA)"),
        ("Cliente:", "Harmony School (escuela de música urbana y moderna)"),
        ("Curso:", "2025 - 2026"),
    ]
    for i, (k, v) in enumerate(meta_rows):
        pm = cm.paragraphs[0] if i == 0 else cm.add_paragraph()
        pm.alignment = WD_ALIGN_PARAGRAPH.LEFT
        pm.paragraph_format.line_spacing = 1.4
        pm.paragraph_format.space_after = Pt(2)
        rk = pm.add_run(f"{k:<12} ")
        rk.font.name = "Calibri"
        rk.font.size = Pt(11)
        rk.font.bold = True
        rk.font.color.rgb = C_PRIMARY
        rv = pm.add_run(v)
        rv.font.name = "Calibri"
        rv.font.size = Pt(11)
        rv.font.color.rgb = C_TEXT

    doc.add_page_break()

    # =========================================================================
    # TABLA DE CONTENIDO
    # =========================================================================
    p_toc = doc.add_paragraph()
    p_toc.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_toc.paragraph_format.space_after = Pt(10)
    rtoc = p_toc.add_run("Tabla de Contenido")
    rtoc.font.name = "Calibri"
    rtoc.font.size = Pt(17)
    rtoc.font.bold = True
    rtoc.font.color.rgb = C_PRIMARY

    add_toc_field(doc)
    doc.add_page_break()

    # =========================================================================
    # 1. INTRODUCCIÓN Y TOMA DE DATOS
    # =========================================================================
    doc.add_heading("1. Toma de Datos (Ficha Técnica)", level=1)
    add_p(
        "Asumiendo el rol de Sofía, creadora de contenido digital especializada en pequeños negocios locales, se ha "
        "preparado un vídeo promocional de muestra para Harmony School, una escuela de música urbana y moderna que "
        "imparte clases de canto, producción musical y composición. Antes de generar el material con IA, se ha "
        "definido la siguiente ficha técnica para validar todos los requisitos con la directora de la escuela."
    )

    ficha_rows = [
        ("Empresa", "Harmony School — Escuela de música urbana y moderna (clases de canto, producción musical y composición)."),
        ("Audiencia", "Jóvenes de 15 a 30 años interesados en música urbana, pop, R&B, producción de beats y composición, usuarios habituales de Instagram y TikTok."),
        ("Mensaje", "Captar nuevos alumnos invitándoles a reservar una primera clase de prueba gratuita. Transmitir el ambiente cercano y práctico de las clases, su estilo musical actual y la calidad de su profesorado especializado."),
        ("Plataforma", "Instagram Reels, TikTok y YouTube Shorts (formato vertical optimizado para móvil)."),
        ("Duración", f"42 segundos ({total_s:.2f} s exactos), ritmo ágil con bloques de 6 a 8 segundos por escena."),
        ("Diseño", "Formato 9:16 (1080×1920 px, 24 fps). Estética de estudio urbano moderno en tonos oscuros con luces neón morado (#8B5CF6), magenta (#EC4899) y cian (#06B6D4). Tipografía sans-serif en negrita (Bahnschrift/Calibri), 6 imágenes generadas por IA, voz sintética femenina en español, base musical urbana original a 96 BPM, movimiento Ken Burns, transiciones crossfade y subtítulos integrados."),
        ("Guion", "Estructura en 6 escenas: 1) Gancho y presentación; 2) Clases de canto moderno; 3) Producción musical en estudio; 4) Taller de composición; 5) Profesorado en activo y ambiente de comunidad; 6) Cierre y llamada a la acción (1ª clase gratis)."),
    ]
    add_table(["Campo", "Especificación del vídeo"], ficha_rows, [1.25, 5.05])

    # =========================================================================
    # 2. PROCESO DE GENERACIÓN DE CONTENIDO
    # =========================================================================
    doc.add_heading("2. Proceso de Generación de Contenido", level=1)
    add_p(
        "La creación del vídeo se ha dividido en cuatro fases coordinadas, combinando distintas herramientas de IA "
        "para obtener un resultado coherente, rápido y económico para una microempresa local:"
    )

    doc.add_heading("2.1. Redacción del guion y textos publicitarios", level=2)
    add_p(
        "A partir de la ficha técnica, se utilizó IA textual para estructurar el guion en 6 bloques breves siguiendo el "
        "esquema publicitario AIDA (atención, interés, deseo y acción). Se redactaron frases cortas y directas en "
        "español natural para que encajasen con los subtítulos en pantalla, junto con los titulares principales y el "
        "texto descriptivo de acompañamiento para publicar en redes sociales."
    )

    doc.add_heading("2.2. Generación de imágenes con estilo unificado", level=2)
    add_p(
        "Se generaron 6 imágenes originales en formato vertical 9:16 mediante IA de imagen. Para mantener la unidad "
        "visual entre todas las escenas, se aplicó siempre la misma línea estética en los prompts: ambiente real de "
        "estudio musical urbano, iluminación LED en morado, magenta y cian, espacio oscuro en la zona inferior para "
        "facilitar la lectura de los subtítulos y ausencia de textos o logotipos incrustados."
    )

    doc.add_heading("2.3. Síntesis de voz y música urbana", level=2)
    add_p(
        "La locución se generó con síntesis de voz neuronal en español (Microsoft Edge Neural TTS, voz es-ES-ElviraNeural) "
        "exportando un archivo de audio por cada escena para sincronizar con exactitud la duración de cada plano. Como "
        "fondo sonoro se creó una base musical urbana original a 96 BPM libre de derechos de autor, aplicando atenuación "
        "automática (ducking) cada vez que habla la locutora y normalizando el audio final al estándar de redes sociales."
    )

    doc.add_heading("2.4. Montaje final y revisión", level=2)
    add_p(
        "El montaje se realizó con Python, MoviePy, Pillow y FFmpeg a 1080×1920 px y 24 fps. A las imágenes se les "
        "aplicó movimiento suave (efecto Ken Burns), degradados oscuros para mejorar el contraste, etiquetas temáticas, "
        "subtítulos en la zona segura de Reels/TikTok, barra de progreso, ecualizador animado y transiciones crossfade. "
        "Tras exportar el vídeo se revisaron los fotogramas y el nivel de sonido, corrigiendo un icono de la etiqueta "
        "superior y reforzando el volumen general de la mezcla hasta -14,9 dB."
    )

    # =========================================================================
    # 3. CONTENIDO GENERADO Y DISTRIBUCIÓN EN EL VÍDEO
    # =========================================================================
    doc.add_heading("3. Contenido Generado y Distribución en el Vídeo", level=1)

    doc.add_heading("3.1. Texto de publicación para redes sociales", level=2)
    add_p(
        "«Tu sonido merece sonar en grande. Descubre Harmony School: clases de canto moderno, producción musical en "
        "estudio y composición creativa con profesorado en activo. Reserva ya tu 1ª clase de prueba gratuita "
        "escribiéndonos por mensaje directo o en www.harmonyschool.es. #HarmonySchool #MusicaUrbana #ClasesDeCanto "
        "#ProduccionMusical #ComposicionMusical»"
    )

    doc.add_heading("3.2. Distribución por escenas (Storyboard)", level=2)
    add_p(
        f"La siguiente tabla resume cómo se distribuyen las imágenes, textos en pantalla y locución a lo largo de los "
        f"{total_s:.2f} segundos del vídeo final:"
    )

    visual_short = {
        1: "Cantante joven en estudio con micrófono y luces neón.",
        2: "Profesora guiando a una alumna en clase de canto.",
        3: "Productor y alumno creando beats con MIDI y DAW.",
        4: "Dos músicos componiendo con guitarra, teclado y libreta.",
        5: "Grupo de alumnos y profesores ensayando juntos.",
        6: "Fondo oscuro con ondas sonoras neón, logo y botón CTA.",
    }
    sb_rows = []
    for sc in timeline.get("scenes", []):
        sid = sc["id"]
        sb_rows.append((
            f"Escena {sid}\n{format_time(sc['start_s'])}–{format_time(sc['end_s'])}",
            visual_short.get(sid, ""),
            f"{sc['headline']}\n({sc['subtext']})",
            f"«{sc['narration']}»",
        ))
    add_table(["Escena / Tiempo", "Imagen IA", "Texto en pantalla", "Locución"], sb_rows, [1.05, 1.55, 1.65, 2.05])

    doc.add_heading("3.3. Fotogramas del vídeo final", level=2)
    frame_paths = [os.path.join(FRAMES_DIR, f"frame_scene_{i}.jpg") for i in range(1, 7)]
    frame_labels = [
        "1. Gancho inicial",
        "2. Canto moderno",
        "3. Producción musical",
        "4. Composición",
        "5. Profesorado",
        "6. Cierre y CTA",
    ]
    if all(os.path.exists(fp) for fp in frame_paths):
        gal = doc.add_table(rows=4, cols=3)
        gal.alignment = WD_TABLE_ALIGNMENT.CENTER
        for idx in range(6):
            row_img = 0 if idx < 3 else 2
            row_cap = 1 if idx < 3 else 3
            col = idx % 3

            c_img = gal.cell(row_img, col)
            set_cell_margins(c_img, top=40, bottom=20, left=50, right=50)
            pi = c_img.paragraphs[0]
            pi.alignment = WD_ALIGN_PARAGRAPH.CENTER
            pi.paragraph_format.space_after = Pt(0)
            pi.add_run().add_picture(frame_paths[idx], width=Inches(1.55))

            c_cap = gal.cell(row_cap, col)
            set_cell_margins(c_cap, top=15, bottom=65, left=50, right=50)
            pc = c_cap.paragraphs[0]
            pc.alignment = WD_ALIGN_PARAGRAPH.CENTER
            pc.paragraph_format.space_after = Pt(0)
            rc = pc.add_run(frame_labels[idx])
            rc.font.name = "Calibri"
            rc.font.size = Pt(9.5)
            rc.font.bold = True
            rc.font.color.rgb = C_PRIMARY

        sp = doc.add_paragraph()
        sp.paragraph_format.space_after = Pt(4)

    # =========================================================================
    # 4. HERRAMIENTAS EMPLEADAS Y CONCLUSIÓN
    # =========================================================================
    doc.add_heading("4. Herramientas Empleadas", level=1)
    add_p(
        "En la tabla siguiente se recogen las herramientas de IA y edición utilizadas para producir el vídeo y el "
        "presente informe:"
    )

    tools_rows = [
        ("IA Textual", "Asistente IA / ChatGPT", "Elaboración de la ficha técnica, guion por escenas, titulares y copy para redes."),
        ("IA de Imagen", "Generación de imágenes IA (Gemini)", "Creación de las 6 escenas fotorrealistas verticales 9:16 con estética uniforme."),
        ("IA de Voz", "Microsoft Edge Neural TTS (es-ES-ElviraNeural)", "Generación de la locución femenina natural en español sincronizada por bloques."),
        ("Audio y Música", "Python + NumPy (síntesis DSP)", "Composición de base musical urbana libre de copyright (96 BPM) y mezcla con ducking."),
        ("Editor de Vídeo", "MoviePy + Pillow + FFmpeg", "Animación Ken Burns, subtítulos, ecualizador, transiciones y exportación a MP4 H.264/AAC."),
        ("Documentación", "Python-docx + Microsoft Word", "Maquetación del informe en formato Calibri 11, tabla de contenido y exportación a PDF."),
    ]
    add_table(["Categoría", "Herramienta", "Uso en el proyecto"], tools_rows, [1.25, 2.0, 3.05])

    doc.add_heading("5. Conclusión", level=1)
    add_p(
        "La integración de herramientas de IA permite a microempresas locales como Harmony School disponer de material "
        "audiovisual profesional para redes sociales en muy poco tiempo y con un coste mínimo frente a una agencia "
        "tradicional. No obstante, la planificación previa mediante la ficha técnica y la revisión humana final de "
        "imagen, textos y sonido siguen siendo claves para asegurar un resultado coherente y atractivo."
    )

    doc.save(OUT_DOCX)
    print(f"Simplified DOCX generated: {OUT_DOCX}")
    parent_docx = os.path.join(os.path.dirname(BASE_DIR), os.path.basename(OUT_DOCX))
    shutil.copy2(OUT_DOCX, parent_docx)


if __name__ == "__main__":
    create_report()
