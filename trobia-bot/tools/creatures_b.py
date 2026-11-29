"""Criaturas (parte B): Pulsatrón, Cosmolión, Borealis, Morsártica, Mandrágor, Krakencor, Necrodrac, Tempestia."""
import math
import random

import numpy as np

from artkit import (Art, M, blush, darken, eye, lerp, lighten, lightning, mixc, noise, radial, smile, vgrad, K, S)


def _cloud_bg(a, n=7, color=(20, 30, 70), alpha=0.7, y0=60, y1=300, seed=5):
    rng = random.Random(seed)
    for _ in range(n):
        x, y, r = rng.uniform(0, 640), rng.uniform(y0, y1), rng.uniform(70, 140)
        for k in range(4):
            a.flat(M().ell(x + rng.uniform(-r, r) * 0.7, y + rng.uniform(-18, 18), r * rng.uniform(0.5, 0.9), r * 0.4), color, alpha * 0.5, blur=18)


# ====================================================================== PULSATRON
def pulsatron() -> Art:
    a = Art((8, 10, 36), (26, 44, 110), seed=41)
    _cloud_bg(a, 8, (30, 40, 90), 0.9, 40, 240, 3)
    a.add_light(520, 90, 280, (255, 210, 80), 0.5)
    a.add_light(120, 140, 260, (80, 140, 255), 0.45)
    a.stars(60, (0, 0, 640, 200), 1.6)
    # rayos lejanos
    for i, (p0, p1) in enumerate((((70, 0), (110, 150)), ((560, 0), (520, 130)))):
        lightning(a, p0, p1, (150, 190, 255), 3, 16, seed=i + 5, glow=18)
    # plataforma
    plat = M().ell(320, 516, 210, 44)
    a.shadow(320, 526, 220, 36, 0.5, 14)
    a.paint(plat, (46, 58, 110), bump=14, spec=0.6, rim=(255, 210, 90), rim_amt=0.5, tex=noise(20, 8), tex_amt=0.1, outline=0.5)
    ringm = M().ell(320, 514, 170, 33)
    ringm.sub(M().ell(320, 514, 160, 29))
    a.glow(ringm, (255, 210, 80), radius=8, amt=0.9)
    a.flat(ringm, (255, 236, 150), 0.9)

    cx = 320
    navy, gold = (34, 52, 124), (246, 196, 60)
    # piernas
    for sx in (-1, 1):
        leg = M().rrect(cx + sx * 48 - 28, 430, cx + sx * 48 + 28, 500, 14)
        a.paint(leg, navy, bump=10, spec=0.6, rim=(110, 190, 255), rim_amt=0.4, outline=0.6)
        ft = M().ell(cx + sx * 54, 500, 40, 15)
        a.paint(ft, gold, bump=8, spec=0.9, rim=(255, 240, 170), rim_amt=0.4, outline=0.6)
    # brazos
    for sx in (-1, 1):
        arm = M().tube([(cx + sx * 112, 296), (cx + sx * 156, 352), (cx + sx * 146, 414)], 40, 30)
        a.paint(arm, navy, bump=14, spec=0.6, rim=(110, 190, 255), rim_amt=0.45, outline=0.65)
        hand = M().ell(cx + sx * 146, 424, 26)
        a.paint(hand, gold, bump=14, spec=0.9, rim=(255, 240, 170), rim_amt=0.4, outline=0.6)
        for k in range(3):
            sp = M().poly([(cx + sx * (146 - 12 + k * 12), 442), (cx + sx * (146 - 8 + k * 12), 464), (cx + sx * (146 - 4 + k * 12), 442)])
            a.paint(sp, (255, 232, 140), bump=2, spec=0.8, outline=0.4)
    # torso
    torso = M().rrect(cx - 104, 262, cx + 104, 456, 62)
    a.paint(torso, navy, bump=26, spec=0.65, spec_pow=20, rim=(110, 190, 255), rim_amt=0.55, tex=noise(14, 3), tex_amt=0.05, outline=0.65)
    belt = M().rrect(cx - 104, 410, cx + 104, 436, 10)
    a.paint(belt, gold, bump=6, spec=0.9, outline=0.6)
    for k in range(-3, 4):
        a.flat(M().ell(cx + k * 26, 423, 3.5), (120, 70, 10), 0.8)
    # núcleo
    core = M().ell(cx, 352, 38)
    a.glow(core, (255, 220, 90), radius=30, amt=1.3, passes=2)
    ringc = M().ell(cx, 352, 46)
    ringc.sub(M().ell(cx, 352, 36))
    a.paint(ringc, gold, bump=4, spec=0.9, outline=0.6)
    a.paint(core, (255, 226, 110), bump=22, spec=1.0, emissive=0.75, rim=(255, 255, 220), rim_amt=0.5, outline=0.2)
    # bobinas Tesla
    for sx in (-1, 1):
        bx = cx + sx * 120
        cyl = M().rrect(bx - 28, 150, bx + 28, 292, 16)
        a.paint(cyl, (74, 92, 150), bump=10, spec=0.8, rim=(130, 200, 255), rim_amt=0.5, outline=0.65)
        for yy in range(168, 282, 17):
            coil = M().ell(bx, yy, 34, 8)
            coil.sub(M().ell(bx, yy, 28, 4.5))
            a.paint(coil, (240, 170, 70), bump=3, spec=0.9, outline=0.5, emissive=0.2)
        orb = M().ell(bx, 134, 36)
        a.glow(orb, (255, 220, 90), radius=26, amt=1.2)
        a.paint(orb, (255, 214, 80), bump=20, spec=1.0, emissive=0.6, rim=(255, 255, 210), rim_amt=0.6, outline=0.25)
    lightning(a, (cx - 120, 134), (cx + 120, 134), (255, 230, 120), 4, 24, seed=11, glow=22)
    lightning(a, (cx - 120, 134), (cx - 36, 48), (170, 210, 255), 3, 14, seed=12, glow=14)
    lightning(a, (cx + 120, 134), (cx + 40, 50), (170, 210, 255), 3, 14, seed=13, glow=14)
    # cabeza
    head = M().ell(cx, 222, 74, 66)
    a.paint(head, navy, bump=26, spec=0.8, rim=(110, 190, 255), rim_amt=0.6, outline=0.65)
    vis = M().rrect(cx - 56, 200, cx + 56, 250, 24)
    a.paint(vis, (10, 16, 40), bump=8, spec=0.8, rim=(100, 210, 255), rim_amt=0.5, outline=0.8)
    eye(a, cx - 27, 225, 15, iris=(110, 245, 255), look=(0.0, 0.0))
    eye(a, cx + 27, 225, 15, iris=(110, 245, 255), look=(0.0, 0.0))
    smile(a, cx, 243, 22, 4, (110, 245, 255), 2.4)
    crest = M().poly([(cx - 14, 162), (cx, 130), (cx + 14, 162)]).smooth(2)
    a.paint(crest, gold, bump=4, spec=0.9, outline=0.5)
    a.sparkles(18, (255, 232, 130), (40, 100, 600, 500), 4, 12, 7, seed_off=4)
    a.vignette(0.5); a.grade()
    return a


