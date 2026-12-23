"""Escenas — «¿Cómo atrapa una torre a un cohete sin aplastarlo?» (stheq.ia, motion graphics).

Hilo visual: un cohete del alto de un edificio cae junto a una torre con dos brazos abiertos → el cohete con patas:
pesan; las patas se despegan y se transforman en los brazos de la torre → caída desde 1 km: 13 motores encendidos,
luego 3 → rejillas arriba que giran y motores que se inclinan → llega entre los brazos; vista desde arriba: apretar
lo abollaría, los brazos solo lo rodean; de lado, baja un poco y cuelga de sus apoyos → plan B: el mar → propulsor y
nave atrapados en la misma misión → cuelga; el último cuadro vuelve al primero (loop).
"""
from __future__ import annotations
import math
import numpy as np
import skia
from PIL import Image
from reelforge import config as C
from reelforge import subtitles as SUB
from reelforge.draw import paint
from reelforge.ease import clamp, lerp, prog, window, pulse, out_cubic, out_back, in_out_cubic, in_cubic
from reelforge import marca as L

TL = None; EP = {}; CUE = {}; CHUNKS = []
_IMG = {}
FADE = 0.35

YG = 1262                  # suelo
H, W = 440, 56             # propulsor: 72 m x 9 m a escala
TX0, TX1 = 110, 220        # torre
RX = 500                   # eje del cohete cuando está entre los brazos
YA = 800                   # altura de los brazos
PIN = 74                   # apoyos: distancia desde la punta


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



def poly(P, pts, rgb, a, stroke=None, close=True):
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]: p.lineTo(*q)
    if close: p.close()
    P.c.drawPath(p, paint(rgb, a, stroke))


# =============================================================== piezas
def ground(P, a=1.0, x0=0, x1=1080):
    P.line(x0, YG, x1, YG, L.GRAY, a, w=4)


def tower(P, a=1.0, top=520):
    if a <= 0: return
    P.rect(TX0, top, TX1, YG, L.CARD, a)
    n = 9; h = (YG - top) / n
    for k in range(n):
        y = top + k * h
        P.line(TX0, y, TX1, y, L.DIM, a, w=3)
        P.line(TX0, y, TX1, y + h, L.DIM, a, w=3)
        P.line(TX1, y, TX0, y + h, L.DIM, a, w=3)
    P.line(TX0, top, TX0, YG, L.FG, a, w=5); P.line(TX1, top, TX1, YG, L.FG, a, w=5)
    P.line(TX0, top, TX1, top, L.FG, a, w=5)


ARM_X = 690


def arm(P, side, op, a=1.0, ya=YA, rgb=L.FG, hot=0.0):
    """Un brazo visto de lado con algo de perspectiva: side −1 = el de atrás, +1 = el de adelante."""
    if a <= 0: return
    dy = side * (10 + 62 * op)
    x0 = TX1 - 6
    pts = [(x0, ya - 6 + side * 8), (ARM_X, ya - 5 + dy), (ARM_X, ya + 11 + dy), (x0, ya + 30 + side * 8)]
    poly(P, pts, L.CARD if side < 0 else L.DIM, a)
    poly(P, pts, rgb, a, 4)
    if hot > 0: P.line(x0 + 10, ya - 6 + side * 8, ARM_X, ya - 5 + dy, L.RED, a * hot, w=6)


def carriage(P, a=1.0, ya=YA):
    P.rect(TX0 - 10, ya - 34, TX1 + 12, ya + 44, L.BG, a, radius=8)
    P.rect(TX0 - 10, ya - 34, TX1 + 12, ya + 44, L.FG, a, stroke=4, radius=8)


def flame(P, x, y, w, ln, a, t):
    if a <= 0 or ln <= 0: return
    fl = 1 + 0.07 * math.sin(t * 41) + 0.05 * math.sin(t * 67 + 1)
    for k, (ww, ll, rgb, al) in enumerate(((1.5, 1.0, L.RED, 0.35), (1.0, 0.85, L.RED, 0.95), (0.5, 0.5, L.FG, 0.95))):
        p = skia.Path(); hw = w * ww / 2; l = ln * ll * fl
        p.moveTo(x - hw, y); p.cubicTo(x - hw * 1.15, y + l * 0.45, x - hw * 0.3, y + l * 0.8, x, y + l)
        p.cubicTo(x + hw * 0.3, y + l * 0.8, x + hw * 1.15, y + l * 0.45, x + hw, y); p.close()
        P.c.drawPath(p, paint(rgb, a * al, None, blur=8 if k == 0 else 0))


