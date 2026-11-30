"""Escenas — «¿Cómo se guarda el sol para la noche?» (stheq.ia, motion graphics).

Hilo visual: paneles solares a la izquierda y casas a la derecha bajo un sol de mediodía; la energía (puntos rojos)
viaja de los paneles a las casas y una parte sobra → cae la noche: paneles apagados, ventanas oscuras → «?» →
una batería junto a una casa; aparece una ciudad y la batería crece hasta ser gigante → el grupo se achica a la
izquierda y brota un cerro con dos lagos y una central al pie → de día, la energía llega a la bomba (rueda que gira) y
el agua sube por la tubería; el lago de arriba se llena → compuerta cerrada, flecha de «altura» → de noche se abre,
el agua baja, la rueda gira al revés (turbina) y la energía vuelve a las casas → 10 puntos, vuelven 8 → «central de
bombeo», «+90 %» → cierre: un día y una noche rápidos; el cerro se hunde y el último cuadro vuelve al cuadro 0.
"""
from __future__ import annotations
import math, random
import numpy as np
import skia
from PIL import Image
from reelforge import config as C
from reelforge import subtitles as SUB
from reelforge.draw import paint
from reelforge.ease import clamp, lerp, lerp_c, prog, window, pulse, out_cubic, out_back, in_out_cubic
from reelforge import marca as L

TL = None; EP = {}; CHUNKS = []; CUE = {}
_IMG = {}
K = {}
ACC = {}          # integrales precalculadas (ángulo de la rueda, fase del agua y de la energía)
DT = 1 / 120

G = 1236          # suelo
SUN = (540, 565)
MOON = (150, 545)
# lagos y cerro (coordenadas en estado «cerro»)
LO_X0, LO_X1, LO_D = 392, 588, 58          # lago de abajo (bajo el suelo)
UP_X0, UP_X1, UP_TOP, UP_BOT = 782, 950, 742, 822
PH = (662, G - 44)                          # rueda de la central
PIPE_A = (806, 816); PIPE_B = (688, G - 64); PIPE_C = (636, G - 22); PIPE_D = (586, G + 30)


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


# =============================================================== tiempo
def keyed(t, keys):
    if t <= keys[0][0]: return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            return lerp(v0, v1, in_out_cubic((t - t0) / max(t1 - t0, 1e-6)))
    return keys[-1][1]


def acc(name, t):
    arr = ACC[name]
    i = clamp(t / DT, 0, len(arr) - 1)
    k = int(i); f = i - k
    return arr[k] if k + 1 >= len(arr) else arr[k] * (1 - f) + arr[k + 1] * f


def day(t): return keyed(t, K["day"])
def morph(t): return keyed(t, K["m"])
def hill_h(t): return keyed(t, K["hill"])
def level(t): return keyed(t, K["u"])


def flow(t):
    """>0 sube (bomba), <0 baja (turbina); magnitud 0..1."""
    d = (level(t + 0.05) - level(t - 0.05)) / 0.1
    return clamp(d / 0.35, -1, 1)


# =============================================================== piezas
def qbez(p0, p1, p2, s):
    u = 1 - s
    return (u * u * p0[0] + 2 * u * s * p1[0] + s * s * p2[0], u * u * p0[1] + 2 * u * s * p1[1] + s * s * p2[1])


def panel(P, x, s, a, on):
    with P.transform(0, 0, s, cx=x, cy=G):
        P.line(x, G - 70, x, G, L.GRAY, a, w=8)
        pth = skia.Path()
        pth.moveTo(x - 62, G - 52); pth.lineTo(x + 58, G - 100); pth.lineTo(x + 66, G - 84); pth.lineTo(x - 54, G - 36); pth.close()
        P.c.drawPath(pth, paint(L.CARD, a))
        P.c.drawPath(pth, paint(lerp_c(L.DIM, L.FG, on), a, 4))
        for k in (1, 2, 3):
            f = k / 4
            P.line(x - 62 + 120 * f + 4, G - 52 - 48 * f + 8, x - 62 + 120 * f - 4, G - 52 - 48 * f - 8 + 16 * 0, lerp_c(L.DIM, L.GRAY, on), a, w=3)
        if on > 0:
            P.c.drawPath(pth, paint(L.FG, 0.18 * on * a, blur=10))


