"""Escenas — «¿Quién pegó ese QR?» (stheq.ia, motion graphics).

Hilo visual: un parquímetro con su QR y un celular que lo escanea → «pagado» → igual llega una multa → zoom al
código: un sticker se despega y deja ver el original → el QR por dentro: texto en cuadritos, tres esquinas que guían
a la cámara y una lectura que reconstruye la palabra → los dos códigos lado a lado, ambos válidos, con distinta
dirección → la página copia que pide la tarjeta → Austin 2022: 29 de unos 900 parquímetros con sticker, y el aviso del
FBI → el celular muestra la dirección antes de abrir: léela, ojo con el sticker, usa la app oficial → vuelve el
parquímetro del inicio y el sticker se levanta (loop). Los dos códigos son QR reales generados por experiment.py.
"""
from __future__ import annotations
import math, json, random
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
COVER = False
TL = None; EP = {}; CUE = {}; CHUNKS = []
_IMG = {}
FADE = 0.35
QR = json.loads((HERE / "qr.json").read_text())
FAKE_URL = "parqu1metro-pago.xyz"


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


# =============================================================== piezas
def qbadge(P, x, y, a, s0=48):
    if a <= 0: return
    s = out_back(clamp(a))
    P.circle(x, y, s0 * s, L.RED, a)
    P.text("?", x, y + s0 * 0.5 * s, s0 * 1.5 * s, L.FG, a, face=C.FONT_BLACK)


def check(P, x, y, r, a, rgb=None):
    if a <= 0: return
    s = out_back(clamp(a))
    P.circle(x, y, r * s, rgb or L.RED, a)
    P.line(x - r * 0.42 * s, y + r * 0.02 * s, x - r * 0.1 * s, y + r * 0.34 * s, L.FG, a, w=r * 0.17)
    P.line(x - r * 0.1 * s, y + r * 0.34 * s, x + r * 0.46 * s, y - r * 0.32 * s, L.FG, a, w=r * 0.17)


def cross(P, x, y, r, a):
    if a <= 0: return
    s = out_back(clamp(a))
    P.circle(x, y, r * s, L.RED, a)
    d = r * 0.36 * s
    P.line(x - d, y - d, x + d, y + d, L.FG, a, w=r * 0.17)
    P.line(x - d, y + d, x + d, y - d, L.FG, a, w=r * 0.17)


def qr(P, cx, cy, size, key, a=1.0, border=2, hl=0.0, sweep=None, sweep_rgb=None):
    """Dibuja el QR real `key` (qr.json) centrado en (cx, cy) con su margen blanco.
    hl: resalta en rojo los tres patrones de posición. sweep: fracción 0–1 de una lectura de arriba a abajo."""
    if a <= 0: return
    m = QR[key]["m"]; n = QR[key]["n"]
    cell = size / (n + 2 * border)
    x0, y0 = cx - size / 2, cy - size / 2
    with P.layer(a):
        P.rect(x0, y0, x0 + size, y0 + size, L.FG, 1, radius=cell * 0.8)
        pk = paint(L.BG, 1)
        for r in range(n):
            row = m[r]; c = 0
            while c < n:
                if row[c]:
                    c1 = c
                    while c1 < n and row[c1]: c1 += 1
                    P.c.drawRect(skia.Rect(x0 + (border + c) * cell - 0.3, y0 + (border + r) * cell - 0.3,
                                           x0 + (border + c1) * cell + 0.3, y0 + (border + r + 1) * cell + 0.3), pk)
                    c = c1
                else:
                    c += 1
        if hl > 0:
            for (fr, fc) in ((0, 0), (0, n - 7), (n - 7, 0)):
                fx = x0 + (border + fc) * cell; fy = y0 + (border + fr) * cell
                g = 7 * cell
                P.rect(fx - cell * 0.6, fy - cell * 0.6, fx + g + cell * 0.6, fy + g + cell * 0.6, L.RED, hl,
                       stroke=max(4, cell * 0.55), radius=cell)
        if sweep is not None and 0 < sweep < 1:
            yy = y0 + size * sweep
            P.rect(x0, y0, x0 + size, yy, sweep_rgb or L.RED, 0.10)
            P.line(x0 - 14, yy, x0 + size + 14, yy, sweep_rgb or L.RED, 1, w=5, glow=True)


