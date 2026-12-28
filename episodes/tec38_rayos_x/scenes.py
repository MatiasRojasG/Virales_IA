"""Escenas — «¿Cómo se fotografía un hueso sin abrir la mano?» (stheq.ia, motion graphics).

Hilo visual: una mano y un marco que la recorre mostrando los huesos → calendario de 1895 y el «?» que se vuelve «X» → la mano en
corte: la luz de la linterna rebota y se pierde → los rayos X la cruzan derecho → átomos de carne y de hueso → 20 rayos contra
cada bloque (pasan 9 y 1) → el detector junta fotones y aparece la radiografía → es una sombra → reloj de 3 horas → la mano y
el marco del inicio (loop). La radiografía y los porcentajes salen de experiment.py.
"""
from __future__ import annotations
import math, random
from pathlib import Path
import numpy as np
import skia
from PIL import Image
from reelforge import config as C
from reelforge import subtitles as SUB
from reelforge.draw import paint
from reelforge.ease import clamp, lerp, prog, window, pulse, out_back, out_cubic, in_out_cubic
from reelforge import marca as L

TL = None; EP = {}; CUE = {}; CHUNKS = []
_IMG = {}
FADE = 0.26
linear = lambda u: clamp(u)
_Z = np.load(Path(__file__).parent / "mano.npz")


def _im(a):
    if a.ndim == 2: a = np.dstack([a, a, a, np.full_like(a, 255)])
    return skia.Image.fromarray(np.ascontiguousarray(a), colorType=skia.kRGBA_8888_ColorType, copy=True)


def _pre(a):                                    # alfa premultiplicado
    a = a.astype(np.float32); a[..., :3] *= a[..., 3:] / 255; return a.astype(np.uint8)


SKINIM = _im(_pre(_Z["piel"])); XR = _im(_Z["final"]); STG = [_im(e) for e in _Z["etapas"]]


def T(beat, word=None, which=0, end=False):
    return TL.t(beat, word, which, end)


def header(P, a=1.0):
    if "logo" not in _IMG:
        im = Image.open(C.ROOT / "assets" / "marca" / "logo_blanco.png").convert("RGBA")
        h = 44; w = round(im.width * h / im.height)
        im = im.resize((w * 2, h * 2), Image.LANCZOS)
        _IMG["logo"] = (skia.Image.fromarray(np.array(im), colorType=skia.kRGBA_8888_ColorType), w, h)
    img, w, h = _IMG["logo"]
    P.img(img, 64, 256, 64 + w, 256 + h, a, nearest=False)
    P.text(L.NAME, 64 + w + 18, 288, 26, L.FG, 0.85 * a, face=C.FONT_BOLD, align="left", tracking=1.5)
    P.text(EP.get("fecha", ""), 1016, 288, 24, L.FG, 0.7 * a, face=C.FONT_SEMI, align="right", tracking=2)


def qbadge(P, x, y, a, s0=46):
    if a <= 0: return
    s = out_back(clamp(a))
    P.circle(x, y, s0 * s, L.RED, a)
    P.text("?", x, y + s0 * 0.5 * s, s0 * 1.5 * s, L.FG, a, face=C.FONT_BLACK)



# =============================================================== mano y radiografía
HR = (230, 470, 850, 1303)                      # rectángulo de la mano (640×860 → 620×833)


def hand_scan(P, t0, a=1.0):
    """Mano de piel con un marco que sube y baja mostrando los huesos. t0 = tiempo (periodo 4 s)."""
    if a <= 0: return
    x0, y0, x1, y1 = HR
    with P.layer(a):
        P.img(SKINIM, x0, y0, x1, y1, 1, nearest=False)
        cy = 850 - 170 * math.sin(2 * math.pi * t0 / 4.0 + 0.5); h = 175
        fx0, fx1 = 170, 910
        P.rect(fx0, cy - h, fx1, cy + h, L.BG, 1, radius=26)
        with P.clip_rect(fx0 + 4, cy - h + 4, fx1 - 4, cy + h - 4):
            P.img(XR, x0, y0, x1, y1, 1, nearest=False)
        P.rect(fx0, cy - h, fx1, cy + h, L.FG, 1, stroke=9, radius=26)
        P.rect(fx1 - 20, cy - 46, fx1 + 26, cy + 46, L.FG, 1, radius=16)
        P.circle(fx1 + 4, cy, 10, L.RED, 0.6 + 0.4 * math.sin(t0 * 2 * math.pi))


