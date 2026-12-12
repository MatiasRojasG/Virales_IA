"""Escenas — «¿Por qué un auto eléctrico sale tan rápido?» (stheq.ia, motion graphics).

Hilo visual: semáforo en verde, dos autos de perfil; el eléctrico sale primero en silencio → el motor a bencina: un
pistón con explosiones y un cuentavueltas; la fuerza crece con las vueltas → la fuerza en el tiempo con los huecos de
los cambios de marcha → el motor eléctrico por dentro: bobinas que se encienden y un rotor con imanes; la barra de
fuerza salta al máximo → las dos curvas de fuerza en el tiempo → la carrera 0–100 con los datos del experimento propio
(sim.json) → fuerza vs velocidad: a alta velocidad las curvas se juntan → vuelve el semáforo (loop).
"""
from __future__ import annotations
import math, json
from pathlib import Path
import numpy as np
import skia
from PIL import Image
from reelforge import config as C
from reelforge import subtitles as SUB
from reelforge.draw import paint
from reelforge.ease import clamp, lerp, prog, window, pulse, out_cubic, out_back, in_out_cubic, smooth
from reelforge import marca as L

HERE = Path(__file__).resolve().parent
TL = None; EP = {}; CUE = {}; CHUNKS = []
_IMG = {}
FADE = 0.35
SIM = json.loads((HERE / "sim.json").read_text())
EVC = np.array(SIM["ev"]["curve"]); ICC = np.array(SIM["ice"]["curve"])
T_EV, T_IC = SIM["ev"]["t100"], SIM["ice"]["t100"]


def T(beat, word=None, which=0, end=False):
    return TL.t(beat, word, which, end)


def dist(curve, t):
    """Distancia recorrida (m) hasta t integrando la velocidad (km/h) de la curva."""
    ts, vs = curve[:, 0], curve[:, 1] / 3.6
    if t <= 0: return 0.0
    m = ts <= t
    tt = np.append(ts[m], t); vv = np.append(vs[m], np.interp(t, ts, vs))
    return float(np.trapezoid(vv, tt))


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


# =============================================================== piezas
def qbadge(P, x, y, a, s0=46):
    if a <= 0: return
    s = out_back(clamp(a))
    P.circle(x, y, s0 * s, L.RED, a)
    P.text("?", x, y + s0 * 0.5 * s, s0 * 1.5 * s, L.FG, a, face=C.FONT_BLACK)


def bolt(P, x, y, s, rgb, a):
    if a <= 0: return
    p = skia.Path()
    pts = [(0.15, -1), (-0.55, 0.12), (-0.05, 0.12), (-0.2, 1), (0.55, -0.15), (0.05, -0.15)]
    p.moveTo(x + pts[0][0] * s, y + pts[0][1] * s)
    for px, py in pts[1:]: p.lineTo(x + px * s, y + py * s)
    p.close()
    P.c.drawPath(p, paint(rgb, a))