def house(P, x, s, a, lit, wide=1.0):
    with P.transform(0, 0, s, cx=x, cy=G):
        w = 50 * wide
        P.rect(x - w, G - 84, x + w, G, L.CARD, a)
        P.rect(x - w, G - 84, x + w, G, L.FG, a, stroke=4)
        roof = skia.Path(); roof.moveTo(x - w - 12, G - 82); roof.lineTo(x, G - 134); roof.lineTo(x + w + 12, G - 82); roof.close()
        P.c.drawPath(roof, paint(L.CARD, a)); P.c.drawPath(roof, paint(L.FG, a, 4))
        P.rect(x - 30, G - 62, x - 6, G - 36, lerp_c(L.DIM, L.FG, lit), a, radius=3)
        P.rect(x + 6, G - 62, x + 30, G - 36, lerp_c(L.DIM, L.FG, lit), a, radius=3)
        if lit > 0:
            P.rect(x - 34, G - 66, x + 34, G - 32, L.FG, 0.35 * lit * a, radius=6, blur=12)


def battery(P, x, y, s, a, lvl, warn=0.0):
    if a <= 0: return
    with P.transform(0, 0, s, cx=x, cy=y):
        col = lerp_c(L.FG, L.RED, warn)
        P.rect(x - 14, y - 62, x + 14, y - 50, col, a, radius=4)
        P.rect(x - 32, y - 52, x + 32, y + 52, L.CARD, a, radius=12)
        P.rect(x - 32, y - 52, x + 32, y + 52, col, a, stroke=5, radius=12)
        h = 88 * lvl
        P.rect(x - 22, y + 42 - h, x + 22, y + 42, L.RED, a, radius=6)


def ground(P, h):
    """Suelo con el hueco del lago de abajo (cuando h>0) y relleno oscuro."""
    pth = skia.Path()
    pth.moveTo(-50, G); pth.lineTo(LO_X0, G)
    pth.lineTo(LO_X0 + 26, G + LO_D * h); pth.lineTo(LO_X1 - 26, G + LO_D * h); pth.lineTo(LO_X1, G)
    pth.lineTo(1130, G); pth.lineTo(1130, G + 300); pth.lineTo(-50, G + 300); pth.close()
    P.c.drawPath(pth, paint(L.CARD, 0.55))
    ln = skia.Path(); ln.moveTo(-50, G); ln.lineTo(LO_X0, G)
    ln.lineTo(LO_X0 + 26, G + LO_D * h); ln.lineTo(LO_X1 - 26, G + LO_D * h); ln.lineTo(LO_X1, G); ln.lineTo(1130, G)
    P.c.drawPath(ln, paint(L.GRAY, 0.85, 4))


def hill_path(h):
    """Silueta del cerro escalada en vertical desde el suelo (h de 0 a 1)."""
    Y = lambda y: G - (G - y) * h
    pts = [(604, G), (700, 1000), (752, 800), (770, UP_TOP), (UP_X0, UP_TOP), (UP_X0 + 20, UP_BOT),
           (UP_X1 - 20, UP_BOT), (UP_X1, UP_TOP), (1130, UP_TOP), (1130, G)]
    pth = skia.Path(); pth.moveTo(pts[0][0], Y(pts[0][1]))
    for x, y in pts[1:]: pth.lineTo(x, Y(y))
    return pth, Y


def water_up(P, u, h, a, glow=0.0):
    if a <= 0 or h <= 0.01: return
    Y = lambda y: G - (G - y) * h
    top = UP_BOT - u * (UP_BOT - UP_TOP - 8)
    fx = lambda y: 20 * (y - UP_TOP) / (UP_BOT - UP_TOP)
    pth = skia.Path()
    pth.moveTo(UP_X0 + fx(top), Y(top)); pth.lineTo(UP_X1 - fx(top), Y(top))
    pth.lineTo(UP_X1 - 20, Y(UP_BOT)); pth.lineTo(UP_X0 + 20, Y(UP_BOT)); pth.close()
    P.c.drawPath(pth, paint(L.FG, 0.45 * a))
    if glow > 0: P.c.drawPath(pth, paint(L.RED, 0.45 * glow * a, blur=14))
    P.line(UP_X0 + fx(top) + 2, Y(top), UP_X1 - fx(top) - 2, Y(top), L.FG, a, w=4)
    return Y(top)