def hook_scene(P, t, a):
    if a <= 0: return
    hand_scan(P, t, a)
    k = prog(t, CUE["hueso"] - 0.15, CUE["hueso"] + 0.3)
    if k > 0:
        with P.layer(a): qbadge(P, 245, 560, k, 62)


# =============================================================== 1895 → X
def hist_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        u = prog(t, c["sabia"] - 0.25, c["sabia"] + 0.35, in_out_cubic)
        # calendario
        cx, cy = 540, lerp(800, 640, u); s = lerp(1.0, 0.62, u)
        with P.transform(s=s, cx=cx, cy=cy):
            P.rect(cx - 270, cy - 270, cx + 270, cy + 290, L.FG, 1, radius=38)
            P.rect(cx - 270, cy - 270, cx + 270, cy - 130, L.RED, 1, radius=38); P.rect(cx - 270, cy - 180, cx + 270, cy - 130, L.RED, 1)
            for d in (-130, 130): P.line(cx + d, cy - 310, cx + d, cy - 235, L.GRAY, 1, w=24)
            P.text("DICIEMBRE", cx, cy - 160, 62, L.FG, 1, face=C.FONT_BLACK, tracking=2)
            v = prog(t, c["h0"], c["h0"] + 0.45); n = int(round(lerp(20, 28, v)))
            P.text(str(n), cx, cy + 100, 250, L.BG, 1, face=C.FONT_BLACK)
            y = prog(t, c["anio"] - 0.1, c["anio"] + 0.3)
            P.text("1895", cx, cy + 235, 104, L.RED, y, face=C.FONT_BLACK)
        # rayos que salen de un tubo hacia una incógnita
        r = prog(t, c["rayos"] - 0.2, c["rayos"] + 0.3) * (1 - u)
        for k in range(14):
            q = (t * 0.8 + k * 0.37) % 1; g = k * math.tau / 14
            P.line(540 + math.cos(g) * lerp(400, 470, q), 800 + math.sin(g) * lerp(400, 470, q), 540 + math.cos(g) * lerp(425, 500, q), 800 + math.sin(g) * lerp(425, 500, q), L.RED, r * math.sin(math.pi * q), w=8)
        if u > 0:
            w = prog(t, c["equis"] - 0.05, c["equis"] + 0.35)
            y0 = 1075
            for k in range(9):
                q = (t * 0.9 + k / 9) % 1; g = k * math.tau / 9 + 0.2
                P.line(540 + math.cos(g) * lerp(165, 230, q), y0 + math.sin(g) * lerp(165, 230, q), 540 + math.cos(g) * lerp(185, 260, q), y0 + math.sin(g) * lerp(185, 260, q), L.RED, u * math.sin(math.pi * q), w=8)
            P.circle(540, y0, 150, L.CARD, u); P.circle(540, y0, 150, L.FG, u, stroke=7)
            P.text("?", 540, y0 + 72 * (1 - w) + 0, 200 * (1 - w) + 1, L.FG, u * (1 - w), face=C.FONT_BLACK)
            if w > 0:
                z = 82 * out_back(w)
                P.line(540 - z, y0 - z, 540 + z, y0 + z, L.RED, w, w=34); P.line(540 + z, y0 - z, 540 - z, y0 + z, L.RED, w, w=34)


# =============================================================== corte de la mano
SX, SY, RXX, RYY = 540, 870, 330, 125
BONES = [(330, 868, 44), (468, 858, 50), (612, 858, 50), (748, 868, 44)]
DET = 1200


