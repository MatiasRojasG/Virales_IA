"""Escenas — «¿Por qué el GPS te pone en la vereda de enfrente?» (stheq.ia, motion graphics).

Hilo visual: mapa visto desde arriba: tú en una vereda, el auto llega y el punto del GPS aparece enfrente →
tres satélites sobre la curva de la Tierra mandan pulsos con su hora → círculos de distancia que se cruzan en el
celular → a cielo abierto, un círculo de ≈ 5 m → corte lateral: suben los edificios, uno tapa un satélite y la señal
de otro rebota en el muro de enfrente → el rebote es más largo: el pulso llega tarde y el «tú» fantasma se corre →
simulación (NumPy) en el mapa: tres rebotes y la nube de cálculos cruza la calle → sin los rebotes vuelve; los
edificios se vuelven 3D; barras −75 % → vuelta al mapa del gancho (loop).
"""
from __future__ import annotations
import json, math
from pathlib import Path
import numpy as np
import skia
from PIL import Image
from reelforge import config as C
from reelforge import subtitles as SUB
from reelforge.draw import paint
from reelforge.ease import clamp, lerp, prog, window, pulse, out_cubic, out_back, in_out_cubic
from reelforge import marca as L

HERE = Path(__file__).resolve().parent
TL = None; EP = {}; CUE = {}; CHUNKS = []
_IMG = {}
FADE = 0.35

EXP = json.loads((HERE / "experiment.json").read_text())

# ---------------------------------------------------------------- mapa (vista desde arriba)
S = 14.0                 # px por metro
MX, MY = 540, 890        # origen del mapa (centro de la calle)
HALF = EXP["media_calle"]
USER = EXP["usuario"]
CITY = (EXP["ciudad"]["x"], EXP["ciudad"]["y"])
HOOK_PIN = (8.0, 2.0)    # gancho: el punto aparece en la vereda de enfrente


def mx(xm): return MX + xm * S


def my(ym): return MY + ym * S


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
BLOCKS_L = [(70, 505, mx(-HALF) - 6, 1030), (70, 1100, mx(-HALF) - 6, 1285)]
BLOCKS_R = [(mx(HALF) + 6, 505, 1010, 1030), (mx(HALF) + 6, 1100, 1010, 1285)]


def city_map(P, a=1.0, t=0.0, glow=0.0, depth=0.0, bld_a=1.0):
    """Calle vista desde arriba. `depth` (0..1) levanta los edificios en 3D."""
    if a <= 0: return
    with P.layer(a):
        with P.clip_rect(40, 480, 1040, 1300):
            # calle y veredas
            P.rect(mx(-HALF), 470, mx(HALF), 1310, L.CARD, 1)
            for s in (-1, 1):
                x0, x1 = sorted((mx(s * HALF), mx(s * 6)))
                P.rect(x0, 470, x1, 1310, L.LINE, 1)
                P.line(mx(s * 6), 470, mx(s * 6), 1310, L.DIM, 1, w=3, cap="butt")
            for k in range(12):                                          # línea central
                y0 = 470 + ((k * 90 + t * 0) % 1080)
                P.line(MX, y0, MX, y0 + 44, L.GRAY, 0.7, w=5, cap="butt")
            # calle transversal
            P.rect(40, 1040, 1040, 1090, L.CARD, 1)
            # manzanas / edificios
            dx, dy = -26 * depth, -34 * depth
            for (x0, y0, x1, y1) in BLOCKS_L + BLOCKS_R:
                with P.layer(bld_a):
                    if depth > 0:
                        P.rect(x0, y0, x1, y1, L.BG, 0.9)
                        # caras laterales
                        path = skia.Path(); path.moveTo(x1, y0); path.lineTo(x1 + dx, y0 + dy)
                        path.lineTo(x1 + dx, y1 + dy); path.lineTo(x1, y1); path.close()
                        P.c.drawPath(path, paint(L.DIM, 0.9))
                        path = skia.Path(); path.moveTo(x0, y1); path.lineTo(x0 + dx, y1 + dy)
                        path.lineTo(x1 + dx, y1 + dy); path.lineTo(x1, y1); path.close()
                        P.c.drawPath(path, paint(L.GRAY, 0.55))
                    P.rect(x0 + dx, y0 + dy, x1 + dx, y1 + dy, L.BG, 1, radius=6)
                    P.rect(x0 + dx, y0 + dy, x1 + dx, y1 + dy, L.FG, 0.85, stroke=3, radius=6)
                    if glow > 0:
                        P.rect(x0 + dx, y0 + dy, x1 + dx, y1 + dy, L.RED, glow, stroke=4, radius=6)
                    # azoteas: rejilla tenue
                    for gx in np.arange(x0 + 40, x1 - 20, 64):
                        P.line(gx + dx, y0 + 18 + dy, gx + dx, y1 - 18 + dy, L.LINE, 1, w=2)


