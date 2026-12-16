"""Escenas — «¿Cómo sabe el sensor de retroceso a cuánto está la pared?» (stheq.ia, motion graphics).

Hilo visual: un auto (de lado) retrocede hacia una pared y el parlante pita cada vez más rápido → vista trasera:
los circulitos del parachoques son sensores → un sensor vibra y lanza arcos de sonido; comparación de ondas:
oído (hasta 20 000/s) vs. sensor (más de 40 000/s) → ultrasonido → los arcos chocan con la pared y vuelven
(eco) → cronómetro: 343 m/s, el pulso va y vuelve mientras corre el reloj hasta 0,006 s; flechas de ida y vuelta
de 1 m; cota «1 m» → el auto retrocede otra vez: zonas de 120, 60 y 30 cm en el suelo y el pitido se vuelve
continuo → un poste delgado devuelve poco eco y la nieve tapa el sensor; ojo: hay que mirar → de vuelta al
auto del inicio: lanza, escucha y cronometra; el último cuadro empalma con el primero (loop).
"""
from __future__ import annotations
import math
import numpy as np
import skia
from PIL import Image
from reelforge import config as C
from reelforge import subtitles as SUB
from reelforge import audio as AU
from reelforge.draw import paint
from reelforge.ease import clamp, lerp, prog, window, pulse, out_cubic, out_back, in_out_cubic
from reelforge import marca as L

TL = None; EP = {}; CUE = {}; CHUNKS = []
_IMG = {}
FADE = 0.35

YG = 1160          # suelo
WALL = 170         # cara de la pared
PXM = 380          # px por metro en las vistas generales
SY = YG - 85       # altura del sensor
D0, D1 = 1.6, 0.42 # distancia al inicio y al final del gancho (m)
C_SOUND = 343.0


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


# =============================================================== el pitido
def band(d):
    """Bandas típicas de un manual (Kia): 120–60 cm intermitente, 60–30 más rápido, < 30 continuo."""
    if d > 1.2: return 0
    if d > 0.6: return 1
    if d > 0.3: return 2
    return 3


PER = {1: 0.5, 2: 0.22}
ON = 0.11


def beep_on(t, d):
    b = band(d)
    if b == 0: return False
    if b == 3: return True
    return (t % PER[b]) < ON


def speaker(P, x, y, on, a=1.0):
    """Parlante del auto: se enciende en cada pitido."""
    if a <= 0: return
    poly(P, [(x - 40, y - 22), (x - 14, y - 22), (x + 18, y - 50), (x + 18, y + 50), (x - 14, y + 22), (x - 40, y + 22)],
         L.FG, a)
    for k, r in enumerate((44, 76)):
        rgb = L.RED if on else L.DIM
        rect = skia.Rect(x + 10 - r, y - r, x + 10 + r, y + r)
        P.c.drawArc(rect, -42, 84, False, paint(rgb, a * (1 if on else 0.8), 8))


# =============================================================== escenario lateral
def wall(P, a=1.0, x=WALL, top=650):
    if a <= 0: return
    P.rect(x - 130, top, x, YG, L.CARD, a)
    for k, y in enumerate(range(int(top), YG, 46)):
        P.line(x - 130, y, x, y, L.LINE, a, w=3)
        off = 0 if k % 2 == 0 else 32
        for xx in range(int(x - 130 + off), int(x), 64):
            P.line(xx, y, xx, min(y + 46, YG), L.LINE, a, w=3)
    P.line(x, top, x, YG, L.FG, a, w=5)


def ground(P, a=1.0):
    P.line(0, YG, 1080, YG, L.GRAY, a, w=4)


