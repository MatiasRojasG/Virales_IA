"""Escenas — «¿Cómo sabe el robot aspiradora que viene una escalera?» (stheq.ia, motion graphics).

Hilo visual: de lado, el robot avanza hacia el borde de la escalera y frena → se da vuelta: por debajo, las
ventanitas de los sensores → acercamiento de lado: la luz baja, rebota y vuelve; el piso se corre y la luz se pierde
→ simulación: el robot cruza la pieza y abajo se dibuja la luz que vuelve; en el borde se desploma → aparece el
límite y el robot retrocede → una alfombra negra → la luz se hunde en lo negro, la señal cae bajo el límite y la
alfombra se vuelve un «precipicio» → vista desde arriba: el robot limpia toda la pieza menos la alfombra →
por debajo otra vez: polvo sobre los sensores y un paño los limpia → de lado, la luz cae al vacío y no vuelve (loop).
"""
from __future__ import annotations
import json, math
from pathlib import Path
import numpy as np
import skia
from PIL import Image
from reelforge import config as C
from reelforge import subtitles as SUB
from reelforge import audio as AU
from reelforge.draw import paint
from reelforge.ease import clamp, lerp, prog, window, pulse, out_cubic, out_back, in_out_cubic
from reelforge import marca as L

HERE = Path(__file__).resolve().parent
TL = None; EP = {}; CUE = {}; CHUNKS = []
_IMG = {}
FADE = 0.35

EXP = json.loads((HERE / "experiment.json").read_text())
EX = np.array(EXP["x"]); ES = np.array(EXP["s"]); THR = EXP["umbral"]
RUG0, RUG1 = EXP["alfombra"]; EDGE_CM = EXP["borde"]

RUGC = (0.035, 0.035, 0.035)   # alfombra negra
FLOOR = L.CARD

# ---------------------------------------------------------------- vista de lado (gancho y cierre)
FY = 940            # nivel del piso
EDGE_X = 700         # borde de la escalera
STEP_W, STEP_H = 110, 95
SIDE_S = 1.3         # escala del robot de lado


def T(beat, word=None, which=0, end=False):
    return TL.t(beat, word, which, end)


# =============================================================== cabecera de marca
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


# =============================================================== piezas
def robot_side(P, xf, fy, s=1.0, a=1.0, sensor=1.0, ck=16):
    """Robot aspiradora de lado. `xf`: frente (derecha); `fy`: piso bajo las ruedas."""
    if a <= 0: return None
    w, h, clr = 300 * s, 74 * s, ck * s
    x0, y1 = xf - w, fy - clr
    y0 = y1 - h
    with P.layer(a):
        P.rect(x0, y0, xf, y1, L.FG, 1, radius=h * 0.45)
        P.rect(x0 + 10 * s, y0 + 8 * s, xf - 10 * s, y0 + 22 * s, L.GRAY, 1, radius=7 * s)   # tapa
        P.rect(xf - 34 * s, y0 + 6 * s, xf - 4 * s, y1 - 6 * s, L.DIM, 1, radius=12 * s)     # parachoques
        rw = max(16, ck) * s
        P.circle(x0 + w * 0.45, fy - rw, rw, L.DIM, 1)                                      # rueda
        P.circle(x0 + w * 0.45, fy - rw, rw, L.BG, 1, stroke=4 * s)
        P.circle(x0 + w * 0.45, fy - rw, 5 * s, L.GRAY, 1)
        rc = max(7, ck * 0.45) * s
        P.circle(xf - 64 * s, fy - rc, rc, L.GRAY, 1)                                       # rueda loca
        if ck > 16:
            P.line(xf - 64 * s, y1, xf - 64 * s, fy - rc, L.GRAY, 1, w=6 * s)
        sx, sy = xf - 30 * s, y1
        if sensor > 0:
            P.rect(sx - 9 * s, sy - 5 * s, sx + 9 * s, sy + 2 * s, L.RED, sensor, radius=3 * s)
    return (xf - 30 * s, y1 + 2 * s)


