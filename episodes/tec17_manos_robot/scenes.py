"""Escenas — «¿Por qué a los robots les cuesta agarrar un huevo?» (stheq.ia, motion graphics).

Hilo visual: una pinza robótica y un huevo, siempre en el mismo lugar del cuadro. Cuadro 0: arriba un rey de ajedrez
derribado (la computadora gana) y abajo la pinza que aprieta el huevo hasta trizarlo → medidor de fuerza: poco (el
huevo se resbala), demasiado (se rompe), justo → la mano humana se llena de puntos (sensores) y luego dos dedos
corrigen un resbalón en < 0,1 s → la pinza con una cámara: ve el huevo, pero sus dedos marcan «?» → tabla de la
paradoja de Moravec (máquina vs. tú) → sensor de gel con cámara que ve la huella; mano robótica con un cubo,
contador de 13.000 años y el cubo que cae → cierre: la pinza con tacto sostiene el huevo intacto (empalma con el
cuadro 0).
"""
from __future__ import annotations
import math, random
import numpy as np
import skia
from PIL import Image
from reelforge import config as C
from reelforge import subtitles as SUB
from reelforge.draw import paint
from reelforge.ease import clamp, lerp, prog, window, pulse, out_cubic, out_back, in_out_cubic, smooth
from reelforge import marca as L

COVER = False
TL = None; EP = {}; CUE = {}; CHUNKS = []
_IMG = {}
FADE = 0.35
SHELL = (0.93, 0.91, 0.88)      # cáscara: blanco cálido apenas distinto del blanco de marca
SHADE = (0.62, 0.60, 0.57)
METAL = (0.55, 0.55, 0.55)
METAL_D = (0.30, 0.30, 0.30)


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


# =============================================================== objetos
def egg_path(x, y, s, squash=0.0):
    """Huevo (más ancho abajo) centrado en (x, y); squash lo aplana en horizontal."""
    w = 92 * s * (1 + 0.10 * squash); ht = 122 * s * (1 - 0.06 * squash); hb = 92 * s * (1 - 0.06 * squash)
    p = skia.Path()
    p.moveTo(x, y - ht)
    p.cubicTo(x + w * 0.62, y - ht, x + w, y - ht * 0.35, x + w, y + hb * 0.05)
    p.cubicTo(x + w, y + hb * 0.62, x + w * 0.55, y + hb, x, y + hb)
    p.cubicTo(x - w * 0.55, y + hb, x - w, y + hb * 0.62, x - w, y + hb * 0.05)
    p.cubicTo(x - w, y - ht * 0.35, x - w * 0.62, y - ht, x, y - ht)
    p.close()
    return p


def egg(P, x, y, s=1.0, a=1.0, crack=0.0, squash=0.0, rot=0.0):
    if a <= 0: return
    with P.layer(a), P.transform(x, y, 1.0, rot=rot, cx=0, cy=0):
        pth = egg_path(0, 0, s, squash)
        P.c.drawPath(egg_path(6 * s, 12 * s, s, squash), paint(L.BG, 0.6, blur=14 * s))
        sh = skia.GradientShader.MakeRadial((-30 * s, -40 * s), 150 * s,
                                            [skia.Color4f(*SHELL, 1), skia.Color4f(*SHADE, 1)])
        P.c.drawPath(pth, skia.Paint(Shader=sh, AntiAlias=True))
        P.circle(-34 * s, -58 * s, 16 * s, L.WHITE, 0.55, blur=10 * s)
        if crack > 0:
            pts = [(-88, -6), (-60, 8), (-42, -14), (-18, 10), (4, -12), (26, 12), (48, -10), (70, 6), (90, -4)]
            n = len(pts) - 1
            k = crack * n
            for i in range(n):
                f = clamp(k - i)
                if f <= 0: break
                (x0, y0), (x1, y1) = pts[i], pts[i + 1]
                P.line(x0 * s, y0 * s, lerp(x0, x1, f) * s, lerp(y0, y1, f) * s, L.BG, 1, w=5 * s)
            # ramitas
            if crack > 0.6:
                g = (crack - 0.6) / 0.4
                for (xa, ya, xb, yb) in [(-42, -14, -50, -44), (26, 12, 34, 44), (4, -12, 12, -40)]:
                    P.line(xa * s, ya * s, xa * s + (xb - xa) * s * g, ya * s + (yb - ya) * s * g, L.BG, 1, w=4 * s)