def car(P, x, y, kind, a=1.0, spin=0.0, s=1.0, puff=0.0, t=0.0):
    """Auto de perfil; (x, y) = centro del suelo bajo el auto. kind: 'ev' | 'ice'."""
    if a <= 0: return
    body = L.FG if kind == "ev" else L.GRAY
    with P.layer(a), P.transform(0, 0, s, cx=x, cy=y):
        P.rect(x - 150, y - 8, x + 150, y + 4, (0, 0, 0), 0.5, radius=6, blur=8)
        # carrocería
        p = skia.Path()
        p.moveTo(x - 150, y - 34); p.lineTo(x - 150, y - 70); p.quadTo(x - 146, y - 86, x - 120, y - 90)
        p.lineTo(x - 70, y - 92); p.quadTo(x - 40, y - 140, x + 10, y - 142); p.lineTo(x + 50, y - 142)
        p.quadTo(x + 85, y - 138, x + 110, y - 96); p.quadTo(x + 148, y - 90, x + 152, y - 70)
        p.lineTo(x + 152, y - 34); p.close()
        P.c.drawPath(p, paint(body, 1))
        # ventanas
        w = skia.Path()
        w.moveTo(x - 58, y - 94); w.quadTo(x - 34, y - 130, x + 4, y - 131); w.lineTo(x + 4, y - 94); w.close()
        P.c.drawPath(w, paint(L.BG, 0.85))
        w2 = skia.Path()
        w2.moveTo(x + 16, y - 94); w2.lineTo(x + 16, y - 131); w2.lineTo(x + 46, y - 131)
        w2.quadTo(x + 76, y - 126, x + 96, y - 94); w2.close()
        P.c.drawPath(w2, paint(L.BG, 0.85))
        P.rect(x + 136, y - 80, x + 152, y - 68, L.BG, 0.5, radius=4)
        P.rect(x - 152, y - 80, x - 140, y - 66, L.RED, 0.9, radius=4)
        if kind == "ev":
            bolt(P, x - 30, y - 60, 20, L.RED, 1)
        else:
            P.rect(x - 166, y - 44, x - 146, y - 36, L.DIM, 1, radius=3)               # escape
        for wx in (x - 92, x + 94):
            P.circle(wx, y - 30, 30, (0.08, 0.08, 0.08), 1)
            P.circle(wx, y - 30, 30, L.DIM, 1, stroke=4)
            for k in range(3):
                ang = spin + k * 2 * math.pi / 3
                P.line(wx, y - 30, wx + 18 * math.cos(ang), y - 30 + 18 * math.sin(ang), L.GRAY, 1, w=4)
        if puff > 0 and kind == "ice":
            for k in range(4):
                ph = (t * 2.2 + k * 0.25) % 1
                P.circle(x - 176 - 70 * ph, y - 40 - 22 * ph, 10 + 22 * ph, L.GRAY, puff * 0.45 * (1 - ph))


def tlight(P, x, y, green, a=1.0):
    if a <= 0: return
    with P.layer(a):
        P.rect(x - 8, y + 120, x + 8, y + 330, L.DIM, 1, radius=4)
        P.rect(x - 50, y - 130, x + 50, y + 130, L.CARD, 1, radius=26)
        P.rect(x - 50, y - 130, x + 50, y + 130, L.LINE, 1, stroke=3, radius=26)
        P.circle(x, y - 72, 32, L.RED, 0.25 + 0.75 * (1 - green))
        P.circle(x, y, 32, L.DIM, 0.6)
        gr = (0.30, 0.85, 0.45)
        P.circle(x, y + 72, 32, gr if green > 0 else L.DIM, 0.6 + 0.4 * green)
        if green > 0:
            P.circle(x, y + 72, 46, gr, 0.25 * green, blur=14)


def axes(P, x0, y0, x1, y1, a, xl, yl):
    if a <= 0: return
    P.line(x0, y1, x1 + 10, y1, L.GRAY, a, w=3)
    P.line(x0, y1, x0, y0 - 10, L.GRAY, a, w=3)
    P.text(xl, x1, y1 + 46, 28, L.GRAY, a, face=C.FONT_SEMI, align="right")
    P.text(yl, x0 + 14, y0 - 22, 28, L.GRAY, a, face=C.FONT_SEMI, align="left")


def poly(P, pts, rgb, a, w=6, frac=1.0, glow=False):
    if a <= 0 or frac <= 0 or len(pts) < 2: return
    n = max(2, int(len(pts) * clamp(frac)))
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:n]: p.lineTo(*q)
    if glow:
        P.c.drawPath(p, paint(rgb, 0.3 * a, w * 3, blur=w * 1.5))
    P.c.drawPath(p, paint(rgb, a, w))
    return pts[n - 1]


def fbar(P, x, y0, y1, v, a, rgb, label=None):
    """Barra vertical de fuerza (v 0–1)."""
    if a <= 0: return
    P.rect(x - 34, y0, x + 34, y1, L.CARD, a, radius=14)
    P.rect(x - 34, y1 - (y1 - y0) * clamp(v), x + 34, y1, rgb, a, radius=14)
    P.rect(x - 34, y0, x + 34, y1, L.LINE, a, stroke=3, radius=14)
    if label: P.text(label, x, y1 + 44, 28, L.GRAY, a, face=C.FONT_SEMI)