def stairs(P, a=1.0, rug=None, rug_hole=0.0, x_edge=EDGE_X, fy=FY, x_left=60):
    """Piso con borde de escalera a la derecha. `rug` = (x0, x1) alfombra negra sobre el piso."""
    if a <= 0: return
    with P.layer(a):
        with P.clip_rect(40, 470, 1040, 1310):
            P.rect(x_left, fy, x_edge, 1320, FLOOR, 1)
            P.line(x_left, fy, x_edge, fy, L.FG, 1, w=5, cap="butt")
            for k in range(4):
                xa = x_edge + k * STEP_W; ya = fy + (k + 1) * STEP_H
                P.rect(xa, ya, 1100, 1320, FLOOR, 1)
                P.line(xa, ya, xa + STEP_W, ya, L.FG, 1, w=5, cap="butt")
                P.line(xa, ya - STEP_H, xa, ya, L.FG, 1, w=5, cap="butt")
            if rug is not None:
                r0, r1 = rug
                if rug_hole > 0:
                    # la alfombra «se vuelve» un hoyo: un pozo oscuro con borde rojo
                    d = 260 * out_cubic(rug_hole)
                    P.rect(r0, fy, r1, fy + d, L.BG, 1)
                    P.line(r0, fy, r0, fy + d, L.RED, rug_hole, w=4, cap="butt")
                    P.line(r1, fy, r1, fy + d, L.RED, rug_hole, w=4, cap="butt")
                    P.rect(r0, fy - 3, r1, fy + 16, RUGC, 1 - rug_hole)
                else:
                    P.rect(r0, fy - 14, r1, fy + 2, RUGC, 1, radius=3)
                    P.rect(r0, fy - 14, r1, fy + 2, L.DIM, 1, stroke=2, radius=3)