def person_dot(P, x, y, a=1.0, t=0.0, ring=True, rgb=None):
    if a <= 0: return
    rgb = rgb or L.FG
    if ring:
        ph = (t * 0.8) % 1
        P.circle(x, y, 14 + 34 * ph, rgb, a * 0.5 * (1 - ph), stroke=3)
    P.circle(x, y, 15, L.BG, a)
    P.circle(x, y, 12, rgb, a)


def pin(P, x, y, a=1.0, s=1.0, rgb=None):
    """Marcador del mapa: la punta toca (x, y)."""
    if a <= 0: return
    rgb = rgb or L.RED
    r = 24 * s; cy = y - 50 * s
    path = skia.Path()
    path.moveTo(x, y)
    path.lineTo(x - r * 0.86, cy + r * 0.5)
    path.arcTo(skia.Rect(x - r, cy - r, x + r, cy + r), 150, 240, False)
    path.close()
    P.c.drawPath(path, paint(L.BG, 0.7 * a, blur=6))
    P.c.drawPath(path, paint(rgb, a))
    P.circle(x, cy, r * 0.42, L.BG, a)
    P.circle(x, y, 7 * s, rgb, 0.35 * a, blur=4)


def car(P, x, y, a=1.0, ang=0.0):
    """Auto visto desde arriba (frente hacia abajo)."""
    if a <= 0: return
    with P.layer(a):
        with P.transform(rot=ang, cx=x, cy=y):
            P.rect(x - 32, y - 58, x + 32, y + 58, L.BG, 0.8, radius=16, blur=8)
            P.rect(x - 30, y - 56, x + 30, y + 56, L.FG, 1, radius=16)
            P.rect(x - 22, y + 4, x + 22, y + 30, L.DIM, 1, radius=6)        # parabrisas
            P.rect(x - 22, y - 44, x + 22, y - 26, L.DIM, 1, radius=6)       # luneta
            P.rect(x - 24, y + 48, x - 12, y + 54, L.RED, 0.9, radius=2)
            P.rect(x + 12, y + 48, x + 24, y + 54, L.RED, 0.9, radius=2)


def satellite(P, x, y, s=1.0, a=1.0, rot=-20):
    if a <= 0: return
    with P.layer(a):
        with P.transform(rot=rot, cx=x, cy=y, s=s):
            for d in (-1, 1):
                P.rect(x + d * 26, y - 12, x + d * 82, y + 12, L.DIM, 1, radius=3)
                P.rect(x + d * 26, y - 12, x + d * 82, y + 12, L.FG, 1, stroke=2.5, radius=3)
                for k in range(1, 4):
                    xx = x + d * (26 + k * 14)
                    P.line(xx, y - 12, xx, y + 12, L.FG, 0.6, w=1.5)
            P.rect(x - 22, y - 20, x + 22, y + 20, L.FG, 1, radius=6)
            P.circle(x, y + 26, 7, L.GRAY, 1)


def clock(P, x, y, r, a=1.0, t=0.0):
    if a <= 0: return
    P.circle(x, y, r, L.BG, a)
    P.circle(x, y, r, L.FG, a, stroke=3)
    ang = t * 6
    P.line(x, y, x + r * 0.7 * math.sin(ang), y - r * 0.7 * math.cos(ang), L.RED, a, w=3)
    P.line(x, y, x, y - r * 0.5, L.FG, a, w=3)


def phone(P, x, y, a=1.0, s=1.0, glow=0.0):
    if a <= 0: return
    w, h = 34 * s, 62 * s
    if glow > 0:
        P.circle(x, y, 60 * s, L.RED, 0.35 * glow, blur=18)
    P.rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2, L.FG, a, radius=8 * s)
    P.rect(x - w / 2 + 4 * s, y - h / 2 + 8 * s, x + w / 2 - 4 * s, y + h / 2 - 8 * s, L.BG, a, radius=3 * s)
    P.circle(x, y, 5 * s, L.RED, a)