def brackets(P, cx, cy, half, a, rgb=None, w=6, ln=None):
    """Esquinas de visor de cámara alrededor de (cx, cy)."""
    if a <= 0: return
    rgb = rgb or L.FG; ln = ln or half * 0.32
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = cx + sx * half, cy + sy * half
            P.line(x, y, x - sx * ln, y, rgb, a, w=w)
            P.line(x, y, x, y - sy * ln, rgb, a, w=w)


def sticker(P, cx, cy, size, a=1.0, dx=0.0, dy=0.0, rot=0.0, lift=0.0, outline=0.0):
    """El sticker falso (QR real «sticker») pegado sobre el original; lift dobla la esquina superior derecha."""
    if a <= 0: return
    with P.layer(a), P.transform(dx, dy, 1.0, rot=rot, cx=cx, cy=cy):
        if abs(dx) + abs(dy) > 1:
            P.rect(cx - size / 2 + 10, cy - size / 2 + 16, cx + size / 2 + 10, cy + size / 2 + 16, (0, 0, 0), 0.55,
                   radius=10, blur=14)
        qr(P, cx, cy, size, "sticker", 1, border=2)
        if lift > 0:
            f = size * 0.30 * lift
            x1, y0 = cx + size / 2, cy - size / 2
            path = skia.Path(); path.moveTo(x1 - f, y0); path.lineTo(x1, y0); path.lineTo(x1, y0 + f); path.close()
            P.c.drawPath(path, paint(L.BG, 1))                          # lo que asoma debajo
            path2 = skia.Path(); path2.moveTo(x1 - f, y0); path2.lineTo(x1, y0 + f); path2.lineTo(x1 - f, y0 + f)
            path2.close()
            P.c.drawPath(path2, paint(L.GRAY, 1))                       # reverso del sticker doblado
            P.c.drawPath(path2, paint((0, 0, 0), 0.35, 3))
        if outline > 0:
            P.rect(cx - size / 2 - 8, cy - size / 2 - 8, cx + size / 2 + 8, cy + size / 2 + 8, L.RED, outline,
                   stroke=7, radius=12)
            P.rect(cx - size / 2 - 8, cy - size / 2 - 8, cx + size / 2 + 8, cy + size / 2 + 8, L.RED,
                   0.5 * outline, stroke=14, radius=12, blur=10)


MCX, MTOP = 360, 560       # parquímetro: centro x y borde superior de la cabeza
PLATE = (MCX, MTOP + 300)  # centro del QR
PS = 230                   # tamaño del QR


def meter(P, a=1.0, stk=None, show_stk=True):
    """Parquímetro con su QR original y, encima, el sticker (stk: dict de sticker())."""
    if a <= 0: return
    cx, top = MCX, MTOP
    with P.layer(a):
        P.rect(cx - 42, top + 500, cx + 42, 1300, L.DIM, 1, radius=10)                   # poste
        P.rect(cx - 175, top, cx + 175, top + 530, L.CARD, 1, radius=44)                 # cabeza
        P.rect(cx - 175, top, cx + 175, top + 530, L.GRAY, 0.9, stroke=5, radius=44)
        P.rect(cx - 130, top + 38, cx + 130, top + 132, L.BG, 1, radius=14)              # pantalla
        P.text("PAGO", cx, top + 98, 34, L.GRAY, 1, face=C.FONT_BOLD, tracking=6)
        qr(P, PLATE[0], PLATE[1], PS, "original", 1)
        if show_stk:
            sticker(P, PLATE[0], PLATE[1], PS + 8, **(stk or {}))
        P.rect(cx - 120, top + 448, cx - 20, top + 478, L.BG, 1, radius=8)               # ranura tarjeta
        for k in range(3):
            P.circle(cx + 30 + k * 40, top + 463, 13, L.DIM, 1)                          # botones


def phone(P, cx, cy, w, h, a=1.0, content=None, ring=None):
    """Celular; content(P, x0, y0, x1, y1) dibuja la pantalla."""
    if a <= 0: return
    x0, y0, x1, y1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
    with P.layer(a):
        P.rect(x0 + 8, y0 + 14, x1 + 8, y1 + 14, (0, 0, 0), 0.5, radius=w * 0.13, blur=16)
        P.rect(x0, y0, x1, y1, L.CARD, 1, radius=w * 0.13)
        P.rect(x0, y0, x1, y1, ring or L.GRAY, 1, stroke=5, radius=w * 0.13)
        sx0, sy0, sx1, sy1 = x0 + 14, y0 + 14, x1 - 14, y1 - 14
        P.rect(sx0, sy0, sx1, sy1, (0.06, 0.06, 0.06), 1, radius=w * 0.10)
        if content:
            with P.clip_rect(sx0, sy0, sx1, sy1):
                content(P, sx0, sy0, sx1, sy1)
        P.rect(cx - w * 0.14, y0 + 24, cx + w * 0.14, y0 + 42, L.BG, 1, radius=9)        # isla