def car_side(P, xr, a=1.0, glow=0.0, snow=0.0):
    """Auto de lado con la parte trasera en x = xr (mira a la derecha; retrocede hacia la izquierda)."""
    if a <= 0: return
    with P.layer(a):
        poly(P, [(xr + 90, YG - 190), (xr + 190, YG - 330), (xr + 560, YG - 330), (xr + 690, YG - 190)], L.CARD, 1)
        poly(P, [(xr + 90, YG - 190), (xr + 190, YG - 330), (xr + 560, YG - 330), (xr + 690, YG - 190)], L.FG, 1, 5)
        poly(P, [(xr + 128, YG - 198), (xr + 205, YG - 310), (xr + 360, YG - 310), (xr + 360, YG - 198)], L.DIM, 0.8)
        poly(P, [(xr + 385, YG - 310), (xr + 548, YG - 310), (xr + 650, YG - 198), (xr + 385, YG - 198)], L.DIM, 0.8)
        P.rect(xr, YG - 195, xr + 1000, YG - 48, L.CARD, 1, radius=42)
        P.rect(xr, YG - 195, xr + 1000, YG - 48, L.FG, 1, stroke=5, radius=42)
        P.rect(xr - 3, YG - 178, xr + 20, YG - 136, L.RED, 1, radius=8)
        P.line(xr + 60, YG - 118, xr + 900, YG - 118, L.LINE, 1, w=3)
        for wx in (xr + 175, xr + 735):
            P.circle(wx, YG - 52, 58, L.BG, 1)
            P.circle(wx, YG - 52, 58, L.FG, 1, stroke=8)
            P.circle(wx, YG - 52, 20, L.GRAY, 1)
        # sensor en el parachoques
        if glow > 0:
            P.circle(xr + 2, SY, 30, L.RED, 0.45 * glow, blur=10)
        P.circle(xr + 2, SY, 10, L.RED if glow > 0.5 else L.FG, 1)
        if snow > 0:
            for k, (dx, dy, r) in enumerate(((-6, -14, 20), (6, 8, 22), (-14, 12, 16), (10, -20, 14))):
                P.circle(xr + dx, SY + dy, r * out_back(snow), L.WHITE, snow)


def sound_packet(P, sx, sy, wall_x, s, a=1.0, n=3, gap=34, back_a=1.0, half=26, maxr=None):
    """Arcos de sonido a distancia recorrida s (px) desde el sensor. Ida en rojo; vuelta (eco) blanca punteada."""
    if a <= 0: return
    with P.clip_rect(0, 470, 1080, YG - 4):
        _sound_packet(P, sx, sy, wall_x, s, a, n, gap, back_a, half, maxr)


def _sound_packet(P, sx, sy, wall_x, s, a, n, gap, back_a, half, maxr):
    D = sx - wall_x
    for k in range(n):
        sk = s - k * gap
        if sk <= 8: continue
        fade = 1 - 0.28 * k
        if sk < D or maxr is not None:
            if maxr is not None and sk > maxr: continue
            r = sk
            rect = skia.Rect(sx - r, sy - r, sx + r, sy + r)
            P.c.drawArc(rect, 180 - half, 2 * half, False, paint(L.RED, a * fade, 9))
        elif sk < 2 * D and back_a > 0:
            r = sk; xm = 2 * wall_x - sx
            rect = skia.Rect(xm - r, sy - r, xm + r, sy + r)
            pt = paint(L.FG, a * fade * back_a, 7)
            pt.setPathEffect(skia.DashPathEffect.Make([16, 10], 0))
            P.c.drawArc(rect, -half, 2 * half, False, pt)


def xr_of(d, scale=PXM):
    return WALL + d * scale


def hook_d(t):
    c = CUE
    return lerp(D0, D1, prog(t, 0.0, c["ojos"], in_out_cubic))


# =============================================================== 1 · gancho
def side_scene(P, t, d, a, show_speaker=True):
    xr = xr_of(d)
    wall(P, a); ground(P, a)
    on = beep_on(t, d)
    car_side(P, xr, a, glow=1.0 if on else 0.0)
    if show_speaker:
        speaker(P, 170, 600, on, a)
    return xr


def hook_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        d = hook_d(t)
        xr = side_scene(P, t, d, 1)
        # flecha de marcha atrás mientras se mueve
        ma = 1 - prog(t, c["ojos"] - 0.6, c["ojos"])
        P.arrow(xr + 520, 900, xr + 380, 900, L.GRAY, 0.8 * ma, w=6, head=22)
        # distancia desconocida entre pared y auto
        qa = prog(t, c["como0"] - 0.15, c["como0"] + 0.35)
        if qa > 0:
            P.line(WALL + 8, 1240, xr - 8, 1240, L.RED, qa, w=4)
            P.line(WALL + 8, 1222, WALL + 8, 1258, L.RED, qa, w=4)
            P.line(xr - 8, 1222, xr - 8, 1258, L.RED, qa, w=4)
            P.text("? cm", (WALL + xr) / 2, 1222, 40, L.RED, qa, face=C.FONT_BLACK)
        qbadge(P, 900, 610, prog(t, c["ojos"] - 0.15, c["ojos"] + 0.35), 46)


# =============================================================== 2 · los sensores (vista trasera)
SENS_X = (300, 432, 648, 780)
SENS_Y = 1012


