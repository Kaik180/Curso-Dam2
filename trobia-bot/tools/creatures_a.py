"""Criaturas astrales y de viento/hielo (parte A)."""
import math
import random

from artkit import (Art, M, blush, darken, eye, lerp, lighten, lightning, mixc, noise, radial, smile, vgrad, K, S)
import numpy as np


# ======================================================================= ASTROBOT
def astrobot() -> Art:
    a = Art((6, 10, 40), (22, 48, 120), seed=40)
    # nebulosas y estrellas
    a.add_light(130, 150, 260, (130, 60, 220), 0.5)
    a.add_light(520, 420, 280, (30, 190, 240), 0.45)
    a.add_light(330, 330, 330, (40, 90, 200), 0.35)
    a.stars(140, rmax=2.0)
    a.bokeh(18, (120, 220, 255), 4, 16, 0.22)
    # planeta anillado lejano
    pl = M().ell(520, 120, 62)
    a.paint(pl, (90, 80, 170), bump=30, spec=0.2, rim=(160, 220, 255), rim_amt=0.5, outline=0.0)
    ring = M().ell(520, 126, 118, 22, rot=-18)
    ring.sub(M().ell(520, 126, 78, 12, rot=-18))
    a.paint(ring, (190, 170, 240), bump=3, spec=0.1, outline=0.0, opacity=0.7)
    # suelo holográfico
    a.shadow(320, 520, 150, 26, 0.5, 16)
    for i, (rx, ry, al) in enumerate(((190, 36, 0.55), (145, 28, 0.45), (100, 20, 0.35))):
        ringm = M().ell(320, 520, rx, ry)
        ringm.sub(M().ell(320, 520, rx - 5, ry - 1.5))
        a.glow(ringm, (60, 230, 255), radius=6, amt=al * 1.6)
        a.flat(ringm, (150, 250, 255), al)
    a.add_light(320, 520, 200, (60, 220, 255), 0.35)

    cx, cy = 320, 318
    # anillo trasero
    back = M().ell(cx, cy + 6, 218, 62, rot=-8)
    back.sub(M().ell(cx, cy + 6, 202, 48, rot=-8))
    a.glow(back, (70, 240, 255), radius=10, amt=0.7)
    a.paint(back, (50, 130, 190), bump=3, spec=0.5, emissive=0.5, outline=0.4)
    # antena
    ant = M().tube([(cx, cy - 120), (cx + 6, cy - 160), (cx + 2, cy - 196)], 9, 6)
    a.paint(ant, (120, 150, 200), bump=3, spec=0.6)
    bulb = M().ell(cx + 2, cy - 204, 17)
    a.glow(bulb, (255, 230, 90), radius=22, amt=1.0)
    a.paint(bulb, (255, 214, 80), bump=9, spec=0.9, emissive=0.6, outline=0.3)
    for sx in (-1, 1):
        ant2 = M().tube([(cx + sx * 100, cy - 80), (cx + sx * 128, cy - 120), (cx + sx * 138, cy - 150)], 7, 5)
        a.paint(ant2, (110, 140, 190), bump=2.5, spec=0.6)
        b2 = M().ell(cx + sx * 138, cy - 154, 10)
        a.glow(b2, (80, 245, 255), radius=14, amt=0.9)
        a.paint(b2, (90, 240, 255), bump=5, emissive=0.7, spec=0.8, outline=0.2)
    # cuerpo esfera
    body = M().ell(cx, cy, 138, 134)
    tex = noise(9, 4, 2)
    a.paint(body, (30, 58, 146), bump=70, spec=0.7, spec_pow=26, rim=(90, 230, 255), rim_amt=0.85, tex=tex, tex_amt=0.06, ao=0.05)
    # paneles
    for ang0, ang1, rr in ((200, 250, 128), (290, 340, 128), (20, 70, 128)):
        pts = []
        for i in range(0, 21):
            t = math.radians(lerp(ang0, ang1, i / 20))
            pts.append((cx + math.cos(t) * rr, cy + math.sin(t) * (rr - 3)))
        pm = M().tube(pts, 6, 6)
        a.flat(pm, (20, 40, 90), 0.5)
        a.flat(M().tube([(x, y - 1.5) for x, y in pts], 2, 2), (110, 230, 255), 0.5)
    # cinturón brillante
    belt = M().tube([(cx - 128, cy + 44), (cx - 60, cy + 86), (cx + 60, cy + 86), (cx + 128, cy + 44)], 9, 9)
    a.glow(belt, (70, 235, 255), radius=8, amt=0.8)
    a.flat(belt, (160, 250, 255), 0.9)
    # visor
    vis = M().rrect(cx - 104, cy - 66, cx + 104, cy + 52, 52)
    a.paint(vis, (10, 16, 38), bump=14, spec=0.9, spec_pow=14, rim=(70, 200, 255), rim_amt=0.55, outline=0.8)
    vis2 = M().rrect(cx - 92, cy - 56, cx + 92, cy + 42, 44)
    a.paint(vis2, (14, 26, 62), bump=10, spec=0.3, outline=0.0, colormap=vgrad((24, 50, 112), (8, 14, 36), cy - 56, cy + 42))
    eye(a, cx - 44, cy - 6, 25, iris=(60, 240, 255), look=(0.05, 0.0), squash=1.0)
    eye(a, cx + 44, cy - 6, 25, iris=(60, 240, 255), look=(-0.05, 0.0), squash=1.0)
    smile(a, cx, cy + 24, 40, 8, (90, 240, 255), 3.4)
    # reflejo del visor
    a.flat(M().poly([(cx - 90, cy - 44), (cx - 30, cy - 56), (cx - 58, cy - 20), (cx - 88, cy - 6)]).smooth(4), (200, 240, 255), 0.18)
    blush(a, cx - 78, cy + 22, 14, (255, 130, 190), 0.4)
    blush(a, cx + 78, cy + 22, 14, (255, 130, 190), 0.4)
    # anillo frontal
    front = M().ell(cx, cy + 6, 218, 62, rot=-8)
    front.sub(M().ell(cx, cy + 6, 202, 48, rot=-8))
    cut = M().rrect(0, 0, 640, cy + 6 - 4, 0)
    front.mul(M().poly([(0, cy + 6 - 4 - 70), (640, cy + 6 - 4 - 70 + 0), (640, 640), (0, 640)]).smooth(1))
    a.glow(front, (70, 240, 255), radius=10, amt=0.7)
    a.paint(front, (70, 170, 230), bump=3, spec=0.7, emissive=0.55, outline=0.4)
    # propulsores
    for sx in (-1, 1):
        th = M().tube([(cx + sx * 62, cy + 120), (cx + sx * 66, cy + 150)], 30, 24)
        a.paint(th, (60, 80, 140), bump=6, spec=0.6, rim=(90, 230, 255), rim_amt=0.4)
        fl = M().poly([(cx + sx * 54, cy + 150), (cx + sx * 78, cy + 150), (cx + sx * 66, cy + 196)]).smooth(5)
        a.glow(fl, (70, 220, 255), radius=14, amt=1.2)
        a.flat(fl, (180, 250, 255), 0.85)
    a.sparkles(16, (140, 240, 255), (60, 40, 580, 520), 5, 13, 7)
    a.vignette(0.5); a.grade()
    return a


