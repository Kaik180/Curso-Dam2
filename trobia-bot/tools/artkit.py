"""Toolkit de ilustración procedural (solo para generar los assets; NO se usa en tiempo de ejecución del bot).

Requiere numpy y Pillow. Trabaja a 1280x1280 (2x) y reduce a 640x640 para obtener bordes suaves.
Cada forma se define como una máscara; ``Art.paint`` la rellena con iluminación tipo "juguete 3D":
mapa de relieve por desenfoque de la máscara → normales → luz difusa + brillo especular + luz de borde + contorno.
"""
import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

S = 1280
K = S / 640.0


def _arr(c):
    return np.array(c, np.float32) / 255.0


def lerp(a, b, t):
    return a + (b - a) * t


def mixc(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def lighten(c, t=0.4):
    return mixc(c, (255, 255, 255), t)


def darken(c, t=0.45):
    return mixc(c, (8, 6, 20), t)


def catmull(points, n=14):
    """Spline Catmull-Rom que pasa por `points` (lista de (x, y)). Devuelve puntos densos."""
    if len(points) < 3:
        return list(points)
    pts = [points[0]] + list(points) + [points[-1]]
    out = []
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[i + 1], pts[i + 2]
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            out.append((
                0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2 + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3),
                0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2 + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3),
            ))
    out.append(points[-1])
    return out


def _box(a, w, axis):
    k = max(1, int(w))
    lo, hi = k // 2 + 1, k - k // 2 - 1
    pad = [(0, 0), (0, 0)]
    pad[axis] = (lo, hi)
    ap = np.pad(a, pad, mode="edge")
    c = np.cumsum(ap, axis=axis, dtype=np.float64)
    if axis == 0:
        out = (c[k:, :] - c[:-k, :]) / k
    else:
        out = (c[:, k:] - c[:, :-k]) / k
    return out[: a.shape[0], : a.shape[1]].astype(np.float32)


def fblur(a, sigma):
    """Desenfoque gaussiano (aprox. 3 cajas) en coma flotante: sin cuantizar a 8 bits → sin 'banding'."""
    w = int(2 * sigma + 1)
    for _ in range(3):
        a = _box(a, w, 0)
        a = _box(a, w, 1)
    return a


class M:
    """Máscara de forma (espacio de diseño 640x640)."""

    def __init__(self):
        self.im = Image.new("L", (S, S), 0)
        self.d = ImageDraw.Draw(self.im)

    # --- primitivas
    def ell(self, cx, cy, rx, ry=None, rot=0.0):
        ry = rx if ry is None else ry
        if rot:
            a = math.radians(rot)
            ca, sa = math.cos(a), math.sin(a)
            pts = []
            for i in range(72):
                t = i / 72 * 2 * math.pi
                x, y = math.cos(t) * rx, math.sin(t) * ry
                pts.append(((cx + x * ca - y * sa) * K, (cy + x * sa + y * ca) * K))
            self.d.polygon(pts, fill=255)
        else:
            self.d.ellipse(((cx - rx) * K, (cy - ry) * K, (cx + rx) * K, (cy + ry) * K), fill=255)
        return self

    def poly(self, pts):
        self.d.polygon([(x * K, y * K) for x, y in pts], fill=255)
        return self

    def rrect(self, x0, y0, x1, y1, r):
        self.d.rounded_rectangle((x0 * K, y0 * K, x1 * K, y1 * K), radius=r * K, fill=255)
        return self

    def line(self, p0, p1, w):
        self.d.line([(p0[0] * K, p0[1] * K), (p1[0] * K, p1[1] * K)], fill=255, width=max(1, int(w * K)))
        r = w * K / 2
        for p in (p0, p1):
            self.d.ellipse((p[0] * K - r, p[1] * K - r, p[0] * K + r, p[1] * K + r), fill=255)
        return self

    def tube(self, pts, w0, w1=None, n=14):
        """Tubo de anchura variable (tentáculos, colas, extremidades). `pts` en 640."""
        w1 = w0 if w1 is None else w1
        dense = catmull(pts, n)
        total = len(dense)
        for i, (x, y) in enumerate(dense):
            t = i / max(1, total - 1)
            r = lerp(w0, w1, t) * K / 2
            self.d.ellipse((x * K - r, y * K - r, x * K + r, y * K + r), fill=255)
        return self

    def blob(self, pts, smooth=10):
        """Polígono suavizado (esquinas redondeadas)."""
        self.poly(pts)
        return self.smooth(smooth)

    def smooth(self, r):
        r = max(1, r * K)
        b = self.im.filter(ImageFilter.GaussianBlur(r))
        self.im = b.point(lambda v: min(255, max(0, int((v - 110) * 255 / 36))))
        self.d = ImageDraw.Draw(self.im)
        return self

    def sub(self, other):
        from PIL import ImageChops
        self.im = ImageChops.subtract(self.im, other.im)
        self.d = ImageDraw.Draw(self.im)
        return self

    def mul(self, other):
        from PIL import ImageChops
        self.im = ImageChops.multiply(self.im, other.im)
        self.d = ImageDraw.Draw(self.im)
        return self

    def bbox(self):
        return self.im.getbbox()