def gripper(P, cx, ytop, gap, a=1.0, sensors=0.0, cam=0.0, q=0.0, t=0.0, fy=1.0):
    """Pinza vista de frente: brazo desde arriba, travesaño y dos dedos que se cierran (gap = mitad de la abertura)."""
    if a <= 0: return
    with P.layer(a):
        P.rect(cx - 34, ytop - 150, cx + 34, ytop, METAL_D, 1, radius=10)
        P.rect(cx - 34, ytop - 150, cx + 34, ytop, METAL, 0.7, stroke=3, radius=10)
        P.rect(cx - gap - 70, ytop, cx + gap + 70, ytop + 46, METAL_D, 1, radius=14)
        P.rect(cx - gap - 70, ytop, cx + gap + 70, ytop + 46, METAL, 0.8, stroke=3, radius=14)
        L_ = 250 * fy
        for sgn in (-1, 1):
            x_in = cx + sgn * gap
            x_out = x_in + sgn * 56
            x0, x1 = min(x_in, x_out), max(x_in, x_out)
            P.rect(x0, ytop + 30, x1, ytop + 30 + L_, METAL, 1, radius=18)
            P.rect(x0, ytop + 30, x1, ytop + 30 + L_, L.FG, 0.5, stroke=3, radius=18)
            # almohadilla interior
            px0, px1 = (x_in - 12, x_in) if sgn > 0 else (x_in, x_in + 12)
            px0, px1 = (x_in - 0, x_in + 12) if sgn < 0 else (x_in - 12, x_in)
            P.rect(min(px0, px1), ytop + 30 + L_ * 0.45, max(px0, px1), ytop + 30 + L_ * 0.92, METAL_D, 1, radius=5)
            if sensors > 0:
                for j in range(5):
                    yy = ytop + 30 + L_ * (0.5 + 0.09 * j)
                    xx = x_in - sgn * 6
                    P.circle(xx, yy, 6, L.RED, sensors)
                    P.circle(xx, yy, 6 + 10 * pulse(t % 1.2, 0.1 * j, 0.8), L.RED, 0.35 * sensors, stroke=2)
            if q > 0:
                P.text("?", x_in + sgn * 64 + (0 if sgn > 0 else 0), ytop + 30 + L_ * 0.75, 64, L.RED, q,
                       face=C.FONT_BLACK, align="left" if sgn > 0 else "right")
        if cam > 0:
            with P.layer(cam):
                P.rect(cx + 50, ytop - 120, cx + 170, ytop - 40, L.CARD, 1, radius=14)
                P.rect(cx + 50, ytop - 120, cx + 170, ytop - 40, L.FG, 1, stroke=3, radius=14)
                P.circle(cx + 110, ytop - 80, 26, L.BG, 1); P.circle(cx + 110, ytop - 80, 26, L.FG, 1, stroke=4)
                P.circle(cx + 110, ytop - 80, 9, L.FG, 1)
                P.line(cx + 34, ytop - 80, cx + 50, ytop - 80, L.FG, 1, w=6)


def meter(P, x, y0, y1, level, a=1.0, band=1.0, labels=1.0, unknown=0.0):
    """Medidor vertical de fuerza: banda «justo» al medio; level 0..1 (abajo → arriba)."""
    if a <= 0: return
    with P.layer(a):
        P.rect(x - 18, y0, x + 18, y1, L.CARD, 1, radius=18)
        P.rect(x - 18, y0, x + 18, y1, L.LINE, 1, stroke=3, radius=18)
        h = y1 - y0
        jb0, jb1 = y1 - h * 0.62, y1 - h * 0.42
        P.rect(x - 18, jb0, x + 18, jb1, L.FG, 0.25 * band)
        P.rect(x - 18, y0, x + 18, y0 + h * 0.2, L.RED, 0.25 * band, radius=18)
        if unknown <= 0:
            yl = y1 - h * clamp(level)
            col = L.RED if level > 0.8 or level < 0.3 else L.FG
            P.rect(x - 18, yl, x + 18, y1, col, 0.85, radius=18)
            P.line(x - 34, yl, x + 34, yl, col, 1, w=5)
        else:
            P.text("?", x, (y0 + y1) / 2 + 30, 90, L.RED, unknown, face=C.FONT_BLACK, shadow=True)
        P.text("fuerza", x, y1 + 46, 26, L.GRAY, labels, face=C.FONT_SEMI)
        P.text("justo", x - 34, (jb0 + jb1) / 2 + 9, 26, L.FG, labels * band, face=C.FONT_BOLD, align="right")


def king(P, x, y, s=1.0, a=1.0, rot=0.0, rgb=None):
    if a <= 0: return
    rgb = rgb or L.FG
    with P.layer(a), P.transform(x, y, s, rot=rot, cx=0, cy=0):
        P.rect(-70, 60, 70, 92, rgb, 1, radius=10)
        p = skia.Path(); p.moveTo(-52, 60); p.lineTo(-30, -60); p.lineTo(30, -60); p.lineTo(52, 60); p.close()
        P.c.drawPath(p, paint(rgb, 1))
        P.rect(-44, -84, 44, -58, rgb, 1, radius=8)
        P.rect(-9, -150, 9, -86, rgb, 1, radius=3)
        P.rect(-30, -132, 30, -114, rgb, 1, radius=3)


