"""Escenas — «¿Cómo sabe un robot dónde va a caer la pluma?» (stheq.ia, motion graphics).

Hilo visual: peloteo robot–humano con marcador → la pluma cruza y su velocidad se parte a la mitad en barras → la cancha de
lado: una pelota dibuja una curva pareja y la pluma se desploma → el robot persigue la pluma y llega tarde → otro robot mira
los primeros puntos, abre un abanico de caminos y lo cierra con cada imagen → la espera → el brazo contra la pluma → los tres
sets → sabe dónde cae, pero no alcanza → peloteo del inicio (loop). El vuelo y los abanicos salen de experiment.py.
"""
from __future__ import annotations
import json, math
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
FL = 1225                        # piso
K = 70.0                         # px por metro en la cancha de lado
RES = json.load(open(Path(__file__).parent / "resultados.json"))
TR = np.array(RES["traj"]); DT = RES["dt"]; TF = (len(TR) - 1) * DT
APEX = int(np.argmax(TR[:, 1])); XL = float(TR[-1, 0])
STAGES = [RES["stages"][k] for k in ("4", "8", "16", "30")]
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


def curve(P, pts, rgb, a, w=5, dash=None):
    if len(pts) < 2 or a <= 0: return
    p = skia.Path(); p.moveTo(float(pts[0][0]), float(pts[0][1]))
    for q in pts[1:]: p.lineTo(float(q[0]), float(q[1]))
    pp = paint(rgb, a, w)
    if dash: pp.setPathEffect(skia.DashPathEffect.Make(list(dash), 0))
    P.c.drawPath(p, pp)


# =============================================================== piezas
def shuttle(P, x, y, ang, s=1.0, a=1.0):
    """Pluma: el corcho va adelante, en la dirección de vuelo `ang` (grados)."""
    if a <= 0: return
    with P.layer(a):
        with P.transform(rot=ang, cx=x, cy=y):
            poly(P, [(x + 8 * s, y - 11 * s), (x + 8 * s, y + 11 * s), (x - 46 * s, y + 31 * s), (x - 46 * s, y - 31 * s)], L.FG, 0.92)
            for k in (-2, -1, 0, 1, 2):
                P.line(x + 6 * s, y + k * 4 * s, x - 45 * s, y + k * 12.5 * s, L.GRAY, 1, w=2.2 * s)
            P.line(x - 17 * s, y - 20 * s, x - 17 * s, y + 20 * s, L.GRAY, 1, w=2.6 * s)
            P.circle(x + 11 * s, y, 12.5 * s, L.RED, 1)


def racket(P, x, y, ang, r):
    """Raqueta desde la mano (x, y); ang en grados, r = largo."""
    q = math.radians(ang); ux, uy = math.cos(q), math.sin(q)
    P.line(x, y, x + ux * r * 0.6, y + uy * r * 0.6, L.FG, 1, w=max(3, r * 0.045))
    P.line(x, y, x + ux * r * 0.2, y + uy * r * 0.2, L.RED, 1, w=max(5, r * 0.09))
    cx, cy = x + ux * r * 0.82, y + uy * r * 0.82
    with P.transform(rot=ang, cx=cx, cy=cy):
        a, b = r * 0.25, r * 0.19
        box = skia.Rect(cx - a, cy - b, cx + a, cy + b)
        P.c.drawOval(box, paint(L.FG, 0.10))
        for k in (-2, -1, 0, 1, 2):
            f = math.sqrt(1 - (k / 3) ** 2)
            P.line(cx + a * k / 3, cy - b * f, cx + a * k / 3, cy + b * f, L.GRAY, 0.8, w=max(1, r * 0.008))
            P.line(cx - a * f, cy + b * k / 3, cx + a * f, cy + b * k / 3, L.GRAY, 0.8, w=max(1, r * 0.008))
        P.c.drawOval(box, paint(L.FG, 1, max(3, r * 0.04)))