_NOISE_CACHE = {}


def noise(scale=40, seed=0, octaves=3):
    """Ruido fBm 0..1 de tamaño SxS."""
    key = (scale, seed, octaves)
    if key in _NOISE_CACHE:
        return _NOISE_CACHE[key]
    rng = np.random.default_rng(seed)
    acc = np.zeros((S, S), np.float32)
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        n = max(2, int(S / (scale / (2 ** o))))
        small = rng.random((n, n)).astype(np.float32)
        im = Image.fromarray((small * 255).astype(np.uint8)).resize((S, S), Image.Resampling.BICUBIC)
        acc += np.asarray(im, np.float32) / 255.0 * amp
        tot += amp
        amp *= 0.5
    out = acc / tot
    out = (out - out.min()) / (out.max() - out.min() + 1e-6)
    _NOISE_CACHE[key] = out
    return out


def vgrad(c0, c1, y0=0, y1=640):
    ys = np.clip((np.arange(S, dtype=np.float32) / K - y0) / max(1e-3, (y1 - y0)), 0, 1)[:, None, None]
    return _arr(c0)[None, None, :] * (1 - ys) + _arr(c1)[None, None, :] * ys + np.zeros((S, S, 3), np.float32)


def radial(cx, cy, r, c0, c1):
    ys, xs = np.mgrid[0:S, 0:S].astype(np.float32)
    d = np.sqrt((xs / K - cx) ** 2 + (ys / K - cy) ** 2) / r
    t = np.clip(d, 0, 1)[:, :, None]
    return _arr(c0)[None, None, :] * (1 - t) + _arr(c1)[None, None, :] * t