def dashed(P, x0, y0, x1, y1, rgb, a, w=3, seg=16, gap=12, frac=1.0):
    if a <= 0 or frac <= 0: return
    L_ = math.hypot(x1 - x0, y1 - y0) * frac
    ux, uy = (x1 - x0) / max(1e-6, math.hypot(x1 - x0, y1 - y0)), (y1 - y0) / max(1e-6, math.hypot(x1 - x0, y1 - y0))
    d = 0.0
    while d < L_:
        e = min(d + seg, L_)
        P.line(x0 + ux * d, y0 + uy * d, x0 + ux * e, y0 + uy * e, rgb, a, w=w, cap="butt")
        d += seg + gap


def poly_point(pts, u):
    """Punto a fracción u (0..1) del largo de una polilínea."""
    seg = [math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(len(pts) - 1)]
    tot = sum(seg); d = clamp(u) * tot
    for i, s_ in enumerate(seg):
        if d <= s_ or i == len(seg) - 1:
            f = d / max(s_, 1e-6)
            return (lerp(pts[i][0], pts[i + 1][0], f), lerp(pts[i][1], pts[i + 1][1], f))
        d -= s_
    return pts[-1]


def poly(P, pts, rgb, a, w=5, frac=1.0, glow=False):
    if a <= 0 or frac <= 0: return
    seg = [math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(len(pts) - 1)]
    tot = sum(seg); d = clamp(frac) * tot
    for i, s_ in enumerate(seg):
        if d <= 0: break
        f = min(1.0, d / s_)
        P.line(pts[i][0], pts[i][1], lerp(pts[i][0], pts[i + 1][0], f), lerp(pts[i][1], pts[i + 1][1], f),
               rgb, a, w=w, glow=glow)
        d -= s_


# =============================================================== 1 · gancho (y cierre)
def hook_scene(P, t, a, closing=False):
    if a <= 0: return
    c = CUE
    ux, uy = mx(USER[0]), my(USER[1])
    px, py = mx(HOOK_PIN[0]), my(HOOK_PIN[1])
    if not closing:
        g = 0.55 * pulse(t, c["edificios"] - 0.1, 1.4)
        u_car = prog(t, 0.0, c["enfrente"] + 0.2, in_out_cubic)
        jump = prog(t, c["enfrente"] - 0.35, c["enfrente"] + 0.35, out_back)
        q = prog(t, c["edificios"] - 0.2, c["edificios"] + 0.3)
        bounce = 0.0
    else:
        g = 0.0; u_car = 1.0; jump = 1.0; q = 0.0
        bounce = prog(t, c["reboto"] - 0.3, c["reboto"] + 0.5)
    city_map(P, a, t, glow=g)
    with P.layer(a):
        # rebote (solo en el cierre): la señal golpea el muro de enfrente y vuelve hacia ti
        if bounce > 0:
          with P.clip_rect(40, 480, 1040, 1310):
            poly(P, REFL[1], L.RED, 0.9, w=5, frac=bounce, glow=True)
        person_dot(P, ux, uy, 1, t)
        # auto: baja por la pista derecha y se detiene junto al punto (equivocado)
        cy = lerp(380, py - 20, u_car)
        car(P, mx(3.2), cy, 1)
        # punto del GPS: nace sobre ti y salta a la vereda de enfrente
        x = lerp(ux, px, jump); y = lerp(uy, py, jump) - 60 * math.sin(math.pi * clamp(jump)) * (1 - closing)
        sa = prog(t, 0.15, 0.6) if not closing else 1.0
        if closing:
            sa *= 0.75 + 0.25 * (0.5 + 0.5 * math.sin(t * 6))
        pin(P, x, y, sa, 1.15)
        if closing and prog(t, c["tarde2"] - 0.2, c["tarde2"] + 0.4) > 0:
            k = prog(t, c["tarde2"] - 0.2, c["tarde2"] + 0.6)
            P.circle(px, py, 20 + 60 * k, L.RED, 0.8 * (1 - k), stroke=4)
        qbadge(P, MX, 600, q * (1 - prog(t, c["s0"] - 0.6, c["s0"])), 44)


# =============================================================== 2 · satélites y distancias
SATS = [(190, 620), (540, 545), (890, 640)]
PH = (540, 1150)          # celular sobre la Tierra
EARTH_C, EARTH_R = (540, 2700), 1520


def earth(P, a):
    if a <= 0: return
    with P.clip_rect(40, 470, 1040, 1310):
        P.circle(*EARTH_C, EARTH_R, L.CARD, a)
        P.circle(*EARTH_C, EARTH_R, L.FG, 0.8 * a, stroke=4)
        for k in range(1, 4):
            P.circle(*EARTH_C, EARTH_R - k * 55, L.LINE, a, stroke=2)


