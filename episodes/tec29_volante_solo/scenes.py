"""Escenas — «¿Cómo sabe el auto dónde está tu pista?» (stheq.ia, motion graphics).

Hilo visual: vista desde arriba, un auto se va corriendo hacia la línea y el volante lo devuelve → el parabrisas:
detrás del espejo, una cámara; zoom al lente → lo que ve la cámara (imagen de camino sintética del experimento,
en píxeles) → una fila roja barre la imagen y abajo se dibuja su brillo: la pintura es un salto → los saltos se
marcan fila por fila y se alinean en dos rectas → centro de la pista y corrimiento de 40 cm → de vuelta arriba:
el auto se corre, el volante vibra (aviso) y luego gira suave al centro → dato del IIHS: −11 % y −21 % → la línea
se borra y el vidrio se ensucia: los puntos desaparecen; manos en el volante → de vuelta al auto del inicio (loop).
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

# ---------------------------------------------------------------- experimento
EXP = json.loads((HERE / "experiment.json").read_text())
PTS = json.loads((HERE / "experiment_pts.json").read_text())
IMG = np.load(HERE / "experiment_img.npy")
IW, IH = EXP["imagen"]; HOR = EXP["horizonte"]
S = 2.5
IX0, IY0 = 540 - IW * S / 2, 520
IX1, IY1 = IX0 + IW * S, IY0 + IH * S          # 315..765 × 520..1120
GY0, GY1 = 1150, 1290                         # gráfico de brillo

# ---------------------------------------------------------------- vista desde arriba
LX, RX = 330, 750      # línea continua izquierda y segmentada derecha
CX = (LX + RX) / 2
CARY = 1010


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


def poly(P, pts, rgb, a, stroke=None):
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]: p.lineTo(*q)
    p.close()
    P.c.drawPath(p, paint(rgb, a, stroke))


def road_img():
    if "road" not in _IMG:
        g = (np.clip(IMG, 0, 1) * 255).astype(np.uint8)
        rgba = np.dstack([g, g, g, np.full_like(g, 255)])
        _IMG["road"] = skia.Image.fromarray(np.ascontiguousarray(rgba), colorType=skia.kRGBA_8888_ColorType)
    return _IMG["road"]


def ix(x): return IX0 + (x + 0.5) * S
def iy(y): return IY0 + (y + 0.5) * S


# =============================================================== piezas
def wheel(P, x, y, r, ang, a=1.0, rgb=None, hands=0.0):
    """Volante visto de frente, girado `ang` grados."""
    if a <= 0: return
    rgb = rgb or L.FG
    with P.layer(a):
        with P.transform(rot=ang, cx=x, cy=y):
            P.circle(x, y, r, rgb, 1, stroke=r * 0.16)
            P.circle(x, y, r * 0.26, L.CARD, 1)
            P.circle(x, y, r * 0.26, rgb, 1, stroke=r * 0.08)
            for deg in (180, 0, 90):
                rad = math.radians(deg)
                P.line(x + r * 0.26 * math.cos(rad), y + r * 0.26 * math.sin(rad),
                       x + r * 0.92 * math.cos(rad), y + r * 0.92 * math.sin(rad), rgb, 1, w=r * 0.12)
            P.rect(x - r * 0.12, y - r * 1.0, x + r * 0.12, y - r * 0.86, L.RED, 1, radius=4)
            if hands > 0:
                for s in (-1, 1):
                    hx, hy = x + s * r * 0.95, y - r * 0.12
                    P.circle(hx, hy, r * 0.24 * out_back(hands), L.SKIN, hands)
                    P.circle(hx, hy, r * 0.24 * out_back(hands), L.BG, hands * 0.5, stroke=3)


def car_top(P, x, y, a=1.0, yaw=0.0):
    if a <= 0: return
    w, h = 190, 350
    with P.layer(a):
        with P.transform(rot=yaw, cx=x, cy=y):
            P.rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2, L.CARD, 1, radius=54)
            P.rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2, L.FG, 1, stroke=5, radius=54)
            poly(P, [(x - 74, y - 70), (x + 74, y - 70), (x + 60, y - 10), (x - 60, y - 10)], L.DIM, 1)
            poly(P, [(x - 66, y + 110), (x + 66, y + 110), (x + 74, y + 140), (x - 74, y + 140)], L.DIM, 1)
            P.rect(x - 60, y - 6, x + 60, y + 104, L.LINE, 1, radius=16)
            for s in (-1, 1):
                P.rect(x + s * 60 - 22, y - h / 2 + 6, x + s * 60 + 22, y - h / 2 + 22, L.FG, 1, radius=6)
                P.rect(x + s * 62 - 20, y + h / 2 - 20, x + s * 62 + 20, y + h / 2 - 6, L.RED, 1, radius=6)
            # cámara detrás del espejo (punto rojo)
            P.circle(x, y - 62, 7, L.RED, 1)


def road_top(P, t, a=1.0, warn=0.0, speed=420.0):
    """Carretera desde arriba: líneas que bajan (el auto avanza)."""
    if a <= 0: return
    with P.layer(a):
        P.rect(150, 470, 930, 1310, L.CARD, 0.55)
        with P.clip_rect(150, 470, 930, 1310):
            P.line(LX, 470, LX, 1310, L.FG, 1, w=12, cap="butt")
            off = (t * speed) % 140
            for y in range(-140, 1400, 140):
                yy = 470 + y + off
                rgb = L.RED if warn > 0.5 else L.FG
                P.line(RX, yy, RX, yy + 76, rgb, 1, w=12, cap="butt")
            if warn > 0:
                P.rect(RX - 26, 470, RX + 26, 1310, L.RED, 0.18 * warn, blur=14)


def top_scene(P, t, off, ang, a, warn=0.0, hands=0.0, vib=0.0):
    road_top(P, t, a, warn)
    yaw = -ang * 0.12
    car_top(P, CX + off, CARY, a, yaw=yaw)
    jit = 6 * math.sin(t * 70) * vib
    wheel(P, 880 + jit, 620, 74, ang, a, hands=hands)


def hook_off(t):
    c = CUE
    drift = lerp(70, 150, prog(t, 0.0, c["mueve"], in_out_cubic))
    back = prog(t, c["mueve"], c["mueve"] + 1.6, in_out_cubic)
    return drift * (1 - back)


def hook_ang(t):
    c = CUE
    return -26 * pulse(t, c["mueve"] - 0.1, 2.0)


# =============================================================== 1 · gancho
def hook_scene(P, t, a):
    if a <= 0: return
    c = CUE
    off = hook_off(t)
    warn = 1.0 if (off > 105 and t < c["mueve"] + 0.6) else 0.0
    top_scene(P, t, off, hook_ang(t), a, warn=warn)
    # la pista resaltada y la pregunta
    pa = prog(t, c["pista"] - 0.1, c["pista"] + 0.4)
    if pa > 0:
        P.rect(LX + 8, 470, RX - 8, 1310, L.FG, 0.08 * pa * a)
    qbadge(P, CX, 640, pa * a, 46)


# =============================================================== 2 · cámara detrás del espejo
def windshield(P, a, zoom=0.0):
    with P.layer(a):
        s = 1 + 9 * zoom ** 2
        with P.transform(s=s, cx=540, cy=700):
            poly(P, [(170, 1150), (910, 1150), (790, 620), (290, 620)], L.CARD, 0.6)
            poly(P, [(170, 1150), (910, 1150), (790, 620), (290, 620)], L.FG, 1, 6)
            P.line(540, 620, 540, 668, L.GRAY, 1, w=8)
            P.rect(430, 668, 650, 730, L.DIM, 1, radius=24)
            P.rect(430, 668, 650, 730, L.FG, 1, stroke=4, radius=24)
            P.rect(500, 628, 580, 668, L.FG, 1, radius=10)
            P.circle(540, 700, 15, L.BG, 1)
            P.circle(540, 700, 15, L.RED, 1, stroke=5)
            P.circle(540, 700, 5, L.RED, 1)


def camera_scene(P, t, a):
    if a <= 0: return
    c = CUE
    hl = prog(t, c["camara"] - 0.1, c["camara"] + 0.4)
    zoom = prog(t, c["p0"] - 0.45, c["p0"] + 0.1, in_out_cubic)
    windshield(P, a * (1 - 0.6 * zoom), zoom)
    if hl > 0 and zoom < 0.2:
        P.circle(540, 700, 40 + 18 * math.sin(t * 6), L.RED, 0.35 * hl * a, blur=12)
        # lo que mira: un cono hacia adelante (hacia el espectador)
        for k in range(3):
            r = 60 + ((t * 120 + k * 70) % 210)
            P.circle(540, 700, r, L.RED, a * hl * 0.5 * (1 - r / 270), stroke=4)


# =============================================================== 3 · píxeles
def road_view(P, a, dim=1.0):
    P.img(road_img(), IX0, IY0, IX1, IY1, a * dim, nearest=True)
    P.rect(IX0, IY0, IX1, IY1, L.FG, a * 0.8, stroke=4, radius=6)


def magnifier(P, t, a, cx_img, cy_img):
    """Lupa: 8×8 píxeles ampliados como puntitos de distinto brillo."""
    if a <= 0: return
    R = 150; mx, my = 860, 700
    with P.layer(a):
        P.circle(mx, my, R + 8, L.BG, 1)
        with P.clip_rect(mx - R, my - R, mx + R, my + R):
            n = 9; cell = 2 * R / n
            for i in range(n):
                for j in range(n):
                    xx = int(cx_img - n // 2 + i); yy = int(cy_img - n // 2 + j)
                    v = float(IMG[min(max(yy, 0), IH - 1), min(max(xx, 0), IW - 1)])
                    g = 0.15 + 0.85 * v
                    P.circle(mx - R + (i + 0.5) * cell, my - R + (j + 0.5) * cell, cell * 0.42, (g, g, g), 1)
        P.circle(mx, my, R + 8, L.FG, 1, stroke=6)
        sx, sy = ix(cx_img), iy(cy_img)
        P.circle(sx, sy, 4.5 * S, L.FG, 1, stroke=4)
        P.line(sx + 4.5 * S * 0.7, sy - 4.5 * S * 0.7, mx - R * 0.72, my + R * 0.72, L.FG, 0.6, w=3)


def pixel_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        road_view(P, 1)
        ma = prog(t, c["puntitos"] - 0.2, c["puntitos"] + 0.3) * (1 - prog(t, c["s0"] - 0.3, c["s0"]))
        # la lupa recorre de la línea izquierda al asfalto
        u = prog(t, c["puntitos"], c["cuales"], in_out_cubic)
        yy = 170
        lx = EXP["recta_izq"][0] * yy + EXP["recta_izq"][1]
        magnifier(P, t, ma, lerp(lx, lx + 22, u), yy)
        qbadge(P, 540, 590, prog(t, c["cuales"] - 0.1, c["cuales"] + 0.3) * (1 - prog(t, c["s0"] - 0.3, c["s0"])), 44)


# =============================================================== 4 · el salto de brillo
def scan_row(t):
    c = CUE
    return int(lerp(HOR + 20, IH - 12, prog(t, c["fila"], c["salta"] + 0.2, in_out_cubic)))


def row_graph(P, y, a, hl=0.0):
    if a <= 0: return
    row = IMG[y]
    P.rect(IX0, GY0, IX1, GY1, L.CARD, 0.6 * a, radius=10)
    p = skia.Path()
    for i, v in enumerate(row):
        px = ix(i); py = GY1 - 14 - (GY1 - GY0 - 28) * float(v)
        if i == 0: p.moveTo(px, py)
        else: p.lineTo(px, py)
    P.c.drawPath(p, paint(L.FG, a, 4))
    if hl > 0:
        g = np.gradient(row)
        for i in np.where(np.abs(g) > 0.18)[0]:
            if g[i] > 0:
                px = ix(i); py = GY1 - 14 - (GY1 - GY0 - 28) * float(row[min(i + 1, IW - 1)])
                P.circle(px, py, 9 * out_back(hl), L.RED, hl * a)


def jump_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        road_view(P, 1)
        ga = prog(t, c["contraste"] - 0.2, c["contraste"] + 0.3)
        y = scan_row(t) if t >= c["fila"] else 170
        P.rect(IX0, iy(y) - S, IX1, iy(y) + S, L.RED, ga * 0.9)
        P.line(540, IY1 + 4, 540, GY0 - 4, L.DIM, ga * 0.6, w=2)
        hl = prog(t, c["salta"] - 0.1, c["salta"] + 0.3)
        row_graph(P, y, ga, hl)
        # puntos marcados hasta la fila actual (empiezan con el salto)
        if hl > 0:
            for (px, py) in PTS["pts"]:
                if py <= y:
                    P.circle(ix(px), iy(py), 5, L.RED, hl * 0.9)


# =============================================================== 5 · la prueba: dos rectas
def fit_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        road_view(P, 1, dim=1 - 0.45 * prog(t, c["rectas"] - 0.2, c["rectas"] + 0.4))
        u = prog(t, c["pr0"], c["rectas"] - 0.1, in_out_cubic)
        ymax = lerp(HOR, IH, u)
        la = prog(t, c["rectas"] - 0.1, c["rectas"] + 0.6)
        keep = {}
        for (p, k) in zip(PTS["left"], PTS["keepL"]): keep[tuple(p)] = k
        for (p, k) in zip(PTS["right"], PTS["keepR"]): keep[tuple(p)] = k
        for (px, py) in PTS["pts"]:
            if py > ymax: continue
            k = keep.get((px, py), False)
            rgb = L.RED if k else L.GRAY
            P.circle(ix(px), iy(py), 5 if k else 4, rgb, 1 - (0.5 if (not k and la > 0) else 0) * la)
        if la > 0:
            draw_fitted(P, la)


def draw_fitted(P, frac, a=1.0, rgb=None):
    rgb = rgb or L.FG
    with P.clip_rect(IX0, IY0, IX1, IY1):
        for (aa, bb) in (EXP["recta_izq"], EXP["recta_der"]):
            y0, y1 = HOR + 2, IH - 1
            P.line(ix(aa * y1 + bb), iy(y1), ix(aa * y0 + bb), iy(y0), rgb, a, w=8, frac=frac, glow=True)


# =============================================================== 6 · el centro y los 40 cm
def center_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        road_view(P, 1, dim=0.55)
        draw_fitted(P, 1)
        aL, bL = EXP["recta_izq"]; aR, bR = EXP["recta_der"]
        ca = prog(t, c["centro"] - 0.1, c["centro"] + 0.5)
        # línea de centro de la pista (punteada)
        if ca > 0:
            pt = paint(L.FG, a * ca, 5); pt.setPathEffect(skia.DashPathEffect.Make([18, 12], 0))
            y0, y1 = HOR + 4, IH - 1
            xm0 = ((aL + aR) * y0 + bL + bR) / 2; xm1 = ((aL + aR) * y1 + bL + bR) / 2
            P.c.drawLine(ix(xm0), iy(y0), ix(xm1), iy(y1), pt)
        # dónde va el auto: centro de la imagen
        ka = prog(t, c["cuarenta"] - 0.6, c["cuarenta"])
        yb = IH - 1
        xm = ((aL + aR) * yb + bL + bR) / 2
        if ka > 0:
            P.line(540, IY1 - 150, 540, IY1, L.RED, ka, w=6)
            P.circle(540, IY1 - 150, 9, L.RED, ka)
            ya = IY1 + 50
            P.arrow(ix(xm), ya, 540, ya, L.RED, ka, w=5, head=18)
            P.line(ix(xm), ya - 18, ix(xm), ya + 18, L.RED, ka, w=4)
            P.text("40 cm", (ix(xm) + 540) / 2, ya + 70, 52, L.RED, prog(t, c["cuarenta"], c["cuarenta"] + 0.3),
                   face=C.FONT_BLACK)


# =============================================================== 7 · aviso y volantazo suave
def vol_off(t):
    c = CUE
    drift = 150 * prog(t, c["v0"] + 0.2, c["avisa"], in_out_cubic)
    back = prog(t, c["gira"], c["centro2"] + 0.4, in_out_cubic)
    return drift * (1 - back)


def vol_ang(t):
    c = CUE
    return -26 * window(t, c["gira"] - 0.1, c["centro2"] + 0.8, 0.5, 0.6, in_out_cubic)


def wheel_scene(P, t, a):
    if a <= 0: return
    c = CUE
    vib = window(t, c["avisa"] - 0.05, c["gira"] - 0.1, 0.1, 0.2)
    warn = vib
    top_scene(P, t, vol_off(t), vol_ang(t), a, warn=warn, vib=vib)
    if vib > 0:
        for k in range(2):
            r = 90 + ((t * 160 + k * 50) % 100)
            P.circle(880, 620, r, L.RED, a * vib * (1 - (r - 90) / 100), stroke=5)


# =============================================================== 8 · el dato
def stat_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        # auto con aviso (ícono) arriba
        ia = prog(t, c["d0"] - 0.1, c["d0"] + 0.4)
        if ia > 0:
            wheel(P, 540, 620, 70, 0, ia)
            for k in range(2):
                r = 85 + ((t * 120 + k * 40) % 80)
                P.circle(540, 620, r, L.RED, ia * (1 - (r - 85) / 80) * 0.8, stroke=4)
        for k, (key, pct, lab) in enumerate((("once", 11, "choques"), ("veintiuno", 21, "con heridos"))):
            ba = prog(t, c[key] - 0.2, c[key] + 0.5)
            if ba <= 0: continue
            y = 860 + k * 220
            x0, x1 = 200, 880
            P.text(lab, x0, y - 30, 36, L.GRAY, ba, face=C.FONT_SEMI, align="left")
            P.rect(x0, y, x1, y + 40, L.DIM, ba, radius=10)        # sin alerta = 100
            w = (x1 - x0) * (1 - pct / 100 * prog(t, c[key], c[key] + 0.8, in_out_cubic))
            P.rect(x0, y + 54, x0 + w, y + 94, L.FG, ba, radius=10)
            P.text(f"−{pct} %", x1, y - 30, 64, L.RED, prog(t, c[key] + 0.2, c[key] + 0.6), face=C.FONT_BLACK, align="right")


# =============================================================== 9 · el límite
def limit_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        er = prog(t, c["borrada"] - 0.2, c["borrada"] + 0.6)
        su = prog(t, c["sucio"] - 0.2, c["sucio"] + 0.6)
        ha = prog(t, c["manos"] - 0.3, c["manos"] + 0.3)
        va = 1 - ha
        if va > 0:
            with P.layer(va):
                road_view(P, 1)
                # la línea izquierda se borra (parches de asfalto encima)
                if er > 0:
                    aL, bL = EXP["recta_izq"]
                    for y in range(HOR + 8, IH, 14):
                        if (y // 14) % 3 == 0: continue
                        x = aL * y + bL
                        P.rect(ix(x) - 8 * S, iy(y) - 6 * S, ix(x) + 8 * S, iy(y) + 6 * S, (0.17, 0.17, 0.17), er * 0.95)
                if su > 0:
                    rng = np.random.default_rng(3)
                    for k in range(9):
                        x = rng.uniform(IX0 + 40, IX1 - 40); y = rng.uniform(IY0 + 120, IY1 - 40); r = rng.uniform(40, 90)
                        P.circle(x, y, r * su, (0.42, 0.34, 0.28), 0.75 * su, blur=14)
                # puntos que quedan: pocos
                vis = 1 - max(er, su) * 0.85
                for i, (px, py) in enumerate(PTS["pts"]):
                    if i % 3: continue
                    P.circle(ix(px), iy(py), 5, L.RED, vis)
                qbadge(P, 540, 600, max(er, su) * 0.0 + prog(t, c["perder"] - 0.2, c["perder"] + 0.3), 44)
        if ha > 0:
            wheel(P, 540, 860, 230, 0, ha, hands=prog(t, c["manos"], c["manos"] + 0.6))


# =============================================================== 10 · cierre (loop)
def close_off(t):
    c = CUE
    return 150 * prog(t, c["k0"], c["siguio"] - 0.3, in_out_cubic) * (1 - prog(t, c["siguio"] - 0.2, c["siguio"] + 1.2, in_out_cubic)) \
        + 70 * prog(t, c["siguio"] + 1.4, c["end"], in_out_cubic)


def close_scene(P, t, a):
    if a <= 0: return
    c = CUE
    ang = -26 * window(t, c["siguio"] - 0.3, c["siguio"] + 1.6, 0.4, 0.6, in_out_cubic)
    off = close_off(t)
    warn = 1.0 if (off > 105 and t < c["siguio"]) else 0.0
    top_scene(P, t, off, ang, a, warn=warn)
    ga = prog(t, c["pintura"] - 0.1, c["pintura"] + 0.4) * (1 - prog(t, c["end"] - 1.2, c["end"] - 0.4))
    if ga > 0:
        P.rect(LX - 26, 470, LX + 26, 1310, L.RED, 0.25 * ga * a, blur=12)
        P.rect(RX - 26, 470, RX + 26, 1310, L.RED, 0.25 * ga * a, blur=12)


# =============================================================== sonidos
def _vib():
    sr = AU.SR if hasattr(AU, "SR") else 48000
    n = int(0.5 * sr); tt = np.arange(n) / sr
    env = np.minimum(1, tt / 0.02) * np.minimum(1, (0.5 - tt) / 0.08)
    return (np.sign(np.sin(2 * np.pi * 38 * tt)) * np.sin(2 * np.pi * 110 * tt) * env * 0.2).astype(np.float32)


AU.SFX["vib"] = _vib


def setup(tl, data, episode):
    global TL, EP, CHUNKS, CUE
    TL, EP = tl, episode
    c = {}
    c["mueve"] = T("hook", "mueve"); c["como0"] = T("hook", "Cómo"); c["pista"] = T("hook", "pista")
    c["c0"] = T("camara"); c["espejo"] = T("camara", "espejo"); c["camara"] = T("camara", "cámara")
    c["p0"] = T("pixeles"); c["puntitos"] = T("pixeles", "puntitos"); c["cuales"] = T("pixeles", "Cuáles")
    c["s0"] = T("salto"); c["contraste"] = T("salto", "contraste"); c["pintura0"] = T("salto", "pintura")
    c["fila"] = T("salto", "Fila"); c["salta"] = T("salto", "salta")
    c["pr0"] = T("prueba"); c["marcamos"] = T("prueba", "marcamos"); c["rectas"] = T("prueba", "rectas")
    c["ce0"] = T("centro"); c["centro"] = T("centro", "centro"); c["cuarenta"] = T("centro", "40")
    c["v0"] = T("volante"); c["avisa"] = T("volante", "avisa"); c["gira"] = T("volante", "gira")
    c["suave"] = T("volante", "suave"); c["centro2"] = T("volante", "centro")
    c["d0"] = T("dato"); c["d_midieron"] = T("dato", "midieron"); c["once"] = T("dato", "11%")
    c["veintiuno"] = T("dato", "21%")
    c["l0"] = T("limite"); c["borrada"] = T("limite", "borrada"); c["sucio"] = T("limite", "sucio")
    c["perder"] = T("limite", "perder"); c["manos"] = T("limite", "manos")
    c["k0"] = T("cierre"); c["pintura"] = T("cierre", "pintura"); c["siguio"] = T("cierre", "siguió")
    c["end"] = tl.duration
    CUE = c
    CHUNKS = tl.chunks(SUB.measure, max_words=4)


def scene_alpha(t):
    c = CUE
    return {
        "hook": window(t, -1, c["c0"] + 0.15, 0.01, FADE),
        "camera": window(t, c["c0"] - 0.15, c["p0"] + 0.2, FADE, 0.3),
        "pixel": window(t, c["p0"] - 0.1, c["s0"] + 0.02, 0.3, 0.01),
        "jump": window(t, c["s0"], c["pr0"] + 0.02, 0.01, 0.01),
        "fit": window(t, c["pr0"], c["ce0"] + 0.02, 0.01, 0.01),
        "center": window(t, c["ce0"], c["v0"] + 0.15, 0.01, FADE),
        "wheel": window(t, c["v0"] - 0.15, c["d0"] + 0.15, FADE, FADE),
        "stat": window(t, c["d0"] - 0.15, c["l0"] + 0.15, FADE, FADE),
        "limit": window(t, c["l0"] - 0.15, c["k0"] + 0.15, FADE, FADE),
        "close": window(t, c["k0"] - 0.15, c["end"] + 1, FADE, 0.01),
    }


def compose(P, t):
    al = scene_alpha(t)
    hook_scene(P, t, al["hook"])
    camera_scene(P, t, al["camera"])
    pixel_scene(P, t, al["pixel"])
    jump_scene(P, t, al["jump"])
    fit_scene(P, t, al["fit"])
    center_scene(P, t, al["center"])
    wheel_scene(P, t, al["wheel"])
    stat_scene(P, t, al["stat"])
    limit_scene(P, t, al["limit"])
    close_scene(P, t, al["close"])


def draw_frame(P, t):
    c = CUE
    glow = 0.5 * pulse(t, c["rectas"] - 0.1, 1.2) + 0.5 * pulse(t, c["cuarenta"] - 0.1, 1.2) \
        + 0.4 * pulse(t, c["siguio"] - 0.1, 1.2)
    L.background(P, t, glow=glow)
    compose(P, t)
    L.vignette(P, 0.5)
    header(P)
    L.sub_band(P)
    SUB.draw(P, CHUNKS, t, **L.SUB_COLORS)


def draw_cover(P, t=0.0):
    L.background(P, 1.0, glow=0.6)
    with P.transform(0, 250, 0.78, cx=540, cy=960):
        road_top(P, 0.3, 1, warn=1.0)
        car_top(P, CX + 130, CARY, 1, yaw=-3)
        wheel(P, 880, 620, 74, -26, 1)
    lines = ["¿CÓMO SABE", "DÓNDE ESTÁ", "TU PISTA?"]
    s1 = min(110, min(110 * 900 / P.text_width(l, 110, C.FONT_BLACK) for l in lines))
    for k, l in enumerate(lines):
        P.text(l, 540, 520 + k * 118, s1, L.RED if k == 2 else L.FG, 1, face=C.FONT_BLACK)
    L.vignette(P, 0.4)
    header(P)


def sfx_cues(tl):
    c = CUE
    return [(0.05, "vib", 0.35), (c["mueve"], "whoosh", 0.25), (c["pista"], "pop", 0.3),
            (c["c0"], "whoosh_down", 0.25), (c["camara"], "pop", 0.3),
            (c["p0"] - 0.3, "whoosh", 0.3), (c["cuales"], "tick", 0.25),
            (c["contraste"], "tick", 0.25), (c["salta"], "pop", 0.3),
            (c["marcamos"], "riser", 0.2), (c["rectas"], "ding", 0.4),
            (c["centro"], "tick", 0.3), (c["cuarenta"], "pop", 0.35),
            (c["v0"], "whoosh_down", 0.25), (c["avisa"], "vib", 0.45), (c["gira"], "whoosh", 0.2),
            (c["d0"], "whoosh", 0.25), (c["once"], "pop", 0.3), (c["veintiuno"], "ding", 0.35),
            (c["l0"], "whoosh_down", 0.25), (c["manos"], "pop", 0.3),
            (c["k0"], "whoosh", 0.3), (c["siguio"] + 0.1, "swell", 0.35)]


def music_kw(tl):
    c = CUE
    return {"arp_from": c["s0"], "pulse": (c["v0"], c["l0"]), "quiet": [(c["marcamos"], c["rectas"] + 0.3)]}