def chip(P, x, y, s=1.0, a=1.0):
    if a <= 0: return
    with P.layer(a), P.transform(x, y, s, cx=0, cy=0):
        for k in range(-2, 3):
            for (dx, dy) in ((k * 26, -78), (k * 26, 78)):
                P.line(dx, dy * 0.8, dx, dy, L.GRAY, 1, w=6)
            P.line(-78, k * 26, -62, k * 26, L.GRAY, 1, w=6); P.line(62, k * 26, 78, k * 26, L.GRAY, 1, w=6)
        P.rect(-62, -62, 62, 62, L.CARD, 1, radius=12)
        P.rect(-62, -62, 62, 62, L.FG, 1, stroke=4, radius=12)
        P.text("CPU", 0, 12, 34, L.FG, 1, face=C.FONT_BLACK)


def check(P, x, y, s, rgb, a):
    if a <= 0: return
    P.line(x - 14 * s, y, x - 4 * s, y + 11 * s, rgb, a, w=6 * s)
    P.line(x - 4 * s, y + 11 * s, x + 16 * s, y - 13 * s, rgb, a, w=6 * s)


def cross(P, x, y, s, rgb, a):
    if a <= 0: return
    P.line(x - 12 * s, y - 12 * s, x + 12 * s, y + 12 * s, rgb, a, w=6 * s)
    P.line(x + 12 * s, y - 12 * s, x - 12 * s, y + 12 * s, rgb, a, w=6 * s)


# --- mano humana (palma hacia el espectador)
FINGERS = [  # (x base, y base, largo, ancho, ángulo en grados)
    (-118, -70, 230, 64, -8), (-40, -95, 270, 66, -2), (40, -92, 255, 64, 3), (112, -62, 205, 58, 9)]
THUMB = (-150, 70, 175, 70, -52)


def _capsule(P, bx, by, ln, w, ang, rgb, a, stroke=None):
    with P.transform(bx, by, 1.0, rot=ang, cx=0, cy=0):
        P.rect(-w / 2, -ln, w / 2, 0, rgb, a, radius=w / 2, stroke=stroke)


def hand(P, x, y, s=1.0, a=1.0, dots=0.0, t=0.0):
    if a <= 0: return
    with P.layer(a), P.transform(x, y, s, cx=0, cy=0):
        for (bx, by, ln, w, ang) in FINGERS + [THUMB]:
            _capsule(P, bx, by, ln, w, ang, L.SKIN, 1)
        P.rect(-160, -110, 160, 170, L.SKIN, 1, radius=70)
        P.rect(-120, 150, 120, 300, L.SKIN, 1, radius=40)
        # pliegues
        P.line(-120, -10, 60, -40, L.BROWN, 0.5, w=4); P.line(-140, 50, 40, 20, L.BROWN, 0.5, w=4)
        if dots > 0:
            rnd = random.Random(7)
            pts = []
            # yemas (densas), dedos y palma
            for (bx, by, ln, w, ang) in FINGERS + [THUMB]:
                ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
                for i in range(30):
                    u = rnd.random() ** 0.5   # más densos hacia la punta
                    v = rnd.uniform(-0.38, 0.38) * w
                    d = u * (ln - w * 0.3)
                    px, py = 0 + v, -d
                    pts.append((bx + px * ca - py * sa, by + px * sa + py * ca))
            for i in range(70):
                pts.append((rnd.uniform(-140, 140), rnd.uniform(-90, 150)))
            rnd.shuffle(pts)
            n = int(len(pts) * clamp(dots))
            for i, (px, py) in enumerate(pts[:n]):
                tw = 0.6 + 0.4 * math.sin(t * 4 + i)
                P.circle(px, py, 5.5, L.RED, 0.9 * tw)


def fingertips(P, cx, cy, gap, a=1.0, sensors=0.0, t=0.0):
    """Dos dedos (índice y pulgar) de perfil que pellizcan desde los lados."""
    if a <= 0: return
    with P.layer(a):
        for sgn in (-1, 1):
            x_in = cx + sgn * gap
            with P.transform(x_in, cy, 1.0, rot=-sgn * 90, cx=0, cy=0):
                P.rect(-46, -0, 46, 250, L.SKIN, 1, radius=46)
                P.rect(-30, 6, 30, 40, (0.85, 0.72, 0.62), 0.9, radius=12)
            if sensors > 0:
                for j in range(4):
                    P.circle(x_in - sgn * 4, cy - 30 + j * 20, 5, L.RED, sensors)