def sats_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        earth(P, 1)
        rise = prog(t, c["s0"] - 0.1, c["satelites"] + 0.6)
        phone(P, PH[0], PH[1] - 6, 1, 1.0, glow=pulse(t, c["todas"] - 0.05, 1.4))
        tim = prog(t, c["hora"] - 0.2, c["hora"] + 0.3)
        travel = prog(t, c["tardo"] - 0.3, c["tardo"] + 0.6)
        circ = prog(t, c["distancia_w"] - 0.2, c["todas"] + 0.2, in_out_cubic)
        for k, (sx, sy) in enumerate(SATS):
            d = prog(t, c["s0"] + 0.25 * k, c["satelites"] + 0.4 + 0.25 * k, out_back)
            yy = lerp(sy - 140, sy, d)
            # pulsos que bajan desde cada satélite
            if tim > 0:
                for j in range(3):
                    ph = (t * 0.55 + j / 3 + k * 0.17) % 1
                    x = lerp(sx, PH[0], ph); y = lerp(yy + 30, PH[1] - 40, ph)
                    P.circle(x, y, 7, L.RED, 0.9 * tim * (1 - ph * 0.3))
                    P.circle(x, y, 16, L.RED, 0.22 * tim, blur=6)
                P.line(sx, yy + 30, PH[0], PH[1] - 40, L.FG, 0.12 * tim, w=2)
            if travel > 0:
                P.line(sx, yy + 30, PH[0], PH[1] - 40, L.FG, 0.7, w=3, frac=travel)
            # círculo de distancia
            if circ > 0:
                r = math.hypot(PH[0] - sx, PH[1] - 6 - yy)
                with P.clip_rect(40, 470, 1040, 1310):
                    rect = skia.Rect(sx - r, yy - r, sx + r, yy + r)
                    base = math.degrees(math.atan2(PH[1] - 6 - yy, PH[0] - sx))
                    sweep = 150 * clamp(circ * 1.6 - 0.2 * k)
                    P.c.drawArc(rect, base - sweep / 2, sweep, False, paint(L.FG, 0.8, 3))
            satellite(P, sx, yy, 0.95, d, rot=-18 + 18 * k)
            if tim > 0:
                clock(P, sx, yy - 70, 24, tim, t + k)
        if circ > 0.85:
            k = pulse(t, c["todas"] - 0.05, 1.2)
            P.circle(PH[0], PH[1] - 6, 26 + 30 * k, L.RED, 0.9, stroke=4)


# =============================================================== 3 · cielo abierto y corte de la calle
GY = 1190                 # suelo (vista lateral)
K = 18.0                  # px por metro (vista lateral)
HB = EXP["alto"]


def sx_(xm): return 540 + xm * K


def sy_(zm): return GY - zm * K


PX = sx_(USER[0])                                   # peatón (vista lateral)
WALL_R, WALL_L = sx_(HALF), sx_(-HALF)
ROOF = sy_(HB)
# rebote: imagen del peatón en el muro derecho; rayo a 50° que pasa sobre el edificio izquierdo
IMG_X = 2 * WALL_R - PX
ANG = math.radians(50)
HIT = (WALL_R, GY - (IMG_X - WALL_R) * math.tan(ANG))
SKY_PT = (HIT[0] - (HIT[1] - 575) / math.tan(ANG), 575)
# directo (otro satélite, empinado desde la derecha)
DIR_ANG = math.radians(62)
DIR_SKY = (PX + (GY - 500) / math.tan(DIR_ANG), 500)
# tapado: desde la izquierda, bajo, choca con el edificio izquierdo
BLK_ANG = math.radians(32)
BLK_HIT = (sx_(-16.5), ROOF)
BLK_SKY = (BLK_HIT[0] - (ROOF - 520) / math.tan(BLK_ANG), 520)


def walker(P, x, y, a=1.0, rgb=None, s=1.0, outline=False):
    """Peatón de perfil, simple. (x, y) = pies."""
    if a <= 0: return
    rgb = rgb or L.FG
    st = 5 * s
    if outline:
        P.circle(x, y - 78 * s, 13 * s, rgb, a, stroke=3)
        P.line(x, y - 64 * s, x, y - 28 * s, rgb, a, w=st)
    else:
        P.circle(x, y - 78 * s, 13 * s, rgb, a)
        P.line(x, y - 64 * s, x, y - 28 * s, rgb, a, w=st)
    P.line(x, y - 28 * s, x - 10 * s, y, rgb, a, w=st)
    P.line(x, y - 28 * s, x + 10 * s, y, rgb, a, w=st)
    P.line(x, y - 56 * s, x + 14 * s, y - 40 * s, rgb, a, w=st)
    P.rect(x + 12 * s, y - 50 * s, x + 20 * s, y - 36 * s, rgb, a, radius=2)