def ticket(P, cx, cy, a, rot=-6):
    if a <= 0: return
    w, h = 300, 400
    with P.layer(a), P.transform(0, 0, 1.0, rot=rot, cx=cx, cy=cy):
        P.rect(cx - w / 2 + 10, cy - h / 2 + 14, cx + w / 2 + 10, cy + h / 2 + 14, (0, 0, 0), 0.5, radius=14, blur=14)
        P.rect(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, L.FG, 1, radius=14)
        P.rect(cx - w / 2, cy - h / 2, cx + w / 2, cy - h / 2 + 96, L.RED, 1, radius=14)
        P.rect(cx - w / 2, cy - h / 2 + 60, cx + w / 2, cy - h / 2 + 96, L.RED, 1)
        P.text("MULTA", cx, cy - h / 2 + 66, 50, L.FG, 1, face=C.FONT_BLACK, tracking=4)
        for k in range(5):
            P.line(cx - w / 2 + 34, cy - 60 + k * 44, cx + w / 2 - 34 - (k % 2) * 60, cy - 60 + k * 44, L.DIM, 1, w=8)
        P.text("$", cx + 90, cy + 160, 60, L.RED, 1, face=C.FONT_BLACK)


# --------------------------------------------------------------- pantallas del celular
def scr_camera(key="sticker", ok=0.0, label="Pagado"):
    def f(P, x0, y0, x1, y1):
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2 - 20
        s = (x1 - x0) * 0.55
        qr(P, cx, cy, s, key, 1 - 0.8 * ok)
        brackets(P, cx, cy, s * 0.62, 1 - ok, L.FG, w=5)
        if ok > 0:
            P.rect(x0, y0, x1, y1, (0.06, 0.06, 0.06), 0.85 * ok)
            check(P, cx, cy - 20, (x1 - x0) * 0.2, ok)
            P.text(label, cx, cy + (x1 - x0) * 0.34, (x1 - x0) * 0.12, L.FG, ok, face=C.FONT_BOLD)
    return f


def scr_page(fill=0.0, red=0.0):
    """Página de pago; fill: avance del tipeo de la tarjeta."""
    def f(P, x0, y0, x1, y1):
        w = x1 - x0; u = w / 300
        P.rect(x0 + 16 * u, y0 + 46 * u, x1 - 16 * u, y0 + 82 * u, L.CARD, 1, radius=14 * u)      # barra de dirección
        P.rect(x0 + 34 * u, y0 + 60 * u, x0 + 46 * u, y0 + 70 * u, L.GRAY, 1, radius=3 * u)
        P.rect(x0 + 56 * u, y0 + 60 * u, x1 - 60 * u, y0 + 68 * u, L.DIM, 1, radius=4 * u)
        P.text("Pagar", x0 + 22 * u, y0 + 132 * u, 30 * u, L.FG, 1, face=C.FONT_BOLD, align="left")
        P.text("estacionamiento", x0 + 22 * u, y0 + 166 * u, 24 * u, L.GRAY, 1, face=C.FONT_SEMI, align="left")
        labels = ["Patente", "Número de tarjeta", "Vence      CVV"]
        vals = ["", "4517  8302  ••••  ••••", "••/••      •••"]
        for k, lab in enumerate(labels):
            yy = y0 + (210 + k * 84) * u
            P.text(lab, x0 + 22 * u, yy, 17 * u, L.GRAY, 1, align="left")
            hot = red > 0 and k > 0
            P.rect(x0 + 18 * u, yy + 10 * u, x1 - 18 * u, yy + 50 * u, L.BG, 1, radius=10 * u)
            P.rect(x0 + 18 * u, yy + 10 * u, x1 - 18 * u, yy + 50 * u, L.RED if hot else L.DIM,
                   (red if hot else 1), stroke=2.5, radius=10 * u)
            if k > 0 and fill > 0:
                v = vals[k]; nch = int(len(v) * clamp(fill * 2 - (k - 1)))
                P.text(v[:nch], x0 + 30 * u, yy + 38 * u, 19 * u, L.FG, 1, face=C.FONT_BOLD, align="left")
        yb = y0 + 470 * u
        P.rect(x0 + 18 * u, yb, x1 - 18 * u, yb + 54 * u, L.FG, 1, radius=14 * u)
        P.text("PAGAR", (x0 + x1) / 2, yb + 37 * u, 22 * u, L.BG, 1, face=C.FONT_BLACK, tracking=3)
    return f