def gel(P, x, y, w, h, dent=0.0, dx=0.0, a=1.0):
    """Sensor de gel: bloque blando con la cara superior que se hunde (dent) bajo un objeto."""
    if a <= 0: return
    with P.layer(a):
        p = skia.Path()
        p.moveTo(x - w / 2, y)
        n = 40
        for i in range(n + 1):
            u = i / n
            xx = x - w / 2 + w * u
            d = dent * 70 * math.exp(-((xx - x - dx) / (w * 0.18)) ** 2)
            p.lineTo(xx, y + d)
        p.lineTo(x + w / 2, y + h); p.lineTo(x - w / 2, y + h); p.close()
        P.c.drawPath(p, paint((0.75, 0.75, 0.78), 0.35))
        P.c.drawPath(p, paint(L.FG, 0.9, 4))
        # capa reflectante arriba
        P.rect(x - w / 2, y + h - 10, x + w / 2, y + h, L.GRAY, 0.8)


def camera(P, x, y, s=1.0, a=1.0):
    if a <= 0: return
    with P.layer(a), P.transform(x, y, s, cx=0, cy=0):
        P.rect(-70, -40, 70, 44, L.CARD, 1, radius=12)
        P.rect(-70, -40, 70, 44, L.FG, 1, stroke=3, radius=12)
        P.circle(0, 2, 26, L.BG, 1); P.circle(0, 2, 26, L.FG, 1, stroke=4); P.circle(0, 2, 9, L.FG, 1)


CUBE_COLS = [L.FG, L.RED, L.GRAY, L.FG, L.DIM, L.RED, L.GRAY, L.FG, L.RED]


def cube(P, x, y, s=1.0, a=1.0, rot=0.0, shuffle=0):
    if a <= 0: return
    with P.layer(a), P.transform(x, y, s, rot=rot, cx=0, cy=0):
        P.rect(-75, -75, 75, 75, (0.06, 0.06, 0.06), 1, radius=12)
        for i in range(9):
            r, c = divmod(i, 3)
            col = CUBE_COLS[(i + shuffle) % 9]
            P.rect(-68 + c * 46, -68 + r * 46, -68 + c * 46 + 42, -68 + r * 46 + 42, col, 1, radius=7)


def robot_hand(P, x, y, s=1.0, a=1.0, open_=0.0):
    """Mano robótica esquemática: palma y cuatro dedos de tres falanges, con el pulgar al costado."""
    if a <= 0: return
    with P.layer(a), P.transform(x, y, s, cx=0, cy=0):
        P.rect(-70, 120, 70, 280, METAL_D, 1, radius=16)
        for k, bx in enumerate((-126, -42, 42, 126)):
            ang = (-10, -3, 3, 10)[k] * (1 + 2.5 * open_)
            with P.transform(bx, 0, 1.0, rot=ang, cx=0, cy=0):
                for j in range(3):
                    y0 = -58 * (j + 1)
                    P.rect(-19, y0, 19, y0 + 52, METAL, 1, radius=12)
                    P.rect(-19, y0, 19, y0 + 52, L.FG, 0.35, stroke=2, radius=12)
                    P.circle(0, y0 + 54, 8, METAL_D, 1)
        with P.transform(-170, 70, 1.0, rot=-55 - 20 * open_, cx=0, cy=0):
            for j in range(2):
                y0 = -58 * (j + 1)
                P.rect(-20, y0, 20, y0 + 52, METAL, 1, radius=12)
        P.rect(-170, -10, 170, 140, METAL_D, 1, radius=30)
        P.rect(-170, -10, 170, 140, METAL, 1, stroke=4, radius=30)


# =============================================================== escenas
GX, GY = 540, 760          # pinza: centro x y arriba de los dedos
EX, EY = 540, 1060         # huevo


def hook_scene(P, t, a, closing=False):
    """Gancho y cierre: computadora gana al ajedrez / la pinza tritura el huevo (o lo sostiene, en el cierre)."""
    if a <= 0: return
    c = CUE
    with P.layer(a):
        if not closing:
            # arriba: chip vs. rey derribado
            ca = 1.0 if COVER else prog(t, -0.2, 0.3)
            fall = 1.0 if COVER else prog(t, c["ajedrez"] - 0.2, c["ajedrez"] + 0.6, out_back)
            chip(P, 250, 600, 0.85, ca)
            P.text("vs.", 540, 615, 34, L.GRAY, ca, face=C.FONT_BOLD)
            king(P, 830, 600 + 30 * fall, 0.62, ca, rot=78 * fall, rgb=L.GRAY)
            check(P, 250, 490, 1.6, L.FG, 1.0 if COVER else prog(t, c["ajedrez"] + 0.2, c["ajedrez"] + 0.5))
            # abajo: pinza que aprieta
            sq = 1.0 if COVER else lerp(0.45, 1.0, prog(t, 0.0, c["huevo"] + 0.2, in_out_cubic))
            gap = lerp(150, 84, sq)
            cr = 1.0 if COVER else lerp(0.25, 1.0, prog(t, c["huevo"] - 0.1, c["huevo"] + 0.5))
            egg(P, EX, EY, 1.0, 1, crack=cr, squash=0.25 * cr)
            gripper(P, GX, GY + 40, gap, 1)
            q = 0 if COVER else window(t, c["porque"] - 0.2, c["a0"] + 0.1, 0.3, 0.3)
            if q > 0:
                P.text("?", 830, 1010 + 6 * math.sin(t * 3), 180, L.RED, q, face=C.FONT_BLACK, shadow=True)
        else:
            sen = prog(t, c["c0"], c["c0"] + 0.6)
            egg(P, EX, EY, 1.0, 1)
            gripper(P, GX, GY + 40, 100, 1, sensors=sen, t=t)
            meter(P, 900, 820, 1240, 0.52, 1, band=1, labels=1)
            s2 = prog(t, c["sentir"] - 0.1, c["sentir"] + 0.4)
            if s2 > 0:
                for k in range(3):
                    r = 60 + ((t * 120 + k * 60) % 180)
                    P.circle(EX, EY, r + 60, L.RED, 0.25 * s2 * (1 - (r - 60) / 180), stroke=3)
                P.pill("sentir", 540, 520, 40, L.RED, s2, fill_a=0.12)