def side_world(P, a, bld=1.0):
    if a <= 0: return
    with P.layer(a):
        with P.clip_rect(40, 470, 1040, 1310):
            P.rect(40, GY, 1040, 1310, L.CARD, 1)
            P.line(40, GY, 1040, GY, L.FG, 0.9, w=4, cap="butt")
            if bld > 0:
                h = (GY - ROOF) * out_cubic(clamp(bld))
                for (x0, x1) in ((70, WALL_L), (WALL_R, 1010)):
                    P.rect(x0, GY - h, x1, GY, L.BG, 1)
                    P.rect(x0, GY - h, x1, GY, L.FG, 0.85, stroke=3)
                    for row in range(1, 9):
                        yy = GY - row * 52
                        if yy < GY - h + 20: break
                        for xx in np.arange(x0 + 26, x1 - 30, 48):
                            P.rect(xx, yy - 26, xx + 22, yy - 6, L.LINE, 1, radius=2)


def sky_scene(P, t, a):
    """A cielo abierto: rayos directos y el círculo de ≈ 5 m sobre el suelo."""
    if a <= 0: return
    c = CUE
    with P.layer(a):
        side_world(P, 1, bld=0)
        sats = [(220, 560, -1), (560, 520, 0), (900, 600, 1)]
        for k, (x, y, _) in enumerate(sats):
            d = prog(t, c["c0"] - 0.2 + 0.12 * k, c["c0"] + 0.5 + 0.12 * k)
            satellite(P, x, y, 0.7, d, rot=-15 + 15 * k)
            P.line(x, y + 24, PX, GY - 90, L.FG, 0.6 * d, w=3, frac=d)
        walker(P, PX, GY, 1)
        r = prog(t, c["cinco"] - 0.2, c["cinco"] + 0.4, out_back)
        rx = 5 * K
        if r > 0:
            P.c.drawOval(skia.Rect(PX - rx * r, GY - 14 * r, PX + rx * r, GY + 14 * r), paint(L.RED, 0.9, 4))
            P.pill("≈ 5 m", PX, GY + 62, 36, L.RED, r)


