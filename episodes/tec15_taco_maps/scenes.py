"""Escenas — «¿Cómo sabe Google Maps que hay taco?» (stheq.ia, motion graphics).

Hilo visual: un mapa visto desde arriba (manzanas, calles y una avenida). Cuadro 0: la avenida está vacía y se pinta
de rojo («taco») → flashback: una persona camina tirando un carrito lleno de celulares; la avenida se pone roja
detrás de ella → el mapa se apaga: un ojo tachado («no ve en vivo») y «?» → dos calles con autos: cada auto lleva un
celular que emite su posición y velocidad; la calle rápida se pinta blanca («despejada») y la lenta, roja («taco»)
→ vuelve el carrito: sus 99 puntos se convierten en una fila de autos fantasma detenidos → gráfico de un viernes:
la curva histórica (gris), los puntos en vivo (rojo) y la predicción de la IA hasta «cuando llegues»; «97 %» →
cierre: la avenida vacía y roja, y sobre ella aparecen los celulares (empalma con el inicio).
"""
from __future__ import annotations
import math, random
import numpy as np
import skia
from PIL import Image
from reelforge import config as C
from reelforge import subtitles as SUB
from reelforge import audio as AU
from reelforge.draw import paint
from reelforge.ease import clamp, lerp, lerp_c, prog, window, pulse, out_cubic, out_back, in_out_cubic, smooth
from reelforge import marca as L

COVER = False
TL = None; EP = {}; CUE = {}; CHUNKS = []
_IMG = {}
K = {}
FADE = 0.35

MX0, MY0, MX1, MY1 = 50, 500, 1030, 1290   # marco del mapa
AY = 900                                    # avenida principal
RX0, RX1 = 50, 1030                         # extremos de la avenida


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


def keyed(t, keys):
    if t <= keys[0][0]: return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            return lerp(v0, v1, in_out_cubic((t - t0) / max(t1 - t0, 1e-6)))
    return keys[-1][1]


# =============================================================== piezas
def city(P, a=1.0):
    """Manzanas y calles secundarias del mapa (fondo)."""
    if a <= 0: return
    with P.layer(a), P.clip_rect(MX0, MY0, MX1, MY1):
        P.rect(MX0, MY0, MX1, MY1, (0.075, 0.075, 0.075), 1, radius=28)
        xs = [MX0, 250, 470, 700, 900, MX1]
        ys = [MY0, 690, AY, 1110, MY1]
        for i in range(len(xs) - 1):
            for j in range(len(ys) - 1):
                x0, x1 = xs[i] + 22, xs[i + 1] - 22
                y0, y1 = ys[j] + (36 if ys[j] == AY else 18), ys[j + 1] - (36 if ys[j + 1] == AY else 18)
                if x1 > x0 and y1 > y0:
                    P.rect(x0, y0, x1, y1, L.CARD, 1, radius=10)
        # parque
        P.rect(492, 1146, 678, 1254, (0.10, 0.10, 0.10), 1, radius=10)
        for k in range(5):
            P.circle(520 + k * 36, 1200 + 14 * math.sin(k * 1.7), 10, L.DIM, 1)
    P.rect(MX0, MY0, MX1, MY1, L.LINE, a, stroke=3, radius=28)


def avenue(P, a=1.0, red=0.0, red_x0=RX0, red_x1=RX1, white=0.0):
    """Avenida principal con la capa de tráfico (rojo = taco)."""
    if a <= 0: return
    with P.layer(a), P.clip_rect(MX0, MY0, MX1, MY1):
        P.line(RX0 - 20, AY, RX1 + 20, AY, L.DIM, 1, w=56, cap="butt")
        P.line(RX0 - 20, AY, RX1 + 20, AY, (0.13, 0.13, 0.13), 1, w=48, cap="butt")
        for k in range(14):
            x = RX0 + 20 + k * 74
            P.line(x, AY, x + 34, AY, L.DIM, 1, w=3)
        if white > 0:
            P.line(RX0 - 20, AY, RX1 + 20, AY, L.FG, 0.85 * white, w=14, cap="butt")
        if red > 0 and red_x1 > red_x0:
            P.c.drawLine(red_x0, AY, red_x1, AY, paint(L.RED, 0.35 * red, 40, blur=14, cap="butt"))
            P.c.drawLine(red_x0, AY, red_x1, AY, paint(L.RED, red, 16, cap="butt"))