def squeeze_scene(P, t, a):
    """Muy poco: se resbala; demasiado: se rompe; justo."""
    if a <= 0: return
    c = CUE
    with P.layer(a):
        m = prog(t, c["p0"] - 0.1, c["p0"] + 0.5)
        lo = prog(t, c["poco"] - 0.2, c["poco"] + 0.5)
        slip = prog(t, c["resbala"] - 0.1, c["resbala"] + 0.8, smooth)
        hi = prog(t, c["demasiado"] - 0.2, c["demasiado"] + 0.4)
        brk = prog(t, c["rompe"] - 0.15, c["rompe"] + 0.45)
        # nivel del medidor: justo → poco → demasiado
        lvl = lerp(lerp(0.52, 0.12, lo), 0.95, hi)
        gap = lerp(lerp(98, 118, lo), 80, hi)
        ey = EY + 240 * slip * (1 - hi)
        ea = 1 - 0.85 * slip * (1 - hi)
        if hi > 0:  # vuelve el huevo para el apretón
            ey = EY; ea = hi
        egg(P, EX, ey, 1.0, ea if hi > 0 else (1 if lo < 1 else ea), crack=brk, squash=0.3 * brk)
        if slip > 0 and hi < 1:
            P.arrow(EX + 170, EY - 40, EX + 170, EY + 120, L.RED, slip * (1 - hi), w=6, head=18)
        gripper(P, GX, GY + 40, gap, 1)
        meter(P, 900, 820, 1240, lvl, m, band=prog(t, c["justo"] - 0.1, c["justo"] + 0.4), labels=m)
        P.pill("muy poco", 300, 520, 36, L.RED, window(t, c["poco"] - 0.1, c["demasiado"] - 0.1, 0.3, 0.3), fill_a=0.12)
        P.pill("demasiado", 300, 520, 36, L.RED, window(t, c["demasiado"] - 0.1, c["t0"] + 0.1, 0.3, 0.3), fill_a=0.12)


def touch_scene(P, t, a):
    """Tu mano siente: 17.000 sensores; un resbalón se corrige en < 0,1 s."""
    if a <= 0: return
    c = CUE
    with P.layer(a):
        sw = prog(t, c["si"] - 0.25, c["si"] + 0.35)
        # mano con sensores
        ha = (1 - sw) * prog(t, c["t0"] - 0.1, c["t0"] + 0.4)
        if ha > 0:
            d = prog(t, c["siente"] - 0.1, c["sensores"] + 0.4, in_out_cubic)
            hand(P, 540, 1030, 0.88, ha, dots=d, t=t)
            na = prog(t, c["n17"] - 0.15, c["n17"] + 0.3)
            if na > 0:
                v = int(17000 * prog(t, c["n17"] - 0.15, c["n17"] + 0.8, out_cubic))
                s = f"{v:,}".replace(",", ".")
                P.text(s, 540, 590, 120, L.RED, ha * na, face=C.FONT_BLACK, shadow=True)
                P.text("sensores de tacto", 540, 645, 34, L.FG, ha * prog(t, c["sensores"] - 0.1, c["sensores"] + 0.3),
                       face=C.FONT_SEMI)
        # pellizco y resbalón
        if sw > 0:
            sl = prog(t, c["resbalar"] - 0.2, c["resbalar"] + 0.5, smooth) * (1 - prog(t, c["aprietas"] - 0.1, c["aprietas"] + 0.3))
            fix = prog(t, c["aprietas"] - 0.2, c["aprietas"] + 0.3)
            ey = 900 + 50 * prog(t, c["resbalar"] - 0.2, c["aprietas"], smooth)
            gap = lerp(102, 92, fix)
            egg(P, 540, ey, 1.0, sw)
            fingertips(P, 540, 900, gap, sw, sensors=sw * (0.4 + 0.6 * pulse(t, c["notas"] - 0.1, 0.6)), t=t)
            if sl > 0:
                P.arrow(540, ey + 120, 540, ey + 200, L.RED, sl * sw, w=6, head=18)
            ta = prog(t, c["decima"] - 0.15, c["decima"] + 0.3)
            if ta > 0:
                P.pill("< 0,1 s", 540, 560, 46, L.RED, ta * sw, fill_a=0.12)
                P.arc_progress(540, 1180, 60, prog(t, c["decima"], c["decima"] + 0.5), L.RED, ta * sw, w=8)
            meter(P, 960, 760, 1160, lerp(0.42, 0.55, fix), sw, band=1, labels=1)
            P.pill("lo notas", 230, 760, 32, L.FG, prog(t, c["notas"] - 0.1, c["notas"] + 0.3) * sw, fill_a=0.06)