# =============================================================== escena 1: semáforo
ROAD_Y1, ROAD_Y2 = 900, 1180


def road(P, a, off=0.0):
    if a <= 0: return
    with P.layer(a):
        for yy in (ROAD_Y1 + 8, ROAD_Y2 + 8):
            P.rect(0, yy, 1080, yy + 10, L.LINE, 1)
        P.line(0, (ROAD_Y1 + ROAD_Y2) / 2 + 8, 1080, (ROAD_Y1 + ROAD_Y2) / 2 + 8, L.DIM, 1, w=3)
        for k in range(-1, 12):
            xx = (k * 120 - off) % 1320 - 120
            P.rect(xx, ROAD_Y2 + 50, xx + 60, ROAD_Y2 + 58, L.DIM, 0.8, radius=3)


def race_pos(t, t0, curve, scale):
    """Posición en pantalla (px) de un auto que parte en t0."""
    return dist(curve, max(0.0, t - t0)) * scale


def street_scene(P, t, a, t0, end=False):
    """Dos autos parten desde el semáforo en t0; la cámara no se mueve: el eléctrico se adelanta."""
    if a <= 0: return
    c = CUE
    with P.layer(a):
        road(P, 1, off=max(0.0, (dist(EVC, max(0.0, t - t0)) + dist(ICC, max(0.0, t - t0))) / 2 - 7.0) * 50.0)
        sc = 50.0                                          # px por metro
        de = dist(EVC, max(0.0, t - t0)); di = dist(ICC, max(0.0, t - t0))
        cam = max(0.0, (de + di) / 2 - 7.0)                # la cámara sigue a los autos
        tlight(P, 420 - cam * sc, 600, prog(t, t0 - 0.15, t0 + 0.05))
        xe = 190 + (de - cam) * sc
        xi = 190 + (di - cam) * sc
        car(P, xe, ROAD_Y1, "ev", 1, spin=de * 1.6)
        car(P, xi, ROAD_Y2, "ice", 1, spin=di * 1.6, puff=1.0, t=t)
        run = t > t0
        car(P, xe, ROAD_Y1, "ev", 1, spin=(xe - 190) / 30)
        car(P, xi, ROAD_Y2, "ice", 1, spin=(xi - 190) / 30, puff=1.0, t=t)
        if run:
            # líneas de ruido del motor a bencina
            na = prog(t, t0, t0 + 0.3)
            for k in range(3):
                ph = (t * 3 + k / 3) % 1
                P.text("~", xi - 210 - 30 * ph, ROAD_Y2 - 100 - 20 * k, 40, L.GRAY, na * (1 - ph), face=C.FONT_BOLD)


def hook_scene(P, t, a):
    if a <= 0: return
    c = CUE
    street_scene(P, t, a, c["verde"])
    P.pill("silencio", 560, 740, 28, L.FG, prog(t, c["ruido"] - 0.1, c["ruido"] + 0.3) * a)
    qbadge(P, 540, 540, prog(t, c["como"] - 0.15, c["como"] + 0.3) * a)


# =============================================================== escena 2: motor a bencina
def piston(P, cx, cy, ang, boom, a):
    """Cilindro con pistón; ang = ángulo del cigüeñal; boom = destello de la explosión."""
    if a <= 0: return
    with P.layer(a):
        P.rect(cx - 90, cy - 190, cx + 90, cy + 40, L.CARD, 1, radius=16)
        P.rect(cx - 90, cy - 190, cx + 90, cy + 40, L.GRAY, 1, stroke=5, radius=16)
        py = cy - 80 + 55 * math.cos(ang)
        if boom > 0:
            P.rect(cx - 82, cy - 182, cx + 82, py - 40, L.RED, 0.85 * boom, radius=10)
            P.circle(cx, (cy - 182 + py - 40) / 2, 60, L.RED, 0.4 * boom, blur=20)
        P.rect(cx - 80, py - 40, cx + 80, py + 30, L.FG, 1, radius=8)
        kx, ky = cx + 50 * math.sin(ang), cy + 150 + 50 * math.cos(ang)
        P.line(cx, py, kx, ky, L.GRAY, 1, w=16)
        P.circle(cx, cy + 150, 62, L.DIM, 1, stroke=6)
        P.circle(kx, ky, 12, L.FG, 1)