def phone(P, x, y, s=1.0, a=1.0, lit=1.0):
    if a <= 0: return
    w, h = 13 * s, 22 * s
    P.rect(x - w, y - h, x + w, y + h, L.BG, a, radius=4 * s)
    P.rect(x - w, y - h, x + w, y + h, L.FG, a, stroke=2.5 * s, radius=4 * s)
    P.rect(x - w + 3 * s, y - h + 5 * s, x + w - 3 * s, y + h - 6 * s, L.FG, 0.35 * lit * a, radius=2 * s)


def walker(P, x, y, t, a=1.0, walking=1.0, s=1.0):
    """Persona vista de lado tirando de un carrito con celulares (camina hacia la derecha)."""
    if a <= 0: return
    ph = t * 7.0 * walking
    with P.layer(a), P.transform(x, y, s, cx=0, cy=0):
        # carrito (detrás, a la izquierda)
        cx0 = -230
        P.line(cx0 + 150, -40, -18, -70, L.GRAY, 1, w=5)                      # manilla
        P.rect(cx0, -110, cx0 + 160, -10, L.CARD, 1, radius=10)
        P.rect(cx0, -110, cx0 + 160, -10, L.FG, 1, stroke=4, radius=10)
        for i in range(5):
            for j in range(2):
                phone(P, cx0 + 22 + i * 29, -128 + j * 46, 0.85, 1, 0.6 + 0.4 * math.sin(t * 3 + i + j))
        for wx in (cx0 + 34, cx0 + 126):
            P.circle(wx, 2, 16, L.BG, 1); P.circle(wx, 2, 16, L.FG, 1, stroke=4)
            q = -t * 5 * walking
            P.line(wx, 2, wx + 12 * math.cos(q), 2 + 12 * math.sin(q), L.GRAY, 1, w=3)
        # persona
        P.circle(0, -168, 20, L.FG, 1)
        P.line(0, -146, 4, -72, L.FG, 1, w=10)
        P.line(2, -128, -16, -72, L.FG, 1, w=7)                                # brazo que tira
        P.line(2, -128, 22 + 8 * math.sin(ph), -90, L.FG, 1, w=7)
        P.line(4, -72, 4 + 22 * math.sin(ph), 18, L.FG, 1, w=8)
        P.line(4, -72, 4 - 22 * math.sin(ph), 18, L.FG, 1, w=8)


def car(P, x, y, a=1.0, rgb=None, ghost=False, s=1.0):
    """Auto visto desde arriba (mirando a la derecha)."""
    if a <= 0: return
    rgb = rgb or L.FG
    w, h = 40 * s, 19 * s
    P.rect(x - w, y - h, x + w, y + h, L.BG if ghost else L.CARD, a * (0.7 if ghost else 1), radius=9 * s)
    P.rect(x - w, y - h, x + w, y + h, rgb, a, stroke=3, radius=9 * s)
    P.rect(x + w * 0.18, y - h + 5 * s, x + w * 0.55, y + h - 5 * s, rgb, 0.35 * a, radius=4 * s)


def ping(P, x, y, t, a=1.0, ph=0.0):
    if a <= 0: return
    for k in range(2):
        f = ((t * 0.9 + ph + k * 0.5) % 1.0)
        P.circle(x, y, 10 + 40 * f, L.RED, a * 0.7 * (1 - f), stroke=3)
    P.circle(x, y, 8, L.RED, a)