# ====================================================================== cabeza de felino
def _cat_head(a, cx, cy, s, fur, fur_hi, inner, eye_col, muzzle, stripes=None, fangs=False, brow=(20, 12, 40), fierce=0.0):
    # orejas puntiagudas
    for sx in (-1, 1):
        ear = M().poly([(cx + sx * 0.28 * s, cy - 0.7 * s), (cx + sx * 0.78 * s, cy - 1.08 * s), (cx + sx * 0.98 * s, cy - 0.42 * s)]).smooth(0.05 * s)
        a.paint(ear, fur, bump=0.12 * s, spec=0.3, rim=fur_hi, rim_amt=0.4, outline=0.6)
        ei = M().poly([(cx + sx * 0.42 * s, cy - 0.68 * s), (cx + sx * 0.76 * s, cy - 0.94 * s), (cx + sx * 0.86 * s, cy - 0.5 * s)]).smooth(0.04 * s)
        a.paint(ei, inner, bump=0.07 * s, spec=0.1, outline=0.4)
    # ruff de mejillas (mechones laterales)
    for sx in (-1, 1):
        for k, (dy, ln) in enumerate(((0.02, 0.5), (0.2, 0.62), (0.4, 0.5))):
            tf = M().poly([(cx + sx * 0.7 * s, cy + (dy - 0.14) * s), (cx + sx * (0.7 + ln) * s, cy + (dy + 0.16) * s), (cx + sx * 0.7 * s, cy + (dy + 0.2) * s)]).smooth(0.04 * s)
            a.paint(tf, fur, bump=0.08 * s, spec=0.25, rim=fur_hi, rim_amt=0.4, outline=0.55)
    head = M().ell(cx, cy, 0.96 * s, 0.82 * s)
    a.paint(head, fur, bump=0.4 * s, spec=0.35, rim=fur_hi, rim_amt=0.4, tex=noise(8, 21, 2), tex_amt=0.08, outline=0.6)
    if stripes is not None:
        for sx in (-1, 1):
            for (dx, dy, l, ang) in ((0.5, -0.45, 0.32, -30), (0.62, -0.28, 0.3, -12), (0.72, -0.05, 0.28, 8)):
                x0, y0 = cx + sx * dx * s, cy + dy * s
                x1, y1 = x0 + sx * math.cos(math.radians(ang)) * l * s, y0 + math.sin(math.radians(ang)) * l * s
                st = M().tube([(x0, y0), ((x0 + x1) / 2, (y0 + y1) / 2 - 3), (x1, y1)], 0.09 * s, 0.02 * s)
                a.glow(st, stripes, radius=0.06 * s, amt=0.9)
                a.flat(st, lighten(stripes, 0.55), 0.95)
        for dx in (-0.14, 0.0, 0.14):
            st = M().tube([(cx + dx * s, cy - 0.78 * s), (cx + dx * s * 1.1, cy - 0.5 * s)], 0.08 * s, 0.02 * s)
            a.glow(st, stripes, radius=0.06 * s, amt=0.9)
            a.flat(st, lighten(stripes, 0.55), 0.95)
    mz = M().ell(cx, cy + 0.34 * s, 0.5 * s, 0.34 * s)
    a.paint(mz, muzzle, bump=0.16 * s, spec=0.3, outline=0.0, tex=noise(8, 23, 2), tex_amt=0.06)
    nose = M().poly([(cx - 0.13 * s, cy + 0.14 * s), (cx + 0.13 * s, cy + 0.14 * s), (cx, cy + 0.29 * s)]).smooth(0.04 * s)
    a.paint(nose, (230, 120, 140), bump=0.05 * s, spec=0.8, outline=0.6)
    a.flat(M().tube([(cx, cy + 0.29 * s), (cx, cy + 0.42 * s)], 0.03 * s, 0.03 * s), brow, 0.85)
    for sx in (-1, 1):
        a.flat(M().tube([(cx, cy + 0.42 * s), (cx + sx * 0.14 * s, cy + 0.5 * s), (cx + sx * 0.3 * s, cy + 0.44 * s)], 0.03 * s, 0.025 * s), brow, 0.85)
        for k in range(3):
            a.flat(M().tube([(cx + sx * 0.3 * s, cy + (0.34 + k * 0.05) * s), (cx + sx * 0.84 * s, cy + (0.26 + k * 0.1) * s)], 0.014 * s, 0.006 * s), (255, 255, 255), 0.6)
    if fangs:
        for sx in (-1, 1):
            fg = M().poly([(cx + sx * 0.16 * s, cy + 0.43 * s), (cx + sx * 0.3 * s, cy + 0.43 * s), (cx + sx * 0.2 * s, cy + 1.02 * s)]).smooth(0.02 * s)
            a.glow(fg, (170, 240, 255), radius=0.07 * s, amt=0.6)
            a.paint(fg, (225, 248, 255), bump=0.05 * s, spec=0.9, rim=(160, 235, 255), rim_amt=0.8, outline=0.5)
    for sx in (-1, 1):
        ex = cx + sx * 0.4 * s
        eye(a, ex, cy - 0.1 * s, 0.17 * s, iris=eye_col, look=(-sx * 0.05, 0.0))
        # párpado superior inclinado: ceño feroz
        lid = M().poly([(ex - sx * 0.3 * s, cy - 0.38 * s - fierce * 0.0), (ex + sx * 0.3 * s, cy - 0.4 * s),
                        (ex + sx * 0.3 * s, cy - 0.2 * s - 0.02 * s), (ex - sx * 0.3 * s, cy - 0.02 * s - 0.08 * s * (1 + fierce))]).smooth(0.02 * s)
        lid.mul(M().ell(ex, cy - 0.1 * s, 0.24 * s, 0.24 * s))
        a.paint(lid, fur, bump=0.05 * s, spec=0.2, outline=0.7, rim=fur_hi, rim_amt=0.2)
        a.flat(M().tube([(ex - sx * 0.3 * s, cy - 0.02 * s - 0.08 * s * (1 + fierce)), (ex + sx * 0.3 * s, cy - 0.2 * s - 0.02 * s)], 0.025 * s, 0.025 * s), brow, 0.8)


