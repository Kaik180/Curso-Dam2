"""Vídeos promocionales verticales (9:16) para TikTok, con las tarjetas reales del bot.

Solo desarrollo. Necesita Pillow y ffmpeg en el PATH.
    python tools/make_videos.py                      # los 5 vídeos en promo_videos/
    python tools/make_videos.py --only 1,3           # solo algunos
    python tools/make_videos.py --name LUMEN --color violeta
    python tools/make_videos.py --still 1:9.0        # una imagen fija (vídeo 1, segundo 9) para revisar

La música se sintetiza aquí mismo (original, sin derechos). Puedes quitarla con --no-audio y poner
un sonido en tendencia desde la propia app de TikTok.
"""
import argparse
import array
import math
import os
import random
import subprocess
import sys
import wave
from datetime import datetime, timedelta

from PIL import Image, ImageChops, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)
import cards  # noqa: E402
import make_brand as mb  # noqa: E402
from data.creatures import CREATURES, calc_team_synergies, pet_power, pet_stats  # noqa: E402
from data.quests import TZ  # noqa: E402

W, H, FPS = 1080, 1920, 30
WHITE, MUTED = (244, 246, 250), (170, 180, 200)
OUT = os.environ.get("VIDEO_OUT", os.path.join(ROOT, "promo_videos"))


# ------------------------------------------------------------------ utilidades
def clamp01(x):
    return max(0.0, min(1.0, x))


def ease_out(x):
    return 1 - (1 - clamp01(x)) ** 3


def ease_back(x):
    x = clamp01(x)
    c1 = 1.70158
    return 1 + (c1 + 1) * (x - 1) ** 3 + c1 * (x - 1) ** 2


def acc():
    return mb.RED


def acc_l():
    return mb.RED_L