# ====================================================================== PINGUHELADO
def pinguhelado() -> Art:
    a = Art((20, 52, 112), (150, 210, 245), seed=45)
    a.add_light(110, 90, 330, (190, 240, 255), 0.6)
    a.add_light(560, 140, 260, (120, 190, 255), 0.35)
    a.rays((90, -20), (210, 245, 255), n=6, spread=(55, 95), length=800, width=46, amt=0.12)
    # glaciares lejanos
    for pts, col, al, bl in (
        ([(0, 330), (70, 250), (130, 300), (210, 200), (290, 310), (350, 280), (420, 190), (520, 300), (600, 240), (640, 280), (640, 420), (0, 420)], (80, 140, 205), 0.55, 6),
        ([(0, 400), (90, 330), (170, 380), (260, 300), (360, 390), (450, 320), (540, 380), (640, 330), (640, 470), (0, 470)], (110, 175, 230), 0.8, 3),
    ):
        a.flat(M().poly(pts), col, al, blur=bl)
    a.mist(430, (225, 245, 255), 90, 0.5)
    a.bokeh(26, (235, 250, 255), 2, 8, 0.5)
    # banquisa
    floe = M().ell(320, 508, 250, 56)
    a.shadow(320, 520, 250, 46, 0.35, 14)
    cm = vgrad((235, 250, 255), (120, 190, 235), 450, 560)
    a.paint(floe, (200, 235, 255), bump=22, spec=0.6, colormap=cm, rim=(255, 255, 255), rim_amt=0.4, tex=noise(30, 2), tex_amt=0.12, outline=0.35)
    side = M().ell(320, 530, 246, 40)
    side.sub(M().ell(320, 500, 250, 56))
    a.paint(side, (90, 160, 225), bump=8, spec=0.3, outline=0.2)
    refl = M().ell(320, 560, 120, 12)
    a.flat(refl, (30, 80, 150), 0.25, blur=8)

    cx = 320
    # aletas traseras de cristal / hombreras de hielo (detrás)
    for sx in (-1, 1):
        for i, (dx, dy, h) in enumerate(((150, 280, 90), (172, 250, 70))):
            sh = M().poly([(cx + sx * dx, dy + 40), (cx + sx * (dx + 22), dy - h * 0.2), (cx + sx * (dx - 6), dy - h)]).smooth(2)
            a.glow(sh, (150, 235, 255), radius=10, amt=0.5)
            a.paint(sh, (150, 220, 250), bump=5, spec=0.8, rim=(230, 255, 255), rim_amt=0.8, opacity=0.9, outline=0.3)
    # patas
    for sx in (-1, 1):
        ft = M().ell(cx + sx * 54, 488, 44, 19, rot=sx * -6)
        a.paint(ft, (255, 156, 40), bump=9, spec=0.5, rim=(255, 220, 130), rim_amt=0.4, outline=0.55)
        for t in (-1, 0, 1):
            toe = M().ell(cx + sx * 54 + t * 20 + sx * 8, 497, 9, 6)
            a.paint(toe, (255, 170, 50), bump=3, outline=0.5)
    # cuerpo
    body = M().ell(cx, 345, 122, 150)
    a.paint(body, (34, 62, 128), bump=48, spec=0.55, spec_pow=18, rim=(120, 200, 255), rim_amt=0.55, tex=noise(10, 5, 2), tex_amt=0.05, outline=0.6)
    belly = M().ell(cx, 372, 86, 118)
    a.paint(belly, (238, 248, 255), bump=40, spec=0.35, rim=(180, 225, 255), rim_amt=0.25, outline=0.0, ao=0.03)
    # aletas
    for sx in (-1, 1):
        fl = M().tube([(cx + sx * 106, 262), (cx + sx * 160, 318), (cx + sx * 170, 380)], 42, 20)
        a.paint(fl, (30, 56, 120), bump=14, spec=0.5, rim=(130, 205, 255), rim_amt=0.5, outline=0.65)
    # cabeza
    head = M().ell(cx, 212, 96, 88)
    a.paint(head, (34, 62, 128), bump=40, spec=0.6, rim=(130, 210, 255), rim_amt=0.6, outline=0.6)
    for sx in (-1, 1):
        fc = M().ell(cx + sx * 40, 224, 44, 48, rot=sx * 8)
        a.paint(fc, (240, 250, 255), bump=22, spec=0.3, outline=0.0, rim=(190, 230, 255), rim_amt=0.2)
    # pico
    beak = M().poly([(cx - 24, 244), (cx + 24, 244), (cx + 12, 272), (cx, 282), (cx - 12, 272)]).smooth(6)
    a.paint(beak, (255, 168, 38), bump=8, spec=0.8, rim=(255, 230, 150), rim_amt=0.5, outline=0.6)
    a.flat(M().tube([(cx - 18, 252), (cx, 257), (cx + 18, 252)], 1.6, 1.6), (150, 70, 10), 0.6)
    eye(a, cx - 40, 218, 19, iris=(110, 225, 255), look=(0.12, 0.05))
    eye(a, cx + 40, 218, 19, iris=(110, 225, 255), look=(-0.12, 0.05))
    blush(a, cx - 70, 248, 15, (255, 140, 160), 0.45)
    blush(a, cx + 70, 248, 15, (255, 140, 160), 0.45)
    # corona de cristal de hielo
    spikes = [(-60, 18, 44), (-34, 6, 70), (0, 0, 96), (34, 6, 70), (60, 18, 44)]
    for dx, dy, h in spikes:
        sp = M().poly([(cx + dx - 16, 150 + dy + 12), (cx + dx, 150 + dy - h), (cx + dx + 16, 150 + dy + 12)]).smooth(1.2)
        a.glow(sp, (140, 235, 255), radius=14, amt=0.7)
        a.paint(sp, (150, 225, 252), bump=6, spec=0.9, rim=(240, 255, 255), rim_amt=0.9, opacity=0.95, outline=0.35)
    a.sparkles(18, (220, 250, 255), (40, 40, 600, 480), 4, 12, 6, seed_off=2)
    # copos
    a.bokeh(14, (255, 255, 255), 1.5, 4, 0.8, region=(0, 0, 640, 520), blur=0.4)
    a.vignette(0.5); a.grade(sat=1.08)
    return a