def tach(P, cx, cy, R, rpm, a):
    """Cuentavueltas 0–7000 rpm."""
    if a <= 0: return
    with P.layer(a):
        P.circle(cx, cy, R, L.CARD, 1)
        P.circle(cx, cy, R, L.GRAY, 1, stroke=5)
        for k in range(8):
            ang = math.radians(225 - k * 270 / 7)
            P.line(cx + (R - 26) * math.cos(ang), cy - (R - 26) * math.sin(ang),
                   cx + (R - 8) * math.cos(ang), cy - (R - 8) * math.sin(ang), L.RED if k >= 6 else L.GRAY, 1, w=5)
            P.text(str(k), cx + (R - 54) * math.cos(ang), cy - (R - 54) * math.sin(ang) + 10, 28, L.GRAY, 1,
                   face=C.FONT_BOLD)
        ang = math.radians(225 - clamp(rpm / 7000) * 270)
        P.line(cx, cy, cx + (R - 30) * math.cos(ang), cy - (R - 30) * math.sin(ang), L.RED, 1, w=7)
        P.circle(cx, cy, 14, L.FG, 1)
        P.text("x1000 rpm", cx, cy + R * 0.55, 22, L.GRAY, 1, face=C.FONT_SEMI)


TQ_RPM = [1000, 2000, 3000, 4000, 4500, 5000, 6000, 6500]
TQ_NM = [150, 205, 240, 255, 258, 254, 239, 215]


def ice_force_rpm(rpm):
    return float(np.interp(rpm, [0, 800] + TQ_RPM, [0, 60] + TQ_NM)) / 258


def ice_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        ent = prog(t, c["b0"] - 0.2, c["b0"] + 0.5, in_out_cubic)
        # vueltas: ralentí y luego subida
        up = prog(t, c["vueltas"] - 0.3, c["vueltas"] + 1.4, in_out_cubic)
        rpm = lerp(800, 6200, up)
        rate = rpm / 60 * 0.25                     # vueltas visibles, ralentizadas
        ang = 2 * math.pi * (c["b0"] * 0 + (t - c["b0"]) * lerp(1.2, 5.0, up))
        boom = clamp(math.cos(ang) * 3 - 2) * prog(t, c["explosiones"] - 0.3, c["explosiones"] + 0.1)
        piston(P, lerp(-200, 250, ent), 760, ang, boom, 1)
        tach(P, lerp(1280, 760, ent), 700, 170, rpm, 1)
        # fuerza vs vueltas
        ca = prog(t, c["fuerza"] - 0.4, c["fuerza"] + 0.2)
        X0, Y0, X1, Y1 = 140, 1000, 940, 1250
        axes(P, X0, Y0, X1, Y1, ca, "vueltas", "fuerza")
        pts = [(X0 + (X1 - X0) * r / 7000, Y1 - (Y1 - Y0) * ice_force_rpm(r)) for r in range(0, 7001, 100)]
        poly(P, pts, L.GRAY, ca * 0.5, w=4)
        fr = rpm / 7000
        poly(P, pts, L.FG, ca, w=7, frac=fr)
        px, py = X0 + (X1 - X0) * fr, Y1 - (Y1 - Y0) * ice_force_rpm(rpm)
        P.circle(px, py, 14, L.RED, ca)
        P.pill("detenido: poca fuerza", 600, Y0 + 60, 26, L.RED,
               ca * (1 - prog(t, c["vueltas"], c["vueltas"] + 0.5)))


# =============================================================== escena 3: los cambios de marcha (fuerza en el tiempo)
CX0, CY0, CX1, CY1 = 140, 640, 940, 1180
TMAX = 8.0
FMAX = 9600.0


def fpts(curve, tcut=None):
    out = []
    for tt, v, f in curve:
        if tcut is not None and tt > tcut: break
        out.append((CX0 + (CX1 - CX0) * tt / TMAX, CY1 - (CY1 - CY0) * f / FMAX))
    return out