def human(P, x, y, H, swing=0.0, a=1.0, t=0.0):
    """Jugador (mira a la derecha). swing 0 = brazo atrás, 1 = brazo adelante."""
    if a <= 0: return
    w = H * 0.075; b = H * 0.008 * math.sin(t * 5)
    hip, sh = (x, y - H * 0.47 + b), (x + H * 0.02, y - H * 0.77 + b)
    with P.layer(a):
        for kx, fx in ((-0.12, -0.17), (0.13, 0.15)):
            P.line(hip[0], hip[1], x + kx * H, y - H * 0.25, L.SKIN2, 1, w=w); P.line(x + kx * H, y - H * 0.25, x + fx * H, y - 6, L.SKIN2, 1, w=w * 0.85)
            P.line(x + fx * H - 4, y - H * 0.02, x + fx * H + H * 0.06, y - H * 0.02, L.FG, 1, w=w * 0.6)
        P.line(hip[0], hip[1] - H * 0.02, sh[0], sh[1] + H * 0.03, L.RED, 1, w=H * 0.17)
        P.line(sh[0], sh[1] + H * 0.03, x + H * 0.17, y - H * 0.62, L.SKIN, 1, w=w * 0.8)
        L.head(P, sh[0] + H * 0.01, y - H * 0.905 + b, H * 0.00046)
        q = math.radians(lerp(-140, -38, swing))
        el = (sh[0] + math.cos(q) * H * 0.16, sh[1] + math.sin(q) * H * 0.16)
        q2 = math.radians(lerp(-120, -30, swing)); hd = (el[0] + math.cos(q2) * H * 0.15, el[1] + math.sin(q2) * H * 0.15)
        P.line(sh[0], sh[1], el[0], el[1], L.SKIN, 1, w=w * 0.9); P.line(el[0], el[1], hd[0], hd[1], L.SKIN, 1, w=w * 0.75)
        racket(P, hd[0], hd[1], lerp(-125, -18, swing), H * 0.40)
        P.circle(hd[0], hd[1], w * 0.55, L.SKIN, 1)


def robot(P, x, y, H, swing=0.0, a=1.0, roll=0.0):
    """Robot con ruedas (mira a la izquierda)."""
    if a <= 0: return
    with P.layer(a):
        P.rect(x - H * 0.21, y - H * 0.20, x + H * 0.21, y - H * 0.06, L.CARD, 1, radius=H * 0.035)
        P.rect(x - H * 0.21, y - H * 0.20, x + H * 0.21, y - H * 0.06, L.FG, 1, stroke=max(2.5, H * 0.011), radius=H * 0.035)
        for d in (-1, 1):
            wx, wy, r = x + d * H * 0.135, y - H * 0.055, H * 0.055
            P.circle(wx, wy, r, L.BG, 1); P.circle(wx, wy, r, L.FG, 1, stroke=max(2.5, H * 0.014))
            for k in range(3):
                q = roll / r + k * math.pi / 3
                P.line(wx - math.cos(q) * r * 0.7, wy - math.sin(q) * r * 0.7, wx + math.cos(q) * r * 0.7, wy + math.sin(q) * r * 0.7, L.GRAY, 1, w=max(1.5, H * 0.006))
        P.line(x + H * 0.04, y - H * 0.20, x + H * 0.04, y - H * 0.60, L.GRAY, 1, w=H * 0.085, cap="butt")
        P.rect(x - H * 0.045, y - H * 0.76, x + H * 0.125, y - H * 0.60, L.FG, 1, radius=H * 0.035)
        P.circle(x + H * 0.0, y - H * 0.68, H * 0.026, L.RED, 1); P.circle(x + H * 0.0, y - H * 0.68, H * 0.045, L.RED, 0.35, blur=H * 0.02)
        sx, sy = x + H * 0.04, y - H * 0.50
        q = math.radians(lerp(-32, -142, swing)); el = (sx + math.cos(q) * H * 0.21, sy + math.sin(q) * H * 0.21)
        q2 = math.radians(lerp(-65, -152, swing)); hd = (el[0] + math.cos(q2) * H * 0.19, el[1] + math.sin(q2) * H * 0.19)
        P.line(sx, sy, el[0], el[1], L.FG, 1, w=H * 0.05); P.line(el[0], el[1], hd[0], hd[1], L.FG, 1, w=H * 0.04)
        for jx, jy, r in ((sx, sy, 0.04), (*el, 0.034)):
            P.circle(jx, jy, H * r, L.DIM, 1); P.circle(jx, jy, H * r, L.FG, 1, stroke=max(2, H * 0.009))
        racket(P, hd[0], hd[1], lerp(-84, -162, swing), H * 0.40)


