"""Escenas — «¿Cómo flota un mensaje en unos lentes?» (stheq.ia, motion graphics).

Hilo visual: a través del lente, una persona y un mensaje flotando → la misma persona vista de frente, con lentes limpios → una
palabra escrita en el vidrio se vuelve un borrón → vista desde arriba: patilla, proyector, vidrio y ojo → acercamiento al borde:
de frente sale, inclinada rebota (Fresnel) → la luz avanza en zigzag → los espejos la reparten → rayos paralelos y mensaje a lo
lejos → casi nada sale hacia afuera → vuelta al mensaje flotando (loop). Los números salen de experiment.py.
"""
from __future__ import annotations
import json, math
from pathlib import Path
import numpy as np
import skia
from PIL import Image
from reelforge import config as C
from reelforge import subtitles as SUB
from reelforge.draw import paint, draw_blurred
from reelforge.ease import clamp, lerp, prog, window, pulse, out_back, out_cubic, in_out_cubic
from reelforge import marca as L

TL = None; EP = {}; CUE = {}; CHUNKS = []
_IMG = {}
FADE = 0.26
RES = json.load(open(Path(__file__).parent / "resultados.json"))
CRIT = RES["critico"]; REFL = RES["reflejo"]
linear = lambda u: clamp(u)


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


def poly(P, pts, rgb, a, stroke=None):
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]: p.lineTo(*q)
    p.close(); P.c.drawPath(p, paint(rgb, a, stroke))


def lens_path(cx, cy, s=1.0):
    """Contorno de un lente (forma rectangular redondeada, algo más angosta abajo)."""
    p = skia.Path(); w, h = 440 * s, 330 * s
    p.moveTo(cx - w * 0.78, cy - h); p.lineTo(cx + w * 0.78, cy - h)
    p.cubicTo(cx + w * 1.02, cy - h, cx + w * 1.02, cy - h * 0.6, cx + w * 0.97, cy - h * 0.2)
    p.cubicTo(cx + w * 0.88, cy + h * 0.75, cx + w * 0.7, cy + h, cx + w * 0.4, cy + h)
    p.lineTo(cx - w * 0.4, cy + h)
    p.cubicTo(cx - w * 0.7, cy + h, cx - w * 0.88, cy + h * 0.75, cx - w * 0.97, cy - h * 0.2)
    p.cubicTo(cx - w * 1.02, cy - h * 0.6, cx - w * 1.02, cy - h, cx - w * 0.78, cy - h)
    p.close(); return p


LX, LY = 540, 880


def street(P, t):
    """Lo que hay al otro lado del lente: una persona en la calle."""
    P.line(60, 1165, 1020, 1165, L.DIM, 1, w=5)
    for k, (x, w, h) in enumerate(((150, 150, 420), (310, 110, 300), (800, 130, 350), (955, 150, 470))):
        P.rect(x - w / 2, 1165 - h, x + w / 2, 1165, L.CARD, 1, radius=6)
        for i in range(2):
            for j in range(int(h // 85)):
                P.rect(x - w * 0.3 + i * w * 0.36, 1165 - h + 28 + j * 78, x - w * 0.3 + i * w * 0.36 + w * 0.2, 1165 - h + 66 + j * 78, L.DIM, 0.55 + 0.4 * ((i + j + k) % 2), radius=3)


def person(P, x, y, s, glasses=False, smile=0.6, ymax=2000):
    with P.clip_rect(0, 0, C.W, ymax):
        P.rect(x - 175 * s, y + 200 * s, x + 175 * s, y + 520 * s, L.FG, 1, radius=95 * s)
    L.head(P, x, y, s, smile=smile)
    if glasses:
        for d in (-1, 1):
            r = (x + d * 66 * s - 58 * s, y - 52 * s, x + d * 66 * s + 58 * s, y + 38 * s)
            P.rect(*r, L.WHITE, 0.10, radius=26 * s); P.rect(*r, L.BG, 1, stroke=13 * s, radius=26 * s)
            P.line(x + d * 124 * s, y - 24 * s, x + d * 158 * s, y - 18 * s, L.BG, 1, w=13 * s)
        P.line(x - 10 * s, y - 14 * s, x + 10 * s, y - 14 * s, L.BG, 1, w=13 * s)


def message(P, x, y, a, s=1.0, txt="Llego en 5 min"):
    if a <= 0: return
    with P.layer(a):
        w = P.text_width(txt, 58 * s, C.FONT_BLACK) + 150 * s; h = 112 * s
        P.rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2, L.RED, 0.45, radius=h * 0.4, blur=26 * s)
        P.rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2, L.RED, 1, radius=h * 0.4)
        P.circle(x - w / 2 + 56 * s, y, 24 * s, L.FG, 1); [P.circle(x - w / 2 + (56 + d) * s, y, 4.2 * s, L.RED, 1) for d in (-12, 0, 12)]
        P.text(txt, x + 38 * s, y + 21 * s, 58 * s, L.FG, 1, face=C.FONT_BLACK)