class Art:
    def __init__(self, top, bot, seed=1):
        self.seed = seed
        self.rng = random.Random(seed)
        self.c = vgrad(top, bot).astype(np.float32)

    # ------------------------------------------------------------ composición
    def _crop(self, m: M, pad):
        bb = m.bbox()
        if not bb:
            return None
        x0, y0, x1, y1 = bb
        pad = int(pad)
        return max(0, x0 - pad), max(0, y0 - pad), min(S, x1 + pad), min(S, y1 + pad)

    def flat(self, m: M, color, opacity=1.0, blur=0):
        im = m.im.filter(ImageFilter.GaussianBlur(blur * K)) if blur else m.im
        a = (np.asarray(im, np.float32) / 255.0 * opacity)[:, :, None]
        self.c = self.c * (1 - a) + _arr(color)[None, None, :] * a

    def glow(self, m: M, color, radius=20, amt=1.0, passes=1):
        """Luz aditiva (screen) con la forma de la máscara difuminada."""
        r = radius * K
        box = self._crop(m, r * 3)
        if not box:
            return
        x0, y0, x1, y1 = box
        sub = m.im.crop(box).filter(ImageFilter.GaussianBlur(r))
        g = (np.asarray(sub, np.float32) / 255.0)[:, :, None] * amt
        g = np.clip(g, 0, 1)
        col = _arr(color)[None, None, :]
        for _ in range(passes):
            region = self.c[y0:y1, x0:x1]
            self.c[y0:y1, x0:x1] = 1 - (1 - region) * (1 - g * col)

    def paint(self, m: M, base, bump=9, light=(-0.55, -0.7), spec=0.45, spec_pow=28, rim=None, rim_amt=0.7,
              tex=None, tex_amt=0.25, outline=0.55, opacity=1.0, colormap=None, emissive=0.0, ao=0.0):
        """Rellena la máscara con sombreado volumétrico. `bump` en unidades de diseño (640)."""
        b = bump * K
        box = self._crop(m, b * 3 + 6)
        if not box:
            return
        x0, y0, x1, y1 = box
        mi = m.im.crop(box)
        mk = np.asarray(mi, np.float32) / 255.0
        h = fblur(mk, b)
        gy, gx = np.gradient(h)
        sc = b * 1.8
        nx, ny = -gx * sc, -gy * sc
        inv = 1.0 / np.sqrt(nx * nx + ny * ny + 1.0)
        nx, ny, nz = nx * inv, ny * inv, inv
        lx, ly, lz = light[0], light[1], 0.62
        ln = math.sqrt(lx * lx + ly * ly + lz * lz)
        lx, ly, lz = lx / ln, ly / ln, lz / ln
        lam = nx * lx + ny * ly + nz * lz
        t = 0.5 + (lam - lz) * 1.7
        if tex is not None:
            t = t + (tex[y0:y1, x0:x1] - 0.5) * tex_amt
        if ao:
            t = t - ao * np.clip(1.0 - h * 1.6, 0, 1)
        t = np.clip(t, 0, 1)[:, :, None]

        if colormap is not None:
            basec = colormap[y0:y1, x0:x1]
        else:
            basec = _arr(base)[None, None, :]
        lo = basec * 0.34 + np.array([0.035, 0.02, 0.095], np.float32)
        hi = basec + (1.0 - basec) * 0.55
        col = np.where(t < 0.5, lo + (basec - lo) * (t * 2), basec + (hi - basec) * ((t - 0.5) * 2))

        if spec:
            hx, hy, hz = lx, ly, lz + 1.0
            hn = math.sqrt(hx * hx + hy * hy + hz * hz)
            hx, hy, hz = hx / hn, hy / hn, hz / hn
            sp = np.clip(nx * hx + ny * hy + nz * hz, 0, 1) ** spec_pow * spec
            col = col + sp[:, :, None] * (0.6 + 0.4 * (1 - basec))
        if rim is not None:
            inner = fblur(mk, 8 * K * 0.5)
            rm = np.clip(1.0 - inner * 1.2, 0, 1) ** 1.4 * mk
            col = col + rm[:, :, None] * _arr(rim)[None, None, :] * rim_amt
        if emissive:
            col = col + basec * emissive * (0.4 + 0.6 * t)
        if outline:
            er = np.asarray(mi.filter(ImageFilter.MinFilter(5)), np.float32) / 255.0
            edge = np.clip(mk - er, 0, 1)[:, :, None]
            col = col * (1.0 - outline * edge) + edge * outline * 0.0
        col = np.clip(col, 0, 1)
        a = (mk * opacity)[:, :, None]
        region = self.c[y0:y1, x0:x1]
        self.c[y0:y1, x0:x1] = region * (1 - a) + col * a

    # ------------------------------------------------------------ elementos sueltos
    def shadow(self, cx, cy, rx, ry, alpha=0.45, blur=14):
        m = M().ell(cx, cy, rx, ry)
        self.flat(m, (4, 4, 14), alpha, blur=blur)

    def bokeh(self, n, color, rmin=3, rmax=14, alpha=0.3, region=(0, 0, 640, 640), blur=1.5):
        for _ in range(n):
            x = self.rng.uniform(region[0], region[2])
            y = self.rng.uniform(region[1], region[3])
            r = self.rng.uniform(rmin, rmax)
            m = M().ell(x, y, r)
            self.flat(m, color, self.rng.uniform(alpha * 0.4, alpha), blur=blur)

    def sparkles(self, n, color, region=(0, 0, 640, 640), smin=4, smax=14, glow=6, seed_off=0):
        rng = random.Random(self.seed * 977 + seed_off)
        for _ in range(n):
            x = rng.uniform(region[0], region[2])
            y = rng.uniform(region[1], region[3])
            s = rng.uniform(smin, smax)
            self.star4(x, y, s, color, glow)

    def star4(self, x, y, s, color, glow=6):
        m = M().poly([(x, y - s), (x + s * 0.18, y - s * 0.18), (x + s, y), (x + s * 0.18, y + s * 0.18),
                      (x, y + s), (x - s * 0.18, y + s * 0.18), (x - s, y), (x - s * 0.18, y - s * 0.18)])
        self.glow(m, color, radius=glow, amt=0.9)
        self.flat(m, lighten(color, 0.7), 0.95)

    def stars(self, n, region=(0, 0, 640, 640), rmax=2.2, color=(255, 255, 255)):
        for _ in range(n):
            x = self.rng.uniform(region[0], region[2])
            y = self.rng.uniform(region[1], region[3])
            r = self.rng.uniform(0.6, rmax)
            self.flat(M().ell(x, y, r), color, self.rng.uniform(0.5, 1.0))

    def rays(self, origin, color, n=7, spread=(60, 120), length=700, width=40, amt=0.18, blur=18, seed_off=0):
        """Haces de luz aditivos desde `origin`."""
        rng = random.Random(self.seed * 31 + seed_off)
        m = M()
        for _ in range(n):
            ang = math.radians(rng.uniform(*spread))
            w = rng.uniform(width * 0.5, width * 1.4)
            ex, ey = origin[0] + math.cos(ang) * length, origin[1] + math.sin(ang) * length
            px, py = -math.sin(ang), math.cos(ang)
            m.poly([(origin[0] - px * 3, origin[1] - py * 3), (origin[0] + px * 3, origin[1] + py * 3),
                    (ex + px * w, ey + py * w), (ex - px * w, ey - py * w)])
        self.glow(m, color, radius=blur, amt=amt * 3)

    def mist(self, y, color, h=120, alpha=0.4, seed=3):
        """Banda de niebla con ruido."""
        nz = noise(90, seed)
        ys = np.arange(S, dtype=np.float32)[:, None] / K
        band = np.clip(1.0 - np.abs(ys - y) / h, 0, 1)
        a = (band * nz * alpha)[:, :, None] * 1.6
        a = np.clip(a, 0, 1)
        self.c = self.c * (1 - a) + _arr(color)[None, None, :] * a

    def add_light(self, cx, cy, r, color, amt=0.5):
        ys, xs = np.mgrid[0:S, 0:S].astype(np.float32)
        d = np.sqrt((xs / K - cx) ** 2 + (ys / K - cy) ** 2) / r
        g = np.clip(1 - d, 0, 1) ** 2 * amt
        self.c = 1 - (1 - self.c) * (1 - g[:, :, None] * _arr(color)[None, None, :])

    def vignette(self, amt=0.55):
        ys, xs = np.mgrid[0:S, 0:S].astype(np.float32)
        d = np.sqrt(((xs - S / 2) / (S / 2)) ** 2 + ((ys - S / 2) / (S / 2)) ** 2)
        v = 1.0 - np.clip((d - 0.55) / 0.85, 0, 1) ** 1.6 * amt
        self.c = self.c * v[:, :, None]

    def grade(self, contrast=1.06, sat=1.1, grain=0.012):
        c = self.c
        lum = (c * np.array([0.3, 0.59, 0.11], np.float32)).sum(2, keepdims=True)
        c = lum + (c - lum) * sat
        c = (c - 0.5) * contrast + 0.5
        rng = np.random.default_rng(self.seed)
        c = c + rng.normal(0, grain, c.shape[:2])[:, :, None].astype(np.float32)
        self.c = np.clip(c, 0, 1)

    def save(self, path):
        img = Image.fromarray((np.clip(self.c, 0, 1) * 255).astype(np.uint8)).resize((640, 640), Image.Resampling.LANCZOS)
        img.save(path, "JPEG", quality=93, subsampling=0, optimize=True)
        return img