def quad(P, x, y, H, swing=0.0, a=1.0, walk=0.0, look=0.0):
    """Robot de cuatro patas con brazo y raqueta (mira a la izquierda)."""
    if a <= 0: return
    with P.layer(a):
        by = y - H * 0.42
        for k, dx in enumerate((-0.27, -0.19, 0.19, 0.27)):
            s = math.sin(walk + k * math.pi / 2 * 1.0) * H * 0.045
            lift = max(0, math.cos(walk + k * math.pi / 2)) * H * 0.03 if walk else 0
            col = L.GRAY if k % 2 else L.FG
            kx, ky = x + dx * H + H * 0.06, y - H * 0.21
            P.line(x + dx * H, by, kx, ky, col, 1, w=H * 0.055); P.line(kx, ky, x + dx * H + s, y - H * 0.02 - lift, col, 1, w=H * 0.042)
            P.circle(x + dx * H + s, y - H * 0.025 - lift, H * 0.026, L.DIM, 1)
        P.rect(x - H * 0.36, by - H * 0.11, x + H * 0.36, by + H * 0.06, L.CARD, 1, radius=H * 0.05)
        P.rect(x - H * 0.36, by - H * 0.11, x + H * 0.36, by + H * 0.06, L.FG, 1, stroke=max(2.5, H * 0.012), radius=H * 0.05)
        P.rect(x - H * 0.40, by - H * 0.085, x - H * 0.33, by + H * 0.005, L.FG, 1, radius=H * 0.015)
        P.circle(x - H * 0.385, by - H * 0.04, H * 0.026, L.RED, 1); P.circle(x - H * 0.385, by - H * 0.04, H * 0.06, L.RED, 0.25 + 0.5 * look, blur=H * 0.03)
        sx, sy = x - H * 0.02, by - H * 0.13
        q = math.radians(lerp(-40, -125, swing)); el = (sx + math.cos(q) * H * 0.2, sy + math.sin(q) * H * 0.2)
        q2 = math.radians(lerp(-80, -120, swing)); hd = (el[0] + math.cos(q2) * H * 0.17, el[1] + math.sin(q2) * H * 0.17)
        P.line(sx, sy, el[0], el[1], L.FG, 1, w=H * 0.055); P.line(el[0], el[1], hd[0], hd[1], L.FG, 1, w=H * 0.042)
        for jx, jy, r in ((sx, sy, 0.05), (*el, 0.038)):
            P.circle(jx, jy, H * r, L.DIM, 1); P.circle(jx, jy, H * r, L.FG, 1, stroke=max(2, H * 0.01))
        racket(P, hd[0], hd[1], lerp(-70, -110, swing), H * 0.42)


# =============================================================== cancha
def X(x): return 540 + (x - 6.7) * K
def Y(y): return FL - K * y


def court(P, a=1.0, scale=1.0):
    P.line(X(0) - 6, FL + 3, X(13.4) + 6, FL + 3, L.FG, a, w=6)
    top = FL - 1.55 * K * 1.15
    P.line(540, FL, 540, top, L.FG, a, w=6)
    P.line(540, top + 4, 540, top + 40, L.RED, a, w=10, cap="butt")


def at(tt):
    """Estado de la pluma en el segundo tt del vuelo simulado → (px, py, ángulo)."""
    i = clamp(tt / DT, 0, len(TR) - 1.001); k = int(i); s = TR[k] + (TR[k + 1] - TR[k]) * (i - k)
    return X(s[0]), Y(s[1]), math.degrees(math.atan2(-s[3], s[2]))


def path_px(tt, t0=0.0):
    i0, i1 = int(t0 / DT), int(clamp(tt / DT, 0, len(TR) - 1))
    return [(X(s[0]), Y(s[1])) for s in TR[i0:i1 + 1:3]] + ([at(tt)[:2]] if tt > t0 else [])


def landing(P, x, a, t, r=34, rgb=None):
    if a <= 0: return
    rgb = rgb or L.RED
    u = (t * 1.1) % 1
    for rr, aa in ((r, 1.0), (r * (1 + 0.8 * u), 0.6 * (1 - u))):
        P.c.drawOval(skia.Rect(x - rr, FL + 3 - rr * 0.32, x + rr, FL + 3 + rr * 0.32), paint(rgb, a * aa, 6))


# =============================================================== 1 · peloteo
PER = 1.15                                   # duración de cada cruce
HX, RX_, HF = 235, 825, 440
SWH, SWR = 0.80, 0.70                        # giro de cada raqueta en el momento del golpe


def head_h(sw):
    H = HF; x, y = HX + H * 0.02, FL - H * 0.77
    for q, l in ((lerp(-140, -38, sw), 0.16), (lerp(-120, -30, sw), 0.15), (lerp(-125, -18, sw), 0.40 * 0.82)):
        x += math.cos(math.radians(q)) * H * l; y += math.sin(math.radians(q)) * H * l
    return x, y


def head_r(sw):
    H = HF; x, y = RX_ + H * 0.04, FL - H * 0.50
    for q, l in ((lerp(-32, -142, sw), 0.21), (lerp(-65, -152, sw), 0.19), (lerp(-84, -162, sw), 0.40 * 0.82)):
        x += math.cos(math.radians(q)) * H * l; y += math.sin(math.radians(q)) * H * l
    return x, y


_h, _r = head_h(SWH), head_r(SWR)
HIT_H, HIT_R = (_h[0] + 14, _h[1]), (_r[0] - 14, _r[1])