def robot_scene(P, t, a):
    """La pinza con cámara: ve el huevo, pero no lo siente."""
    if a <= 0: return
    c = CUE
    with P.layer(a):
        cam = prog(t, c["camaras"] - 0.2, c["camaras"] + 0.3, out_back)
        egg(P, EX, EY, 1.0, 1)
        gripper(P, GX, GY + 40, 104, 1, cam=clamp(cam), q=prog(t, c["sienten"] - 0.1, c["sienten"] + 0.3))
        va = prog(t, c["ven"] - 0.1, c["ven"] + 0.4)
        if va > 0:
            p = paint(L.FG, 0.7 * va, 3)
            p.setPathEffect(skia.DashPathEffect.Make([14, 10], -t * 40))
            ox, oy = GX + 110, GY + 40 - 80
            for dx in (-95, 95):
                P.c.drawLine(ox, oy, EX + dx, EY, p)
            P.pill("la ve", 820, 700, 34, L.FG, va, fill_a=0.06)
            check(P, 905, 700, 1.3, L.FG, va)
        sa = prog(t, c["sienten"] - 0.1, c["sienten"] + 0.3)
        P.pill("no la siente", 300, 520, 36, L.RED, sa, fill_a=0.12)
        meter(P, 900, 860, 1240, 0.5, prog(t, c["r0"], c["r0"] + 0.4), band=0.4, labels=0, unknown=max(sa, 0.001))


def paradox_scene(P, t, a):
    """Tabla: máquina vs. tú, ajedrez vs. agarrar."""
    if a <= 0: return
    c = CUE
    with P.layer(a):
        h = prog(t, c["x0"], c["x0"] + 0.5)
        chip_a = h
        king(P, 450, 650, 0.7, h)
        egg(P, 790, 650, 0.85, h)
        P.text("ajedrez", 450, 770, 32, L.GRAY, h, face=C.FONT_SEMI)
        P.text("agarrar", 790, 770, 32, L.GRAY, h, face=C.FONT_SEMI)
        P.line(110, 815, 970, 815, L.LINE, h, w=3)
        # fila máquina
        P.text("máquina", 120, 925, 38, L.FG, chip_a, face=C.FONT_BOLD, align="left")
        P.pill("fácil", 450, 912, 40, L.FG, prog(t, c["facil"] - 0.15, c["facil"] + 0.3, out_back), fill_a=0.08)
        P.pill("difícil", 790, 912, 40, L.RED, prog(t, c["dificil"] - 0.15, c["dificil"] + 0.3, out_back), fill_a=0.14)
        # fila tú
        ta = prog(t, c["tu"] - 0.15, c["tu"] + 0.4)
        P.text("tú", 120, 1065, 38, L.FG, ta, face=C.FONT_BOLD, align="left")
        P.pill("difícil", 450, 1052, 40, L.GRAY, prog(t, c["dificil"] + 0.1, c["dificil"] + 0.5), fill_a=0.06)
        P.pill("fácil", 790, 1052, 40, L.GRAY, ta, fill_a=0.06)
        # cruce
        xa = prog(t, c["moravec"] - 0.4, c["moravec"] + 0.4, in_out_cubic)
        if xa > 0:
            P.line(450, 970, 790, 1000, L.RED, 0.6 * xa, w=4, frac=xa)
            P.line(790, 970, 450, 1000, L.RED, 0.6 * xa, w=4, frac=xa)
        P.pill("paradoja de Moravec", 540, 1210, 46, L.RED, prog(t, c["moravec"] - 0.2, c["moravec"] + 0.3, out_back),
               fill_a=0.14)