def gridfin(P, cx, cy, w, h, a, rgb=L.FG, turn=0.0):
    """Aleta de rejilla; al girar se ve más angosta (turn en radianes)."""
    ww = max(5, w * abs(math.cos(turn)))
    P.rect(cx - ww / 2, cy - h / 2, cx + ww / 2, cy + h / 2, L.BG, a)
    for i in range(1, 4):
        P.line(cx - ww / 2, cy - h / 2 + h * i / 4, cx + ww / 2, cy - h / 2 + h * i / 4, rgb, a, w=2)
        xx = cx - ww / 2 + ww * i / 4
        P.line(xx, cy - h / 2, xx, cy + h / 2, rgb, a, w=2)
    P.rect(cx - ww / 2, cy - h / 2, cx + ww / 2, cy + h / 2, rgb, a, stroke=3.5)


def booster(P, x, top, t, a=1.0, h=H, w=W, rot=0.0, fl=0.0, fw=0.8, gim=0.0, turn=0.0, pins=0.0, fin_rgb=L.FG):
    """Propulsor de pie: `top` es la punta. fl = largo de la llama en px; gim = inclinación de los motores (°)."""
    if a <= 0: return
    s = w / W
    with P.layer(a):
        with P.transform(0, 0, 1.0, rot=rot, cx=x, cy=top + h / 2):
            bot = top + h
            if fl > 0:
                with P.transform(0, 0, 1.0, rot=gim, cx=x, cy=bot):
                    flame(P, x, bot + 10 * s, w * fw, fl, 1, t)
            for k in (-1, 0, 1):
                with P.transform(0, 0, 1.0, rot=gim, cx=x + k * w * 0.3, cy=bot):
                    ex = x + k * w * 0.3
                    poly(P, [(ex - 6 * s, bot - 2), (ex + 6 * s, bot - 2), (ex + 9 * s, bot + 14 * s), (ex - 9 * s, bot + 14 * s)],
                         L.GRAY, 1)
            sh = skia.GradientShader.MakeLinear([(x - w / 2, 0), (x + w / 2, 0)],
                                                [skia.Color4f(0.95, 0.95, 0.95, 1), skia.Color4f(0.42, 0.42, 0.42, 1)])
            P.c.drawRoundRect(skia.Rect(x - w / 2, top, x + w / 2, bot), 5 * s, 5 * s, skia.Paint(Shader=sh, AntiAlias=True))
            for k in range(1, 6):
                P.line(x - w / 2, top + h * k / 6, x + w / 2, top + h * k / 6, L.GRAY, 0.55, w=2, cap="butt")
            P.rect(x - w / 2, top, x + w / 2, top + 16 * s, L.DIM, 1, radius=4)
            for sd in (-1, 1):
                gridfin(P, x + sd * (w / 2 + 19 * s), top + 38 * s, 36 * s, 34 * s, 1, fin_rgb, turn)
                P.circle(x + sd * (w / 2 + 6 * s), top + PIN * s, 7 * s, L.RED if pins > 0 else L.FG, 1)
                if pins > 0: P.circle(x + sd * (w / 2 + 6 * s), top + PIN * s, 24 * s, L.RED, 0.5 * pins, blur=9)


def ship(P, x, top, a=1.0, h=318, w=W, pins=0.0):
    """La nave (parte de arriba): punta redondeada y aletas."""
    if a <= 0: return
    bot = top + h
    with P.layer(a):
        for sd in (-1, 1):
            poly(P, [(x + sd * w * 0.4, bot - 96), (x + sd * w * 1.05, bot - 50), (x + sd * w * 1.05, bot - 6), (x + sd * w * 0.4, bot - 6)], L.GRAY, 1)
            poly(P, [(x + sd * w * 0.3, top + 44), (x + sd * w * 0.85, top + 84), (x + sd * w * 0.85, top + 108), (x + sd * w * 0.4, top + 112)], L.GRAY, 1)
        p = skia.Path(); p.moveTo(x - w / 2, bot); p.lineTo(x - w / 2, top + 92)
        p.cubicTo(x - w / 2, top + 40, x - 12, top + 8, x, top); p.cubicTo(x + 12, top + 8, x + w / 2, top + 40, x + w / 2, top + 92)
        p.lineTo(x + w / 2, bot); p.close()
        sh = skia.GradientShader.MakeLinear([(x - w / 2, 0), (x + w / 2, 0)],
                                            [skia.Color4f(0.95, 0.95, 0.95, 1), skia.Color4f(0.42, 0.42, 0.42, 1)])
        P.c.drawPath(p, skia.Paint(Shader=sh, AntiAlias=True))
        for sd in (-1, 1):
            P.circle(x + sd * (w / 2 + 6), top + 134, 7, L.RED if pins > 0 else L.FG, 1)
            if pins > 0: P.circle(x + sd * (w / 2 + 6), top + 134, 24, L.RED, 0.5 * pins, blur=9)