def eye(P, x, y, s, a, slash=0.0):
    if a <= 0: return
    with P.layer(a), P.transform(x, y, s, cx=0, cy=0):
        pth = skia.Path(); pth.moveTo(-150, 0); pth.quadTo(0, -120, 150, 0); pth.quadTo(0, 120, -150, 0); pth.close()
        P.c.drawPath(pth, paint(L.BG, 1)); P.c.drawPath(pth, paint(L.FG, 1, 8))
        P.circle(0, 0, 48, L.FG, 1); P.circle(0, 0, 20, L.BG, 1)
        if slash > 0:
            P.line(-150, -110, lerp(-150, 150, slash), lerp(-110, 110, slash), L.BG, 1, w=26)
            P.line(-150, -110, lerp(-150, 150, slash), lerp(-110, 110, slash), L.RED, 1, w=12)


# =============================================================== escenas
def mapsc(P, t, a):
    """Mapa con la avenida: gancho, carrito, revelación y cierre."""
    if a <= 0: return
    c = CUE
    with P.layer(a):
        city(P, 1)
        # --- capa roja de la avenida
        hook_red = (0.55 + 0.45 * prog(t, 0, c["rojo"] + 0.25, smooth)) * (1 - prog(t, c["k0"] - 0.1, c["k0"] + 0.3))
        px = keyed(t, K["px"])
        in_walk = window(t, c["k0"] - 0.1, c["p0"] + 0.2, 0.4, 0.01) + window(t, c["r0"] - 0.2, c["f0"] + 0.2, 0.4, 0.01)
        walk_red = prog(t, c["k0"] + 0.4, c["k0"] + 1.0) * in_walk
        close_red = prog(t, c["c0"] - 0.2, c["c0"] + 0.4)
        revela = prog(t, c["autos"] - 0.2, c["autos"] + 0.6)
        if hook_red > 0 or close_red > 0:
            avenue(P, 1, red=max(hook_red, close_red))
        else:
            # detrás del carrito se pinta rojo; con la revelación, toda la fila de autos fantasma
            avenue(P, 1, red=walk_red, red_x0=lerp(px - 360, RX0, revela), red_x1=lerp(px + 30, RX1, revela))
        # --- etiqueta «vacía» del gancho
        P.pill("0 autos", 790, 820, 32, L.FG, window(t, -1, c["k0"], 0.01, 0.3), fill_a=0.06)
        P.pill("taco", 300, 820, 40, L.RED, window(t, c["rojo"] - 0.05, c["k0"], 0.3, 0.3), fill_a=0.12)
        q = window(t, c["porque"] - 0.15, c["k0"] + 0.05, 0.3, 0.3)
        if q > 0:
            P.text("?", 540, 1100 + 6 * math.sin(t * 3), 170, L.RED, q, face=C.FONT_BLACK)
        # --- autos fantasma (revelación): los 99 puntos se vuelven autos detenidos
        if revela > 0 and in_walk > 0:
            rnd = random.Random(2)
            for k in range(13):
                gx = RX0 + 40 + k * 78
                d = abs(gx - px) / 900
                f = clamp((revela - d * 0.6) / 0.4)
                if f <= 0: continue
                car(P, gx, AY + rnd.uniform(-2, 2), f * 0.9 * in_walk, rgb=L.RED, ghost=True, s=0.82)
        # --- persona con el carrito
        wa = in_walk
        if wa > 0:
            walking = 1 - prog(t, c["taco1"] + 0.6, c["p0"]) + prog(t, c["r0"], c["r0"] + 0.3) * (1 - revela)
            walker(P, px, AY - 30, t, wa * (1 - 0.55 * revela), walking=clamp(walking), s=0.95)
            ca = window(t, c["n99"] - 0.1, c["p0"] + 0.1, 0.3, 0.3)
            P.pill("99 celulares", px - 120, 640, 38, L.FG, ca, fill_a=0.06)
            P.pill("Berlín · 2020", 540, 560, 30, L.GRAY, window(t, c["k0"] + 0.1, c["p0"] + 0.1, 0.4, 0.3), fill_a=0.05)
            P.pill("taco", px + 170, 820, 40, L.RED, window(t, c["taco1"] - 0.05, c["p0"] + 0.1, 0.3, 0.3), fill_a=0.12)
            P.pill("a paso de persona", 540, 1040, 34, L.FG, window(t, c["paso"] - 0.2, c["autos"] + 0.1, 0.3, 0.3), fill_a=0.06)
            P.pill("99 autos casi detenidos", 540, 1040, 40, L.RED, window(t, c["autos"] - 0.05, c["f0"] + 0.1, 0.3, 0.3), fill_a=0.12)
            P.pill("para el mapa", 540, 640, 32, L.GRAY, window(t, c["mapa"] - 0.1, c["f0"] + 0.1, 0.3, 0.3), fill_a=0.05)
        # --- cierre: sobre la avenida vacía aparecen los celulares
        cp = prog(t, c["cel2"] - 0.25, c["cel2"] + 0.4, out_back)
        if cp > 0:
            rnd = random.Random(8)
            for k in range(11):
                gx = RX0 + 70 + k * 88
                f = clamp(cp * 1.3 - k * 0.03)
                phone(P, gx, AY - 2 + rnd.uniform(-4, 4), 0.9 * clamp(f), clamp(f))
        P.pill("no ve autos", 300, 1060, 34, L.FG, window(t, c["autos2"] - 0.15, c["end"] + 1, 0.3, 0.01), fill_a=0.06)
        P.pill("ve celulares", 780, 1060, 38, L.RED, prog(t, c["cel2"] - 0.1, c["cel2"] + 0.3), fill_a=0.12)