def section(P, a=1.0, bone=1.0):
    P.c.drawOval(skia.Rect(SX - RXX, SY - RYY, SX + RXX, SY + RYY), paint(L.SKIN2, a))
    P.c.drawOval(skia.Rect(SX - RXX + 12, SY - RYY + 12, SX + RXX - 12, SY + RYY - 12), paint(L.SKIN, a))
    for x, y, r in BONES:
        P.circle(x, y, r, L.FG, a * bone); P.circle(x, y, r * 0.5, L.GRAY, 0.55 * a * bone)


def inside(x, y): return ((x - SX) / RXX) ** 2 + ((y - SY) / RYY) ** 2 < 1


def _walks():
    rnd = random.Random(5); out = []
    for k in range(34):
        x = 540 + rnd.uniform(-150, 150); y = SY - RYY * math.sqrt(1 - ((x - SX) / RXX) ** 2) + 2
        pts = [(540 + (x - 540) * 0.35, 628), (x, y)]; g = math.pi / 2
        for _ in range(16):
            g += rnd.gauss(0, 1.15); st = rnd.uniform(26, 52)
            n = (pts[-1][0] + math.cos(g) * st, pts[-1][1] + math.sin(g) * st)
            if any(math.hypot(n[0] - bx, n[1] - by) < br for bx, by, br in BONES): g += math.pi * 0.8; continue
            pts.append(n)
            if not inside(*n):
                pts.append((n[0] + math.cos(g) * 60, n[1] + math.sin(g) * 60)); break
        d = np.r_[0, np.cumsum([math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:])])]
        out.append((pts, d))
    return out


WALKS = _walks()


def trail(P, pts, d, s0, s1, rgb, a, w):
    s0, s1 = max(0, s0), min(d[-1], s1)
    if s1 <= s0: return
    f = lambda s: (float(np.interp(s, d, [p[0] for p in pts])), float(np.interp(s, d, [p[1] for p in pts])))
    p = skia.Path(); p.moveTo(*f(s0))
    for k, q in enumerate(d):
        if s0 < q < s1: p.lineTo(*pts[k])
    p.lineTo(*f(s1)); P.c.drawPath(p, paint(rgb, a, w))


def torch(P, a):
    P.rect(496, 455, 584, 560, L.GRAY, a, radius=14); P.rect(525, 490, 555, 515, L.RED, a, radius=8)
    p = skia.Path(); p.moveTo(496, 556); p.lineTo(584, 556); p.lineTo(628, 618); p.lineTo(452, 618); p.close()
    P.c.drawPath(p, paint(L.FG, a)); P.rect(452, 612, 628, 630, L.GRAY, a, radius=6)


def tube(P, a, on=0.0):
    P.rect(380, 462, 700, 568, L.FG, a, radius=30); P.circle(440, 515, 15, L.RED, a); P.circle(440, 515, 34, L.RED, 0.5 * a * on, blur=14)
    P.text("X", 560, 545, 82, L.BG, a, face=C.FONT_BLACK)
    p = skia.Path(); p.moveTo(440, 566); p.lineTo(640, 566); p.lineTo(690, 622); p.lineTo(390, 622); p.close(); P.c.drawPath(p, paint(L.GRAY, a))


# rayos X deterministas: posición de entrada y punto donde se detienen (None = pasa)
def _rays():
    rnd = random.Random(11); out = []
    for k in range(400):
        x = 235 + (k * 0.618034 % 1) * 610; yb = next(((y, r) for bx, y, r in BONES if abs(x - bx) < r * 0.93), None)
        stop = None; u = rnd.random(); h = RYY * math.sqrt(max(0, 1 - ((x - SX) / RXX) ** 2))
        if yb and u < 0.88: stop = yb[0] - yb[1] * 0.6 + rnd.random() * yb[1] * 0.8
        elif not yb and u < 0.42 and h > 30: stop = SY - h + rnd.random() * 2 * h
        out.append((x, stop))
    return out


RAYS = _rays()