# =============================================================== 1 · a través del lente
def pov(P, t, msg=1.0, dy=0.0):
    P.c.save(); P.c.clipPath(lens_path(LX, LY), doAntiAlias=True)
    street(P, t); person(P, 540, 960 + 3 * math.sin(t * 1.8), 0.78)
    P.c.restore()
    P.c.drawPath(lens_path(LX, LY), paint(L.WHITE, 0.035))
    P.c.drawPath(lens_path(LX, LY), paint(L.FG, 1, 22))
    P.line(100, 700, 40, 690, L.FG, 1, w=22); P.line(980, 700, 1040, 690, L.FG, 1, w=22)
    message(P, 540, 672 + 9 * math.sin(t * 2.2) + dy, msg)


def hook_scene(P, t, a):
    if a <= 0: return
    c = CUE
    flip = prog(t, c["y1"] - 0.15, c["y1"] + 0.4, in_out_cubic)
    with P.layer(a):
        if flip < 1:
            with P.layer(1 - flip): pov(P, t)
        if flip > 0:                                            # la vemos a ella mirarnos: lentes limpios
            with P.layer(flip):
                person(P, 540, 800, 1.25, glasses=True, smile=0.15, ymax=1290)
                u = prog(t, c["nada"] - 0.1, c["nada"] + 0.25)
                for d in (-1, 1):                               # brillo suave sobre los cristales
                    q = (t * 0.6) % 1; x = 540 + d * 84 - 50 + 100 * q
                    P.line(x - 14, 812, x + 14, 764, L.WHITE, 0.5 * math.sin(math.pi * q) * (1 - 0.4 * u), w=7)
            qbadge(P, 850, 640, prog(t, c["como"] - 0.1, c["como"] + 0.3), 74)


# =============================================================== 2 · escrito en el vidrio
def near_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        P.c.save(); P.c.clipPath(lens_path(LX, LY), doAntiAlias=True)
        street(P, t); person(P, 540, 960, 0.78)
        P.c.restore()
        P.c.drawPath(lens_path(LX, LY), paint(L.FG, 1, 22))
        P.line(100, 700, 40, 690, L.FG, 1, w=22); P.line(980, 700, 1040, 690, L.FG, 1, w=22)
        wr = prog(t, c["n0"], c["sirve"] + 0.15, linear); blur = prog(t, c["cerca"] - 0.1, c["borroso"] + 0.35, in_out_cubic)
        sz = 150; w = P.text_width("Llego en 5", sz, C.FONT_BLACK); x0 = 540 - w / 2

        def word(Q):
            Q.c.save(); Q.c.clipRect(skia.Rect(x0 - 200, 480, x0 + w * wr + (400 if wr >= 1 else 0), 1300))
            Q.text("Llego en 5", 540, 830, sz, L.RED, 1, face=C.FONT_BLACK)
            Q.c.restore()
        # borrón de experiment.py: 0,8 veces el tamaño de la letra (disco → sigma ≈ diámetro / 4)
        draw_blurred(P, word, 0.25 * sz * 0.72 * RES["borron_grados"] / RES["letra_grados"] * blur * 1.15)
        if wr < 1:
            px = x0 + w * wr; py = 800 + 26 * math.sin(t * 26)
            P.line(px, py, px + 92, py + 120, L.FG, 1, w=34); P.line(px, py, px + 20, py + 26, L.RED, 1, w=18)