def blind(P, t, a):
    """Google no ve las calles en vivo."""
    if a <= 0: return
    c = CUE
    with P.layer(a):
        city(P, 0.35)
        avenue(P, 0.35)
        e = prog(t, c["p0"] - 0.1, c["p0"] + 0.4, out_back)
        eye(P, 540, 860, 0.9 + 0.1 * clamp(e), clamp(e), slash=prog(t, c["nove"] - 0.1, c["nove"] + 0.35))
        P.pill("en vivo", 540, 1060, 36, L.RED, prog(t, c["vivo"] - 0.1, c["vivo"] + 0.3), fill_a=0.1)
        q = window(t, c["dondehay"] - 0.3, c["u0"] + 0.1, 0.3, 0.3)
        if q > 0:
            P.text("?", 880, 700 + 6 * math.sin(t * 3), 170, L.RED, q, face=C.FONT_BLACK)


def lanes(P, t, a):
    """Dos calles: autos con celulares que informan posición y velocidad."""
    if a <= 0: return
    c = CUE
    with P.layer(a), P.clip_rect(MX0, MY0 - 60, MX1, MY1):
        Y1, Y2 = 720, 1090
        for yy in (Y1, Y2):
            P.line(MX0, yy, MX1, yy, L.DIM, 1, w=96, cap="butt")
            P.line(MX0, yy, MX1, yy, (0.13, 0.13, 0.13), 1, w=88, cap="butt")
            for k in range(14):
                P.line(MX0 + 20 + k * 74, yy, MX0 + 54 + k * 74, yy, L.DIM, 1, w=3)
        wf = prog(t, c["desp"] - 0.15, c["desp"] + 0.4)
        rf = prog(t, c["taco2"] - 0.15, c["taco2"] + 0.4)
        if wf > 0:
            P.line(MX0, Y1 + 56, lerp(MX0, MX1, wf), Y1 + 56, L.FG, 0.9, w=10)
        if rf > 0:
            P.c.drawLine(MX0, Y2 + 56, lerp(MX0, MX1, rf), Y2 + 56, paint(L.RED, 0.35, 30, blur=10))
            P.line(MX0, Y2 + 56, lerp(MX0, MX1, rf), Y2 + 56, L.RED, 1, w=12)
        ca = prog(t, c["u0"] - 0.1, c["u0"] + 0.4)
        pa = prog(t, c["cel1"] - 0.1, c["cel1"] + 0.4)
        va = window(t, c["velo"] - 0.3, c["desp"] + 0.3, 0.3, 0.3)
        # calle rápida
        for k in range(5):
            x = MX0 - 120 + ((t - c["u0"]) * 330 + k * 240) % 1220
            car(P, x, Y1, ca)
            ping(P, x - 6, Y1 - 64, t, pa, ph=k * 0.23)
            if va > 0:
                P.arrow(x + 50, Y1 - 64, x + 140, Y1 - 64, L.FG, va * ca, w=4, head=14)
        # calle lenta
        for k in range(9):
            x = MX0 + 60 + k * 112 + ((t - c["u0"]) * 14) % 112
            car(P, x, Y2, ca)
            ping(P, x - 6, Y2 - 64, t, pa, ph=k * 0.17)
            if va > 0:
                P.arrow(x + 4, Y2 - 64, x + 24, Y2 - 64, L.FG, va * ca, w=4, head=10)
        P.pill("ubicación", 270, 560, 32, L.FG, window(t, c["ubic"] - 0.1, c["desp"] - 0.2, 0.3, 0.3), fill_a=0.06)
        P.pill("velocidad", 810, 560, 32, L.FG, window(t, c["velo"] - 0.1, c["desp"] - 0.2, 0.3, 0.3), fill_a=0.06)
        P.pill("rápidos: despejada", 540, 860, 34, L.FG, prog(t, c["desp"] - 0.1, c["desp"] + 0.3), fill_a=0.08)
        P.pill("lentos: taco", 540, 1230, 38, L.RED, prog(t, c["taco2"] - 0.1, c["taco2"] + 0.3), fill_a=0.12)