def water_lo(P, v, h, a):
    if a <= 0 or h <= 0.01: return G
    bot = G + LO_D * h
    top = bot - v * (LO_D * h - 6)
    fx = lambda y: 26 * (y - G) / max(LO_D * h, 1)
    pth = skia.Path()
    pth.moveTo(LO_X0 + fx(top), top); pth.lineTo(LO_X1 - fx(top), top)
    pth.lineTo(LO_X1 - 26, bot); pth.lineTo(LO_X0 + 26, bot); pth.close()
    P.c.drawPath(pth, paint(L.FG, 0.45 * a))
    P.line(LO_X0 + fx(top) + 2, top, LO_X1 - fx(top) - 2, top, L.FG, a, w=4)
    return top


def wheel(P, x, y, ang, a, hl):
    col = lerp_c(L.FG, L.RED, hl)
    if hl > 0: P.circle(x, y, 52, L.RED, 0.35 * hl * a, blur=16)
    P.circle(x, y, 27, L.CARD, a)
    P.circle(x, y, 27, col, a, stroke=5)
    for k in range(6):
        q = ang + k * math.pi / 3
        P.line(x, y, x + 24 * math.cos(q), y + 24 * math.sin(q), col, a, w=4)
        P.line(x + 24 * math.cos(q), y + 24 * math.sin(q), x + 24 * math.cos(q + 0.5), y + 24 * math.sin(q + 0.5), col, a, w=4)
    P.circle(x, y, 6, col, a)


def pipe_pts(h):
    Y = lambda y: G - (G - y) * h
    return [(PIPE_A[0], Y(PIPE_A[1])), (PIPE_B[0], Y(PIPE_B[1])), (PIPE_C[0], PIPE_C[1]), (PIPE_D[0], G + 22 * h)]


def along(pts, s):
    seg = [math.dist(a, b) for a, b in zip(pts, pts[1:])]
    tot = sum(seg); d = s * tot
    for (a, b), L_ in zip(zip(pts, pts[1:]), seg):
        if d <= L_:
            f = d / max(L_, 1e-6)
            return (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)
        d -= L_
    return pts[-1]


# =============================================================== escena
def group_pos(m):
    """Paneles y casas: grandes en el gancho (m=0), chicos a la izquierda junto al cerro (m=1)."""
    pan = [lerp(x0, x1, m) for x0, x1 in zip((130, 250, 370), (92, 146, 200))]
    hou = [lerp(x0, x1, m) for x0, x1 in zip((640, 770, 900), (244, 300, 356))]
    s = lerp(1.0, 0.52, m)
    return pan, hou, s


def energy_path(m, kind):
    pan, hou, s = group_pos(m)
    if kind == "sol":       # paneles → casas (gancho)
        p0 = (pan[1], G - 90 * s); p2 = (hou[1], G - 110 * s); p1 = ((p0[0] + p2[0]) / 2, G - 330 * s)
    elif kind == "in":      # paneles → central
        p0 = (pan[1], G - 60 * s); p2 = (PH[0] - 6, PH[1] - 40); p1 = (((p0[0] + p2[0]) / 2), G - 300)
    else:                   # central → casas
        p0 = (PH[0] - 6, PH[1] - 40); p2 = (hou[1], G - 90 * s); p1 = ((p0[0] + p2[0]) / 2 + 20, G - 250)
    return p0, p1, p2


def particles(P, t, kind, inten, phase, n=9, excess=0.0):
    if inten <= 0.01: return
    m = morph(t)
    p0, p1, p2 = energy_path(m, kind)
    for k in range(n):
        s = (k / n + phase) % 1.0
        a = inten * min(1, s * 6, (1 - s) * 6)
        x, y = qbez(p0, p1, p2, s)
        if excess > 0 and k % 3 == 0 and s > 0.55:
            # la que sobra: sigue de largo hacia arriba y se pierde
            f = (s - 0.55) / 0.45
            x += 140 * f; y -= 160 * f * f + 40 * f
            a = inten * excess * (1 - f)
            P.circle(x, y, 9, L.RED, a)
            continue
        P.circle(x, y, 9, L.RED, a)
        P.circle(x, y, 18, L.RED, 0.3 * a, blur=8)