def rear_view(P, a, hl=0.0, t=0.0):
    if a <= 0: return
    with P.layer(a):
        poly(P, [(300, 720), (365, 575), (715, 575), (780, 720)], L.CARD, 1)
        poly(P, [(300, 720), (365, 575), (715, 575), (780, 720)], L.FG, 1, 5)
        poly(P, [(335, 708), (385, 598), (695, 598), (745, 708)], L.DIM, 0.8)
        P.rect(210, 715, 870, 1090, L.CARD, 1, radius=56)
        P.rect(210, 715, 870, 1090, L.FG, 1, stroke=5, radius=56)
        P.rect(232, 770, 352, 828, L.RED, 1, radius=12)
        P.rect(728, 770, 848, 828, L.RED, 1, radius=12)
        P.rect(470, 840, 610, 900, L.BG, 1, radius=8)
        P.rect(470, 840, 610, 900, L.GRAY, 1, stroke=3, radius=8)
        P.line(222, 960, 858, 960, L.LINE, 1, w=4)
        P.rect(250, 1090, 345, 1160, L.DIM, 1, radius=10)
        P.rect(735, 1090, 830, 1160, L.DIM, 1, radius=10)
        ground(P, 1)
        for k, x in enumerate(SENS_X):
            P.circle(x, SENS_Y, 17, L.GRAY, 1)
            P.circle(x, SENS_Y, 17, L.FG, 1, stroke=3)
            if hl > 0:
                ph = (t * 1.4 + k * 0.25) % 1.0
                P.circle(x, SENS_Y, 17 + 40 * ph, L.RED, hl * (1 - ph), stroke=4)
                P.circle(x, SENS_Y, 10, L.RED, hl)


def sensors_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        # el auto de lado se acerca a la cámara (zoom al parachoques) y da paso a la vista trasera
        z = prog(t, c["s0"] - 0.05, c["parachoques"] + 0.2, in_out_cubic)
        sa = 1 - prog(t, c["parachoques"] - 0.4, c["parachoques"] + 0.1)
        if sa > 0:
            xr = xr_of(D1)
            with P.transform(0, 0, 1 + 1.2 * z, cx=xr, cy=SY):
                with P.layer(sa):
                    wall(P, 1); ground(P, 1); car_side(P, xr, 1)
        ra = prog(t, c["parachoques"] - 0.3, c["parachoques"] + 0.3)
        hl = prog(t, c["circulitos"] - 0.1, c["circulitos"] + 0.4)
        rear_view(P, ra, hl, t)
        la = prog(t, c["sensores"] - 0.15, c["sensores"] + 0.3)
        if la > 0:
            for x in SENS_X:
                P.line(x, SENS_Y + 26, 540, 1205, L.RED, 0.7 * la, w=3)
            P.pill("sensores", 540, 1228, 34, L.RED, la)


# =============================================================== 3 · un sonido que no oyes
SX3, SY3 = 900, 820


def ear(P, x, y, s, a, crossed=0.0):
    if a <= 0: return
    p = skia.Path()
    p.moveTo(x - 20 * s, y + 50 * s)
    p.cubicTo(x - 10 * s, y + 80 * s, x + 30 * s, y + 70 * s, x + 30 * s, y + 30 * s)
    p.cubicTo(x + 30 * s, y + 5 * s, x + 50 * s, y - 10 * s, x + 50 * s, y - 40 * s)
    p.cubicTo(x + 50 * s, y - 90 * s, x - 50 * s, y - 95 * s, x - 50 * s, y - 30 * s)
    P.c.drawPath(p, paint(L.FG, a, 8 * s))
    p2 = skia.Path(); p2.moveTo(x - 18 * s, y - 25 * s)
    p2.cubicTo(x - 15 * s, y - 55 * s, x + 25 * s, y - 55 * s, x + 20 * s, y - 25 * s)
    P.c.drawPath(p2, paint(L.FG, a, 6 * s))
    if crossed > 0:
        P.line(x - 70 * s, y + 80 * s, lerp(x - 70 * s, x + 70 * s, crossed), lerp(y + 80 * s, y - 90 * s, crossed),
               L.RED, a, w=9 * s)


def sine(P, x0, x1, y, amp, cycles, rgb, a, t, speed=1.0, w=6, frac=1.0):
    if a <= 0 or frac <= 0: return
    n = 220; p = skia.Path()
    xe = lerp(x0, x1, frac)
    for i in range(n + 1):
        x = lerp(x0, xe, i / n)
        u = (x - x0) / (x1 - x0)
        yy = y - amp * math.sin(2 * math.pi * (cycles * u - speed * t))
        (p.moveTo if i == 0 else p.lineTo)(x, yy)
    P.c.drawPath(p, paint(rgb, a, w))