def wind(P, t, x0, x1, y0, y1, a, n=12, v=900):
    """Aire que pasa hacia arriba (el cohete cae)."""
    if a <= 0: return
    for k in range(n):
        x = x0 + (x1 - x0) * ((k * 0.618) % 1.0)
        span = y1 - y0 + 140
        y = y1 - ((t * v * (0.8 + 0.4 * ((k * 0.37) % 1)) + k * 173) % span)
        ya, yb = max(y0, y), min(y1, y + 80)
        if yb > ya: P.line(x, ya, x, yb, L.GRAY, 0.35 * a, w=3)


def building(P, x, a, floors=24, lit=1.0):
    """Edificio del mismo alto que el propulsor: 72 m ≈ 24 pisos de 3 m."""
    if a <= 0: return
    y0 = YG - H; w = 150
    P.rect(x - w / 2, y0, x + w / 2, YG, L.CARD, a)
    P.rect(x - w / 2, y0, x + w / 2, YG, L.GRAY, a, stroke=4)
    fh = H / floors
    for k in range(floors):
        on = clamp(lit * floors - k)
        for j in range(4):
            xx = x - w / 2 + 18 + j * 31
            y = YG - (k + 1) * fh
            P.rect(xx, y + 5, xx + 20, y + fh - 4, L.FG if on > 0.5 else L.DIM, a * (0.85 if on > 0.5 else 0.6))


def rig(P, t, x, top, op, a=1.0, hot=0.0, **kw):
    """Torre, brazo de atrás, cohete, brazo de adelante."""
    with P.layer(a):
        tower(P); ground(P)
        arm(P, -1, op, hot=hot)
        booster(P, x, top, t, **kw)
        carriage(P)
        arm(P, 1, op, hot=hot)


# =============================================================== 1 · gancho
def hook_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        u = clamp(t / c["p0"])
        top = lerp(400, 560, u)
        fa = 1 - 0.75 * prog(t, c["como0"] - 0.2, c["como0"] + 0.4)
        building(P, 880, fa, lit=prog(t, c["veinte"] - 0.5, c["veinte"] + 0.5, in_out_cubic))
        na = prog(t, c["veinte"] - 0.1, c["veinte"] + 0.25) * (1 - prog(t, c["como0"] - 0.2, c["como0"] + 0.2))
        P.text("+20 pisos", 880, YG - H - 28, 44, L.RED, na, face=C.FONT_BLACK)
        wind(P, t, 340, 660, 350, 1200, 0.9)
        op = 1.0
        rig(P, t, RX, top, op, rot=2.2 * math.sin(t * 1.5 + 0.4), fl=150, turn=0.5 * math.sin(t * 2.4))
        qbadge(P, 880, 640, prog(t, c["como0"] - 0.1, c["como0"] + 0.35), 54)


# =============================================================== 2 · las patas
def legs_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        m = prog(t, c["dejar"] - 0.1, c["tierra"] + 0.25, in_out_cubic)
        x = RX; bot = YG - 96; top = bot - H + 70 * 0
        ground(P)
        tower(P, m); 
        if m > 0: carriage(P, m)
        dep = prog(t, c["p0"] + 0.1, c["patas"] + 0.35, out_back)       # se despliegan
        hot = prog(t, c["pesan"] - 0.1, c["pesan"] + 0.3)
        booster(P, x, top - 40 * m, t)
        for sd in (-1, 1):
            hip = (x + sd * W * 0.5, bot - 90); foot = (lerp(hip[0], x + sd * 170, dep), lerp(bot - 220, YG - 4, dep))
            s = -1 if sd < 0 else 1
            a0 = (TX1 + 6, YA + 10 + s * 8); a1 = (ARM_X, YA + 3 + s * 72)
            p0 = (lerp(hip[0], a0[0], m), lerp(hip[1], a0[1], m)); p1 = (lerp(foot[0], a1[0], m), lerp(foot[1], a1[1], m))
            rgb = tuple(lerp(u, v, hot * (1 - m)) for u, v in zip(L.FG, L.RED))
            P.line(*p0, *p1, rgb, 1, w=16)
            if m < 0.4:
                P.line(x + sd * W * 0.5, bot - 14, *foot, rgb, (1 - m / 0.4) * dep, w=7)
                P.line(foot[0] - 30, YG - 4, foot[0] + 30, YG - 4, rgb, (1 - m / 0.4) * dep, w=12)
        # peso
        pa = hot * clamp(1 - 3 * m)
        if pa > 0:
            for sd in (-1, 1):
                fx = x + sd * 250; k = 14 * math.sin(t * 5)
                P.arrow(fx, 1010 + k, fx, 1120 + k, L.RED, pa, w=10, head=36)
            P.text("+ peso", 800, 900, 60, L.RED, pa, face=C.FONT_BLACK)
        ea = prog(t, c["cada"] - 0.15, c["cada"] + 0.25) * clamp(1 - 3 * m)
        P.text("en cada vuelo", 800, 950, 34, L.FG, ea, face=C.FONT_SEMI)
        ta = prog(t, c["tierra"], c["tierra"] + 0.35)
        P.text("las «patas»", 860, 700, 40, L.FG, ta, face=C.FONT_BOLD)
        P.text("son de la torre", 860, 752, 40, L.RED, ta, face=C.FONT_BOLD)