# =============================================================== escena 1 y 2: parquímetro y sticker
def meter_scene(P, t, a, zoom=0.0, stk=None, ph_x=None, ph_ok=0.0, ph_a=1.0, tk=0.0, q=0.0):
    if a <= 0: return
    z = in_out_cubic(zoom)
    with P.layer(a):
        with P.transform(180 * z, 40 * z, 1 + 0.5 * z, cx=PLATE[0], cy=PLATE[1]):
            meter(P, 1, stk=stk)
        if ph_x is not None:
            phone(P, ph_x, 900, 280, 540, ph_a * (1 - z), content=scr_camera("sticker", ph_ok))
        ticket(P, 800, 860, tk)
        qbadge(P, 880, 560, q)


def hook_scene(P, t, a):
    if a <= 0: return
    c = CUE
    u = prog(t, c["escaneas"] - 0.3, c["escaneas"] + 0.5, in_out_cubic)
    ok = prog(t, c["pagas"] - 0.1, c["pagas"] + 0.4)
    tk = prog(t, c["multa"] - 0.35, c["multa"] + 0.25)
    ph_a = 1 - 0.65 * tk
    meter_scene(P, t, a, ph_x=lerp(1260, 800, u), ph_ok=ok, ph_a=ph_a, tk=tk,
                q=prog(t, c["que"] - 0.15, c["que"] + 0.3))


def sticker_scene(P, t, a):
    if a <= 0: return
    c = CUE
    zoom = prog(t, c["s0"] - 0.3, c["s0"] + 0.6, smooth)
    peel = prog(t, c["sticker"] - 0.1, c["sticker"] + 0.6, in_out_cubic)
    back = prog(t, c["noto"] - 0.6, c["noto"] - 0.05, in_out_cubic)
    pe = peel * (1 - back)
    stk = dict(dx=70 * pe, dy=-95 * pe, rot=7 * pe)
    meter_scene(P, t, a, zoom=zoom, stk=stk, ph_x=None)
    la = prog(t, c["original"] - 0.2, c["original"] + 0.3) * (1 - back)
    P.pill("original", 175, 1010, 30, L.FG, la)
    P.pill("sticker", 860, 600, 30, L.RED, prog(t, c["sticker"], c["sticker"] + 0.4) * (1 - back))
    ok = prog(t, c["noto"] - 0.1, c["noto"] + 0.3)
    check(P, 920, 1000, 50, ok, rgb=L.DIM)
    P.pill("leído", 920, 1085, 26, L.GRAY, ok)
    qbadge(P, 880, 560, prog(t, c["porque"] - 0.15, c["porque"] + 0.3))


# =============================================================== escena 3: el QR por dentro
WORD = "stheq.ia"