def SPEED(h):
    return 1 - 0.55 * math.exp(-((h - 8.2) / 1.3) ** 2) - 0.72 * math.exp(-((h - 18.3) / 1.4) ** 2) - 0.12 * math.exp(-((h - 13.5) / 1.2) ** 2)


def chart(P, t, a):
    """Un viernes: historial (gris) + datos en vivo (rojo) + predicción hasta que llegues."""
    if a <= 0: return
    c = CUE
    X0, X1, Y0, Y1 = 130, 960, 640, 1150
    H0, H1 = 5.0, 23.0
    def X(h): return X0 + (h - H0) / (H1 - H0) * (X1 - X0)
    def Y(v): return Y1 - v * (Y1 - Y0) * 0.92
    NOW, ARR = 16.6, 18.2
    big = prog(t, c["n97"] - 0.25, c["n97"] + 0.35)
    with P.layer(a):
        with P.layer(1 - 0.85 * big):
            P.line(X0, Y1, X1, Y1, L.GRAY, 1, w=3)
            P.line(X0, Y0 - 20, X0, Y1, L.GRAY, 1, w=3)
            P.text("velocidad", X0 - 4, Y0 - 44, 28, L.GRAY, 1, face=C.FONT_SEMI, align="left")
            for h, lab in ((6, "6:00"), (12, "12:00"), (18, "18:00")):
                P.line(X(h), Y1, X(h), Y1 + 12, L.GRAY, 1, w=3)
                P.text(lab, X(h), Y1 + 48, 28, L.GRAY, 1, face=C.FONT_SEMI)
            # «ahora» y «cuando llegues»
            na = prog(t, c["f0"] - 0.1, c["f0"] + 0.4)
            P.line(X(NOW), Y0 - 10, X(NOW), Y1, L.FG, 0.6 * na, w=3)
            P.pill("ahora", X(NOW) - 30, Y0 - 40, 28, L.FG, na, fill_a=0.06)
            la = prog(t, c["llegues"] - 0.2, c["llegues"] + 0.3)
            if la > 0:
                for k in range(12):
                    yy = Y0 + k * 44
                    P.line(X(ARR), yy, X(ARR), yy + 22, L.RED, la, w=4)
                P.pill("cuando llegues", min(X(ARR) + 60, 840), Y0 - 96, 30, L.RED, la, fill_a=0.1)
            # historial (curva gris) que se dibuja
            hf = prog(t, c["recuerda"] - 0.2, c["recuerda"] + 1.6, in_out_cubic)
            if hf > 0:
                pth = skia.Path()
                n = 90
                for i in range(n + 1):
                    h = H0 + (H1 - H0) * i / n * hf
                    x, y = X(h), Y(SPEED(h))
                    (pth.moveTo if i == 0 else pth.lineTo)(x, y)
                P.c.drawPath(pth, paint(L.GRAY, 1, 6))
                P.pill("viernes", X(9.5), Y(1.02) - 10, 30, L.GRAY, prog(t, c["viernes"] - 0.1, c["viernes"] + 0.3), fill_a=0.05)
                P.pill("el pasado", X(12.5), Y1 - 80, 28, L.GRAY, window(t, c["pasado"] - 0.1, c["n97"], 0.3, 0.3), fill_a=0.05)
            # datos en vivo (puntos rojos hasta «ahora»)
            da = prog(t, c["ahora2"] - 0.4, c["ahora2"] + 0.3)
            if da > 0:
                rnd = random.Random(4)
                for i in range(14):
                    h = NOW - 1.6 + i * 1.6 / 13
                    v = SPEED(h) - 0.10 + rnd.uniform(-0.04, 0.04)
                    f = clamp(da * 1.5 - i * 0.03)
                    P.circle(X(h), Y(v), 7, L.RED, f)
            # predicción de la IA (desde «ahora» hasta más allá de «cuando llegues»)
            pf = prog(t, c["ia"] - 0.1, c["ia"] + 1.4, in_out_cubic)
            if pf > 0:
                pth = skia.Path()
                n = 40
                for i in range(n + 1):
                    h = NOW + (20.5 - NOW) * i / n * pf
                    mix = math.exp(-(h - NOW) / 1.2)
                    v = SPEED(h) - 0.10 * mix
                    x, y = X(h), Y(v)
                    (pth.moveTo if i == 0 else pth.lineTo)(x, y)
                P.c.drawPath(pth, paint(L.RED, 0.35, 22, blur=10))
                P.c.drawPath(pth, paint(L.RED, 1, 7))
                P.pill("IA", X(NOW) + 70, Y(SPEED(NOW) - 0.1) - 70, 34, L.RED, prog(t, c["ia"] - 0.1, c["ia"] + 0.3), fill_a=0.12)
        if big > 0:
            with P.transform(0, 0, 0.85 + 0.15 * big, cx=540, cy=880):
                P.text("97%", 540, 930, 230, L.RED, big, face=C.FONT_BLACK)
                P.text("de los viajes", 540, 1020, 44, L.FG, big, face=C.FONT_BOLD)
                P.text("según Google", 540, 1074, 30, L.GRAY, big, face=C.FONT_SEMI)
            P.text("más del", 540, 700, 40, L.FG, big, face=C.FONT_BOLD)