def gear_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        axes(P, CX0, CY0, CX1, CY1, 1, "tiempo", "empuje")
        sweep = prog(t, c["m0"] - 0.1, c["nadie"] + 0.4, lambda x: x) * T_IC
        pts = fpts(ICC, sweep)
        if pts: poly(P, pts, L.GRAY, 1, w=7)
        car(P, 300 + 0 * sweep, 560, "ice", 0, s=0.6)
        hot = prog(t, c["cambiar"] - 0.1, c["cambiar"] + 0.4)
        for k, ts in enumerate(SIM["ice"]["shifts"]):
            if sweep < ts: continue
            x0 = CX0 + (CX1 - CX0) * ts / TMAX; x1 = CX0 + (CX1 - CX0) * (ts + 0.35) / TMAX
            P.rect(x0 - 6, CY0 - 10, x1 + 6, CY1, L.RED, 0.22 * hot, radius=6)
            P.text(f"{k + 2}ª", (x0 + x1) / 2, CY0 - 24, 30, L.RED, hot, face=C.FONT_BOLD)
        na = prog(t, c["nadie"] - 0.2, c["nadie"] + 0.3)
        if na > 0:
            ts = SIM["ice"]["shifts"][0]
            x = CX0 + (CX1 - CX0) * (ts + 0.17) / TMAX
            P.arrow(x + 150, CY1 - 120, x + 20, CY1 - 20, L.RED, na, w=5)
            P.pill("nadie empuja", x + 200, CY1 - 150, 28, L.RED, na)
        P.pill("bencina", 800, 700, 28, L.GRAY, 1)


# =============================================================== escena 4: el motor eléctrico por dentro
def motor(P, cx, cy, R, rot, on, a, cur=0.0):
    """Estator con 6 bobinas y rotor con imanes N/S. on: intensidad de la corriente."""
    if a <= 0: return
    with P.layer(a):
        P.circle(cx, cy, R + 30, L.CARD, 1)
        P.circle(cx, cy, R + 30, L.GRAY, 1, stroke=6)
        for k in range(6):
            ang = k * math.pi / 3 + 0.0
            lit = on * clamp(0.5 + 0.5 * math.cos(ang - rot - math.pi / 2 * 0.9) * 1.6)
            bx, by = cx + (R - 8) * math.cos(ang), cy + (R - 8) * math.sin(ang)
            with P.transform(0, 0, 1, rot=math.degrees(ang), cx=bx, cy=by):
                P.rect(bx - 34, by - 30, bx + 34, by + 30, L.RED if lit > 0.2 else L.DIM, 0.35 + 0.65 * max(lit, 0.3),
                       radius=10)
                for j in range(4):
                    P.line(bx - 26 + j * 17, by - 30, bx - 26 + j * 17, by + 30, L.BG, 0.5, w=3)
        Rr = R - 70
        P.circle(cx, cy, Rr, (0.12, 0.12, 0.12), 1)
        for k in range(2):
            ang = rot + k * math.pi
            p = skia.Path()
            p.moveTo(cx, cy)
            p.arcTo(skia.Rect(cx - Rr, cy - Rr, cx + Rr, cy + Rr), math.degrees(ang) - 90, 180, False)
            p.close()
            P.c.drawPath(p, paint(L.FG if k == 0 else L.GRAY, 1))
            lx, ly = cx + Rr * 0.55 * math.cos(ang), cy + Rr * 0.55 * math.sin(ang)
            P.text("N" if k == 0 else "S", lx, ly + 18, 52, L.BG, 1, face=C.FONT_BLACK)
        P.circle(cx, cy, 20, L.DIM, 1)
        if cur > 0:
            for k in range(10):
                ph = (cur * 3 + k / 10) % 1
                ang = ph * 2 * math.pi
                P.circle(cx + (R + 60) * math.cos(ang), cy + (R + 60) * math.sin(ang), 7, L.RED, 0.8 * on)


