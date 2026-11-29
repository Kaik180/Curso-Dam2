"""Genera el kit de imágenes de marca ciberpunk (icono, banner, TikTok) en assets/brand/.

Solo desarrollo (Pillow). Uso:  python tools/make_brand.py
Diseño original inspirado en la estética "corporación distópica": rojo sobre negro, ángulos duros,
sol partido, skyline, HUD y escáner. No reproduce el logotipo de ninguna marca existente.
"""
import os
import random
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
import cards  # noqa: E402  (reutiliza las fuentes empaquetadas)

OUT = os.environ.get("BRAND_OUT", os.path.join(ROOT, "assets", "brand"))
INK = (8, 8, 12)
WHITE = (244, 246, 250)
CYAN = (0, 232, 255)
PAL: dict = {}
RED = RED_L = RED_D = (0, 0, 0)   # se rellenan en set_palette() (nombre histórico: color de acento)
NAME = "NEXUS"


def _mix(a, b, t):
    return tuple(int(a[i] * (1 - t) + b[i] * t) for i in range(3))


def parse_color(text: str):
    t = text.strip().lstrip("#")
    return tuple(int(t[i:i + 2], 16) for i in (0, 2, 4))


def set_palette(rgb):
    """Deriva toda la paleta a partir de un color de acento."""
    global RED, RED_L, RED_D, PAL
    RED = tuple(rgb)
    RED_L = _mix(RED, (255, 255, 255), 0.30)
    RED_D = _mix(RED, (0, 0, 0), 0.55)
    # aberración cromática: el contraste del acento (cian salvo que el acento ya sea cian)
    cyanish = rgb[2] > 180 and rgb[0] < 120
    PAL = {
        "bg_bot": _mix(RED, (0, 0, 0), 0.84), "glow_bg": _mix(RED, (0, 0, 0), 0.72),
        "far": _mix((14, 10, 14), RED, 0.08), "win_far": RED + (90,), "win_mid": RED_L + (150,),
        "rain": _mix(RED, (255, 255, 255), 0.5) + (40,), "hud": _mix(RED, (255, 255, 255), 0.55) + (255,),
        "cut": _mix(RED, (0, 0, 0), 0.4) + (255,),
        "chroma_a": (255, 60, 120) if cyanish else CYAN, "chroma_b": RED_L,
    }


set_palette((226, 26, 40))


def font(size, weight="black"):
    return cards._font(int(size), weight=weight)


def tracked(d, x, y, text, fnt, fill, tracking):
    """Texto con espaciado entre letras. Devuelve el ancho."""
    x0 = x
    for ch in text:
        d.text((x, y), ch, font=fnt, fill=fill)
        x += d.textlength(ch, font=fnt) + tracking
    return x - x0 - tracking


def tracked_width(d, text, fnt, tracking):
    return sum(d.textlength(ch, font=fnt) + tracking for ch in text) - tracking


def glow(img, draw_fn, color, blur, alpha=200):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    draw_fn(ImageDraw.Draw(layer), color)
    layer = layer.filter(ImageFilter.GaussianBlur(blur))
    layer.putalpha(layer.getchannel("A").point(lambda a: min(255, int(a * alpha / 255 * 1.6))))
    img.alpha_composite(layer)


def vgrad(size, top, bottom):
    w, h = size
    base = Image.linear_gradient("L").resize((w, h))
    return Image.composite(Image.new("RGBA", size, bottom + (255,)), Image.new("RGBA", size, top + (255,)), base)