# ====================================================================== COSMOLION
def cosmolion() -> Art:
    a = Art((12, 8, 40), (46, 30, 120), seed=42)
    a.add_light(120, 120, 300, (150, 70, 230), 0.6)
    a.add_light(520, 440, 320, (50, 140, 240), 0.5)
    a.add_light(320, 260, 280, (100, 80, 220), 0.4)
    a.stars(170, rmax=2.0)
    a.bokeh(14, (160, 140, 255), 4, 14, 0.2)
    # círculo zodiacal
    for r, al, w in ((258, 0.4, 2), (236, 0.25, 1.5)):
        rg = M().ell(320, 292, r)
        rg.sub(M().ell(320, 292, r - w))
        a.glow(rg, (150, 190, 255), radius=5, amt=al * 2)
        a.flat(rg, (200, 220, 255), al)
    for i in range(24):
        ang = math.radians(i * 15)
        tk = M().line((320 + math.cos(ang) * 236, 292 + math.sin(ang) * 236), (320 + math.cos(ang) * 258, 292 + math.sin(ang) * 258), 2)
        a.flat(tk, (200, 220, 255), 0.35)
    a.shadow(320, 560, 190, 22, 0.4, 14)

    cx, cy = 320, 262
    # melena estelar (llamas puntiagudas) — grande y luminosa para destacar sobre el fondo
    rng = random.Random(7)
    for layer, (rin, rout, col, n) in enumerate(((132, 262, (96, 70, 235), 20), (130, 226, (140, 110, 255), 18), (128, 190, (206, 180, 255), 16))):
        pts = []
        for i in range(n * 2):
            ang = math.radians(i * 180 / n + layer * 7 - 90)
            rr = rout * rng.uniform(0.9, 1.08) if i % 2 == 0 else rin
            pts.append((cx + math.cos(ang) * rr, cy + math.sin(ang) * rr * 0.96))
        mm = M().poly(pts).smooth(2.0)
        cm = radial(cx, cy, rout, lighten(col, 0.5), darken(col, 0.15))
        a.glow(mm, (170, 130, 255), radius=22, amt=0.55)
        a.paint(mm, col, bump=16, spec=0.7, rim=(235, 240, 255), rim_amt=0.85, colormap=cm, tex=noise(14, 31, 2), tex_amt=0.1, outline=0.45)
    # cuerpo / pecho
    chest = M().ell(cx, 470, 120, 100)
    a.paint(chest, (86, 100, 200), bump=40, spec=0.4, rim=(190, 220, 255), rim_amt=0.5, tex=noise(8, 24, 2), tex_amt=0.08, outline=0.6)
    for sx in (-1, 1):
        paw = M().ell(cx + sx * 66, 548, 46, 30)
        a.paint(paw, (96, 112, 212), bump=14, spec=0.4, outline=0.6, rim=(190, 220, 255), rim_amt=0.4)
        for k in (-1, 0, 1):
            a.flat(M().tube([(cx + sx * 66 + k * 18, 556), (cx + sx * 66 + k * 18, 570)], 2.5, 2), (20, 20, 50), 0.8)
        sh = M().ell(cx + sx * 104, 420, 52, 34, rot=sx * -20)
        a.paint(sh, (255, 204, 80), bump=16, spec=0.95, rim=(255, 245, 190), rim_amt=0.6, outline=0.6)
        a.star4(cx + sx * 104, 420, 14, (255, 250, 200), 6)
    gem = M().ell(cx, 440, 22)
    a.glow(gem, (120, 230, 255), radius=22, amt=1.2)
    a.paint(gem, (110, 220, 255), bump=12, spec=1.0, emissive=0.7, outline=0.5)
    # cabeza
    _cat_head(a, cx, cy + 6, 100, (240, 204, 128), (255, 240, 190), (255, 150, 160), (255, 226, 110), (252, 232, 182), fierce=0.2)
    # corona estelar
    for dx, h in ((-60, 56), (-30, 80), (0, 100), (30, 80), (60, 56)):
        cr = M().poly([(cx + dx - 12, cy - 86), (cx + dx, cy - 86 - h * 0.6), (cx + dx + 12, cy - 86)]).smooth(1.5)
        a.glow(cr, (255, 220, 100), radius=10, amt=0.7)
        a.paint(cr, (255, 210, 90), bump=4, spec=0.9, rim=(255, 250, 200), rim_amt=0.6, outline=0.5)
    # constelaciones sobre la melena
    stars_pts = [(190, 150), (230, 112), (290, 90), (350, 92), (410, 110), (452, 150), (470, 215), (160, 220), (150, 300), (484, 300)]
    for p, q in zip(stars_pts, stars_pts[1:]):
        if math.hypot(p[0] - q[0], p[1] - q[1]) < 100:
            a.flat(M().line(p, q, 1.5), (210, 230, 255), 0.6)
    for p in stars_pts:
        a.star4(p[0], p[1], 8, (210, 235, 255), 5)
    a.sparkles(16, (200, 220, 255), (40, 40, 600, 560), 4, 12, 6, seed_off=5)
    a.vignette(0.5); a.grade()
    return a


# ====================================================================== BOREALIS
def borealis() -> Art:
    a = Art((4, 10, 34), (20, 60, 100), seed=29)
    a.stars(150, (0, 0, 640, 300), 1.8)
    # auroras
    for (col, y, amp, ph, w) in (((60, 255, 170), 130, 40, 0.0, 70), ((60, 200, 255), 170, 34, 1.6, 60), ((190, 90, 255), 105, 28, 3.0, 50)):
        pts = [(x, y + math.sin(x / 90 + ph) * amp + math.sin(x / 41 + ph * 2) * amp * 0.4) for x in range(-40, 700, 24)]
        band = M().tube(pts, w, w * 0.6, n=3)
        a.glow(band, col, radius=34, amt=0.9, passes=2)
        a.glow(M().tube(pts, w * 0.35, w * 0.2, n=3), lighten(col, 0.3), radius=14, amt=0.6)
    # montañas
    a.flat(M().poly([(0, 400), (90, 300), (170, 370), (260, 270), (360, 380), (450, 300), (540, 370), (640, 290), (640, 640), (0, 640)]), (24, 56, 100), 0.9, blur=2)
    a.flat(M().poly([(0, 470), (110, 400), (220, 460), (330, 410), (440, 470), (550, 410), (640, 460), (640, 640), (0, 640)]), (34, 78, 128), 1.0, blur=1)
    a.mist(470, (200, 240, 255), 60, 0.5, seed=4)
    ground = M().ell(320, 600, 360, 100)
    a.paint(ground, (190, 225, 250), bump=20, spec=0.3, tex=noise(30, 12), tex_amt=0.1, outline=0.0)
    a.shadow(320, 566, 190, 24, 0.4, 12)
    a.bokeh(24, (240, 252, 255), 1.5, 5, 0.8, region=(0, 0, 640, 560), blur=0.4)

    cx, cy = 320, 292
    # cristales de hielo (melena)
    rng = random.Random(9)
    for layer, (rin, rout, col) in enumerate(((124, 262, (96, 170, 240)), (122, 218, (150, 218, 255)), (120, 176, (210, 242, 255)))):
        pts = []
        n = 14
        for i in range(n * 2):
            ang = math.radians(i * 180 / n - 90 + layer * 6)
            rr = rout * rng.uniform(0.88, 1.1) if i % 2 == 0 else rin
            pts.append((cx + math.cos(ang) * rr, cy + math.sin(ang) * rr * 0.94))
        mm = M().poly(pts).smooth(1.5)
        a.glow(mm, (110, 240, 255), radius=20, amt=0.55)
        a.paint(mm, col, bump=12, spec=0.9, rim=(240, 255, 255), rim_amt=0.9, opacity=0.97, outline=0.5, tex=noise(18, 5, 2), tex_amt=0.1)
    # cuerpo
    chest = M().ell(cx, 480, 126, 108)
    a.paint(chest, (206, 232, 250), bump=42, spec=0.4, rim=(160, 230, 255), rim_amt=0.6, tex=noise(8, 25, 2), tex_amt=0.07, outline=0.6)
    for sx in (-1, 1):
        paw = M().ell(cx + sx * 70, 556, 50, 32)
        a.paint(paw, (214, 238, 252), bump=14, spec=0.4, outline=0.6, rim=(160, 230, 255), rim_amt=0.4)
        for k in (-1, 0, 1):
            a.flat(M().tube([(cx + sx * 70 + k * 19, 566), (cx + sx * 70 + k * 19, 580)], 2.5, 2), (40, 70, 110), 0.8)
        for k, (dx, dy, h) in enumerate(((100, 410, 70), (128, 440, 50))):
            sh = M().poly([(cx + sx * dx - 16, dy + 30), (cx + sx * (dx + 6), dy - h), (cx + sx * dx + 22, dy + 30)]).smooth(1.5)
            a.glow(sh, (130, 240, 255), radius=12, amt=0.6)
            a.paint(sh, (150, 225, 252), bump=5, spec=0.9, rim=(240, 255, 255), rim_amt=0.8, opacity=0.95, outline=0.4)
        for k in range(3):
            st = M().tube([(cx + sx * (40 + k * 26), 430 + k * 6), (cx + sx * (62 + k * 26), 470 + k * 4)], 7, 2)
            a.glow(st, (90, 255, 190), radius=6, amt=0.9)
            a.flat(st, (200, 255, 230), 0.95)
    gem = M().ell(cx, 436, 20)
    a.glow(gem, (80, 255, 200), radius=22, amt=1.3)
    a.paint(gem, (90, 250, 200), bump=11, spec=1.0, emissive=0.7, outline=0.5)
    _cat_head(a, cx, cy + 8, 102, (208, 234, 252), (240, 252, 255), (150, 220, 250), (80, 255, 190), (232, 246, 255), stripes=(70, 255, 190), fangs=True, fierce=0.5)
    a.sparkles(20, (200, 250, 255), (40, 40, 600, 560), 4, 12, 6, seed_off=6)
    a.vignette(0.5); a.grade(sat=1.12)
    return a