# =============================================================== setup
def setup(tl, data, episode):
    global TL, EP, CHUNKS, CUE
    TL, EP = tl, episode
    c = {}
    c["rojo"] = T("hook", "rojo"); c["porque"] = T("hook", "por")
    c["k0"] = T("carrito"); c["carrito"] = T("carrito", "carrito"); c["n99"] = T("carrito", "99")
    c["taco1"] = T("carrito", "taco")
    c["p0"] = T("pregunta"); c["nove"] = T("pregunta", "no"); c["vivo"] = T("pregunta", "vivo")
    c["dondehay"] = T("pregunta", "dónde")
    c["u0"] = T("puntos"); c["cel1"] = T("puntos", "celulares"); c["ubic"] = T("puntos", "ubicación")
    c["velo"] = T("puntos", "velocidad"); c["desp"] = T("puntos", "despejada"); c["taco2"] = T("puntos", "taco")
    c["r0"] = T("revela"); c["paso"] = T("revela", "paso"); c["mapa"] = T("revela", "mapa")
    c["autos"] = T("revela", "autos")
    c["f0"] = T("futuro"); c["llegues"] = T("futuro", "llegues"); c["recuerda"] = T("futuro", "recuerda")
    c["viernes"] = T("futuro", "viernes"); c["ia"] = T("futuro", "IA"); c["pasado"] = T("futuro", "pasado")
    c["ahora2"] = T("futuro", "ahora"); c["n97"] = T("futuro", "97")
    c["c0"] = T("cierre"); c["autos2"] = T("cierre", "autos"); c["cel2"] = T("cierre", "celulares")
    c["end"] = tl.duration
    CUE = c
    # posición de la persona con el carrito: entra por la izquierda, camina; vuelve en la revelación
    K["px"] = [(0, 300), (c["k0"], 300), (c["taco1"] + 0.6, 640), (c["p0"], 660), (c["r0"] - 0.2, 420),
               (c["autos"], 600), (c["f0"], 620)]
    CHUNKS = tl.chunks(SUB.measure, max_words=4)