def solution_scene(P, t, a):
    """Sensor de gel con cámara; mano robótica que practica en simulación y deja caer el cubo."""
    if a <= 0: return
    c = CUE
    with P.layer(a):
        sw = prog(t, c["openai"] - 0.4, c["openai"] + 0.2)
        ga = (1 - sw) * prog(t, c["s0"], c["s0"] + 0.4)
        if ga > 0:
            with P.layer(ga):
                P.pill("tacto", 540, 520, 40, L.RED, prog(t, c["tacto"] - 0.1, c["tacto"] + 0.3), fill_a=0.12)
                gl = prog(t, c["gel"] - 0.2, c["gel"] + 0.3)
                press = prog(t, c["aplasta"] - 0.6, c["aplasta"] + 0.2, in_out_cubic)
                # huevo que baja y presiona el gel
                egg(P, 400, lerp(700, 790, press), 0.75, gl)
                gel(P, 400, 880, 460, 120, dent=press, a=gl)
                P.text("gel", 400, 1040, 32, L.GRAY, gl, face=C.FONT_SEMI)
                ca = prog(t, c["camara"] - 0.2, c["camara"] + 0.3)
                camera(P, 400, 1150, 1.0, ca)
                if ca > 0:
                    p = paint(L.FG, 0.6 * ca, 3)
                    p.setPathEffect(skia.DashPathEffect.Make([12, 9], -t * 40))
                    P.c.drawLine(400, 1110, 220, 1010, p); P.c.drawLine(400, 1110, 580, 1010, p)
                # lo que ve la cámara
                va = prog(t, c["ve"] - 0.1, c["ve"] + 0.4)
                if va > 0:
                    X0, Y0, X1, Y1 = 700, 860, 980, 1140
                    P.rect(X0, Y0, X1, Y1, L.CARD, va, radius=20)
                    P.rect(X0, Y0, X1, Y1, L.FG, va, stroke=3, radius=20)
                    r = 90 * press
                    if r > 2:
                        sh = skia.GradientShader.MakeRadial((840, 1000), r,
                                                            [skia.Color4f(*L.RED, 0.95 * va), skia.Color4f(*L.RED, 0.0)])
                        P.c.drawCircle(840, 1000, r, skia.Paint(Shader=sh, AntiAlias=True))
                    P.text("lo que ve", 840, 1185, 28, L.GRAY, va, face=C.FONT_SEMI)
                    P.arrow(600, 1150, 690, 1080, L.GRAY, va, w=3, head=12)
        if sw > 0:
            with P.layer(sw):
                # cuadrícula de simulación
                p = paint(L.FG, 0.10, 2)
                for k in range(0, 9):
                    P.c.drawLine(150 + k * 98, 560, 150 + k * 98, 1280, p)
                for k in range(0, 8):
                    P.c.drawLine(150, 560 + k * 103, 934, 560 + k * 103, p)
                P.pill("simulación", 540, 520, 36, L.FG, 1, fill_a=0.06)
                drop = prog(t, c["caia"] - 0.2, c["caia"] + 0.7, lambda u: clamp(u) ** 2)
                yrs = prog(t, c["anos"] - 0.4, c["rubik"] + 0.6, out_cubic)
                v = int(13000 * yrs)
                P.text(f"{v:,}".replace(",", ".") + " años", 540, 680, 84, L.RED, prog(t, c["anos"] - 0.4, c["anos"]),
                       face=C.FONT_BLACK, shadow=True)
                robot_hand(P, 540, 1060, 0.95, 1, open_=0.4 * drop)
                cy = 960 + 250 * drop
                cube(P, 540 + 60 * drop, cy, 0.9, prog(t, c["rubik"] - 0.3, c["rubik"] + 0.2), rot=(t * 40 if drop == 0 else 160 * drop) % 360 * 0 + 25 * math.sin(t * 2.5) * (1 - drop) + 120 * drop,
                     shuffle=int(t * 3) % 9 if drop == 0 else 0)
                if drop > 0.3:
                    cross(P, 760, 930, 2.0, L.RED, prog(t, c["caia"] + 0.1, c["caia"] + 0.4))