# =============================================================== vista desde arriba (escenas 3, 5, 6, 7 y 8)
# El vidrio es horizontal; el ojo mira hacia arriba (hacia afuera). La luz entra por la derecha y viaja a la izquierda.
G0, G1, GX0, GX1 = 800.0, 868.0, 110.0, 930.0                    # caras y extremos del vidrio
TH = math.radians(48.0)                                          # inclinación (mayor que el ángulo crítico, 41,8°)
ADV = (G1 - G0) * math.tan(TH)                                   # avance por cruce
XS = GX1 - 70                                                    # donde la luz entra al vidrio
EY = 1150.0


def zig():
    """Rayo central: puntos de rebote. Baja en los tramos pares."""
    pts = [(XS, G0)]; x, down = XS, True
    while x - ADV > GX0 + 60:
        x -= ADV; pts.append((x, G1 if down else G0)); down = not down
    return pts


ZIG = zig()
DOWN = [i for i in range(0, len(ZIG) - 1, 2)]                    # tramos que bajan
MIR = [((ZIG[i][0] + ZIG[i + 1][0]) / 2, (G0 + G1) / 2, i) for i in DOWN if 160 < (ZIG[i][0] + ZIG[i + 1][0]) / 2 < 630][:4]
EX = MIR[1][0]                                                  # el ojo queda frente al segundo espejo
TRI = (-14, 0, 14)                                               # cada espejo entrega un haz de rayos paralelos
# espejo que lleva la dirección (−sen, cos) a (0, 1): su normal es la diferencia
_n = np.array([-math.sin(TH), math.cos(TH) - 1.0]); _n /= np.linalg.norm(_n); MT = (-_n[1], _n[0])


def along(u):
    """Punto a la fracción u del zigzag y los vértices recorridos."""
    n = len(ZIG) - 1; f = clamp(u) * n; k = min(int(f), n - 1); r = f - k
    p = (lerp(ZIG[k][0], ZIG[k + 1][0], r), lerp(ZIG[k][1], ZIG[k + 1][1], r))
    return ZIG[:k + 1] + [p]


def ray(P, pts, a, w=9, glow=True, rgb=None):
    if a <= 0 or len(pts) < 2: return
    rgb = rgb or L.RED
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]: p.lineTo(*q)
    if glow: P.c.drawPath(p, paint(rgb, 0.35 * a, w * 2.6, blur=w))
    P.c.drawPath(p, paint(rgb, a, w))


def flow(P, pts, t, a, speed=330, gap=95, r=6):
    """Puntos de luz que corren por el camino."""
    if a <= 0: return
    d = [0.0]
    for p, q in zip(pts, pts[1:]): d.append(d[-1] + math.hypot(q[0] - p[0], q[1] - p[1]))
    s = (t * speed) % gap
    while s < d[-1]:
        k = max(i for i in range(len(d)) if d[i] <= s); k = min(k, len(pts) - 2)
        u = (s - d[k]) / max(1e-6, d[k + 1] - d[k])
        P.circle(lerp(pts[k][0], pts[k + 1][0], u), lerp(pts[k][1], pts[k + 1][1], u), r, L.WHITE, a); s += gap


def eye_top(P, a, focus=0.0):
    """Ojo visto desde arriba: globo, córnea, iris, pupila y retina."""
    if a <= 0: return
    R = 118
    with P.layer(a):
        P.circle(EX, EY, R, L.FG, 1); P.circle(EX, EY, R - 9, L.CARD, 1)
        P.c.drawArc(skia.Rect(EX - 62, EY - R - 26, EX + 62, EY - R + 74), 180, 180, False, paint(L.FG, 1, 9))
        P.line(EX - 78, EY - 82, EX - 44, EY - 92, L.SKIN2, 1, w=16); P.line(EX + 44, EY - 92, EX + 78, EY - 82, L.SKIN2, 1, w=16)
        P.c.drawArc(skia.Rect(EX - R + 9, EY - R + 9, EX + R - 9, EY + R - 9), 60, 60, False, paint(L.GRAY, 1, 11))
        if focus > 0:
            P.circle(EX, EY + R - 14, 20 * out_back(focus), L.RED, 0.45 * focus, blur=9); P.circle(EX, EY + R - 14, 10, L.RED, focus)