# =============================================================== 3 · frenar
def _engines():
    out = [(0.17, k * 120 + 30, 0) for k in range(3)]
    out += [(0.47, k * 36, 1) for k in range(10)]
    out += [(0.86, k * 18 + 9, 2) for k in range(20)]
    return out


ENG = _engines()


def brake_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        u1 = prog(t, c["f0"], c["trece"], lambda v: v)
        u2 = prog(t, c["trece"], c["e_fin"], out_cubic)
        x = 290; sc = 0.62; h = H * sc; w = W * sc
        top = 480 + 110 * u1 + 190 * u2
        n13 = prog(t, c["trece"] - 0.1, c["trece"] + 0.25); n3 = prog(t, c["tres"] - 0.15, c["tres"] + 0.3)
        ground(P)
        wind(P, t, 170, 420, 480, 1240, 1 - 0.85 * u2, v=1100)
        booster(P, x, top, t, h=h, w=w, rot=1.5 * math.sin(t * 2), fl=(210 - 110 * n3) * n13, fw=1.0 - 0.45 * n3)
        # altura
        ka = prog(t, c["km"] - 0.2, c["km"] + 0.3) * (1 - prog(t, c["trece"] - 0.3, c["trece"]))
        yb = top + h + 14
        P.line(120, yb, 120, YG - 6, L.FG, ka, w=4)
        P.line(100, yb, 140, yb, L.FG, ka, w=4); P.line(100, YG - 6, 140, YG - 6, L.FG, ka, w=4)
        P.text("1 km", 140, (yb + YG) / 2 + 12, 42, L.FG, ka, face=C.FONT_BLACK, align="left")
        # velocidad
        va = prog(t, c["mil"] - 0.15, c["mil"] + 0.25)
        slow = prog(t, c["trece"] + 0.1, c["trece"] + 0.6)
        P.text("+1000", 740, 580, 104, L.RED, va * (1 - slow), face=C.FONT_BLACK)
        P.text("km/h", 740, 636, 42, L.FG, va * (1 - slow), face=C.FONT_BOLD)
        P.text("frenando", 740, 580, 60, L.FG, prog(t, c["trece"] + 0.6, c["trece"] + 0.95), face=C.FONT_BLACK)
        # el cohete visto desde abajo: 33 motores
        ra = prog(t, c["enciende"] - 0.35, c["enciende"] + 0.1)
        if ra > 0:
            cx, cy, R = 740, 870, 205
            P.circle(cx, cy, R + 14, L.CARD, ra); P.circle(cx, cy, R + 14, L.FG, ra, stroke=5)
            for rr, ang, g in ENG:
                ex = cx + R * rr * math.cos(math.radians(ang)); ey = cy + R * rr * math.sin(math.radians(ang))
                on = (n13 if g < 2 else 0) * ((1 - n3) if g == 1 else 1)
                P.circle(ex, ey, 21, L.BG, ra); P.circle(ex, ey, 21, L.GRAY, ra, stroke=3)
                if on > 0:
                    P.circle(ex, ey, 30, L.RED, 0.45 * on * ra, blur=9)
                    P.circle(ex, ey, 18 + 1.5 * math.sin(t * 30 + ang), L.RED, on * ra)
                    P.circle(ex, ey, 7, L.WHITE, on * ra)
            P.text("13 motores", cx, 1175, 60, L.RED, n13 * (1 - n3), face=C.FONT_BLACK)
            P.text("3 motores", cx, 1175, 60, L.RED, n3, face=C.FONT_BLACK)