# ====================================================================== MORSARTICA
def morsartica() -> Art:
    a = Art((6, 22, 56), (30, 84, 140), seed=46)
    a.add_light(520, 90, 300, (170, 230, 255), 0.5)
    a.add_light(100, 420, 280, (60, 160, 230), 0.4)
    a.stars(80, (0, 0, 640, 220), 1.6)
    luna = M().ell(520, 110, 46)
    a.glow(luna, (200, 240, 255), radius=30, amt=0.9)
    a.paint(luna, (235, 248, 255), bump=22, spec=0.2, emissive=0.5, outline=0.0)
    # icebergs lejanos
    for pts, col, al in (
        ([(0, 360), (80, 300), (130, 330), (190, 250), (250, 340), (260, 420), (0, 420)], (70, 140, 200), 0.7),
        ([(400, 380), (470, 290), (520, 330), (580, 260), (640, 330), (640, 430), (400, 430)], (80, 150, 210), 0.75),
    ):
        a.flat(M().poly(pts).smooth(3), col, al, blur=2)
    sea = M().rrect(-20, 410, 660, 700, 0)
    a.paint(sea, (20, 60, 110), bump=1, spec=0, colormap=vgrad((40, 110, 170), (8, 28, 70), 410, 640), outline=0.0)
    a.mist(412, (190, 235, 255), 40, 0.5, seed=6)
    a.bokeh(20, (230, 250, 255), 1.5, 5, 0.7, region=(0, 0, 640, 520), blur=0.4)
    # iceberg base
    berg = M().poly([(60, 520), (120, 470), (200, 490), (260, 462), (380, 464), (450, 490), (530, 468), (590, 520), (540, 580), (320, 610), (100, 576)]).smooth(8)
    a.shadow(320, 590, 250, 30, 0.4, 14)
    a.paint(berg, (190, 228, 250), bump=26, spec=0.7, rim=(255, 255, 255), rim_amt=0.55, tex=noise(26, 7), tex_amt=0.14, outline=0.45,
            colormap=vgrad((236, 250, 255), (110, 180, 232), 462, 610))

    cx = 320
    # cuerpo
    body = M().ell(cx, 410, 204, 150)
    a.paint(body, (84, 128, 182), bump=60, spec=0.4, rim=(170, 225, 255), rim_amt=0.55, tex=noise(10, 9, 2), tex_amt=0.08, outline=0.6)
    belly = M().ell(cx, 450, 130, 100)
    a.paint(belly, (150, 190, 226), bump=36, spec=0.3, outline=0.0, tex=noise(10, 10, 2), tex_amt=0.06)
    for sx in (-1, 1):
        fl = M().tube([(cx + sx * 160, 400), (cx + sx * 220, 450), (cx + sx * 216, 506)], 56, 40)
        a.paint(fl, (74, 116, 170), bump=18, spec=0.4, rim=(170, 225, 255), rim_amt=0.5, outline=0.6)
        for k in (-1, 0, 1):
            a.flat(M().tube([(cx + sx * (206 + k * 12), 506), (cx + sx * (208 + k * 12), 520)], 3, 2), (30, 50, 80), 0.8)
    # coraza de nieve
    for (x, y, rx, ry, rot) in ((cx - 110, 332, 56, 30, -18), (cx + 110, 332, 56, 30, 18), (cx - 56, 308, 48, 26, -8), (cx + 56, 308, 48, 26, 8), (cx, 296, 52, 28, 0)):
        pl = M().ell(x, y, rx, ry, rot=rot)
        a.paint(pl, (238, 248, 255), bump=16, spec=0.5, rim=(180, 230, 255), rim_amt=0.5, tex=noise(14, 8), tex_amt=0.1, outline=0.5)
    # cabeza
    head = M().ell(cx, 262, 128, 108)
    a.paint(head, (92, 138, 194), bump=44, spec=0.45, rim=(170, 228, 255), rim_amt=0.6, tex=noise(8, 12, 2), tex_amt=0.08, outline=0.6)
    cap = M().ell(cx, 190, 100, 44)
    a.paint(cap, (240, 249, 255), bump=20, spec=0.5, rim=(190, 235, 255), rim_amt=0.5, tex=noise(14, 13), tex_amt=0.1, outline=0.5)
    for sx in (-1, 1):
        pad = M().ell(cx + sx * 40, 312, 52, 40)
        a.paint(pad, (150, 190, 226), bump=18, spec=0.3, outline=0.2, tex=noise(8, 14, 2), tex_amt=0.06)
        for r_, c_ in ((0, -10), (1, 4), (0, 14), (1, 22)):
            a.flat(M().ell(cx + sx * (40 + c_), 308 + r_ * 12, 2.5), (40, 70, 110), 0.7)
    nose = M().ell(cx, 284, 30, 20)
    a.paint(nose, (40, 52, 90), bump=10, spec=0.9, outline=0.6)
    a.flat(M().ell(cx - 8, 278, 7, 4), (255, 255, 255), 0.7)
    mouth = M().tube([(cx, 300), (cx, 324)], 3, 3)
    a.flat(mouth, (30, 40, 70), 0.8)
    # colmillos de iceberg
    for sx in (-1, 1):
        tk = M().tube([(cx + sx * 36, 336), (cx + sx * 46, 410), (cx + sx * 40, 486)], 30, 9)
        a.glow(tk, (160, 235, 255), radius=14, amt=0.5)
        a.paint(tk, (226, 248, 255), bump=11, spec=0.95, rim=(150, 232, 255), rim_amt=0.8, outline=0.5, tex=noise(10, 15), tex_amt=0.06)
    eye(a, cx - 76, 250, 17, iris=(130, 235, 255), look=(0.1, 0.05))
    eye(a, cx + 76, 250, 17, iris=(130, 235, 255), look=(-0.1, 0.05))
    for sx in (-1, 1):
        a.flat(M().tube([(cx + sx * 54, 224), (cx + sx * 80, 214), (cx + sx * 104, 226)], 5, 3), (60, 90, 140), 0.8)
    blush(a, cx - 104, 296, 14, (255, 150, 170), 0.35)
    blush(a, cx + 104, 296, 14, (255, 150, 170), 0.35)
    a.sparkles(14, (210, 245, 255), (40, 40, 600, 520), 4, 11, 6, seed_off=7)
    a.vignette(0.5); a.grade()
    return a