def street_scene(P, t, a):
    """Corte de la calle: edificios, satélite tapado, rebote, y la señal que llega tarde."""
    if a <= 0: return
    c = CUE
    bld = prog(t, c["ci0"] - 0.1, c["tapan"] + 0.4)
    with P.layer(a), P.clip_rect(40, 480, 1040, 1310):
        side_world(P, 1, bld=bld)
        # satélite directo (derecha, alto)
        P.line(DIR_SKY[0], DIR_SKY[1], PX, GY - 90, L.FG, 0.55, w=3)
        satellite(P, DIR_SKY[0], DIR_SKY[1] - 10, 0.6, 1, rot=10)
        # satélite tapado (izquierda, bajo)
        blk = prog(t, c["tapan"] - 0.1, c["tapan"] + 0.5)
        satellite(P, BLK_SKY[0] + 30, BLK_SKY[1] - 10, 0.6, 1, rot=-25)
        if blk > 0:
            P.line(BLK_SKY[0], BLK_SKY[1], BLK_HIT[0], BLK_HIT[1], L.FG, 0.55, w=3, frac=blk)
            if blk > 0.95:
                xx, yy, s_ = BLK_HIT[0], BLK_HIT[1] - 4, 16
                P.line(xx - s_, yy - s_, xx + s_, yy + s_, L.RED, 1, w=5)
                P.line(xx - s_, yy + s_, xx + s_, yy - s_, L.RED, 1, w=5)
        # satélite cuyo camino directo choca, pero su señal rebota en el muro de enfrente
        satellite(P, SKY_PT[0] + 20, SKY_PT[1] - 20, 0.6, 1, rot=-35)
        reb = prog(t, c["rebotada"] - 0.3, c["rebotada"] + 0.9, in_out_cubic)
        path = [SKY_PT, HIT, (PX + 8, GY - 80)]
        # lo que sería el camino directo: atraviesa el edificio (punteado gris)
        dshow = prog(t, c["ta0"] - 0.1, c["ta0"] + 0.4)
        direct_end = (PX + 8, GY - 80)
        dir_start = (direct_end[0] - (GY - 80 - SKY_PT[1]) / math.tan(ANG), SKY_PT[1])
        dashed(P, dir_start[0], dir_start[1], direct_end[0], direct_end[1], L.GRAY, 0.8 * dshow, w=3)
        poly(P, path, L.RED, 0.95, w=5, frac=reb, glow=True)
        if reb > 0.9:
            P.circle(HIT[0], HIT[1], 12 + 6 * math.sin(t * 6), L.RED, 0.6, blur=6)
        # carrera: el pulso directo (imaginario) vs el rebotado
        race = prog(t, c["largo"] - 0.2, c["tarde"] + 0.5)
        if race > 0 and race < 1:
            u = race * 1.35
            if u <= 1:
                x, y = lerp(dir_start[0], direct_end[0], u), lerp(dir_start[1], direct_end[1], u)
                P.circle(x, y, 9, L.GRAY, 0.9)
            L1 = math.hypot(direct_end[0] - dir_start[0], direct_end[1] - dir_start[1])
            L2 = sum(math.hypot(path[i + 1][0] - path[i][0], path[i + 1][1] - path[i][1]) for i in range(2))
            v = race * 1.35 * L1 / L2
            x, y = poly_point(path, min(v, 1))
            P.circle(x, y, 11, L.RED, 1)
            P.circle(x, y, 24, L.RED, 0.3, blur=8)
        late = prog(t, c["tarde"] - 0.1, c["tarde"] + 0.4, out_back)
        if late > 0:
            P.pill("TARDE", PX + 8, GY - 215, 34, L.RED, late * (1 - prog(t, c["lejos"] - 0.4, c["lejos"])))
        walker(P, PX, GY, 1)
        # para el celular: más lejos → el «tú» fantasma se corre hacia la otra vereda
        far = prog(t, c["lejos"] - 0.2, c["lejos"] + 0.8, in_out_cubic)
        if far > 0:
            gx = lerp(PX, sx_(7.5), far)
            walker(P, gx, GY, 0.95, rgb=L.RED, outline=True)
            P.arrow(PX + 30, GY + 40, gx - 10, GY + 40, L.RED, far, w=4, head=18) if gx - PX > 60 else None


# =============================================================== 4 · simulación en el mapa
def refl_lines():
    out = []
    for az in (209, 215, 221):
        a_ = math.radians(az); ux_, uy_ = math.cos(a_), math.sin(a_)
        sx = (HALF - (2 * HALF - USER[0])) / ux_            # desde la imagen del peatón hasta el muro
        hit = (HALF, USER[1] + sx * uy_)
        far = (hit[0] + 40 * ux_, hit[1] + 40 * uy_)
        out.append([(mx(far[0]), my(far[1])), (mx(hit[0]), my(hit[1])), (mx(USER[0]), my(USER[1]))])
    return out


REFL = None


def sim_scene(P, t, a, fix=False):
    if a <= 0: return
    c = CUE
    ux, uy = mx(USER[0]), my(USER[1])
    if not fix:
        lines_u = prog(t, c["simulamos"] - 0.1, c["simulamos"] + 1.6, in_out_cubic)
        extra = prog(t, c["veinte"] - 0.2, c["veinte"] + 0.4, out_back)
        cross = prog(t, c["calle"] - 0.6, c["calle"] + 0.6, in_out_cubic)
        back = 0.0; depth = 0.0; lines_a = 1.0
    else:
        lines_u = 1.0; extra = 0.0; cross = 1.0
        back = prog(t, c["ignoras"] - 0.1, c["vuelve"] + 0.5, in_out_cubic)
        lines_a = 1 - prog(t, c["ignoras"] - 0.1, c["ignoras"] + 0.6)
        depth = prog(t, c["tresd"] - 0.3, c["tresd"] + 0.8, in_out_cubic)
    city_map(P, a, t, depth=depth)
    with P.layer(a), P.clip_rect(40, 480, 1040, 1310):
        for k, pts in enumerate(REFL):
            poly(P, pts, L.RED, 0.9 * lines_a, w=4, frac=clamp(lines_u * 1.3 - 0.15 * k), glow=True)
        if extra > 0:
            P.pill("+20 m", mx(HALF) + 92, REFL[1][1][1] - 4, 34, L.RED, extra * (1 - prog(t, c["calle"] - 0.4, c["calle"])))
        person_dot(P, ux, uy, 1, t)
        # nube de cálculos: abierto (sobre ti) → ciudad (cruza) → corregido (vuelve)
        nub_c = np.array(EXP["ciudad"]["nube"]); nub_f = np.array(EXP["corregido"]["nube"])
        u = cross * (1 - back)
        for j in range(len(nub_c)):
            x0, y0 = nub_f[j]; x1, y1 = nub_c[j]
            xm_, ym_ = lerp(x0, x1, u), lerp(y0, y1, u)
            P.circle(mx(xm_), my(ym_), 4, L.RED, 0.75 * prog(t, c["p0"], c["p0"] + 0.5))
        mx_c = lerp(USER[0], CITY[0], u); my_c = lerp(USER[1], CITY[1], u)
        pin(P, mx(mx_c), my(my_c), prog(t, c["p0"], c["p0"] + 0.5), 1.1)
        if cross > 0.9 and back < 0.1:
            P.arrow(ux + 22, uy + 70, mx(CITY[0]) - 14, my(CITY[1]) + 70, L.FG, 1, w=4, head=18)
            P.pill(f"≈ {EXP['ciudad']['error']:.0f} m", (ux + mx(CITY[0])) / 2, uy + 128, 34, L.FG,
                   prog(t, c["calle"], c["calle"] + 0.4))