def rally_state(ph):
    """ph en cruces. Par: humano→robot; impar: robot→humano."""
    n = math.floor(ph); u = ph - n
    right = n % 2 == 0
    v = 1 - (1 - u) ** 1.7                   # sale rápido y se frena
    a, b = (HIT_H, HIT_R) if right else (HIT_R, HIT_H)
    x = lerp(a[0], b[0], v); y = lerp(a[1], b[1], v) - 4 * 42 * v * (1 - v)
    dx = b[0] - a[0]; dy = (b[1] - a[1]) - 4 * 42 * (1 - 2 * v)
    near = lambda k: max(0.0, 1 - abs(ph - k) / 0.24)
    hits = [k for k in (n, n + 1)]
    sh = max(near(k) for k in hits if k % 2 == 0); sr = max(near(k) for k in hits if k % 2)
    return x, y, math.degrees(math.atan2(dy, dx)), SWH * in_out_cubic(sh), SWR * in_out_cubic(sr)


def big_net(P):
    P.line(60, FL + 3, 1020, FL + 3, L.FG, 1, w=7)
    top = FL - HF * 0.84
    for k in range(9): P.line(532, top + 12 + k * 17, 548, top + 12 + k * 17, L.GRAY, 0.9, w=3)
    P.line(540, FL, 540, top, L.FG, 1, w=8); P.line(540, top, 540, top + 12, L.RED, 1, w=20, cap="butt")


def board(P, r, h, a=1.0, hot=0.0):
    if a <= 0: return
    with P.layer(a):
        for x, lab, v, win in ((330, "ROBOT", r, True), (750, "HUMANO", h, False)):
            P.rect(x - 175, 450, x + 175, 578, L.CARD, 1, radius=26)
            if win and hot > 0: P.rect(x - 175, 450, x + 175, 578, L.RED, hot, radius=26)
            P.text(lab, x - 150, 526, 32, L.FG, 0.9, face=C.FONT_BOLD, align="left", tracking=1)
            P.text(str(int(round(v))), x + 98, 549, 98, L.FG, 1, face=C.FONT_BLACK)


def rally(P, t, ph, tail=True):
    big_net(P)
    x, y, ang, sh, sr = rally_state(ph)
    human(P, HX, FL, HF, sh, 1, t); robot(P, RX_, FL, HF, sr)
    if tail:
        n = math.floor(ph)
        for k in range(10, 0, -1):
            q = ph - 0.022 * k
            if q < n: continue
            tx, ty, *_ = rally_state(q); P.circle(tx, ty, 9 * (1 - k / 12), L.FG, 0.28 * (1 - k / 11))
    shuttle(P, x, y, ang, 0.92)
    return x, y


PH0 = 0.42


def hook_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        u = prog(t, 0.3, c["s21"] + 0.35, in_out_cubic)
        board(P, lerp(15, 21, u), lerp(2, 4, u), 1, prog(t, c["s21"] - 0.1, c["s21"] + 0.3))
        x, y = rally(P, t, PH0 + t / PER)
        qbadge(P, x, y + 92, prog(t, c["caer"] - 0.2, c["caer"] + 0.25), 40)


# =============================================================== 2 · 500 → 250 → 125
def speed_scene(P, t, a):
    if a <= 0: return
    c = CUE
    xs = [190, 420, 650, 880]; hs = [440, 220, 110, 55]; lab = ["500", "250", "125", "63"]; ds = ["0 m", "3,35 m", "6,7 m", "10 m"]
    tk = [c["frena"], c["mitad"], c["mitad"] + 0.65, c["mitad"] + 1.45]
    with P.layer(a):
        P.line(100, 1200, 970, 1200, L.FG, 1, w=6)
        # llegada de la pluma al primer punto y viaje: cada tramo tarda más
        if t < tk[0]:
            sx = lerp(-80, xs[0], prog(t, c["r0"], c["r0"] + 0.5))
        else:
            sx = xs[0]
            for k in range(3): sx += (xs[k + 1] - xs[k]) * prog(t, tk[k], tk[k + 1], linear)
        for k in range(4):
            t0 = c["quinientos"] - 1.3 if k == 0 else tk[k] - 0.05
            u = prog(t, t0, t0 + (1.45 if k == 0 else 0.35))
            if u <= 0: continue
            red = L.RED if k == 0 else L.FG
            P.rect(xs[k] - 74, 1197 - hs[k] * u, xs[k] + 74, 1197, red, 1, radius=10)
            P.text(lab[k] if k else str(int(round(500 * u))), xs[k], 1197 - hs[k] * u - 24, 74 if k == 0 else 62, L.FG, u, face=C.FONT_BLACK)
            P.text(ds[k], xs[k], 1250, 32, L.GRAY, u, face=C.FONT_BOLD)
        P.text("km/h", xs[0], 1197 - 390, 38, L.FG, prog(t, c["quinientos"] + 0.3, c["quinientos"] + 0.7), face=C.FONT_BOLD)
        # aire que la frena
        air = prog(t, c["aire"] - 0.2, c["aire"] + 0.2)
        for k in range(5):
            q = (t * 1.7 + k * 0.21) % 1
            P.line(sx + 190 - 120 * q, 520 + k * 32, sx + 150 - 120 * q, 520 + k * 32, L.GRAY, air * math.sin(math.pi * q), w=5)
        sp = 1 if t < c["quinientos"] + 0.8 else 0.25
        for k in range(3): P.line(sx - 90, 555 + k * 28, sx - 90 - 130 * sp, 555 + k * 28, L.GRAY, 0.7 * (1 - prog(t, tk[1], tk[2])), w=5)
        shuttle(P, sx, 584 + 5 * math.sin(t * 7), 0, 1.7)