def xrays(P, t, t0, t1, a=1.0, rate=26, v=1500.0, y0=625, hits=True):
    """Lluvia de rayos entre t0 y t1."""
    for k in range(int(max(0, (t - t0) * rate)) + 1):
        tb = t0 + k / rate
        if tb > t1 or tb > t: break
        x, stop = RAYS[k % 400]; end = stop if stop else DET
        s = (t - tb) * v; y = y0 + s; xs = 540 + (x - 540) * 0.45
        X = lambda yy: lerp(xs, x, clamp((yy - y0) / 120))
        if y - 60 < end:
            yb, ya = min(y, end), max(y0, y - 75)
            P.line(X(ya), ya, X(yb), yb, L.RED, a, w=6)
        elif hits:
            q = (s - (end - y0) - 60) / v / 0.35
            if q < 1: P.circle(x, end, (6 + 20 * q) if stop else 6 + 8 * q, L.RED if stop else L.FG, (1 - q) * a, stroke=5 if stop else None)


def plate(P, a):
    P.rect(190, DET, 890, DET + 46, L.CARD, a, radius=12); P.rect(190, DET, 890, DET + 46, L.FG, a, stroke=5, radius=12)


def wave(P, x0, x1, y, lam, amp, t, rgb, a, w):
    if a <= 0: return
    p = skia.Path()
    n = int((x1 - x0) / 2)
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n; yy = y + amp * math.sin(2 * math.pi * (x / lam - t * 1.2)); p.lineTo(x, yy) if i else p.moveTo(x, yy)
    P.c.drawPath(p, paint(rgb, a, w))


def torch_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        torch(P, 1); section(P, 1, 1 - 0.72 * prog(t, c["pierde"] - 0.5, c["pierde"] + 0.2))
        t0 = c["luz"] - 0.35
        g = prog(t, c["rebota"] - 0.2, c["pierde"])
        with P.layer(1):
            P.circle(540, SY, 250, L.FG, 0.16 * g, blur=70)
        for k, (pts, d) in enumerate(WALKS):
            tb = t0 + k * 0.075
            while tb < t:
                s = (t - tb) * 620
                trail(P, pts, d, s - 90, s, L.FG, 0.95, 5.5); tb += 2.55
        q = prog(t, c["pierde"], c["pierde"] + 0.35)
        plate(P, 1)
        P.rect(200, DET + 9, 880, DET + 37, L.FG, 0.32 * g, radius=8, blur=6)
        qbadge(P, 540, DET + 23, q, 44)


def xray_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        w = prog(t, c["x0"], c["x0"] + 0.3) * (1 - prog(t, c["muchos"] - 0.45, c["muchos"] - 0.15))
        if w > 0:                                            # las dos ondas
            wave(P, 130, 950, 640, 330, 62, t, L.GRAY, w, 9); P.text("luz de linterna", 540, 780, 44, L.GRAY, w, face=C.FONT_BOLD)
            m = w * prog(t, c["luz2"] - 0.1, c["luz2"] + 0.3)
            wave(P, 130, 950, 990, lerp(330, 22, prog(t, c["pero"] - 0.1, c["miles"] + 0.3, in_out_cubic)), 62, t, L.RED, m, 7)
            P.text("rayos X", 540, 1130, 52, L.FG, m, face=C.FONT_BOLD)
        b = prog(t, c["muchos"] - 0.4, c["muchos"] - 0.05)
        if b > 0:
            with P.layer(b):
                tube(P, 1, 1); section(P); plate(P, 1)
                xrays(P, t, c["muchos"] - 0.15, c["f0"], 1)
                d = prog(t, c["ve"] - 0.1, c["ve"] + 0.3)
                for x, y, r in BONES: P.circle(x, y, r + 12 + 5 * math.sin(t * 6), L.RED, d, stroke=8)


# =============================================================== carne contra hueso: átomos y 20 rayos
BL = [(110, 500), (580, 970)]; BY0, BY1 = 690, 960
PASS = [{1, 3, 4, 7, 9, 12, 14, 16, 18}, {11}]