# =============================================================== setup
def setup(tl, data, episode):
    global TL, EP, CHUNKS, CUE
    TL, EP = tl, episode
    c = {}
    c["ajedrez"] = T("hook", "ajedrez"); c["huevo"] = T("hook", "huevo"); c["porque"] = T("hook", "Por")
    c["a0"] = c["p0"] = T("apretar"); c["justo"] = T("apretar", "justo"); c["poco"] = T("apretar", "poco")
    c["resbala"] = T("apretar", "resbala"); c["demasiado"] = T("apretar", "Demasiado"); c["rompe"] = T("apretar", "rompe")
    c["t0"] = T("tacto"); c["siente"] = T("tacto", "siente"); c["n17"] = T("tacto", "17")
    c["sensores"] = T("tacto", "sensores"); c["si"] = T("tacto", "empieza"); c["resbalar"] = T("tacto", "resbalar")
    c["notas"] = T("tacto", "notas"); c["decima"] = T("tacto", "décima"); c["aprietas"] = T("tacto", "aprietas")
    c["r0"] = T("robot"); c["camaras"] = T("robot", "cámaras"); c["ven"] = T("robot", "Ven"); c["sienten"] = T("robot", "sienten")
    c["x0"] = T("paradoja"); c["facil"] = T("paradoja", "fácil"); c["tu"] = T("paradoja", "tú")
    c["dificil"] = T("paradoja", "difícil"); c["moravec"] = T("paradoja", "Moravec")
    c["s0"] = T("solucion"); c["tacto"] = T("solucion", "tacto"); c["gel"] = T("solucion", "gel")
    c["camara"] = T("solucion", "cámara"); c["ve"] = T("solucion", "ve"); c["aplasta"] = T("solucion", "aplasta")
    c["openai"] = T("solucion", "OpenAI"); c["anos"] = T("solucion", "años"); c["rubik"] = T("solucion", "cubo")
    c["caia"] = T("solucion", "caía")
    c["c0"] = T("cierre"); c["sentir"] = T("cierre", "sentir")
    c["end"] = tl.duration
    CUE = c
    CHUNKS = tl.chunks(SUB.measure, max_words=4)


def scene_alpha(t):
    c = CUE
    return {
        "hook": window(t, -1, c["a0"] + 0.15, 0.01, FADE),
        "squeeze": window(t, c["a0"] - 0.15, c["t0"] + 0.15, FADE, FADE),
        "touch": window(t, c["t0"] - 0.15, c["r0"] + 0.15, FADE, FADE),
        "robot": window(t, c["r0"] - 0.15, c["x0"] + 0.15, FADE, FADE),
        "paradox": window(t, c["x0"] - 0.15, c["s0"] + 0.15, FADE, FADE),
        "solution": window(t, c["s0"] - 0.15, c["c0"] + 0.15, FADE, FADE),
        "close": window(t, c["c0"] - 0.15, c["end"] + 1, FADE, 0.01),
    }


def compose(P, t):
    al = scene_alpha(t)
    hook_scene(P, t, al["hook"])
    squeeze_scene(P, t, al["squeeze"])
    touch_scene(P, t, al["touch"])
    robot_scene(P, t, al["robot"])
    paradox_scene(P, t, al["paradox"])
    solution_scene(P, t, al["solution"])
    hook_scene(P, t, al["close"], closing=True)


def draw_frame(P, t):
    c = CUE
    glow = 0.4 * pulse(t, c["huevo"] - 0.1, 1.0) + 0.5 * pulse(t, c["sienten"] - 0.1, 1.2) \
        + 0.5 * pulse(t, c["moravec"] - 0.1, 1.2)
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
    with P.transform(0, 170, 0.85, cx=540, cy=1000):
        egg(P, EX, EY, 1.0, 1, crack=1.0, squash=0.25)
        gripper(P, GX, GY + 40, 84, 1)
        P.text("?", 830, 1010, 180, L.RED, 1, face=C.FONT_BLACK, shadow=True)
    COVER = False
    l1, l2, l3 = "¿POR QUÉ A LOS ROBOTS", "LES CUESTA AGARRAR", "UN HUEVO?"
    s1 = min(84, 84 * 940 / P.text_width(l1, 84, C.FONT_BLACK))
    P.text(l1, 540, 450, s1, L.FG, 1, face=C.FONT_BLACK)
    P.text(l2, 540, 550, s1, L.FG, 1, face=C.FONT_BLACK)
    P.text(l3, 540, 680, 120, L.RED, 1, face=C.FONT_BLACK)
    L.vignette(P, 0.4)
    header(P)


def sfx_cues(tl):
    c = CUE
    return [(c["ajedrez"], "thump", 0.35), (c["huevo"], "pop_low", 0.45), (c["porque"], "tick", 0.3),
            (c["a0"], "whoosh", 0.3), (c["justo"], "ding", 0.3), (c["resbala"], "whoosh_down", 0.3),
            (c["rompe"], "thump", 0.45),
            (c["t0"], "whoosh", 0.3), (c["n17"], "riser", 0.3), (c["decima"], "ding", 0.35),
            (c["r0"], "whoosh", 0.3), (c["camaras"], "pop", 0.3), (c["sienten"], "thump", 0.4),
            (c["x0"], "whoosh", 0.3), (c["facil"], "pop", 0.3), (c["dificil"], "pop_low", 0.35), (c["moravec"], "ding", 0.45),
            (c["s0"], "whoosh", 0.3), (c["aplasta"], "pop", 0.3), (c["openai"], "whoosh", 0.3), (c["caia"], "thump", 0.4),
            (c["c0"], "whoosh_down", 0.3), (c["sentir"], "swell", 0.35)]


def music_kw(tl):
    c = CUE
    return {"arp_from": c["t0"], "pulse": (c["x0"], c["c0"]), "quiet": [(c["r0"], c["x0"] - 0.3)]}