# =============================================================== 3 · sube y se desploma
def fall_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        court(P)
        x0, y0 = TR[0, 0], TR[0, 1]
        n = 60; h = 5.4                                                       # pelota: curva pareja, misma caída
        ball = []
        for i in range(n + 1):
            u = i / n; ball.append((X(lerp(x0, XL, u)), Y(lerp(y0, 0, u) + 4 * h * u * (1 - u))))
        ub = prog(t, c["vuela"], c["pelota"] + 0.75, linear); m = int(ub * n)
        dim = 1 - 0.45 * prog(t, c["sube"] - 0.3, c["sube"])
        curve(P, ball[:m + 1], L.GRAY, 0.9 * dim, 6, (4, 16))
        P.circle(*ball[m], 20, L.GRAY, dim * prog(t, c["f0"], c["vuela"]))
        P.text("pelota", 470, Y(5.0) + 20, 38, L.GRAY, dim * prog(t, c["pelota"], c["pelota"] + 0.3), face=C.FONT_BOLD)
        if t > c["sube"] - 0.05:
            ta = APEX * DT
            tt = ta * prog(t, c["sube"], c["pronto"] - 0.05, out_cubic) if t < c["pronto"] else ta + (TF - ta) * prog(t, c["pronto"] - 0.05, c["desploma"] + 0.6, lambda u: clamp(u) ** 1.5)
            curve(P, path_px(min(tt, ta)), L.FG, 1, 8)
            if tt > ta: curve(P, path_px(tt, ta), L.RED, 1, 9)
            px, py, ang = at(tt); shuttle(P, px, py, ang, 0.95)
            P.text("pluma", 700, Y(9.0) - 34, 40, L.FG, prog(t, c["sube"] + 0.4, c["sube"] + 0.7), face=C.FONT_BOLD, align="right")
        landing(P, X(XL), prog(t, c["desploma"] + 0.55, c["desploma"] + 0.8), t)


# =============================================================== 4 · perseguirla = llegar tarde
CHASE = []


def make_chase():
    """Robot que corre hacia donde está la pluma ahora (velocidad limitada)."""
    x = 10.4; v = 0.0; out = []
    for i in range(len(TR)):
        d = max(7.9, TR[i, 0]) - x
        vt = max(-1.9, min(0.8, 5 * d)); v += max(-9 * DT, min(9 * DT, vt - v)); x += v * DT; out.append(x)
    return out


def late_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        court(P)
        tt = clamp(t - c["t0"], 0, TF) * TF / (c["tarde"] + 0.35 - c["t0"]); tt = min(tt, TF)
        i = int(clamp(tt / DT, 0, len(TR) - 1)); rx = CHASE[i]
        px, py, ang = at(tt)
        curve(P, path_px(tt), L.FG, 0.45, 5)
        P.line(px, py + 40, px, FL - 6, L.GRAY, 0.75 * (1 - prog(t, c["tarde"], c["tarde"] + 0.3)), w=4)        # «donde está ahora»
        P.circle(px, FL + 3, 10, L.GRAY, 0.9)
        robot(P, X(rx), FL, 225, 0.15 + 0.5 * prog(t, c["tarde"], c["tarde"] + 0.4), roll=X(rx))
        shuttle(P, px, py - (14 if tt >= TF else 0), ang, 0.95)
        k = prog(t, c["tarde"] + 0.3, c["tarde"] + 0.6)
        if k > 0:
            s = 34 * out_back(k); cx, cy = X(XL) + 6, FL - 130
            P.line(cx - s, cy - s, cx + s, cy + s, L.RED, k, w=16); P.line(cx + s, cy - s, cx - s, cy + s, L.RED, k, w=16)


# =============================================================== 5 · el otro robot
def trick_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        qbadge(P, 540, 850, prog(t, c["entonces"] - 0.1, c["entonces"] + 0.25) * (1 - prog(t, c["un"] - 0.3, c["un"])), 110)
        u = prog(t, c["un"] - 0.25, c["un"] + 0.75)
        if u > 0:
            x = lerp(1400, 560, u)
            P.line(60, 1198, 1020, 1198, L.FG, u, w=7)
            quad(P, x, 1195, 640, 0.5 + 0.5 * math.sin((t - c["un"]) * 2.6), min(1, u * 2), walk=(1 - u) * 14, look=0.5 + 0.5 * math.sin(t * 5))
            P.text("ETH Zúrich", 540, 1268, 40, L.GRAY, prog(t, c["zurich"] - 0.2, c["zurich"] + 0.2), face=C.FONT_BOLD)