def projector(P, a, on, t):
    """Patilla vertical a la derecha y proyector que apunta al vidrio."""
    if a <= 0: return
    with P.layer(a):
        P.rect(XS - 42, 905, XS + 62, 1290, L.CARD, 1, radius=30); P.rect(XS - 42, 905, XS + 62, 1290, L.FG, 1, stroke=7, radius=30)
        k = out_back(on) if on > 0 else 0
        if k > 0:
            P.rect(XS - 26, 950, XS + 46, 1060, L.RED, 0.5 * clamp(on), radius=16, blur=20)
            P.rect(XS - 26, 950, XS + 46, 1060, L.RED, clamp(on), radius=16)
            P.circle(XS + 10, 972, 15, L.WHITE, clamp(on)); P.circle(XS + 10, 972, 7, L.RED, clamp(on))
            for i in range(3): P.line(XS - 10, 1010 + i * 15, XS + 30, 1010 + i * 15, L.WHITE, 0.8 * clamp(on), w=5)


def glass(P, a):
    if a <= 0: return
    P.rect(GX0, G0, GX1, G1, L.WHITE, 0.13 * a, radius=12); P.rect(GX0, G0, GX1, G1, L.FG, a, stroke=6, radius=12)


def mirrors(P, t0, t, a):
    for k, (x, y, _) in enumerate(MIR):
        u = prog(t, t0 + 0.16 * k, t0 + 0.16 * k + 0.35, out_cubic) * a
        h = (G1 - G0) / 2 / abs(MT[1]) * 0.98 * u
        P.line(x - MT[0] * h, y - MT[1] * h, x + MT[0] * h, y + MT[1] * h, L.FG, 0.95 * u, w=7)