def read_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        cx, cy, S = 540, 770, 470
        qr(P, cx, cy, S, "original", 1, hl=prog(t, c["esquinas"] - 0.1, c["esquinas"] + 0.4)
           * (1 - prog(t, c["resto"] - 0.2, c["resto"] + 0.3) * 0.6),
           sweep=lerp(0, 1, prog(t, c["resto"] - 0.1, c["palabra"] + 0.5, lambda x: x))
           if t > c["resto"] - 0.1 else None)
        # cuadritos: una retícula que destella sobre los módulos
        g = pulse(t, c["cuadritos"] - 0.05, 0.9)
        if g > 0:
            n = QR["original"]["n"]; cell = S / (n + 4); x0 = cx - S / 2 + 2 * cell; y0 = cy - S / 2 + 2 * cell
            for k in range(n + 1):
                P.line(x0 + k * cell, y0, x0 + k * cell, y0 + n * cell, L.RED, 0.55 * g, w=1.5)
                P.line(x0, y0 + k * cell, x0 + n * cell, y0 + k * cell, L.RED, 0.55 * g, w=1.5)
        # visor de la cámara en las esquinas
        brackets(P, cx, cy, S * 0.62, prog(t, c["camara"] - 0.3, c["camara"] + 0.3), L.FG, w=7)
        # campo de texto
        fa = prog(t, c["texto"] - 0.2, c["texto"] + 0.3)
        if fa > 0:
            P.rect(190, 1110, 890, 1210, L.CARD, fa, radius=22)
            P.rect(190, 1110, 890, 1210, L.GRAY, fa * 0.8, stroke=3, radius=22)
            nch = int(len(WORD) * prog(t, c["direccion"] - 0.25, c["web"] + 0.3, lambda x: x))
            rs = prog(t, c["resto"], c["palabra"] + 0.6, lambda x: x)       # la lectura vuelve a armar la palabra
            x = 540 - P.text_width(WORD, 60, C.FONT_BOLD) / 2
            for i, ch in enumerate(WORD):
                if i >= nch: break
                hot = clamp(rs * (len(WORD) + 2) - i) * (1 - clamp(rs * (len(WORD) + 2) - i - 2))
                P.text(ch, x, 1182, 60, L.RED if hot > 0.3 else L.FG, fa, face=C.FONT_BOLD, align="left")
                x += P.text_width(ch, 60, C.FONT_BOLD)
            if nch < len(WORD) and (t * 2) % 1 < 0.5:
                P.line(x + 4, 1132, x + 4, 1190, L.FG, fa, w=4)


# =============================================================== escena 4: dos códigos válidos
def twin_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        u = prog(t, c["t0"] - 0.3, c["t0"] + 0.6, in_out_cubic)
        S = lerp(470, 330, u)
        lx, ly = lerp(540, 285, u), lerp(770, 790, u)
        qr(P, lx, ly, S, "original", 1)
        sx = lerp(1300, 795, u)
        sticker(P, sx, ly, S + 6, 1)
        ba = prog(t, c["delante"] - 0.2, c["delante"] + 0.3)
        brackets(P, lx, ly, S * 0.62, ba, L.FG, w=6); brackets(P, sx, ly, S * 0.62, ba, L.FG, w=6)
        qa = prog(t, c["quien"] - 0.2, c["quien"] + 0.3) * (1 - prog(t, c["perfecto"] - 0.4, c["perfecto"]))
        qbadge(P, 540, 600, qa, s0=40)
        ok = prog(t, c["perfecto"] - 0.15, c["perfecto"] + 0.35)
        check(P, lx, 1015, 38, ok, rgb=L.DIM); check(P, sx, 1015, 38, ok, rgb=L.DIM)
        da = prog(t, c["dir2"] - 0.3, c["dir2"] + 0.3)
        P.pill("stheq.ia", lx, 1120, 30, L.FG, da)
        P.pill(FAKE_URL, sx - 30, 1200, 30, L.RED, da)
        P.line(sx, 1060, sx, 1170, L.RED, da, w=4)
        P.line(lx, 1060, lx, 1090, L.FG, da, w=4)


# =============================================================== escena 5: la página copia
def page_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        u = prog(t, c["copia"] - 0.4, c["copia"] + 0.5, in_out_cubic)
        fill = prog(t, c["tarjeta"] - 0.9, c["tarjeta"] + 0.9, lambda x: x)
        red = prog(t, c["tarjeta"] - 0.1, c["tarjeta"] + 0.4)
        W, H = 320, 620
        lx = lerp(540, 285, u)
        # la copia sale de detrás de la verdadera
        phone(P, lerp(540, 795, u), 880, W, H, u, content=scr_page(fill, red), ring=L.RED if red > 0.5 else None)
        phone(P, lx, 880, W, H, 1 - 0.35 * red, content=scr_page())
        P.pill("verdadera", lx, 1245, 28, L.FG, u)
        P.pill("copia", lerp(540, 795, u), 1245, 28, L.RED, u)
        P.rect(795 - W / 2 - 14, 880 - H / 2 - 14, 795 + W / 2 + 14, 880 + H / 2 + 14, L.RED, 0.45 * red,
               stroke=10, radius=50, blur=12)


