"""DOCX de la memoria Hito 1 + Hito 2 con el estilo del DOCX del Hito 1 (Hito1/build_hito1_doc.py).
El contenido sale de memoria_contenido.py (compartido con el generador de PDF)."""
import os
import re
import sys

import docx
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.shared import Inches, Pt, RGBColor, Twips

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import memoria_contenido as M  # noqa: E402

OUT = os.path.join(M.BASE, "Memoria_LeadCraft_Hito1_Hito2_Kevin.docx")
FONT = "Calibri"
NAVY, TEAL, BLUE, GRAY = RGBColor(10, 25, 47), RGBColor(0, 180, 150), RGBColor(0, 56, 255), RGBColor(120, 144, 156)
USABLE_PT = (8.27 - 1.5) * 72          # ancho útil de página
SCALE = USABLE_PT / 515                 # los anchos de tabla del contenido suman 515 pt


def style_run(r, size=10.5, bold=None, italic=None, color=None):
    r.font.name = FONT
    r._element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    r.font.size = Pt(size)
    if bold is not None:
        r.font.bold = bold
    if italic is not None:
        r.font.italic = italic
    if color is not None:
        r.font.color.rgb = color


def add_field(paragraph, instr, cached, size, color):
    """Campo de Word (PAGE, NUMPAGES, PAGEREF…) con valor en caché."""
    def mk(kind):
        r = paragraph.add_run()
        style_run(r, size, color=color)
        fc = OxmlElement("w:fldChar")
        fc.set(qn("w:fldCharType"), kind)
        r._r.append(fc)
        return r
    mk("begin")
    r = paragraph.add_run()
    style_run(r, size, color=color)
    it = OxmlElement("w:instrText")
    it.set(qn("xml:space"), "preserve")
    it.text = f" {instr} "
    r._r.append(it)
    mk("separate")
    r = paragraph.add_run(cached)
    style_run(r, size, color=color)
    mk("end")


def add_hyperlink(paragraph, url, size):
    rid = paragraph.part.relate_to(url, RT.HYPERLINK, is_external=True)
    h = OxmlElement("w:hyperlink")
    h.set(qn("r:id"), rid)
    r = OxmlElement("w:r")
    rpr = OxmlElement("w:rPr")
    for tag, attrs in (("w:rFonts", {"w:ascii": FONT, "w:hAnsi": FONT}), ("w:color", {"w:val": "0038FF"}),
                       ("w:sz", {"w:val": str(int(size * 2))}), ("w:u", {"w:val": "single"})):
        e = OxmlElement(tag)
        for k, v in attrs.items():
            e.set(qn(k), v)
        rpr.append(e)
    r.append(rpr)
    t = OxmlElement("w:t")
    t.text = url
    r.append(t)
    h.append(r)
    paragraph._p.append(h)


TOKEN = re.compile(r"(<b>|</b>|<i>|</i>|<a href='[^']*' color='[^']*'>|</a>)")


def add_rich(paragraph, html, size=10.5, color=None, force_bold=False):
    bold, italic = force_bold, False
    link = None
    for tok in TOKEN.split(html):
        if not tok:
            continue
        if tok == "<b>":
            bold = True
        elif tok == "</b>":
            bold = force_bold
        elif tok == "<i>":
            italic = True
        elif tok == "</i>":
            italic = False
        elif tok.startswith("<a href="):
            link = re.search(r"href='([^']*)'", tok).group(1)
        elif tok == "</a>":
            link = None
        elif link:
            add_hyperlink(paragraph, link, size)
        else:
            r = paragraph.add_run(tok)
            style_run(r, size, bold=bold or None, italic=italic or None, color=color)


def shade(cell, fill):
    cell._tc.get_or_add_tcPr().append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill}"/>'))