def _atoms():
    rnd = random.Random(2); out = []
    for i, (x0, x1) in enumerate(BL):
        pts = []; tries = 0
        # carne: átomos chicos. hueso (mitad inferior del bloque derecho): además, calcio
        big = [(x0 + 50 + 72.5 * c + (36 if r % 2 else 0), 858 + 62 * r) for r in range(2) for c in range(5 if r == 0 else 4)] if i else []
        while len(pts) < 85 and tries < 6000:
            tries += 1; x, y, r = rnd.uniform(x0 + 16, x1 - 16), rnd.uniform(BY0 + 16, BY1 - 16), rnd.choice((7, 8, 10))
            if all(math.hypot(x - a, y - b) > r + s + 5 for a, b, s in pts) and all(math.hypot(x - a, y - b) > r + 31 for a, b in big): pts.append((x, y, r))
        out.append((pts, big))
    return out


ATOMS = _atoms()


def block_ray(P, i, k, s, a=1.0, passes=None):
    """Un rayo k (0–19) sobre el bloque i, a los s segundos."""
    x0, x1 = BL[i]; x = x0 + 22 + (x1 - x0 - 44) * k / 19
    ok = (k in PASS[i]) if passes is None else passes
    if ok: end = 1130
    elif i == 0: end = BY0 + 30 + (k * 97 % 230)
    else: end = (838 + (k * 53 % 95)) if k % 4 else BY0 + 40 + k * 4
    y = 490 + s * 1100
    if s < 0: return 0
    if y - 70 < end:
        P.line(x, max(490, y - 80), x, min(y, end), L.RED, a, w=6)
    elif not ok:
        q = (y - 70 - end) / 1100 / 0.4
        if q < 1: P.circle(x, end, 7 + 22 * q, L.RED, a * (1 - q), stroke=6)
        P.circle(x, end, 7, L.RED, a * 0.9)
    return 1 if ok and y - 70 >= end else 0