# =============================================================== escena 6: Austin 2022 y el FBI
_rng = random.Random(21)
_HOT = set()
_cand = sorted(range(900), key=lambda i: (abs(i % 30 - 15) ** 2 + abs(i // 30 - 15) ** 2) * _rng.uniform(0.3, 1.0))
_HOT = set(_cand[:29])


def real_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        yr = prog(t, c["r2022"] - 0.2, c["r2022"] + 0.3); sm = prog(t, c["austin"] - 0.5, c["austin"] + 0.2, in_out_cubic)
        P.text("2022", 540, lerp(960, 560, sm), lerp(220, 44, sm), L.FG if sm < 0.5 else L.GRAY, yr,
               face=C.FONT_BLACK)
        ta = prog(t, c["texas"] - 0.2, c["texas"] + 0.3)
        P.text("Austin, Texas", 540, 650, 52, L.FG, ta * prog(t, c["austin"] - 0.6, c["austin"]) + 0 * ta,
               face=C.FONT_BOLD)
        P.text("Texas", 540, lerp(1080, 650, prog(t, c["austin"] - 0.5, c["austin"] + 0.2, in_out_cubic)), 52, L.FG, ta * (1 - prog(t, c["austin"] - 0.6, c["austin"])), face=C.FONT_BOLD)
        ga = prog(t, c["austin"] - 0.1, c["stickers"] + 0.4, lambda x: x)
        hot = prog(t, c["veintinueve"] - 0.2, c["veintinueve"] + 0.8, lambda x: x)
        fb = prog(t, c["fbi"] - 0.3, c["fbi"] + 0.3)
        X0, Y0, D = 110, 715, 14.5
        hk = 0
        for i in range(900):
            r, col = divmod(i, 30)
            va = clamp(ga * 34 - (r + col) * 0.55) * (1 - 0.5 * fb)
            if va <= 0: continue
            x, y = X0 + col * D, Y0 + r * D
            if i in _HOT:
                hk += 1
                h = clamp(hot * 32 - hk)
                P.circle(x, y, lerp(3.6, 6.5, h), L.RED if h > 0 else L.GRAY, va)
            else:
                P.circle(x, y, 3.6, L.GRAY, va * (0.9 - 0.25 * hot))
        na = prog(t, c["veintinueve"] - 0.1, c["veintinueve"] + 0.4)
        P.text(str(min(29, int(round(29 * clamp(hot * 1.1))))), 830, 940, 170, L.RED, na, face=C.FONT_BLACK)
        P.text("parquímetros", 830, 1005, 30, L.FG, na, face=C.FONT_BOLD)
        P.text("con sticker falso", 830, 1045, 30, L.FG, na, face=C.FONT_BOLD)
        P.text("de unos 900", 830, 1095, 26, L.GRAY, na)
        # aviso del FBI
        if fb > 0:
            y = lerp(1300, 1185, out_cubic(fb))
            P.rect(130, y - 70, 950, y + 70, L.CARD, fb, radius=26)
            P.rect(130, y - 70, 950, y + 70, L.RED, fb * 0.9, stroke=4, radius=26)
            tri = skia.Path(); tri.moveTo(220, y - 42); tri.lineTo(262, y + 36); tri.lineTo(178, y + 36); tri.close()
            P.c.drawPath(tri, paint(L.RED, fb))
            P.text("!", 220, y + 28, 50, L.FG, fb, face=C.FONT_BLACK)
            P.text("FBI · aviso público", 300, y - 4, 40, L.FG, fb, face=C.FONT_BLACK, align="left")
            P.text("códigos QR adulterados · enero 2022", 300, y + 40, 26, L.GRAY, fb, align="left")


# =============================================================== escena 7: cómo cuidarse
def guard_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        ban = prog(t, c["muestra"] - 0.2, c["muestra"] + 0.4)
        lee = prog(t, c["leela"] - 0.1, c["leela"] + 0.4)
        rara = prog(t, c["rara"] - 0.1, c["rara"] + 0.3)
        peg = prog(t, c["pegado"] - 0.2, c["pegado"] + 0.4)
        app = prog(t, c["app"] - 0.2, c["app"] + 0.35)
        ent = prog(t, c["d0"] - 0.3, c["d0"] + 0.5, in_out_cubic)
        W, H = 380, 720
        PX = lerp(540, 470, app)

        def scr(P, x0, y0, x1, y1):
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2 + 40
            s = (x1 - x0) * 0.62
            P.rect(x0, y0, x1, y1, (0.10, 0.10, 0.10), 1)
            P.rect(cx - s * 0.62, cy - s * 0.62, cx + s * 0.62, cy + s * 0.62, L.CARD, 1, radius=20)   # placa
            qr(P, cx, cy, s, "original", 1)
            sticker(P, cx, cy, s + 6, 1, lift=peg, outline=peg)
            brackets(P, cx, cy, s * 0.66, 1 - ban * 0.5, L.FG, w=5)
            if ban > 0:
                by = lerp(y0 - 140, y0 + 50, out_cubic(ban))
                P.rect(x0 + 14, by, x1 - 14, by + 116, L.FG, 0.96, radius=22)
                P.text("Abrir en el navegador", x0 + 36, by + 40, 21, L.DIM, 1, align="left")
                P.text(FAKE_URL, x0 + 36, by + 84, 27, L.RED if lee > 0.5 else L.BG, 1, face=C.FONT_BOLD,
                       align="left")
                if lee > 0:
                    w = P.text_width(FAKE_URL, 27, C.FONT_BOLD)
                    P.line(x0 + 36, by + 96, x0 + 36 + w * lee, by + 96, L.RED, 1, w=4)
        phone(P, lerp(1300, PX, ent), 900, W, H, 1, content=scr)
        cross(P, PX + W / 2 - 10, 600, 40, rara)
        # app oficial
        if app > 0:
            ax, ay = 900, 1000
            P.rect(ax - 80, ay - 80, ax + 80, ay + 80, L.FG, app, radius=36)
            P.text("P", ax, ay + 40, 110, L.BG, app, face=C.FONT_BLACK)
            P.pill("app oficial", ax, ay + 130, 26, L.FG, app)
            check(P, ax + 70, ay - 70, 30, prog(t, c["app"] + 0.1, c["app"] + 0.5))


# =============================================================== escena 8: cierre (vuelve el parquímetro)
def close_scene(P, t, a):
    if a <= 0: return
    c = CUE
    lift = prog(t, c["pego"] - 0.35, c["pego"] + 0.3, in_out_cubic)
    stk = dict(lift=lift, outline=lift)
    ok = 1 - prog(t, c["pregunta"] - 0.3, c["pregunta"] + 0.2)
    meter_scene(P, t, a, stk=stk, ph_x=800, ph_ok=ok, ph_a=1 - 0.5 * lift)
    P.pill("leyó bien", 800, 1240, 26, L.GRAY, prog(t, c["mintio"] - 0.1, c["mintio"] + 0.3) * (1 - lift))


# =============================================================== setup
def setup(tl, data, episode):
    global TL, EP, CHUNKS, CUE
    TL, EP = tl, episode
    c = {}
    c["escaneas"] = T("hook", "escaneas"); c["pagas"] = T("hook", "pagas"); c["multa"] = T("hook", "multa")
    c["que"] = T("hook", "Qué")
    c["s0"] = T("sticker"); c["sticker"] = T("sticker", "sticker"); c["original"] = T("sticker", "original")
    c["noto"] = T("sticker", "notó"); c["porque"] = T("sticker", "Por")
    c["l0"] = T("lectura"); c["texto"] = T("lectura", "texto"); c["cuadritos"] = T("lectura", "cuadritos")
    c["direccion"] = T("lectura", "dirección"); c["web"] = T("lectura", "web")
    c["esquinas"] = T("lectura", "esquinas"); c["camara"] = T("lectura", "cámara")
    c["resto"] = T("lectura", "resto"); c["palabra"] = T("lectura", "palabra")
    c["t0"] = T("trampa"); c["delante"] = T("trampa", "delante"); c["quien"] = T("trampa", "quién")
    c["perfecto"] = T("trampa", "perfecto"); c["dir2"] = T("trampa", "dirección")
    c["g0"] = T("pagina"); c["copia"] = T("pagina", "copia"); c["tarjeta"] = T("pagina", "tarjeta")
    c["r0"] = T("real"); c["r2022"] = T("real", "2022"); c["texas"] = T("real", "Texas")
    c["austin"] = T("real", "Austin"); c["stickers"] = T("real", "stickers")
    c["veintinueve"] = T("real", "veintinueve"); c["fbi"] = T("real", "FBI")
    c["d0"] = T("defensa"); c["muestra"] = T("defensa", "muestra"); c["dir3"] = T("defensa", "dirección")
    c["leela"] = T("defensa", "Léela"); c["rara"] = T("defensa", "rara"); c["pegado"] = T("defensa", "pegado")
    c["app"] = T("defensa", "app")
    c["c0"] = T("cierre"); c["mintio"] = T("cierre", "mintió"); c["pregunta"] = T("cierre", "pregunta")
    c["pego"] = T("cierre", "pegó")
    c["end"] = tl.duration
    CUE = c
    CHUNKS = tl.chunks(SUB.measure, max_words=4)


def scene_alpha(t):
    c = CUE
    return {
        "hook": window(t, -1, c["s0"] + 0.05, 0.01, 0.05),
        "sticker": window(t, c["s0"] - 0.05, c["l0"] + 0.15, 0.05, FADE),
        "read": window(t, c["l0"] - 0.15, c["t0"] + 0.15, FADE, 0.1),
        "twin": window(t, c["t0"] - 0.1, c["g0"] + 0.15, 0.1, FADE),
        "page": window(t, c["g0"] - 0.15, c["r0"] + 0.15, FADE, FADE),
        "real": window(t, c["r0"] - 0.15, c["d0"] + 0.15, FADE, FADE),
        "guard": window(t, c["d0"] - 0.15, c["c0"] + 0.15, FADE, FADE),
        "close": window(t, c["c0"] - 0.15, c["end"] + 1, FADE, 0.01),
    }


def compose(P, t):
    al = scene_alpha(t)
    hook_scene(P, t, al["hook"])
    sticker_scene(P, t, al["sticker"])
    read_scene(P, t, al["read"])
    twin_scene(P, t, al["twin"])
    page_scene(P, t, al["page"])
    real_scene(P, t, al["real"])
    guard_scene(P, t, al["guard"])
    close_scene(P, t, al["close"])


def draw_frame(P, t):
    c = CUE
    glow = 0.5 * pulse(t, c["dir2"] - 0.1, 1.2) + 0.5 * pulse(t, c["veintinueve"] - 0.1, 1.2) \
        + 0.5 * pulse(t, c["pego"] - 0.1, 1.2)
    L.background(P, t, glow=glow)
    compose(P, t)
    L.vignette(P, 0.5)
    header(P)
    L.sub_band(P)
    SUB.draw(P, CHUNKS, t, **L.SUB_COLORS)


def draw_cover(P, t=0.0):
    global COVER
    COVER = True
    L.background(P, 1.0, glow=0.6)
    with P.transform(0, 170, 0.9, cx=540, cy=900):
        meter(P, 1, stk=dict(lift=1.0, outline=1.0))
        phone(P, 800, 900, 280, 540, 1, content=scr_camera("sticker", 1.0))
    COVER = False
    lines = ["ESCANEAS EL QR", "Y LE PAGAS", "A UN ESTAFADOR"]
    s1 = min(96, min(96 * 940 / P.text_width(l, 96, C.FONT_BLACK) for l in lines))
    for k, l in enumerate(lines):
        P.text(l, 540, 450 + k * 108, s1, L.RED if k == 2 else L.FG, 1, face=C.FONT_BLACK)
    L.vignette(P, 0.4)
    header(P)


def sfx_cues(tl):
    c = CUE
    return [(c["escaneas"], "whoosh", 0.25), (c["pagas"], "ding", 0.3), (c["multa"], "thump", 0.4),
            (c["que"], "pop_low", 0.3),
            (c["s0"], "whoosh", 0.3), (c["sticker"], "pop", 0.3), (c["noto"], "tick", 0.25),
            (c["porque"], "pop_low", 0.3),
            (c["l0"], "whoosh_down", 0.25), (c["cuadritos"], "tick", 0.25), (c["direccion"], "pop", 0.2),
            (c["esquinas"], "pop", 0.25), (c["resto"], "riser", 0.25),
            (c["t0"], "whoosh", 0.3), (c["perfecto"], "tick", 0.3), (c["dir2"], "swell", 0.35),
            (c["g0"], "whoosh_down", 0.3), (c["copia"], "pop", 0.25), (c["tarjeta"], "thump", 0.35),
            (c["r0"], "whoosh", 0.3), (c["veintinueve"], "riser", 0.3), (c["fbi"], "thump", 0.35),
            (c["d0"], "whoosh", 0.3), (c["muestra"], "pop", 0.25), (c["rara"], "pop_low", 0.3),
            (c["app"], "ding", 0.35),
            (c["c0"], "whoosh_down", 0.3), (c["pego"], "swell", 0.4)]


def music_kw(tl):
    c = CUE
    return {"arp_from": c["l0"], "pulse": (c["r0"], c["c0"]), "quiet": [(c["s0"] + 1.0, c["l0"])]}