def sound_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        pa = 1 - prog(t, c["oido"] - 0.3, c["oido"] + 0.2)
        if pa > 0:
            with P.layer(pa):
                # trozo de parachoques con un sensor que vibra
                P.rect(SX3 - 20, SY3 - 150, 1120, SY3 + 150, L.CARD, 1, radius=40)
                P.rect(SX3 - 20, SY3 - 150, 1120, SY3 + 150, L.FG, 1, stroke=5, radius=40)
                vib = 4 * math.sin(t * 2 * math.pi * 18) * prog(t, c["lanza"] - 0.1, c["lanza"] + 0.2)
                P.circle(SX3, SY3, 46 + vib, L.GRAY, 1)
                P.circle(SX3, SY3, 46 + vib, L.FG, 1, stroke=4)
                P.circle(SX3, SY3, 18, L.RED, 1)
                ea = prog(t, c["lanza"] - 0.1, c["lanza"] + 0.3)
                for k in range(6):
                    s = ((t - c["lanza"]) * 380 + k * 120) % 720
                    if t < c["lanza"] or s < 60: continue
                    rect = skia.Rect(SX3 - s, SY3 - s, SX3 + s, SY3 + s)
                    P.c.drawArc(rect, 180 - 28, 56, False, paint(L.RED, ea * (1 - s / 720), 8))
                oa = prog(t, c["oyes"] - 0.15, c["oyes"] + 0.3)
                ear(P, 200, 600, 1.0, oa, crossed=prog(t, c["oyes"], c["oyes"] + 0.4, out_cubic))
        # comparación de vibraciones
        wa = prog(t, c["oido"] - 0.1, c["oido"] + 0.4)
        if wa > 0:
            ear(P, 150, 640, 0.65, wa)
            P.text("tu oído: hasta", 250, 620, 34, L.GRAY, wa, face=C.FONT_SEMI, align="left")
            na = prog(t, c["veinte"] - 0.1, c["veinte"] + 0.3)
            P.text("20 000 por segundo", 250, 668, 42, L.FG, na, face=C.FONT_BOLD, align="left")
            sine(P, 110, 970, 790, 52, 3, L.GRAY, wa, t, speed=1.2, frac=prog(t, c["veinte"] - 0.2, c["veinte"] + 0.6))
        sa = prog(t, c["sensor"] - 0.1, c["sensor"] + 0.3)
        if sa > 0:
            P.circle(150, 920, 30, L.GRAY, sa); P.circle(150, 920, 30, L.FG, sa, stroke=4)
            P.circle(150, 920, 11, L.RED, sa)
            P.text("el sensor: más de", 250, 908, 34, L.GRAY, sa, face=C.FONT_SEMI, align="left")
            ca = prog(t, c["cuarenta"] - 0.1, c["cuarenta"] + 0.3)
            P.text("40 000 por segundo", 250, 956, 42, L.RED, ca, face=C.FONT_BOLD, align="left")
            sine(P, 110, 970, 1075, 52, 7, L.RED, sa, t, speed=2.8,
                 frac=prog(t, c["cuarenta"] - 0.2, c["cuarenta"] + 0.6))
        ua = prog(t, c["ultra"] - 0.1, c["ultra"] + 0.3)
        if ua > 0:
            P.pill("ultrasonido", 540, 1225, 44, L.RED, ua)


# =============================================================== 4–5 · eco y cronómetro (vista ampliada)
XR2 = 770          # parte trasera del auto en la vista ampliada (1 m = 600 px)
D2 = XR2 - WALL


def packet_s(t, t0, t_hit, t_back):
    """Distancia recorrida por el pulso (px): 0 → D2 entre t0 y t_hit, D2 → 2·D2 entre t_hit y t_back."""
    if t < t0: return -1
    if t < t_hit: return lerp(0, D2, (t - t0) / (t_hit - t0))
    if t < t_back: return lerp(D2, 2 * D2, (t - t_hit) / (t_back - t_hit))
    return 2 * D2 + (t - t_back) * 600


def stopwatch(P, x, y, r, a, frac, txt, rgb=L.FG):
    if a <= 0: return
    P.circle(x, y, r, L.CARD, a)
    P.circle(x, y, r, L.FG, a, stroke=6)
    P.rect(x - 14, y - r - 24, x + 14, y - r - 6, L.FG, a, radius=4)
    P.c.drawArc(skia.Rect(x - r + 12, y - r + 12, x + r - 12, y + r - 12), -90, 360 * clamp(frac), True,
                paint(L.RED, 0.35 * a))
    ang = -math.pi / 2 + 2 * math.pi * frac
    P.line(x, y, x + (r - 18) * math.cos(ang), y + (r - 18) * math.sin(ang), L.RED, a, w=6)
    P.circle(x, y, 7, L.FG, a)
    if txt:
        P.text(txt, x + r + 30, y + 24, 66, rgb, a, face=C.FONT_BLACK, align="left")


def echo_layout(P, t, a, glow=0.0):
    wall(P, a, top=700); ground(P, a); car_side(P, XR2, a, glow=glow)