def build():
    d = docx.Document()
    d.core_properties.title = M.TITLE
    d.core_properties.author = M.AUTHOR

    sec = d.sections[0]
    sec.page_width, sec.page_height = Inches(8.27), Inches(11.69)
    sec.top_margin = sec.bottom_margin = Inches(0.7)
    sec.left_margin = sec.right_margin = Inches(0.75)
    sec.different_first_page_header_footer = True

    p = sec.header.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    style_run(p.add_run(M.HEADER_TEXT), 8.5, color=GRAY)

    p = sec.footer.paragraphs[0]
    for pos in (4680, 9360):   # tabuladores por defecto del estilo Footer
        p.paragraph_format.tab_stops.add_tab_stop(Twips(pos), WD_TAB_ALIGNMENT.CLEAR)
    p.paragraph_format.tab_stops.add_tab_stop(Pt(USABLE_PT), WD_TAB_ALIGNMENT.RIGHT)
    style_run(p.add_run(M.FOOTER_LEFT + "\tPágina "), 8.5, color=GRAY)
    add_field(p, "PAGE", "2", 8.5, GRAY)
    style_run(p.add_run(" de "), 8.5, color=GRAY)
    add_field(p, "NUMPAGES", "7", 8.5, GRAY)

    n = d.styles["Normal"]
    n.font.name = FONT
    n.font.size = Pt(10.5)
    n.font.color.rgb = RGBColor(35, 47, 62)
    n.paragraph_format.line_spacing = 1.2
    n.paragraph_format.space_after = Pt(2.5)

    bm_id = [0]

    def bookmark(par, name):
        bm_id[0] += 1
        par._p.insert(0, parse_xml(f'<w:bookmarkStart {nsdecls("w")} w:id="{bm_id[0]}" w:name="{name}"/>'))
        par._p.append(parse_xml(f'<w:bookmarkEnd {nsdecls("w")} w:id="{bm_id[0]}"/>'))

    def heading(key):
        part = key in ("h1", "h2")
        par = d.add_paragraph()
        par.paragraph_format.space_before = Pt(6 if part else 5)
        par.paragraph_format.space_after = Pt(3)
        par.paragraph_format.keep_with_next = True
        text = M.TITLES[key] if part else f"{key} {M.TITLES[key]}"
        style_run(par.add_run(text), 15 if part else 12.5, bold=True, color=NAVY)
        bookmark(par, "sec_" + key.replace(".", "_"))

    def body(html, **kw):
        par = d.add_paragraph()
        par.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        par.paragraph_format.space_after = Pt(3)
        par.paragraph_format.line_spacing = 1.1
        add_rich(par, html, size=9.5, color=RGBColor(40, 50, 60), **kw)
        return par

    # ---- portada ----
    c = M.COVER
    d.add_paragraph().paragraph_format.space_before = Pt(20)
    par = d.add_paragraph(); par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    par.paragraph_format.space_after = Pt(4)
    style_run(par.add_run(c["badge"]), 10.5, bold=True, color=TEAL)
    par = d.add_paragraph(); par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    par.paragraph_format.space_after = Pt(4); par.paragraph_format.line_spacing = 1.1
    style_run(par.add_run(c["title"]), 28, bold=True, color=NAVY)
    par = d.add_paragraph(); par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    par.paragraph_format.space_after = Pt(10)
    style_run(par.add_run(c["subtitle"]), 12, italic=True, color=BLUE)
    par = d.add_paragraph(); par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    par.paragraph_format.space_after = Pt(10)
    par.add_run("—" * 32).font.color.rgb = RGBColor(203, 213, 225)
    par = d.add_paragraph(); par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    par.paragraph_format.space_after = Pt(25); par.paragraph_format.line_spacing = 1.25
    style_run(par.add_run(f"{c['hito']}\n{c['hito_sub']}"), 11, bold=True, color=RGBColor(71, 85, 105))
    par = d.add_paragraph(); par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    par.paragraph_format.line_spacing = 1.3; par.paragraph_format.space_after = Pt(28)
    for i, (k, v) in enumerate(c["meta"]):
        style_run(par.add_run(f"{k}: "), 10.5, bold=True)
        style_run(par.add_run(v + ("\n" if i < len(c["meta"]) - 1 else "")), 10.5)

    par = d.add_paragraph()
    par.paragraph_format.space_before = Pt(6); par.paragraph_format.space_after = Pt(3)
    style_run(par.add_run(c["toc_title"]), 12.5, bold=True, color=NAVY)
    for kind, key, title in M.TOC:
        par = d.add_paragraph()
        par.paragraph_format.line_spacing = 1.15
        par.paragraph_format.space_after = Pt(1.5)
        lead = "" if kind == "part" else f"• {key} "
        style_run(par.add_run(f"{lead}{title} (Pág. "), 9.5, bold=(kind == "part"), color=RGBColor(30, 41, 59))
        add_field(par, f"PAGEREF sec_{key.replace('.', '_')} \\h", "2", 9.5, RGBColor(30, 41, 59))
        style_run(par.add_run(")"), 9.5, bold=(kind == "part"), color=RGBColor(30, 41, 59))
    d.add_page_break()

    # ---- cuerpo ----
    def table(header, rows, widths):
        w = [Pt(x * SCALE) for x in widths]
        t = d.add_table(rows=1, cols=len(header))
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        t.autofit = False
        for i, cell in enumerate(t.rows[0].cells):
            cell.width = w[i]
            cell.text = ""
            shade(cell, "0A192F")
            style_run(cell.paragraphs[0].add_run(header[i]), 9, bold=True, color=RGBColor(255, 255, 255))
        trPr = t.rows[0]._tr.get_or_add_trPr()
        trPr.append(OxmlElement("w:tblHeader"))
        for ri, row in enumerate(rows):
            r = t.add_row()
            r._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
            for ci, val in enumerate(row):
                cell = r.cells[ci]
                cell.width = w[ci]
                cell.text = ""
                shade(cell, "F1F5F9" if ri % 2 == 0 else "FFFFFF")
                par = cell.paragraphs[0]
                par.paragraph_format.line_spacing = 1.15
                par.paragraph_format.space_before = Pt(2)
                par.paragraph_format.space_after = Pt(2)
                style_run(par.add_run(val), 8.5, bold=(ci == 0) or None, color=RGBColor(30, 41, 59))
        for r in t.rows[:3]:
            for cell in r.cells:
                cell.paragraphs[0].paragraph_format.keep_with_next = True
        t._tbl.tblPr.append(parse_xml(
            f'<w:tblBorders {nsdecls("w")}>'
            '<w:top w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
            '<w:bottom w:val="single" w:sz="6" w:space="0" w:color="0A192F"/>'
            '<w:insideH w:val="single" w:sz="4" w:space="0" w:color="E2E8F0"/>'
            '<w:insideV w:val="none"/><w:left w:val="none"/><w:right w:val="none"/></w:tblBorders>'))
        d.add_paragraph().paragraph_format.space_after = Pt(2)

    def figure(path, caption, width_pt):
        par = d.add_paragraph()
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        par.paragraph_format.keep_with_next = True
        par.paragraph_format.space_before = Pt(4)
        par.add_run().add_picture(path, width=Pt(width_pt * SCALE * 1.0))
        cap = d.add_paragraph()
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cap.paragraph_format.space_after = Pt(6)
        style_run(cap.add_run(caption), 8.5, italic=True, color=RGBColor(100, 116, 139))

    items = M.content()
    for idx, item in enumerate(items):
        kind = item[0]
        if kind in ("part", "sec"):
            heading(item[1])
        elif kind == "p":
            par = body(item[1])
            if idx + 1 < len(items) and items[idx + 1][0] in ("table", "fig"):
                par.paragraph_format.keep_with_next = True
        elif kind == "bullets":
            for b, t in item[1]:
                body(f"<b>• {b}:</b> {t}")
        elif kind == "table":
            table(*item[1:])
        elif kind == "fig":
            figure(*item[1:])
        elif kind == "refs":
            for t, u in item[1]:
                par = body(f"• {t} <a href='{u}' color='x'>{u}</a>")
                par.alignment = WD_ALIGN_PARAGRAPH.LEFT
        elif kind == "pagebreak":
            d.add_page_break()

    d.save(OUT)
    print(OUT)


if __name__ == "__main__":
    build()