def floor_y(x, x_edge=EDGE_X, fy=FY):
    if x < x_edge: return fy
    k = int((x - x_edge) // STEP_W)
    return fy + (k + 1) * STEP_H


def beam(P, t, sx, sy, gy, ret, a=1.0, speed=1.3, absorb=False, n=4, r=7):
    """Luz infrarroja: puntos que bajan hasta gy y vuelven con intensidad `ret` (0..1)."""
    if a <= 0: return
    d = max(gy - sy, 1)
    P.line(sx, sy, sx, gy, L.RED, 0.28 * a, w=r * 1.4, cap="butt")
    for k in range(n):
        ph = (t * speed + k / n) % 1
        if ph < 0.5:
            y = sy + d * ph / 0.5
            fade = 1.0 if not absorb else 1.0
            P.circle(sx, y, r, L.RED, a * fade)
            P.circle(sx, y, r * 2.2, L.RED, a * 0.25 * fade, blur=6)
        else:
            u = (ph - 0.5) / 0.5
            y = gy - d * u
            if ret > 0.02:
                P.circle(sx, y, r * (0.6 + 0.4 * ret), L.RED, a * ret)
    # destello donde pega
    fl = (math.sin(t * 9) * 0.5 + 0.5)
    if ret > 0.05:
        P.circle(sx, gy, r * 2.4, L.RED, a * 0.35 * ret * (0.6 + 0.4 * fl), blur=8)


def bottom_view(P, x, y, R, a=1.0, t=0.0, hl=0.0, dust=0.0, wipe=None):
    """Robot visto por debajo; el frente mira hacia arriba."""
    if a <= 0: return
    with P.layer(a):
        P.circle(x, y, R, L.CARD, 1)
        P.circle(x, y, R, L.FG, 1, stroke=6)
        # ruedas
        for s in (-1, 1):
            P.rect(x + s * R * 0.74 - R * 0.08, y - R * 0.18, x + s * R * 0.74 + R * 0.08, y + R * 0.3, L.DIM, 1,
                   radius=R * 0.06)
        # escobilla central
        P.rect(x - R * 0.44, y + R * 0.08, x + R * 0.44, y + R * 0.3, L.LINE, 1, radius=R * 0.05)
        for k in range(9):
            xx = x - R * 0.4 + k * R * 0.1
            P.line(xx, y + R * 0.1, xx + R * 0.05, y + R * 0.28, L.GRAY, 0.8, w=3)
        # rueda loca y escobilla lateral
        P.circle(x, y - R * 0.66, R * 0.07, L.GRAY, 1)
        bx, by = x - R * 0.62, y - R * 0.5
        for k in range(3):
            ang = t * 4 + k * 2 * math.pi / 3
            P.line(bx, by, bx + R * 0.24 * math.cos(ang), by + R * 0.24 * math.sin(ang), L.GRAY, 1, w=3)
        P.circle(bx, by, R * 0.05, L.FG, 1)
        # sensores de desnivel: ventanitas en el borde delantero
        for k, deg in enumerate((-155, -120, -60, -25)):
            rad = math.radians(deg)
            cx, cy = x + R * 0.84 * math.cos(rad), y + R * 0.84 * math.sin(rad)
            with P.transform(rot=deg + 90, cx=cx, cy=cy):
                P.rect(cx - R * 0.07, cy - R * 0.035, cx + R * 0.07, cy + R * 0.035, L.BG, 1, radius=R * 0.02)
                g = hl * (0.6 + 0.4 * math.sin(t * 6 + k))
                P.rect(cx - R * 0.07, cy - R * 0.035, cx + R * 0.07, cy + R * 0.035, L.RED, max(g, 0), radius=R * 0.02)
                if hl > 0:
                    P.circle(cx, cy, R * 0.12, L.RED, 0.3 * g, blur=10)
            if dust > 0:
                rng = np.random.default_rng(10 + k)
                for j in range(5):
                    ox, oy = rng.uniform(-1, 1, 2) * R * 0.06
                    rr = R * rng.uniform(0.03, 0.055) * out_back(clamp(dust * 1.2 - j * 0.05))
                    cl = 1.0
                    if wipe is not None and cx + ox < wipe:
                        cl = 0.0
                    if rr > 0 and cl > 0:
                        P.circle(cx + ox, cy + oy, rr, L.BROWN, 0.95 * dust * cl)


# =============================================================== mundo pequeño + gráfico de la luz
GX0, GX1 = 170, 910
GY0, GY1 = 930, 1250
MFY = 820             # piso del mundo pequeño
MS = 0.8             # escala del robot pequeño


class Strip:
    """Mapea posición (cm) ↔ píxeles para la simulación."""
    def __init__(self, c0, c1):
        self.c0, self.c1 = c0, c1

    def X(self, cm):
        return GX0 + (cm - self.c0) / (self.c1 - self.c0) * (GX1 - GX0)


def mini_world(P, st, a=1.0, rug=False, edge=True, hole=0.0):
    xe = st.X(EDGE_CM) if edge else 2000
    rug_px = (st.X(RUG0), st.X(RUG1)) if rug else None
    with P.layer(a):
        with P.clip_rect(GX0 - 30, 470, GX1 + 30, GY0 - 40):
            stairs(P, 1, rug=rug_px, rug_hole=hole, x_edge=xe, fy=MFY, x_left=GX0 - 30)


def graph(P, st, upto, a=1.0, thr=0.0, hl_low=0.0):
    if a <= 0: return
    with P.layer(a):
        P.rect(GX0, GY0, GX1, GY1, L.CARD, 0.5, radius=12)
        P.text("luz que vuelve", GX0 + 20, GY0 + 44, 30, L.GRAY, 1, face=C.FONT_SEMI, align="left")
        m = (EX >= st.c0) & (EX <= min(upto, st.c1))
        xs, ss = EX[m], ES[m]
        if len(xs) > 1:
            p = skia.Path()
            for i, (xx, s) in enumerate(zip(xs, ss)):
                px = st.X(xx); py = GY1 - 16 - (GY1 - GY0 - 80) * min(float(s), 1.08) / 1.25
                if i == 0: p.moveTo(px, py)
                else: p.lineTo(px, py)
            P.c.drawPath(p, paint(L.FG, 1, 5))
            # punto actual
            px = st.X(xs[-1]); py = GY1 - 16 - (GY1 - GY0 - 80) * min(float(ss[-1]), 1.08) / 1.25
            low = ss[-1] < THR
            P.circle(px, py, 10, L.RED if low else L.FG, 1)
        if thr > 0:
            ty = GY1 - 16 - (GY1 - GY0 - 80) * THR / 1.25
            pt = paint(L.RED, thr, 4); pt.setPathEffect(skia.DashPathEffect.Make([16, 12], 0))
            P.c.drawLine(GX0 + 10, ty, GX0 + 10 + (GX1 - GX0 - 20) * thr, ty, pt)
            P.text("límite", GX1 - 16, ty - 16, 30, L.RED, thr, face=C.FONT_BOLD, align="right")
            if hl_low > 0:
                P.rect(GX0 + 4, ty, GX1 - 4, GY1 - 4, L.RED, 0.12 * hl_low, radius=8)


def sig_at(cm):
    return float(np.interp(cm, EX, ES))


# =============================================================== 1 · gancho
def hook_pos(t):
    c = CUE
    # arranca lejos y llega con el frente justo antes del borde al decir «frena»
    u = prog(t, 0.0, c["frena"] + 0.15, lambda v: 1 - (1 - clamp(v)) ** 2.2)
    return lerp(420, EDGE_X + 48, u)


def side_scene(P, t, a, xf, hole=False, ret=None, q=0.0, glow_edge=0.0):
    stairs(P, a)
    s = robot_side(P, xf, FY, SIDE_S, a)
    if s is None: return
    sx, sy = s
    gy = floor_y(sx)
    if ret is None:
        ret = 1.0 if sx < EDGE_X else 0.0
    beam(P, t, sx, sy, gy if sx < EDGE_X else min(gy, 1290), ret, a * 0.9, r=5)
    if glow_edge > 0:
        P.rect(EDGE_X - 8, FY - 4, EDGE_X + STEP_W, FY + STEP_H, L.RED, 0.16 * glow_edge * a, blur=16)
    qbadge(P, EDGE_X + 170, 700, q * a, 46)


def hook_scene(P, t, a):
    if a <= 0: return
    c = CUE
    xf = hook_pos(t)
    stop = pulse(t, c["frena"], 0.6)
    side_scene(P, t, a, xf + 6 * stop * math.sin(t * 60), q=prog(t, c["piso"] - 0.1, c["piso"] + 0.4),
               glow_edge=prog(t, c["piso"] - 0.2, c["piso"] + 0.4))


# =============================================================== 2 · por debajo
def under_scene(P, t, a):
    if a <= 0: return
    c = CUE
    flip = prog(t, c["a0"] - 0.1, c["a0"] + 0.9, in_out_cubic)
    hl = prog(t, c["ventanitas"] - 0.1, c["ventanitas"] + 0.5)
    with P.transform(s=lerp(0.55, 1, flip), rot=lerp(-180, 0, flip), cx=540, cy=900):
        bottom_view(P, 540, 900, 300, a, t, hl=hl)
    # flecha «frente»
    fa = prog(t, c["vuelta"] + 0.2, c["vuelta"] + 0.7) * a
    if fa > 0:
        P.arrow(540, 560, 540, 520, L.GRAY, fa, w=4, head=16)
        P.text("frente", 540, 505, 28, L.GRAY, fa, face=C.FONT_SEMI)
    sa = prog(t, c["sensores"] - 0.1, c["sensores"] + 0.4) * a
    if sa > 0:
        for deg in (-155, -120, -60, -25):
            rad = math.radians(deg)
            cx, cy = 540 + 300 * 0.84 * math.cos(rad), 900 + 300 * 0.84 * math.sin(rad)
            P.circle(cx, cy, 46 + 6 * math.sin(t * 5), L.RED, sa, stroke=4)


# =============================================================== 3 · la luz que rebota (acercamiento de lado)
ZS = 2.3
ZXF = 820
ZFY = 1150


def light_scene(P, t, a):
    if a <= 0: return
    c = CUE
    ia = prog(t, c["infrarroja"] - 0.3, c["infrarroja"] + 0.2)
    # el piso se corre hacia la izquierda: el robot queda sobre el vacío
    slide = prog(t, c["si2"] - 0.1, c["si2"] + 1.2, in_out_cubic)
    xe = lerp(1100, 560, slide)
    with P.layer(a):
        with P.clip_rect(40, 470, 1040, 1310):
            P.rect(40, ZFY, xe, 1320, FLOOR, 1)
            P.line(40, ZFY, xe, ZFY, L.FG, 1, w=6, cap="butt")
            P.line(xe, ZFY, xe, 1320, L.FG, 1, w=6, cap="butt")
        sx, sy = robot_side(P, ZXF, ZFY, ZS, 1, ck=36)
        over = sx > xe
        rb = prog(t, c["rebota"] - 0.2, c["rebota"] + 0.3)
        ret = (0.0 if over else 1.0) * rb
        if ia > 0:
            beam(P, t, sx, sy, ZFY if not over else 1300, ret, ia, speed=0.9, r=9)
        # medidor: luz que vuelve
        ma = prog(t, c["rebota"] - 0.1, c["rebota"] + 0.4)
        if ma > 0:
            lvl = ret if ia > 0 else 0
            x0, x1, y = 240, 840, 640
            P.text("luz que vuelve", 540, y - 30, 32, L.GRAY, ma, face=C.FONT_SEMI)
            P.rect(x0, y, x1, y + 34, L.DIM, ma, radius=10)
            P.rect(x0, y, x0 + (x1 - x0) * max(lvl, 0.02), y + 34, L.RED if lvl < 0.2 else L.FG, ma, radius=10)


# =============================================================== 4–5 · la simulación y la regla
ST_A = Strip(175, 300)


def sim_pos(t):
    c = CUE
    u = prog(t, c["cruza"] - 0.2, c["desploma"] + 0.1, clamp)
    return lerp(ST_A.c0 + 18, EDGE_CM + 1.5, u)


def sim_scene(P, t, a, rule=False):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        mini_world(P, ST_A)
        if not rule:
            pos = sim_pos(t)
        else:
            back = prog(t, c["retrocede"] - 0.1, c["retrocede"] + 1.0, in_out_cubic)
            pos = EDGE_CM + 1.5 - 22 * back
        xf = ST_A.X(pos) + 30 * MS
        sx, sy = robot_side(P, xf, MFY, MS, 1)
        over = sx > ST_A.X(EDGE_CM)
        beam(P, t, sx, sy, MFY if not over else GY0 - 40, 0.0 if over else 1.0, 0.9, r=4, n=3)
        upto = pos if not rule else EDGE_CM + 1.5
        thr = prog(t, c["regla"] - 0.1, c["regla"] + 0.7) if rule else 0.0
        graph(P, ST_A, upto, 1, thr=thr, hl_low=pulse(t, c["frena2"], 1.2) if rule else 0.0)
        if rule:
            ba = window(t, c["retrocede"] - 0.1, c["r_end"], 0.2, 0.3)
            if ba > 0:
                P.arrow(sx - 120, 600, sx - 300, 600, L.FG, ba, w=5, head=18)
        else:
            dp = prog(t, c["desploma"] - 0.1, c["desploma"] + 0.3)
            if dp > 0:
                px = ST_A.X(EDGE_CM)
                P.circle(px, GY1 - 30, 40 + 10 * math.sin(t * 6), L.RED, dp * 0.9, stroke=5)


# =============================================================== 6–7 · la alfombra negra
ST_B = Strip(40, 230)


def rug_pos(t):
    c = CUE
    u = prog(t, c["al0"] - 0.2, c["traga"] + 0.6, lambda v: 1 - (1 - clamp(v)) ** 1.6)
    return lerp(ST_B.c0 + 14, RUG0 + 1.2, u)


def rug_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        ra = prog(t, c["negra"] - 0.3, c["negra"] + 0.3)
        hole = prog(t, c["precipicio"] - 0.15, c["precipicio"] + 0.7)
        with P.layer(1):
            st = ST_B
            xe = 2000
            rug_px = (st.X(RUG0), st.X(RUG1))
            with P.clip_rect(GX0 - 30, 470, GX1 + 30, GY0 - 40):
                stairs(P, 1, rug=None, x_edge=xe, fy=MFY, x_left=GX0 - 30)
                if ra > 0:
                    with P.transform(ty=-60 * (1 - out_cubic(ra))):
                        with P.layer(ra):
                            stairs_rug_only(P, rug_px, hole)
        pos = rug_pos(t)
        back = prog(t, c["precipicio"] + 0.2, c["precipicio"] + 1.3, in_out_cubic)
        pos = pos - 24 * back
        xf = st.X(pos) + 30 * MS
        sx, sy = robot_side(P, xf, MFY, MS, 1)
        on_rug = st.X(RUG0) <= sx <= st.X(RUG1) and ra > 0.5
        ta = prog(t, c["traga"] - 0.2, c["traga"] + 0.3)
        beam(P, t, sx, sy, MFY - 20 if on_rug else MFY, (0.08 if on_rug else 1.0), 0.9, r=4, n=3)
        if on_rug and ta > 0:
            P.circle(sx, MFY - 6, 26, (0, 0, 0), 0.8 * ta, blur=8)
        qbadge(P, st.X((RUG0 + RUG1) / 2), 640, prog(t, c["negra"], c["negra"] + 0.4) * (1 - ta), 44)
        # gráfico con la alfombra
        ga = prog(t, c["traga"] - 0.3, c["traga"] + 0.2)
        if ga > 0:
            upto = pos if back == 0 else rug_pos(t)
            graph(P, st, upto, ga, thr=1.0, hl_low=prog(t, c["decimo"] - 0.2, c["decimo"] + 0.4))
        da = prog(t, c["decimo"] - 0.1, c["decimo"] + 0.4)
        if da > 0:
            P.text("menos de 1/10", GX1 - 20, GY0 + 46, 40, L.RED, da, face=C.FONT_BLACK, align="right")


def stairs_rug_only(P, rug_px, hole):
    r0, r1 = rug_px
    fy = MFY
    if hole > 0:
        d = 220 * out_cubic(hole)
        P.rect(r0, fy - 2, r1, fy + d, L.BG, 1)
        P.line(r0, fy, r0, fy + d, L.RED, hole, w=4, cap="butt")
        P.line(r1, fy, r1, fy + d, L.RED, hole, w=4, cap="butt")
        P.rect(r0, fy - 20, r1, fy + 2, RUGC, 1 - hole, radius=4)
    else:
        P.rect(r0, fy - 20, r1, fy + 2, RUGC, 1, radius=4)
        P.rect(r0, fy - 20, r1, fy + 2, L.GRAY, 1, stroke=3, radius=4)


# =============================================================== 8 · la pieza vista desde arriba
RX0, RX1, RY0, RY1 = 200, 880, 540, 1240
KX0, KX1, KY0, KY1 = 400, 680, 770, 1010     # alfombra


def _room_path():
    pts = []
    L0, R0 = 240, 840
    # franja superior
    for i, y in enumerate((580, 650, 720)):
        pts += [(L0, y), (R0, y)] if i % 2 == 0 else [(R0, y), (L0, y)]
    # costado derecho (x 720..840)
    for i, y in enumerate((790, 860, 930, 1000)):
        pts += [(R0, y), (720, y)] if i % 2 == 0 else [(720, y), (R0, y)]
    # franja inferior
    for i, y in enumerate((1060, 1130, 1200)):
        pts += [(R0, y), (L0, y)] if i % 2 == 0 else [(L0, y), (R0, y)]
    # costado izquierdo (x 240..360), subiendo
    for i, y in enumerate((1000, 930, 860, 790)):
        pts += [(L0, y), (360, y)] if i % 2 == 0 else [(360, y), (L0, y)]
    return pts


ROOM = _room_path()
_seg = [math.dist(ROOM[i], ROOM[i + 1]) for i in range(len(ROOM) - 1)]
ROOM_LEN = sum(_seg)


def path_upto(frac):
    target = frac * ROOM_LEN
    out = [ROOM[0]]; acc = 0
    for i, d in enumerate(_seg):
        if acc + d >= target:
            u = (target - acc) / max(d, 1e-6)
            out.append((lerp(ROOM[i][0], ROOM[i + 1][0], u), lerp(ROOM[i][1], ROOM[i + 1][1], u)))
            return out
        out.append(ROOM[i + 1]); acc += d
    return out


def room_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        P.rect(RX0, RY0, RX1, RY1, FLOOR, 1, radius=10)
        P.rect(RX0, RY0, RX1, RY1, L.FG, 1, stroke=4, radius=10)
        # polvo en toda la pieza; se va con la pasada
        frac = prog(t, c["f0"] - 0.1, c["f_end"] - 0.3, clamp)
        pts = path_upto(frac)
        if len(pts) > 1:
            p = skia.Path(); p.moveTo(*pts[0])
            for q in pts[1:]: p.lineTo(*q)
            pt = paint(L.FG, 0.13, 66); pt.setStrokeJoin(skia.Paint.kRound_Join); pt.setStrokeCap(skia.Paint.kRound_Cap)
            P.c.drawPath(p, pt)
        # alfombra
        P.rect(KX0, KY0, KX1, KY1, RUGC, 1, radius=6)
        for k in range(14):
            P.line(KX0 + 10 + k * 19.5, KY0 - 10, KX0 + 10 + k * 19.5, KY0, L.DIM, 1, w=3)
            P.line(KX0 + 10 + k * 19.5, KY1, KX0 + 10 + k * 19.5, KY1 + 10, L.DIM, 1, w=3)
        rng = np.random.default_rng(4)
        for k in range(40):
            x = rng.uniform(KX0 + 14, KX1 - 14); y = rng.uniform(KY0 + 14, KY1 - 14)
            P.circle(x, y, rng.uniform(2.5, 5), L.GRAY, 0.75)
        oa = prog(t, c["oscura"] - 0.2, c["oscura"] + 0.4)
        if oa > 0:
            P.rect(KX0 - 8, KY0 - 8, KX1 + 8, KY1 + 8, L.RED, oa, stroke=5, radius=10)
        # robot desde arriba
        x, y = pts[-1]
        P.circle(x, y, 34, L.FG, 1)
        P.circle(x, y, 34, L.BG, 1, stroke=3)
        P.circle(x, y, 10, L.GRAY, 1)


# =============================================================== 9 · sensores sucios
def dirty_scene(P, t, a):
    if a <= 0: return
    c = CUE
    dust = prog(t, c["polvo"] - 0.2, c["polvo"] + 0.6)
    w = prog(t, c["limpia"] - 0.05, c["limpia"] + 1.0, in_out_cubic)
    wipe_x = lerp(150, 950, w) if w > 0 else None
    hl = 0.8 * (1 - dust) + (0.8 * w if w > 0.6 else 0)
    flick = 0.5 + 0.5 * math.sin(t * 25) if dust > 0.3 and w < 0.6 else 1.0
    bottom_view(P, 540, 900, 300, a, t, hl=hl * flick, dust=dust, wipe=wipe_x)
    if wipe_x is not None and w < 1:
        with P.layer(a):
            with P.transform(rot=-8, cx=wipe_x, cy=780):
                P.rect(wipe_x - 60, 640, wipe_x + 60, 900, L.GRAY, 0.95, radius=18)
                for k in range(6):
                    P.line(wipe_x - 50, 660 + k * 40, wipe_x + 50, 660 + k * 40, L.DIM, 0.8, w=3)


# =============================================================== 10 · cierre (loop)
def close_pos(t):
    c = CUE
    u = prog(t, c["k0"] - 0.1, c["luz2"], lambda v: 1 - (1 - clamp(v)) ** 2)
    xf = lerp(520, EDGE_X + 48, u)            # el frente sobresale: el sensor queda sobre el borde
    back = prog(t, c["volvio"] + 0.6, c["end"] - 0.1, in_out_cubic)
    return lerp(xf, 420, back)


def close_scene(P, t, a):
    if a <= 0: return
    c = CUE
    xf = close_pos(t)
    sx = xf - 30 * SIDE_S
    ga = prog(t, c["volvio"] - 0.3, c["volvio"] + 0.3) * (1 - prog(t, c["end"] - 1.0, c["end"] - 0.2))
    side_scene(P, t, a, xf, glow_edge=ga)


# =============================================================== sonidos
def setup(tl, data, episode):
    global TL, EP, CHUNKS, CUE
    TL, EP = tl, episode
    c = {}
    c["frena"] = T("hook", "frena"); c["piso"] = T("hook", "piso")
    c["a0"] = T("abajo"); c["vuelta"] = T("abajo", "vuelta"); c["ventanitas"] = T("abajo", "ventanitas")
    c["sensores"] = T("abajo", "sensores")
    c["l0"] = T("luz"); c["infrarroja"] = T("luz", "infrarroja"); c["rebota"] = T("luz", "rebota")
    c["si2"] = T("luz", "Si", which=1); c["nada"] = T("luz", "nada")
    c["p0"] = T("prueba"); c["cruza"] = T("prueba", "cruza"); c["borde"] = T("prueba", "borde")
    c["desploma"] = T("prueba", "desploma")
    c["r0"] = T("regla"); c["regla"] = T("regla", "regla"); c["frena2"] = T("regla", "frena")
    c["retrocede"] = T("regla", "retrocede"); c["r_end"] = T("regla", end=True)
    c["al0"] = T("alfombra"); c["negra"] = T("alfombra", "negra")
    c["t0"] = T("traga"); c["traga"] = T("traga", "traga"); c["decimo"] = T("traga", "décimo")
    c["precipicio"] = T("traga", "precipicio")
    c["f0"] = T("fabricantes"); c["oscura"] = T("fabricantes", "oscura"); c["f_end"] = T("fabricantes", end=True)
    c["li0"] = T("limite"); c["polvo"] = T("limite", "polvo"); c["limpia"] = T("limite", "Límpialos")
    c["k0"] = T("cierre"); c["luz2"] = T("cierre", "luz"); c["volvio"] = T("cierre", "volvió")
    c["end"] = tl.duration
    CUE = c
    CHUNKS = tl.chunks(SUB.measure, max_words=4)


def scene_alpha(t):
    c = CUE
    return {
        "hook": window(t, -1, c["a0"] + 0.25, 0.01, FADE),
        "under": window(t, c["a0"] - 0.1, c["l0"] + 0.15, FADE, FADE),
        "light": window(t, c["l0"] - 0.15, c["p0"] + 0.15, FADE, FADE),
        "sim": window(t, c["p0"] - 0.15, c["r0"] + 0.02, FADE, 0.01),
        "rule": window(t, c["r0"], c["al0"] + 0.15, 0.01, FADE),
        "rug": window(t, c["al0"] - 0.15, c["f0"] + 0.15, FADE, FADE),
        "room": window(t, c["f0"] - 0.15, c["li0"] + 0.15, FADE, FADE),
        "dirty": window(t, c["li0"] - 0.15, c["k0"] + 0.15, FADE, FADE),
        "close": window(t, c["k0"] - 0.15, c["end"] + 1, FADE, 0.01),
    }


def compose(P, t):
    al = scene_alpha(t)
    hook_scene(P, t, al["hook"])
    under_scene(P, t, al["under"])
    light_scene(P, t, al["light"])
    sim_scene(P, t, al["sim"])
    sim_scene(P, t, al["rule"], rule=True)
    rug_scene(P, t, al["rug"])
    room_scene(P, t, al["room"])
    dirty_scene(P, t, al["dirty"])
    close_scene(P, t, al["close"])


def draw_frame(P, t):
    c = CUE
    glow = 0.5 * pulse(t, c["desploma"] - 0.1, 1.2) + 0.5 * pulse(t, c["precipicio"] - 0.1, 1.2) \
        + 0.4 * pulse(t, c["volvio"] - 0.1, 1.2)
    L.background(P, t, glow=glow)
    compose(P, t)
    L.vignette(P, 0.5)
    header(P)
    L.sub_band(P)
    SUB.draw(P, CHUNKS, t, **L.SUB_COLORS)


def draw_cover(P, t=0.0):
    L.background(P, 1.0, glow=0.6)
    with P.transform(0, 230, 0.8, cx=540, cy=960):
        stairs(P, 1)
        sx, sy = robot_side(P, EDGE_X + 24, FY, 1.25, 1)
        beam(P, 0.1, sx, sy, 1290, 0.0, 1, r=6)
        P.rect(EDGE_X - 8, FY - 4, EDGE_X + STEP_W, FY + STEP_H, L.RED, 0.2, blur=16)
    lines = ["¿CÓMO SABE", "QUE VIENE LA", "ESCALERA?"]
    s1 = min(110, min(110 * 900 / P.text_width(l, 110, C.FONT_BLACK) for l in lines))
    for k, l in enumerate(lines):
        P.text(l, 540, 520 + k * 118, s1, L.RED if k == 2 else L.FG, 1, face=C.FONT_BLACK)
    L.vignette(P, 0.4)
    header(P)


def sfx_cues(tl):
    c = CUE
    return [(c["frena"], "thump", 0.35), (c["piso"], "pop", 0.3),
            (c["a0"], "whoosh", 0.3), (c["ventanitas"], "tick", 0.25), (c["sensores"], "pop", 0.3),
            (c["l0"] - 0.1, "whoosh_down", 0.25), (c["rebota"], "tick", 0.3), (c["nada"], "pop_low", 0.3),
            (c["p0"] - 0.1, "whoosh", 0.25), (c["borde"], "riser", 0.2), (c["desploma"], "ding", 0.4),
            (c["regla"], "tick", 0.25), (c["frena2"], "thump", 0.3),
            (c["al0"] - 0.1, "whoosh_down", 0.25), (c["negra"], "pop", 0.3),
            (c["traga"], "pop_low", 0.3), (c["precipicio"], "ding", 0.35),
            (c["f0"], "whoosh", 0.25), (c["oscura"], "pop", 0.3),
            (c["li0"], "whoosh_down", 0.25), (c["limpia"], "whoosh", 0.25),
            (c["k0"], "whoosh", 0.3), (c["volvio"] + 0.1, "swell", 0.35)]


def music_kw(tl):
    c = CUE
    return {"arp_from": c["p0"], "pulse": (c["t0"], c["li0"]), "quiet": [(c["borde"] - 0.3, c["desploma"] + 0.3),
                                                                       (c["negra"], c["traga"])]}