# ======================================================================== NUBECILLA
def nubecilla() -> Art:
    a = Art((72, 150, 220), (255, 222, 196), seed=47)
    a.add_light(520, 110, 300, (255, 220, 120), 0.85)
    a.add_light(110, 460, 280, (255, 160, 150), 0.3)
    a.rays((520, 80), (255, 236, 160), n=7, spread=(95, 165), length=760, width=40, amt=0.14)
    # nubes lejanas
    for (x, y, r, al) in ((90, 150, 52, 0.55), (150, 130, 40, 0.5), (540, 250, 46, 0.5), (590, 240, 34, 0.45), (60, 300, 40, 0.4)):
        for dx in (-1, 0, 1):
            a.flat(M().ell(x + dx * r * 0.7, y + abs(dx) * 6, r, r * 0.62), (255, 245, 245), al, blur=5)
    # mar
    sea = M().rrect(-20, 438, 660, 700, 0)
    cm = vgrad((120, 205, 225), (22, 96, 160), 438, 640)
    a.paint(sea, (60, 150, 200), bump=1, spec=0.0, colormap=cm, outline=0.0)
    a.mist(438, (255, 230, 200), 40, 0.45, seed=9)
    refl = M()
    for i in range(14):
        refl.ell(random.Random(i).uniform(380, 640), 450 + i * 12, 40 - i * 1.2, 2.2)
    a.glow(refl, (255, 236, 170), radius=4, amt=1.0)
    a.shadow(320, 520, 130, 20, 0.35, 12)

    cx = 320
    white = (244, 249, 255)
    # destellos dorados de brisa (detrás)
    for sx in (-1, 1):
        sw = M().tube([(cx + sx * 150, 360), (cx + sx * 215, 330), (cx + sx * 250, 380), (cx + sx * 215, 410), (cx + sx * 182, 384)], 9, 4)
        a.glow(sw, (255, 214, 90), radius=9, amt=0.8)
        a.flat(sw, (255, 236, 150), 0.95)
    puffs = [
        (192, 372, 70), (448, 372, 70), (232, 442, 62), (408, 442, 62), (270, 460, 58), (370, 460, 58),
        (210, 292, 82), (430, 292, 82), (262, 238, 88), (378, 238, 88), (320, 215, 76),
        (320, 330, 118),
    ]
    tint = (232, 240, 255)
    for (x, y, r) in puffs:
        m = M().ell(x, y, r)
        a.paint(m, tint, bump=r * 0.95, spec=0.35, spec_pow=14, rim=(255, 232, 196), rim_amt=0.45, outline=0.0, tex=noise(26, 11, 2), tex_amt=0.05, ao=0.0)
    # suave brillo cálido de atardecer
    a.add_light(380, 250, 160, (255, 230, 170), 0.12)
    # cara
    eye(a, cx - 46, 326, 24, iris=(54, 150, 215), look=(0.1, 0.08))
    eye(a, cx + 46, 326, 24, iris=(54, 150, 215), look=(-0.1, 0.08))
    smile(a, cx, 366, 44, 12, (120, 60, 80), 3.2)
    blush(a, cx - 84, 362, 18, (255, 130, 150), 0.5)
    blush(a, cx + 84, 362, 18, (255, 130, 150), 0.5)
    # bracitos
    for sx in (-1, 1):
        arm = M().ell(cx + sx * 158, 392, 30, 24)
        a.paint(arm, tint, bump=22, spec=0.3, outline=0.0, rim=(255, 232, 196), rim_amt=0.3)
    # corona de rayo dorado
    bolt = M().poly([(cx - 10, 118), (cx + 22, 118), (cx + 4, 150), (cx + 24, 150), (cx - 18, 204), (cx - 6, 160), (cx - 26, 160)]).smooth(1.5)
    a.glow(bolt, (255, 210, 70), radius=16, amt=1.0)
    a.paint(bolt, (255, 204, 60), bump=5, spec=0.8, rim=(255, 245, 190), rim_amt=0.7, emissive=0.3, outline=0.4)
    a.sparkles(22, (255, 232, 130), (40, 60, 600, 520), 4, 13, 7, seed_off=3)
    a.vignette(0.4); a.grade(sat=1.12)
    return a
