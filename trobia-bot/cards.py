"""Motor gráfico (Pillow) del bot: tarjetas TCG holográficas, arena VS, equipo 3v3, perfil Gamer ID y bienvenida.

Diseño
------
* Tema oscuro (#12131a) con resplandores suaves (GaussianBlur) y acentos por elemento / rareza.
* Todas las formas (rectángulos redondeados, círculos, polígonos, iconos) se dibujan con supersampling
  local x4, de modo que los bordes salen suaves sin coste de renderizar toda la imagen a gran tamaño.
* Tipografía: Inter empaquetada en ``assets/fonts`` → Segoe UI/Arial → DejaVu/Liberation/Noto → fuente por
  defecto de Pillow. Nunca lanza excepción por una fuente ausente.
* Los textos se sanean (``_clean``) para no pintar cuadrados con emojis o alfabetos sin glifo; los símbolos
  (corazón, espada, rayo…) se dibujan como iconos vectoriales.
"""
import colorsys
import io
import math
import os
import random
import re
import unicodedata
from functools import lru_cache
from typing import Optional

import discord
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

from data.creatures import (
    CREATURES,
    ELEMENTS,
    MAX_STARS,
    PET_GEAR,
    SCROLL_SKILLS,
    STAR_STAT_BONUS,
    image_path,
    pet_power,
    pet_skills,
    pet_stats,
    pet_xp_needed,
)
from data.items import ITEMS, RARITIES

ELEMENT_COLORS = {
    "brasa":  (255, 105, 45),
    "laguna": (45, 165, 255),
    "huerta": (65, 215, 105),
    "sombra": (175, 85, 255),
    "astral": (65, 235, 255),
    "roca":   (225, 165, 75),
    "hielo":  (125, 225, 255),
    "viento": (85, 235, 185),
}

# ----------------------------------------------------------------- paleta base
BG = (18, 19, 26)            # #12131a
PANEL = (27, 29, 40)
PANEL_HI = (34, 37, 51)
TEXT = (242, 244, 250)
MUTED = (148, 155, 178)
DIM = (96, 102, 126)
GOLD = (255, 205, 80)
INK = (13, 15, 21)           # texto oscuro sobre fondos de color
GREEN = (62, 240, 140)
RED = (255, 80, 92)
CYAN = (90, 215, 255)

SS = 4  # factor de supersampling local


# =====================================================================
# TIPOGRAFÍA (con fallbacks seguros)
# =====================================================================
FONT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "fonts")
_BUNDLED = {
    "regular": "Inter-Regular.otf",
    "medium": "Inter-Medium.otf",
    "semibold": "Inter-SemiBold.otf",
    "bold": "Inter-Bold.otf",
    "black": "Inter-ExtraBold.otf",
}
_SYSTEM_REGULAR = [
    "C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/arial.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
    "/System/Library/Fonts/Supplemental/Arial.ttf",
    "DejaVuSans.ttf", "Arial.ttf",
]
_SYSTEM_BOLD = [
    "C:/Windows/Fonts/segoeuib.ttf", "C:/Windows/Fonts/arialbd.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "DejaVuSans-Bold.ttf", "Arial Bold.ttf",
]


@lru_cache(maxsize=256)
def _font(size: int, bold: bool = False, weight: Optional[str] = None) -> ImageFont.ImageFont:
    """Carga una fuente con cadena de fallbacks. ``weight``: regular|medium|semibold|bold|black."""
    w = weight or ("bold" if bold else "regular")
    heavy = w in ("semibold", "bold", "black")
    candidates = [os.path.join(FONT_DIR, _BUNDLED.get(w, _BUNDLED["regular"]))]
    candidates += _SYSTEM_BOLD if heavy else _SYSTEM_REGULAR
    candidates += _SYSTEM_REGULAR if heavy else []
    for path in candidates:
        try:
            return ImageFont.truetype(path, size)
        except Exception:
            continue
    try:
        return ImageFont.load_default(size=size)  # Pillow >= 10.1
    except Exception:
        return ImageFont.load_default()