# =============================================================== 4 · apuntar
def steer_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        s = 1.32; h, w = 520, W * s
        g1 = prog(t, c["rejillas"] - 0.15, c["rejillas"] + 0.3); g2 = prog(t, c["abajo"] - 0.1, c["abajo"] + 0.3)
        off = 62 * math.cos((t - c["g0"]) * 1.7) * (1 - 0.75 * prog(t, c["abajo"], c["b0"]))
        rot = -off * 0.075
        x = 540 + off; top = 530
        # la línea que hay que seguir
        for k in range(16):
            y = 500 + k * 49 + (t * 60) % 49
            if y < 1240: P.line(540, y, 540, y + 20, L.DIM, 1, w=4)
        wind(P, t, 170, 910, 480, 1240, 0.9, n=18)
        booster(P, x, top, t, h=h, w=w, rot=rot, fl=150, fw=0.55, gim=rot * 3.4 + 4 * math.sin(t * 3) * g2,
                turn=1.15 * math.sin(t * 2.6) * g1, fin_rgb=L.RED if g1 > 0.5 and g2 < 0.5 else L.FG)
        la = g1 * (1 - g2)
        P.pill("rejillas", 800, 582, 38, L.RED, la)
        P.arrow(715, 582, x + 100, 582, L.RED, la, w=5, head=20)
        lb = g2
        P.pill("motores", 820, 1070, 38, L.RED, lb)
        P.arrow(728, 1070, x + 62, 1070, L.RED, lb, w=5, head=20)
        for sd in (-1, 1):
            P.arrow(x + sd * 70, 1160, x + sd * 130, 1160, L.FG, lb * (0.5 + 0.5 * math.sin(t * 6 + sd)), w=6, head=22)


# =============================================================== 5 · los brazos
CX, CY, CR = 640, 880, 165       # vista desde arriba