def echo_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        s = packet_s(t, c["e0"] + 0.1, c["pared_e"] + 0.15, c["sensor_e"] + 0.1)
        arrive = pulse(t, c["sensor_e"] + 0.1, 0.8)
        echo_layout(P, t, 1, glow=max(arrive, 1.0 if 0 <= s < 60 else 0))
        if s >= 0 and s < 2 * D2 + 20:
            sound_packet(P, XR2 + 2, SY, WALL, s, 1)
        # destello al chocar
        hit = pulse(t, c["pared_e"] + 0.15, 0.6)
        if hit > 0:
            P.line(WALL, SY - 120, WALL, SY + 80, L.RED, hit, w=10, glow=True)
        ea = prog(t, c["eco"] - 0.15, c["eco"] + 0.3)
        P.pill("eco", 470, 900, 40, L.FG, ea)


def time_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        # pulso de repaso (cuando dice «viaja»), y el pulso cronometrado (de «seis» a «vuelta»)
        s1 = packet_s(t, c["viaja"] - 0.1, c["viaja"] + 0.9, c["viaja"] + 1.9)
        s2 = packet_s(t, c["seis"] - 0.1, c["ida"] + 0.25, c["vuelta"] + 0.35)
        arrive = pulse(t, c["vuelta"] + 0.35, 0.8)
        echo_layout(P, t, 1, glow=arrive)
        if 0 <= s2:
            if s2 < 2 * D2 + 20: sound_packet(P, XR2 + 2, SY, WALL, s2, 1)
        elif 0 <= s1 < 2 * D2 + 20:
            sound_packet(P, XR2 + 2, SY, WALL, s1, 0.8)
        # cronómetro
        wa = prog(t, c["crono"] - 0.15, c["crono"] + 0.35)
        u = clamp(s2 / (2 * D2)) if s2 >= 0 else 0.0
        secs = 2.0 / C_SOUND * u
        txt = f"{secs:.3f} s".replace(".", ",")
        stopwatch(P, 240, 580, 78, wa, u, txt, rgb=L.RED if u >= 1 else L.FG)
        # velocidad del sonido
        va = prog(t, c["n343"] - 0.15, c["n343"] + 0.3)
        P.pill("343 m/s", 540, 790, 38, L.FG, va * (1 - prog(t, c["metro"] - 0.4, c["metro"])))
        # flechas de ida y vuelta (debajo del suelo)
        ia = prog(t, c["ida"] - 0.15, c["ida"] + 0.25)
        P.text("ida: 1 m", 470, 1206, 30, L.RED, ia, face=C.FONT_BOLD)
        P.arrow(XR2 - 10, 1228, WALL + 10, 1228, L.RED, ia, w=5, head=20, frac=prog(t, c["ida"] - 0.2, c["ida"] + 0.4))
        ba = prog(t, c["vuelta"] - 0.15, c["vuelta"] + 0.25)
        P.text("vuelta: 1 m", 470, 1268, 30, L.FG, ba, face=C.FONT_BOLD)
        P.arrow(WALL + 10, 1288, XR2 - 10, 1288, L.FG, ba, w=5, head=20,
                frac=prog(t, c["vuelta"] - 0.2, c["vuelta"] + 0.4))
        # total recorrido
        # la respuesta: la pared está a 1 m
        ma = prog(t, c["metro"] - 0.2, c["metro"] + 0.3)
        if ma > 0:
            y = 850
            P.line(WALL + 6, y, lerp(WALL + 6, XR2 - 6, out_cubic(ma)), y, L.RED, ma, w=6)
            P.line(WALL + 6, y - 22, WALL + 6, y + 22, L.RED, ma, w=6)
            P.line(XR2 - 6, y - 22, XR2 - 6, y + 22, L.RED, ma, w=6)
            P.text("1 m", (WALL + XR2) / 2, y - 26, 96 * (0.8 + 0.2 * out_back(ma)), L.RED, ma, face=C.FONT_BLACK)


# =============================================================== 6 · el pitido se acelera
def beep_d(t):
    c = CUE
    if t < c["treinta"]:
        return lerp(1.45, 0.31, prog(t, c["p0"] + 0.2, c["treinta"], in_out_cubic))
    return lerp(0.31, 0.22, prog(t, c["treinta"], c["continuo"] + 0.3, out_cubic))


ZONES = ((1.2, 0.6, L.DIM, 0.55), (0.6, 0.3, L.GRAY, 0.6), (0.3, 0.0, L.RED, 0.9))