# =============================================================== 6–7 · predecir y esperar
QX0 = 9.6


def predict_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        court(P)
        steps = [c["dibuja"], c["nueva"] - 0.2, c["corrige"], c["corrige"] + 0.45]
        ns = [4, 8, 16, 30]
        # cuadros vistos (100 por segundo) y tiempo de vuelo que se muestra (cámara lenta)
        seen = 4 * prog(t, c["camaras"], c["comienzo"] + 0.3, linear)
        for k in range(1, 4): seen += (ns[k] - ns[k - 1]) * prog(t, steps[k] - 0.4, steps[k], linear)
        hit = c["espera"] + 0.35                                            # llegada a la raqueta
        i_hit = next(i for i in range(APEX, len(TR)) if TR[i, 1] < 2.0); t_hit = i_hit * DT
        tt = seen * 0.01
        fly = prog(t, c["asi"] - 0.1, hit, linear)
        if fly > 0: tt = lerp(0.30, t_hit, fly)
        move = prog(t, c["asi"], c["persigue"] + 0.35, in_out_cubic); xq = lerp(QX0, 11.55, move)
        px, py, ang = at(tt)
        qx = X(xq); eye = (qx - 230 * 0.385, FL - 230 * 0.46)
        # haz de la cámara
        look = prog(t, c["camaras"] - 0.1, c["camaras"] + 0.3) * (1 - prog(t, c["asi"], c["asi"] + 0.4))
        if look > 0:
            d = math.atan2(py - eye[1], px - eye[0]); R = math.hypot(px - eye[0], py - eye[1]) + 40
            poly(P, [eye, (eye[0] + R * math.cos(d - .07), eye[1] + R * math.sin(d - .07)), (eye[0] + R * math.cos(d + .07), eye[1] + R * math.sin(d + .07))], L.FG, 0.13 * look)
        # abanico de caminos: uno por intento, con las primeras n imágenes
        for k in range(4):
            al = prog(t, steps[k], steps[k] + 0.2) * (1 - (prog(t, steps[k + 1], steps[k + 1] + 0.2) if k < 3 else 0))
            if al <= 0: continue
            grow = prog(t, steps[0], c["falta"] + 0.35, linear) if k == 0 else 1.0
            for p in STAGES[k]["paths"]:
                q = p[1:]; m = max(2, int(len(q) * grow))
                curve(P, [(X(u), Y(v)) for u, v in q[:m]], L.RED, (0.42 if k < 3 else 0.25) * al * (1 - 0.6 * move), 3.5)
            if grow >= 1:
                ls = STAGES[k]["lands"]; r = max(22, (max(ls) - min(ls)) / 2 * K)
                landing(P, X(float(np.mean(ls))), al * prog(t, c["falta"] + 0.3, c["falta"] + 0.5), t, r)
        for i in range(int(seen) + 1):                                      # puntos vistos
            if tt <= 0 or i * 2 >= len(TR): continue
            P.circle(X(TR[i * 2, 0]), Y(TR[i * 2, 1]), 7, L.FG, 0.9 * (1 - 0.7 * move))
        if fly > 0: curve(P, path_px(tt), L.FG, 0.4, 5)
        sw = prog(t, hit - 0.22, hit + 0.1, in_out_cubic)
        quad(P, qx, FL, 230, sw, walk=(18 * move if 0 < move < 1 else 0), look=look)
        if t < hit: shuttle(P, px, py, ang, 0.95, prog(t, c["c0"], c["c0"] + 0.3))
        else:                                                               # devolución
            u = (t - hit) / 0.8; hx, hy, _ = at(t_hit)
            shuttle(P, hx - 700 * u, hy - 420 * u + 160 * u * u, 211 - 12 * u, 0.95)
        P.circle(*at(t_hit)[:2], 70 * prog(t, hit, hit + 0.3), L.RED, 0.8 * (1 - prog(t, hit, hit + 0.35)), stroke=8)