# ====================================================================== MANDRAGOR
def mandragor() -> Art:
    a = Art((8, 28, 28), (22, 68, 52), seed=36)
    a.add_light(130, 130, 300, (100, 240, 170), 0.35)
    a.add_light(520, 380, 300, (60, 200, 200), 0.3)
    # bosque lejano
    for (x, h, w, col, al, bl) in ((40, 330, 36, (14, 48, 42), 0.9, 6), (150, 380, 44, (12, 42, 38), 0.9, 5), (500, 360, 40, (14, 48, 42), 0.9, 5), (600, 320, 34, (16, 54, 46), 0.9, 5)):
        a.flat(M().tube([(x, 640), (x + 6, 640 - h * 0.5), (x - 4, 640 - h)], w, w * 0.5), col, al, blur=bl)
    a.rays((300, -40), (160, 255, 190), n=6, spread=(70, 110), length=760, width=44, amt=0.12)
    a.mist(470, (120, 230, 190), 80, 0.35, seed=8)
    # hongos pequeños luminosos de fondo
    for (x, y, r) in ((90, 480, 30), (540, 470, 26), (160, 540, 20), (470, 540, 22)):
        st = M().rrect(x - r * 0.25, y, x + r * 0.25, y + r * 1.2, 4)
        a.paint(st, (210, 230, 200), bump=3, spec=0.2, outline=0.4)
        cp = M().ell(x, y, r, r * 0.65)
        a.glow(cp, (100, 255, 200), radius=14, amt=0.7)
        a.paint(cp, (40, 170, 130), bump=r * 0.5, spec=0.5, emissive=0.5, rim=(180, 255, 220), rim_amt=0.5, outline=0.4)
    ground = M().ell(320, 596, 330, 80)
    a.paint(ground, (30, 70, 40), bump=14, spec=0.1, tex=noise(18, 14), tex_amt=0.25, outline=0.0)
    a.shadow(320, 560, 170, 22, 0.5, 12)

    cx = 320
    # raíces
    for i, (dx, tx, ty) in enumerate(((-90, -190, 548), (-40, -90, 580), (40, 90, 580), (90, 190, 548))):
        rt = M().tube([(cx + dx * 0.5, 470), (cx + dx, 520), (cx + tx, ty)], 30, 8)
        a.paint(rt, (178, 128, 70), bump=8, spec=0.35, rim=(255, 220, 130), rim_amt=0.5, tex=noise(8, 17, 2), tex_amt=0.2, outline=0.6)
        a.glow(M().tube([(cx + dx, 520), (cx + tx, ty)], 5, 3), (255, 214, 100), radius=8, amt=0.5)
    # tallo / cuerpo
    stalk = M().ell(cx, 392, 98, 128)
    a.paint(stalk, (238, 228, 196), bump=44, spec=0.35, rim=(150, 255, 190), rim_amt=0.5, tex=noise(10, 18, 2), tex_amt=0.08, outline=0.6)
    for sx in (-1, 1):
        arm = M().tube([(cx + sx * 86, 372), (cx + sx * 134, 418), (cx + sx * 128, 466)], 34, 22)
        a.paint(arm, (228, 218, 184), bump=12, spec=0.3, rim=(150, 255, 190), rim_amt=0.4, outline=0.6)
        for k in range(2):
            lf = M().ell(cx + sx * (128 + k * 14), 478 + k * 8, 20, 9, rot=sx * (50 + k * 20))
            a.paint(lf, (80, 200, 100), bump=5, spec=0.5, rim=(200, 255, 170), rim_amt=0.5, outline=0.5)
    # sombrero (casquete)
    gills = M().ell(cx, 308, 198, 34)
    a.paint(gills, (22, 74, 70), bump=10, spec=0.1, outline=0.5, tex=noise(5, 19, 2), tex_amt=0.3)
    cap = M().ell(cx, 228, 210, 116)
    cap.sub(M().rrect(0, 296, 640, 640, 0))
    cm = radial(cx, 190, 220, (90, 230, 170), (18, 98, 98))
    a.glow(cap, (70, 240, 180), radius=26, amt=0.3)
    a.paint(cap, (40, 170, 130), bump=48, spec=0.7, spec_pow=20, rim=(190, 255, 220), rim_amt=0.6, colormap=cm, tex=noise(14, 20, 2), tex_amt=0.1, outline=0.6)
    for (x, y, r) in ((200, 218, 28), (320, 174, 34), (440, 218, 28), (252, 262, 18), (388, 262, 18), (150, 262, 14), (490, 262, 14), (320, 246, 14)):
        sp = M().ell(x, y, r, r * 0.8)
        a.glow(sp, (190, 255, 200), radius=r * 0.7, amt=0.8)
        a.paint(sp, (190, 255, 190), bump=r * 0.5, spec=0.5, emissive=0.7, outline=0.2)
    eye(a, cx - 38, 384, 23, iris=(80, 255, 150), look=(0.08, 0.05))
    eye(a, cx + 38, 384, 23, iris=(80, 255, 150), look=(-0.08, 0.05))
    smile(a, cx, 424, 36, 9, (110, 50, 50), 3.0)
    blush(a, cx - 72, 418, 16, (255, 140, 140), 0.45)
    blush(a, cx + 72, 418, 16, (255, 140, 140), 0.45)
    a.bokeh(22, (150, 255, 200), 2, 7, 0.7, region=(30, 60, 610, 540), blur=1.2)
    a.sparkles(14, (190, 255, 210), (40, 60, 600, 500), 4, 11, 7, seed_off=8)
    a.vignette(0.55); a.grade(sat=1.12)
    return a