def _tw(text: str, font) -> int:
    try:
        return int(font.getlength(text))
    except Exception:
        return len(text) * max(6, getattr(font, "size", 10) // 2)


def _lh(font) -> int:
    try:
        a, d = font.getmetrics()
        return a + d
    except Exception:
        return getattr(font, "size", 12) + 4


def _clean(text, limit: Optional[int] = None) -> str:
    """Normaliza y elimina caracteres sin glifo (emojis, símbolos raros) para evitar cuadrados."""
    t = unicodedata.normalize("NFKC", str(text if text is not None else ""))
    keep_extra = "•·—–…’‘“”→▲▼★"
    out = []
    for ch in t:
        o = ord(ch)
        if ch in keep_extra or 0x20 <= o < 0x250 or 0x370 <= o <= 0x52F:
            out.append(ch)
        elif ch.isspace():
            out.append(" ")
    s = re.sub(r"\s+", " ", "".join(out)).strip()
    if limit and len(s) > limit:
        s = s[: limit - 1].rstrip() + "…"
    return s


def _fit(text: str, font, max_w: int) -> str:
    """Recorta con '…' para que quepa en max_w píxeles."""
    text = _clean(text)
    if _tw(text, font) <= max_w:
        return text
    while text and _tw(text + "…", font) > max_w:
        text = text[:-1]
    return text.rstrip() + "…"


def _wrap(text: str, font, max_w: int, max_lines: int = 2) -> list[str]:
    words = _clean(text).split(" ")
    lines, cur = [], ""
    for wd in words:
        trial = f"{cur} {wd}".strip()
        if _tw(trial, font) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        lines[-1] = _fit(lines[-1] + " …", font, max_w)
    return lines


def _txt(d, x, y, s, font, fill, align="l", valign="t", shadow=False):
    """Texto con alineación horizontal (l/c/r) y vertical (t/m) calculada a mano (sin anchors)."""
    s = _clean(s)
    if not s:
        return 0
    w = _tw(s, font)
    if align == "c":
        x -= w // 2
    elif align == "r":
        x -= w
    if valign == "m":
        y -= _lh(font) // 2
    if shadow:
        d.text((x, y + 2), s, font=font, fill=(0, 0, 0, 120))
    d.text((x, y), s, font=font, fill=fill)
    return w


def _int_to_rgb(c: int) -> tuple[int, int, int]:
    return ((c >> 16) & 255, (c >> 8) & 255, c & 255)


def _mix(a, b, t: float):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def _lighten(c, t=0.35):
    return _mix(c, (255, 255, 255), t)


def _darken(c, t=0.45):
    return _mix(c, (0, 0, 0), t)


# =====================================================================
# PRIMITIVAS GRÁFICAS (antialias por supersampling local)
# =====================================================================
def _mpaint(img: Image.Image, box, draw_fn, paint):
    """Pinta `paint` (color RGB[A] o Image) a través de una máscara dibujada a x4 y reducida."""
    x0, y0, x1, y1 = (int(round(v)) for v in box)
    w, h = x1 - x0, y1 - y0
    if w <= 0 or h <= 0:
        return
    m = Image.new("L", (w * SS, h * SS), 0)
    draw_fn(ImageDraw.Draw(m), SS, x0, y0)
    m = m.resize((w, h), Image.Resampling.BOX)
    if isinstance(paint, Image.Image):
        p = paint if paint.size == (w, h) else paint.resize((w, h))
        if p.mode == "RGBA":
            m = ImageChops.multiply(m, p.getchannel("A"))
        img.paste(p.convert("RGB"), (x0, y0), m)
    else:
        a = paint[3] if len(paint) == 4 else 255
        if a < 255:
            m = m.point(lambda v, a=a: v * a // 255)
        img.paste(tuple(paint[:3]), (x0, y0, x1, y1), m)


def _rr(img, box, r, fill=None, outline=None, width=1):
    x0, y0, x1, y1 = (int(round(v)) for v in box)
    bw, bh = x1 - x0, y1 - y0
    if fill is not None:
        _mpaint(img, (x0, y0, x1, y1),
                lambda d, s, ox, oy: d.rounded_rectangle((0, 0, bw * s - 1, bh * s - 1), radius=r * s, fill=255), fill)
    if outline is not None:
        _mpaint(img, (x0, y0, x1, y1),
                lambda d, s, ox, oy: d.rounded_rectangle((0, 0, bw * s - 1, bh * s - 1), radius=r * s,
                                                         outline=255, width=max(1, int(width * s))), outline)


def _ell(img, box, fill=None, outline=None, width=1):
    x0, y0, x1, y1 = (int(round(v)) for v in box)
    bw, bh = x1 - x0, y1 - y0
    if fill is not None:
        _mpaint(img, (x0, y0, x1, y1), lambda d, s, ox, oy: d.ellipse((0, 0, bw * s - 1, bh * s - 1), fill=255), fill)
    if outline is not None:
        _mpaint(img, (x0, y0, x1, y1),
                lambda d, s, ox, oy: d.ellipse((0, 0, bw * s - 1, bh * s - 1), outline=255,
                                               width=max(1, int(width * s))), outline)


def _bbox(pts, pad=2):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    return (math.floor(min(xs)) - pad, math.floor(min(ys)) - pad, math.ceil(max(xs)) + pad, math.ceil(max(ys)) + pad)


def _poly(img, pts, fill=None, outline=None, width=1):
    bb = _bbox(pts, pad=int(width) + 2)

    def pf(d, s, ox, oy):
        d.polygon([((x - ox) * s, (y - oy) * s) for x, y in pts], fill=255)

    def of(d, s, ox, oy):
        sp = [((x - ox) * s, (y - oy) * s) for x, y in pts]
        d.line(sp + [sp[0]], fill=255, width=max(1, int(width * s)), joint="curve")

    if fill is not None:
        _mpaint(img, bb, pf, fill)
    if outline is not None:
        _mpaint(img, bb, of, outline)


def _line(img, p0, p1, color, width=2):
    bb = _bbox([p0, p1], pad=int(width) + 2)
    _mpaint(img, bb, lambda d, s, ox, oy: d.line(
        [((p0[0] - ox) * s, (p0[1] - oy) * s), ((p1[0] - ox) * s, (p1[1] - oy) * s)],
        fill=255, width=max(1, int(width * s))), color)


def _grad(size, c0, c1, direction="v"):
    """Degradado RGBA. direction: v (arriba→abajo), h (izq→der) o d (diagonal)."""
    w, h = max(1, int(size[0])), max(1, int(size[1]))
    base = Image.linear_gradient("L")
    if direction == "h":
        mask = base.rotate(90, expand=True).resize((w, h), Image.Resampling.BILINEAR)
    elif direction == "d":
        v = base.resize((w, h), Image.Resampling.BILINEAR)
        hh = base.rotate(90, expand=True).resize((w, h), Image.Resampling.BILINEAR)
        mask = ImageChops.add(v, hh, scale=2)
    else:
        mask = base.resize((w, h), Image.Resampling.BILINEAR)
    c0 = tuple(c0) + (255,) if len(c0) == 3 else tuple(c0)
    c1 = tuple(c1) + (255,) if len(c1) == 3 else tuple(c1)
    return Image.composite(Image.new("RGBA", (w, h), c1), Image.new("RGBA", (w, h), c0), mask)


def _alpha_scale(im: Image.Image, k: float) -> Image.Image:
    im = im.copy()
    im.putalpha(im.getchannel("A").point(lambda v: int(v * k)))
    return im


def _canvas(W, H, blobs=(), dots=True) -> Image.Image:
    """Lienzo base #12131a con degradado vertical, resplandores difuminados y trama de puntos."""
    img = _grad((W, H), (23, 25, 36), BG, "v").convert("RGB").convert("RGBA")
    if blobs:
        lay = Image.new("RGBA", (W // 2, H // 2), (0, 0, 0, 0))
        for (cx, cy, rx, ry, col, a) in blobs:
            one = Image.new("RGBA", lay.size, (0, 0, 0, 0))
            ImageDraw.Draw(one).ellipse(((cx - rx) // 2, (cy - ry) // 2, (cx + rx) // 2, (cy + ry) // 2), fill=(*col, a))
            lay = Image.alpha_composite(lay, one)
        lay = lay.filter(ImageFilter.GaussianBlur(34)).resize((W, H), Image.Resampling.BILINEAR)
        img.alpha_composite(lay)
    if dots:
        d = ImageDraw.Draw(img, "RGBA")
        for yy in range(14, H, 22):
            for xx in range(14 + (yy // 22 % 2) * 11, W, 22):
                d.rectangle((xx, yy, xx + 1, yy + 1), fill=(255, 255, 255, 11))
    return img


def _halo(img, box, color, blur=18, alpha=140, r=18, grow=0):
    """Resplandor suave detrás de un rectángulo (glow)."""
    x0, y0, x1, y1 = (int(v) for v in box)
    pad = blur * 3
    w, h = (x1 - x0) + 2 * pad, (y1 - y0) + 2 * pad
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle((pad - grow, pad - grow, w - pad + grow, h - pad + grow), radius=r, fill=255)
    m = m.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: v * alpha // 255)
    img.paste(tuple(color[:3]), (x0 - pad, y0 - pad, x0 - pad + w, y0 - pad + h), m)


@lru_cache(maxsize=8)
def _rainbow_palette(cycles: float):
    pal = []
    for i in range(256):
        r, g, b = colorsys.hsv_to_rgb((i / 256.0 * cycles) % 1.0, 0.55, 1.0)
        pal += [int(r * 255), int(g * 255), int(b * 255)]
    return pal


def _holo_layer(size, strength: int, shift: float = 0.0) -> Image.Image:
    """Lámina holográfica (arcoíris diagonal + destello) con alpha=strength."""
    w, h = size
    span = w + h
    ramp = Image.linear_gradient("L").rotate(90, expand=True).resize((span, h), Image.Resampling.BILINEAR)
    g = ramp.transform((w, h), Image.Transform.AFFINE, (1, 1, 0, 0, 1, 0), resample=Image.Resampling.BILINEAR)
    p = Image.frombytes("P", (w, h), g.tobytes())
    p.putpalette(_rainbow_palette(1.6))
    rainbow = p.convert("RGBA")
    rainbow.putalpha(Image.new("L", (w, h), int(strength)))
    # destello blanco en banda diagonal
    streak = g.point(lambda v: max(0, 255 - abs(v - int(95 + shift)) * 7))
    white = Image.new("RGBA", (w, h), (255, 255, 255, 0))
    white.putalpha(streak.point(lambda v: int(v * strength * 1.6 / 255)))
    return Image.alpha_composite(rainbow, white)


def _holo(img, box, r, strength: int):
    if strength <= 0:
        return
    x0, y0, x1, y1 = (int(v) for v in box)
    lay = _holo_layer((x1 - x0, y1 - y0), strength)
    _rr(img, box, r, fill=lay)


RARITY_HOLO = {"comun": 7, "raro": 14, "epico": 24, "legendario": 38}


# =====================================================================
# ICONOS VECTORIALES
# =====================================================================
def _heart_pts():
    pts = []
    for i in range(48):
        t = i / 48 * 2 * math.pi
        x = 16 * math.sin(t) ** 3
        y = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
        pts.append((x / 17.0, y / 17.0 + 0.05))
    return pts


_HEART = _heart_pts()


def _rot(pts, deg):
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    return [(x * ca - y * sa, x * sa + y * ca) for x, y in pts]


def _star_pts(cx, cy, size):
    pts = []
    for k in range(10):
        ang = -math.pi / 2 + k * math.pi / 5
        rr = size / 2 if k % 2 == 0 else size / 4.3
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    return pts


def _icon(img, name, cx, cy, s, col):
    """Dibuja un icono centrado en (cx, cy) dentro de un cuadrado de lado `s`."""
    r = s / 2.0

    def P(pts):
        return [(cx + x * r, cy + y * r) for x, y in pts]

    dark = _darken(col, 0.55)
    if name == "heart":
        _poly(img, P(_HEART), fill=col)
        _poly(img, P([(-0.45, -0.35), (-0.2, -0.55), (-0.05, -0.4), (-0.3, -0.2)]), fill=(255, 255, 255, 120))
    elif name == "sword":
        blade = [(0, -1), (0.17, -0.62), (0.17, 0.28), (-0.17, 0.28), (-0.17, -0.62)]
        guard = [(-0.52, 0.28), (0.52, 0.28), (0.52, 0.42), (-0.52, 0.42)]
        grip = [(-0.08, 0.42), (0.08, 0.42), (0.08, 0.82), (-0.08, 0.82)]
        pom = [(-0.16, 0.82), (0.16, 0.82), (0.16, 1.0), (-0.16, 1.0)]
        for part, c in ((blade, col), (guard, _lighten(col, 0.2)), (grip, dark), (pom, _lighten(col, 0.2))):
            _poly(img, P(_rot(part, 45)), fill=c)
    elif name == "shield":
        _poly(img, P([(-0.8, -0.7), (0, -0.98), (0.8, -0.7), (0.8, 0.1), (0.55, 0.58), (0, 1.0), (-0.55, 0.58), (-0.8, 0.1)]), fill=col)
        _poly(img, P([(0, -0.7), (0.5, -0.5), (0.5, 0.05), (0.32, 0.4), (0, 0.7)]), fill=(255, 255, 255, 70))
    elif name == "bolt":
        _poly(img, P([(0.28, -1), (-0.55, 0.12), (-0.04, 0.12), (-0.28, 1), (0.58, -0.2), (0.06, -0.2)]), fill=col)
    elif name == "flame":
        _poly(img, P([(0.05, -1), (0.42, -0.45), (0.72, 0.12), (0.62, 0.68), (0.25, 0.98), (-0.25, 0.98),
                      (-0.62, 0.68), (-0.72, 0.1), (-0.4, -0.25), (-0.18, -0.55)]), fill=col)
        _poly(img, P([(0.04, -0.15), (0.3, 0.3), (0.28, 0.72), (0, 0.9), (-0.28, 0.72), (-0.3, 0.3)]), fill=_lighten(col, 0.55))
    elif name == "coin":
        _ell(img, (cx - r, cy - r, cx + r, cy + r), fill=col, outline=dark, width=max(1, int(s * 0.08)))
        _ell(img, (cx - r * 0.62, cy - r * 0.62, cx + r * 0.62, cy + r * 0.62), outline=_darken(col, 0.25), width=max(1, int(s * 0.07)))
        _poly(img, P([(-0.08, -0.34), (0.08, -0.34), (0.08, 0.34), (-0.08, 0.34)]), fill=_darken(col, 0.25))
    elif name == "orb":
        box = (cx - r, cy - r, cx + r, cy + r)
        _ell(img, box, fill=(236, 240, 250))
        _mpaint(img, (int(cx - r), int(cy - r), int(cx + r), int(cy + r)),
                lambda d, sc, ox, oy: d.pieslice((0, 0, int(2 * r) * sc - 1, int(2 * r) * sc - 1), 180, 360, fill=255), col)
        _line(img, (cx - r, cy), (cx + r, cy), (20, 22, 32), max(2, int(s * 0.12)))
        _ell(img, (cx - r * 0.32, cy - r * 0.32, cx + r * 0.32, cy + r * 0.32), fill=(236, 240, 250), outline=(20, 22, 32), width=max(1, int(s * 0.09)))
        _ell(img, box, outline=(20, 22, 32), width=max(1, int(s * 0.08)))
    elif name == "paw":
        _ell(img, (cx - r * 0.5, cy - r * 0.02, cx + r * 0.5, cy + r * 0.86), fill=col)
        for (ox, oy, rr_) in ((-0.78, -0.12, 0.2), (-0.3, -0.62, 0.22), (0.3, -0.62, 0.22), (0.78, -0.12, 0.2)):
            _ell(img, (cx + (ox - rr_) * r, cy + (oy - rr_) * r, cx + (ox + rr_) * r, cy + (oy + rr_) * r), fill=col)
    elif name == "book":
        _poly(img, P([(-0.78, -0.82), (0.78, -0.82), (0.78, 0.82), (-0.78, 0.82)]), fill=col)
        _poly(img, P([(-0.78, -0.82), (-0.48, -0.82), (-0.48, 0.82), (-0.78, 0.82)]), fill=dark)
        for yy in (-0.38, 0.0, 0.38):
            _poly(img, P([(-0.2, yy - 0.06), (0.52, yy - 0.06), (0.52, yy + 0.06), (-0.2, yy + 0.06)]), fill=(255, 255, 255, 150))
    elif name == "tower":
        _poly(img, P([(-0.7, -1), (-0.4, -1), (-0.4, -0.75), (-0.15, -0.75), (-0.15, -1), (0.15, -1), (0.15, -0.75),
                      (0.4, -0.75), (0.4, -1), (0.7, -1), (0.7, -0.5), (0.5, -0.4), (0.5, 1), (-0.5, 1), (-0.5, -0.4), (-0.7, -0.5)]), fill=col)
        _poly(img, P([(-0.14, 0.2), (0.14, 0.2), (0.14, 1), (-0.14, 1)]), fill=dark)
    elif name == "medal":
        _poly(img, P([(-0.62, -1), (-0.2, -1), (0.1, -0.1), (-0.3, -0.1)]), fill=_darken(col, 0.25))
        _poly(img, P([(0.62, -1), (0.2, -1), (-0.1, -0.1), (0.3, -0.1)]), fill=_darken(col, 0.4))
        _ell(img, (cx - r * 0.66, cy - r * 0.02, cx + r * 0.66, cy + r * 1.0 + 0), fill=col, outline=dark, width=max(1, int(s * 0.07)))
        _poly(img, _star_pts(cx, cy + r * 0.5, r * 0.7), fill=_lighten(col, 0.6))
    elif name == "trophy":
        _poly(img, P([(-0.7, -0.85), (0.7, -0.85), (0.6, 0.0), (0.3, 0.3), (0.15, 0.4), (0.15, 0.62), (-0.15, 0.62), (-0.15, 0.4), (-0.3, 0.3), (-0.6, 0.0)]), fill=col)
        _poly(img, P([(-0.45, 0.62), (0.45, 0.62), (0.45, 0.9), (-0.45, 0.9)]), fill=dark)
    elif name == "crown":
        _poly(img, P([(-0.9, 0.7), (-0.9, -0.55), (-0.45, 0.0), (0.0, -0.8), (0.45, 0.0), (0.9, -0.55), (0.9, 0.7)]), fill=col)
    elif name == "up":
        _poly(img, P([(0, -0.85), (0.9, 0.55), (-0.9, 0.55)]), fill=col)
    elif name == "down":
        _poly(img, P([(0, 0.85), (0.9, -0.55), (-0.9, -0.55)]), fill=col)
    elif name == "cross":
        _line(img, (cx - r * 0.7, cy - r * 0.7), (cx + r * 0.7, cy + r * 0.7), col, max(2, int(s * 0.18)))
        _line(img, (cx + r * 0.7, cy - r * 0.7), (cx - r * 0.7, cy + r * 0.7), col, max(2, int(s * 0.18)))
    elif name == "star":
        _poly(img, _star_pts(cx, cy, s), fill=col)
    elif name == "cake":
        _poly(img, P([(-0.85, 0.05), (0.85, 0.05), (0.85, 0.95), (-0.85, 0.95)]), fill=col)
        _poly(img, P([(-0.85, 0.05), (0.85, 0.05), (0.85, 0.3), (-0.85, 0.3)]), fill=_lighten(col, 0.55))
        for cxx in (-0.45, 0.0, 0.45):
            _poly(img, P([(cxx - 0.07, -0.5), (cxx + 0.07, -0.5), (cxx + 0.07, 0.05), (cxx - 0.07, 0.05)]), fill=_lighten(col, 0.3))
            _ell(img, (cx + (cxx - 0.13) * r, cy - 0.98 * r, cx + (cxx + 0.13) * r, cy - 0.5 * r), fill=(255, 200, 70))
    elif name == "pin":
        _poly(img, P([(-0.55, 0.0), (0.55, 0.0), (0.0, 1.0)]), fill=col)
        _ell(img, (cx - 0.7 * r, cy - 1.0 * r, cx + 0.7 * r, cy + 0.4 * r), fill=col)
        _ell(img, (cx - 0.27 * r, cy - 0.57 * r, cx + 0.27 * r, cy - 0.03 * r), fill=(24, 26, 38))
    elif name == "mask":
        _ell(img, (cx - r, cy - r, cx + r, cy + r), fill=col)
        for ex in (-0.38, 0.38):
            _ell(img, (cx + (ex - 0.14) * r, cy - 0.4 * r, cx + (ex + 0.14) * r, cy - 0.08 * r), fill=(24, 26, 38))
        pts = [(math.cos(math.radians(a)) * 0.55, 0.12 + math.sin(math.radians(a)) * 0.45) for a in range(20, 161, 10)]
        for i in range(len(pts) - 1):
            _line(img, (cx + pts[i][0] * r, cy + pts[i][1] * r), (cx + pts[i + 1][0] * r, cy + pts[i + 1][1] * r), (24, 26, 38), max(2, int(s * 0.12)))
    elif name == "note":
        _ell(img, (cx - 0.85 * r, cy + 0.3 * r, cx - 0.1 * r, cy + 0.95 * r), fill=col)
        _poly(img, P([(-0.2, 0.62), (-0.04, 0.62), (-0.04, -0.85), (-0.2, -0.85)]), fill=col)
        _poly(img, P([(-0.04, -0.85), (0.85, -0.45), (0.85, -0.1), (-0.04, -0.45)]), fill=col)
    elif name == "tv":
        _rr(img, (cx - r, cy - 0.65 * r, cx + r, cy + 0.9 * r), max(2, int(s * 0.14)), fill=col)
        _rr(img, (cx - 0.78 * r, cy - 0.43 * r, cx + 0.5 * r, cy + 0.68 * r), max(1, int(s * 0.08)), fill=(24, 26, 38))
        _ell(img, (cx + 0.62 * r, cy - 0.1 * r, cx + 0.84 * r, cy + 0.12 * r), fill=_darken(col, 0.4))
        _line(img, (cx - 0.1 * r, cy - 0.65 * r), (cx - 0.6 * r, cy - 1.0 * r), col, max(1, int(s * 0.08)))
        _line(img, (cx + 0.1 * r, cy - 0.65 * r), (cx + 0.6 * r, cy - 1.0 * r), col, max(1, int(s * 0.08)))
    elif name == "gamepad":
        _rr(img, (cx - r, cy - 0.55 * r, cx + r, cy + 0.6 * r), max(3, int(s * 0.3)), fill=col)
        _poly(img, P([(-0.62, -0.1), (-0.32, -0.1), (-0.32, -0.3), (-0.12, -0.3), (-0.12, -0.1), (0.0, -0.1), (0.0, 0.12),
                      (-0.12, 0.12), (-0.12, 0.3), (-0.32, 0.3), (-0.32, 0.12), (-0.62, 0.12)]), fill=(24, 26, 38))
        for bx, by in ((0.5, -0.2), (0.7, 0.05), (0.3, 0.05)):
            _ell(img, (cx + (bx - 0.1) * r, cy + (by - 0.1) * r, cx + (bx + 0.1) * r, cy + (by + 0.1) * r), fill=(24, 26, 38))
    elif name == "user":
        _ell(img, (cx - 0.38 * r, cy - 0.95 * r, cx + 0.38 * r, cy - 0.2 * r), fill=col)
        _mpaint(img, (int(cx - r), int(cy), int(cx + r), int(cy + r)),
                lambda d, sc, ox, oy: d.pieslice((int(0.0), int(0.0), int(2 * r) * sc - 1, int(2 * r) * sc - 1 + int(r * sc)), 180, 360, fill=255), col)
    elif name == "sparkle":
        _poly(img, P([(0, -1), (0.2, -0.2), (1, 0), (0.2, 0.2), (0, 1), (-0.2, 0.2), (-1, 0), (-0.2, -0.2)]), fill=col)
    elif name == "diamond":
        _poly(img, P([(0, -1), (0.8, 0), (0, 1), (-0.8, 0)]), fill=col)
    elif name == "clock":
        w = max(2, int(s * 0.12))
        _ell(img, (cx - r, cy - r, cx + r, cy + r), outline=col, width=w)
        _line(img, (cx, cy), (cx, cy - 0.58 * r), col, w)
        _line(img, (cx, cy), (cx + 0.42 * r, cy + 0.2 * r), col, w)
    elif name == "bell":
        _poly(img, P([(-0.18, -0.98), (0.18, -0.98), (0.2, -0.72), (0.62, -0.2), (0.7, 0.5), (0.92, 0.66),
                      (-0.92, 0.66), (-0.7, 0.5), (-0.62, -0.2), (-0.2, -0.72)]), fill=col)
        _ell(img, (cx - 0.24 * r, cy + 0.6 * r, cx + 0.24 * r, cy + 1.0 * r), fill=_darken(col, 0.2))
    elif name == "megaphone":
        _poly(img, P([(-0.95, -0.28), (-0.35, -0.28), (0.7, -0.88), (0.7, 0.88), (-0.35, 0.28), (-0.95, 0.28)]), fill=col)
        _poly(img, P([(-0.6, 0.28), (-0.25, 0.28), (-0.1, 0.95), (-0.45, 0.95)]), fill=_darken(col, 0.25))
        _poly(img, P([(0.8, -0.35), (1.0, -0.35), (1.0, 0.35), (0.8, 0.35)]), fill=_lighten(col, 0.3))
    elif name == "warn":
        _poly(img, P([(0, -0.95), (1.0, 0.8), (-1.0, 0.8)]), fill=col)
        _poly(img, P([(-0.09, -0.4), (0.09, -0.4), (0.07, 0.22), (-0.07, 0.22)]), fill=(255, 255, 255, 240))
        _ell(img, (cx - 0.1 * r, cy + 0.36 * r, cx + 0.1 * r, cy + 0.56 * r), fill=(255, 255, 255, 240))
    elif name == "gift":
        _rr(img, (cx - 0.85 * r, cy - 0.15 * r, cx + 0.85 * r, cy + 0.95 * r), max(2, int(s * 0.1)), fill=col)
        _rr(img, (cx - r, cy - 0.5 * r, cx + r, cy - 0.05 * r), max(2, int(s * 0.1)), fill=_lighten(col, 0.2))
        _poly(img, P([(-0.1, -0.5), (0.1, -0.5), (0.1, 0.95), (-0.1, 0.95)]), fill=_darken(col, 0.45))
        _ell(img, (cx - 0.55 * r, cy - 0.98 * r, cx - 0.02 * r, cy - 0.5 * r), outline=_lighten(col, 0.3), width=max(2, int(s * 0.1)))
        _ell(img, (cx + 0.02 * r, cy - 0.98 * r, cx + 0.55 * r, cy - 0.5 * r), outline=_lighten(col, 0.3), width=max(2, int(s * 0.1)))
    elif name == "gear":
        for k in range(8):
            a = k * 45
            _poly(img, P(_rot([(-0.16, -1.0), (0.16, -1.0), (0.16, -0.6), (-0.16, -0.6)], a)), fill=col)
        _ell(img, (cx - 0.72 * r, cy - 0.72 * r, cx + 0.72 * r, cy + 0.72 * r), fill=col)
        _ell(img, (cx - 0.3 * r, cy - 0.3 * r, cx + 0.3 * r, cy + 0.3 * r), fill=(24, 26, 38))


def _stars(img, x, y, filled, total=MAX_STARS, size=20, gap=5) -> int:
    """Estrellas vectoriales AA. Devuelve el ancho ocupado."""
    for i in range(total):
        cx = x + i * (size + gap) + size / 2
        cy = y + size / 2
        if i < filled:
            _poly(img, _star_pts(cx, cy, size * 1.12), fill=(255, 205, 60), outline=(255, 244, 170), width=1)
        else:
            _poly(img, _star_pts(cx, cy, size * 1.12), fill=(38, 42, 58), outline=(88, 96, 124), width=1)
    return total * (size + gap) - gap


# =====================================================================
# COMPONENTES: chips, barras, retratos
# =====================================================================
def _chip(img, d, x, y, text, fg, bg, font=None, h=24, px=10, icon=None, outline=None, align="l") -> int:
    """Pastilla redondeada. align='r' → x es el borde derecho. Devuelve el ancho."""
    font = font or _font(12, weight="bold")
    text = _clean(text)
    isz = int(h * 0.56)
    w = px * 2 + _tw(text, font) + ((isz + 6) if icon else 0)
    x0 = x - w if align == "r" else x
    _rr(img, (x0, y, x0 + w, y + h), h // 2, fill=bg, outline=outline, width=1)
    tx = x0 + px
    if icon:
        _icon(img, icon, tx + isz / 2, y + h / 2, isz, fg)
        tx += isz + 6
    _txt(d, tx, y + h / 2, text, font, fg, valign="m")
    return w


@lru_cache(maxsize=128)
def _art_cached(species_id: str, w: int, h: int, gray: bool = False) -> Image.Image:
    p = image_path(species_id)
    art = None
    if os.path.isfile(p):
        try:
            art = Image.open(p).convert("RGBA").resize((w, h), Image.Resampling.LANCZOS)
        except Exception:
            art = None
    if art is None:
        art = _grad((w, h), (44, 48, 70), (24, 26, 40), "d")
    # viñeta suave para integrar la ilustración con el marco
    rad = Image.radial_gradient("L").resize((w, h), Image.Resampling.BILINEAR)
    shade = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    shade.putalpha(rad.point(lambda v: int(max(0, v - 110) * 0.85)))
    art.alpha_composite(shade)
    if gray:
        g = art.convert("L").point(lambda v: int(v * 0.5)).convert("RGBA")
        return g
    return art


def _art_tile(img, species_id, box, r, border=None, border_w=3, gray=False):
    x0, y0, x1, y1 = (int(v) for v in box)
    art = _art_cached(species_id, x1 - x0, y1 - y0, gray)
    _rr(img, box, r, fill=art)
    if border is not None:
        _rr(img, box, r, outline=border, width=border_w)


def _hp_palette(ratio: float):
    """Verde neón > ámbar > rojo alerta (claro, base)."""
    if ratio > 0.50:
        return (150, 255, 190), (28, 205, 110)
    if ratio > 0.25:
        return (255, 226, 120), (255, 150, 28)
    return (255, 140, 140), (232, 40, 62)


def _bar(img, box, ratio, c_light, c_base, shine=True, ticks=False, glow=True, pattern=False):
    """Barra de progreso con degradado, brillo, borde y (opcional) marcas / patrón diagonal."""
    x0, y0, x1, y1 = (int(v) for v in box)
    w, h = x1 - x0, y1 - y0
    r = h // 2
    ratio = max(0.0, min(1.0, float(ratio)))
    _rr(img, (x0 - 1, y0 - 1, x1 + 1, y1 + 1), r + 1, fill=(8, 9, 14, 255), outline=(255, 255, 255, 46), width=1)
    fw = int(w * ratio)
    if fw > 0:
        fw = max(h, fw)
        fill_box = (x0, y0, x0 + min(w, fw), y1)
        if glow:
            _halo(img, fill_box, c_base, blur=7, alpha=90, r=r)
        g = _grad((fill_box[2] - fill_box[0], h), c_light, c_base, "v")
        if pattern:
            pat = Image.new("RGBA", g.size, (0, 0, 0, 0))
            pd = ImageDraw.Draw(pat)
            for sx in range(-h, g.size[0] + h, 12):
                pd.polygon([(sx, h), (sx + 6, h), (sx + 6 + h, 0), (sx + h, 0)], fill=(255, 255, 255, 34))
            g.alpha_composite(pat)
        _rr(img, fill_box, r, fill=g)
        if shine:
            _rr(img, (fill_box[0] + 3, y0 + 2, fill_box[2] - 3, y0 + max(3, h // 2 - 1)), max(1, h // 4), fill=(255, 255, 255, 62))
    if ticks:
        for k in (1, 2, 3):
            tx = x0 + int(w * k / 4)
            _line(img, (tx, y0 + 1), (tx, y1 - 1), (8, 9, 14, 150), 1)


def _hp_bar(img, box, ratio, shield: float = 0.0):
    c_l, c_b = _hp_palette(ratio)
    _bar(img, box, ratio, c_l, c_b, ticks=True)
    if shield > 0:
        x0, y0, x1, y1 = box
        sw = int((x1 - x0) * min(1.0, shield))
        _rr(img, (x0 - 2, y0 - 2, x0 + max(sw, y1 - y0), y1 + 2), (y1 - y0) // 2 + 2, outline=(*CYAN, 230), width=2)


def _frame(img, box, r, c1, c2, fill=(21, 23, 33, 240), width=3, inner=True):
    x0, y0, x1, y1 = (int(v) for v in box)
    _rr(img, box, r, fill=fill)
    _rr(img, box, r, outline=_grad((x1 - x0, y1 - y0), c1, c2, "d"), width=width)
    if inner:
        _rr(img, (x0 + width + 3, y0 + width + 3, x1 - width - 3, y1 - width - 3), max(4, r - width - 3), outline=(255, 255, 255, 14), width=1)


def _panel(img, box, r=14, accent=None, fill=None):
    _rr(img, box, r, fill=fill or (*PANEL_HI, 235), outline=(*(accent or (255, 255, 255)), 56 if accent else 22), width=1)


def _clip_rr(size, box, r) -> Image.Image:
    m = Image.new("L", (size[0] * 2, size[1] * 2), 0)
    ImageDraw.Draw(m).rounded_rectangle(tuple(v * 2 for v in box), radius=r * 2, fill=255)
    return m.resize(size, Image.Resampling.BOX)


def _to_discord_file(img: Image.Image, filename: str) -> discord.File:
    buf = io.BytesIO()
    img.convert("RGB").save(buf, format="JPEG", quality=94, subsampling=0, optimize=True)
    buf.seek(0)
    return discord.File(buf, filename=filename)


def _display(text, fallback="ENTRENADOR", limit=24) -> str:
    return (_clean(text, limit) or fallback).upper()


# =====================================================================
# 1. TARJETA COLECCIONABLE DE TROBIMON (/mascota ver y /trobidex)
# =====================================================================
def render_pet_card(pet: dict, owner_name: Optional[str] = None) -> tuple[discord.File, str]:
    sp = CREATURES[pet["species_id"]]
    rar = RARITIES[sp["rarity"]]
    el = ELEMENTS[sp["element"]]
    el_col = ELEMENT_COLORS.get(sp["element"], (255, 140, 40))
    rar_col = _int_to_rgb(rar["color"])
    stars = int(pet.get("stars") or 0)
    lvl = pet.get("level", 1)
    holo = RARITY_HOLO.get(sp["rarity"], 8)

    W, H = 960, 540
    img = _canvas(W, H, [(190, 120, 380, 320, el_col, 95), (800, 470, 380, 260, rar_col, 70)])
    d = ImageDraw.Draw(img, "RGBA")

    card = (10, 10, W - 10, H - 10)
    _frame(img, card, 30, rar_col, el_col)
    _holo(img, card, 30, holo)

    # ---- Columna izquierda: ilustración
    art_box = (38, 40, 398, 400)
    _halo(img, art_box, el_col, blur=16, alpha=120, r=24)
    _art_tile(img, sp["id"], art_box, 24, border=_grad((360, 360), _lighten(el_col, 0.3), el_col, "d"), border_w=3)
    _holo(img, art_box, 24, int(holo * 1.5))
    _chip(img, d, 52, 52, f"#{sp['num']:02d}", INK, (*el_col, 240), _font(13, weight="black"), h=26, px=11)
    _chip(img, d, 384, 52, rar["name"].upper(), INK, (*rar_col, 245), _font(12, weight="black"), h=26, px=11, icon="diamond", align="r")

    # Panel de ascensión
    _panel(img, (38, 414, 398, 500), r=18, accent=GOLD)
    _txt(d, 58, 426, "ASCENSIÓN", _font(11, weight="bold"), MUTED)
    _stars(img, 58, 448, stars, MAX_STARS, size=26, gap=9)
    _txt(d, 378, 424, f"+{int(stars * STAR_STAT_BONUS * 100)}%", _font(26, weight="black"), GOLD if stars else DIM, align="r")
    _txt(d, 378, 456, "HP / ATQ", _font(11, weight="bold"), MUTED, align="r")

    # ---- Columna derecha
    rx, rr_ = 428, W - 38
    rw = rr_ - rx
    cp = pet_power(pet)
    disp_name = _display(pet.get("nickname") or sp["name"], "TROBIMON", 22)
    f_name = _font(34, weight="black")
    _txt(d, rx, 32, _fit(disp_name, f_name, rw - 150), f_name, TEXT, shadow=True)
    _chip(img, d, rr_, 36, f"{cp:,} CP", GOLD, (*GOLD, 34), _font(14, weight="black"), h=32, px=13, icon="bolt", outline=(*GOLD, 150), align="r")
    sub = f"{sp['name']}  ·  " + (f"Entrenador: {_clean(owner_name, 18)}" if owner_name else "Ficha del Trobidex")
    _txt(d, rx, 76, _fit(sub, _font(14), rw), _font(14), MUTED)

    cx_ = rx
    cx_ += _chip(img, d, cx_, 98, f"NV. {lvl}", TEXT, (*PANEL_HI, 255), _font(12, weight="black"), h=24, px=11, outline=(255, 255, 255, 40)) + 8
    cx_ += _chip(img, d, cx_, 98, el["name"].upper(), INK, (*el_col, 240), _font(12, weight="black"), h=24, px=11, icon="diamond") + 8
    if sp.get("stage"):
        _chip(img, d, cx_, 98, f"ETAPA {sp['stage']}", MUTED, (*PANEL, 255), _font(12, weight="bold"), h=24, px=11, outline=(255, 255, 255, 30))

    # ---- Estadísticas HP / ATQ
    hp, atk = pet_stats(sp["id"], lvl, pet.get("held_item"), stars)
    bw = (rw - 12) // 2
    for i, (lab, val, ratio, icon, col) in enumerate([
        ("VIDA", hp, hp / 650.0, "heart", GREEN),
        ("ATAQUE", atk, atk / 180.0, "sword", (255, 160, 70)),
    ]):
        bx = rx + i * (bw + 12)
        _panel(img, (bx, 130, bx + bw, 198), r=14, accent=col)
        _icon(img, icon, bx + 26, 152, 22, col)
        _txt(d, bx + 46, 140, lab, _font(11, weight="bold"), MUTED)
        _txt(d, bx + 46, 154, str(val), _font(22, weight="black"), TEXT)
        _bar(img, (bx + 14, 184, bx + bw - 14, 192), min(1.0, ratio), _lighten(col, 0.4), col, shine=False, glow=False)

    # ---- XP
    xp = pet.get("xp", 0)
    xp_need = max(1, pet_xp_needed(lvl))
    _txt(d, rx, 213, "EXP", _font(12, weight="bold"), MUTED, valign="m")
    _bar(img, (rx + 44, 207, rr_ - 108, 219), xp / xp_need, (160, 225, 255), (60, 165, 255), pattern=True)
    _txt(d, rr_, 213, f"{xp}/{xp_need}", _font(12, weight="bold"), TEXT, align="r", valign="m")

    # ---- Pasiva + objeto
    pas = sp.get("passive", {})
    held_id = pet.get("held_item")
    held_name = ITEMS[held_id]["name"] if held_id and held_id in ITEMS else "Sin objeto"
    _panel(img, (rx, 236, rr_, 292), r=14, accent=el_col)
    _icon(img, "diamond", rx + 20, 255, 14, el_col)
    f_pn = _font(14, weight="bold")
    _txt(d, rx + 36, 247, _fit(f"PASIVA · {pas.get('name', 'Ninguna')}".upper(), f_pn, rw - 200), f_pn, GOLD, valign="m")
    _chip(img, d, rr_ - 10, 244, held_name, TEXT, (255, 255, 255, 22), _font(11, weight="bold"), h=22, px=9, icon="shield", align="r")
    pd_txt = re.sub(r"^\[[^\]]*\]\s*", "", pas.get("desc", ""))
    _txt(d, rx + 16, 268, _fit(pd_txt, _font(12), rw - 32), _font(12), (205, 212, 232))

    # ---- Habilidades
    _rr(img, (rx, 303, rx + 4, 316), 2, fill=el_col)
    _txt(d, rx + 12, 303, "ARSENAL DE HABILIDADES", _font(11, weight="black"), el_col)
    sy = 322
    f_sk, f_sd, f_ch = _font(13, weight="bold"), _font(11), _font(10, weight="black")
    for idx, sk in enumerate(pet_skills(pet)[:5]):
        ultimate = idx == 3
        secret = idx == 4
        tint = GOLD if ultimate else ((190, 140, 255) if secret else el_col)
        _rr(img, (rx, sy, rr_, sy + 34), 10, fill=(*PANEL, 235), outline=(*tint, 70 if (ultimate or secret) else 28), width=1)
        _rr(img, (rx + 7, sy + 8, rx + 10, sy + 26), 1, fill=tint)
        cd_txt = "SIN ESPERA" if sk["cd"] == 0 else f"CD {sk['cd']}T"
        cw = _chip(img, d, rr_ - 8, sy + 8, cd_txt, MUTED, (255, 255, 255, 18), f_ch, h=18, px=8, align="r")
        mw = _chip(img, d, rr_ - 16 - cw, sy + 8, f"x{sk['dmg_mult']}", INK, (*tint, 235), f_ch, h=18, px=8, align="r")
        room = rw - 28 - cw - mw - 22
        _txt(d, rx + 18, sy + 4, _fit(sk["name"].upper(), f_sk, room), f_sk, TEXT)
        _txt(d, rx + 18, sy + 19, _fit(sk["desc"], f_sd, room), f_sd, MUTED)
        sy += 37

    fname = f"card_{sp['id']}.jpg"
    return _to_discord_file(img, fname), f"attachment://{fname}"


# =====================================================================
# 2. BANNER GRÁFICO DE EQUIPO 3v3 (/equipo ver)
# =====================================================================
def render_team_banner(owner_name: str, team: list[dict], synergy: dict, total_cp: int, tower_floor: int) -> tuple[discord.File, str]:
    W, H = 1080, 552
    blobs = []
    for idx, p in enumerate(team[:3]):
        col = ELEMENT_COLORS.get(CREATURES[p["species_id"]]["element"], (255, 140, 40))
        blobs.append((24 + idx * 348 + 168, 300, 320, 330, col, 80))
    img = _canvas(W, H, blobs)
    d = ImageDraw.Draw(img, "RGBA")

    _frame(img, (8, 8, W - 8, H - 8), 28, (255, 190, 70), (150, 110, 255), fill=(19, 21, 31, 232))

    # Cabecera
    _rr(img, (24, 22, W - 24, 78), 16, fill=(*PANEL_HI, 245), outline=(255, 255, 255, 28), width=1)
    _icon(img, "shield", 52, 50, 26, GOLD)
    f_t = _font(24, weight="black")
    _txt(d, 74, 50, _fit(f"ESCUADRÓN DE {_display(owner_name, 'ENTRENADOR', 22)}", f_t, 560), f_t, TEXT, valign="m")
    tw_ = _chip(img, d, W - 40, 36, f"PISO {tower_floor}", (205, 150, 255), (190, 120, 255, 36), _font(14, weight="black"), h=32, px=13, icon="tower", outline=(190, 120, 255, 150), align="r")
    _chip(img, d, W - 40 - tw_ - 10, 36, f"{total_cp:,} CP", GOLD, (*GOLD, 34), _font(14, weight="black"), h=32, px=13, icon="bolt", outline=(*GOLD, 150), align="r")

    slot_labels = ["LÍDER", "VANGUARDIA", "APOYO"]
    card_w, card_h, top = 336, 440, 92
    for idx in range(3):
        cx = 24 + idx * (card_w + 12)
        box = (cx, top, cx + card_w, top + card_h)
        if idx >= len(team):
            _rr(img, box, 22, fill=(*PANEL, 170), outline=(255, 255, 255, 34), width=2)
            _txt(d, cx + card_w // 2, top + card_h // 2 - 10, "PUESTO VACÍO", _font(20, weight="black"), DIM, align="c", valign="m")
            _txt(d, cx + card_w // 2, top + card_h // 2 + 16, "Usa /equipo asignar", _font(13), DIM, align="c", valign="m")
            continue

        p = team[idx]
        sp = CREATURES[p["species_id"]]
        rar = RARITIES[sp["rarity"]]
        el = ELEMENTS[sp["element"]]
        el_col = ELEMENT_COLORS.get(sp["element"], (255, 140, 40))
        rar_col = _int_to_rgb(rar["color"])
        stars = int(p.get("stars") or 0)
        hp, atk = pet_stats(sp["id"], p["level"], p.get("held_item"), stars)
        hp = int(hp * (1.0 + synergy.get("hp_mult", 0.0)))
        atk = int(atk * (1.0 + synergy.get("atk_mult", 0.0)))

        _frame(img, box, 22, rar_col, el_col, fill=(25, 27, 39, 245), width=2)
        _holo(img, box, 22, RARITY_HOLO.get(sp["rarity"], 8))

        _chip(img, d, cx + 14, top + 14, f"{idx + 1} · {slot_labels[idx]}", INK, (*el_col, 240), _font(11, weight="black"), h=24, px=11)
        _chip(img, d, cx + card_w - 14, top + 14, f"#{p['pet_uid']}", MUTED, (255, 255, 255, 18), _font(11, weight="bold"), h=24, px=10, align="r")

        art_box = (cx + 58, top + 46, cx + 278, top + 266)
        _halo(img, art_box, el_col, blur=14, alpha=110, r=22)
        _art_tile(img, sp["id"], art_box, 22, border=_grad((220, 220), _lighten(el_col, 0.3), el_col, "d"), border_w=3)

        f_n = _font(21, weight="black")
        name_txt = _display(p.get("nickname") or sp["name"], "TROBIMON", 18)
        _txt(d, cx + 18, top + 278, _fit(name_txt, f_n, card_w - 36), f_n, TEXT)
        x_ = cx + 18
        x_ += _chip(img, d, x_, top + 310, f"NV. {p['level']}", TEXT, (*PANEL_HI, 255), _font(11, weight="black"), h=22, px=10, outline=(255, 255, 255, 38)) + 6
        x_ += _chip(img, d, x_, top + 310, el["name"].upper(), INK, (*el_col, 240), _font(11, weight="black"), h=22, px=10, icon="diamond") + 6
        _chip(img, d, cx + card_w - 18, top + 310, f"{pet_power(p)} CP", GOLD, (*GOLD, 30), _font(11, weight="black"), h=22, px=10, icon="bolt", align="r")

        _stars(img, cx + 18, top + 340, stars, MAX_STARS, size=16, gap=4)

        for r_i, (icon, val, ratio, col) in enumerate([("heart", hp, hp / 650.0, GREEN), ("sword", atk, atk / 180.0, (255, 160, 70))]):
            ry = top + 366 + r_i * 26
            _icon(img, icon, cx + 28, ry + 7, 16, col)
            _txt(d, cx + 44, ry + 7, str(val), _font(14, weight="black"), TEXT, valign="m")
            _bar(img, (cx + 98, ry + 2, cx + card_w - 20, ry + 12), min(1.0, ratio), _lighten(col, 0.4), col, shine=False, glow=False)

        pas_name = sp.get("passive", {}).get("name", "")
        held_name = ITEMS[p["held_item"]]["name"] if p.get("held_item") in ITEMS else "Sin objeto"
        f_pp = _font(11)
        _txt(d, cx + 18, top + 422, _fit(f"{pas_name}  ·  {held_name}", f_pp, card_w - 36), f_pp, MUTED, valign="m")

    fname = "team_banner.jpg"
    return _to_discord_file(img, fname), f"attachment://{fname}"


# =====================================================================
# 3. ARENA DE COMBATE VS (/mascota entrenar, torre, combatir)
# =====================================================================
def _get_status_pills(u) -> list[tuple[str, tuple[int, int, int]]]:
    pills = []
    if getattr(u, "burn_turns", 0) > 0:
        pills.append(("QUEMADO", (255, 110, 50)))
    if getattr(u, "poison_turns", 0) > 0:
        pills.append(("VENENO", (150, 235, 70)))
    if getattr(u, "expose_turns", 0) > 0:
        pills.append(("EXPUESTO", (255, 180, 50)))
    if getattr(u, "stunned", False):
        pills.append(("ATURDIDO", (255, 225, 60)))
    if getattr(u, "shield", 0) > 0:
        pills.append((f"ESCUDO {int(u.shield * 100)}%", CYAN))
    if getattr(u, "thorns_turns", 0) > 0:
        pills.append(("ESPINAS", (100, 240, 150)))
    return pills


def _hp_bar_color(ratio: float) -> tuple[int, int, int]:
    return _hp_palette(ratio)[1]


def _battle_side(img, d, side, unit, x0, px, mirror, col, adv_state, is_turn, W):
    """Dibuja un bando: retrato, datos, barra HP, estados, orbes de equipo y pasiva."""
    sp = unit.species
    el = ELEMENTS[sp["element"]]
    ratio = max(0.0, min(1.0, unit.hp / max(1, unit.max_hp)))
    info_w = 200
    ax = px  # retrato x
    psize = 188
    p_box = (ax, 50, ax + psize, 50 + psize)

    # Pedestal y resplandor
    _halo(img, p_box, col, blur=18, alpha=130, r=24)
    _ell(img, (ax + 6, 50 + psize - 14, ax + psize - 6, 50 + psize + 14), fill=(*col, 70), outline=(*col, 190), width=2)
    _art_tile(img, sp["id"], p_box, 24, border=_grad((psize, psize), _lighten(col, 0.35), col, "d"), border_w=3)

    # Etiqueta de ventaja / desventaja sobre el retrato
    adv, dis = adv_state
    if adv and not dis:
        _chip(img, d, ax + psize // 2 - 48, 50 + psize - 13, "VENTAJA +25%", INK, (*GREEN, 250), _font(11, weight="black"), h=26, px=10, icon="up")
    elif dis and not adv:
        _chip(img, d, ax + psize // 2 - 52, 50 + psize - 13, "DESVENTAJA -25%", INK, (*RED, 250), _font(11, weight="black"), h=26, px=10, icon="down")

    # Datos (columna interior)
    ix = x0
    owner = _display(side.owner_name, "ENTRENADOR", 18)
    if is_turn:
        tw_ = _chip(img, d, ix, 50, "TU TURNO", INK, (*GOLD, 250), _font(10, weight="black"), h=20, px=9)
        _txt(d, ix + tw_ + 8, 60, _fit(owner, _font(12, weight="bold"), info_w - tw_ - 8), _font(12, weight="bold"), col, valign="m")
    else:
        _txt(d, ix, 60, _fit(owner, _font(12, weight="bold"), info_w), _font(12, weight="bold"), col, valign="m")
    f_n = _font(27, weight="black")
    _txt(d, ix, 76, _fit(_display(unit.short_name, "TROBIMON", 16), f_n, info_w), f_n, TEXT, shadow=True)
    cx_ = ix
    cx_ += _chip(img, d, cx_, 112, f"NV. {unit.pet['level']}", TEXT, (*PANEL_HI, 255), _font(11, weight="black"), h=22, px=10, outline=(255, 255, 255, 38)) + 6
    _chip(img, d, cx_, 112, el["name"].upper(), INK, (*col, 240), _font(11, weight="black"), h=22, px=10, icon="diamond")
    _stars(img, ix, 140, unit.stars, MAX_STARS, size=15, gap=4)

    # HP
    _icon(img, "heart", ix + 8, 175, 15, GREEN if ratio > 0.5 else (RED if ratio <= 0.25 else (255, 190, 60)))
    _txt(d, ix + 22, 175, f"{unit.hp}", _font(15, weight="black"), TEXT, valign="m")
    _txt(d, ix + 22 + _tw(f"{unit.hp}", _font(15, weight="black")) + 3, 176, f"/ {unit.max_hp}", _font(12, weight="semibold"), MUTED, valign="m")
    _txt(d, ix + info_w, 175, f"{int(round(ratio * 100))}%", _font(15, weight="black"), _hp_bar_color(ratio), align="r", valign="m")
    _hp_bar(img, (ix, 188, ix + info_w, 202), ratio, shield=getattr(unit, "shield", 0.0))

    # ATQ
    _icon(img, "sword", ix + 8, 220, 15, (255, 160, 70))
    _txt(d, ix + 22, 220, f"{int(unit.base_atk * unit.atk_mult)}", _font(14, weight="black"), TEXT, valign="m")
    _txt(d, ix + 22 + _tw(f"{int(unit.base_atk * unit.atk_mult)}", _font(14, weight="black")) + 4, 221, "ATQ", _font(11, weight="semibold"), MUTED, valign="m")
    if getattr(unit, "atk_mult", 1.0) > 1.01:
        _chip(img, d, ix + info_w, 210, f"+{int(round((unit.atk_mult - 1) * 100))}% ATQ", INK, (*GREEN, 235), _font(10, weight="black"), h=20, px=8, icon="up", align="r")
    elif getattr(unit, "atk_mult", 1.0) < 0.99:
        _chip(img, d, ix + info_w, 210, f"-{int(round((1 - unit.atk_mult) * 100))}% ATQ", INK, (*RED, 235), _font(10, weight="black"), h=20, px=8, icon="down", align="r")

    # Estados
    pills = _get_status_pills(unit)
    sx = ix
    f_p = _font(10, weight="black")
    for name, pc in pills[:3]:
        sx += _chip(img, d, sx, 238, name, INK, (*pc, 240), f_p, h=20, px=8) + 5
    if len(pills) > 3:
        _chip(img, d, sx, 238, f"+{len(pills) - 3}", TEXT, (255, 255, 255, 40), f_p, h=20, px=8)

    # Equipo: mini-retratos con HP
    ty = 272
    for i, u in enumerate(side.units):
        tx = ax + i * 64 if not mirror else ax + psize - 56 - i * 64
        tb = (tx, ty, tx + 56, ty + 56)
        ucol = ELEMENT_COLORS.get(u.species["element"], col)
        is_active = u is unit
        if u.alive:
            _art_tile(img, u.species["id"], tb, 14, border=(*ucol, 255) if is_active else (255, 255, 255, 60), border_w=3 if is_active else 1)
            ur = max(0.0, min(1.0, u.hp / max(1, u.max_hp)))
            _bar(img, (tx, ty + 62, tx + 56, ty + 68), ur, *_hp_palette(ur), shine=False, glow=False)
        else:
            _art_tile(img, u.species["id"], tb, 14, border=(120, 40, 50, 220), border_w=2, gray=True)
            _icon(img, "cross", tx + 28, ty + 28, 22, (235, 70, 80))
            _bar(img, (tx, ty + 62, tx + 56, ty + 68), 0, *_hp_palette(0), shine=False, glow=False)

    # Tarjeta de pasiva del luchador activo
    pas = getattr(unit, "passive", None) or {}
    pcx = ix
    _panel(img, (pcx, 272, pcx + info_w, 346), r=14, accent=col)
    _icon(img, "diamond", pcx + 16, 288, 11, GOLD)
    f_pn = _font(12, weight="black")
    _txt(d, pcx + 28, 288, _fit(pas.get("name", "Sin pasiva").upper(), f_pn, info_w - 40), f_pn, GOLD, valign="m")
    f_pd = _font(11)
    desc = re.sub(r"^\[[^\]]*\]\s*", "", pas.get("desc", "") or "")
    for li, line in enumerate(_wrap(desc, f_pd, info_w - 24, 3)):
        _txt(d, pcx + 12, 302 + li * 13, line, f_pd, (200, 207, 228))


def render_battle_banner(side1, side2, mode_label: str = "", turn: Optional[int] = None) -> tuple[discord.File, str]:
    W, H = 1024, 440
    u1, u2 = side1.active, side2.active
    el1, el2 = ELEMENTS[u1.species["element"]], ELEMENTS[u2.species["element"]]
    c1 = ELEMENT_COLORS.get(u1.species["element"], (255, 110, 45))
    c2 = ELEMENT_COLORS.get(u2.species["element"], (65, 185, 255))

    img = _canvas(W, H, [(190, 190, 420, 360, c1, 105), (W - 190, 190, 420, 360, c2, 105), (W // 2, 210, 220, 300, GOLD, 26)], dots=False)

    # División diagonal dinámica: la línea se inclina hacia el bando con ventaja elemental
    adv1 = u2.species["element"] in el1.get("beats", [])
    adv2 = u1.species["element"] in el2.get("beats", [])
    skew = 46 + (10 if adv1 and not adv2 else (-10 if adv2 and not adv1 else 0))
    top_x, bot_x = W // 2 + skew, W // 2 - skew

    scene = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(scene, "RGBA")
    sd.polygon([(0, 0), (top_x, 0), (bot_x, H), (0, H)], fill=(*c1, 34))
    sd.polygon([(top_x, 0), (W, 0), (W, H), (bot_x, H)], fill=(*c2, 34))
    # Rejilla de suelo en perspectiva
    for ly in (262, 290, 326, 372, 428):
        sd.line([(0, ly), (W, ly)], fill=(255, 255, 255, int(8 + (ly - 250) * 0.12)), width=1)
    for lx in range(-200, W + 200, 78):
        sd.line([(W // 2, 236), (lx, H)], fill=(255, 255, 255, 9), width=1)
    scene.putalpha(ImageChops.multiply(scene.getchannel("A"), _clip_rr((W, H), (8, 8, W - 8, H - 8), 26)))
    img.alpha_composite(scene)

    # Marco
    _rr(img, (8, 8, W - 8, H - 8), 26, outline=_grad((W - 16, H - 16), (*c1, 255), (*c2, 255), "h"), width=3)
    _rr(img, (14, 14, W - 14, H - 14), 21, outline=(255, 255, 255, 14), width=1)

    # Línea de choque con resplandor
    seam = (W // 2 - 1, 0)
    for wdt, a in ((14, 26), (7, 60), (2, 230)):
        _line(img, (top_x, 12), (bot_x, H - 12), (255, 214, 100, a), wdt)

    d = ImageDraw.Draw(img, "RGBA")
    _battle_side(img, d, side1, u1, 244, 34, False, c1, (adv1, adv2), turn == 0, W)
    _battle_side(img, d, side2, u2, 592, W - 34 - 188, True, c2, (adv2, adv1), turn == 1, W)

    # Emblema VS
    cx, cy = W // 2, 140
    _halo(img, (cx - 40, cy - 40, cx + 40, cy + 40), GOLD, blur=16, alpha=110, r=40)
    _poly(img, [(cx, cy - 46), (cx + 50, cy), (cx, cy + 46), (cx - 50, cy)], fill=(22, 24, 36, 250), outline=_lighten(GOLD, 0.1), width=3)
    _poly(img, [(cx, cy - 36), (cx + 39, cy), (cx, cy + 36), (cx - 39, cy)], outline=(255, 214, 100, 70), width=1)
    _txt(d, cx, cy, "VS", _font(28, weight="black"), _lighten(GOLD, 0.3), align="c", valign="m")

    # Barra inferior: vivos + ventaja elemental + modo
    by = 360
    _rr(img, (28, by, W - 28, by + 58), 18, fill=(15, 16, 24, 235), outline=(255, 255, 255, 26), width=1)
    f_s = _font(12, weight="black")
    _chip(img, d, 44, by + 17, f"VIVOS {side1.alive_count()}/{len(side1.units)}", c1, (*c1, 34), f_s, h=24, px=12, outline=(*c1, 120))
    _chip(img, d, W - 44, by + 17, f"VIVOS {side2.alive_count()}/{len(side2.units)}", c2, (*c2, 34), f_s, h=24, px=12, outline=(*c2, 120), align="r")

    f_m = _font(14, weight="black")
    if adv1 and not adv2:
        txt, col, ic = f"VENTAJA ELEMENTAL · {_display(side1.owner_name, 'J1', 12)} · +25% DAÑO", GREEN, "up"
    elif adv2 and not adv1:
        txt, col, ic = f"VENTAJA ELEMENTAL · {_display(side2.owner_name, 'J2', 12)} · +25% DAÑO", GREEN, "up"
    elif adv1 and adv2:
        txt, col, ic = "CHOQUE ELEMENTAL DIRECTO", GOLD, "bolt"
    else:
        txt, col, ic = "DUELO TÁCTICO · SIN VENTAJAS", MUTED, "diamond"
    mw = _tw(txt, f_m) + 56
    mx0 = (W - mw) // 2
    _rr(img, (mx0, by + 11, mx0 + mw, by + 47), 18, fill=(*col, 30), outline=(*col, 170), width=1)
    _icon(img, ic, mx0 + 24, by + 29, 15, col)
    _txt(d, mx0 + 40, by + 29, txt, f_m, col if col != MUTED else (200, 207, 228), valign="m")

    if mode_label:
        _chip(img, d, W // 2 - _tw(_clean(mode_label).upper(), _font(10, weight="black")) // 2 - 12, 22,
              _clean(mode_label).upper(), GOLD, (*GOLD, 26), _font(10, weight="black"), h=22, px=12, outline=(*GOLD, 100))

    fname = "battle_vs.jpg"
    return _to_discord_file(img, fname), f"attachment://{fname}"


# =====================================================================
# 4. BANNER DE ENCUENTRO SALVAJE (/cazar)
# =====================================================================
def render_encounter_banner(sp: dict, wild_level: int, hp: int, atk: int, catch_chance: float) -> tuple[discord.File, str]:
    W, H = 960, 420
    el = ELEMENTS[sp["element"]]
    rar = RARITIES[sp["rarity"]]
    el_col = ELEMENT_COLORS.get(sp["element"], (255, 140, 40))
    rar_col = _int_to_rgb(rar["color"])

    img = _canvas(W, H, [(190, 220, 400, 330, el_col, 95), (760, 200, 360, 320, rar_col, 55)])
    d = ImageDraw.Draw(img, "RGBA")
    card = (10, 10, W - 10, H - 10)
    _frame(img, card, 28, el_col, rar_col)
    _holo(img, card, 28, RARITY_HOLO.get(sp["rarity"], 8))

    # Cabecera
    _rr(img, (26, 24, W - 26, 70), 16, fill=(*PANEL_HI, 245), outline=(255, 255, 255, 26), width=1)
    _icon(img, "paw", 54, 47, 24, el_col)
    _txt(d, 76, 47, "ENCUENTRO SALVAJE", _font(21, weight="black"), TEXT, valign="m")
    _chip(img, d, W - 42, 35, "ZONA SALVAJE · HUELLAS FRESCAS", el_col, (*el_col, 30), _font(11, weight="black"), h=24, px=12, outline=(*el_col, 130), align="r")

    # Retrato
    a_box = (38, 88, 318, 368)
    _halo(img, a_box, rar_col, blur=18, alpha=125, r=24)
    _art_tile(img, sp["id"], a_box, 24, border=_grad((280, 280), _lighten(rar_col, 0.3), rar_col, "d"), border_w=3)
    _holo(img, a_box, 24, int(RARITY_HOLO.get(sp["rarity"], 8) * 1.5))
    _chip(img, d, 52, 100, f"#{sp['num']:02d}", INK, (*el_col, 240), _font(12, weight="black"), h=24, px=10)

    rx, rr_ = 346, W - 38
    rw = rr_ - rx
    f_n = _font(36, weight="black")
    _txt(d, rx, 86, _fit(_display(sp["name"], "TROBIMON", 18), f_n, rw - 130), f_n, TEXT, shadow=True)
    _chip(img, d, rr_, 92, f"NV. {wild_level}", GOLD, (*GOLD, 34), _font(16, weight="black"), h=34, px=15, outline=(*GOLD, 150), align="r")

    cx_ = rx
    cx_ += _chip(img, d, cx_, 138, rar["name"].upper(), INK, (*rar_col, 245), _font(12, weight="black"), h=26, px=12, icon="diamond") + 8
    cx_ += _chip(img, d, cx_, 138, el["name"].upper(), INK, (*el_col, 240), _font(12, weight="black"), h=26, px=12, icon="diamond") + 8
    _chip(img, d, cx_, 138, f"ETAPA {sp.get('stage', 1)}", MUTED, (*PANEL, 255), _font(12, weight="bold"), h=26, px=12, outline=(255, 255, 255, 30))

    # Tasa de captura
    pct = int(round(catch_chance * 100))
    cc = GREEN if catch_chance >= 0.5 else (255, 175, 50)
    _txt(d, rx, 182, "PROBABILIDAD BASE DE CAPTURA", _font(11, weight="bold"), MUTED)
    _txt(d, rr_, 178, f"{pct}%", _font(20, weight="black"), cc, align="r")
    _bar(img, (rx, 200, rr_, 216), catch_chance, _lighten(cc, 0.4), cc, ticks=True)

    # Estadísticas
    bw = (rw - 12) // 2
    for i, (lab, val, icon, col) in enumerate([("SALUD ESTIMADA", f"{hp} HP", "heart", GREEN), ("FUERZA ESTIMADA", f"{atk} ATQ", "sword", (255, 160, 70))]):
        bx = rx + i * (bw + 12)
        _panel(img, (bx, 232, bx + bw, 292), r=14, accent=col)
        _icon(img, icon, bx + 30, 262, 24, col)
        _txt(d, bx + 54, 244, lab, _font(10, weight="bold"), MUTED)
        _txt(d, bx + 54, 258, val, _font(22, weight="black"), TEXT)

    # Descripción + pasiva
    pas = sp.get("passive", {})
    _panel(img, (rx, 304, rr_, 368), r=14)
    f_s = _font(12)
    for li, line in enumerate(_wrap(sp["desc"], f_s, rw - 28, 2)):
        _txt(d, rx + 14, 313 + li * 15, line, f_s, (205, 212, 232))
    pas_line = f"PASIVA · {pas.get('name', 'Ninguna')}".upper()
    _icon(img, "diamond", rx + 20, 353, 11, GOLD)
    _txt(d, rx + 32, 353, _fit(pas_line, _font(12, weight="black"), rw - 50), _font(12, weight="black"), GOLD, valign="m")

    _txt(d, W // 2, H - 26, "Elige un orbe para intentar la captura", _font(11, weight="medium"), DIM, align="c", valign="m")

    fname = f"wild_{sp['id']}.jpg"
    return _to_discord_file(img, fname), f"attachment://{fname}"


# =====================================================================
# 5. TARJETA DE PERFIL · GAMER ID (/perfil)
# =====================================================================
def _rank_for(level: int) -> tuple[str, tuple[int, int, int]]:
    for lim, name, col in ((5, "NOVATO", (150, 160, 185)), (10, "AVENTURERO", (95, 215, 140)),
                           (20, "VETERANO", (90, 175, 255)), (35, "ÉLITE", (185, 120, 255))):
        if level < lim:
            return name, col
    return "LEYENDA", (255, 195, 70)


def _avatar_image(avatar_bytes: Optional[bytes], size: int) -> Optional[Image.Image]:
    if not avatar_bytes:
        return None
    try:
        im = Image.open(io.BytesIO(avatar_bytes)).convert("RGBA")
        return im.resize((size, size), Image.Resampling.LANCZOS)
    except Exception:
        return None


def render_profile_card(
    display_name: str,
    title_str: str,
    bio_str: str,
    level: int,
    xp: int,
    xp_need: int,
    coins: int,
    rank: int,
    streak: int,
    n_ach: int,
    total_ach: int,
    dex_count: int,
    total_dex: int,
    tower_floor: int,
    color_int: int,
    active_pet: Optional[dict],
    avatar_bytes: Optional[bytes] = None,
    orbs: int = 0,
) -> tuple[discord.File, str]:
    W, H = 1000, 440
    accent = _int_to_rgb(color_int)
    rank_name, rank_col = _rank_for(level)

    img = _canvas(W, H, [(150, 150, 380, 340, accent, 90), (860, 300, 330, 300, accent, 50)])
    d = ImageDraw.Draw(img, "RGBA")
    card = (10, 10, W - 10, H - 10)
    _frame(img, card, 28, accent, _mix(accent, (150, 110, 255), 0.5))

    # ------ Columna izquierda: identidad
    cx, cy, rad = 132, 118, 62
    _halo(img, (cx - rad, cy - rad, cx + rad, cy + rad), accent, blur=16, alpha=170, r=rad)
    _ell(img, (cx - rad - 8, cy - rad - 8, cx + rad + 8, cy + rad + 8), fill=_grad((2 * rad + 16, 2 * rad + 16), _lighten(accent, 0.35), accent, "d"))
    _ell(img, (cx - rad - 3, cy - rad - 3, cx + rad + 3, cy + rad + 3), fill=(18, 19, 26))
    av = _avatar_image(avatar_bytes, rad * 2)
    if av is not None:
        _ell(img, (cx - rad, cy - rad, cx + rad, cy + rad), fill=av)
    else:
        _ell(img, (cx - rad, cy - rad, cx + rad, cy + rad), fill=_grad((rad * 2, rad * 2), _darken(accent, 0.2), _darken(accent, 0.6), "d"))
        ini = (_clean(display_name)[:1] or "?").upper()
        _txt(d, cx, cy, ini, _font(60, weight="black"), TEXT, align="c", valign="m")
    # Insignia de nivel
    bx, by = cx + 46, cy + 46
    _ell(img, (bx - 25, by - 25, bx + 25, by + 25), fill=(18, 19, 26), outline=accent, width=3)
    _txt(d, bx, by - 6, "NV", _font(9, weight="bold"), MUTED, align="c", valign="m")
    _txt(d, bx, by + 6, str(level), _font(17 if level < 100 else 13, weight="black"), TEXT, align="c", valign="m")

    f_name = _font(28, weight="black")
    _txt(d, 40, 200, _fit(_display(display_name, "ENTRENADOR", 22), f_name, 262), f_name, TEXT, shadow=True)
    _chip(img, d, 40, 240, rank_name, INK, (*rank_col, 245), _font(11, weight="black"), h=24, px=12, icon="crown")
    _chip(img, d, 40, 270, _clean(title_str, 22) or "Sin título", accent, (*accent, 34), _font(11, weight="bold"), h=24, px=12, outline=(*accent, 120))

    # Medallas de prestigio
    _txt(d, 40, 308, "INSIGNIAS", _font(10, weight="black"), MUTED)
    medals = [
        ("book", dex_count >= max(1, total_dex // 2), "Coleccionista", (85, 235, 145)),
        ("tower", tower_floor >= 10, "Escalador", (205, 130, 255)),
        ("flame", streak >= 7, "Constante", (255, 130, 65)),
        ("trophy", rank <= 3, "Magnate", GOLD),
        ("medal", n_ach >= max(1, total_ach // 2), "Logrador", (95, 200, 255)),
    ]
    for i, (ic, on, _lab, mc) in enumerate(medals):
        mx = 40 + i * 54
        my = 326
        if on:
            _halo(img, (mx, my, mx + 44, my + 44), mc, blur=9, alpha=120, r=22)
            _ell(img, (mx, my, mx + 44, my + 44), fill=(*_darken(mc, 0.72), 255), outline=mc, width=2)
            _icon(img, ic, mx + 22, my + 22, 22, mc)
        else:
            _ell(img, (mx, my, mx + 44, my + 44), fill=(26, 28, 38), outline=(255, 255, 255, 26), width=1)
            _icon(img, ic, mx + 22, my + 22, 20, (70, 76, 98))
    _txt(d, 40, 384, f"{sum(1 for m in medals if m[1])}/5 desbloqueadas", _font(11), DIM)

    # ------ Zona central: XP + bio + stats
    gx0, gx1 = 322, 706
    _txt(d, gx0, 36, "KIZUNA // GAMER ID", _font(11, weight="black"), accent)
    _txt(d, gx1, 36, f"Riqueza #{rank}", _font(11, weight="bold"), MUTED, align="r")

    pct = max(0.0, min(1.0, xp / max(1, xp_need)))
    _txt(d, gx0, 58, f"NIVEL {level}", _font(20, weight="black"), TEXT)
    _txt(d, gx1, 62, f"{xp:,} / {xp_need:,} XP".replace(",", "."), _font(13, weight="bold"), (200, 207, 228), align="r")
    _bar(img, (gx0, 90, gx1, 110), pct, _lighten(accent, 0.45), accent, pattern=True)
    _txt(d, gx0 + 12, 100, f"{int(pct * 100)}%", _font(10, weight="black"), INK if pct > 0.08 else TEXT, valign="m")
    _txt(d, gx1, 122, f"{max(0, xp_need - xp):,} XP para el nivel {level + 1}".replace(",", "."), _font(10, weight="medium"), DIM, align="r")

    bio = _clean((bio_str or "").replace("*", ""), 120) or "Sin biografía personalizada · usa /personalizar bio"
    _rr(img, (gx0, 142, gx0 + 3, 178), 1, fill=accent)
    for li, line in enumerate(_wrap(bio, _font(13, weight="medium"), gx1 - gx0 - 16, 2)):
        _txt(d, gx0 + 14, 146 + li * 18, line, _font(13, weight="medium"), (190, 198, 220) if bio_str else DIM)

    tiles = [
        ("BALANCE", f"{coins:,}".replace(",", "."), f"Puesto #{rank}", "coin", GOLD),
        ("ORBES", f"{orbs:,}".replace(",", "."), "para capturar", "orb", (255, 95, 95)),
        ("TROBIMONS", f"{dex_count}/{total_dex}", f"{int(dex_count * 100 / max(1, total_dex))}% capturado", "paw", (85, 235, 145)),
        ("RACHA", f"{streak} días", "recompensa diaria", "flame", (255, 130, 65)),
        ("TORRE", f"Piso {tower_floor}", "mejor marca", "tower", (205, 130, 255)),
        ("LOGROS", f"{n_ach}/{total_ach}", f"{int(n_ach * 100 / max(1, total_ach))}% completado", "medal", (95, 200, 255)),
    ]
    tw_, th_, gap = 120, 92, 12
    for i, (lab, val, sub, ic, col) in enumerate(tiles):
        tx = gx0 + (i % 3) * (tw_ + gap)
        ty = 196 + (i // 3) * (th_ + gap)
        _panel(img, (tx, ty, tx + tw_, ty + th_), r=16, accent=col)
        _ell(img, (tx + 10, ty + 10, tx + 36, ty + 36), fill=(*_darken(col, 0.75), 255))
        _icon(img, ic, tx + 23, ty + 23, 15, col)
        _txt(d, tx + 44, ty + 23, lab, _font(10, weight="black"), MUTED, valign="m")
        f_v = _font(20, weight="black")
        _txt(d, tx + 12, ty + 44, _fit(val, f_v, tw_ - 20), f_v, TEXT)
        _txt(d, tx + 12, ty + 71, _fit(sub, _font(10), tw_ - 20), _font(10), DIM)

    # ------ Panel derecho: compañero
    px0, py0, px1, py1 = 726, 26, W - 28, H - 26
    _panel(img, (px0, py0, px1, py1), r=22, accent=accent, fill=(24, 26, 38, 242))
    _txt(d, px0 + 20, py0 + 18, "COMPAÑERO LÍDER", _font(11, weight="black"), accent)
    if active_pet and active_pet.get("species_id") in CREATURES:
        sp = CREATURES[active_pet["species_id"]]
        rar_col = _int_to_rgb(RARITIES[sp["rarity"]]["color"])
        stars = int(active_pet.get("stars") or 0)
        a_sz = 214
        ax = px0 + ((px1 - px0) - a_sz) // 2
        a_box = (ax, py0 + 44, ax + a_sz, py0 + 44 + a_sz)
        _halo(img, a_box, rar_col, blur=16, alpha=125, r=22)
        _art_tile(img, sp["id"], a_box, 22, border=_grad((a_sz, a_sz), _lighten(rar_col, 0.3), rar_col, "d"), border_w=3)
        _holo(img, a_box, 22, int(RARITY_HOLO.get(sp["rarity"], 8) * 1.5))
        pname = _display(active_pet.get("nickname") or sp["name"], "TROBIMON", 16)
        f_pn = _font(18, weight="black")
        mid = (px0 + px1) // 2
        _txt(d, mid, py0 + 276, _fit(pname, f_pn, px1 - px0 - 30), f_pn, TEXT, align="c")
        sw = MAX_STARS * 19 - 4
        _stars(img, mid - sw // 2, py0 + 302, stars, MAX_STARS, size=15, gap=4)
        x_ = px0 + 20
        x_ += _chip(img, d, x_, py0 + 330, f"NV. {active_pet['level']}", TEXT, (255, 255, 255, 28), _font(11, weight="black"), h=24, px=11) + 6
        _chip(img, d, px1 - 20, py0 + 330, f"{pet_power(active_pet)} CP", GOLD, (*GOLD, 32), _font(11, weight="black"), h=24, px=11, icon="bolt", outline=(*GOLD, 120), align="r")
    else:
        _icon(img, "paw", (px0 + px1) // 2, py0 + 150, 64, (60, 66, 88))
        _txt(d, (px0 + px1) // 2, py0 + 220, "SIN TROBIMON", _font(18, weight="black"), MUTED, align="c")
        _txt(d, (px0 + px1) // 2, py0 + 246, "Usa /cazar para empezar", _font(12), DIM, align="c")

    fname = "profile_card.jpg"
    return _to_discord_file(img, fname), f"attachment://{fname}"


# =====================================================================
# 6. TARJETA DE BIENVENIDA (nuevos miembros)
# =====================================================================
def render_welcome_card(member_name: str, member_count: int, inviter_name: Optional[str] = None) -> tuple[discord.File, str]:
    W, H = 960, 340
    accent = (255, 130, 30)
    violet = (140, 90, 255)

    img = _canvas(W, H, [(150, 140, 380, 320, accent, 100), (820, 100, 400, 300, violet, 75)])
    d = ImageDraw.Draw(img, "RGBA")
    card = (10, 10, W - 10, H - 10)
    _frame(img, card, 28, accent, violet)
    _holo(img, card, 28, 16)

    a_box = (40, 44, 270, 274)
    _halo(img, a_box, accent, blur=18, alpha=130, r=24)
    _art_tile(img, "tarongin", a_box, 24, border=_grad((230, 230), _lighten(accent, 0.3), GOLD, "d"), border_w=3)

    rx = 302
    _chip(img, d, rx, 42, "BIENVENIDO/A A KIZUNA", INK, (*accent, 245), _font(12, weight="black"), h=28, px=14, icon="star")
    f_n = _font(42, weight="black")
    _txt(d, rx, 82, _fit(_display(member_name, "NUEVO MIEMBRO", 24), f_n, W - rx - 40), f_n, TEXT, shadow=True)
    sub = f"Miembro #{member_count} de la comunidad"
    if inviter_name:
        sub += f"  ·  Invitado por {_clean(inviter_name, 18)}"
    _txt(d, rx, 140, _fit(sub, _font(15, weight="semibold"), W - rx - 40), _font(15, weight="semibold"), GOLD)

    steps = [
        ("1", "ROLES", "Elige juegos y zona", (90, 205, 255), "diamond"),
        ("2", "PRESÉNTATE", "Saluda a la comunidad", (110, 235, 150), "heart"),
        ("3", "/CAZAR", "Captura tu 1er Trobimon", (255, 165, 60), "paw"),
    ]
    sw_ = (W - rx - 40 - 24) // 3
    for i, (num, t, desc, col, ic) in enumerate(steps):
        sx = rx + i * (sw_ + 12)
        sy = 184
        _panel(img, (sx, sy, sx + sw_, sy + 92), r=16, accent=col)
        _ell(img, (sx + 14, sy + 14, sx + 42, sy + 42), fill=(*col, 240))
        _txt(d, sx + 28, sy + 28, num, _font(15, weight="black"), INK, align="c", valign="m")
        _icon(img, ic, sx + sw_ - 26, sy + 28, 18, col)
        _txt(d, sx + 14, sy + 52, t, _font(14, weight="black"), col)
        _txt(d, sx + 14, sy + 70, _fit(desc, _font(11), sw_ - 24), _font(11), (205, 212, 232))

    fname = "welcome_trobia.jpg"
    return _to_discord_file(img, fname), f"attachment://{fname}"


# =====================================================================
# 7. TARJETA DE PRESENTACIÓN DE USUARIO (/presentacion)
# =====================================================================
_MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]


def _txt_tracked(d, x, y, s, font, fill, tracking=2) -> int:
    """Texto en mayúsculas con espaciado entre letras (estilo etiqueta)."""
    x0 = x
    for ch in _clean(s):
        d.text((x, y), ch, font=font, fill=fill)
        x += _tw(ch, font) + tracking
    return x - x0


def _sparkle(img, x, y, size, col, alpha=200):
    _icon(img, "sparkle", x, y, size, (*col[:3], alpha))



def _bevel(img, x, y, w, h):
    """Relieve de un panel: brillo superior, filo de luz arriba y arista oscura abajo."""
    gh = max(8, int(h * 0.42))
    _rr(img, (x + 3, y + 3, x + w - 3, y + gh), 15, fill=_grad((w - 6, gh - 3), (255, 255, 255, 24), (255, 255, 255, 0), "v"))
    _line(img, (x + 18, y + 1), (x + w - 18, y + 1), (255, 255, 255, 70), 1)
    _line(img, (x + 18, y + h - 2), (x + w - 18, y + h - 2), (0, 0, 0, 120), 2)


# ---- Efecto 3D de la tarjeta de presentación ------------------------------------------
def _solve_linear(A, B):
    """Resuelve A·x = B por eliminación gaussiana (8x8, sin numpy)."""
    n = len(B)
    M = [row[:] + [B[i]] for i, row in enumerate(A)]
    for c in range(n):
        piv = max(range(c, n), key=lambda r: abs(M[r][c]))
        M[c], M[piv] = M[piv], M[c]
        for r in range(c + 1, n):
            f = M[r][c] / M[c][c]
            for k in range(c, n + 1):
                M[r][k] -= f * M[c][k]
    x = [0.0] * n
    for r in range(n - 1, -1, -1):
        x[r] = (M[r][n] - sum(M[r][k] * x[k] for k in range(r + 1, n))) / M[r][r]
    return x


def _persp_coeffs(src_quad, dst_quad):
    """Coeficientes para Image.transform(PERSPECTIVE): mapean píxeles de salida (dst) a la imagen origen (src)."""
    A, B = [], []
    for (X, Y), (x, y) in zip(dst_quad, src_quad):
        A.append([X, Y, 1, 0, 0, 0, -x * X, -x * Y])
        B.append(x)
        A.append([0, 0, 0, X, Y, 1, -y * X, -y * Y])
        B.append(y)
    return _solve_linear(A, B)


def _orbit(img, cx, cy, rx, ry, angle, col, alpha, width=2, sat_t=None, sat_r=7):
    """Órbita elíptica inclinada, con un satélite sombreado opcional (sat_t = posición 0..1 en la órbita)."""
    pad = 14
    w, h = int(2 * rx) + 2 * pad, int(2 * rx) + 2 * pad
    lay = Image.new("RGBA", (w * 2, h * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    c = (w, h)
    d.ellipse((c[0] - rx * 2, c[1] - ry * 2, c[0] + rx * 2, c[1] + ry * 2), outline=(*col, alpha), width=width * 2)
    sat = None
    if sat_t is not None:
        a = sat_t * 2 * math.pi
        sx, sy = c[0] + math.cos(a) * rx * 2, c[1] + math.sin(a) * ry * 2
        sat = (sx, sy)
        r2 = sat_r * 2
        d.ellipse((sx - r2, sy - r2, sx + r2, sy + r2), fill=(*_lighten(col, 0.25), 255))
        d.ellipse((sx - r2 * 0.55, sy - r2 * 0.6, sx - r2 * 0.05, sy - r2 * 0.1), fill=(255, 255, 255, 230))
    lay = lay.rotate(angle, resample=Image.Resampling.BICUBIC, center=c)
    lay = lay.resize((w, h), Image.Resampling.LANCZOS)
    if sat is not None:
        halo = Image.new("RGBA", lay.size, (0, 0, 0, 0))
        a = math.radians(-angle)
        # posición del satélite tras rotar (centro de la capa = (w/2, h/2) en escala 1x)
        ux, uy = (sat[0] - c[0]) / 2, (sat[1] - c[1]) / 2
        px_, py_ = w / 2 + ux * math.cos(a) - uy * math.sin(a), h / 2 + ux * math.sin(a) + uy * math.cos(a)
        ImageDraw.Draw(halo).ellipse((px_ - sat_r * 2, py_ - sat_r * 2, px_ + sat_r * 2, py_ + sat_r * 2), fill=(*col, 150))
        lay.alpha_composite(halo.filter(ImageFilter.GaussianBlur(sat_r)))
    img.alpha_composite(lay, (int(cx - w / 2), int(cy - h / 2)))


def _glass_sphere(img, cx, cy, rad):
    """Da volumen de esfera de cristal a un avatar circular: sombra en el borde, reflejo y brillo."""
    size = rad * 2
    ss = 3
    lay = Image.new("RGBA", (size * ss, size * ss), (0, 0, 0, 0))
    rim = Image.radial_gradient("L").resize((size * ss, size * ss)).point(lambda v: int(max(0, v - 130) * 1.6))
    shade = Image.new("RGBA", lay.size, (0, 0, 10, 0))
    shade.putalpha(rim)
    lay.alpha_composite(shade)
    d = ImageDraw.Draw(lay)
    hl = Image.new("RGBA", lay.size, (0, 0, 0, 0))
    ImageDraw.Draw(hl).ellipse((size * ss * 0.16, size * ss * 0.08, size * ss * 0.74, size * ss * 0.46), fill=(255, 255, 255, 70))
    lay.alpha_composite(hl.filter(ImageFilter.GaussianBlur(size * ss * 0.03)))
    d.arc((size * ss * 0.06, size * ss * 0.06, size * ss * 0.94, size * ss * 0.94), 200, 275, fill=(255, 255, 255, 140), width=max(2, size * ss // 40))
    lay = lay.resize((size, size), Image.Resampling.LANCZOS)
    mask = Image.new("L", (size * ss, size * ss), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, size * ss - 1, size * ss - 1), fill=255)
    lay.putalpha(ImageChops.multiply(lay.getchannel("A"), mask.resize((size, size), Image.Resampling.LANCZOS)))
    img.alpha_composite(lay, (cx - rad, cy - rad))


def _to_3d(flat: Image.Image, accent) -> Image.Image:
    """Convierte la tarjeta plana en una losa con grosor, inclinada con perspectiva, con brillo y reflejo."""
    W0, H0 = flat.size
    m = 10                                                  # margen del marco dentro del lienzo plano
    card = flat.crop((m, m, W0 - m, H0 - m)).convert("RGBA")
    cw, ch = card.size
    radius = 30
    mask = _clip_rr(card.size, (0, 0, cw, ch), radius)

    # brillo diagonal (reflejo de luz sobre el cristal)
    gloss = Image.new("RGBA", card.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(gloss)
    gd.polygon([(cw * 0.58, 0), (cw * 0.80, 0), (cw * 0.42, ch), (cw * 0.20, ch)], fill=(255, 255, 255, 14))
    gd.polygon([(cw * 0.83, 0), (cw * 0.87, 0), (cw * 0.49, ch), (cw * 0.45, ch)], fill=(255, 255, 255, 22))
    gloss = gloss.filter(ImageFilter.GaussianBlur(5))
    card.alpha_composite(gloss)
    ImageDraw.Draw(card).line((radius + 6, 1, cw - radius - 6, 1), fill=(255, 255, 255, 120), width=2)   # reborde de luz
    card.putalpha(mask)

    # grosor: copias oscuras desplazadas detrás de la tarjeta
    T = 16
    sw, sh = cw + T, ch + T
    slab = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    for k in range(T, 0, -1):
        t = k / T
        col = _mix(_darken(accent, 0.55), (6, 8, 14), t)
        edge = Image.new("RGBA", (cw, ch), col + (255,))
        edge.putalpha(mask)
        slab.alpha_composite(edge, (k, k))
    slab.alpha_composite(card, (0, 0))

    # escena
    mx, top, gap = 52, 34, 8
    refl_h = int(ch * 0.20)
    CW, CH = sw + 2 * mx, top + sh + gap + refl_h + 16
    bg = _grad((CW, CH), (8, 10, 18), (15, 18, 30), "v")
    glow = Image.new("RGBA", (CW // 2, CH // 2), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse((CW * 0.06 // 2, CH * 0.22 // 2, CW * 0.94 // 2, CH * 0.92 // 2), fill=(*accent, 95))
    bg.alpha_composite(glow.filter(ImageFilter.GaussianBlur(60)).resize((CW, CH), Image.Resampling.BILINEAR))
    # luces desenfocadas (bokeh) detrás de la tarjeta
    rnd = random.Random(7)
    bok = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    bd = ImageDraw.Draw(bok)
    for _ in range(16):
        bxp, byp, br = rnd.randint(0, CW), rnd.randint(0, int(CH * 0.8)), rnd.randint(10, 34)
        bcol = rnd.choice((accent, _hue(accent, 60), _hue(accent, -60), (255, 255, 255)))
        bd.ellipse((bxp - br, byp - br, bxp + br, byp + br), fill=(*bcol, rnd.randint(22, 52)))
    bg.alpha_composite(bok.filter(ImageFilter.GaussianBlur(5)))
    horizon = top + sh + gap + 6
    grid = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    gdr = ImageDraw.Draw(grid)
    for i in range(-12, 13):                                   # suelo con rejilla en perspectiva
        gdr.line((CW / 2 + i * 38, horizon, CW / 2 + i * 120, CH), fill=(*accent, 90), width=1)
    for j in range(1, 8):
        yy = horizon + (CH - horizon) * (j / 7) ** 1.7
        gdr.line((0, yy, CW, yy), fill=(*accent, 80), width=1)
    gfade = Image.new("L", (CW, CH), 0)
    gfd = ImageDraw.Draw(gfade)
    for yy in range(int(horizon), CH):
        gfd.line((0, yy, CW, yy), fill=int(150 * max(0.0, 1 - (yy - horizon) / max(1, CH - horizon)) ** 0.9))
    grid.putalpha(ImageChops.multiply(grid.getchannel("A"), gfade))
    bg.alpha_composite(grid)

    # perspectiva: el lado derecho se aleja un poco
    far = 0.965
    dst = [(mx, top), (mx + sw * far, top + sh * 0.03), (mx + sw * far, top + sh * 0.97), (mx, top + sh)]
    quad_src = [(0, 0), (sw, 0), (sw, sh), (0, sh)]
    coeffs = _persp_coeffs(quad_src, dst)

    # sombra proyectada
    shadow = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).ellipse((mx + sw * 0.05, top + sh * 0.93, mx + sw * 0.95, top + sh * 1.07 + 10), fill=(*accent, 130))
    bg.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(26)))

    # reflejo en el suelo
    flipped = slab.transpose(Image.Transpose.FLIP_TOP_BOTTOM).crop((0, 0, sw, int(refl_h / 0.95)))
    rq_src = [(0, 0), (sw, 0), (sw, flipped.height), (0, flipped.height)]
    rdst = [(mx, top + sh + gap), (mx + sw * far, top + sh * 0.97 + gap), (mx + sw * far, top + sh * 0.97 + gap + refl_h * 0.97),
            (mx, top + sh + gap + refl_h)]
    refl = flipped.transform((CW, CH), Image.Transform.PERSPECTIVE, _persp_coeffs(rq_src, rdst), Image.Resampling.BICUBIC)
    fade_l = Image.new("L", (CW, CH), 0)
    fd = ImageDraw.Draw(fade_l)
    y0 = int(top + sh + gap)
    for yy in range(y0, min(CH, y0 + refl_h + 4)):
        fd.line((0, yy, CW, yy), fill=int(80 * max(0.0, 1 - (yy - y0) / max(1, refl_h)) ** 1.6))
    refl.putalpha(ImageChops.multiply(refl.getchannel("A"), fade_l))
    bg.alpha_composite(refl.filter(ImageFilter.GaussianBlur(1.4)))

    # la losa
    body = slab.transform((CW, CH), Image.Transform.PERSPECTIVE, coeffs, Image.Resampling.BICUBIC)
    bg.alpha_composite(body)
    return bg.convert("RGB")


def _hue(c, deg, s_min=0.5, v_min=0.92):
    """Gira el tono de un color (paleta de acentos vecinos, siempre vivos)."""
    h, sat, v = colorsys.rgb_to_hsv(*(x / 255 for x in c[:3]))
    r, g, b = colorsys.hsv_to_rgb((h + deg / 360.0) % 1.0, max(sat, s_min), max(v, v_min))
    return int(r * 255), int(g * 255), int(b * 255)


def _grad_text(img, x, y, text, font, c0, c1):
    """Texto con degradado vertical (c0 arriba -> c1 abajo) y sombra."""
    w, h = int(_tw(text, font)) + 8, int(_lh(font)) + 8
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).text((4, 2), text, font=font, fill=255)
    sh = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((6, 5), text, font=font, fill=(0, 0, 0, 170))
    img.alpha_composite(sh, (int(x) - 4, int(y) - 2))
    img.paste(_grad((w, h), c0, c1, "v"), (int(x) - 4, int(y) - 2), m)


def render_intro_card(
    display_name: str,
    guild_name: str,
    member_since: Optional[str],
    fields: list,
    accent: tuple = (150, 110, 255),
    avatar_bytes: Optional[bytes] = None,
    quote: str = "",
    about: str = "",
    fx3d: bool = True,
    level: Optional[int] = None,
    companion: Optional[dict] = None,
) -> tuple[discord.File, str]:
    """Tarjeta de presentación. `fields` = [(icono, ETIQUETA, valor), ...]; se omiten los vacíos.

    `level` (int) y `companion` ({species_id, name, level, stars}) son opcionales y salen en la cabecera.
    """
    W = 900
    pad, gap = 40, 16
    tile_w = (W - 2 * pad - gap) // 2
    f_lab, f_val, f_q = _font(11, weight="black"), _font(18, weight="bold"), _font(17, weight="medium")
    pal = [accent, _hue(accent, 38), _hue(accent, 76), _hue(accent, -38), _hue(accent, -76), _hue(accent, 150)]

    tiles = []
    for icon, label, value in fields:
        value = _clean(value, 140)
        if value:
            lines = _wrap(value, f_val, tile_w - 36, 3)
            tiles.append((icon, label, lines))
    quote = _clean(quote, 160)
    q_lines = _wrap(quote, f_q, W - 2 * pad - 64, 3) if quote else []

    def tile_h(lines):
        return 40 + len(lines) * 24 + 12

    rows = [tiles[i:i + 2] for i in range(0, len(tiles), 2)]
    rows_h = [max(tile_h(t[2]) for t in row) for row in rows]
    head_h = 214
    body_h = sum(rows_h) + gap * max(0, len(rows_h) - 1)
    quote_h = (44 + len(q_lines) * 24) if q_lines else 0
    about = _clean(about, 400)
    a_lines = _wrap(about, f_q, W - 2 * pad - 40, 6) if about else []
    about_h = (44 + len(a_lines) * 24) if a_lines else 0
    H = head_h + body_h + (gap + quote_h if quote_h else 0) + (gap + about_h if about_h else 0) + 64

    acc2 = _hue(accent, 70)
    img = _canvas(W, H, [(150, 120, 440, 330, accent, 115), (W - 90, 160, 420, 300, acc2, 80), (W // 2, H - 60, 620, 300, _hue(accent, -60), 60)], dots=False)
    d = ImageDraw.Draw(img, "RGBA")
    _frame(img, (10, 10, W - 10, H - 10), 30, accent, acc2, fill=(16, 17, 27, 232), width=2)
    _holo(img, (10, 10, W - 10, H - 10), 30, 12)
    for (bx, by, dx_, dy_) in ((24, 24, 1, 1), (W - 24, 24, -1, 1), (24, H - 24, 1, -1), (W - 24, H - 24, -1, -1)):
        _line(img, (bx, by), (bx + dx_ * 22, by), (*accent, 150), 2)
        _line(img, (bx, by), (bx, by + dy_ * 22), (*accent, 150), 2)

    # ---- banner de la cabecera
    bx0, by0, bx1, by1 = 26, 26, W - 26, head_h - 14
    _halo(img, (bx0 + 6, by0 + 10, bx1 - 6, by1 + 8), accent, blur=16, alpha=70, r=26)
    _rr(img, (bx0, by0, bx1, by1), 26, fill=_grad((bx1 - bx0, by1 - by0), (*_mix(accent, (10, 12, 22), 0.55), 255), (*_mix(acc2, (10, 12, 22), 0.82), 255), "d"))
    stripes = Image.new("RGBA", (bx1 - bx0, by1 - by0), (0, 0, 0, 0))
    sd = ImageDraw.Draw(stripes)
    for sx in range(-(by1 - by0), bx1 - bx0, 26):
        sd.polygon([(sx, by1 - by0), (sx + 8, by1 - by0), (sx + 8 + (by1 - by0), 0), (sx + (by1 - by0), 0)], fill=(255, 255, 255, 9))
    stripes.putalpha(ImageChops.multiply(stripes.getchannel("A"), _clip_rr(stripes.size, (0, 0, bx1 - bx0, by1 - by0), 26)))
    img.alpha_composite(stripes, (bx0, by0))
    _rr(img, (bx0, by0, bx1, by1), 26, outline=(*_lighten(accent, 0.3), 120), width=1)
    _rr(img, (bx0 + 3, by0 + 3, bx1 - 3, by0 + 40), 23, fill=_grad((bx1 - bx0 - 6, 37), (255, 255, 255, 26), (255, 255, 255, 0), "v"))

    # ---- avatar: esfera de cristal con órbitas
    cx, cy, rad = 118, 112, 56
    for rx_, ry_, ang, a, st in ((rad + 26, 22, -22, 120, 0.22), (rad + 50, 34, 14, 64, None), (rad + 74, 28, -58, 36, None)):
        _orbit(img, cx, cy, rx_, ry_, ang, accent, a, sat_t=st)
    _halo(img, (cx - rad, cy - rad, cx + rad, cy + rad), accent, blur=18, alpha=200, r=rad)
    _ell(img, (cx - rad - 7, cy - rad - 7, cx + rad + 7, cy + rad + 7), fill=_grad((2 * rad + 14, 2 * rad + 14), _lighten(accent, 0.5), acc2, "d"))
    _ell(img, (cx - rad - 3, cy - rad - 3, cx + rad + 3, cy + rad + 3), fill=(16, 17, 27))
    av = _avatar_image(avatar_bytes, rad * 2)
    if av is not None:
        _ell(img, (cx - rad, cy - rad, cx + rad, cy + rad), fill=av)
    else:
        _ell(img, (cx - rad, cy - rad, cx + rad, cy + rad), fill=_grad((rad * 2, rad * 2), _darken(accent, 0.2), _darken(accent, 0.65), "d"))
        _txt(d, cx, cy, (_clean(display_name)[:1] or "?").upper(), _font(52, weight="black"), TEXT, align="c", valign="m")
    _glass_sphere(img, cx, cy, rad)
    for sx, sy, sz in ((cx + 84, cy - 80, 14), (cx - 96, cy + 64, 10), (W - 70, 46, 14), (W - 330, 150, 9), (cx + 200, 40, 9)):
        _sparkle(img, sx, sy, sz, _lighten(accent, 0.55))

    # ---- compañero (Trobimon activo)
    name_w = W - 214 - 36
    if companion and companion.get("species_id") in CREATURES:
        sp = CREATURES[companion["species_id"]]
        el_col = ELEMENT_COLORS.get(sp["element"], accent)
        rar_col = _int_to_rgb(RARITIES[sp["rarity"]]["color"])
        ts = 112
        tx0, ty0 = bx1 - 18 - ts, by0 + 14
        _halo(img, (tx0, ty0, tx0 + ts, ty0 + ts), el_col, blur=14, alpha=150, r=20)
        _art_tile(img, sp["id"], (tx0, ty0, tx0 + ts, ty0 + ts), 20, border=_grad((ts, ts), _lighten(rar_col, 0.3), el_col, "d"), border_w=3)
        _holo(img, (tx0, ty0, tx0 + ts, ty0 + ts), 20, 22)
        label = _fit(f"{_clean(companion.get('name') or sp['name'], 16)} · NV {companion.get('level', 1)}", _font(11, weight="bold"), ts + 24)
        _txt(d, tx0 + ts // 2, ty0 + ts + 16, label, _font(11, weight="bold"), (225, 232, 248), align="c", valign="m")
        _chip(img, d, tx0 + 8, ty0 + 8, "COMPAÑERO", INK, (*_lighten(el_col, 0.2), 235), _font(9, weight="black"), h=18, px=8)
        name_w = tx0 - 214 - 22

    # ---- nombre
    tx = 214
    guild = _clean(guild_name, 40).upper() or "LA COMUNIDAD"
    _txt_tracked(d, tx, 50, f"SE PRESENTA EN {guild}"[:52], _font(12, weight="black"), (*_lighten(accent, 0.3), 255), tracking=2)
    name = _clean(display_name, 40) or "Nuevo miembro"
    for size in (48, 44, 40, 36, 32, 28):
        fn = _font(size, weight="black")
        if _tw(name, fn) <= name_w:
            break
    name = _fit(name, fn, name_w)
    _grad_text(img, tx, 70, name, fn, (255, 255, 255), _lighten(accent, 0.55))
    _line(img, (tx, 134), (tx + min(int(_tw(name, fn)), name_w), 134), (*accent, 200), 2)
    cxp = tx
    if level is not None:
        cxp += _chip(img, d, cxp, 148, f"NIVEL {int(level)}", INK, (*_lighten(accent, 0.15), 245), _font(11, weight="black"), h=26, px=12, icon="star") + 8
    if member_since:
        _chip(img, d, cxp, 148, f"MIEMBRO DESDE {member_since.upper()}", (205, 214, 232), (255, 255, 255, 20), _font(11, weight="bold"), h=26, px=12,
              icon="user", outline=(255, 255, 255, 40))

    # ---- casillas (cada una con su tono)
    y = head_h
    n = 0
    for row, rh in zip(rows, rows_h):
        for ci, (icon, label, lines) in enumerate(row):
            col = pal[n % len(pal)]
            n += 1
            x = pad + ci * (tile_w + gap)
            tw_ = (W - 2 * pad) if len(row) == 1 else tile_w
            _halo(img, (x + 4, y + 9, x + tw_ - 4, y + rh + 9), (0, 0, 0), blur=9, alpha=175, r=18)
            _rr(img, (x, y, x + tw_, y + rh), 18, fill=(*PANEL_HI, 238), outline=(*col, 78), width=1)
            _rr(img, (x, y, x + tw_, y + rh), 18, fill=_grad((tw_, rh), (*col, 34), (*col, 0), "d"))
            _bevel(img, x, y, tw_, rh)
            _rr(img, (x, y + 16, x + 4, y + rh - 16), 2, fill=col)
            _rr(img, (x + 14, y + 11, x + 46, y + 43), 11, fill=_grad((32, 32), _darken(col, 0.45), _darken(col, 0.72), "d"), outline=(*col, 170), width=1)
            _icon(img, icon, x + 30, y + 27, 17, _lighten(col, 0.3))
            _txt_tracked(d, x + 58, y + 14, label, f_lab, (*_lighten(col, 0.3), 255), tracking=1)
            for li, line in enumerate(lines):
                _txt(d, x + 58, y + 33 + li * 24, line, f_val, TEXT)
        y += rh + gap

    def text_panel(y0, h0, title, text_lines, col, quote_mark=False):
        _halo(img, (pad + 4, y0 + 8, W - pad - 4, y0 + h0 + 8), (0, 0, 0), blur=9, alpha=165, r=18)
        _rr(img, (pad, y0, W - pad, y0 + h0), 18, fill=(*PANEL, 238), outline=(*col, 70), width=1)
        _rr(img, (pad, y0, W - pad, y0 + h0), 18, fill=_grad((W - 2 * pad, h0), (*col, 26), (*col, 0), "h"))
        _bevel(img, pad, y0, W - 2 * pad, h0)
        _rr(img, (pad + 14, y0 + 14, pad + 18, y0 + h0 - 14), 2, fill=col)
        if quote_mark:
            qm = Image.new("RGBA", (120, 120), (0, 0, 0, 0))
            ImageDraw.Draw(qm).text((60, 66), "”", font=_font(96, weight="black"), fill=(*_lighten(col, 0.2), 44), anchor="mm")
            img.alpha_composite(qm, (W - pad - 104, int(y0 + h0 / 2 - 56)))
        _txt_tracked(d, pad + 32, y0 + 12, title, f_lab, (*_lighten(col, 0.3), 255), tracking=1)
        for li, line in enumerate(text_lines):
            _txt(d, pad + 32, y0 + 34 + li * 24, line, f_q, (218, 224, 240))

    if q_lines:
        text_panel(y, quote_h, "MI FRASE", q_lines, pal[1], quote_mark=True)
        y += quote_h + gap
    if a_lines:
        text_panel(y, about_h, "ALGO QUE QUIERO CONTAR", a_lines, pal[2])

    _txt(d, W // 2, H - 30, "KIZUNA // crea la tuya con /presentacion", _font(11, weight="medium"), DIM, align="c", valign="m")

    if fx3d:
        img = _to_3d(img, accent)
    fname = "intro_card.jpg"
    return _to_discord_file(img, fname), f"attachment://{fname}"


# =====================================================================
# 8. TARJETA DE MISIONES (/misiones)
# =====================================================================
def _quest_section(img, d, y, title, quests, bonus_text, bonus_icon, accent, W, pad):
    """Dibuja una sección (cabecera + filas). Devuelve la y siguiente."""
    f_head = _font(13, weight="black")
    _txt_tracked(d, pad + 6, y + 12, title, f_head, (*_lighten(accent, 0.3), 255), tracking=3)
    _chip(img, d, W - pad, y + 2, bonus_text, GOLD, (*GOLD, 26), _font(11, weight="bold"), h=26, px=10,
          icon=bonus_icon, outline=(*GOLD, 90), align="r")
    y += 40
    row_h, gap = 72, 10
    for q in quests:
        done = q["progress"] >= q["goal"]
        claimed = q.get("claimed", False)
        col = GREEN if (done or claimed) else accent
        x0, x1 = pad, W - pad
        _panel(img, (x0, y, x1, y + row_h), r=18, accent=col)
        if done:
            _rr(img, (x0, y, x1, y + row_h), 18, fill=_grad((x1 - x0, row_h), (*GREEN, 30), (*GREEN, 0), "h"))
        # icono
        cx, cy = x0 + 42, y + row_h // 2
        _ell(img, (cx - 24, cy - 24, cx + 24, cy + 24), fill=(*INK, 255), outline=(*col, 180), width=2)
        _icon(img, q["icon"], cx, cy, 24, col)
        # texto + barra
        tx = x0 + 82
        _txt(d, tx, y + 12, _fit(q["text"], _font(18, weight="bold"), 470), _font(18, weight="bold"), TEXT)
        ratio = min(1.0, q["progress"] / q["goal"]) if q["goal"] else 0
        bw = 330
        _bar(img, (tx, y + 46, tx + bw, y + 58), ratio,
             _lighten(col, 0.35), col, ticks=False, glow=done)
        shown = min(q["progress"], q["goal"])
        _txt(d, tx + bw + 14, y + 52, f"{shown}/{q['goal']}", _font(14, weight="bold"),
             GREEN if done else MUTED, valign="m")
        # recompensa / estado
        ry = y + (row_h - 30) // 2
        if claimed:
            _chip(img, d, x1 - 18, ry, "COBRADA", GREEN, (*GREEN, 28), _font(12, weight="black"), h=30, px=14,
                  icon="star", outline=(*GREEN, 120), align="r")
        elif done:
            _chip(img, d, x1 - 18, ry, f"+{q['reward']}  ¡LISTA!", INK, (*GOLD, 255), _font(13, weight="black"),
                  h=30, px=14, align="r")
        else:
            _chip(img, d, x1 - 18, ry, f"+{q['reward']}", (230, 236, 250), (*PANEL, 255), _font(14, weight="bold"),
                  h=30, px=14, icon="coin", outline=(255, 255, 255, 40), align="r")
        y += row_h + gap
    return y


def render_quests_card(display_name: str, daily: list, weekly: list, daily_bonus: int, weekly_bonus: int,
                       accent: tuple = (255, 150, 40)) -> tuple[discord.File, str]:
    """`daily`/`weekly` = [{icon, text, goal, progress, reward, claimed}, ...]."""
    W, pad = 900, 36
    section_h = 40 + len(daily) * 82
    section2_h = 40 + len(weekly) * 82
    head_h = 118
    H = head_h + section_h + 18 + section2_h + 56

    acc2 = _mix(accent, (130, 90, 255), 0.55)
    img = _canvas(W, H, [(120, 90, 420, 300, accent, 95), (W - 80, H - 100, 460, 340, acc2, 70)], dots=False)
    d = ImageDraw.Draw(img, "RGBA")
    _frame(img, (10, 10, W - 10, H - 10), 30, accent, acc2, fill=(18, 19, 29, 238), width=2)
    _holo(img, (10, 10, W - 10, H - 10), 30, 10)

    # cabecera
    _halo(img, (pad + 4, 30, pad + 64, 90), accent, blur=16, alpha=150, r=30)
    _ell(img, (pad + 4, 30, pad + 64, 90), fill=_grad((60, 60), _lighten(accent, 0.4), accent, "d"))
    _icon(img, "medal", pad + 34, 60, 34, INK)
    _txt_tracked(d, pad + 86, 36, "MISIONES", _font(13, weight="black"), (*_lighten(accent, 0.3), 255), tracking=4)
    name = _fit(_clean(display_name, 30) or "ENTRENADOR", _font(34, weight="black"), W - pad * 2 - 100)
    _txt(d, pad + 86, 54, name, _font(34, weight="black"), TEXT, shadow=True)
    for sx, sy, sz in ((W - 90, 44, 16), (W - 150, 84, 10), (W - 60, 90, 9)):
        _sparkle(img, sx, sy, sz, _lighten(accent, 0.5))

    y = head_h - 10
    y = _quest_section(img, d, y, "DIARIAS", daily, f"BONUS +{daily_bonus}", "coin", accent, W, pad)
    y += 8
    y = _quest_section(img, d, y, "SEMANALES", weekly, f"BONUS +{weekly_bonus} Y CAJA", "diamond", acc2, W, pad)

    _txt(d, W // 2, H - 30, "Las diarias se reinician a medianoche  ·  las semanales el lunes",
         _font(11, weight="medium"), DIM, align="c", valign="m")

    fname = "misiones.jpg"
    return _to_discord_file(img, fname), f"attachment://{fname}"


# =====================================================================
# 9. BANNER DE INTERCAMBIO (/intercambio)
# =====================================================================
def _trade_side(img, d, x0, x1, name, col, side, caption):
    """Un lado del intercambio: nombre, retrato de la mascota (o monedas) y detalles."""
    w = x1 - x0
    cx = (x0 + x1) // 2
    f_cap = _font(11, weight="black")
    cap_w = sum(_tw(ch, f_cap) + 2 for ch in caption) - 2
    _txt_tracked(d, cx - cap_w // 2, 24, caption, f_cap, (*_lighten(col, 0.3), 255), tracking=2)
    _txt(d, cx, 54, _fit(_clean(name, 22) or "ENTRENADOR", _font(24, weight="black"), w - 30),
         _font(24, weight="black"), TEXT, align="c", valign="m")
    box = (cx - 105, 84, cx + 105, 294)
    pet, coins = side.get("pet"), int(side.get("coins") or 0)
    if pet:
        sp = CREATURES[pet["species_id"]]
        el_col = ELEMENT_COLORS.get(sp["element"], col)
        _halo(img, box, el_col, blur=16, alpha=120, r=24)
        _art_tile(img, sp["id"], box, 24, border=_grad((210, 210), _lighten(el_col, 0.3), el_col, "d"), border_w=3)
        _holo(img, box, 24, RARITY_HOLO.get(sp["rarity"], 8))
        _chip(img, d, box[0] + 10, box[1] + 10, f"NV {pet.get('level', 1)}", INK, (*el_col, 240),
              _font(12, weight="black"), h=24, px=10)
        _txt(d, cx, 312, _fit(_clean(pet.get("nickname") or sp["name"], 22), _font(20, weight="black"), w - 20),
             _font(20, weight="black"), TEXT, align="c", valign="m")
        stars = int(pet.get("stars") or 0)
        sw = MAX_STARS * 19 - 5
        _stars(img, cx - sw // 2, 330, stars, MAX_STARS, size=14, gap=5)
    else:
        _rr(img, box, 24, fill=(*PANEL, 235), outline=(*(GOLD if coins else DIM), 90), width=2)
        if coins:
            _halo(img, (cx - 50, 150, cx + 50, 230), GOLD, blur=18, alpha=110, r=40)
            _icon(img, "coin", cx, 175, 74, GOLD)
            _txt(d, cx, 250, f"{coins:,}".replace(",", "."), _font(30, weight="black"), GOLD, align="c", valign="m")
        else:
            _txt(d, cx, 189, "NADA", _font(26, weight="black"), DIM, align="c", valign="m")
            _txt(d, cx, 220, "(un regalo)", _font(14, weight="medium"), DIM, align="c", valign="m")
    if pet and coins:
        label = f"+ {coins:,} MONEDAS".replace(",", ".")
        f = _font(13, weight="black")
        _chip(img, d, cx - (_tw(label, f) + 28) // 2, 356, label, INK, (*GOLD, 255), f, h=28, px=14)


def render_trade_banner(a_name: str, b_name: str, a_side: dict, b_side: dict) -> tuple[discord.File, str]:
    """`a_side`/`b_side` = {"pet": pet|None, "coins": int}: lo que da cada persona."""
    W, H = 1000, 410
    ca, cb = (255, 150, 40), (140, 100, 255)
    img = _canvas(W, H, [(170, 150, 420, 320, ca, 90), (830, 260, 420, 320, cb, 90)], dots=False)
    d = ImageDraw.Draw(img, "RGBA")
    _frame(img, (10, 10, W - 10, H - 10), 30, ca, cb, fill=(18, 19, 29, 238), width=2)
    _holo(img, (10, 10, W - 10, H - 10), 30, 10)
    _trade_side(img, d, 30, 440, a_name, ca, a_side, "OFRECE")
    _trade_side(img, d, 560, 970, b_name, cb, b_side, "DA A CAMBIO")
    # flechas de intercambio
    mx, my = W // 2, 190
    _halo(img, (mx - 40, my - 40, mx + 40, my + 40), GOLD, blur=18, alpha=90, r=40)
    _ell(img, (mx - 40, my - 40, mx + 40, my + 40), fill=(*INK, 255), outline=(*GOLD, 200), width=2)
    _poly(img, [(mx - 22, my - 12), (mx + 6, my - 12), (mx + 6, my - 22), (mx + 24, my - 6), (mx + 6, my + 8),
                (mx + 6, my - 2), (mx - 22, my - 2)], fill=GOLD)
    _poly(img, [(mx + 22, my + 12), (mx - 6, my + 12), (mx - 6, my + 22), (mx - 24, my + 6), (mx - 6, my - 8),
                (mx - 6, my + 2), (mx + 22, my + 2)], fill=_lighten(GOLD, 0.2))
    fname = "intercambio.jpg"
    return _to_discord_file(img, fname), f"attachment://{fname}"


# =====================================================================
# 10. TARJETAS DE EVENTO Y ANUNCIO
# =====================================================================
_DIAS = ["LUNES", "MARTES", "MIÉRCOLES", "JUEVES", "VIERNES", "SÁBADO", "DOMINGO"]
_MESES_UP = ["ENE", "FEB", "MAR", "ABR", "MAY", "JUN", "JUL", "AGO", "SEP", "OCT", "NOV", "DIC"]

ANNOUNCE_KINDS = {
    "anuncio":       ("ANUNCIO", "megaphone", (255, 150, 40)),
    "evento":        ("EVENTO", "sparkle", (150, 110, 255)),
    "sorteo":        ("SORTEO", "gift", (255, 205, 80)),
    "mantenimiento": ("MANTENIMIENTO", "gear", (90, 215, 255)),
    "importante":    ("IMPORTANTE", "warn", (255, 90, 100)),
    "actualizacion": ("ACTUALIZACIÓN", "bolt", (0, 200, 255)),
    "tiktok":        ("TIKTOK", "note", (255, 60, 120)),
}


def render_event_card(title: str, when, description: str = "", place: str = "", host_name: str = "",
                      accent: tuple = (150, 110, 255)) -> tuple[discord.File, str]:
    """`when` = datetime con zona horaria (hora local del evento)."""
    W = 960
    f_t, f_d = _font(40, weight="black"), _font(17, weight="medium")
    tx = 300
    t_lines = _wrap(_clean(title, 80) or "Evento", f_t, W - tx - 50, 2)
    d_lines = _wrap(_clean(description, 220), f_d, W - tx - 50, 3) if description else []
    body_h = 34 + len(t_lines) * 48 + (len(d_lines) * 24 + 10 if d_lines else 0)
    H = max(360, 56 + body_h + 96)
    acc2 = _mix(accent, (255, 150, 60), 0.5)

    img = _canvas(W, H, [(150, 120, 420, 320, accent, 100), (W - 80, H - 60, 460, 320, acc2, 70)], dots=False)
    d = ImageDraw.Draw(img, "RGBA")
    _frame(img, (10, 10, W - 10, H - 10), 30, accent, acc2, fill=(18, 19, 29, 238), width=2)
    _holo(img, (10, 10, W - 10, H - 10), 30, 14)

    # bloque de fecha
    bx0, by0, bx1 = 46, 50, 256
    by1 = by0 + 230
    _halo(img, (bx0, by0, bx1, by1), accent, blur=20, alpha=120, r=26)
    _rr(img, (bx0, by0, bx1, by1), 26, fill=(*PANEL, 255), outline=(*accent, 150), width=2)
    _rr(img, (bx0, by0, bx1, by0 + 62), 26, fill=_grad((bx1 - bx0, 62), _lighten(accent, 0.25), accent, "v"))
    _rr(img, (bx0, by0 + 36, bx1, by0 + 62), 2, fill=_grad((bx1 - bx0, 26), _mix(_lighten(accent, 0.25), accent, 0.6), accent, "v"))
    _txt(d, (bx0 + bx1) // 2, by0 + 31, _MESES_UP[when.month - 1], _font(26, weight="black"), INK, align="c", valign="m")
    _txt(d, (bx0 + bx1) // 2, by0 + 128, str(when.day), _font(96, weight="black"), TEXT, align="c", valign="m", shadow=True)
    _txt(d, (bx0 + bx1) // 2, by0 + 202, _DIAS[when.weekday()], _font(15, weight="black"), (*_lighten(accent, 0.3), 255), align="c", valign="m")

    # cabecera
    _chip(img, d, tx, 46, ANNOUNCE_KINDS["evento"][0], INK, (*accent, 245), _font(12, weight="black"), h=28, px=14, icon="sparkle")
    y = 90
    for ln in t_lines:
        _txt(d, tx, y, ln, f_t, TEXT, shadow=True)
        y += 48
    y += 4
    for ln in d_lines:
        _txt(d, tx, y, ln, f_d, (205, 212, 232))
        y += 24

    # información
    iy = H - 84
    x = tx
    time_txt = f"{when.hour:02d}:{when.minute:02d} h"
    x += _chip(img, d, x, iy, time_txt, TEXT, (*PANEL_HI, 255), _font(16, weight="bold"), h=36, px=16, icon="clock",
               outline=(*accent, 110)) + 10
    if place:
        pl = _fit(_clean(place, 40), _font(16, weight="bold"), W - x - 60 - 40)
        x += _chip(img, d, x, iy, pl, TEXT, (*PANEL_HI, 255), _font(16, weight="bold"), h=36, px=16, icon="pin",
                   outline=(*accent, 110)) + 10
    if host_name:
        _txt(d, tx, iy + 52, f"Organiza  {_clean(host_name, 24)}", _font(13, weight="medium"), MUTED)

    fname = "evento.jpg"
    return _to_discord_file(img, fname), f"attachment://{fname}"


def render_announcement_card(kind: str, title: str, text: str, author_name: str = "",
                             avatar_bytes: Optional[bytes] = None) -> tuple[discord.File, str]:
    label, icon, accent = ANNOUNCE_KINDS.get(kind, ANNOUNCE_KINDS["anuncio"])
    W, pad = 960, 56
    f_t, f_b = _font(38, weight="black"), _font(18, weight="medium")
    t_lines = _wrap(_clean(title, 90) or "Anuncio", f_t, W - pad * 2 - 110, 2)
    b_lines = _wrap(_clean(text, 420), f_b, W - pad * 2, 7) if text else []
    H = 64 + 40 + len(t_lines) * 46 + (len(b_lines) * 27 + 24 if b_lines else 0) + 80
    H = max(H, 300)
    acc2 = _mix(accent, (130, 90, 255), 0.5)

    img = _canvas(W, H, [(120, 100, 420, 300, accent, 100), (W - 80, H - 60, 460, 320, acc2, 70)], dots=False)
    d = ImageDraw.Draw(img, "RGBA")
    _frame(img, (10, 10, W - 10, H - 10), 30, accent, acc2, fill=(18, 19, 29, 238), width=2)
    _holo(img, (10, 10, W - 10, H - 10), 30, 12)

    # icono grande
    _halo(img, (W - 150, 40, W - 60, 130), accent, blur=22, alpha=150, r=45)
    _ell(img, (W - 150, 40, W - 60, 130), fill=_grad((90, 90), _lighten(accent, 0.4), accent, "d"))
    _icon(img, icon, W - 105, 85, 50, INK)
    _sparkle(img, W - 170, 150, 12, _lighten(accent, 0.5))
    _sparkle(img, W - 40, 160, 9, _lighten(accent, 0.5))

    _chip(img, d, pad, 48, label, INK, (*accent, 245), _font(12, weight="black"), h=28, px=14, icon=icon)
    y = 92
    for ln in t_lines:
        _txt(d, pad, y, ln, f_t, TEXT, shadow=True)
        y += 46
    y += 12
    if b_lines:
        _rr(img, (pad, y + 2, pad + 4, y + len(b_lines) * 27 - 2), 2, fill=accent)
        for ln in b_lines:
            _txt(d, pad + 20, y, ln, f_b, (214, 220, 238))
            y += 27
    if author_name:
        _txt(d, pad, H - 44, f"Publicado por  {_clean(author_name, 28)}", _font(13, weight="medium"), MUTED, valign="m")
    _txt(d, W - pad, H - 44, "KIZUNA", _font(13, weight="black"), DIM, align="r", valign="m")

    fname = "anuncio.jpg"
    return _to_discord_file(img, fname), f"attachment://{fname}"
