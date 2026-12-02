"""Escenas — «¿Por qué tus paneles se apagan en un corte de luz?» (stheq.ia, motion graphics).

Hilo visual: tu casa con paneles en el techo, el cable que pasa por dos postes y llega a los vecinos, y un sol de
mediodía. Todo encendido (cuadro 0) → se corta la luz: el cable se apaga y aparece el corte; tu casa queda a oscuras
aunque hay sol → «?» → «a propósito» → el cable se ilumina hasta los vecinos → sube un técnico al poste → si los
paneles siguieran enviando energía, los puntos rojos viajan por el cable hasta sus manos → alerta → la cámara se
acerca al inversor → recuadro con dos ondas: la red (gris) y el inversor (blanco) en el mismo ritmo, 50 veces por
segundo → la red desaparece, la onda del inversor se desordena (roja) y se aplana: paneles apagados → reloj de 2 s →
protección anti-isla: todo se oscurece salvo tu casa, encerrada en un anillo rojo → batería + interruptor que se
abre: la casa se enciende sola y el cable hacia el técnico sigue apagado (✓) → cierre: el técnico termina, vuelve la
luz y el último cuadro empalma con el primero.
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
ACC = {}
DT = 1 / 120

G = 1236                 # suelo
SUN = (870, 600)
HX = 250                 # tu casa
INV = (318, 1136)        # centro del inversor
WALL = (362, 1126)       # salida del cable en la pared
P1 = (500, 906); P2 = (790, 906)  # puntas de los postes
BRK = 872                # corte del cable
NB = (645, 985)          # vecinos
SW_F = 0.42              # posición del interruptor en el tramo pared → poste 1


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


def grid(t): return keyed(t, K["grid"])
def pv(t): return keyed(t, K["pv"])
def sep(t): return keyed(t, K["sep"])


# =============================================================== piezas
def along(pts, s):
    seg = [math.dist(a, b) for a, b in zip(pts, pts[1:])]
    tot = sum(seg); d = s * tot
    for (a, b), L_ in zip(zip(pts, pts[1:]), seg):
        if d <= L_:
            f = d / max(L_, 1e-6)
            return (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)
        d -= L_
    return pts[-1]


def sw_pt():
    return (lerp(WALL[0], P1[0], SW_F), lerp(WALL[1], P1[1], SW_F))


def sun(P, t, a, hl):
    if a <= 0: return
    x, y = SUN
    P.circle(x, y, 120, L.FG, (0.10 + 0.12 * hl) * a, blur=40)
    for k in range(12):
        q = k * math.pi / 6 + t * 0.3
        r1 = 64 + 8 * hl
        P.line(x + math.cos(q) * r1, y + math.sin(q) * r1, x + math.cos(q) * (r1 + 24), y + math.sin(q) * (r1 + 24), L.FG, a, w=6)
    P.circle(x, y, 48, L.FG, a)


def pole(P, x, y, a=1.0):
    P.line(x, y - 10, x, G, L.GRAY, a, w=12)
    P.line(x - 44, y + 8, x + 44, y + 8, L.GRAY, a, w=8)
    for dx in (-36, 36):
        P.circle(x + dx, y, 6, L.DIM, a)


def my_house(P, lit, pvon, hl_pan=0.0, hl_inv=0.0):
    x0, x1, yb = 140, 360, G - 160
    P.rect(x0, yb, x1, G, L.CARD, 1)
    P.rect(x0, yb, x1, G, L.FG, 1, stroke=4)
    peak = (HX, G - 262); le = (118, yb + 2); ri = (382, yb + 2)
    roof = skia.Path(); roof.moveTo(*le); roof.lineTo(*peak); roof.lineTo(*ri); roof.close()
    P.c.drawPath(roof, paint(L.CARD, 1)); P.c.drawPath(roof, paint(L.FG, 1, 4))
    # paneles sobre el faldón derecho
    dx, dy = ri[0] - peak[0], ri[1] - peak[1]
    ln = math.hypot(dx, dy); ux, uy = dx / ln, dy / ln; nx, ny = uy, -ux
    a0, a1 = 0.14, 0.86
    pa = (peak[0] + dx * a0 + nx * 6, peak[1] + dy * a0 + ny * 6)
    pb = (peak[0] + dx * a1 + nx * 6, peak[1] + dy * a1 + ny * 6)
    pc = (pb[0] + nx * 20, pb[1] + ny * 20); pd = (pa[0] + nx * 20, pa[1] + ny * 20)
    pth = skia.Path(); pth.moveTo(*pa); pth.lineTo(*pb); pth.lineTo(*pc); pth.lineTo(*pd); pth.close()
    col = lerp_c(L.DIM, L.FG, pvon)
    if pvon > 0: P.c.drawPath(pth, paint(L.FG, 0.25 * pvon, blur=12))
    P.c.drawPath(pth, paint(lerp_c(L.BG, L.CARD, 0.6), 1))
    P.c.drawPath(pth, paint(lerp_c(col, L.RED, hl_pan), 1, 4))
    for k in range(1, 5):
        f = k / 5
        q0 = (pa[0] + (pb[0] - pa[0]) * f, pa[1] + (pb[1] - pa[1]) * f)
        P.line(q0[0], q0[1], q0[0] + nx * 20, q0[1] + ny * 20, col, 1, w=2.5)
    # ventana y puerta
    wc = lerp_c(L.DIM, L.FG, lit)
    P.rect(160, G - 128, 218, G - 76, wc, 1, radius=4)
    if lit > 0: P.rect(152, G - 136, 226, G - 68, L.FG, 0.35 * lit, radius=8, blur=14)
    P.rect(234, G - 92, 270, G, L.BG, 1)
    P.rect(234, G - 92, 270, G, L.GRAY, 1, stroke=3)
    # cable panel → inversor
    P.line(pb[0] - 6, pb[1] + 6, INV[0] + 10, INV[1] - 32, L.GRAY, 1, w=4)
    # inversor
    ic = lerp_c(L.FG, L.RED, hl_inv)
    if hl_inv > 0: P.rect(INV[0] - 40, INV[1] - 44, INV[0] + 40, INV[1] + 44, L.RED, 0.4 * hl_inv, radius=10, blur=16)
    P.rect(INV[0] - 26, INV[1] - 30, INV[0] + 26, INV[1] + 30, L.BG, 1, radius=6)
    P.rect(INV[0] - 26, INV[1] - 30, INV[0] + 26, INV[1] + 30, ic, 1, stroke=4, radius=6)
    # símbolo de onda
    wp = skia.Path();
    for i in range(25):
        xx = INV[0] - 16 + 32 * i / 24; yy = INV[1] - 6 * math.sin(i / 24 * 2 * math.pi)
        (wp.moveTo if i == 0 else wp.lineTo)(xx, yy)
    P.c.drawPath(wp, paint(lerp_c(L.DIM, ic, max(pvon, hl_inv)), 1, 3))
    P.circle(INV[0] + 16, INV[1] + 18, 4, L.RED if pvon > 0.5 else L.DIM, 1)
    P.line(INV[0] + 26, INV[1] - 10, WALL[0], WALL[1], L.GRAY, 1, w=4)
    return pa, pb


def nb_house(P, x, s, lit, hl=0.0):
    with P.transform(0, 0, s, cx=x, cy=G):
        w = 50
        P.rect(x - w, G - 84, x + w, G, L.CARD, 1)
        P.rect(x - w, G - 84, x + w, G, lerp_c(L.FG, L.RED, hl), 1, stroke=4)
        roof = skia.Path(); roof.moveTo(x - w - 12, G - 82); roof.lineTo(x, G - 134); roof.lineTo(x + w + 12, G - 82); roof.close()
        P.c.drawPath(roof, paint(L.CARD, 1)); P.c.drawPath(roof, paint(lerp_c(L.FG, L.RED, hl), 1, 4))
        P.rect(x - 30, G - 62, x - 6, G - 36, lerp_c(L.DIM, L.FG, lit), 1, radius=3)
        P.rect(x + 6, G - 62, x + 30, G - 36, lerp_c(L.DIM, L.FG, lit), 1, radius=3)
        if lit > 0: P.rect(x - 34, G - 66, x + 34, G - 32, L.FG, 0.35 * lit, radius=6, blur=12)


def battery(P, x, y, s, a, lvl):
    if a <= 0: return
    with P.transform(0, 0, s, cx=x, cy=y):
        P.rect(x - 12, y - 58, x + 12, y - 48, L.FG, a, radius=4)
        P.rect(x - 30, y - 50, x + 30, y + 50, L.CARD, a, radius=12)
        P.rect(x - 30, y - 50, x + 30, y + 50, L.FG, a, stroke=5, radius=12)
        h = 82 * lvl
        P.rect(x - 20, y + 40 - h, x + 20, y + 40, L.RED, a, radius=6)


def worker(P, t, a, alert, ok):
    if a <= 0: return
    up = out_cubic(a)
    x = P2[0] + 30; y0 = 990 + (1 - up) * 160
    with P.layer(clamp(a * 1.5)):
        if alert > 0:
            P.circle(x, y0 - 30, 95, L.RED, 0.35 * alert, blur=22)
            P.circle(x, y0 - 30, 78 + 10 * math.sin(t * 14), L.RED, 0.9 * alert, stroke=5)
        col = L.FG
        P.line(x, y0 - 40, x, y0 + 8, col, 1, w=7)                       # cuerpo
        P.line(x, y0 + 8, x - 16, y0 + 44, col, 1, w=7)                  # piernas
        P.line(x, y0 + 8, x + 14, y0 + 44, col, 1, w=7)
        P.line(x, y0 - 30, P2[0] + 4, y0 - 6, col, 1, w=6)                # brazo al poste
        reach = (BRK - 14, P2[1] + 6)
        P.line(x, y0 - 30, lerp(x + 10, reach[0], up), lerp(y0 - 10, reach[1], up), col, 1, w=6)  # brazo al cable
        P.line(x - 4, y0 + 2, P2[0], y0 + 10, L.GRAY, 1, w=4)            # cinturón al poste
        P.circle(x, y0 - 58, 14, L.SKIN, 1)                               # cabeza
        hp = skia.Path(); hp.addArc(skia.Rect(x - 18, y0 - 80, x + 18, y0 - 44), 180, 180); hp.close()
        P.c.drawPath(hp, paint(L.FG, 1))
        P.line(x - 22, y0 - 62, x + 22, y0 - 62, L.FG, 1, w=4)
        if alert > 0:   # chispa
            sx, sy = reach
            zz = [(sx + 4, sy - 40), (sx - 10, sy - 16), (sx + 8, sy - 14), (sx - 6, sy + 12)]
            for a_, b_ in zip(zz, zz[1:]):
                P.line(*a_, *b_, L.RED, alert, w=5)
        if ok > 0:
            cx, cy = x + 58, y0 - 92
            P.circle(cx, cy, 26, L.BG, ok); P.circle(cx, cy, 26, L.FG, ok, stroke=4)
            P.line(cx - 11, cy + 1, cx - 3, cy + 9, L.FG, ok, w=5)
            P.line(cx - 3, cy + 9, cx + 12, cy - 9, L.FG, ok, w=5)


def line_pts():
    return [WALL, P1, (NB[0], P1[1]), P2, (BRK - 10, P2[1])]


def scene(P, t):
    c = CUE
    g = grid(t); p = pv(t); s_ = sep(t)
    # sol
    sun(P, t, 1.0, pulse(t, c["sol"] - 0.1, 0.9))
    # postes y cable
    pole(P, P1[0], P1[1]); pole(P, P2[0], P2[1])
    back = clamp(p * (1 - s_)) * (1 - g)            # energía de tus paneles empujada al cable sin red
    live = max(g, back)
    lc = lerp_c(lerp_c(L.DIM, L.FG, g), L.RED, back)
    sw = sw_pt()
    hl_cable = window(t, c["cable"] - 0.15, c["vecinos"] + 0.6, 0.25, 0.4)
    pts = line_pts()
    segs = [(WALL, sw), (sw, P1), (P1, P2), (P2, (BRK - 10, P2[1]))]
    for i, (a_, b_) in enumerate(segs):
        ccol = lc if i > 0 else lerp_c(L.DIM, L.FG, max(g, p))
        if i > 0 and s_ > 0.5: ccol = lerp_c(L.DIM, L.FG, g)
        if back > 0 and (i == 0 or s_ < 0.5):
            P.line(*a_, *b_, L.RED, 0.4 * back, w=16, glow=False)
        if hl_cable > 0:
            P.line(*a_, *b_, L.FG, 0.25 * min(hl_cable, 1), w=18)
        P.line(*a_, *b_, ccol, 1, w=4)
    # tramo al otro lado del corte (la red)
    P.line(BRK + 10, P2[1], 1100, P2[1], lerp_c(L.DIM, L.FG, g), 1, w=4)
    # corte
    ca = (1 - g) * window(t, c["corta"] - 0.1, c["end"] + 5, 0.3, 0.3)
    if ca > 0:
        P.line(BRK - 10, P2[1], BRK - 2, P2[1] + 14, lc, ca, w=4)
        P.line(BRK + 10, P2[1], BRK + 2, P2[1] - 14, L.DIM, ca, w=4)
        P.circle(BRK, P2[1], 30, L.RED, 0.25 * ca * pulse(t, c["corta"] - 0.1, 1.2), blur=10)
    # interruptor
    swa = window(t, c["interruptor"] - 0.2, c["c_end"] + 0.1, 0.3, 0.5)
    if swa > 0:
        P.circle(sw[0], sw[1], 26, L.BG, swa)
        P.circle(sw[0], sw[1], 26, lerp_c(L.FG, L.RED, pulse(t, c["separe"] - 0.1, 1.0)), swa, stroke=4)
        ang = -0.62 - 1.0 * s_
        P.line(sw[0] - 14 * math.cos(-0.62), sw[1] - 14 * math.sin(-0.62),
               sw[0] - 14 * math.cos(-0.62) + 30 * math.cos(ang), sw[1] - 14 * math.sin(-0.62) + 30 * math.sin(ang), L.FG, swa, w=5)
    # vecinos
    hv = pulse(t, c["vecinos"] - 0.1, 1.0)
    P.line(NB[0], P1[1], NB[0], G - 94 * 0.8, lerp_c(L.DIM, L.FG, live if s_ < 0.5 else g), 1, w=3)
    nb_house(P, NB[0], 0.8, g, hv)
    P.line(1000, P2[1], 1000, G - 94 * 0.8, lerp_c(L.DIM, L.FG, g), 1, w=3)
    nb_house(P, 1000, 0.8, g)
    # tu casa
    isl = window(t, c["isla"] - 0.2, c["sol0"], 0.3, 0.4)
    lit = max(g, s_ * p, isl)
    hl_inv = window(t, c["inversor"] - 0.15, c["copia"] + 0.2, 0.25, 0.4)
    pa, pb = my_house(P, lit, p, pulse(t, c["paneles"] - 0.1, 1.0), hl_inv)
    # batería
    ba = window(t, c["batería"] - 0.2, c["c_end"] + 0.1, 0.3, 0.5)
    battery(P, 70, G - 56, 0.8, ba, 0.55 + 0.25 * prog(t, c["así"], c["c0"]))
    # energía (puntos rojos)
    ph = acc("e", t)
    pan = ((pa[0] + pb[0]) / 2 + 10, (pa[1] + pb[1]) / 2 + 6)
    inner = [pan, (INV[0] + 6, INV[1] - 30), INV]
    for k in range(4):
        sp = (k / 4 + ph * 1.4) % 1.0
        x, y = along(inner, sp)
        P.circle(x, y, 7, L.RED, p * min(1, sp * 6, (1 - sp) * 6))
    if back > 0.02 or (p > 0.02 and g > 0.5):
        inten = max(back, 0.6 * p * g * (1 - s_))
        route = [INV, WALL, sw, P1, P2, (BRK - 14, P2[1])]
        for k in range(10):
            sp = (k / 10 + ph) % 1.0
            x, y = along(route, sp)
            a = inten * min(1, sp * 8, (1 - sp) * 5)
            P.circle(x, y, 8, L.RED, a)
            P.circle(x, y, 16, L.RED, 0.3 * a, blur=6)
    if ba > 0 and s_ > 0.05:
        bat = [INV, (INV[0] - 40, G - 20), (110, G - 20), (70, G - 70)]
        for k in range(5):
            sp = (k / 5 + ph) % 1.0
            x, y = along(bat, sp)
            P.circle(x, y, 7, L.RED, s_ * p * ba * min(1, sp * 6, (1 - sp) * 6))
    # técnico
    wa = keyed(t, K["worker"])
    alert = window(t, c["electrocutar"] - 0.15, c["inv0"] + 0.1, 0.2, 0.4)
    ok = window(t, c["peligro"] - 0.1, c["c0"] + 0.2, 0.3, 0.4) + window(t, c["k_apagado"] - 0.05, c["c_end"] + 0.4, 0.3, 0.4)
    worker(P, t, wa, alert, min(ok, 1))
    # etiquetas
    P.pill("interruptor", sw[0] + 30, sw[1] - 92, 32, L.FG, window(t, c["interruptor"] - 0.1, c["así"], 0.3, 0.4), fill_a=0.06)
    P.pill("batería", 96, G - 190, 32, L.RED, window(t, c["batería"] - 0.1, c["separe"] + 0.3, 0.3, 0.4), fill_a=0.1)
    P.pill("técnico", P2[0] + 40, 790, 34, L.FG, window(t, c["repararlo"] - 0.1, c["siguieran"] + 0.2, 0.3, 0.4), fill_a=0.06)


def inset(P, t, a):
    """Recuadro con el ritmo de la red y del inversor; luego el reloj de 2 s."""
    if a <= 0: return
    c = CUE
    x0, x1, y0, y1 = 110, 970, 540, 790
    P.rect(x0, y0, x1, y1, L.BG, 0.94 * a, radius=26)
    P.rect(x0, y0, x1, y1, L.LINE, a, stroke=3, radius=26)
    ph = acc("w", t)
    ga = 1 - prog(t, c["desaparece"] - 0.2, c["desaparece"] + 0.5)
    drift = prog(t, c["desordena"] - 0.3, c["desordena"] + 0.6)
    flat = prog(t, c["apaga"] - 0.1, c["apaga"] + 0.4)
    wv = window(t, c["copia"] - 0.3, c["d0"] + 0.1, 0.4, 0.35)
    if wv > 0:
        X0, X1, A = 300, 930, 36
        rows = ((610, "red"), (722, "inversor"))
        n = 140
        gp = skia.Path(); ip = skia.Path()
        for i in range(n + 1):
            f = i / n; x = X0 + (X1 - X0) * f
            yg = rows[0][0] - A * ga * math.sin(2 * math.pi * (3 * f - ph))
            (gp.moveTo if i == 0 else gp.lineTo)(x, yg)
            k = 3 * (1 + 0.6 * drift * f)
            amp = A * (1 - flat) * (1 + 0.3 * drift * math.sin(9 * f + t * 5))
            yi = rows[1][0] - amp * math.sin(2 * math.pi * (k * f - ph - 0.4 * drift * t))
            (ip.moveTo if i == 0 else ip.lineTo)(x, yi)
        P.c.drawPath(gp, paint(lerp_c(L.DIM, L.GRAY, ga), wv * a, 5))
        icol = lerp_c(L.FG, L.RED, max(drift, flat))
        P.c.drawPath(ip, paint(icol, wv * a, 5))
        # guías verticales: mismo ritmo
        sync = wv * a * ga * window(t, c["copia"], c["desaparece"], 0.4, 0.3)
        for j in range(4):
            xg = X0 + (X1 - X0) * ((j + 0.25 + ph) % 3) / 3
            if X0 < xg < X1:
                P.line(xg, rows[0][0] - A - 4, xg, rows[1][0] - A + 2, L.DIM, 0.7 * sync, w=2)
        P.text("red", 150, rows[0][0] + 10, 32, lerp_c(L.DIM, L.GRAY, ga), wv * a, face=C.FONT_BOLD, align="left")
        P.text("inversor", 150, rows[1][0] + 10, 32, icol, wv * a, face=C.FONT_BOLD, align="left")
        P.pill("50 veces por segundo", 540, 850, 34, L.RED, window(t, c["cincuenta"] - 0.1, c["desaparece"], 0.3, 0.3) * a, fill_a=0.1)
        P.pill("apagado", 540, 850, 34, L.RED, window(t, c["apaga"] + 0.1, c["d0"] + 0.1, 0.3, 0.3) * a, fill_a=0.12)
    # reloj
    ra = window(t, c["d0"] - 0.1, c["n0"] + 0.1, 0.35, 0.35)
    if ra > 0:
        fr = prog(t, c["dos"] - 0.35, c["dos"] + 0.9)
        P.circle(540, 665, 92, L.LINE, ra * a, stroke=12)
        P.arc_progress(540, 665, 92, fr, L.RED, ra * a, w=12)
        sec = 2.0 * fr
        P.text(f"{sec:.1f} s".replace(".", ","), 540, 688, 64, L.FG if fr < 1 else L.RED, ra * a, face=C.FONT_BLACK)


def island(P, t):
    c = CUE
    a = window(t, c["anti"] - 0.25, c["sol0"] + 0.2, 0.4, 0.5)
    if a <= 0: return
    cx, cy, r = HX, G - 120, 205
    hole = skia.Path(); hole.addCircle(cx, cy, r)
    P.c.save(); P.c.clipPath(hole, skia.ClipOp.kDifference, True)
    P.rect(0, 470, 1080, 1340, L.BG, 0.72 * a)
    P.c.restore()
    ring = prog(t, c["isla"] - 0.2, c["isla"] + 0.5)
    P.c.drawArc(skia.Rect(cx - r, cy - r, cx + r, cy + r), -90, 360 * ring, False, paint(L.RED, a, 6))
    P.pill("anti-isla", 540, 600, 46, L.RED, a * prog(t, c["anti"] - 0.1, c["anti"] + 0.3), fill_a=0.12)


def setup(tl, data, episode):
    global TL, EP, CHUNKS, CUE
    TL, EP = tl, episode
    c = {}
    c["corta"] = T("hook", "corta"); c["sol"] = T("hook", "sol"); c["paneles"] = T("hook", "paneles")
    c["oscuras"] = T("hook", "oscuras"); c["apagan"] = T("hook", "apagan"); c["necesitas"] = T("hook", "necesitas")
    c["f0"] = T("falla"); c["propósito"] = T("falla", "propósito")
    c["cable"] = T("cable", "cable"); c["vecinos"] = T("cable", "vecinos"); c["repararlo"] = T("cable", "repararlo")
    c["siguieran"] = T("peligro", "siguieran"); c["corriente"] = T("peligro", "corriente")
    c["electrocutar"] = T("peligro", "electrocutar")
    c["inv0"] = T("inversor"); c["inversor"] = T("inversor", "inversor"); c["copia"] = T("inversor", "copia")
    c["cincuenta"] = T("inversor", "50")
    c["det0"] = T("detecta"); c["desaparece"] = T("detecta", "desaparece"); c["desordena"] = T("detecta", "desordena")
    c["apaga"] = T("detecta", "apaga")
    c["d0"] = T("dato"); c["dos"] = T("dato", "dos")
    c["n0"] = T("nombre"); c["anti"] = T("nombre", "anti"); c["isla"] = T("nombre", "isla")
    c["sol0"] = T("solucion"); c["batería"] = T("solucion", "batería"); c["interruptor"] = T("solucion", "interruptor")
    c["separe"] = T("solucion", "separe"); c["así"] = T("solucion", "así"); c["peligro"] = T("solucion", "peligro")
    c["c0"] = T("cierre"); c["k_cable"] = T("cierre", "cable"); c["k_apagado"] = T("cierre", "apagado")
    c["c_end"] = T("cierre", "apagado", end=True)
    c["end"] = tl.duration
    CUE = c
    E = c["end"]
    K["grid"] = [(0, 1), (c["corta"] - 0.05, 1), (c["corta"] + 0.35, 0), (c["c_end"] + 0.1, 0), (E - 0.2, 1)]
    K["pv"] = [(0, 1), (c["oscuras"] - 0.15, 1), (c["oscuras"] + 0.3, 0),
               (c["siguieran"] - 0.1, 0), (c["siguieran"] + 0.4, 1),
               (c["apaga"] - 0.05, 1), (c["apaga"] + 0.35, 0),
               (c["separe"] + 0.2, 0), (c["separe"] + 0.8, 1), (E, 1)]
    K["sep"] = [(0, 0), (c["separe"] - 0.1, 0), (c["separe"] + 0.4, 1), (c["c_end"] + 0.1, 1), (E - 0.3, 0)]
    K["worker"] = [(0, 0), (c["repararlo"] - 0.3, 0), (c["repararlo"] + 0.5, 1), (c["c_end"] + 0.05, 1), (E - 0.15, 0)]
    K["cam"] = [(0, 0), (c["inversor"] - 0.35, 0), (c["inversor"] + 0.45, 1), (c["copia"] - 0.25, 1), (c["copia"] + 0.35, 0)]
    n = int((E + 1) / DT) + 2
    e = np.zeros(n); w = np.zeros(n)
    for i in range(1, n):
        e[i] = e[i - 1] + 0.38 * DT
        w[i] = w[i - 1] + 0.9 * DT
    ACC["e"] = e; ACC["w"] = w
    CHUNKS = tl.chunks(SUB.measure, max_words=4)


def compose(P, t):
    c = CUE
    cam = keyed(t, K["cam"])
    z = lerp(1.0, 1.9, cam)
    with P.transform(lerp(0, 540 - INV[0], cam), lerp(0, 1000 - INV[1], cam), z, cx=INV[0], cy=INV[1]):
        scene(P, t)
    P.pill("inversor", 540, 640, 40, L.RED, window(t, c["inversor"] - 0.1, c["copia"] - 0.15, 0.25, 0.3), fill_a=0.12)
    # «?» del gancho y «a propósito»
    q = window(t, c["apagan"] - 0.15, c["f0"] + 0.4, 0.25, 0.3)
    if q > 0:
        P.text("?", 470, 800 + 6 * math.sin(t * 3), 200, L.RED, q, face=C.FONT_BLACK)
    P.pill("a propósito", 470, 720, 46, L.RED, window(t, c["propósito"] - 0.1, c["cable"] - 0.1, 0.25, 0.3), fill_a=0.12)
    # recuadro de ritmo y reloj
    ia = window(t, c["copia"] - 0.35, c["n0"] + 0.05, 0.35, 0.35)
    if ia > 0:
        P.rect(0, 470, 1080, 1340, L.BG, 0.45 * ia)
    inset(P, t, ia)
    island(P, t)


def draw_frame(P, t):
    c = CUE
    glow = 0.5 * pulse(t, c["propósito"] - 0.1, 1.2) + 0.6 * pulse(t, c["apaga"] - 0.1, 1.2) + 0.5 * pulse(t, c["anti"] - 0.1, 1.2)
    L.background(P, t, glow=glow)
    compose(P, t)
    L.vignette(P, 0.5)
    header(P)
    L.sub_band(P)
    SUB.draw(P, CHUNKS, t, **L.SUB_COLORS)


def draw_cover(P, t=0.0):
    tt = CUE["necesitas"] + 0.3      # hay sol, casa a oscuras, «?»
    L.background(P, 1.0, glow=0.6)
    with P.transform(0, 150, 1.0, cx=540, cy=G):
        scene(P, tt)
    P.text("¿POR QUÉ SE APAGAN", 540, 490, 76, L.FG, 1, face=C.FONT_BLACK)
    P.text("TUS PANELES?", 540, 595, 104, L.RED, 1, face=C.FONT_BLACK)
    L.vignette(P, 0.4)
    header(P)


def sfx_cues(tl):
    c = CUE
    return [(0.0, "swell", 0.3), (c["corta"], "thump", 0.55), (c["sol"], "pop", 0.3), (c["oscuras"], "whoosh_down", 0.35),
            (c["necesitas"], "pop", 0.35), (c["propósito"], "ding", 0.5),
            (c["cable"], "whoosh", 0.3), (c["vecinos"], "pop", 0.35), (c["repararlo"], "pop_low", 0.35),
            (c["siguieran"], "whoosh", 0.3), (c["corriente"], "tick", 0.35), (c["electrocutar"], "thump", 0.5),
            (c["inversor"], "pop", 0.4), (c["copia"], "whoosh", 0.3), (c["cincuenta"], "tick", 0.35),
            (c["desaparece"], "whoosh_down", 0.35), (c["desordena"], "tick", 0.35), (c["apaga"], "ding", 0.55),
            (c["dos"], "tick", 0.4), (c["anti"], "ding", 0.5), (c["isla"], "pop", 0.35),
            (c["batería"], "pop", 0.4), (c["separe"], "pop_low", 0.45), (c["así"], "ding", 0.45),
            (c["k_apagado"], "thump", 0.4), (c["c_end"] + 0.1, "swell", 0.3)]


def music_kw(tl):
    c = CUE
    return {"arp_from": c["inv0"], "pulse": (c["det0"], c["n0"]), "quiet": [(c["corriente"], c["electrocutar"] + 0.1)]}