def bars_scene(P, t, a):
    """Casos de vereda equivocada: antes vs con mapas 3D (−75 %)."""
    if a <= 0: return
    c = CUE
    with P.layer(a):
        P.rect(120, 560, 960, 1270, L.BG, 0.92, radius=28)
        P.rect(120, 560, 960, 1270, L.LINE, 1, stroke=3, radius=28)
        base = 1180; top = 690
        g1 = prog(t, c["b0"] - 0.1, c["b0"] + 0.5)
        g2 = prog(t, c["setenta"] - 0.2, c["setenta"] + 0.7, out_cubic)
        h1 = (base - top) * g1
        P.rect(250, base - h1, 450, base, L.FG, 1, radius=10)
        h2 = (base - top) * lerp(1.0, 0.25, g2) * g1
        P.rect(630, base - h2, 830, base, L.RED, 1, radius=10)
        if g2 > 0:
            P.rect(630, base - (base - top), 830, base - h2, L.RED, 0.9 * g2, stroke=3, radius=10)
        P.text("SIN 3D", 350, base + 52, 34, L.GRAY, g1, face=C.FONT_BOLD)
        P.text("CON 3D", 730, base + 52, 34, L.RED, g1, face=C.FONT_BOLD)
        P.text("−75 %", 730, top - 30, 76, L.RED, g2, face=C.FONT_BLACK)
        # icono: punto en la vereda equivocada
        pin(P, 350, top - 40, g1, 0.9, rgb=L.FG)


# =============================================================== composición
def setup(tl, data, episode):
    global TL, EP, CHUNKS, CUE, REFL
    TL, EP = tl, episode
    c = {}
    c["enfrente"] = T("hook", "enfrente"); c["edificios"] = T("hook", "edificios")
    c["s0"] = T("satelites"); c["satelites"] = T("satelites", "satélites"); c["hora"] = T("satelites", "hora")
    c["d0"] = T("distancia"); c["tardo"] = T("distancia", "tardó"); c["distancia_w"] = T("distancia", "distancia")
    c["todas"] = T("distancia", "todas")
    c["c0"] = T("cielo"); c["cinco"] = T("cielo", "cinco")
    c["ci0"] = T("ciudad"); c["tapan"] = T("ciudad", "tapan"); c["rebotada"] = T("ciudad", "rebotada")
    c["ta0"] = T("tarde"); c["largo"] = T("tarde", "largo"); c["tarde"] = T("tarde", "tarde")
    c["lejos"] = T("tarde", "lejos")
    c["p0"] = T("prueba"); c["simulamos"] = T("prueba", "simulamos"); c["veinte"] = T("prueba", "veinte")
    c["calle"] = T("prueba", "calle")
    c["a0"] = T("arreglo"); c["ignoras"] = T("arreglo", "ignoras"); c["vuelve"] = T("arreglo", "vuelve")
    c["tresd"] = T("arreglo", "3D"); c["b0"] = T("arreglo", "y", which=0)
    c["setenta"] = T("arreglo", "75"); c["errores"] = T("arreglo", "errores")
    c["k0"] = T("cierre"); c["reboto"] = T("cierre", "rebotó"); c["tarde2"] = T("cierre", "tarde")
    c["end"] = tl.duration
    CUE = c
    REFL = refl_lines()
    CHUNKS = tl.chunks(SUB.measure, max_words=4)