def sun(img, cx, cy, R):
    """Disco rojo partido por franjas horizontales, con resplandor."""
    S = img.size
    mask = Image.new("L", S, 0)
    md = ImageDraw.Draw(mask)
    md.ellipse((cx - R, cy - R, cx + R, cy + R), fill=255)
    y = cy + int(R * 0.10)
    gap, step = max(3, R // 70), R // 9
    while y < cy + R:
        md.rectangle((cx - R - 2, y, cx + R + 2, y + gap), fill=0)
        gap += max(1, R // 60)
        y += step
    disc = vgrad(S, RED_L, RED_D)
    glow_src = Image.new("RGBA", S, RED + (255,))
    glow_src.putalpha(mask.filter(ImageFilter.GaussianBlur(R * 0.22)).point(lambda a: int(a * 0.85)))
    img.alpha_composite(glow_src)
    disc.putalpha(mask)
    img.alpha_composite(disc)


def skyline(img, rnd, base_y, h_range, w_range, color, edge, windows, density):
    W, H = img.size
    d = ImageDraw.Draw(img, "RGBA")
    x = -rnd.randint(0, 80)
    while x < W:
        w = rnd.randint(*w_range)
        h = rnd.randint(*h_range)
        top = base_y - h
        d.rectangle((x, top, x + w, H), fill=color)
        if rnd.random() < 0.35:   # remate escalonado
            d.rectangle((x + w * 0.2, top - h * 0.12, x + w * 0.8, top), fill=color)
            top -= int(h * 0.12)
        if rnd.random() < 0.3:    # antena
            ax = x + w // 2
            d.line((ax, top, ax, top - rnd.randint(30, 110)), fill=color, width=max(2, w // 40))
        if edge:
            d.line((x, top, x + w, top), fill=edge, width=3)
            d.line((x + w, top, x + w, min(H, top + h * 0.5)), fill=edge[:3] + (90,), width=2)
        if windows:
            for _ in range(int(w * h * density)):
                wx, wy = x + rnd.randint(6, max(7, w - 10)), top + rnd.randint(10, max(11, h - 10))
                col = windows if rnd.random() < 0.75 else (255, 190, 80, 120)
                d.rectangle((wx, wy, wx + 4, wy + 6), fill=col)
        x += w + rnd.randint(0, 6)


def tower(img, cx, base_y, height, color, edge):
    """Torre escalonada con rendijas encendidas (silueta propia)."""
    d = ImageDraw.Draw(img, "RGBA")
    tiers = [(0.34, 0.30), (0.26, 0.26), (0.18, 0.22), (0.11, 0.14), (0.05, 0.08)]
    y = base_y
    for wr, hr in tiers:
        w, h = height * wr, height * hr
        pts = [(cx - w / 2, y), (cx + w / 2, y), (cx + w / 2 - w * 0.06, y - h), (cx - w / 2 + w * 0.06, y - h)]
        d.polygon(pts, fill=color)
        d.line([pts[3], pts[2]], fill=edge, width=3)
        d.line([pts[0], pts[3]], fill=edge[:3] + (110,), width=2)
        for k in range(3):
            sy = y - h * (0.25 + 0.25 * k)
            d.rectangle((cx - w * 0.28, sy, cx + w * 0.28, sy + 3), fill=edge[:3] + (200,))
        y -= h
    d.line((cx, y, cx, y - height * 0.12), fill=edge, width=4)


def scanlines(img, alpha=26, step=4):
    W, H = img.size
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for y in range(0, H, step):
        d.line((0, y, W, y), fill=(0, 0, 0, alpha), width=max(1, step // 3))
    img.alpha_composite(layer)


def vignette(img, strength=0.62):
    W, H = img.size
    m = Image.radial_gradient("L").resize((W, H))
    m = m.point(lambda v: int(max(0, v - 90) * strength * 1.9))
    dark = Image.new("RGBA", img.size, (0, 0, 0, 255))
    dark.putalpha(m)
    img.alpha_composite(dark)


def brackets(img, margin, size, thick, color):
    W, H = img.size
    d = ImageDraw.Draw(img, "RGBA")
    for (x, y, dx, dy) in ((margin, margin, 1, 1), (W - margin, margin, -1, 1),
                           (margin, H - margin, 1, -1), (W - margin, H - margin, -1, -1)):
        d.line((x, y, x + dx * size, y), fill=color, width=thick)
        d.line((x, y, x, y + dy * size), fill=color, width=thick)


def barcode(d, x, y, w, h, rnd, color):
    cx = x
    while cx < x + w:
        bw = rnd.choice((2, 2, 3, 5))
        if rnd.random() < 0.7:
            d.rectangle((cx, y, cx + bw, y + h), fill=color)
        cx += bw + rnd.choice((2, 3, 4))


def wordmark(img, text, cx, cy, size, tracking):
    """Rótulo con aberración cromática y cortes de glitch."""
    W, H = img.size
    d0 = ImageDraw.Draw(img)
    f = font(size)
    tw = tracked_width(d0, text, f, tracking)
    x, y = cx - tw / 2, cy - size * 0.58
    off = max(3, size // 55)

    def paint(color, dx):
        layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
        tracked(ImageDraw.Draw(layer), x + dx, y, text, f, color, tracking)
        return layer

    chroma = Image.new("RGBA", img.size, (0, 0, 0, 0))
    chroma.alpha_composite(paint(PAL["chroma_a"] + (170,), -off))
    chroma.alpha_composite(paint(PAL["chroma_b"] + (190,), off))
    main = paint(WHITE + (255,), 0)
    # cortes horizontales desplazados
    rnd = random.Random(11)
    for layer in (chroma, main):
        for _ in range(2):
            sy = int(y + rnd.randint(int(size * 0.15), int(size * 0.75)))
            sh = rnd.randint(max(3, size // 45), max(6, size // 22))
            shift = rnd.choice((-1, 1)) * rnd.randint(size // 50, size // 24)
            strip = layer.crop((0, sy, W, sy + sh))
            layer.paste((0, 0, 0, 0), (0, sy, W, sy + sh))
            layer.paste(strip, (shift, sy))
    glow(img, lambda d, c: tracked(d, x, y, text, f, c, tracking), RED, size * 0.10, 150)
    img.alpha_composite(chroma)
    img.alpha_composite(main)
    return x, y, tw


def banner(W=1920, H=1080, seed=7, title=None, subtitle="CYBER LOUNGE  //  GAMING", bare=False):
    title = title or NAME
    rnd = random.Random(seed)
    img = vgrad((W, H), (5, 5, 9), PAL["bg_bot"])
    # polvo / estrellas
    d = ImageDraw.Draw(img, "RGBA")
    for _ in range(int(W * H / 9000)):
        px, py = rnd.randint(0, W), rnd.randint(0, int(H * 0.6))
        d.point((px, py), fill=(255, 255, 255, rnd.randint(30, 120)))
    R = int(0.30 * min(W, H))
    cx, cy = W // 2, int(H * 0.42)
    sun(img, cx, cy, R)
    base = int(H * 0.80)
    skyline(img, rnd, base - int(H * 0.04), (int(H * 0.10), int(H * 0.28)), (int(W * 0.03), int(W * 0.07)),
            PAL["far"] + (255,), None, PAL["win_far"], 0.0012)
    skyline(img, rnd, base, (int(H * 0.08), int(H * 0.32)), (int(W * 0.03), int(W * 0.08)),
            (13, 9, 14, 255), RED + (110,), PAL["win_mid"], 0.0009)
    tower(img, int(W * (0.79 if W > H else 0.74)), base, int(H * 0.62), (10, 7, 11, 255), RED_L + (230,))
    skyline(img, rnd, int(H * 0.92), (int(H * 0.06), int(H * 0.22)), (int(W * 0.04), int(W * 0.10)),
            (6, 6, 9, 255), RED + (190,), None, 0.0)
    # lluvia
    rain = Image.new("RGBA", img.size, (0, 0, 0, 0))
    rd = ImageDraw.Draw(rain)
    for _ in range(int(W * H / 12000)):
        rx, ry = rnd.randint(0, W), rnd.randint(0, H)
        rd.line((rx, ry, rx - 6, ry + rnd.randint(20, 46)), fill=PAL["rain"][:3] + (rnd.randint(18, 50),), width=1)
    img.alpha_composite(rain)

    if not bare:
        size = int(W * (0.155 if W > H else 0.185))
        probe = ImageDraw.Draw(img)
        while size > 40 and tracked_width(probe, title, font(size), int(size * 0.10)) > W * 0.80:
            size -= 4                      # los nombres largos se reducen para caber
        wordmark(img, title, cx, cy + int(R * 0.04), size, int(size * 0.10))

        d = ImageDraw.Draw(img, "RGBA")
        # barra de subtítulo
        by, bh = int(H * 0.605), int(H * 0.075)
        d.rectangle((0, by, W, by + bh), fill=(4, 4, 8, 215))
        d.line((0, by, W, by), fill=RED + (255,), width=3)
        d.line((0, by + bh, W, by + bh), fill=RED + (120,), width=2)
        fsz = int(bh * 0.40)
        while True:   # que quepa siempre (en vertical el ancho es menor)
            fs = font(fsz, "bold")
            trk = int(fsz * 0.45)
            sw = tracked_width(d, subtitle, fs, trk)
            if sw <= W * 0.86 or fsz <= 12:
                break
            fsz -= 2
        tracked(d, cx - sw / 2, by + bh * 0.5 - fsz * 0.62, subtitle, fs, WHITE + (255,), trk)
    # HUD
    m = int(min(W, H) * 0.045)
    brackets(img, m, int(min(W, H) * 0.07), max(3, int(min(W, H) * 0.005)), RED + (255,))
    fh = font(int(min(W, H) * 0.016), "semibold")
    tracked(d, m + int(W * 0.012), m + int(H * 0.012), f"{NAME[:6]}-NET // SECTOR 01", fh, PAL["hud"], 3)
    on = "ONLINE"
    onw = tracked_width(d, on, fh, 3)
    tracked(d, W - m - int(W * 0.012) - onw, m + int(H * 0.012), on, fh, WHITE + (255,), 3)
    d.ellipse((W - m - int(W * 0.012) - onw - 22, m + int(H * 0.012) + 3, W - m - int(W * 0.012) - onw - 10,
               m + int(H * 0.012) + 15), fill=(60, 255, 140, 255))
    barcode(d, m + int(W * 0.012), H - m - int(H * 0.05), int(W * 0.16), int(H * 0.028), rnd, RED + (210,))
    acc = "ACCESS GRANTED"
    aw = tracked_width(d, acc, fh, 4)
    tracked(d, W - m - int(W * 0.012) - aw, H - m - int(H * 0.045), acc, fh, PAL["hud"], 4)
    scanlines(img)
    vignette(img)
    return img.convert("RGB")


def icon(size=1024):
    S = size * 2
    img = Image.new("RGBA", (S, S), INK + (255,))
    bg = Image.radial_gradient("L").resize((S, S)).point(lambda v: 255 - v)
    glow_bg = Image.new("RGBA", (S, S), PAL["glow_bg"] + (255,))
    glow_bg.putalpha(bg.point(lambda v: int(v * 0.8)))
    img.alpha_composite(glow_bg)
    d = ImageDraw.Draw(img, "RGBA")
    c = S // 2
    # anillo HUD con marcas
    ro = int(S * 0.465)
    d.ellipse((c - ro, c - ro, c + ro, c + ro), outline=RED + (255,), width=int(S * 0.010))
    import math
    for k in range(72):
        a = math.radians(k * 5)
        r0, r1 = ro - int(S * (0.034 if k % 6 == 0 else 0.018)), ro - int(S * 0.006)
        d.line((c + r0 * math.cos(a), c + r0 * math.sin(a), c + r1 * math.cos(a), c + r1 * math.sin(a)),
               fill=RED + ((255 if k % 6 == 0 else 150),), width=int(S * (0.007 if k % 6 == 0 else 0.004)))
    sun(img, c, c, int(S * 0.34))
    # N angular tipo plantilla (blanca, con aberración cromática)
    bw, nx, ny = int(S * 0.072), int(S * 0.20), int(S * 0.23)
    x0, x1, y0, y1 = c - nx, c + nx, c - ny, c + ny
    cut = int(S * 0.028)

    def n_shape(dx, color):
        dd = ImageDraw.Draw(img, "RGBA")
        d_w = bw * 1.35
        dd.polygon([(x0 + dx, y0 + cut), (x0 + dx + cut, y0), (x0 + dx + bw, y0), (x0 + dx + bw, y1), (x0 + dx, y1)], fill=color)
        dd.polygon([(x1 + dx - bw, y0), (x1 + dx, y0), (x1 + dx, y1 - cut), (x1 + dx - cut, y1), (x1 + dx - bw, y1)], fill=color)
        dd.polygon([(x0 + dx, y0), (x0 + dx + d_w, y0), (x1 + dx, y1), (x1 + dx - d_w, y1)], fill=color)

    off = int(S * 0.009)
    initial = (NAME.strip()[:1] or "N").upper()

    def letter(dx, color):
        if initial == "N":
            n_shape(dx, color)
            return
        fnt = font(int(S * 0.56))
        dd = ImageDraw.Draw(img, "RGBA")
        bbox = dd.textbbox((0, 0), initial, font=fnt)
        dd.text((c - (bbox[0] + bbox[2]) / 2 + dx, c - (bbox[1] + bbox[3]) / 2), initial, font=fnt, fill=color)

    letter(-off, PAL["chroma_a"] + (200,))
    letter(off, PAL["chroma_b"] + (220,))
    letter(0, WHITE + (255,))
    # cortes de plantilla
    dd = ImageDraw.Draw(img, "RGBA")
    for gy in (c - int(S * 0.045), c + int(S * 0.105)):
        dd.rectangle((x0 - off * 3, gy, x1 + off * 3, gy + int(S * 0.012)), fill=PAL["cut"])
    scanlines(img, 22, 10)
    return img.resize((size, size), Image.Resampling.LANCZOS)


PALETTES = {
    "rojo": (226, 26, 40), "cian": (0, 200, 255), "magenta": (255, 40, 150),
    "violeta": (140, 90, 255), "verde": (50, 245, 120), "ambar": (255, 170, 20),
}


def build(out, small=False):
    os.makedirs(out, exist_ok=True)
    ic = icon(1024)
    ic.convert("RGB").save(os.path.join(out, "icono_servidor_1024.png"), optimize=True)
    ic.resize((512, 512), Image.Resampling.LANCZOS).convert("RGB").save(os.path.join(out, "icono_servidor_512.png"), optimize=True)
    ic.resize((400, 400), Image.Resampling.LANCZOS).convert("RGB").save(os.path.join(out, "tiktok_avatar_400.png"), optimize=True)
    b = banner(1920, 1080)
    b.save(os.path.join(out, "banner_servidor_1920x1080.jpg"), quality=92, subsampling=0, optimize=True)
    b.resize((960, 540), Image.Resampling.LANCZOS).save(os.path.join(out, "banner_servidor_960x540.jpg"), quality=92, optimize=True)
    banner(1080, 1920, seed=9).save(os.path.join(out, "tiktok_portada_1080x1920.jpg"), quality=92, subsampling=0, optimize=True)


def compare(out):
    """Hoja con el banner y el icono en cada color, para elegir."""
    os.makedirs(out, exist_ok=True)
    cw, ch, cols = 640, 360, 2
    names = list(PALETTES)
    rows = (len(names) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * cw + (cols + 1) * 20, rows * (ch + 46) + 20), (14, 14, 18))
    d = ImageDraw.Draw(sheet)
    for i, key in enumerate(names):
        set_palette(PALETTES[key])
        b = banner(1920, 1080).resize((cw, ch), Image.Resampling.LANCZOS)
        ic = icon(256).resize((120, 120), Image.Resampling.LANCZOS)
        b.paste(ic, (18, ch - 138))
        x, y = 20 + (i % cols) * (cw + 20), 20 + (i // cols) * (ch + 46)
        sheet.paste(b, (x, y))
        d.text((x, y + ch + 8), f"{i + 1}. {key.upper()}  #{'%02X%02X%02X' % PALETTES[key]}", font=font(20, "bold"), fill=WHITE)
    sheet.save(os.path.join(out, "colores_opciones.jpg"), quality=92)


def main():
    global NAME
    import argparse
    ap = argparse.ArgumentParser(description="Genera el kit de marca (icono, banners, TikTok).")
    ap.add_argument("--name", default="NEXUS", help="Nombre que aparece en banner e icono (la inicial)")
    ap.add_argument("--color", default="226,26,40", help="Color de acento: #RRGGBB, 'R,G,B' o un nombre: " + ", ".join(PALETTES))
    ap.add_argument("--out", default=OUT)
    ap.add_argument("--compare", action="store_true", help="Solo genera la hoja de colores")
    a = ap.parse_args()
    NAME = a.name.strip().upper()
    if a.compare:
        compare(a.out)
    else:
        c = a.color.strip().lower()
        set_palette(PALETTES[c] if c in PALETTES else (tuple(int(v) for v in c.split(",")) if "," in c else parse_color(c)))
        build(a.out)
    print("OK ->", a.out)


if __name__ == "__main__":
    main()