# ----------------------------------------------------------------------- partes comunes
def eye(art: Art, cx, cy, r, iris=(80, 230, 255), look=(0.0, 0.0), squash=1.0, glow=True, lid=None):
    """Ojo brillante estilo ilustración: esclerótica oscura, iris degradado, pupila y dos reflejos."""
    ry = r * 1.12 * squash
    m = M().ell(cx, cy, r, ry)
    art.paint(m, (16, 18, 32), bump=r * 0.45, spec=0.25, outline=0.7)
    mi = M().ell(cx + look[0] * r, cy + look[1] * r, r * 0.8, ry * 0.86)
    cm = radial(cx + look[0] * r, cy + look[1] * r + r * 0.2, r * 0.9, lighten(iris, 0.55), darken(iris, 0.25))
    art.paint(mi, iris, bump=r * 0.5, spec=0.0, colormap=cm, outline=0.0, rim=lighten(iris, 0.5), rim_amt=0.25)
    mp = M().ell(cx + look[0] * r * 1.1, cy + look[1] * r * 1.1 + r * 0.04, r * 0.34, ry * 0.4)
    art.flat(mp, (10, 8, 22), 0.95)
    if glow:
        art.glow(mi, iris, radius=r * 0.6, amt=0.35)
    art.flat(M().ell(cx - r * 0.3, cy - r * 0.38, r * 0.27, r * 0.3), (255, 255, 255), 0.97, blur=0.4)
    art.flat(M().ell(cx + r * 0.32, cy + r * 0.34, r * 0.13, r * 0.13), (255, 255, 255), 0.85, blur=0.3)
    if lid is not None:
        ml = M().ell(cx, cy - r * 0.35, r * 1.12, r * 0.85)
        ml.sub(M().ell(cx, cy + r * 0.52, r * 1.4, r * 0.95))
        art.paint(ml, lid, bump=r * 0.2, spec=0.1, outline=0.6)


def smile(art: Art, cx, cy, w, h, col=(30, 14, 28), thick=3.0):
    pts = []
    for i in range(17):
        t = i / 16
        x = cx - w / 2 + w * t
        y = cy + math.sin(t * math.pi) * h
        pts.append((x, y))
    m = M().tube(pts, thick, thick)
    art.flat(m, col, 0.9)


def blush(art: Art, x, y, r, col=(255, 120, 150), a=0.35):
    art.flat(M().ell(x, y, r, r * 0.6), col, a, blur=r * 0.35)


def lightning(art: Art, p0, p1, color=(255, 230, 120), width=3.0, jag=26, seed=0, glow=14):
    rng = random.Random(seed)
    n = 9
    pts = [p0]
    for i in range(1, n):
        t = i / n
        x = lerp(p0[0], p1[0], t) + rng.uniform(-jag, jag)
        y = lerp(p0[1], p1[1], t) + rng.uniform(-jag, jag)
        pts.append((x, y))
    pts.append(p1)
    m = M()
    for a, b in zip(pts, pts[1:]):
        m.line(a, b, width)
    art.glow(m, color, radius=glow, amt=1.0, passes=2)
    art.flat(m, lighten(color, 0.75), 0.98)
    return pts