# ====================================================================== KRAKENCOR
def krakencor() -> Art:
    a = Art((6, 40, 84), (4, 14, 40), seed=34)
    a.add_light(300, -20, 420, (110, 220, 255), 0.7)
    a.rays((300, -30), (150, 235, 255), n=8, spread=(65, 115), length=800, width=46, amt=0.14)
    # barco hundido al fondo
    hull = M().poly([(60, 470), (110, 420), (250, 410), (300, 440), (320, 520), (60, 540)]).smooth(4)
    a.flat(hull, (16, 52, 82), 0.85, blur=4)
    mast = M().rrect(166, 250, 176, 420, 2)
    a.flat(mast, (16, 52, 82), 0.85, blur=3)
    a.flat(M().poly([(176, 270), (250, 300), (176, 340)]), (16, 52, 82), 0.7, blur=3)
    a.flat(M().poly([(470, 640), (520, 430), (600, 400), (640, 640)]), (10, 36, 62), 0.9, blur=3)
    a.mist(500, (30, 120, 170), 120, 0.35, seed=2)
    a.bokeh(34, (190, 240, 255), 2, 10, 0.45, blur=0.8)
    floor = M().ell(320, 620, 400, 90)
    a.paint(floor, (22, 62, 84), bump=20, spec=0.1, tex=noise(24, 30), tex_amt=0.25, outline=0.0)

    cx = 320
    teal = (28, 150, 176)
    # tentáculos
    tents = [
        [(cx - 60, 340), (cx - 150, 410), (cx - 230, 470), (cx - 262, 560)],
        [(cx - 30, 350), (cx - 90, 440), (cx - 120, 520), (cx - 174, 590)],
        [(cx - 10, 356), (cx - 30, 450), (cx - 22, 540), (cx - 60, 610)],
        [(cx + 10, 356), (cx + 30, 450), (cx + 22, 540), (cx + 60, 610)],
        [(cx + 30, 350), (cx + 90, 440), (cx + 120, 520), (cx + 174, 590)],
        [(cx + 60, 340), (cx + 150, 410), (cx + 230, 470), (cx + 262, 560)],
    ]
    for ti, pts in enumerate(tents):
        tb = M().tube(pts, 62, 8)
        a.paint(tb, teal, bump=18, spec=0.55, spec_pow=20, rim=(130, 255, 240), rim_amt=0.55, tex=noise(8, 40 + ti, 2), tex_amt=0.12, outline=0.6,
                colormap=radial(cx, 380, 300, (60, 200, 210), (20, 80, 130)))
        dense = [(x, y) for x, y in __import__("artkit").catmull(pts, 10)]
        for i in range(2, len(dense) - 2, 3):
            t = i / len(dense)
            w = 62 * (1 - t) + 8 * t
            if w < 14:
                continue
            x, y = dense[i]
            sc = M().ell(x, y, w * 0.2)
            a.paint(sc, (226, 238, 230), bump=2.5, spec=0.4, outline=0.5)
        for i in range(1, len(dense) - 1, 4):
            x, y = dense[i]
            gm = M().ell(x + 5, y - 3, 3.2)
            a.glow(gm, (90, 255, 245), radius=6, amt=1.0)
            a.flat(gm, (200, 255, 250), 0.95)
    # cara / manto
    face = M().ell(cx, 312, 122, 96)
    a.paint(face, (30, 134, 168), bump=40, spec=0.5, rim=(130, 255, 240), rim_amt=0.55, tex=noise(10, 50, 2), tex_amt=0.1, outline=0.6)
    mantle = M().ell(cx, 190, 148, 132)
    a.paint(mantle, (24, 112, 160), bump=56, spec=0.6, spec_pow=20, rim=(130, 245, 255), rim_amt=0.6, tex=noise(12, 51, 2), tex_amt=0.1, outline=0.6)
    # armadura de galeón: tablones curvos que abrazan el manto
    for k, (yb, sag) in enumerate(((150, 30), (196, 36), (242, 30))):
        pts = [(cx + dx, yb + ((dx / 130.0) ** 2) * sag) for dx in range(-140, 141, 20)]
        pl = M().tube(pts, 30, 30, n=4)
        pl.mul(M().ell(cx, 190, 144, 126))
        a.paint(pl, (128, 84, 48), bump=5, spec=0.35, rim=(230, 180, 120), rim_amt=0.5, tex=noise(5, 60 + k, 3), tex_amt=0.35, outline=0.65)
        for dx in range(-110, 111, 44):
            a.flat(M().ell(cx + dx, yb + ((dx / 130.0) ** 2) * sag, 3.4), (220, 180, 100), 0.95)
    port = M().ell(cx, 112, 30)
    a.paint(port, (210, 160, 70), bump=8, spec=0.95, rim=(255, 235, 160), rim_amt=0.5, outline=0.6)
    a.flat(M().ell(cx, 112, 20), (20, 80, 110), 0.95)
    a.glow(M().ell(cx, 112, 14), (100, 255, 245), radius=14, amt=0.9)
    a.flat(M().ell(cx - 5, 107, 6), (200, 255, 255), 0.7)
    rng = random.Random(3)
    for _ in range(18):
        ang = rng.uniform(math.pi, 2 * math.pi)
        rr = rng.uniform(40, 128)
        bx, by = cx + math.cos(ang) * rr, 190 + math.sin(ang) * rr * 0.9 + 20
        br = M().ell(bx, by, rng.uniform(4, 8))
        a.paint(br, (200, 210, 190), bump=2.5, spec=0.3, outline=0.5)
    eye(a, cx - 56, 300, 28, iris=(90, 255, 240), look=(0.1, 0.05))
    eye(a, cx + 56, 300, 28, iris=(90, 255, 240), look=(-0.1, 0.05))
    smile(a, cx, 350, 48, 12, (10, 60, 80), 3.4)
    blush(a, cx - 98, 340, 16, (255, 150, 170), 0.35)
    blush(a, cx + 98, 340, 16, (255, 150, 170), 0.35)
    a.sparkles(10, (160, 255, 250), (40, 60, 600, 540), 4, 10, 6, seed_off=9)
    a.vignette(0.55); a.grade(sat=1.1)
    return a