def sky(P, t):
    d = day(t)
    # estrellas
    if d < 0.98:
        rnd = random.Random(7)
        for _ in range(26):
            x = rnd.uniform(80, 1000); y = rnd.uniform(470, 720); ph = rnd.uniform(0, 6)
            P.circle(x, y, rnd.uniform(1.5, 3), L.FG, (1 - d) * (0.35 + 0.3 * math.sin(t * 2 + ph)))
    # luna
    if d < 0.99:
        L.moon(P, MOON[0], MOON[1] + 30 * d, 34, 1 - d)
    # sol: baja y se apaga
    if d > 0.01:
        x, y = SUN[0], SUN[1] + (1 - d) * 420
        P.circle(x, y, 110, L.FG, 0.10 * d, blur=40)
        for k in range(12):
            q = k * math.pi / 6 + t * 0.3
            P.line(x + math.cos(q) * 62, y + math.sin(q) * 62, x + math.cos(q) * 84, y + math.sin(q) * 84, L.FG, d, w=6)
        P.circle(x, y, 46, L.FG, d)


def scene(P, t):
    c = CUE
    d = day(t); m = morph(t); h = hill_h(t); u = level(t); fl = flow(t)
    pan, hou, s = group_pos(m)
    sky(P, t)
    # ciudad (problema)
    ca = window(t, c["ciudad"] - 0.2, c["idea0"] + 0.6, 0.4, 0.6)
    if ca > 0:
        rnd = random.Random(3)
        for k in range(9):
            x = 150 + k * 100 + rnd.uniform(-10, 10); hgt = rnd.uniform(150, 330) * out_cubic(prog(t, c["ciudad"] - 0.2 + k * 0.05, c["ciudad"] + 0.5 + k * 0.05))
            P.rect(x - 40, G - hgt, x + 40, G, L.CARD, ca * 0.9)
            P.rect(x - 40, G - hgt, x + 40, G, L.DIM, ca, stroke=3)
            for j in range(int(hgt // 46)):
                P.rect(x - 22, G - hgt + 18 + j * 46, x - 6, G - hgt + 34 + j * 46, L.DIM, ca)
                P.rect(x + 6, G - hgt + 18 + j * 46, x + 22, G - hgt + 34 + j * 46, L.DIM, ca)
    # cerro
    if h > 0.005:
        pth, Y = hill_path(h)
        P.c.drawPath(pth, paint(L.CARD, 1))
        P.c.drawPath(pth, paint(L.GRAY, 1, 4))
        # tubería
        pts = pipe_pts(h)
        for a_, b_ in zip(pts, pts[1:]):
            P.line(*a_, *b_, L.GRAY, h, w=24)
            P.line(*a_, *b_, L.BG, h, w=14)
        ph = acc("water", t)
        fa = abs(fl) * h
        if fa > 0.02:
            for k in range(12):
                sp = (k / 12 + ph) % 1.0
                x, y = along(pts, sp)
                P.circle(x, y, 5, L.FG, fa * min(1, sp * 8, (1 - sp) * 8))
        # compuerta
        ga = keyed(t, K["gate"])
        gx, gy = pts[0]
        P.rect(gx - 22, gy - 16 - 26 * ga, gx + 22, gy - 2 - 26 * ga, lerp_c(L.FG, L.RED, pulse(t, c["abre"] - 0.1, 0.9)), h, radius=4)
    # agua
    la = clamp(h * 2 - 0.6) * keyed(t, K["wa"])
    gl = window(t, c["altura"] - 0.2, c["b0"], 0.3, 0.5)
    ytop = water_up(P, u, h, la, gl)
    ground(P, h)
    ylo = water_lo(P, 1 - u * 0.85, h, la)
    # central
    if h > 0.01:
        P.rect(PH[0] - 44, G - 92 * h, PH[0] + 44, G, L.CARD, h)
        P.rect(PH[0] - 44, G - 92 * h, PH[0] + 44, G, L.FG, h, stroke=4)
        hlw = window(t, c["bomba"] - 0.15, c["g0"] + 0.2, 0.25, 0.4) + window(t, c["turbina"] - 0.15, c["dato0"], 0.25, 0.4)
        wheel(P, PH[0], G - 44 * h, acc("ang", t), h, min(hlw, 1))
    # paneles y casas
    on = d
    for x in pan: panel(P, x, s, 1, on)
    lit = max(d * (1 - m * 0.0), clamp(-fl * 1.5) * m, window(t, c["casa"] - 0.2, c["ciudad"] + 0.3, 0.3, 0.4) if t < c["idea0"] else 0)
    for i, x in enumerate(hou):
        li = lit if i != 1 else max(lit, window(t, c["casa"] - 0.2, c["idea0"], 0.3, 0.4))
        house(P, x, s, 1, li)
    # energía
    particles(P, t, "sol", d * (1 - m), acc("e", t), n=10, excess=window(t, c["más"] - 0.3, c["noche"] + 0.3, 0.4, 0.4))
    particles(P, t, "in", clamp(fl * 1.6) * m, acc("e", t), n=8)
    particles(P, t, "out", clamp(-fl * 1.6) * m, acc("e", t), n=8)
    # etiquetas
    P.pill("sobra", 900, G - 420, 40, L.RED, window(t, c["más"] - 0.1, c["noche"], 0.3, 0.4), fill_a=0.1)
    # batería
    ba = window(t, c["batería"] - 0.2, c["idea0"] + 0.5, 0.3, 0.6)
    if ba > 0:
        g = out_cubic(prog(t, c["gigante"] - 0.5, c["gigante"] + 0.3))
        bx = lerp(hou[1] + 95, 540, g); by = lerp(G - 200, 820, g); bs = lerp(0.9, 3.0, g)
        lvl = lerp(0.85, 0.12, out_cubic(prog(t, c["ciudad"], c["horas"] + 0.4)))
        battery(P, bx, by, bs, ba, lvl, warn=prog(t, c["ciudad"], c["horas"]))
    # pregunta
    q = window(t, c["guarda"] - 0.2, c["p0"] + 0.1, 0.25, 0.3) + window(t, c["c0"] - 0.1, c["subes"] - 0.1, 0.25, 0.3)
    if q > 0:
        P.text("?", 540, 820 + 6 * math.sin(t * 3), 210, L.RED, min(q, 1), face=C.FONT_BLACK)
    if h > 0.3:
        P.pill("bomba", PH[0] + 20, G - 160, 38, L.RED, window(t, c["bomba"] - 0.15, c["g0"] + 0.3, 0.3, 0.4), fill_a=0.1)
        P.pill("turbina", PH[0] + 20, G - 160, 38, L.RED, window(t, c["turbina"] - 0.15, c["dato0"] + 0.2, 0.3, 0.4), fill_a=0.1)
        P.pill("lago de arriba", 866, 668, 34, L.FG, window(t, c["arriba"] - 0.15, c["quieta"] + 0.4, 0.3, 0.4), fill_a=0.06)
        # altura
        al = window(t, c["altura"] - 0.25, c["b0"] + 0.2, 0.3, 0.4)
        if al > 0 and ytop is not None:
            ax = 384; fr = out_cubic(prog(t, c["altura"] - 0.25, c["altura"] + 0.45))
            for k in range(14):
                x0 = ax + k * 30
                if x0 + 14 < UP_X0 + 4: P.line(x0, ytop, x0 + 14, ytop, L.GRAY, al, w=3)
            yb = ylo; yt = lerp(yb, ytop, fr)
            P.arrow(ax, yb - 4, ax, yt + 2, L.RED, al, w=7, head=22)
            P.arrow(ax, yt + 40, ax, yb - 2, L.RED, al * fr, w=7, head=22) if fr > 0.95 else None
            P.pill("altura", ax, ytop - 52, 38, L.RED, al * fr, fill_a=0.1)
    # dato: 10 → 8
    da = window(t, c["diez"] - 0.2, c["n0"] + 0.25, 0.25, 0.4)
    if da > 0:
        for k in range(10):
            ak = prog(t, c["diez"] - 0.1 + k * 0.05, c["diez"] + 0.15 + k * 0.05)
            lost = k >= 8
            f = prog(t, c["ocho"] - 0.3, c["ocho"] + 0.4) if lost else 0
            x = 270 + k * 60; y = 585 + 40 * f * f
            col = L.DIM if lost and f > 0 else L.RED
            P.circle(x, y, 17, lerp_c(L.RED, L.DIM, f) if lost else col, da * ak * (1 - 0.6 * f))
        P.text("vuelven 8 de 10", 540, 680, 52, L.FG, da * prog(t, c["ocho"] - 0.1, c["ocho"] + 0.3), face=C.FONT_BOLD)
    # nombre y 90 %
    P.pill("central de bombeo", 540, 565, 44, L.RED, window(t, c["central"] - 0.15, c["c0"] - 0.1, 0.3, 0.4), fill_a=0.12)
    na = window(t, c["noventa"] - 0.15, c["c0"] - 0.1, 0.3, 0.4)
    if na > 0:
        sc = 0.8 + 0.2 * out_back(prog(t, c["noventa"] - 0.15, c["noventa"] + 0.35))
        with P.transform(0, 0, sc, cx=500, cy=680):
            P.text("+90%", 500, 712, 112, L.RED, na, face=C.FONT_BLACK)
        P.text("del almacenamiento", 500, 768, 30, L.GRAY, na * prog(t, c["capacidad"] - 0.2, c["capacidad"] + 0.3), face=C.FONT_SEMI)
        P.text("de electricidad del mundo", 500, 806, 30, L.GRAY, na * prog(t, c["capacidad"] - 0.2, c["capacidad"] + 0.3), face=C.FONT_SEMI)


# =============================================================== composición
def setup(tl, data, episode):
    global TL, EP, CHUNKS, CUE
    TL, EP = tl, episode
    c = {}
    c["más"] = T("hook", "más"); c["noche"] = T("hook", "noche"); c["nada"] = T("hook", "nada")
    c["guarda"] = T("hook", "guarda"); c["sol"] = T("hook", "sol")
    c["p0"] = T("problema"); c["batería"] = T("problema", "batería"); c["casa"] = T("problema", "casa")
    c["ciudad"] = T("problema", "ciudad"); c["horas"] = T("problema", "horas"); c["gigante"] = T("problema", "gigante")
    c["idea0"] = T("idea"); c["cerro"] = T("idea", "cerro"); c["lagos"] = T("idea", "lagos")
    c["k0"] = T("cargar"); c["sobra"] = T("cargar", "sobra"); c["bomba"] = T("cargar", "bomba")
    c["sube"] = T("cargar", "sube"); c["arriba"] = T("cargar", "arriba")
    c["g0"] = T("guardar"); c["quieta"] = T("guardar", "quieta"); c["altura"] = T("guardar", "altura")
    c["b0"] = T("bajar"); c["abre"] = T("bajar", "abre"); c["baja"] = T("bajar", "baja")
    c["turbina"] = T("bajar", "turbina"); c["elec"] = T("bajar", "electricidad")
    c["dato0"] = T("dato"); c["diez"] = T("dato", "10"); c["vuelven"] = T("dato", "vuelven"); c["ocho"] = T("dato", "8")
    c["n0"] = T("nombre"); c["central"] = T("nombre", "central"); c["noventa"] = T("nombre", "90")
    c["capacidad"] = T("nombre", "capacidad")
    c["c0"] = T("cierre"); c["subes"] = T("cierre", "Subes"); c["dia"] = T("cierre", "día")
    c["caer"] = T("cierre", "caer"); c["c_end"] = T("cierre", "noche", end=True)
    c["end"] = tl.duration
    CUE = c
    E = c["end"]
    K["day"] = [(0, 1), (c["noche"] - 0.1, 1), (c["nada"] + 0.2, 0),
                (c["k0"] - 0.3, 0), (c["sobra"] + 0.1, 1),
                (c["b0"], 1), (c["b0"] + 0.7, 0),
                (c["subes"] - 0.2, 0), (c["subes"] + 0.4, 1), (c["caer"] - 0.5, 1), (c["caer"] + 0.1, 0),
                (c["c_end"] + 0.15, 0), (E - 0.25, 1)]
    K["m"] = [(0, 0), (c["cerro"] - 0.9, 0), (c["cerro"] + 0.3, 1), (c["c_end"] + 0.1, 1), (E - 0.2, 0)]
    K["hill"] = [(0, 0), (c["cerro"] - 0.15, 0), (c["cerro"] + 0.6, 1), (c["c_end"] + 0.1, 1), (E - 0.25, 0)]
    K["wa"] = [(0, 0), (c["lagos"] - 0.2, 0), (c["lagos"] + 0.4, 1), (c["c_end"], 1), (E - 0.4, 0)]
    K["u"] = [(0, 0.2), (c["bomba"], 0.2), (c["arriba"] + 0.5, 0.9), (c["baja"] - 0.1, 0.9),
              (c["elec"] + 1.4, 0.3), (c["dia"] - 0.6, 0.3), (c["dia"] + 0.5, 0.85), (c["caer"] - 0.2, 0.85),
              (c["c_end"] + 0.2, 0.3)]
    K["gate"] = [(0, 1), (c["quieta"] - 0.2, 1), (c["quieta"] + 0.3, 0), (c["abre"] - 0.05, 0), (c["abre"] + 0.4, 1)]
    # integrales: ángulo de la rueda, fase del agua, fase de la energía
    n = int((E + 1) / DT) + 2
    ang = np.zeros(n); wph = np.zeros(n); eph = np.zeros(n)
    for i in range(1, n):
        tt = i * DT
        f = flow(tt)
        ang[i] = ang[i - 1] + 7.0 * f * DT
        wph[i] = wph[i - 1] + 0.55 * f * DT
        eph[i] = eph[i - 1] + 0.42 * DT
    ACC["ang"] = ang; ACC["water"] = wph; ACC["e"] = eph
    CHUNKS = tl.chunks(SUB.measure, max_words=4)


def draw_frame(P, t):
    c = CUE
    glow = 0.5 * pulse(t, c["cerro"] - 0.1, 1.3) + 0.6 * pulse(t, c["elec"] - 0.1, 1.3) + 0.5 * pulse(t, c["noventa"] - 0.1, 1.2)
    L.background(P, t, glow=glow)
    scene(P, t)
    L.vignette(P, 0.5)
    header(P)
    L.sub_band(P)
    SUB.draw(P, CHUNKS, t, **L.SUB_COLORS)


def draw_cover(P, t=0.0):
    tt = CUE["arriba"] + 0.8      # cerro con el lago de arriba lleno, de día
    L.background(P, 1.0, glow=0.6)
    with P.transform(0, 170, 1.0, cx=540, cy=G):
        scene(P, tt)
    P.text("¿CÓMO SE GUARDA", 540, 500, 92, L.FG, 1, face=C.FONT_BLACK)
    P.text("EL SOL?", 540, 615, 120, L.RED, 1, face=C.FONT_BLACK)
    L.vignette(P, 0.4)
    header(P)


def sfx_cues(tl):
    c = CUE
    return [(0.0, "swell", 0.3), (c["más"], "pop", 0.35), (c["noche"], "whoosh_down", 0.35), (c["nada"], "thump", 0.5),
            (c["guarda"], "pop", 0.4), (c["batería"], "pop_low", 0.35), (c["ciudad"], "tick", 0.35),
            (c["gigante"], "thump", 0.45), (c["cerro"], "ding", 0.55), (c["lagos"], "pop", 0.35),
            (c["sobra"], "whoosh", 0.3), (c["bomba"], "pop", 0.4), (c["arriba"], "tick", 0.35),
            (c["quieta"], "tick", 0.3), (c["altura"], "ding", 0.45),
            (c["b0"], "whoosh_down", 0.35), (c["abre"], "pop_low", 0.4), (c["baja"], "whoosh_down", 0.35),
            (c["turbina"], "pop", 0.4), (c["elec"], "ding", 0.6),
            (c["diez"], "tick", 0.35), (c["ocho"], "pop", 0.4),
            (c["central"], "ding", 0.45), (c["noventa"], "thump", 0.45),
            (c["c0"] - 0.2, "whoosh", 0.3), (c["dia"], "pop", 0.35), (c["caer"], "whoosh_down", 0.35)]


def music_kw(tl):
    c = CUE
    return {"arp_from": c["cerro"], "pulse": (c["b0"], c["n0"]), "quiet": [(c["idea0"], c["cerro"] + 0.1)]}