def magnet_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        on = prog(t, c["corriente"] - 0.3, c["corriente"] + 0.2)
        spin = prog(t, c["corriente"], c["end_im"], lambda x: x)
        rot = -math.pi / 2 + spin * 9.0 * spin
        ent = prog(t, c["i0"] - 0.3, c["imanes"] + 0.3, in_out_cubic)
        motor(P, lerp(540, 430, prog(t, c["fuerza2"] - 0.3, c["fuerza2"] + 0.3, in_out_cubic)), 860, 250, rot, on,
              ent, cur=(t - c["corriente"]) if on > 0 else 0)
        P.pill("imanes", 430, 540, 28, L.FG, prog(t, c["imanes"] - 0.2, c["imanes"] + 0.3))
        fa = prog(t, c["fuerza2"] - 0.3, c["fuerza2"] + 0.2)
        v = prog(t, c["fuerza2"] - 0.05, c["fuerza2"] + 0.15)
        fbar(P, 880, 640, 1130, v, fa, L.RED, "empuje")
        P.pill("desde 0 rpm", 880, 1240, 26, L.RED, prog(t, c["toda"] - 0.1, c["toda"] + 0.3))


# =============================================================== escena 5: una marcha, empuje parejo
def curve_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        axes(P, CX0, CY0, CX1, CY1, 1, "tiempo", "empuje")
        poly(P, fpts(ICC), L.GRAY, 0.55, w=6)
        sweep = prog(t, c["c0"] + 0.2, c["parejo"] + 0.3, lambda x: x) * T_EV
        pts = fpts(EVC, sweep)
        if len(pts) > 1:
            poly(P, pts, L.RED, 1, w=8, glow=True)
        ga = prog(t, c["una"] - 0.2, c["una"] + 0.3)
        P.circle(800, 720, 54, L.CARD, ga)
        P.circle(800, 720, 54, L.RED, ga, stroke=5)
        P.text("1", 800, 742, 64, L.RED, ga, face=C.FONT_BLACK)
        P.text("marcha", 800, 812, 26, L.GRAY, ga, face=C.FONT_SEMI)
        P.pill("eléctrico", 620, CY0 - 40, 28, L.RED, prog(t, c["c0"], c["c0"] + 0.4))
        P.pill("bencina", 640, CY1 - 60, 26, L.GRAY, prog(t, c["c0"], c["c0"] + 0.4))


# =============================================================== escena 6: la carrera 0–100 (experimento propio)
def race_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        t0 = c["cero"]
        st = max(0.0, t - t0)
        # cámara lenta: la carrera dura más que la frase; escala de tiempo para que la llegada caiga en la voz
        k = (c["siete"] - t0 + 0.1) / T_IC
        rt = st / k
        tie = prog(t, c["misma"] - 0.2, c["misma"] + 0.4)
        car(P, 330, 760, "ev", tie, s=0.7)
        car(P, 750, 760, "ice", tie, s=0.7)
        P.pill("150 kW · 1700 kg", 540, 560, 30, L.FG, prog(t, c["peso"] - 0.3, c["peso"] + 0.3))
        P.text("=", 540, 730, 60, L.GRAY, tie, face=C.FONT_BOLD)
        # velocímetros y cronómetros
        ra = prog(t, t0 - 0.4, t0)
        for kind, cx, curve, tf in (("ev", 330, EVC, T_EV), ("ice", 750, ICC, T_IC)):
            done = rt >= tf
            v = 100.0 if done else float(np.interp(min(rt, tf), curve[:, 0], curve[:, 1]))
            tt = min(rt, tf)
            col = (L.RED if kind == "ev" else L.FG) if done else L.FG
            R = 130
            P.circle(cx, 1010, R, L.CARD, ra)
            P.arc_progress(cx, 1010, R - 10, 0.0, L.DIM, ra, w=14)
            rect = skia.Rect(cx - R + 10, 1010 - R + 10, cx + R - 10, 1010 + R - 10)
            P.c.drawArc(rect, 135, 270, False, paint(L.DIM, ra, 14))
            P.c.drawArc(rect, 135, 270 * clamp(v / 100), False, paint(L.RED if kind == "ev" else L.FG, ra, 14))
            P.text(f"{int(v)}", cx, 1030, 70, L.FG, ra, face=C.FONT_BLACK)
            P.text("km/h", cx, 1070, 24, L.GRAY, ra, face=C.FONT_SEMI)
            P.text(f"{tt:.1f} s".replace(".", ","), cx, 1220, 64 if done else 48, col, ra, face=C.FONT_BLACK)
        # resaltado de la llegada
        P.rect(750 - 150, 1160, 750 + 150, 1250, L.FG, 0.12 * prog(t, c["siete"] - 0.1, c["siete"] + 0.3), radius=20)
        P.rect(330 - 150, 1160, 330 + 150, 1250, L.RED, 0.18 * prog(t, c["seis"] - 0.1, c["seis"] + 0.3), radius=20)