def beep_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        d = beep_d(t)
        za = prog(t, c["cerca"] - 0.2, c["cerca"] + 0.4)
        for k, (d_far, d_near, rgb, al) in enumerate(ZONES):
            x0, x1 = xr_of(d_near), xr_of(d_far)
            hl = 1.0 if band(d) == k + 1 else 0.45
            P.rect(x0, YG + 8, x1, YG + 34, rgb, za * al * hl)
        for v, lab in ((1.2, "120"), (0.6, "60"), (0.3, "30 cm")):
            ta = za if v != 0.3 else max(za * 0.6, prog(t, c["treinta"] - 0.15, c["treinta"] + 0.25))
            P.text(lab, xr_of(v), YG + 80, 30, L.RED if v == 0.3 and t > c["treinta"] - 0.1 else L.GRAY, ta,
                   face=C.FONT_BOLD)
        side_scene(P, t, d, 1)
        # lectura en centímetros
        P.text(f"{int(round(d * 100))} cm", 1000, 625, 92, L.RED if band(d) == 3 else L.FG, 1,
               face=C.FONT_BLACK, align="right")
        # tira del pitido: marcas que pasan
        x0, x1, y = 290, 1000, 700
        P.line(x0, y, x1, y, L.LINE, 1, w=3)
        n = 300; span = 2.4
        for i in range(n):
            u0, u1 = i / n, (i + 1) / n
            tt = t - span * (1 - u0)
            if beep_on(tt, beep_d(tt)):
                P.line(lerp(x0, x1, u0), y, lerp(x0, x1, u1) + 0.5, y, L.RED, 1, w=18, cap="butt")
        ca = prog(t, c["continuo"] - 0.15, c["continuo"] + 0.3)
        P.text("continuo", x1, 760, 32, L.RED, ca, face=C.FONT_BOLD, align="right")


# =============================================================== 7 · los límites
POLE = 300


def snowflake(P, x, y, r, a):
    if a <= 0: return
    for k in range(3):
        ang = k * math.pi / 3
        dx, dy = r * math.cos(ang), r * math.sin(ang)
        P.line(x - dx, y - dy, x + dx, y + dy, L.FG, a, w=7)
        for sgn in (1, -1):
            bx, by = x + sgn * dx * 0.6, y + sgn * dy * 0.6
            for dd in (0.5, -0.5):
                P.line(bx, by, bx + sgn * r * 0.3 * math.cos(ang + dd * 1.6),
                       by + sgn * r * 0.3 * math.sin(ang + dd * 1.6), L.FG, a, w=5)


def eye(P, x, y, s, a, rgb=L.FG):
    if a <= 0: return
    p = skia.Path(); p.moveTo(x - 90 * s, y)
    p.quadTo(x, y - 80 * s, x + 90 * s, y); p.quadTo(x, y + 80 * s, x - 90 * s, y); p.close()
    P.c.drawPath(p, paint(rgb, a, 8 * s))
    P.circle(x, y, 26 * s, rgb, a)


def limit_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        xr = 720
        wa = 1 - prog(t, c["l0"] - 0.1, c["poste"])
        wall(P, wa); ground(P, 1)
        snow = prog(t, c["nieve"] - 0.1, c["nieve"] + 0.4)
        car_side(P, xr, 1, snow=snow)
        # poste delgado
        pa = prog(t, c["poste"] - 0.15, c["poste"] + 0.3)
        P.rect(POLE - 9, 720, POLE + 9, YG, L.FG, pa, radius=6)
        # el sonido sigue de largo y vuelve muy poco eco
        if pa > 0:
          with P.clip_rect(0, 470, 1080, YG - 4):
              ss = ((t - c["poste"]) * 520) % 900
              amp = 1 - 0.75 * snow
              for k in range(3):
                  sk = ss - k * 34
                  if sk <= 8: continue
                  rect = skia.Rect(xr - sk, SY - sk, xr + sk, SY + sk)
                  P.c.drawArc(rect, 180 - 26, 52, False, paint(L.RED, pa * amp * (1 - 0.28 * k) * (1 - sk / 900), 9))
              dist = xr - POLE
              for k in range(2):
                  sk = ss - dist - k * 34
                  if sk <= 8 or sk > dist: continue
                  rect = skia.Rect(POLE - sk, SY - sk, POLE + sk, SY + sk)
                  pt = paint(L.FG, 0.3 * pa * amp, 4)
                  pt.setPathEffect(skia.DashPathEffect.Make([10, 12], 0))
                  P.c.drawArc(rect, -12, 24, False, pt)
        ea = prog(t, c["poco"] - 0.15, c["poco"] + 0.3)
        P.pill("muy poco eco", 520, 900, 34, L.FG, ea * (1 - prog(t, c["mirar"] - 0.4, c["mirar"])))
        snowflake(P, xr + 60, 900, 46 * out_back(snow) if snow > 0 else 0, snow)
        ma = prog(t, c["mirar"] - 0.2, c["mirar"] + 0.3)
        eye(P, 540, 640, 1.0, ma, L.RED)