def blocks_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        u = [1.0, prog(t, c["f0"], c["f0"] + 0.4)]
        ca = prog(t, c["calcio"] - 0.15, c["calcio"] + 0.35)
        for i, (x0, x1) in enumerate(BL):
            P.rect(x0, BY0, x1, BY1, L.SKIN2, 1, radius=22)
            if i: 
                with P.clip_rect(x0, 822, x1, BY1): P.rect(x0, BY0, x1, BY1, L.FG, 1, radius=22)
            pts, big = ATOMS[i]
            for x, y, r in pts: P.circle(x + 1.5 * math.sin(t * 5 + x), y + 1.5 * math.cos(t * 5 + y), r, L.GRAY if i and y > 822 else L.SKIN, 0.9)
            for k, (x, y) in enumerate(big):
                s = 31 * out_back(clamp(ca * 1.6 - k * 0.06))
                if s <= 0: continue
                P.circle(x, y, s, L.BG, 1); P.text("Ca", x, y + s * .36, s * 1.0, L.FG, 1, face=C.FONT_BLACK)
        P.text("carne", 305, BY1 + 62, 42, L.FG, 1, face=C.FONT_BOLD); P.text("carne + hueso", 768, BY1 + 62, 42, L.FG, u[1], face=C.FONT_BOLD)
        dm = prog(t, c["k0"] + 0.5, c["carne"])                              # medidas: 2 cm y 1 cm
        for x, y0, y1, lab, sd in ((72, BY0, BY1, "2 cm", 1), (1006, 822, BY1, "1 cm", -1)):
            al = dm if sd > 0 else prog(t, c["uno1"] - 0.6, c["uno1"] - 0.1)
            P.line(x, y0 + 6, x, y1 - 6, L.FG, al, w=5)
            for y in (y0 + 6, y1 - 6): P.line(x - 10, y, x + 10, y, L.FG, al, w=5)
            P.text(lab, x + (38 if sd > 0 else -36) - (0 if sd > 0 else 0), y0 - 22, 36, L.FG, al, face=C.FONT_BOLD) if sd > 0 else P.text(lab, x, BY1 + 62, 36, L.FG, al, face=C.FONT_BOLD)
        # lluvia continua mientras se explica el calcio
        tk = c["k0"] - 0.1
        for i in (0, 1):
            for n in range(80):
                tb = c["f0"] + 0.25 + n / 14 + i * 0.03
                if tb > min(t, tk - 0.75): break
                k = (n * 7 + 3 * i) % 20; block_ray(P, i, k, t - tb, 1 - prog(t, tk - 0.3, tk))
        # conteo: 20 rayos por bloque
        for i, tt in ((0, c["carne"] - 0.35), (1, c["uno1"] - 0.25)):
            if t < tt: continue
            d = 0.055 if i == 0 else 0.065
            n = sum(block_ray(P, i, k, t - tt - j * d) for j, k in enumerate([(m * 7) % 20 for m in range(20)]))
            x = 305 if i == 0 else 775; v = prog(t, tt, tt + 0.3); hot = prog(t, c["mitad"] if i == 0 else c["veinte"], (c["mitad"] if i == 0 else c["veinte"]) + 0.3)
            for k in range(20):
                P.circle(x - 171 + 38 * (k % 10), 1105 + 38 * (k // 10), 12, L.RED if k < n else L.DIM, v)
            P.text(f"{n} de 20", x, 1262 + 0, 76 + 8 * math.sin(math.pi * hot), L.FG, v, face=C.FONT_BLACK)


# =============================================================== detector e imagen
def film(P, y0, h, idx, a=1.0, glow=0.0):
    """Radiografía en un marco; idx = etapa (0–7, con mezcla) o 8 = final."""
    w = h * 640 / 860; x0 = 540 - w / 2
    if glow > 0: P.rect(x0 - 8, y0 - 8, x0 + w + 8, y0 + h + 8, L.FG, 0.35 * glow * a, radius=26, blur=34)
    P.rect(x0 - 12, y0 - 12, x0 + w + 12, y0 + h + 12, L.BG, a, radius=22)
    k = int(clamp(idx, 0, 7.999)); f = clamp(idx - k); seq = STG + [XR]
    P.img(seq[k], x0, y0, x0 + w, y0 + h, a, nearest=False)
    if f > 0: P.img(seq[k + 1], x0, y0, x0 + w, y0 + h, a * f, nearest=False)
    P.rect(x0 - 12, y0 - 12, x0 + w + 12, y0 + h + 12, L.FG, a, stroke=7, radius=22)
    return x0, w


def det_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        v = prog(t, c["espera"] + 0.15, c["donde"], in_out_cubic)          # del corte a la placa vista de frente
        if v < 1:
            with P.layer(1 - v):
                tube(P, 1, 1); section(P); plate(P, 1)
                e = prog(t, c["det"] - 0.15, c["det"] + 0.25)
                P.rect(190, DET, 890, DET + 46, L.RED, e * (0.65 + 0.35 * math.sin(t * 9)), stroke=10, radius=12)
                xrays(P, t, c["d0"] - 1.2, c["d0"] + 9, 1)
        if v > 0:
            idx = lerp(0, 5.0, prog(t, c["donde"] - 0.2, c["blanco"] + 0.2, linear)) + 3.0 * prog(t, c["blanco"], c["s0"] + 0.2, in_out_cubic)
            x0, w = film(P, 490, 790, idx, v)
            o = prog(t, c["oscuro"] - 0.2, c["oscuro"] + 0.15) * (1 - prog(t, c["blanco"] - 0.5, c["blanco"] - 0.25))
            b = prog(t, c["blanco"] - 0.2, c["blanco"] + 0.15) * (1 - prog(t, c["s0"] - 0.1, c["s0"] + 0.2))
            fx = lambda px: x0 + w * px / 640; fy = lambda py: 490 + 790 * py / 860
            for al, (px, py) in ((o, (440, 100)), (b, (316, 350))):
                if al > 0: P.circle(fx(px), fy(py), 58 * out_back(al), L.RED, al, stroke=10)


def shadow_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        film(P, 490, 790, 8, 1, prog(t, c["sombra"] - 0.1, c["sombra"] + 0.4))
        k = prog(t, c["sombra"] - 0.45, c["sombra"] + 0.35, in_out_cubic)     # la mano se levanta y deja su sombra
        h0 = prog(t, c["s0"], c["s0"] + 0.35)
        w = 790 * 640 / 860
        al = h0 * (1 - prog(t, c["sombra"] + 0.1, c["sombra"] + 0.6))
        if al > 0:
            with P.transform(tx=30 * k, ty=-70 * k, s=1 + 0.10 * k, cx=540, cy=885):
                P.img(SKINIM, 540 - w / 2, 490, 540 + w / 2, 1280, al, nearest=False)


# =============================================================== dosis
def dose_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        m = prog(t, c["equivale"] - 0.2, c["equivale"] + 0.4, in_out_cubic)
        with P.transform(tx=0, ty=lerp(0, -185, m), s=lerp(1, 0.52, m), cx=540, cy=885): film(P, 520, 730, 8)
        if m > 0:
            cx, cy, R = 540, 1090, 165
            P.circle(cx, cy, R, L.CARD, m); 
            u = prog(t, c["menos"] - 0.1, c["horas"] + 0.35, in_out_cubic)
            P.c.drawArc(skia.Rect(cx - R, cy - R, cx + R, cy + R), -90, 90 * u, True, paint(L.RED, m))
            P.circle(cx, cy, R, L.FG, m, stroke=9)
            for k in range(12):
                g = k * math.pi / 6; P.line(cx + math.cos(g) * R * .84, cy + math.sin(g) * R * .84, cx + math.cos(g) * R * .92, cy + math.sin(g) * R * .92, L.FG, m, w=6)
            g = math.radians(-90 + 90 * u); P.line(cx, cy, cx + math.cos(g) * R * .52, cy + math.sin(g) * R * .52, L.FG, m, w=15)
            g = math.radians(-90 + 1080 * u); P.line(cx, cy, cx + math.cos(g) * R * .76, cy + math.sin(g) * R * .76, L.FG, m, w=9)
            P.circle(cx, cy, 13, L.FG, m)
            P.text("< 3 h", 860, cy + 30, 84, L.FG, prog(t, c["tres"] - 0.05, c["tres"] + 0.3), face=C.FONT_BLACK)
            r = prog(t, c["ambiente"] - 0.5, c["ambiente"])                     # radiación natural: cielo y suelo
            for k in range(22):
                q = (t * 0.45 + k * 0.381) % 1; x = 95 + k * 11.5
                P.line(x, 860 + 400 * q, x, 885 + 400 * q, L.GRAY, r * math.sin(math.pi * q), w=6)


def close_scene(P, t, a):
    if a <= 0: return
    c = CUE
    hand_scan(P, t - c["end"], a)
    k = prog(t, c["no"] - 0.05, c["no"] + 0.35) * (1 - prog(t, c["end"] - 0.4, c["end"] - 0.1))
    if k > 0:
        cy = 850 - 170 * math.sin(2 * math.pi * (t - c["end"]) / 4.0 + 0.5)
        with P.layer(a): P.rect(170, cy - 175, 910, cy + 175, L.RED, k, stroke=13, radius=26)


def setup(tl, data, episode):
    global TL, EP, CHUNKS, CUE
    TL, EP = tl, episode
    CUE = dict(
        hueso=T("hook", "hueso"), h0=T("historia"), anio=T("historia", "1895"), rayos=T("historia", "rayos"), sabia=T("historia", "No"), equis=T("historia", "equis"),
        l0=T("linterna"), luz=T("linterna", "luz"), rebota=T("linterna", "rebota"), pierde=T("linterna", "pierde"),
        x0=T("rayo"), luz2=T("rayo", "rayos"), pero=T("rayo", "pero"), miles=T("rayo", "miles"), muchos=T("rayo", "muchos"),
        ve=T("duda", "hueso"),
        f0=T("freno"), calcio=T("freno", "calcio"), atrapan=T("freno", "atrapan"),
        k0=T("calculo"), carne=T("calculo", "carne"), mitad=T("calculo", "mitad"), uno1=T("calculo", "hueso"), veinte=T("calculo", "veinte"),
        d0=T("detector"), espera=T("detector", "espera"), det=T("detector", "detector"), donde=T("detector", "Donde"), oscuro=T("detector", "oscuro"), blanco=T("detector", "blanco"),
        s0=T("sombra"), sombra=T("sombra", "sombra"),
        z0=T("dosis"), equivale=T("dosis", "equivale"), menos=T("dosis", "menos"), tres=T("dosis", "tres"), horas=T("dosis", "horas"), ambiente=T("dosis", "ambiente"),
        c0=T("cierre"), no=T("cierre", "no"), end=tl.duration)
    CHUNKS = tl.chunks(SUB.measure, max_words=4)


SEQ = (("h0", "hook", hook_scene), ("l0", "h0", hist_scene), ("x0", "l0", torch_scene), ("f0", "x0", xray_scene), ("d0", "f0", blocks_scene),
       ("s0", "d0", det_scene), ("z0", "s0", shadow_scene), ("c0", "z0", dose_scene), (None, "c0", close_scene))


def compose(P, t):
    c = CUE
    for end, ini, fn in SEQ:
        t0 = -1 if ini == "hook" else c[ini] - 0.04
        t1 = c[end] + 0.04 if end else c["end"] + 1
        fn(P, t, window(t, t0, t1, 0.01 if ini == "hook" else FADE, FADE if end else 0.01))


def draw_frame(P, t):
    c = CUE
    L.background(P, t, glow=0.5 * pulse(t, c["equis"] - 0.1, 1.2) + 0.5 * pulse(t, c["sombra"] - 0.1, 1.2))
    compose(P, t)
    L.vignette(P, 0.5)
    header(P)
    L.sub_band(P)
    SUB.draw(P, CHUNKS, t, **L.SUB_COLORS)


def draw_cover(P, t=0.0):
    L.background(P, 1.0, glow=0.6)
    with P.transform(0, 330, 1.0): hand_scan(P, 0.35)
    lines = ["¿CÓMO SE VE", "UN HUESO", "SIN ABRIRTE?"]
    s1 = min(124, min(124 * 920 / P.text_width(l, 124, C.FONT_BLACK) for l in lines))
    for k, l in enumerate(lines):
        P.text(l, 540, 450 + k * 128, s1, L.RED if k == 1 else L.FG, 1, face=C.FONT_BLACK)
    L.vignette(P, 0.4)
    header(P)


def sfx_cues(tl):
    c = CUE
    return [(c["hueso"], "pop", 0.35), (c["h0"], "whoosh", 0.3), (c["anio"], "pop", 0.35), (c["sabia"], "whoosh", 0.25), (c["equis"], "ding", 0.4),
            (c["l0"], "tick", 0.4), (c["rebota"], "tick", 0.3), (c["pierde"], "pop_low", 0.4),
            (c["x0"], "whoosh", 0.3), (c["miles"], "pop", 0.35), (c["muchos"] - 0.2, "whoosh", 0.3), (c["ve"], "pop", 0.35),
            (c["f0"], "whoosh", 0.25), (c["calcio"], "pop", 0.35), (c["atrapan"], "tick", 0.35),
            (c["mitad"], "pop", 0.35), (c["veinte"], "ding", 0.4),
            (c["d0"], "whoosh", 0.25), (c["oscuro"], "tick", 0.4), (c["blanco"], "tick", 0.4), (c["sombra"], "ding", 0.45),
            (c["equivale"], "whoosh", 0.25), (c["tres"], "pop", 0.35), (c["c0"], "whoosh", 0.25), (c["no"], "pop_low", 0.35)]


def music_kw(tl):
    c = CUE
    return {"arp_from": c["f0"], "pulse": (c["d0"], c["z0"]), "quiet": [(c["ve"] + 0.3, c["f0"])]}