# =============================================================== 8 · el brazo necesita tiempo
def arm_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        g = c["brazo"] - 0.05; CY = 1.28
        if t < g:
            rally(P, t, (t - c["h0"]) / PER + 0.35)
        else:
            u = (t - g) / CY; n = math.floor(u); s = (u - n) * CY              # se repite: remate y brazo que llega tarde
            fast = clamp(s / 0.42); arm = clamp((s - 0.12) / 0.85)
            back = 1 - prog(s, 1.12, CY, in_out_cubic)
            va = prog(t, g, g + 0.3)
            for yb, lab, v, rgb in ((505, "pluma", fast, L.FG), (600, "brazo", arm, L.RED)):
                P.text(lab, 130, yb + 14, 42, L.FG, va, face=C.FONT_BOLD, align="left")
                P.rect(300, yb - 17, 930, yb + 17, L.CARD, va, radius=17)
                if v > 0.03: P.rect(300, yb - 17, 300 + 630 * v, yb + 17, rgb, va, radius=17)
            big_net(P)
            sh = prog(s, 0, 0.12) * (1 - prog(s, 0.4, 0.9)); human(P, HX, FL, HF, max(sh, 1 - prog(s, 0, .02) if n else 0), 1, t)
            robot(P, RX_, FL, HF, 0.95 * in_out_cubic(arm) * back)
            x = lerp(HIT_H[0], 712, fast); y = lerp(HIT_H[1] - 40, FL - 14, fast)
            if fast < 1:
                for k in range(3): P.line(x - 40, y - 34 + k * 14, x - 150, y - 124 + k * 14, L.GRAY, 0.7, w=5)
            shuttle(P, x, y, 52, 0.92, 1 - prog(s, 1.05, 1.2))
            if fast >= 1: P.circle(x + 10, FL, 60 * prog(s, 0.42, 0.75), L.RED, 1 - prog(s, 0.42, 0.8), stroke=7)

# =============================================================== 9 · tres sets
def sets_scene(P, t, a):
    if a <= 0: return
    c = CUE
    rows = [(21, 4, c["g1"] - 0.3, 0.2), (13, 21, c["dos"] - 0.1, 0.6), (21, 23, c["ultimo"], c["s23"] + 0.5 - c["ultimo"])]
    with P.layer(a):
        P.text("ROBOT", 410, 535, 38, L.GRAY, 1, face=C.FONT_BOLD, tracking=1); P.text("SHI YUQI", 775, 535, 38, L.GRAY, 1, face=C.FONT_BOLD, tracking=1)
        for k, (r, h, t0, d) in enumerate(rows):
            y = 675 + k * 235; al = prog(t, t0 - 0.15, t0 + 0.2)
            P.rect(120, y - 100, 960, y + 100, L.CARD, 0.45 + 0.55 * al, radius=30)
            P.text(f"{k + 1}", 195, y + 22, 62, L.GRAY, 0.9, face=C.FONT_BOLD)
            if al <= 0: continue
            u = prog(t, t0, t0 + d, in_out_cubic); done = prog(t, t0 + d - 0.05, t0 + d + 0.25)
            wx = 410 if r > h else 775
            P.rect(wx - 135, y - 78, wx + 135, y + 78, L.RED, done, radius=24)
            for x, v in ((410, r), (775, h)):
                P.text(str(int(round(v * u))), x, y + 46, 128, L.FG, al * (1 if x == wx else 1 - 0.45 * done), face=C.FONT_BLACK)


# =============================================================== 10 · cierre (loop)
def close_scene(P, t, a):
    if a <= 0: return
    c = CUE
    back = prog(t, c["llegar"] + 0.42, c["end"] - 0.12, in_out_cubic)
    if back < 1:
        with P.layer(a * (1 - back)):
            court(P)
            al = prog(t, c["k0"], c["k0"] + 0.5)
            curve(P, path_px(TF * prog(t, c["k0"] + 0.1, c["calcula2"], linear)), L.RED, al, 6, (18, 14))
            landing(P, X(XL), prog(t, c["calcula2"] - 0.1, c["calcula2"] + 0.2), t, 40)
            land = c["llegar"] + 0.1
            tt = TF * prog(t, c["pero"], land, linear)
            xr = lerp(8.2, 9.9, prog(t, c["pero"] + 0.35, land + 0.5, in_out_cubic))
            robot(P, X(xr), FL, 225, 0.1 + 0.6 * prog(t, land - 0.3, land + 0.5), roll=X(xr))
            px, py, ang = at(tt); shuttle(P, px, py - (14 if tt >= TF else 0), ang, 0.95, prog(t, c["pero"] - 0.2, c["pero"]))
    if back > 0:
        with P.layer(a * back):
            board(P, 15, 2)
            rally(P, t - c["end"], PH0 + (t - c["end"]) / PER + 2)