# =============================================================== 8 · cierre (vuelve al gancho)
def close_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        xr = xr_of(D0)
        D = xr - WALL
        s = -1
        if t >= c["lanza2"] - 0.05:
            s = lerp(0, D, prog(t, c["lanza2"] - 0.05, c["escucha"] + 0.1)) if t < c["escucha"] + 0.1 else \
                lerp(D, 2 * D, prog(t, c["escucha"] + 0.1, c["eco2"] + 0.2))
        glow = pulse(t, c["eco2"] + 0.2, 0.8)
        wall(P, 1); ground(P, 1)
        car_side(P, xr, 1, glow=max(glow, 1.0 if 0 <= s < 60 else 0))
        speaker(P, 170, 600, False, 1)
        if 0 <= s < 2 * D:
            sound_packet(P, xr + 2, SY, WALL, s, 1 - prog(t, c["eco2"] + 0.1, c["eco2"] + 0.3))
        qbadge(P, 900, 610, clamp(prog(t, c["k0"] - 0.1, c["k0"] + 0.3) * (1 - prog(t, c["lanza2"] - 0.3, c["lanza2"]))), 46)
        # cronómetro pequeño
        wa = prog(t, c["crono2"] - 0.15, c["crono2"] + 0.3) * (1 - prog(t, c["end"] - 0.6, c["end"] - 0.15))
        u = prog(t, c["crono2"] - 0.1, c["crono2"] + 0.9)
        secs = 2 * D0 / C_SOUND * u
        stopwatch(P, 520, 620, 62, wa, u, f"{secs:.3f} s".replace(".", ","))


# =============================================================== setup
def _beep_sfx():
    t = np.arange(int(0.1 * AU.SR)) / AU.SR
    env = np.minimum(1, t / 0.006) * np.minimum(1, (0.1 - t) / 0.02)
    return (np.sin(2 * np.pi * 2350 * t) * env * 0.16).astype(np.float32)


def _beep_long():
    dur = 2.2
    t = np.arange(int(dur * AU.SR)) / AU.SR
    env = np.minimum(1, t / 0.01) * np.clip((dur - t) / 0.25, 0, 1)
    return (np.sin(2 * np.pi * 2350 * t) * env * 0.16).astype(np.float32)


AU.SFX["beep"] = _beep_sfx
AU.SFX["beep_long"] = _beep_long


def setup(tl, data, episode):
    global TL, EP, CHUNKS, CUE
    TL, EP = tl, episode
    c = {}
    c["pitido"] = T("hook", "pitido"); c["acelera"] = T("hook", "acelera"); c["como0"] = T("hook", "Cómo")
    c["ojos"] = T("hook", "ojos")
    c["s0"] = T("sensores"); c["parachoques"] = T("sensores", "parachoques")
    c["circulitos"] = T("sensores", "circulitos"); c["sensores"] = T("sensores", "sensores")
    c["g0"] = T("grito"); c["lanza"] = T("grito", "lanza"); c["oyes"] = T("grito", "oyes")
    c["oido"] = T("grito", "oído"); c["veinte"] = T("grito", "veinte"); c["sensor"] = T("grito", "sensor")
    c["cuarenta"] = T("grito", "cuarenta"); c["ultra"] = T("grito", "ultrasonido")
    c["e0"] = T("eco"); c["pared_e"] = T("eco", "pared"); c["sensor_e"] = T("eco", "sensor"); c["eco"] = T("eco", "eco")
    c["t0"] = T("tiempo"); c["crono"] = T("tiempo", "cronómetro"); c["viaja"] = T("tiempo", "viaja")
    c["n343"] = T("tiempo", "343"); c["seis"] = T("tiempo", "seis"); c["dos"] = T("tiempo", "dos")
    c["ida"] = T("tiempo", "ida"); c["vuelta"] = T("tiempo", "vuelta"); c["metro"] = T("tiempo", "metro", which=2)
    c["p0"] = T("pitido"); c["cerca"] = T("pitido", "cerca"); c["acelera2"] = T("pitido", "acelera")
    c["treinta"] = T("pitido", "treinta"); c["continuo"] = T("pitido", "continuo")
    c["l0"] = T("limite"); c["poste"] = T("limite", "poste"); c["nieve"] = T("limite", "nieve")
    c["poco"] = T("limite", "poco"); c["mirar"] = T("limite", "mirar")
    c["k0"] = T("cierre"); c["lanza2"] = T("cierre", "Lanza"); c["escucha"] = T("cierre", "escucha")
    c["eco2"] = T("cierre", "eco"); c["crono2"] = T("cierre", "cronometra")
    c["end"] = tl.duration
    CUE = c
    CHUNKS = tl.chunks(SUB.measure, max_words=4)