def top_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        va = prog(t, c["p0"] - 0.05, c["p0"] + 0.4)
        zoomed = prog(t, c["r0"] - 0.3, c["r0"] + 0.15) * (1 - prog(t, c["v0"] - 0.25, c["v0"] + 0.15))
        far = prog(t, c["paralelos"] - 0.1, c["paralelos"] + 0.4)
        with P.layer(va * (1 - zoomed)):
            glass(P, 1)
            eye_top(P, prog(t, c["p0"], c["p0"] + 0.5), prog(t, c["enfoca"] - 0.15, c["enfoca"] + 0.25))
            projector(P, 1, prog(t, c["proyector"] - 0.15, c["proyector"] + 0.3), t)
            lab = prog(t, c["p0"] + 0.4, c["p0"] + 0.7) * (1 - prog(t, c["v0"], c["v0"] + 0.3))
            P.text("tu ojo", EX, EY + 34, 36, L.FG, lab, face=C.FONT_BOLD); P.text("vidrio", 210, 772, 36, L.GRAY, lab, face=C.FONT_BOLD)
            P.text("patilla", XS - 70, 1240, 36, L.GRAY, lab, face=C.FONT_BOLD, align="right")
            P.text("proyector", XS - 70, 1018, 38, L.RED, prog(t, c["proyector"] - 0.1, c["proyector"] + 0.2) * (1 - prog(t, c["v0"], c["v0"] + 0.3)), face=C.FONT_BLACK, align="right")
            # luz: sube del proyector al vidrio y avanza
            up = prog(t, c["lanza"], c["lanza"] + 0.45, linear)
            run = 0.16 * prog(t, c["lanza"] + 0.45, c["adentro"] + 0.4, linear) + 0.84 * prog(t, c["avanza"] - 0.1, c["ojo"] + 0.25, linear)
            src = [(XS + 10, 948), (XS + 10, lerp(948, G0 + 6, up))]
            if up > 0: ray(P, src, 1, 10)
            # cada espejo se lleva una parte: el rayo se adelgaza
            on = lambda k: prog(t, c["desvia"] - 0.15 + 0.22 * k, c["desvia"] + 0.25 + 0.22 * k, linear)
            path = along(run) if run > 0 else []
            if path:
                ray(P, [(XS + 10, G0 + 6)] + path, 1, 9)
                flow(P, path, t, prog(t, c["ojo"], c["ojo"] + 0.3))
            mirrors(P, c["espejos"] - 0.2, t, 1)
            P.text("espejos", MIR[0][0] + 40, 772, 40, L.FG, prog(t, c["espejos"], c["espejos"] + 0.3) * (1 - prog(t, c["l0"], c["l0"] + 0.3)), face=C.FONT_BLACK, align="right")
            for k, (x, y, _) in enumerate(MIR):
                u = on(k)
                if u <= 0: continue
                inside = abs(x - EX) < 5
                for d in TRI:
                    y0 = y + d * MT[1] / MT[0]                            # punto del espejo a esa altura
                    end = EY - 96 if inside else 1235
                    pts = [(x + d, y0), (x + d, lerp(y0, end, u))]
                    ray(P, pts, 0.95 if inside else 0.38, 6 if inside else 4, glow=inside)
                    if u >= 1: flow(P, pts, t + 0.1 * k, 0.9 if inside else 0.35, gap=80, r=4.5)
                    if inside and u >= 1:                                 # la lente del ojo junta los rayos en la retina
                        f = prog(t, c["paralelos"], c["enfoca"] + 0.1, linear)
                        if f > 0: ray(P, [(x + d, end), (lerp(x + d, EX, f), lerp(end, EY + 104, f))], 0.95, 5)
            # rayos prolongados hacia atrás: el mensaje parece estar lejos
            if far > 0:
                fade = 1 - prog(t, c["f0"], c["f0"] + 0.4)
                for d in TRI:
                    if True:
                        x = EX + d; pp = paint(L.GRAY, 0.9 * far * fade, 5); pp.setPathEffect(skia.DashPathEffect.Make([14, 14], 0))
                        q = skia.Path(); q.moveTo(x, G0 - 12); q.lineTo(x, lerp(G0 - 12, 640, far)); P.c.drawPath(q, pp)
                fl = prog(t, c["flotar"] - 0.35, c["flotar"] + 0.25)
                message(P, EX, lerp(700, 570, out_cubic(fl)) + 6 * math.sin(t * 2.2), fl * fade, 0.86)
            # hacia afuera: apenas un hilo
            lk = prog(t, c["afuera"] - 0.1, c["afuera"] + 0.4)
            if t > c["f0"]:
                fa = prog(t, c["f0"], c["f0"] + 0.4)
                with P.layer(fa): person(P, EX, 545, 0.34, smile=0.1, ymax=690)
                if lk > 0: ray(P, [(EX, G0 - 6), (EX, lerp(G0 - 6, 706, lk))], 0.6, 2.5, glow=False)
                P.text("2 %", 760, 660, 150 * (0.7 + 0.3 * out_back(prog(t, c["dos"] - 0.1, c["dos"] + 0.3))), L.RED, prog(t, c["dos"] - 0.1, c["dos"] + 0.15), face=C.FONT_BLACK)
                P.text("hacia afuera", 760, 722, 38, L.FG, prog(t, c["dos"] + 0.2, c["dos"] + 0.5), face=C.FONT_BOLD)
        if zoomed > 0:
            with P.layer(zoomed): edge(P, t)