# ====================================================================== NECRODRAC
def necrodrac() -> Art:
    a = Art((4, 2, 18), (36, 8, 52), seed=39)
    a.stars(110, (0, 0, 640, 320), 1.6, (255, 200, 230))
    # eclipse
    ecl = M().ell(320, 190, 150)
    a.glow(ecl, (255, 80, 170), radius=40, amt=1.0, passes=2)
    corona = M().ell(320, 190, 160)
    corona.sub(M().ell(320, 190, 146))
    a.glow(corona, (255, 160, 220), radius=8, amt=1.3)
    a.flat(ecl, (3, 1, 10), 1.0)
    a.add_light(320, 190, 330, (230, 50, 140), 0.35)
    a.mist(520, (120, 20, 90), 100, 0.5, seed=10)
    a.bokeh(30, (255, 90, 170), 1.5, 5, 0.8, region=(0, 100, 640, 640), blur=0.6)
    ground = M().ell(320, 610, 380, 90)
    a.paint(ground, (30, 10, 40), bump=14, spec=0.1, tex=noise(22, 33), tex_amt=0.3, outline=0.0)
    a.shadow(320, 580, 170, 24, 0.55, 12)

    cx = 320
    purple, vein = (52, 22, 96), (255, 70, 170)
    # alas
    for sx in (-1, 1):
        sh = (cx + sx * 66, 282)
        tips = [(cx + sx * 296, 52), (cx + sx * 310, 190), (cx + sx * 266, 330), (cx + sx * 196, 430)]
        memb = M().poly([sh] + tips + [(cx + sx * 96, 410)]).smooth(3)
        # festoneado inferior
        cutm = M()
        for i in range(len(tips) - 1):
            mx = (tips[i][0] + tips[i + 1][0]) / 2 - sx * 30
            my = (tips[i][1] + tips[i + 1][1]) / 2
            cutm.ell(mx - sx * 4, my + 2, 46, 28)
        a.paint(memb, purple, bump=18, spec=0.4, rim=(255, 120, 200), rim_amt=0.6, tex=noise(14, 70, 2), tex_amt=0.14, outline=0.6,
                colormap=radial(cx + sx * 140, 250, 280, (120, 40, 130), (22, 8, 50)))
        for tp in tips:
            vb = M().tube([sh, ((sh[0] + tp[0]) / 2, (sh[1] + tp[1]) / 2 - 22), tp], 12, 4)
            a.glow(vb, vein, radius=6, amt=0.8)
            a.flat(vb, (70, 28, 98), 1.0)
            a.flat(M().tube([((sh[0] + tp[0]) / 2 * 0 + sh[0], sh[1] - 2), ((sh[0] + tp[0]) / 2, (sh[1] + tp[1]) / 2 - 24), (tp[0], tp[1] - 1)], 2.2, 1.0), (255, 140, 210), 0.8)
            for k in range(3):
                t = 0.3 + k * 0.2
                vx = lerp(sh[0], tp[0], t)
                vy = lerp(sh[1], tp[1], t) - 20 * (1 - abs(t - 0.5) * 2)
                vl = M().tube([(vx, vy), (vx - sx * 10, vy + 40), (vx - sx * 16, vy + 70)], 3, 1)
                a.flat(vl, vein, 0.55)
        claw = M().poly([(cx + sx * 292, 44), (cx + sx * 316, 24), (cx + sx * 306, 76)]).smooth(1)
        a.paint(claw, (230, 210, 230), bump=3, spec=0.9, outline=0.5)
    # cola
    tail = M().tube([(cx + 20, 470), (cx + 130, 520), (cx + 60, 580), (cx - 40, 572), (cx - 110, 540)], 70, 8)
    a.paint(tail, (40, 16, 76), bump=14, spec=0.5, rim=vein, rim_amt=0.55, tex=noise(7, 71, 2), tex_amt=0.25, outline=0.6)
    sp = M().poly([(cx - 110, 540), (cx - 150, 520), (cx - 128, 566)]).smooth(1)
    a.paint(sp, vein, bump=3, spec=0.8, emissive=0.5, outline=0.5)
    # patas
    for sx in (-1, 1):
        leg = M().tube([(cx + sx * 66, 440), (cx + sx * 96, 510), (cx + sx * 78, 560)], 60, 36)
        a.paint(leg, (40, 16, 76), bump=14, spec=0.5, rim=vein, rim_amt=0.5, tex=noise(7, 72, 2), tex_amt=0.25, outline=0.6)
        for k in (-1, 0, 1):
            cl = M().poly([(cx + sx * 78 + k * 18 - 7, 560), (cx + sx * 78 + k * 18 + 7, 560), (cx + sx * 78 + k * 18 + sx * 3, 588)]).smooth(1)
            a.paint(cl, (240, 220, 235), bump=2.5, spec=0.9, outline=0.5)
    # torso
    torso = M().ell(cx, 384, 96, 148)
    a.paint(torso, (38, 14, 74), bump=44, spec=0.55, spec_pow=22, rim=(255, 90, 180), rim_amt=0.7, tex=noise(6, 73, 2), tex_amt=0.28, outline=0.65)
    for k in range(5):
        pl = M().rrect(cx - 40, 306 + k * 26, cx + 40, 324 + k * 26, 8)
        pl.mul(M().ell(cx, 384, 88, 138))
        a.paint(pl, (62, 26, 100), bump=5, spec=0.5, rim=(255, 90, 180), rim_amt=0.45, outline=0.5)
    # núcleo: estrella oscura
    core = M().ell(cx, 352, 34)
    a.glow(core, (255, 70, 170), radius=34, amt=1.3, passes=2)
    cr = M().ell(cx, 352, 38)
    cr.sub(M().ell(cx, 352, 31))
    a.glow(cr, (255, 150, 220), radius=6, amt=1.2)
    a.flat(core, (4, 1, 10), 1.0)
    a.flat(cr, (255, 190, 235), 0.95)
    # cuello y cabeza
    neck = M().tube([(cx, 292), (cx, 250)], 78, 62)
    a.paint(neck, (40, 16, 76), bump=16, spec=0.5, rim=vein, rim_amt=0.5, tex=noise(7, 74, 2), tex_amt=0.25, outline=0.6)
    for sx in (-1, 1):
        hn = M().tube([(cx + sx * 46, 224), (cx + sx * 86, 180), (cx + sx * 96, 120), (cx + sx * 70, 72)], 34, 6)
        a.glow(hn, (255, 80, 170), radius=8, amt=0.4)
        a.paint(hn, (224, 206, 226), bump=7, spec=0.8, rim=(255, 130, 200), rim_amt=0.6, tex=noise(5, 75, 2), tex_amt=0.2, outline=0.6)
        ea = M().poly([(cx + sx * 56, 236), (cx + sx * 120, 232), (cx + sx * 66, 262)]).smooth(2)
        a.paint(ea, (60, 22, 96), bump=5, spec=0.5, rim=vein, rim_amt=0.8, outline=0.5)
    head = M().ell(cx, 220, 66, 70)
    a.paint(head, (46, 18, 84), bump=24, spec=0.7, rim=(255, 100, 190), rim_amt=0.65, tex=noise(6, 76, 2), tex_amt=0.22, outline=0.65)
    snout = M().ell(cx, 262, 44, 32)
    a.paint(snout, (62, 26, 100), bump=14, spec=0.7, rim=(255, 100, 190), rim_amt=0.55, outline=0.6)
    for sx in (-1, 1):
        a.flat(M().ell(cx + sx * 16, 258, 4.5, 3), (255, 60, 150), 0.95)
    for k in range(-3, 4):
        tt = M().poly([(cx + k * 11 - 4, 276), (cx + k * 11 + 4, 276), (cx + k * 11, 288)]).smooth(0.5)
        a.flat(tt, (245, 235, 245), 0.95)
    for sx in (-1, 1):
        eye(a, cx + sx * 33, 208, 15, iris=(255, 60, 140), look=(-sx * 0.05, 0.0), squash=0.8)
        bw = M().poly([(cx + sx * 8, 204), (cx + sx * 58, 176), (cx + sx * 58, 190), (cx + sx * 8, 218)]).smooth(1)
        a.paint(bw, (30, 12, 56), bump=2, spec=0.4, rim=(255, 90, 180), rim_amt=0.8, outline=0.4)
    a.sparkles(16, (255, 130, 200), (40, 60, 600, 560), 4, 11, 7, seed_off=10)
    a.vignette(0.55); a.grade(sat=1.1)
    return a