def text_img(lines, size, weight="black", color=WHITE, align="c", maxw=930, glow=True, gap=1.12):
    """Texto en varias líneas; cada línea es un str o una lista de (texto, color)."""
    runs = [[(ln, color)] if isinstance(ln, str) else ln for ln in lines]
    while True:
        f = mb.font(size, weight)
        widths = [sum(f.getlength(t) for t, _ in ln) for ln in runs]
        if max(widths) <= maxw or size <= 24:
            break
        size -= 2
    lh, pad = int(size * gap), int(size * 0.55)
    wmax = int(max(widths))
    layer = Image.new("RGBA", (wmax + pad * 2, lh * len(runs) + pad * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for i, (ln, wd) in enumerate(zip(runs, widths)):
        x = pad + (wmax - wd) / 2 if align == "c" else pad
        y = pad + i * lh
        for t, c in ln:
            d.text((x + 2, y + max(3, size // 14)), t, font=f, fill=(0, 0, 0, 170))
            d.text((x, y), t, font=f, fill=tuple(c) + (255,))
            x += f.getlength(t)
    if not glow:
        return layer
    a = layer.getchannel("A").filter(ImageFilter.GaussianBlur(size * 0.15)).point(lambda v: min(255, int(v * 0.8)))
    out = Image.new("RGBA", layer.size, acc() + (0,))
    out.putalpha(a)
    out.alpha_composite(layer)
    return out


def pill_img(text, size=40, fg=WHITE, bg=None, outline=None, arrow=False, px=34, weight="bold"):
    f = mb.font(size, weight)
    tw = int(f.getlength(text))
    ah = int(size * 0.9) if arrow else 0
    w, h = tw + px * 2 + (ah + 18 if arrow else 0), int(size * 1.9)
    layer = Image.new("RGBA", (w + 20, h + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    bg = bg or (*acc(), 40)
    outline = outline or (*acc(), 255)
    d.rounded_rectangle((10, 10, 10 + w, 10 + h), h // 2, fill=bg, outline=outline, width=3)
    d.text((10 + px, 10 + h / 2), text, font=f, fill=fg + (255,), anchor="lm")
    if arrow:
        ax, ay = 10 + px + tw + 18 + ah / 2, 10 + h / 2
        d.polygon([(ax - ah / 2, ay - ah / 4), (ax + ah / 2, ay - ah / 4), (ax, ay + ah / 3)], fill=fg + (255,))
    return layer


def framed(pil, width, radius=34, pad=44):
    im = pil.convert("RGB")
    h = int(im.height * width / im.width)
    im = im.resize((width, h), Image.Resampling.LANCZOS)
    w2, h2 = width + 2 * pad, h + 2 * pad
    out = Image.new("RGBA", (w2, h2), (0, 0, 0, 0))
    glow = Image.new("RGBA", (w2, h2), (0, 0, 0, 0))
    ImageDraw.Draw(glow).rounded_rectangle((pad, pad, pad + width, pad + h), radius, fill=acc() + (150,))
    out.alpha_composite(glow.filter(ImageFilter.GaussianBlur(28)))
    m = Image.new("L", (width * 2, h * 2), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, width * 2 - 1, h * 2 - 1), radius * 2, fill=255)
    out.paste(im, (pad, pad), m.resize((width, h), Image.Resampling.LANCZOS))
    ImageDraw.Draw(out).rounded_rectangle((pad, pad, pad + width - 1, pad + h - 1), radius, outline=acc_l() + (255,), width=4)
    return out


def panel_img(num, title, sub, w=940, h=250):
    layer = Image.new("RGBA", (w + 60, h + 60), (0, 0, 0, 0))
    glow = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    ImageDraw.Draw(glow).rounded_rectangle((30, 30, 30 + w, 30 + h), 40, fill=acc() + (90,))
    layer.alpha_composite(glow.filter(ImageFilter.GaussianBlur(22)))
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle((30, 30, 30 + w, 30 + h), 40, fill=(10, 14, 22, 238), outline=acc() + (255,), width=3)
    cx, cy = 30 + 110, 30 + h // 2
    d.ellipse((cx - 70, cy - 70, cx + 70, cy + 70), fill=acc() + (255,))
    d.text((cx, cy), str(num), font=mb.font(96), fill=mb.INK + (255,), anchor="mm")
    d.text((30 + 215, 30 + 82), title, font=mb.font(46), fill=WHITE + (255,), anchor="lm")
    d.text((30 + 215, 30 + 158), sub, font=mb.font(32, "medium"), fill=MUTED + (255,), anchor="lm")
    return layer


def orb_img(size=220):
    """Esfera de contención de energía (diseño propio, sin parecido con otras marcas)."""
    S = size * 3
    layer = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    c = S // 2
    d.ellipse((6, 6, S - 6, S - 6), fill=(6, 14, 24, 255))
    core = Image.radial_gradient("L").resize((S, S)).point(lambda v: max(0, 255 - v * 2))
    glow = Image.new("RGBA", (S, S), acc_l() + (0,))
    glow.putalpha(core)
    layer.alpha_composite(glow)
    d = ImageDraw.Draw(layer)
    for k, w in ((0.0, 14), (0.22, 8), (0.46, 5)):
        r = int(c * (1 - k)) - 8
        d.ellipse((c - r, c - r, c + r, c + r), outline=acc() + (255,), width=w)
    for i in range(6):
        a = math.radians(i * 60 + 30)
        d.line((c, c, c + math.cos(a) * c * 0.88, c + math.sin(a) * c * 0.88), fill=acc() + (200,), width=6)
    d.ellipse((c - 34, c - 34, c + 34, c + 34), fill=(255, 255, 255, 255))
    return layer.resize((size, size), Image.Resampling.LANCZOS)


def grab(file_tuple):
    f, _ = file_tuple
    f.fp.seek(0)
    return Image.open(f.fp).convert("RGB")


# --------------------------------------------------------------------- elementos
class Elem:
    """Imagen RGBA con tiempos de entrada/salida y animación. (cx, cy) = centro."""

    def __init__(self, img, cx, cy, t0, t1, anim="pop", dur=0.5, pulse=False):
        self.img, self.cx, self.cy, self.t0, self.t1 = img, cx, cy, t0, t1
        self.anim, self.dur, self.pulse = anim, dur, pulse
        self.alpha0 = img.getchannel("A")

    def paint(self, frame, t):
        if not (self.t0 <= t < self.t1):
            return
        p = clamp01((t - self.t0) / self.dur)
        alpha = ease_out(p)
        if self.t1 - t < 0.22:
            alpha *= clamp01((self.t1 - t) / 0.22)
        im, dx, dy = self.img, 0, 0
        scale = 1.0
        if self.anim == "pop":
            scale = 0.78 + 0.22 * ease_back(p)
        elif self.anim == "slide":
            dy = int((1 - ease_out(p)) * 90)
        elif self.anim == "slideL":
            dx = int(-(1 - ease_out(p)) * 700)
        elif self.anim == "slideR":
            dx = int((1 - ease_out(p)) * 700)
        if self.pulse:
            scale *= 1 + 0.035 * math.sin((t - self.t0) * 2 * math.pi * 1.4)
        if abs(scale - 1) > 0.002:
            im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.Resampling.BILINEAR)
        if alpha < 0.999 or im is not self.img:
            a = (self.alpha0 if im is self.img else im.getchannel("A")).point([int(i * alpha) for i in range(256)])
            im = im.copy()
            im.putalpha(a)
        frame.paste(im, (int(self.cx - im.width / 2 + dx), int(self.cy - im.height / 2 + dy)), im)


class Video:
    def __init__(self, slug, duration, bpm=112, seed=1):
        self.slug, self.duration, self.bpm, self.seed = slug, duration, bpm, seed
        self.elems: list[Elem] = []
        self.glitches: list[float] = []
        self.flashes: list[float] = []

    def add(self, img, cx, cy, t0, t1, anim="pop", dur=0.5, pulse=False):
        self.elems.append(Elem(img, cx, cy, t0, t1, anim, dur, pulse))

    def text(self, lines, size, cy, t0, t1, anim="slide", **kw):
        self.add(text_img(lines, size, **kw), W // 2, cy, t0, t1, anim)

    def card(self, pil, width, cy, t0, t1):
        self.add(framed(pil, width), W // 2, cy, t0, t1, "pop", 0.55)

    def cta(self, t0, t1, headline, small):
        """Cierre común: logotipo, lema valenciano, pastilla de enlace y regalo de bienvenida."""
        canvas = Image.new("RGBA", (W, 420), (0, 0, 0, 0))
        mb.wordmark(canvas, mb.NAME, W // 2, 210, 210 if len(mb.NAME) <= 6 else 170, 20)
        head = text_img(headline, 104)
        sub = text_img([[("COMUNITAT VALENCIANA", acc_l())]], 40, glow=False)
        pill = pill_img("ENLACE EN LA BIO", 46, mb.INK, (*acc(), 255), (*acc_l(), 255), arrow=True)
        note = text_img(small, 38, weight="semibold", color=MUTED, glow=False)
        self.add(canvas, W // 2, 470, t0, t1, "pop", 0.6)
        y = 640
        self.add(head, W // 2, y + head.height // 2, t0 + 0.35, t1, "slide")
        y += head.height - 40
        self.add(sub, W // 2, y + sub.height // 2, t0 + 0.55, t1, "slide")
        y += sub.height + 10
        self.add(pill, W // 2, y + pill.height // 2, t0 + 0.8, t1, "pop", 0.5, pulse=True)
        y += pill.height + 10
        self.add(note, W // 2, y + note.height // 2, t0 + 1.0, t1, "fade")


# ------------------------------------------------------------------ fondo y marco
def make_background():
    bg = mb.banner(W, H, seed=3, bare=True).convert("RGBA")
    return Image.alpha_composite(bg, Image.new("RGBA", (W, H), (0, 0, 0, 80)))   # atenúa para que el texto destaque


def sweep_band():
    band = Image.new("RGBA", (W, 90), (0, 0, 0, 0))
    d = ImageDraw.Draw(band)
    for y in range(90):
        a = int(34 * math.sin(math.pi * y / 90))
        d.line((0, y, W, y), fill=acc_l() + (a,))
    return band


def tag_img():
    return pill_img("COMUNITAT VALENCIANA  //  SOCIAL & GAMING", 26, WHITE, (6, 10, 16, 215), (*acc(), 200), px=26, weight="semibold")


def glitch(frame, t, tg, rnd):
    k = clamp01(1 - (t - tg) / 0.24)
    sh = int(30 * k)
    r, g, b = frame.split()
    img = Image.merge("RGB", (ImageChops.offset(r, sh, 0), g, ImageChops.offset(b, -sh, 0)))
    for _ in range(5):
        y, h = rnd.randint(0, H - 90), rnd.randint(16, 90)
        band = img.crop((0, y, W, y + h))
        img.paste(band, (rnd.randint(-70, 70), y))
    return img


def render_frame(video, bg, band, tag, t, rnd):
    frame = bg.copy()
    sy = int(((t * 420) % (H + 300)) - 150)
    frame.paste(band, (0, sy), band)
    frame.paste(tag, (W // 2 - tag.width // 2, 170), tag)
    for e in video.elems:
        e.paint(frame, t)
    out = frame.convert("RGB")
    for tg in video.glitches:
        if tg <= t < tg + 0.24:
            out = glitch(out, t, tg, rnd)
    for tf in video.flashes:
        if tf <= t < tf + 0.3:
            k = 1 - (t - tf) / 0.3
            out = ImageChops.screen(out, Image.new("RGB", out.size, (int(200 * k),) * 3))
    return out


# ------------------------------------------------------------------------ audio
def synth(path, dur, bpm, seed):
    """Pista original: bombo, hi-hat, bajo y arpegio en La menor. WAV mono 16 bits."""
    sr = 44100
    n = int(dur * sr)
    buf = [0.0] * n
    rnd = random.Random(seed)
    beat = 60.0 / bpm
    roots = [55.0, 55.0, 43.65, 49.0]                       # A, A, F, G
    chords = [[220.0, 261.63, 329.63, 440.0], [220.0, 261.63, 329.63, 440.0],
              [174.61, 220.0, 261.63, 349.23], [196.0, 246.94, 293.66, 392.0]]

    def add(start, samples, gain):
        i0 = int(start * sr)
        for i, v in enumerate(samples):
            if i0 + i >= n:
                break
            buf[i0 + i] += v * gain

    def tone(freq, length, kind):
        m = int(length * sr)
        out = []
        for i in range(m):
            ph = 2 * math.pi * freq * i / sr
            env = math.exp(-i / sr * (7 if kind == "pluck" else 3.2))
            if kind == "bass":
                v = (math.sin(ph) + 0.35 * math.sin(2 * ph) + 0.18 * math.sin(3 * ph)) * 0.6
            else:
                v = math.sin(ph) + 0.5 * math.sin(2 * ph) + 0.25 * math.sin(3 * ph)
            out.append(v * env)
        return out

    kick = [math.sin(2 * math.pi * (45 + 110 * math.exp(-i / sr * 30)) * i / sr) * math.exp(-i / sr * 9) for i in range(int(0.25 * sr))]
    hat = [(rnd.random() * 2 - 1) * math.exp(-i / sr * 90) for i in range(int(0.06 * sr))]
    bars = int(dur / (beat * 4)) + 1
    for bar in range(bars):
        for b in range(4):
            t = (bar * 4 + b) * beat
            add(t, kick, 0.9)
            add(t + beat / 2, hat, 0.16)
            if b % 2 == 1:
                add(t, hat, 0.10)
        ci = bar % 4
        for e in range(8):
            add((bar * 4 + e / 2) * beat, tone(roots[ci], beat * 0.55, "bass"), 0.5)
        for s in range(16):
            note = chords[ci][[0, 1, 2, 3, 2, 1, 3, 2][s % 8]] * (2 if (s // 8) % 2 and bar % 2 else 1)
            add((bar * 4 + s / 4) * beat, tone(note, beat * 0.5, "pluck"), 0.17)
    peak = max(1e-9, max(abs(x) for x in buf))
    out = array.array("h")
    fade_out = int(0.7 * sr)
    for i, x in enumerate(buf):
        v = math.tanh(x / peak * 1.4) * 0.78
        v *= min(1.0, i / (0.08 * sr))
        if i > n - fade_out:
            v *= (n - i) / fade_out
        out.append(int(v * 32767))
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(out.tobytes())


# ------------------------------------------------------------------- datos de muestra
def mk_pet(sid, lvl, stars=0, nick=None, uid=1):
    return {"pet_uid": uid, "user_id": 1, "species_id": sid, "nickname": nick, "level": lvl, "xp": 0, "stars": stars,
            "held_item": None, "extra_skill": None, "team_slot": 0, "is_active": 0}


def sample_cards():
    t_when = (datetime.now(TZ) + timedelta(days=3)).replace(hour=22, minute=0, second=0, microsecond=0)
    team = [mk_pet("cyberkitsune", 14, 2, uid=1), mk_pet("masclet", 12, 1, uid=2), mk_pet("tarongin", 10, 0, uid=3)]
    syn = calc_team_synergies(team)
    sp = CREATURES["borealis"]
    hp, atk = pet_stats("borealis", 9)
    daily = [{"icon": "paw", "text": "Captura 2 Trobimons", "goal": 2, "progress": 2, "reward": 300, "claimed": False},
             {"icon": "sword", "text": "Gana 1 combate de mascotas", "goal": 1, "progress": 1, "reward": 250, "claimed": True},
             {"icon": "book", "text": "Acierta 3 preguntas de /trivia", "goal": 3, "progress": 1, "reward": 350, "claimed": False}]
    weekly = [{"icon": "note", "text": "Envía 150 mensajes", "goal": 150, "progress": 96, "reward": 800, "claimed": False},
              {"icon": "diamond", "text": "Abre 5 cajas", "goal": 5, "progress": 5, "reward": 1200, "claimed": False},
              {"icon": "coin", "text": "Trabaja 8 veces", "goal": 8, "progress": 3, "reward": 900, "claimed": False}]
    return {
        "pet": grab(cards.render_pet_card(mk_pet("cyberkitsune", 18, 3, uid=7), "Marina")),
        "pet2": grab(cards.render_pet_card(mk_pet("borealis", 16, 1, uid=9), "Pau")),
        "encounter": grab(cards.render_encounter_banner(sp, 9, hp, atk, 0.22)),
        "team": grab(cards.render_team_banner("Marina", team, syn, sum(pet_power(p) for p in team), 6)),
        "quests": grab(cards.render_quests_card("Marina", daily, weekly, 300, 1000, acc())),
        "event": grab(cards.render_event_card("Noche de cine: tú eliges la peli", t_when,
                                              "Votamos entre todos y la vemos en directo, con palomitas.",
                                              "Sala de cine (voz)", "Marina", acc())),
        "trade": grab(cards.render_trade_banner("Marina", "Pau", {"pet": mk_pet("masclet", 7, 2), "coins": 0},
                                                {"pet": mk_pet("tarongin", 9, 0, nick="Taronjeta"), "coins": 500})),
    }


# ------------------------------------------------------------------------ guiones
def v1_gancho(c):
    v = Video("01_gancho_comunitat_valenciana", 16.5, 112, 1)
    v.text(["¿BUSCAS UN SERVER", "DE LA", [("COMUNITAT", acc_l())], [("VALENCIANA", acc_l()), ("?", WHITE)]], 112, 800, 0.15, 3.3)
    v.glitches += [3.3, 7.1, 11.6]
    v.add(pill_img("BUEN ROLLO", 54), W // 2, 640, 3.5, 7.1, "slideL", 0.45)
    v.add(pill_img("CERO TOXICIDAD", 54), W // 2, 820, 3.8, 7.1, "slideR", 0.45)
    v.add(pill_img("VALÈNCIA · ALACANT · CASTELLÓ", 42), W // 2, 1000, 4.1, 7.1, "slideL", 0.45)
    v.text([[("GENTE DE LA TERRETA", WHITE)], [("Y DE TODA ESPAÑA", MUTED)]], 52, 1220, 4.6, 7.1, glow=False)
    v.text([[("Y UN BOT RPG ", WHITE), ("PROPIO", acc_l())]], 66, 560, 7.3, 11.6)
    v.card(c["pet"], 960, 960, 7.3, 11.6)
    v.text(["Caza, colecciona", "y combate"], 64, 1390, 7.8, 11.6)
    v.cta(11.8, 16.5, ["ACÍ TENS", "CASA"], ["+150 monedas y 1 orbe", "de regalo al entrar"])
    return v


def v2_dentro(c):
    v = Video("02_que_hay_dentro", 19.0, 108, 2)
    items = [("01 · EVENTOS Y NOCHES DE CINE", "event"), ("02 · BOT RPG · 48 CRIATURAS", "team"),
             ("03 · MISIONES Y PREMIOS", "quests"), ("04 · INTERCAMBIOS ENTRE JUGADORES", "trade")]
    v.text(["DENTRO", [("ENCONTRARÁS", acc_l())]], 120, 880, 0.15, 2.2)
    t = 2.4
    for label, key in items:
        v.glitches.append(t - 0.2)
        v.text([label], 46, 520, t, t + 3.2, glow=False, maxw=960)
        v.card(c[key], 960 if key != "quests" else 800, 1040, t, t + 3.2)
        t += 3.2
    v.glitches.append(t - 0.2)
    v.cta(t, 19.0, ["ÚNETE", "HOY"], ["Gratis · Sin toxicidad", "Buen rollo de verdad"])
    return v


def v3_captura(c):
    v = Video("03_captura_legendaria", 16.0, 116, 3)
    v.text(["UN TROBIMON", [("SALVAJE", acc_l())], "HA APARECIDO…"], 116, 800, 0.15, 3.0)
    v.glitches += [3.0, 7.4]
    v.card(c["encounter"], 980, 900, 3.2, 7.2)
    v.text([[("¿LO CAPTURO?", WHITE)]], 80, 560, 3.4, 7.2)
    v.text([[("22% de probabilidad…", MUTED)]], 44, 1240, 4.4, 7.2, glow=False)
    v.add(orb_img(200), W // 2, 1430, 5.6, 7.2, "pop", 0.4, pulse=True)
    v.flashes.append(7.4)
    v.text([[("¡CAPTURADO!", acc_l())]], 120, 520, 7.6, 11.6)
    v.card(c["pet"], 960, 1000, 7.6, 11.6)
    v.text(["Hazlo tú con", [("/cazar", acc_l())]], 66, 1450, 8.4, 11.6)
    v.glitches.append(11.6)
    v.cta(11.8, 16.0, ["CAZA TU", "PRIMER", "TROBIMON"], ["Orbe y monedas de regalo", "al entrar"])
    return v


def v4_pasos(c):
    v = Video("04_empieza_en_3_pasos", 17.0, 110, 4)
    v.text(["EMPIEZA EN", [("3 PASOS", acc_l())]], 124, 520, 0.15, 12.0)
    steps = [(1, "ELIGE TUS JUEGOS", "y tu zona en el canal de roles"), (2, "PRESÉNTATE", "crea tu tarjeta con /presentacion"),
             (3, "CAZA TU 1ER TROBIMON", "con /cazar y gana premios")]
    for i, (n, ti, su) in enumerate(steps):
        t0 = 2.0 + i * 3.1
        v.glitches.append(t0 - 0.1)
        v.add(panel_img(n, ti, su), W // 2, 860 + i * 300, t0, 12.0, "slideL", 0.5)
    v.glitches.append(11.9)
    v.cta(12.1, 17.0, ["ACÍ TENS", "CASA"], ["+150 monedas y 1 orbe", "de regalo al entrar"])
    return v


def v5_duelo(c):
    v = Video("05_duelo_3v3", 15.0, 120, 5)
    v.text(["¿TE ATREVES", "A UN", [("DUELO 3V3", acc_l()), ("?", WHITE)]], 116, 800, 0.15, 3.1)
    v.glitches += [3.1, 8.0]
    v.text([[("TU EQUIPO", WHITE)], [("TUS REGLAS", acc_l())]], 86, 560, 3.3, 8.0)
    v.card(c["team"], 1000, 1030, 3.3, 8.0)
    v.add(pill_img("COMBATES 3V3", 44), W // 2, 1400, 4.4, 8.0, "slideL", 0.45)
    v.add(pill_img("TORRE DE CAMPEONES", 44), W // 2, 1530, 4.9, 8.0, "slideR", 0.45)
    v.text(["RETA A LA", [("COMUNIDAD", acc_l())]], 100, 640, 8.2, 11.0)
    v.add(pill_img("ESTRELLAS · OBJETOS · PASIVAS", 40), W // 2, 960, 8.6, 11.0, "slideL", 0.45)
    v.glitches.append(11.0)
    v.cta(11.2, 15.0, ["VEN A", "JUGAR"], ["Retos, torre y premios", "Gratis"])
    return v


VIDEOS = [v1_gancho, v2_dentro, v3_captura, v4_pasos, v5_duelo]


# ------------------------------------------------------------------------- render
def encode(video, bg, out_dir, audio=True):
    os.makedirs(out_dir, exist_ok=True)
    band, tag = sweep_band(), tag_img()
    mp4 = os.path.join(out_dir, video.slug + ".mp4")
    wav = os.path.join(out_dir, "_" + video.slug + ".wav")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
    if audio:
        synth(wav, video.duration, video.bpm, video.seed)
        cmd += ["-i", wav, "-c:a", "aac", "-b:a", "160k"]
    cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-t", f"{video.duration}",
            "-movflags", "+faststart", mp4]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    rnd = random.Random(video.seed)
    total = int(video.duration * FPS)
    for i in range(total):
        proc.stdin.write(render_frame(video, bg, band, tag, i / FPS, rnd).tobytes())
    proc.stdin.close()
    proc.wait()
    if os.path.exists(wav):
        os.remove(wav)
    print(f"OK {mp4} ({os.path.getsize(mp4) / 1e6:.1f} MB)", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="", help="números de vídeo separados por comas")
    ap.add_argument("--name", default="KIZUNA")
    ap.add_argument("--color", default="cian")
    ap.add_argument("--out", default=OUT)
    ap.add_argument("--no-audio", action="store_true")
    ap.add_argument("--still", default="", help="VIDEO:SEGUNDO, guarda un PNG de ese instante")
    a = ap.parse_args()
    mb.NAME = a.name.strip().upper()
    c = a.color.strip().lower()
    mb.set_palette(mb.PALETTES[c] if c in mb.PALETTES else mb.parse_color(c))
    data = sample_cards()
    bg = make_background()
    if a.still:
        n, sec = a.still.split(":")
        v = VIDEOS[int(n) - 1](data)
        os.makedirs(a.out, exist_ok=True)
        img = render_frame(v, bg, sweep_band(), tag_img(), float(sec), random.Random(1))
        path = os.path.join(a.out, f"_still_{n}_{sec}.png")
        img.save(path)
        print("OK", path)
        return
    wanted = {int(x) for x in a.only.split(",") if x.strip()} or set(range(1, len(VIDEOS) + 1))
    for i, fn in enumerate(VIDEOS, 1):
        if i in wanted:
            encode(fn(data), bg, a.out, audio=not a.no_audio)


if __name__ == "__main__":
    main()