# =============================================================== 4 · acercamiento al borde del vidrio
def edge(P, t):
    """Rayo dentro del vidrio que choca con el borde: refracción y reflexión según la inclinación."""
    c = CUE
    yb = 760; xb = 540
    P.rect(60, yb, 1020, 1290, L.WHITE, 0.11, radius=0); P.line(60, yb, 1020, yb, L.FG, 1, w=8)
    P.text("aire", 100, yb - 34, 42, L.GRAY, 1, face=C.FONT_BOLD, align="left"); P.text("vidrio", 100, yb + 68, 42, L.FG, 0.85, face=C.FONT_BOLD, align="left")
    ang = lerp(9, 56, prog(t, c["pero"] - 0.05, c["inclinada"] + 0.45, in_out_cubic)); q = math.radians(ang)
    on = prog(t, c["choca"] - 0.35, c["choca"] + 0.1, linear)
    Lr = 520 / max(0.62, math.cos(q)) if ang < 45 else 640
    Lr = min(Lr, 500 / math.cos(q))
    sx, sy = xb + Lr * math.sin(q), yb + Lr * math.cos(q)
    if on <= 0:
        qbadge(P, 540, 1010, prog(t, c["escapa"] - 0.1, c["escapa"] + 0.2) * (1 - prog(t, c["choca"] - 0.5, c["choca"] - 0.3)), 88); return
    P.line(xb, yb - 190, xb, yb + 190, L.DIM, 0.9, w=4)
    pts = [(sx, sy), (lerp(sx, xb, on), lerp(sy, yb, on))]
    P.c.save(); P.c.clipRect(skia.Rect(60, 480, 1020, 1290))
    try: _edge_rays(P, t, pts, ang, q, on, xb, yb, Lr)
    finally: P.c.restore()


def _edge_rays(P, t, pts, ang, q, on, xb, yb, Lr):
    c = CUE
    ray(P, pts, 1, 14)
    if on < 1: return
    flow(P, pts, t, 0.95, speed=420, gap=120, r=8)
    r = float(np.interp(ang, np.arange(len(REFL)), REFL)); g = prog(t, c["choca"] + 0.1, c["choca"] + 0.45, linear)
    s = 1.5 * math.sin(q)
    if s < 1:                                                    # sale, desviado según la ley de Snell
        tt = math.asin(s); k = 285 / max(0.55, math.cos(tt))
        out = [(xb, yb), (xb - k * math.sin(tt) * g, yb - k * math.cos(tt) * g)]
        ray(P, out, 1 - r, 13); flow(P, out, t, 0.9 * (1 - r) * g, speed=420, gap=120, r=8)
    if r > 0.03:                                                 # rebota
        back = [(xb, yb), (xb - Lr * math.sin(q) * g, yb + Lr * math.cos(q) * g)]
        ray(P, back, max(0.12, r) if r < 1 else 1, 14); flow(P, back, t, r, speed=420, gap=120, r=8)
    P.text("sale", 640, 560, 74, L.FG, prog(t, c["sale"] - 0.1, c["sale"] + 0.15) * (1 - prog(t, c["pero"], c["pero"] + 0.3)), face=C.FONT_BLACK, align="left")
    P.text("rebota", 540, 640, 92, L.RED, prog(t, c["rebota"] - 0.1, c["rebota"] + 0.2), face=C.FONT_BLACK)
    P.circle(xb, yb, 90 * prog(t, c["rebota"], c["rebota"] + 0.4), L.RED, 1 - prog(t, c["rebota"], c["rebota"] + 0.45), stroke=8)


# =============================================================== 9 · cierre (loop)
def close_scene(P, t, a):
    if a <= 0: return
    c = CUE
    tb = t - c["end"]
    with P.layer(a):
        pov(P, tb, 1)
        u = prog(t, c["rebotando"] - 0.25, c["vidrio"] + 0.2, linear); f = 1 - prog(t, c["end"] - 0.5, c["end"] - 0.12)
        if u > 0 and f > 0:                                      # la luz corre por el lente, desde la patilla hasta el mensaje
            n = 7; pts = [(lerp(955, 540, k / n), 740 + (34 if k % 2 else -34)) for k in range(n + 1)]
            m = u * n; k = min(int(m), n - 1); q = pts[:k + 1] + [(lerp(pts[k][0], pts[k + 1][0], m - k), lerp(pts[k][1], pts[k + 1][1], m - k))]
            ray(P, q, f, 10); flow(P, q, t, f, gap=70)