def top_view(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        sq = prog(t, c["aprietan"] - 0.15, c["aprietan"] + 0.4, in_out_cubic) * (1 - prog(t, c["cierran"] - 0.2, c["cierran"] + 0.25))
        cl = prog(t, c["pero"] - 0.1, c["aprietan"], in_out_cubic)
        end = prog(t, c["cierran"], c["alrededor"] + 0.2, in_out_cubic)
        gap = lerp(lerp(lerp(130, 70, cl), -34, sq), 30, end)
        P.text("visto desde arriba", 540, 505, 34, L.GRAY, prog(t, c["pero"] - 0.2, c["pero"] + 0.2), face=C.FONT_SEMI)
        # torre
        P.rect(110, CY - 90, 250, CY + 90, L.CARD, 1); P.rect(110, CY - 90, 250, CY + 90, L.FG, 1, stroke=5)
        P.line(110, CY - 90, 250, CY + 90, L.DIM, 1, w=4); P.line(250, CY - 90, 110, CY + 90, L.DIM, 1, w=4)
        # cohete (pared delgada); al apretar se abolla
        d = max(0.0, sq)
        p = skia.Path(); n = 120
        for i in range(n + 1):
            th = 2 * math.pi * i / n
            dent = d * 40 * math.exp(-((abs(math.sin(th)) - 1) / 0.12) ** 2)
            r = CR + d * 10 * math.cos(th) ** 2 - dent
            (p.moveTo if i == 0 else p.lineTo)(CX + r * math.cos(th), CY + r * math.sin(th))
        P.c.drawPath(p, paint(L.CARD, 1))
        thin = prog(t, c["delgado"] - 0.3, c["delgado"] + 0.1) * (1 - end)
        P.c.drawPath(p, paint(L.RED if d > 0.4 else L.FG, 1, 7))
        P.text("acero delgado", CX, CY + 12, 34, L.FG, thin, face=C.FONT_BOLD)
        # brazos
        for sd in (-1, 1):
            yt = CY + sd * (CR + gap); y0 = CY + sd * 100
            pts = [(244, y0 - 16), (430, yt - 16 + sd * 16), (930, yt - 16 + sd * 16), (930, yt + 16 + sd * 16), (430, yt + 16 + sd * 16), (244, y0 + 16)]
            poly(P, pts, L.DIM, 1); poly(P, pts, L.RED if d > 0.4 else L.FG, 1, 4)
            P.arrow(870, yt + sd * 110, 870, yt + sd * 46, L.RED if d > 0.3 else L.FG, max(cl * (1 - end), 0) * (1 if gap > -40 else 0), w=7, head=26)
        # tachado
        xa = prog(t, c["aprietan"] + 0.15, c["aprietan"] + 0.45) * (1 - prog(t, c["cierran"] - 0.25, c["cierran"]))
        if xa > 0:
            s = 46 * out_back(xa)
            P.circle(930, 600, 62, L.RED, xa, stroke=8)
            P.line(930 - s * 0.62, 600 - s * 0.62, 930 + s * 0.62, 600 + s * 0.62, L.RED, xa, w=11)
            P.line(930 + s * 0.62, 600 - s * 0.62, 930 - s * 0.62, 600 + s * 0.62, L.RED, xa, w=11)
        oa = prog(t, c["alrededor"], c["alrededor"] + 0.3)
        P.text("sin apretar", CX, CY + 12, 36, L.RED, oa, face=C.FONT_BOLD)


HANG = YA - PIN - 12         # punta del cohete cuando cuelga


def arms_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        tv = window(t, c["pero"] - 0.3, c["baja"] - 0.05, 0.3, 0.3)
        if tv < 1:
            if t < c["pero"] + 0.2:
                top = lerp(470, HANG - 60, prog(t, c["b0"] - 0.2, c["pero"], out_cubic)) + 5 * math.sin(t * 3)
                op, fl, pins = 1.0, 135, 0.0
            else:
                u = prog(t, c["baja"] + 0.05, c["colgado"], in_out_cubic)
                top = lerp(HANG - 60, HANG, u); op = 0.12
                fl = 135 * (1 - prog(t, c["colgado"] - 0.25, c["colgado"] + 0.1)); pins = prog(t, c["colgado"] - 0.1, c["colgado"] + 0.3)
            sw = 0.8 * math.sin((t - c["colgado"]) * 3) * math.exp(-max(0, t - c["colgado"]) * 1.0) if t > c["colgado"] else 0
            with P.layer(1 - tv):
                rig(P, t, RX, top, op, hot=pins, rot=sw, fl=fl, fw=0.55, pins=pins)
                pa = prog(t, c["apoyos"] - 0.15, c["apoyos"] + 0.25)
                P.pill("apoyos", 850, YA - 110, 40, L.RED, pa)
                P.arrow(770, YA - 96, RX + 62, YA - 14, L.RED, pa, w=5, head=20)
        top_view(P, t, tv)


# =============================================================== 6 · plan B
def sea(P, t, a, x0=640):
    if a <= 0: return
    for k in range(4):
        p = skia.Path(); y = YG - 70 + k * 26
        for i in range(61):
            x = lerp(x0 + k * 6, 1080, i / 60)
            yy = y + 9 * math.sin(x * 0.03 + t * (2.2 - 0.3 * k) + k)
            (p.moveTo if i == 0 else p.lineTo)(x, yy)
        P.c.drawPath(p, paint(L.FG, a * (1 - 0.2 * k), 6 - k))


def sea_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        tower(P); ground(P, x1=640)
        arm(P, -1, 1.0); carriage(P); arm(P, 1, 1.0)
        sea(P, t, 1)
        u = prog(t, c["desvia"] - 0.2, c["mar"] + 0.7, in_out_cubic)
        sc = 0.6
        def pos(v): return lerp(480, 880, v ** 0.9), lerp(500, YG - H * sc - 74, v ** 1.3)
        n = int(44 * u)
        for k in range(n):
            x, y = pos(k / 44)
            if k % 2 == 0: P.circle(x, y + H * sc / 2, 4, L.RED, 0.8)
        al = prog(t, c["falla"] - 0.1, c["falla"] + 0.2) * (1 - prog(t, c["desvia"] + 0.2, c["desvia"] + 0.6))
        x, y = pos(u)
        sink = prog(t, c["mar"] + 0.7, c["h0"] + 0.2, in_cubic)
        with P.clip_rect(0, 0, 1080, YG - 60):
            booster(P, x, y + 210 * sink, t, h=H * sc, w=W * sc, rot=7 * math.sin(math.pi * u) , fl=95 * (1 - prog(t, c["mar"] + 0.5, c["mar"] + 0.8)), fw=0.7)
        if al > 0:
            s = 1 + 0.08 * math.sin(t * 14)
            poly(P, [(660, 560 - 50 * s), (660 + 58 * s, 560 + 46 * s), (660 - 58 * s, 560 + 46 * s)], L.RED, al)
            P.text("!", 660, 594, 72, L.FG, al, face=C.FONT_BLACK)
        P.text("al mar", 880, 700, 56, L.RED, prog(t, c["mar"] - 0.1, c["mar"] + 0.25), face=C.FONT_BLACK)
        P.text("noviembre de 2026", 880, 748, 32, L.GRAY, prog(t, c["noviembre"] - 0.1, c["noviembre"] + 0.25), face=C.FONT_SEMI)


# =============================================================== 7 · las dos partes
def both_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        ground(P)
        u1 = prog(t, c["h0"] + 0.5, c["atrapo"] + 0.25, out_cubic); u2 = prog(t, c["partes"] - 0.25, c["partes"] + 0.5, out_cubic)
        # la misma torre en dos momentos: 21 y 22 de diciembre
        for y in range(620, YG - 10, 40): P.line(586, y, 586, y + 16, L.DIM, 1, w=4)
        for k, (x, u) in enumerate(((350, u1), (800, u2))):
            ya = 790
            P.rect(x - 190, 610, x - 130, YG, L.CARD, 1); P.rect(x - 190, 610, x - 130, YG, L.FG, 1, stroke=4)
            for j in range(9):
                y = 610 + j * (YG - 610) / 9; P.line(x - 190, y, x - 130, y + (YG - 610) / 9, L.DIM, 1, w=3)
            if k == 0: booster(P, x, lerp(420, ya - PIN - 4, u), t, a=clamp(u * 3), fl=110 * (1 - u), fw=0.55, pins=prog(u, 0.9, 1))
            else: ship(P, x, lerp(420, ya - 138, u), a=clamp(u * 3), pins=prog(u, 0.9, 1))
            P.rect(x - 134, ya, x + 90, ya + 20, L.DIM, 1, radius=4); P.rect(x - 134, ya, x + 90, ya + 20, L.FG, 1, stroke=4, radius=4)
            la = prog(u, 0.6, 1.0)
            P.text(("propulsor", "nave")[k], x + 105, 990, 34, L.FG, la, face=C.FONT_BOLD, align="left") if k == 1 else \
                P.text("propulsor", x + 40, 990, 34, L.FG, la, face=C.FONT_BOLD, align="left")
            P.text(("21 dic", "22 dic")[k], x + (40 if k == 0 else 105), 1034, 34, L.RED, la, face=C.FONT_BOLD, align="left")
        pa = prog(t, c["primera"] - 0.15, c["primera"] + 0.3)
        P.text("primera vez", 540, 555, 72 * (0.85 + 0.15 * out_back(pa)) if pa > 0 else 72, L.RED, pa, face=C.FONT_BLACK)


# =============================================================== 8 · cierre
def close_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        w = prog(t, c["colgar"] - 0.1, c["colgar"] + 0.3)
        rig(P, t, RX, HANG, 0.12, hot=w, rot=0.9 * math.sin(t * 1.9) , pins=max(0.01, w))
        qbadge(P, 850, 640, clamp(prog(t, c["k0"] - 0.05, c["k0"] + 0.35) * (1 - prog(t, c["agarra"] - 0.4, c["agarra"] - 0.1))), 54)
        ga = prog(t, c["agarra"] - 0.15, c["agarra"] + 0.2)
        P.text("agarrar", 860, 640, 56, L.GRAY, ga, face=C.FONT_BLACK)
        tw = P.text_width("agarrar", 56, C.FONT_BLACK)
        P.line(860 - tw / 2 - 10, 622, 860 + tw / 2 + 10, 622, L.RED, ga, w=8, frac=prog(t, c["agarra"] + 0.1, c["agarra"] + 0.45))
        P.text("colgar", 860, 750, 74, L.RED, w, face=C.FONT_BLACK)


# =============================================================== setup
def setup(tl, data, episode):
    global TL, EP, CHUNKS, CUE
    TL, EP = tl, episode
    c = {}
    c["veinte"] = T("hook", "veinte"); c["como0"] = T("hook", "Cómo")
    c["p0"] = T("patas"); c["patas"] = T("patas", "patas"); c["pesan"] = T("patas", "pesan"); c["cada"] = T("patas", "cada")
    c["dejar"] = T("patas", "dejar"); c["tierra"] = T("patas", "tierra")
    c["f0"] = T("frenar"); c["km"] = T("frenar", "kilómetro"); c["mil"] = T("frenar", "mil"); c["enciende"] = T("frenar", "Enciende")
    c["trece"] = T("frenar", "trece"); c["tres"] = T("frenar", "tres")
    c["g0"] = T("guiar"); c["e_fin"] = c["g0"]; c["rejillas"] = T("guiar", "rejillas"); c["abajo"] = T("guiar", "Abajo")
    c["b0"] = T("brazos"); c["pero"] = T("brazos", "Pero"); c["aprietan"] = T("brazos", "aprietan"); c["delgado"] = T("brazos", "delgado")
    c["cierran"] = T("brazos", "cierran"); c["alrededor"] = T("brazos", "alrededor"); c["baja"] = T("brazos", "baja")
    c["colgado"] = T("brazos", "colgado"); c["apoyos"] = T("brazos", "apoyos")
    c["s0"] = T("planb"); c["falla"] = T("planb", "falla"); c["desvia"] = T("planb", "desvía"); c["mar"] = T("planb", "mar")
    c["noviembre"] = T("planb", "noviembre")
    c["h0"] = T("hito"); c["atrapo"] = T("hito", "atrapó"); c["dos"] = T("hito", "dos"); c["partes"] = T("hito", "partes"); c["primera"] = T("hito", "primera")
    c["k0"] = T("cierre"); c["agarra"] = T("cierre", "agarra"); c["colgar"] = T("cierre", "colgar")
    c["end"] = tl.duration
    CUE = c
    CHUNKS = tl.chunks(SUB.measure, max_words=4)


def scene_alpha(t):
    c = CUE
    def w(a, b): return window(t, a - 0.15, b + 0.15, FADE, FADE)
    return {"hook": window(t, -1, c["p0"] + 0.15, 0.01, FADE), "legs": w(c["p0"], c["f0"]), "brake": w(c["f0"], c["g0"]),
            "steer": w(c["g0"], c["b0"]), "arms": w(c["b0"], c["s0"]), "sea": w(c["s0"], c["h0"]), "both": w(c["h0"], c["k0"]),
            "close": window(t, c["k0"] - 0.15, c["end"], FADE, 0.5), "loop": prog(t, c["end"] - 0.5, c["end"] - 0.05)}


def compose(P, t):
    al = scene_alpha(t)
    hook_scene(P, t, al["hook"]); legs_scene(P, t, al["legs"]); brake_scene(P, t, al["brake"]); steer_scene(P, t, al["steer"])
    arms_scene(P, t, al["arms"]); sea_scene(P, t, al["sea"]); both_scene(P, t, al["both"]); close_scene(P, t, al["close"])
    if al["loop"] > 0: hook_scene(P, t - CUE["end"], al["loop"])


def draw_frame(P, t):
    c = CUE
    glow = 0.5 * pulse(t, c["trece"] - 0.1, 1.2) + 0.6 * pulse(t, c["colgado"] - 0.1, 1.4) + 0.5 * pulse(t, c["primera"] - 0.1, 1.3)
    L.background(P, t, glow=glow)
    compose(P, t)
    L.vignette(P, 0.5)
    header(P)
    L.sub_band(P)
    SUB.draw(P, CHUNKS, t, **L.SUB_COLORS)


def draw_cover(P, t=0.0):
    L.background(P, 1.0, glow=0.6)
    with P.transform(40, 240, 1.0, cx=540, cy=960):
        rig(P, 0.4, RX, 560, 1.0, rot=2.0, fl=150)
    lines = ["¿CÓMO ATRAPAS", "UN COHETE SIN", "APLASTARLO?"]
    s1 = min(110, min(110 * 900 / P.text_width(l, 110, C.FONT_BLACK) for l in lines))
    for k, l in enumerate(lines):
        P.text(l, 540, 450 + k * 116, s1, L.RED if k == 2 else L.FG, 1, face=C.FONT_BLACK)
    L.vignette(P, 0.4)
    header(P)


def sfx_cues(tl):
    c = CUE
    return [(0.0, "whoosh_down", 0.25), (c["como0"], "pop", 0.25), (c["p0"], "whoosh", 0.25), (c["pesan"], "thump", 0.3),
            (c["dejar"], "whoosh", 0.25), (c["tierra"], "pop", 0.3), (c["f0"], "whoosh_down", 0.25), (c["trece"], "thump", 0.4),
            (c["tres"], "pop", 0.3), (c["g0"], "whoosh", 0.22), (c["rejillas"], "tick", 0.3), (c["abajo"], "tick", 0.3),
            (c["b0"], "whoosh_down", 0.2), (c["aprietan"], "thump", 0.35), (c["baja"], "riser", 0.2), (c["colgado"], "ding", 0.4),
            (c["s0"], "whoosh", 0.22), (c["mar"] + 0.6, "whoosh_down", 0.3), (c["h0"], "whoosh", 0.22), (c["atrapo"] + 0.2, "pop", 0.3),
            (c["partes"] + 0.3, "pop", 0.3), (c["primera"], "ding", 0.4), (c["k0"], "whoosh_down", 0.25), (c["colgar"], "swell", 0.35)]


def music_kw(tl):
    c = CUE
    return {"arp_from": c["f0"], "pulse": (c["f0"], c["g0"]), "quiet": [(c["baja"] - 0.3, c["colgado"] + 0.2)]}