def scene_alpha(t):
    c = CUE
    return {
        "map": max(window(t, -1, c["p0"] + 0.15, 0.01, FADE), window(t, c["r0"] - 0.15, c["f0"] + 0.15, FADE, FADE),
                   window(t, c["c0"] - 0.15, c["end"] + 1, FADE, 0.01)),
        "blind": window(t, c["p0"] - 0.15, c["u0"] + 0.15, FADE, FADE),
        "lanes": window(t, c["u0"] - 0.15, c["r0"] + 0.15, FADE, FADE),
        "chart": window(t, c["f0"] - 0.15, c["c0"] + 0.15, FADE, FADE),
    }


def compose(P, t):
    al = scene_alpha(t)
    mapsc(P, t, al["map"])
    blind(P, t, al["blind"])
    lanes(P, t, al["lanes"])
    chart(P, t, al["chart"])


def draw_frame(P, t):
    c = CUE
    glow = 0.4 * pulse(t, c["rojo"] - 0.1, 1.0) + 0.5 * pulse(t, c["autos"] - 0.1, 1.2) + 0.5 * pulse(t, c["n97"] - 0.1, 1.2)
    L.background(P, t, glow=glow)
    compose(P, t)
    L.vignette(P, 0.5)
    header(P)
    L.sub_band(P)
    SUB.draw(P, CHUNKS, t, **L.SUB_COLORS)


def draw_cover(P, t=0.0):
    global COVER
    COVER = True
    tt = CUE["rojo"] + 0.6
    L.background(P, 1.0, glow=0.6)
    with P.transform(0, 140, 1.0, cx=540, cy=900):
        city(P, 1)
        avenue(P, 1, red=1)
        P.pill("0 autos", 790, 820, 32, L.FG, 1, fill_a=0.06)
        P.pill("taco", 300, 820, 40, L.RED, 1, fill_a=0.12)
        P.text("?", 540, 1100, 170, L.RED, 1, face=C.FONT_BLACK)
    COVER = False
    l1, l2 = "¿CÓMO SABE GOOGLE MAPS", "QUE HAY TACO?"
    s1 = min(84, 84 * 940 / P.text_width(l1, 84, C.FONT_BLACK))
    s2 = min(110, 110 * 940 / P.text_width(l2, 110, C.FONT_BLACK))
    P.text(l1, 540, 470, s1, L.FG, 1, face=C.FONT_BLACK)
    P.text(l2, 540, 590, s2, L.RED, 1, face=C.FONT_BLACK)
    L.vignette(P, 0.4)
    header(P)


def sfx_cues(tl):
    c = CUE
    return [(c["rojo"], "pop_low", 0.4), (c["porque"], "tick", 0.3),
            (c["k0"], "rewind", 0.35), (c["n99"], "pop", 0.35), (c["taco1"], "thump", 0.45),
            (c["p0"], "whoosh", 0.3), (c["nove"], "tick", 0.35), (c["dondehay"], "tick", 0.25),
            (c["u0"], "whoosh", 0.3), (c["cel1"], "pop", 0.3), (c["desp"], "ding", 0.3), (c["taco2"], "pop_low", 0.4),
            (c["r0"], "whoosh", 0.3), (c["autos"], "ding", 0.5),
            (c["f0"], "whoosh", 0.3), (c["llegues"], "tick", 0.3), (c["ia"], "riser", 0.3), (c["n97"], "ding", 0.45),
            (c["c0"], "whoosh_down", 0.3), (c["cel2"], "swell", 0.35)]


def music_kw(tl):
    c = CUE
    return {"arp_from": c["u0"], "pulse": (c["r0"], c["c0"]), "quiet": [(c["p0"], c["u0"] - 0.3)]}