# =============================================================== escena 7: a alta velocidad (fuerza vs velocidad)
def limit_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        axes(P, CX0, CY0, CX1, CY1, 1, "velocidad", "empuje")
        F = SIM["force"]; vv = F["v"]
        def pts(arr): return [(CX0 + (CX1 - CX0) * v / 100, CY1 - (CY1 - CY0) * f / FMAX) for v, f in zip(vv, arr)]
        sw = prog(t, c["l0"], c["achica"] + 0.3, lambda x: x)
        poly(P, pts(F["ice"]), L.GRAY, 1, w=6, frac=sw)
        poly(P, pts(F["ev"]), L.RED, 1, w=8, frac=sw)
        # techo de potencia: P / v
        pa = prog(t, c["potencia"] - 0.3, c["potencia"] + 0.3)
        pw = [(CX0 + (CX1 - CX0) * v / 100, CY1 - (CY1 - CY0) * min(FMAX, 150e3 / (v / 3.6)) / FMAX)
              for v in np.linspace(40, 100, 40)]
        for i in range(0, len(pw) - 1, 2):
            P.line(*pw[i], *pw[i + 1], L.FG, pa * 0.8, w=3)
        P.pill("límite de potencia", 720, CY0 + 230, 26, L.FG, pa)
        ha = prog(t, c["achica"] - 0.2, c["achica"] + 0.3)
        P.rect(CX0 + (CX1 - CX0) * 0.62, CY0 + 120, CX1, CY1 - 10, L.RED, 0.10 * ha, radius=18)
        P.pill("eléctrico", 620, CY0 - 40, 26, L.RED, prog(t, c["l0"], c["l0"] + 0.4))
        car(P, 540, 560, "ev", 0)


# =============================================================== escena 8: cierre (vuelve el semáforo)
def close_scene(P, t, a):
    if a <= 0: return
    c = CUE
    street_scene(P, t, a, c["k0"] - 0.2)
    P.pill("todo el empuje desde 0", 540, 740, 28, L.RED, prog(t, c["todo"] - 0.1, c["todo"] + 0.3) * a)


# =============================================================== setup
def setup(tl, data, episode):
    global TL, EP, CHUNKS, CUE
    TL, EP = tl, episode
    c = {}
    c["verde"] = T("hook", "verde"); c["electrico"] = T("hook", "eléctrico"); c["ruido"] = T("hook", "ruido")
    c["como"] = T("hook", "Cómo")
    c["b0"] = T("bencina"); c["explosiones"] = T("bencina", "explosiones"); c["fuerza"] = T("bencina", "fuerza")
    c["vueltas"] = T("bencina", "vueltas")
    c["m0"] = T("marchas"); c["cambiar"] = T("marchas", "cambiar"); c["nadie"] = T("marchas", "nadie")
    c["i0"] = T("imanes"); c["imanes"] = T("imanes", "imanes"); c["corriente"] = T("imanes", "corriente")
    c["fuerza2"] = T("imanes", "fuerza"); c["toda"] = T("imanes", "toda")
    c["c0"] = T("curva"); c["una"] = T("curva", "una"); c["parejo"] = T("curva", "parejo")
    c["r0"] = T("carrera"); c["misma"] = T("carrera", "misma"); c["peso"] = T("carrera", "peso")
    c["cero"] = T("carrera", "cero"); c["siete"] = T("carrera", "siete"); c["seis"] = T("carrera", "seis")
    c["l0"] = T("limite"); c["achica"] = T("limite", "achica"); c["potencia"] = T("limite", "potencia")
    c["k0"] = T("cierre"); c["todo"] = T("cierre", "todo")
    c["end"] = tl.duration
    c["end_im"] = T("curva")
    CUE = c
    CHUNKS = tl.chunks(SUB.measure, max_words=4)