def scene_alpha(t):
    c = CUE
    return {
        "hook": window(t, -1, c["s0"] + 0.02, 0.01, 0.01),
        "sensors": window(t, c["s0"], c["g0"] + 0.15, 0.01, FADE),
        "sound": window(t, c["g0"] - 0.15, c["e0"] + 0.15, FADE, FADE),
        "echo": window(t, c["e0"] - 0.15, c["t0"] + 0.02, FADE, 0.01),
        "time": window(t, c["t0"], c["p0"] + 0.15, 0.01, FADE),
        "beep": window(t, c["p0"] - 0.15, c["l0"] + 0.02, FADE, 0.01),
        "limit": window(t, c["l0"], c["k0"] + 0.15, 0.01, FADE),
        "close": window(t, c["k0"] - 0.15, c["end"] + 1, FADE, 0.01),
    }


def compose(P, t):
    al = scene_alpha(t)
    hook_scene(P, t, al["hook"])
    sensors_scene(P, t, al["sensors"])
    sound_scene(P, t, al["sound"])
    echo_scene(P, t, al["echo"])
    time_scene(P, t, al["time"])
    beep_scene(P, t, al["beep"])
    limit_scene(P, t, al["limit"])
    close_scene(P, t, al["close"])


def draw_frame(P, t):
    c = CUE
    glow = 0.5 * pulse(t, c["ultra"] - 0.1, 1.2) + 0.6 * pulse(t, c["metro"] - 0.1, 1.4) \
        + 0.4 * pulse(t, c["continuo"] - 0.1, 1.2)
    L.background(P, t, glow=glow)
    compose(P, t)
    L.vignette(P, 0.5)
    header(P)
    L.sub_band(P)
    SUB.draw(P, CHUNKS, t, **L.SUB_COLORS)


def draw_cover(P, t=0.0):
    L.background(P, 1.0, glow=0.6)
    with P.transform(0, 170, 0.92, cx=540, cy=960):
        wall(P, 1); ground(P, 1)
        xr = xr_of(0.5)
        car_side(P, xr, 1, glow=1.0)
        sound_packet(P, xr + 2, SY, WALL, 170, 1)
        sound_packet(P, xr + 2, SY, WALL, 2 * (xr - WALL) - 60, 1)
    lines = ["¿CÓMO SABE", "A CUÁNTO ESTÁ", "LA PARED?"]
    s1 = min(110, min(110 * 900 / P.text_width(l, 110, C.FONT_BLACK) for l in lines))
    for k, l in enumerate(lines):
        P.text(l, 540, 520 + k * 118, s1, L.RED if k == 1 else L.FG, 1, face=C.FONT_BLACK)
    L.vignette(P, 0.4)
    header(P)


def _beep_cues(t0, t1, dfun, gain=0.5):
    out = []; prev = False; dt = 1 / 240
    t = t0
    long_started = False
    while t < t1:
        d = dfun(t)
        if band(d) == 3:
            if not long_started:
                out.append((t, "beep_long", gain)); long_started = True
        else:
            on = beep_on(t, d)
            if on and not prev: out.append((t, "beep", gain))
            prev = on
        t += dt
    return out


def sfx_cues(tl):
    c = CUE
    cues = [(c["como0"], "pop", 0.25),
            (c["s0"], "whoosh", 0.25), (c["sensores"], "pop", 0.3),
            (c["g0"], "whoosh_down", 0.25), (c["oyes"], "tick", 0.25), (c["ultra"], "ding", 0.3),
            (c["e0"], "whoosh", 0.2), (c["pared_e"] + 0.15, "tick", 0.3), (c["sensor_e"] + 0.1, "pop", 0.3),
            (c["crono"], "tick", 0.3), (c["seis"], "riser", 0.2), (c["metro"], "ding", 0.4),
            (c["p0"], "whoosh_down", 0.25),
            (c["l0"], "whoosh", 0.25), (c["mirar"], "pop", 0.3),
            (c["k0"], "whoosh_down", 0.3), (c["eco2"] + 0.2, "swell", 0.35)]
    # pitidos reales del gancho y de la escena del pitido (bajos, bajo la voz)
    cues += _beep_cues(0.0, c["s0"], hook_d, 0.45)
    cues += _beep_cues(c["p0"], c["l0"] - 0.1, beep_d, 0.45)
    return cues


def music_kw(tl):
    c = CUE
    return {"arp_from": c["e0"], "pulse": (c["p0"], c["l0"]), "quiet": [(c["seis"], c["metro"] + 0.3)]}
