"""PDF de la memoria Hito 1 + Hito 2 con el estilo del PDF del Hito 1 (Hito1/build_hito1_pdf.py).
El contenido sale de memoria_contenido.py (compartido con el generador de DOCX)."""
import io
import os
import sys

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas
from reportlab.platypus import (
    Image, KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle,
)

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import memoria_contenido as M  # noqa: E402

OUT = os.path.join(M.BASE, "Memoria_LeadCraft_Hito1_Hito2_Kevin.pdf")
NAVY, TEAL, BLUE = "#0A192F", "#00B496", "#0038FF"


class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        total = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self._decorate(total)
            super().showPage()
        super().save()

    def _decorate(self, total):
        if self._pageNumber == 1:
            return
        self.saveState()
        self.setFont("Helvetica", 8)
        self.setFillColor(colors.HexColor("#78909C"))
        self.drawRightString(A4[0] - 40, A4[1] - 30, M.HEADER_TEXT)
        self.setStrokeColor(colors.HexColor("#E2E8F0"))
        self.setLineWidth(0.5)
        self.line(40, A4[1] - 35, A4[0] - 40, A4[1] - 35)
        self.line(40, 35, A4[0] - 40, 35)
        self.drawString(40, 24, M.FOOTER_LEFT)
        self.drawRightString(A4[0] - 40, 24, f"Página {self._pageNumber} de {total}")
        self.restoreState()


class Heading(Paragraph):
    """Párrafo que registra su página para el índice."""
    def __init__(self, text, style, key):
        super().__init__(text, style)
        self.toc_key = key


class Doc(SimpleDocTemplate):
    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self.pages = {}

    def afterFlowable(self, fl):
        key = getattr(fl, "toc_key", None)
        if key:
            self.pages[key] = self.page


def ps(name, **kw):
    return ParagraphStyle(name, **kw)

s_badge = ps("Badge", fontName="Helvetica-Bold", fontSize=9.5, leading=13, textColor=colors.HexColor(TEAL), alignment=1)
s_title = ps("Title", fontName="Helvetica-Bold", fontSize=26, leading=30, textColor=colors.HexColor(NAVY), alignment=1)
s_sub = ps("Sub", fontName="Helvetica-Oblique", fontSize=11, leading=15, textColor=colors.HexColor(BLUE), alignment=1)
s_hito = ps("Hito", fontName="Helvetica-Bold", fontSize=10.5, leading=14, textColor=colors.HexColor("#475569"), alignment=1)
s_meta = ps("Meta", fontName="Helvetica", fontSize=10, leading=14, textColor=colors.HexColor("#232F3E"), alignment=1)
s_div = ps("Div", fontName="Helvetica", fontSize=11, textColor=colors.HexColor("#CBD5E1"), alignment=1)
s_part = ps("Part", fontName="Helvetica-Bold", fontSize=14, leading=18, textColor=colors.HexColor(NAVY),
            spaceBefore=2, spaceAfter=3, keepWithNext=1)
s_h1 = ps("H1", fontName="Helvetica-Bold", fontSize=11, leading=14, textColor=colors.HexColor(NAVY),
          spaceBefore=9, spaceAfter=3, keepWithNext=1)
s_body = ps("Body", fontName="Helvetica", fontSize=9, leading=12.5, textColor=colors.HexColor("#2C3E50"),
            alignment=4, spaceAfter=3.5)
s_ref = ps("Ref", parent=s_body, alignment=0, leftIndent=10, firstLineIndent=-10)
s_toc = ps("Toc", fontName="Helvetica", fontSize=8.5, leading=11.5, textColor=colors.HexColor(NAVY), spaceAfter=1.5)
s_toc_part = ps("TocPart", parent=s_toc, fontName="Helvetica-Bold", spaceBefore=4)
s_th = ps("TH", fontName="Helvetica-Bold", fontSize=8, leading=10, textColor=colors.white)
s_td = ps("TD", fontName="Helvetica", fontSize=8, leading=10, textColor=colors.HexColor("#1E293B"))
s_cap = ps("Cap", fontName="Helvetica-Oblique", fontSize=7.5, leading=10, textColor=colors.HexColor("#64748B"),
           alignment=1, spaceAfter=6)


def table(header, rows, widths):
    data = [[Paragraph(h, s_th) for h in header]]
    for r in rows:
        data.append([Paragraph(f"<b>{c}</b>" if i == 0 else c, s_td) for i, c in enumerate(r)])
    t = Table(data, colWidths=widths, repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(NAVY)),
        ("ALIGN", (0, 0), (-1, -1), "LEFT"),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.HexColor("#F1F5F9"), colors.white]),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
    ]))
    return [t, Spacer(1, 4)]


def figure(path, caption, width):
    w, h = ImageReader(path).getSize()
    img = Image(path, width=width, height=width * h / w)
    return KeepTogether([Spacer(1, 2), img, Spacer(1, 2), Paragraph(caption, s_cap)])


def heading(key):
    if key in ("h1", "h2"):
        return Heading(M.TITLES[key], s_part, key)
    return Heading(f"{key} {M.TITLES[key]}", s_h1, key)


def build_story(pages):
    c = M.COVER
    st = [Spacer(1, 15), Paragraph(c["badge"], s_badge), Spacer(1, 4), Paragraph(c["title"], s_title), Spacer(1, 4),
          Paragraph(c["subtitle"], s_sub), Spacer(1, 8), Paragraph("—" * 28, s_div), Spacer(1, 6),
          Paragraph(f"<b>{c['hito']}</b><br/><font color='#64748B'>{c['hito_sub']}</font>", s_hito), Spacer(1, 20),
          Paragraph("<br/>".join(f"<b>{k}:</b> {v}" for k, v in c["meta"]), s_meta),
          Spacer(1, 20), Paragraph(c["toc_title"], s_h1)]
    for kind, key, title in M.TOC:
        p = pages.get(key, "?")
        if kind == "part":
            st.append(Paragraph(f"{title} (Pág. {p})", s_toc_part))
        else:
            st.append(Paragraph(f"• {key} {title} (Pág. {p})", s_toc))
    st.append(PageBreak())

    for item in M.content():
        kind = item[0]
        if kind in ("part", "sec"):
            st.append(heading(item[1]))
        elif kind == "p":
            st.append(Paragraph(item[1], s_body))
        elif kind == "bullets":
            st += [Paragraph(f"<b>• {b}:</b> {t}", s_body) for b, t in item[1]]
        elif kind == "table":
            st += table(*item[1:])
        elif kind == "fig":
            st.append(figure(*item[1:]))
        elif kind == "refs":
            st += [Paragraph(f"• {t} <a href='{u}' color='{BLUE}'>{u}</a>", s_ref) for t, u in item[1]]
        elif kind == "pagebreak":
            st.append(PageBreak())
    return st


def render(pages):
    buf = io.BytesIO()
    doc = Doc(buf, pagesize=A4, leftMargin=40, rightMargin=40, topMargin=48, bottomMargin=46,
              title=M.TITLE, author=M.AUTHOR)
    doc.build(build_story(pages), canvasmaker=NumberedCanvas)
    return doc.pages, buf.getvalue()


if __name__ == "__main__":
    pages, _ = render({})          # 1.ª pasada: en qué página cae cada apartado
    pages, data = render(pages)    # 2.ª pasada: índice con páginas reales
    with open(OUT, "wb") as f:
        f.write(data)
    print(OUT)
    print(pages)