def scene_alpha(t):
    c = CUE
    return {
        "hook": window(t, -1, c["b0"] + 0.15, 0.01, FADE),
        "ice": window(t, c["b0"] - 0.15, c["m0"] + 0.15, FADE, FADE),
        "gear": window(t, c["m0"] - 0.15, c["i0"] + 0.15, FADE, FADE),
        "mag": window(t, c["i0"] - 0.15, c["c0"] + 0.15, FADE, FADE),
        "curve": window(t, c["c0"] - 0.15, c["r0"] + 0.15, FADE, FADE),
        "race": window(t, c["r0"] - 0.15, c["l0"] + 0.15, FADE, FADE),
        "limit": window(t, c["l0"] - 0.15, c["k0"] + 0.15, FADE, FADE),
        "close": window(t, c["k0"] - 0.15, c["end"] + 1, FADE, 0.01),
    }


def compose(P, t):
    al = scene_alpha(t)
    hook_scene(P, t, al["hook"])
    ice_scene(P, t, al["ice"])
    gear_scene(P, t, al["gear"])
    magnet_scene(P, t, al["mag"])
    curve_scene(P, t, al["curve"])
    race_scene(P, t, al["race"])
    limit_scene(P, t, al["limit"])
    close_scene(P, t, al["close"])


def draw_frame(P, t):
    c = CUE
    glow = 0.5 * pulse(t, c["toda"] - 0.1, 1.2) + 0.5 * pulse(t, c["seis"] - 0.1, 1.2) \
        + 0.5 * pulse(t, c["todo"] - 0.1, 1.2)
    L.background(P, t, glow=glow)
    compose(P, t)
    L.vignette(P, 0.5)
    header(P)
    L.sub_band(P)
    SUB.draw(P, CHUNKS, t, **L.SUB_COLORS)


def draw_cover(P, t=0.0):
    L.background(P, 1.0, glow=0.6)
    with P.transform(0, 200, 1.0, cx=540, cy=1000):
        road(P, 1)
        tlight(P, 930, 640, 1.0)
        car(P, 640, ROAD_Y1, "ev", 1)
        car(P, 250, ROAD_Y2, "ice", 1, puff=1.0, t=0.3)
    lines = ["¿POR QUÉ EL", "ELÉCTRICO", "SALE PRIMERO?"]
    s1 = min(100, min(100 * 940 / P.text_width(l, 100, C.FONT_BLACK) for l in lines))
    for k, l in enumerate(lines):
        P.text(l, 540, 470 + k * 112, s1, L.RED if k == 1 else L.FG, 1, face=C.FONT_BLACK)
    L.vignette(P, 0.4)
    header(P)


def sfx_cues(tl):
    c = CUE
    return [(c["verde"], "ding", 0.3), (c["electrico"], "whoosh", 0.3), (c["como"], "pop_low", 0.3),
            (c["b0"], "whoosh_down", 0.25), (c["explosiones"], "thump", 0.3), (c["vueltas"], "riser", 0.25),
            (c["m0"], "whoosh", 0.25), (c["cambiar"], "tick", 0.3), (c["nadie"], "pop_low", 0.3),
            (c["i0"], "whoosh_down", 0.25), (c["corriente"], "pop", 0.25), (c["toda"], "swell", 0.4),
            (c["c0"], "whoosh", 0.25), (c["una"], "pop", 0.3),
            (c["r0"], "whoosh_down", 0.3), (c["cero"], "riser", 0.3), (c["siete"], "tick", 0.3),
            (c["seis"], "ding", 0.4),
            (c["l0"], "whoosh", 0.25), (c["achica"], "pop_low", 0.3),
            (c["k0"], "whoosh_down", 0.3), (c["todo"], "swell", 0.4)]


def music_kw(tl):
    c = CUE
    return {"arp_from": c["i0"], "pulse": (c["r0"], c["l0"]), "quiet": [(c["m0"] + 1.5, c["i0"])]}