# ====================================================================== TEMPESTIA
def tempestia() -> Art:
    a = Art((8, 28, 32), (18, 74, 70), seed=48)
    _cloud_bg(a, 9, (18, 48, 56), 0.95, 20, 330, 6)
    a.add_light(130, 90, 280, (120, 255, 200), 0.35)
    a.add_light(520, 420, 300, (60, 200, 170), 0.3)
    lightning(a, (500, 0), (470, 180), (170, 255, 230), 4, 22, seed=3, glow=22)
    lightning(a, (90, 30), (140, 190), (140, 240, 220), 3, 16, seed=4, glow=16)
    rng = random.Random(4)
    rain = M()
    for _ in range(70):
        x, y = rng.uniform(0, 640), rng.uniform(0, 640)
        rain.line((x, y), (x - 8, y + 26), 1.4)
    a.flat(rain, (170, 240, 225), 0.18)
    a.mist(500, (60, 190, 160), 120, 0.4, seed=12)
    a.shadow(320, 580, 140, 18, 0.4, 12)

    cx = 320
    emer = (36, 190, 140)
    # alas (traseras primero)
    for sx in (-1, 1):
        low = M().poly([(cx + sx * 40, 360), (cx + sx * 160, 400), (cx + sx * 220, 500), (cx + sx * 130, 540), (cx + sx * 50, 450)]).smooth(14)
        a.paint(low, (30, 150, 120), bump=16, spec=0.35, rim=(190, 255, 225), rim_amt=0.65, tex=noise(18, 80, 2), tex_amt=0.12, outline=0.55,
                colormap=radial(cx + sx * 130, 440, 160, (90, 230, 170), (14, 90, 80)))
        up = M().poly([(cx + sx * 40, 300), (cx + sx * 150, 160), (cx + sx * 290, 120), (cx + sx * 300, 250), (cx + sx * 220, 380), (cx + sx * 60, 390)]).smooth(16)
        a.glow(up, (80, 255, 200), radius=18, amt=0.25)
        a.paint(up, emer, bump=22, spec=0.4, rim=(200, 255, 230), rim_amt=0.7, tex=noise(16, 81, 2), tex_amt=0.12, outline=0.55,
                colormap=radial(cx + sx * 190, 250, 230, (110, 240, 180), (14, 100, 90)))
        # venas
        for (tx, ty) in ((cx + sx * 280, 140), (cx + sx * 290, 230), (cx + sx * 240, 330), (cx + sx * 160, 190)):
            vn = M().tube([(cx + sx * 50, 326), ((cx + sx * 50 + tx) / 2, (326 + ty) / 2 - 16), (tx, ty)], 5, 1.5)
            a.flat(vn, (20, 100, 90), 0.55)
            a.flat(M().tube([(cx + sx * 50, 324), ((cx + sx * 50 + tx) / 2, (324 + ty) / 2 - 18), (tx, ty - 1)], 1.6, 0.8), (210, 255, 235), 0.45)
        # ocelos
        for (ox, oy, orr) in ((cx + sx * 214, 220, 40), (cx + sx * 152, 452, 24)):
            for rr_, col in ((orr, (16, 80, 80)), (orr * 0.78, (250, 214, 90)), (orr * 0.5, (30, 150, 130)), (orr * 0.26, (230, 255, 240))):
                e = M().ell(ox, oy, rr_)
                a.paint(e, col, bump=rr_ * 0.5, spec=0.6, emissive=0.4 if col[0] > 200 else 0.0, outline=0.3)
            a.glow(M().ell(ox, oy, orr * 0.8), (255, 220, 100), radius=10, amt=0.4)
    # patas
    for sx in (-1, 1):
        for k, (dx, dy) in enumerate(((20, 440), (30, 470))):
            lg = M().tube([(cx + sx * 20, 400 + k * 22), (cx + sx * (dx + 30), dy + 24), (cx + sx * (dx + 44), dy + 60)], 10, 5)
            a.paint(lg, (24, 90, 70), bump=3, spec=0.4, outline=0.5)
    # cuerpo peludo
    body = M().ell(cx, 392, 52, 100)
    a.paint(body, (206, 240, 214), bump=30, spec=0.25, rim=(160, 255, 210), rim_amt=0.55, tex=noise(5, 82, 3), tex_amt=0.3, outline=0.5)
    for k in range(4):
        sg = M().ell(cx, 346 + k * 26, 52 - k * 4, 5)
        a.flat(sg, (40, 150, 120), 0.35, blur=1)
    # cabeza
    head = M().ell(cx, 262, 62, 58)
    a.paint(head, (214, 244, 222), bump=26, spec=0.3, rim=(160, 255, 210), rim_amt=0.55, tex=noise(5, 83, 3), tex_amt=0.3, outline=0.55)
    ruff = M().ell(cx, 304, 54, 26)
    a.paint(ruff, (240, 255, 244), bump=14, spec=0.2, tex=noise(5, 84, 3), tex_amt=0.3, outline=0.0)
    eye(a, cx - 30, 258, 22, iris=(255, 224, 90), look=(0.08, 0.04))
    eye(a, cx + 30, 258, 22, iris=(255, 224, 90), look=(-0.08, 0.04))
    smile(a, cx, 290, 18, 5, (60, 100, 80), 2.4)
    blush(a, cx - 52, 284, 12, (255, 150, 170), 0.4)
    blush(a, cx + 52, 284, 12, (255, 150, 170), 0.4)
    # antenas plumosas
    for sx in (-1, 1):
        base = [(cx + sx * 24, 214), (cx + sx * 56, 160), (cx + sx * 90, 128)]
        an = M().tube(base, 7, 3)
        a.paint(an, (220, 250, 230), bump=2.5, spec=0.3, outline=0.4)
        for k in range(7):
            t = 0.15 + k * 0.12
            bx = lerp(base[0][0], base[2][0], t) + sx * 0
            by = lerp(base[0][1], base[2][1], t)
            ft = M().tube([(bx, by), (bx + sx * 4 + 12 * sx, by - 6 - k * 1.5), (bx + sx * 22, by - 6 + k)], 3, 1)
            a.flat(ft, (210, 250, 225), 0.9)
    # polvo curativo
    a.bokeh(30, (190, 255, 200), 2, 6, 0.8, region=(60, 120, 580, 580), blur=0.8)
    a.sparkles(18, (200, 255, 215), (50, 80, 590, 560), 4, 13, 7, seed_off=11)
    a.vignette(0.5); a.grade(sat=1.12)
    return a