def scene_alpha(t):
    c = CUE
    return {
        "hook": window(t, -1, c["s0"] + 0.2, 0.01, FADE),
        "sats": window(t, c["s0"] - 0.15, c["c0"] + 0.15, FADE, FADE),
        "sky": window(t, c["c0"] - 0.15, c["ci0"] + 0.05, FADE, 0.01),
        "street": window(t, c["ci0"], c["p0"] + 0.15, 0.01, FADE),
        "sim": window(t, c["p0"] - 0.15, c["a0"] + 0.02, FADE, 0.01),
        "fix": window(t, c["a0"], c["k0"] + 0.15, 0.01, FADE),
        "bars": window(t, c["b0"] - 0.2, c["k0"] + 0.15, FADE, FADE),
        "close": window(t, c["k0"] - 0.15, c["end"] + 1, FADE, 0.01),
    }


def compose(P, t):
    al = scene_alpha(t)
    hook_scene(P, t, al["hook"])
    sats_scene(P, t, al["sats"])
    sky_scene(P, t, al["sky"])
    street_scene(P, t, al["street"])
    sim_scene(P, t, al["sim"])
    sim_scene(P, t, al["fix"] * (1 - 0.85 * al["bars"]), fix=True)
    bars_scene(P, t, al["bars"])
    hook_scene(P, t, al["close"], closing=True)


def draw_frame(P, t):
    c = CUE
    glow = 0.5 * pulse(t, c["lejos"] - 0.1, 1.2) + 0.5 * pulse(t, c["calle"] - 0.1, 1.2) \
        + 0.4 * pulse(t, c["setenta"] - 0.1, 1.2)
    L.background(P, t, glow=glow)
    compose(P, t)
    L.vignette(P, 0.5)
    header(P)
    L.sub_band(P)
    SUB.draw(P, CHUNKS, t, **L.SUB_COLORS)


def draw_cover(P, t=0.0):
    L.background(P, 1.0, glow=0.6)
    with P.transform(0, 170, 0.82, cx=540, cy=960):
        city_map(P, 1, 0)
        person_dot(P, mx(USER[0]), my(USER[1]), 1, 0.3)
        car(P, mx(3.2), my(HOOK_PIN[1]) - 20, 1)
        pin(P, mx(HOOK_PIN[0]), my(HOOK_PIN[1]), 1, 1.25)
    P.rect(60, 470, 1020, 830, L.BG, 0.82, radius=24)
    lines = ["¿POR QUÉ EL GPS", "TE PONE EN LA", "VEREDA DE ENFRENTE?"]
    s1 = min(96, min(96 * 880 / P.text_width(l, 96, C.FONT_BLACK) for l in lines))
    for k, l in enumerate(lines):
        P.text(l, 540, 580 + k * (s1 * 1.08), s1, L.RED if k == 2 else L.FG, 1, face=C.FONT_BLACK)
    L.vignette(P, 0.4)
    header(P)


def sfx_cues(tl):
    c = CUE
    return [(c["enfrente"], "pop", 0.35), (c["edificios"], "pop_low", 0.3),
            (c["s0"], "whoosh", 0.3), (c["satelites"], "tick", 0.25), (c["hora"], "tick", 0.3),
            (c["tardo"], "whoosh_down", 0.2), (c["todas"], "ding", 0.3),
            (c["c0"] - 0.1, "whoosh", 0.25), (c["cinco"], "pop", 0.3),
            (c["ci0"], "riser", 0.2), (c["tapan"], "thump", 0.3), (c["rebotada"], "pop", 0.3),
            (c["tarde"], "pop_low", 0.3), (c["lejos"], "ding", 0.35),
            (c["p0"] - 0.1, "whoosh", 0.25), (c["veinte"], "tick", 0.25), (c["calle"], "ding", 0.4),
            (c["vuelve"], "rewind", 0.3), (c["tresd"], "whoosh", 0.25), (c["setenta"], "ding", 0.35),
            (c["k0"], "whoosh", 0.3), (c["tarde2"] + 0.1, "swell", 0.35)]


def music_kw(tl):
    c = CUE
    return {"arp_from": c["p0"], "pulse": (c["a0"], c["k0"]), "quiet": [(c["ta0"], c["lejos"] + 0.3),
                                                                     (c["veinte"], c["calle"])]}