def setup(tl, data, episode):
    global TL, EP, CHUNKS, CUE, CHASE
    TL, EP = tl, episode
    CUE = dict(
        s21=T("hook", "21-4"), caer=T("hook", "caer"),
        r0=T("rapido"), quinientos=T("rapido", "500"), aire=T("rapido", "aire"), frena=T("rapido", "frena"), tres=T("rapido", "tres"), mitad=T("rapido", "mitad"),
        f0=T("cae"), vuela=T("cae", "vuela"), pelota=T("cae", "pelota"), sube=T("cae", "Sube"), pronto=T("cae", "pronto"), desploma=T("cae", "desploma"),
        t0=T("tarde"), tarde=T("tarde", "tarde"),
        e0=T("truco"), entonces=T("truco", "Entonces"), un=T("truco", "Un"), zurich=T("truco", "Zúrich"),
        c0=T("calcula"), camaras=T("calcula", "cámaras"), comienzo=T("calcula", "comienzo"), dibuja=T("calcula", "dibuja"), falta=T("calcula", "falta"),
        nueva=T("calcula", "nueva"), corrige=T("calcula", "corrige"),
        asi=T("llega"), persigue=T("llega", "persigue"), espera=T("llega", "espera"),
        h0=T("humano"), brazo=T("humano", "brazo"),
        g0=T("gana"), g1=T("gana", "ritmo") + 0.45, dos=T("gana", "dos"), ultimo=T("gana", "último"), s23=T("gana", "23-21"),
        k0=T("cierre"), calcula2=T("cierre", "calcula"), pero=T("cierre", "Pero"), llegar=T("cierre", "llegar"), end=tl.duration)
    CHASE = make_chase()
    CHUNKS = tl.chunks(SUB.measure, max_words=4)


SEQ = (("r0", "hook", hook_scene), ("f0", "r0", speed_scene), ("t0", "f0", fall_scene), ("e0", "t0", late_scene), ("c0", "e0", trick_scene),
       ("h0", "c0", predict_scene), ("g1", "h0", arm_scene), ("k0", "g1", sets_scene), (None, "k0", close_scene))


def compose(P, t):
    c = CUE
    for end, ini, fn in SEQ:
        t0 = -1 if ini == "hook" else c[ini] - 0.04
        t1 = c[end] + 0.04 if end else c["end"] + 1
        fn(P, t, window(t, t0, t1, 0.01 if ini == "hook" else FADE, FADE if end else 0.01))


def draw_frame(P, t):
    c = CUE
    L.background(P, t, glow=0.5 * pulse(t, c["s21"] - 0.1, 1.2) + 0.5 * pulse(t, c["espera"] - 0.1, 1.2) + 0.4 * pulse(t, c["s23"] - 0.1, 1.2))
    compose(P, t)
    L.vignette(P, 0.5)
    header(P)
    L.sub_band(P)
    SUB.draw(P, CHUNKS, t, **L.SUB_COLORS)


def draw_cover(P, t=0.0):
    L.background(P, 1.0, glow=0.6)
    with P.transform(0, 330, 1.0):
        rally(P, 0.0, 0.55)
    lines = ["ROBOT 21", "CAMPEÓN 4", "¿CÓMO LO HIZO?"]
    s1 = min(124, min(124 * 920 / P.text_width(l, 124, C.FONT_BLACK) for l in lines))
    for k, l in enumerate(lines):
        P.text(l, 540, 470 + k * 128, s1, L.RED if k == 0 else L.FG, 1, face=C.FONT_BLACK)
    L.vignette(P, 0.4)
    header(P)


def sfx_cues(tl):
    c = CUE
    hits = []
    k = 1
    while (k - PH0) * PER < c["r0"]: hits.append(((k - PH0) * PER, "tick", 0.35)); k += 1
    return hits + [(c["s21"], "ding", 0.35), (c["caer"], "pop", 0.35),
            (c["r0"], "whoosh", 0.3), (c["quinientos"], "pop", 0.35), (c["mitad"], "pop", 0.3), (c["mitad"] + 0.65, "pop", 0.22), (c["mitad"] + 1.45, "pop", 0.16),
            (c["sube"], "whoosh", 0.3), (c["desploma"], "whoosh_down", 0.45),
            (c["tarde"] + 0.35, "pop_low", 0.4), (c["entonces"], "pop", 0.3), (c["un"], "whoosh", 0.25),
            (c["camaras"], "tick", 0.3), (c["comienzo"], "tick", 0.3), (c["dibuja"], "whoosh", 0.3), (c["nueva"], "tick", 0.35), (c["corrige"], "tick", 0.35),
            (c["corrige"] + 0.45, "ding", 0.25), (c["espera"] + 0.35, "ding", 0.4),
            (c["h0"], "whoosh", 0.25), (c["brazo"] + 0.37, "pop_low", 0.35), (c["brazo"] + 1.65, "pop_low", 0.3),
            (c["g1"], "whoosh", 0.25), (c["dos"] + 0.5, "pop", 0.3), (c["s23"] + 0.4, "ding", 0.4),
            (c["calcula2"], "tick", 0.35), (c["llegar"] + 0.1, "pop_low", 0.4)]


def music_kw(tl):
    c = CUE
    return {"arp_from": c["c0"], "pulse": (c["asi"], c["k0"]), "quiet": [(c["tarde"] + 0.2, c["un"])]}