def setup(tl, data, episode):
    global TL, EP, CHUNKS, CUE
    TL, EP = tl, episode
    CUE = dict(
        y1=T("hook", "Y"), nada=T("hook", "nada"), como=T("hook", "Cómo"),
        n0=T("cerca"), sirve=T("cerca", "sirve"), cerca=T("cerca", "cerca"), borroso=T("cerca", "borroso"),
        p0=T("patilla"), proyector=T("patilla", "proyector"), lanza=T("patilla", "lanza"), adentro=T("patilla", "adentro"),
        r0=T("rebota"), escapa=T("rebota", "escapa"), choca=T("rebota", "choca"), sale=T("rebota", "sale"), pero=T("rebota", "Pero"),
        inclinada=T("rebota", "inclinada"), rebota=T("rebota", "rebota"),
        v0=T("viaja"), avanza=T("viaja", "avanza"), ojo=T("viaja", "ojo"),
        e0=T("espejos"), espejos=T("espejos", "espejos"), desvia=T("espejos", "desvía"), resto=T("espejos", "resto"),
        l0=T("lejos"), paralelos=T("lejos", "paralelos"), enfoca=T("lejos", "enfoca"), flotar=T("lejos", "flotar"),
        f0=T("frente"), afuera=T("frente", "afuera"), dos=T("frente", "2%"),
        k0=T("cierre"), rebotando=T("cierre", "rebotando"), vidrio=T("cierre", "vidrio"), end=tl.duration)
    CHUNKS = tl.chunks(SUB.measure, max_words=4)


SEQ = (("n0", "hook", hook_scene), ("p0", "n0", near_scene), ("k0", "p0", top_scene), (None, "k0", close_scene))


def compose(P, t):
    c = CUE
    for end, ini, fn in SEQ:
        t0 = -1 if ini == "hook" else c[ini] - 0.04
        t1 = c[end] + 0.04 if end else c["end"] + 1
        fn(P, t, window(t, t0, t1, 0.01 if ini == "hook" else FADE, FADE if end else 0.01))


def draw_frame(P, t):
    c = CUE
    L.background(P, t, glow=0.5 * pulse(t, c["rebota"] - 0.1, 1.2) + 0.5 * pulse(t, c["flotar"] - 0.1, 1.2) + 0.4 * pulse(t, c["dos"] - 0.1, 1.2))
    compose(P, t)
    L.vignette(P, 0.5)
    header(P)
    L.sub_band(P)
    SUB.draw(P, CHUNKS, t, **L.SUB_COLORS)


def draw_cover(P, t=0.0):
    L.background(P, 1.0, glow=0.6)
    with P.transform(0, 230, 1.0): pov(P, 0.0)
    lines = ["¿CÓMO FLOTA", "UN MENSAJE", "EN UNOS LENTES?"]
    s1 = min(124, min(124 * 920 / P.text_width(l, 124, C.FONT_BLACK) for l in lines))
    for k, l in enumerate(lines):
        P.text(l, 540, 440 + k * 122, s1, L.RED if k == 0 else L.FG, 1, face=C.FONT_BLACK)
    L.vignette(P, 0.4)
    header(P)


def sfx_cues(tl):
    c = CUE
    return [(0.05, "ding", 0.3), (c["y1"], "whoosh", 0.3), (c["como"], "pop", 0.35), (c["n0"], "whoosh", 0.25), (c["borroso"], "whoosh_down", 0.35),
            (c["p0"], "whoosh", 0.3), (c["proyector"], "pop", 0.4), (c["lanza"], "tick", 0.35), (c["escapa"], "pop", 0.3), (c["choca"], "tick", 0.35),
            (c["sale"], "whoosh", 0.25), (c["rebota"], "ding", 0.4), (c["avanza"], "tick", 0.35), (c["avanza"] + 0.5, "tick", 0.3), (c["avanza"] + 1.0, "tick", 0.3),
            (c["ojo"], "pop", 0.3), (c["espejos"], "pop", 0.3), (c["desvia"], "whoosh", 0.25), (c["desvia"] + 0.66, "tick", 0.3),
            (c["enfoca"], "pop", 0.3), (c["flotar"], "ding", 0.4), (c["dos"], "pop", 0.4), (c["k0"], "whoosh", 0.3), (c["rebotando"], "tick", 0.35), (c["vidrio"], "ding", 0.35)]


def music_kw(tl):
    c = CUE
    return {"arp_from": c["p0"], "pulse": (c["v0"], c["k0"]), "quiet": [(c["borroso"] + 0.3, c["p0"])]}
