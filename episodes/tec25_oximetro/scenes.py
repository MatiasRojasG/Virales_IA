"""Escenas — «¿Cómo sabe el oxímetro tu oxígeno sin pincharte?» (stheq.ia, motion graphics).

Hilo visual: un dedo en la pinza y la lectura «98 %» con un «?» → la pinza se abre y el dedo se vuelve
transparente: piel, uña, hueso y arteria → la pinza enciende una luz roja y otra infrarroja (punteada) que bajan
hasta un sensor → dos gotas de sangre (sin y con oxígeno) que se tragan distinto cada luz → la arteria late y la
señal del sensor tiene una parte fija (piel y hueso) y un vaivén (la sangre que llega) → se comparan los dos
vaivenes y sale el porcentaje, con la franja normal 95–100 → frío, uñas pintadas y tono de piel; barras ×3 →
de vuelta al dedo en la pinza, la luz late con el pulso (loop).
"""
from __future__ import annotations
import math
import numpy as np
import skia
from PIL import Image
from reelforge import config as C
from reelforge import subtitles as SUB
from reelforge.draw import paint, color4
from reelforge.ease import clamp, lerp, prog, window, pulse, out_cubic, out_back, in_out_cubic, smooth
from reelforge import marca as L

TL = None; EP = {}; CUE = {}; CHUNKS = []
_IMG = {}
FADE = 0.35
DARK_BLOOD = (0.36, 0.06, 0.09)
PERIOD = 0.85  # latido ≈ 70 por minuto


def T(beat, word=None, which=0, end=False):
    return TL.t(beat, word, which, end)


def g(v):
    return (v, v, v)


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


def heart(t):
    """Forma de un latido (0–1), periódica: subida rápida y un rebote menor."""
    x = (t % PERIOD) / PERIOD
    return math.exp(-((x - 0.14) / 0.07) ** 2) + 0.35 * math.exp(-((x - 0.42) / 0.08) ** 2)


def heart_icon(P, x, y, s, rgb, a):
    if a <= 0: return
    p = skia.Path()
    p.moveTo(x, y + s * 0.9)
    p.cubicTo(x - s * 1.6, y - s * 0.1, x - s * 0.7, y - s * 1.2, x, y - s * 0.35)
    p.cubicTo(x + s * 0.7, y - s * 1.2, x + s * 1.6, y - s * 0.1, x, y + s * 0.9)
    P.c.drawPath(p, paint(rgb, a))


# =============================================================== el dedo (vista lateral, coordenadas locales)
# La punta está en x = 0; el dedo se extiende hacia la izquierda. Medio grosor 170.
BEAM_R, BEAM_IR = -290, -210   # x local de los dos haces
LED_Y, DET_Y = -262, 262


def finger(P, xray=0.0, artery=0.0, skin=L.SKIN, nail_rgb=None, a=1.0):
    """Dedo de lado. xray: transparencia (0 = piel opaca, 1 = se ven hueso y arteria). artery: llenado del latido."""
    if a <= 0: return
    with P.layer(a):
        P.rect(-1400, -170, 0, 170, skin, 1 - 0.55 * xray, radius=170)
        if xray > 0:
            P.rect(-1400, -170, 0, 170, L.FG, 0.85 * xray, stroke=4, radius=170)
            # tejido
            P.rect(-1400, -150, -20, 150, (0.86, 0.62, 0.52), 0.18 * xray, radius=150)
            # hueso (falange)
            P.rect(-1300, -72, -240, 58, g(0.9), 0.9 * xray, radius=56)
            P.rect(-1300, -72, -240, 58, g(0.6), 0.9 * xray, stroke=4, radius=56)
            # vena (oscura) y arteria (roja, late)
            P.line(-1400, -112, -160, -112, DARK_BLOOD, 0.95 * xray, w=22)
            wa = 22 + 16 * artery
            P.line(-1400, 112, -140, 112, L.RED, xray, w=wa)
        # uña
        nc = nail_rgb if nail_rgb is not None else (0.94, 0.86, 0.82)
        P.rect(-430, -186, -40, -150, nc, 0.95, radius=18)
        P.rect(-430, -186, -40, -150, g(0.5), 0.35, stroke=3, radius=18)


def jaws(P, open_=0.0, a=1.0, led=0.0, reading=None, ra=1.0, beat=0.0):
    """Pinza del oxímetro. open_: se separa y sale (0–1). reading: número en la pantalla."""
    if a <= 0: return
    dy = 240 * open_
    with P.layer(a * (1 - open_)):
        # mandíbula superior con pantalla
        P.rect(-620, -330 - dy, 90, -168 - dy, L.CARD, 1, radius=46)
        P.rect(-620, -330 - dy, 90, -168 - dy, L.FG, 0.9, stroke=5, radius=46)
        P.rect(-540, -312 - dy, -40, -196 - dy, L.BG, 1, radius=18)
        if reading is not None:
            P.text(reading, -210, -224 - dy, 84, L.FG, ra, face=C.FONT_BLACK, align="right")
            P.text("%", -190, -224 - dy, 40, L.GRAY, ra, face=C.FONT_BOLD, align="left")
            heart_icon(P, -470, -262 - dy, 22 * (1 + 0.25 * beat), L.RED, ra)
        # mandíbula inferior
        P.rect(-620, 168 + dy, 90, 300 + dy, L.CARD, 1, radius=46)
        P.rect(-620, 168 + dy, 90, 300 + dy, L.FG, 0.9, stroke=5, radius=46)
        if led > 0:
            P.circle(BEAM_R, -176 - dy, 16, L.RED, led, blur=0)
            P.circle(BEAM_R, -176 - dy, 40, L.RED, 0.4 * led, blur=12)


def beam(P, x, y0, y1, kind, a, frac=1.0, out=1.0, wdt=56, t=0.0):
    """Haz vertical: kind 'r' (rojo, sólido) o 'ir' (infrarrojo, punteado blanco). out: intensidad al salir."""
    if a <= 0 or frac <= 0: return
    ye = lerp(y0, y1, frac)
    n = 24
    for k in range(n):
        u0, u1 = k / n, (k + 1) / n
        ya, yb = lerp(y0, y1, u0), lerp(y0, y1, u1)
        if ya >= ye: break
        yb = min(yb, ye)
        inten = lerp(1.0, out, u0)
        if kind == "r":
            P.rect(x - wdt / 2, ya, x + wdt / 2, yb + 1, L.RED, 0.55 * a * inten)
        else:
            # rayas que bajan (la luz que no vemos)
            ph = (t * 2.2 + k * 0.5) % 1.0
            if ph < 0.55:
                P.rect(x - wdt / 2, ya, x + wdt / 2, yb + 1, L.FG, 0.34 * a * inten)
    if kind == "r":
        P.line(x, y0, x, ye, L.RED, a * 0.6, w=4)
    else:
        P.line(x, y0, x, ye, L.FG, a * 0.45, w=3)


def place(P, cx, cy, s):
    P.c.save(); P.c.translate(cx, cy); P.c.scale(s, s)


def unplace(P):
    P.c.restore()


def readout(P, t, a, val="98", y=600):
    """Lectura grande con el corazón que late."""
    if a <= 0: return
    P.text(val, 540, y, 150, L.FG, a, face=C.FONT_BLACK, align="center")
    P.text("% de oxígeno", 540, y + 60, 34, L.GRAY, a, face=C.FONT_SEMI)
    heart_icon(P, 540 - 175, y - 60, 26 * (1 + 0.25 * heart(t)), L.RED, a)


# =============================================================== 1 · hook
HOOK = (760, 960, 0.78)


def hook_composition(P, t, a, reading_a=1.0, val="98"):
    if a <= 0: return
    with P.layer(a):
        place(P, *HOOK)
        finger(P)
        jaws(P, 0, 1, led=1.0, reading=val, ra=reading_a, beat=heart(t))
        unplace(P)


def hook_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        # la lectura cuenta hasta 98 cuando la voz dice «oxígeno»
        u = prog(t, c["oxigeno"] - 0.3, c["oxigeno"] + 0.9, out_cubic)
        val = "--" if u <= 0 else str(int(round(lerp(80, 98, u))))
        hook_composition(P, t, 1, val=val)
        ra = prog(t, c["oxigeno"] - 0.3, c["oxigeno"] + 0.3)
        readout(P, t, ra, val=val if u > 0 else "", y=590)
        # sin agujas: una jeringa tachada
        syringe(P, prog(t, c["gota"] - 0.25, c["gota"] + 0.2))
        qbadge(P, 900, 1210, prog(t, c["como0"] - 0.15, c["como0"] + 0.35), 46)


def syringe(P, sa):
        if sa > 0:
            x, y = 230, 1210
            P.rect(x - 90, y - 22, x + 50, y + 22, L.FG, sa, stroke=5, radius=8)
            P.line(x + 50, y, x + 120, y, L.FG, sa, w=5)
            P.line(x - 90, y, x - 130, y, L.FG, sa, w=8)
            P.circle(x + 140, y + 18, 10, L.RED, sa)
            P.line(x - 150, y + 60, x + 160, y - 60, L.RED, sa, w=9)


# =============================================================== 2 · bajo la piel (rayos X del dedo)
ZOOM = (830, 900, 1.0)


def finger_view(P, t, z, xray, artery=0.0, open_=1.0, led=0.0):
    """Interpola de la vista del hook a la vista ampliada (z: 0 → 1)."""
    cx = lerp(HOOK[0], ZOOM[0], z); cy = lerp(HOOK[1], ZOOM[1], z); s = lerp(HOOK[2], ZOOM[2], z)
    place(P, cx, cy, s)
    finger(P, xray=xray, artery=artery)
    if open_ < 1:
        jaws(P, open_, 1, led=led, reading="98", ra=1, beat=heart(t))
    unplace(P)
    return cx, cy, s


def L2S(x, y, view=ZOOM):
    return view[0] + view[2] * x, view[1] + view[2] * y


def skin_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        op = prog(t, c["p0"] - 0.1, c["p0"] + 0.7, in_out_cubic)
        z = prog(t, c["p0"], c["p0"] + 0.9, in_out_cubic)
        xr = prog(t, c["sangre"] - 0.2, c["sangre"] + 0.6)
        finger_view(P, t, z, xr, artery=0.3, open_=op)
        readout(P, t, 1 - op, val="98", y=590)
        qbadge(P, 900, 1210, 1 - prog(t, c["p0"], c["p0"] + 0.3), 46)
        syringe(P, 1 - prog(t, c["p0"], c["p0"] + 0.3))
        # etiquetas en el orden de la voz
        la = lambda w: prog(t, c[w] - 0.15, c[w] + 0.25)
        P.pill("piel", 200, 680, 30, L.FG, la("piel"))
        P.pill("uña", *L2S(-235, -240), 30, L.FG, la("una"))
        P.pill("hueso", *L2S(-760, -8), 30, L.BG, 0) if False else None
        if la("hueso") > 0:
            P.text("hueso", *L2S(-700, 10), 40, L.BG, la("hueso"), face=C.FONT_BLACK)
        P.pill("sangre", 330, 1150, 30, L.RED, xr)
        # «no se ve»: ojo tachado
        ea = prog(t, c["afuera"] - 0.1, c["afuera"] + 0.3) * (1 - prog(t, c["p_end"] - 0.3, c["p_end"]))
        if ea > 0:
            ex, ey = 880, 640
            P.circle(ex, ey, 22, L.FG, ea)
            P.c.drawOval(skia.Rect(ex - 70, ey - 36, ex + 70, ey + 36), paint(L.FG, ea, 6))
            P.line(ex - 70, ey + 50, ex + 70, ey - 50, L.RED, ea, w=8)


# =============================================================== 3 · la luz atraviesa el dedo
def light_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        finger_view(P, t, 1, 1, artery=0.3)
        lx_r, ly0 = L2S(BEAM_R, LED_Y); lx_ir, _ = L2S(BEAM_IR, LED_Y); _, ly1 = L2S(0, DET_Y)
        # emisor arriba y sensor abajo
        ea = prog(t, c["l0"] - 0.1, c["l0"] + 0.4)
        P.rect(lx_r - 80, ly0 - 70, lx_ir + 80, ly0 - 10, L.CARD, ea, radius=16)
        P.rect(lx_r - 80, ly0 - 70, lx_ir + 80, ly0 - 10, L.FG, ea, stroke=4, radius=16)
        ra = prog(t, c["roja"] - 0.1, c["roja"] + 0.2)
        ia = prog(t, c["infrarroja"] - 0.1, c["infrarroja"] + 0.2)
        P.circle(lx_r, ly0 - 10, 14, L.RED, ra); P.circle(lx_r, ly0 - 10, 34, L.RED, 0.4 * ra, blur=10)
        P.circle(lx_ir, ly0 - 10, 14, L.FG, 0.5 * ia, stroke=4)
        fr = prog(t, c["roja"], c["roja"] + 0.8, in_out_cubic)
        fi = prog(t, c["infrarroja"], c["infrarroja"] + 0.8, in_out_cubic)
        beam(P, lx_r, ly0, ly1, "r", ra, fr, out=0.45, t=t)
        beam(P, lx_ir, ly0, ly1, "ir", ia, fi, out=0.55, t=t)
        P.text("roja", lx_r - 60, ly0 - 30, 30, L.RED, ra, face=C.FONT_BOLD, align="right")
        P.text("infrarroja", lx_ir + 60, ly0 - 30, 30, L.FG, ia, face=C.FONT_BOLD, align="left")
        # sensor y medidores
        sa = prog(t, c["sensor"] - 0.15, c["sensor"] + 0.3)
        P.rect(lx_r - 80, ly1 + 10, lx_ir + 80, ly1 + 70, L.CARD, sa, radius=16)
        P.rect(lx_r - 80, ly1 + 10, lx_ir + 80, ly1 + 70, L.FG, sa, stroke=4, radius=16)
        P.text("sensor", (lx_r + lx_ir) / 2, ly1 + 52, 30, L.FG, sa, face=C.FONT_BOLD)
        ma = prog(t, c["cruza"] - 0.1, c["cruza"] + 0.4)
        mx0 = lx_ir + 130
        for k, (rgb, v) in enumerate(((L.RED, 0.45), (L.FG, 0.55))):
            y = ly1 + 10 + k * 40
            P.rect(mx0, y, mx0 + 300, y + 22, L.DIM, ma * 0.6, radius=11)
            P.rect(mx0, y, mx0 + 300 * v * ma, y + 22, rgb, ma, radius=11)


# =============================================================== 4 · cada sangre se traga una luz distinta
DROPS = ((290, "sin oxígeno", DARK_BLOOD, 0.2, 0.7), (790, "con oxígeno", L.RED, 0.75, 0.3))


def drop(P, x, y, r, rgb, a):
    p = skia.Path()
    p.moveTo(x, y - r * 1.75)
    p.cubicTo(x + r * 0.35, y - r * 1.1, x + r, y - r * 0.55, x + r, y)
    p.arcTo(skia.Rect(x - r, y - r, x + r, y + r), 0, 180, False)
    p.cubicTo(x - r, y - r * 0.55, x - r * 0.35, y - r * 1.1, x, y - r * 1.75)
    P.c.drawPath(p, paint(rgb, a))
    P.c.drawPath(p, paint(L.FG, 0.6 * a, 4))


def color_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        for k, (x, lab, rgb, out_r, out_ir) in enumerate(DROPS):
            key = "sin" if k == 0 else "con"
            da = prog(t, c[key] - 0.2, c[key] + 0.3)
            if da <= 0: continue
            with P.layer(da):
                P.text(lab, x, 560, 38, L.FG, 1, face=C.FONT_BOLD)
                y0, y1 = 610, 1180
                # los dos haces cruzan la gota; la luz que sale depende de la sangre
                hit = c["roja"] if k == 0 else c["infrarroja"]
                dim = prog(t, hit - 0.1, hit + 0.6)
                o_r = lerp(0.7, out_r, dim) if k == 0 else 0.7
                o_ir = lerp(0.7, out_ir, dim) if k == 1 else 0.7
                bx_r, bx_ir = x - 50, x + 50
                fl = prog(t, c[key], c[key] + 0.7, in_out_cubic)
                # mitad de arriba: intensidad completa; mitad de abajo: lo que sale
                beam(P, bx_r, y0, 860, "r", 1, fl, out=1.0, wdt=44, t=t)
                beam(P, bx_ir, y0, 860, "ir", 1, fl, out=1.0, wdt=44, t=t)
                drop(P, x, 900, 120, rgb, 1)
                fl2 = prog(t, c[key] + 0.4, c[key] + 1.0, in_out_cubic)
                beam(P, bx_r, 1000, y1, "r", o_r, fl2, out=1.0, wdt=44, t=t)
                beam(P, bx_ir, 1000, y1, "ir", o_ir, fl2, out=1.0, wdt=44, t=t)
                # medidores de lo que sale
                for j, (rgb2, v, bx) in enumerate(((L.RED, o_r, bx_r), (L.FG, o_ir, bx_ir))):
                    P.rect(bx - 20, 1290 - 110, bx + 20, 1290, L.DIM, fl2 * 0.5, radius=8)
                    P.rect(bx - 20, 1290 - 110 * v * fl2, bx + 20, 1290, rgb2, fl2, radius=8)
                if dim > 0:
                    lbl = "se traga la roja" if k == 0 else "se traga la infrarroja"
                    P.pill(lbl, x, 1080, 26, L.RED if k == 0 else L.FG, dim)


# =============================================================== 5 · el pulso separa la sangre
PV = (830, 720, 0.62)  # vista del dedo, más pequeña y arriba


def signal(t_, k_ac):
    return 0.78 - k_ac * heart(t_)


def pulse_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        z = prog(t, c["u0"] - 0.1, c["u0"] + 0.8, in_out_cubic)
        cx = lerp(ZOOM[0], PV[0], z); cy = lerp(ZOOM[1], PV[1], z); s = lerp(ZOOM[2], PV[2], z)
        beat_on = prog(t, c["pulso"] - 0.1, c["pulso"] + 0.4)
        art = heart(t) * beat_on
        place(P, cx, cy, s)
        finger(P, xray=1, artery=0.3 + 0.7 * art)
        bx_r, ly0, ly1 = BEAM_R, LED_Y, DET_Y
        beam(P, bx_r, ly0, ly1, "r", 1, 1, out=0.45 - 0.12 * art, wdt=56, t=t)
        P.rect(bx_r - 80, ly1 + 10, BEAM_IR + 80, ly1 + 70, L.CARD, 1, radius=16)
        P.rect(bx_r - 80, ly1 + 10, BEAM_IR + 80, ly1 + 70, L.FG, 1, stroke=4, radius=16)
        unplace(P)
        # gráfico de la luz que llega al sensor
        ga = prog(t, c["piel2"] - 0.1, c["piel2"] + 0.4)
        if ga <= 0: return
        gx0, gx1, gy0, gy1 = 110, 970, 1000, 1290
        P.line(gx0, gy1, gx1, gy1, L.GRAY, ga, w=3)
        P.text("luz que llega al sensor", gx0, gy0 - 22, 28, L.GRAY, ga, face=C.FONT_SEMI, align="left")
        kac = 0.16 * beat_on
        n = 140; span = 3.4
        pts = []
        for i in range(n + 1):
            u = i / n
            tt = t - span * (1 - u)
            v = signal(tt, kac)
            pts.append((lerp(gx0, gx1, u * ga), lerp(gy1, gy0, v)))
        # parte fija (piel y hueso), en gris
        fixed_y = lerp(gy1, gy0, 0.78 - 0.16 * 1.35)
        P.rect(gx0, fixed_y, lerp(gx0, gx1, ga), gy1, L.DIM, 0.8 * ga)
        P.text("piel y hueso: siempre igual", (gx0 + gx1) / 2, (fixed_y + gy1) / 2 + 12, 30, L.FG, ga,
               face=C.FONT_BOLD)
        path = skia.Path(); path.moveTo(*pts[0])
        for p_ in pts[1:]: path.lineTo(*p_)
        va = prog(t, c["vaiven"] - 0.15, c["vaiven"] + 0.3)
        P.c.drawPath(path, paint(L.RED if va > 0.5 else L.FG, ga, 6))
        if va > 0:
            top = lerp(gy1, gy0, 0.78); bot = lerp(gy1, gy0, 0.78 - 0.16 * 1.0)
            P.line(gx1 + 30, top, gx1 + 30, bot, L.RED, va, w=6)
            P.pill("vaivén = sangre", 830, gy0 - 30, 28, L.RED, va)


# =============================================================== 6 · comparar las dos luces → porcentaje
def wave(P, x0, x1, ymid, amp, rgb, t, a, dashed=False, w=6):
    if a <= 0: return
    n = 90; path = skia.Path()
    for i in range(n + 1):
        u = i / n
        y = ymid - amp * (heart(t - 2.6 * (1 - u)) - 0.3)
        (path.moveTo if i == 0 else path.lineTo)(lerp(x0, x1, u), y)
    pt = paint(rgb, a, w)
    if dashed:
        pt.setPathEffect(skia.DashPathEffect.Make([18, 12], 0))
    P.c.drawPath(path, pt)


def calc_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        wa = prog(t, c["c0"] - 0.1, c["c0"] + 0.5)
        wave(P, 120, 700, 620, 70, L.RED, t, wa)
        wave(P, 120, 700, 790, 45, L.FG, t, wa, dashed=True)
        P.text("roja", 730, 632, 32, L.RED, wa, face=C.FONT_BOLD, align="left")
        P.text("infrarroja", 730, 802, 32, L.FG, wa, face=C.FONT_BOLD, align="left")
        # comparación: dos barras de amplitud
        ca = prog(t, c["dos"] - 0.1, c["dos"] + 0.4)
        if ca > 0:
            P.line(980, 560, 980, 680, L.RED, ca, w=10)
            P.line(1030, 755, 1030, 825, L.FG, ca, w=10)
        # porcentaje
        pa = prog(t, c["calcula"] - 0.1, c["calcula"] + 0.5)
        u = prog(t, c["calcula"], c["calcula"] + 1.0)
        if pa > 0:
            P.arrow(540, 860, 540, 920, L.GRAY, pa, w=5, head=18)
            P.text(str(int(round(lerp(80, 98, u)))), 540, 1065, 150, L.FG, pa, face=C.FONT_BLACK)
            P.text("% de la sangre con oxígeno", 540, 1115, 32, L.GRAY, pa, face=C.FONT_SEMI)
        # escala 80–100 con la franja normal
        sa = prog(t, c["sana"] - 0.1, c["sana"] + 0.4)
        if sa > 0:
            x0, x1, y = 140, 940, 1230
            xv = lambda v: lerp(x0, x1, (v - 80) / 20)
            P.line(x0, y, x1, y, L.DIM, sa, w=16)
            ba = prog(t, c["n95"] - 0.1, c["n100"] + 0.3)
            P.line(xv(95), y, lerp(xv(95), xv(100), ba), y, L.RED, sa, w=16)
            for v in (80, 90, 95, 100):
                P.text(str(v), xv(v), y + 52, 28, L.RED if v >= 95 and ba > 0 else L.GRAY, sa, face=C.FONT_BOLD)
            P.circle(xv(98), y, 16, L.FG, sa * pa)


# =============================================================== 7 · los límites
def snowflake(P, x, y, r, a):
    for k in range(3):
        ang = k * math.pi / 3
        dx, dy = r * math.cos(ang), r * math.sin(ang)
        P.line(x - dx, y - dy, x + dx, y + dy, L.FG, a, w=8)
        for sgn in (1, -1):
            bx, by = x + sgn * dx * 0.6, y + sgn * dy * 0.6
            for d in (0.5, -0.5):
                P.line(bx, by, bx + sgn * r * 0.3 * math.cos(ang + d * 1.6), by + sgn * r * 0.3 * math.sin(ang + d * 1.6),
                       L.FG, a, w=6)


def mini_finger(P, x, y, s, skin, a, nail=None, wclip=300):
    """Punta del dedo con la punta en (x, y), recortada a `wclip` px hacia la izquierda."""
    if a <= 0: return
    with P.clip_rect(x - wclip, y - 200 * s - 10, x + 10, y + 200 * s + 10):
        place(P, x, y, s)
        finger(P, 0, 0, skin=skin, nail_rgb=nail, a=a)
        unplace(P)


def limit_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        ph2 = prog(t, c["estudio"] - 0.2, c["estudio"] + 0.3)
        ph1 = 1 - ph2
        if ph1 > 0:
            with P.layer(ph1):
                fa = prog(t, c["frio"] - 0.15, c["frio"] + 0.3)
                snowflake(P, 180, 800, 90 * out_back(fa) if fa > 0 else 0, fa)
                P.text("frío", 180, 960, 34, L.FG, fa, face=C.FONT_BOLD)
                na = prog(t, c["unas"] - 0.15, c["unas"] + 0.3)
                mini_finger(P, 690, 800, 0.42, L.SKIN, na, nail=L.RED)
                P.text("uñas pintadas", 540, 960, 34, L.FG, na, face=C.FONT_BOLD)
                ka = prog(t, c["oscura"] - 0.15, c["oscura"] + 0.3)
                mini_finger(P, 1050, 800, 0.42, L.BROWN, ka)
                P.text("tono de piel", 900, 960, 34, L.FG, ka, face=C.FONT_BOLD)
                # la lectura se confunde
                qa = prog(t, c["confundirlo"] - 0.15, c["confundirlo"] + 0.3)
                if qa > 0:
                    v = "9" + str(int(t * 7) % 10) if t < c["confundirlo"] + 0.9 else "9?"
                    P.text(v, 540, 1200, 120, L.RED, qa, face=C.FONT_BLACK)
        if ph2 > 0:
            with P.layer(ph2):
                P.text("oxígeno bajo que el oxímetro no vio", 540, 600, 34, L.GRAY, 1, face=C.FONT_SEMI)
                base, unit = 1180, 140
                gb = prog(t, c["negros"] - 0.2, c["negros"] + 0.4)
                g3 = prog(t, c["tres"] - 0.3, c["tres"] + 0.6, in_out_cubic)
                for k, (x, skin, units, gg) in enumerate(((330, L.SKIN, 1, gb), (750, L.BROWN, 3, g3))):
                    h = unit * (1 if k == 0 else lerp(1, units, gg))
                    P.rect(x - 90, base - h * gb, x + 90, base, L.RED if k == 1 else L.GRAY, gb, radius=12)
                    mini_finger(P, x + 110, base + 80, 0.32, skin, gb, wclip=220)
                P.line(150, base, 950, base, L.GRAY, gb, w=3)
                xa = prog(t, c["tres"] - 0.05, c["tres"] + 0.3)
                P.text("×3", 750, base - unit * 3 - 30, 110, L.RED, xa, face=C.FONT_BLACK)


# =============================================================== 8 · cierre (vuelve al hook)
def close_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        xr = prog(t, c["late"] - 0.4, c["late"] + 0.2) * (1 - prog(t, c["end"] - 1.0, c["end"] - 0.3))
        place(P, *HOOK)
        finger(P, xray=0.6 * xr, artery=heart(t))
        if xr > 0:
            beam(P, BEAM_R, LED_Y + 90, DET_Y - 90, "r", xr, 1, out=0.4 - 0.15 * heart(t), wdt=56, t=t)
        jaws(P, 0, 1, led=1.0, reading="98", ra=1, beat=heart(t))
        unplace(P)
        readout(P, t, 1, val="98", y=590)
        qa = prog(t, c["k0"] - 0.1, c["k0"] + 0.3) * (1 - prog(t, c["late"] - 0.3, c["late"]))
        qbadge(P, 900, 1210, clamp(qa), 46)
        # al final, de vuelta exacta al cuadro 0: la lectura vuelve a «--» y la pantalla grande se apaga
        fin = prog(t, c["end"] - 0.5, c["end"] - 0.05)
        if fin > 0:
            P.rect(250, 440, 830, 670, L.BG, fin)


# =============================================================== setup
def setup(tl, data, episode):
    global TL, EP, CHUNKS, CUE
    TL, EP = tl, episode
    c = {}
    c["oxigeno"] = T("hook", "oxígeno"); c["gota"] = T("hook", "gota"); c["como0"] = T("hook", "Cómo")
    c["p0"] = T("piel"); c["sangre"] = T("piel", "sangre"); c["piel"] = T("piel", "piel")
    c["una"] = T("piel", "uña"); c["hueso"] = T("piel", "hueso"); c["afuera"] = T("piel", "afuera")
    c["p_end"] = T("luz")
    c["l0"] = T("luz"); c["roja"] = T("luz", "roja"); c["infrarroja"] = T("luz", "infrarroja")
    c["sensor"] = T("luz", "sensor"); c["cruza"] = T("luz", "cruza")
    c["o0"] = T("color"); c["sin"] = T("color", "sin"); c["con"] = T("color", "con")
    c["roja"] = c["roja"]; c["c_roja"] = T("color", "roja"); c["c_ir"] = T("color", "infrarroja")
    c["u0"] = T("pulso"); c["piel2"] = T("pulso", "piel"); c["pulso"] = T("pulso", "pulso")
    c["latido"] = T("pulso", "latido"); c["vaiven"] = T("pulso", "vaivén")
    c["c0"] = T("calculo"); c["dos"] = T("calculo", "dos"); c["calcula"] = T("calculo", "calcula")
    c["sana"] = T("calculo", "sana"); c["n95"] = T("calculo", "95"); c["n100"] = T("calculo", "100")
    c["l_0"] = T("limite"); c["frio"] = T("limite", "frío"); c["unas"] = T("limite", "uñas")
    c["oscura"] = T("limite", "oscura"); c["confundirlo"] = T("limite", "confundirlo")
    c["estudio"] = T("limite", "estudio"); c["negros"] = T("limite", "negros"); c["tres"] = T("limite", "tres")
    c["k0"] = T("cierre"); c["late"] = T("cierre", "late")
    c["end"] = tl.duration
    CUE = c
    CHUNKS = tl.chunks(SUB.measure, max_words=4)


def color_cues():
    """En la escena de color, «roja» e «infrarroja» son las del beat color."""
    return CUE["c_roja"], CUE["c_ir"]


def scene_alpha(t):
    c = CUE
    return {
        "hook": window(t, -1, c["p0"] + 0.02, 0.01, 0.01),
        "skin": window(t, c["p0"], c["l0"] + 0.15, 0.01, FADE),
        "light": window(t, c["l0"] - 0.15, c["o0"] + 0.15, FADE, FADE),
        "color": window(t, c["o0"] - 0.15, c["u0"] + 0.15, FADE, FADE),
        "pulse": window(t, c["u0"] - 0.15, c["c0"] + 0.15, FADE, FADE),
        "calc": window(t, c["c0"] - 0.15, c["l_0"] + 0.15, FADE, FADE),
        "limit": window(t, c["l_0"] - 0.15, c["k0"] + 0.15, FADE, FADE),
        "close": window(t, c["k0"] - 0.15, c["end"] + 1, FADE, 0.01),
    }


def compose(P, t):
    al = scene_alpha(t)
    hook_scene(P, t, al["hook"])
    skin_scene(P, t, al["skin"])
    light_scene(P, t, al["light"])
    # en color_scene, «roja»/«infrarroja» son las palabras del beat color
    saved = (CUE["roja"], CUE["infrarroja"])
    CUE["roja"], CUE["infrarroja"] = color_cues()
    color_scene(P, t, al["color"])
    CUE["roja"], CUE["infrarroja"] = saved
    pulse_scene(P, t, al["pulse"])
    calc_scene(P, t, al["calc"])
    limit_scene(P, t, al["limit"])
    close_scene(P, t, al["close"])


def draw_frame(P, t):
    c = CUE
    glow = 0.5 * pulse(t, c["l0"] - 0.1, 1.2) + 0.5 * pulse(t, c["pulso"] - 0.1, 1.2) \
        + 0.5 * pulse(t, c["late"] - 0.1, 1.2)
    L.background(P, t, glow=glow)
    compose(P, t)
    L.vignette(P, 0.5)
    header(P)
    L.sub_band(P)
    SUB.draw(P, CHUNKS, t, **L.SUB_COLORS)


def draw_cover(P, t=0.0):
    L.background(P, 1.0, glow=0.6)
    with P.transform(0, 230, 0.9, cx=540, cy=960):
        place(P, *HOOK)
        finger(P)
        jaws(P, 0, 1, led=1.0, reading="98", ra=1, beat=1.0)
        unplace(P)
    lines = ["¿CÓMO SABE", "TU OXÍGENO", "SIN PINCHARTE?"]
    s1 = min(110, min(110 * 900 / P.text_width(l, 110, C.FONT_BLACK) for l in lines))
    for k, l in enumerate(lines):
        P.text(l, 540, 520 + k * 118, s1, L.RED if k == 1 else L.FG, 1, face=C.FONT_BLACK)
    L.vignette(P, 0.4)
    header(P)


def sfx_cues(tl):
    c = CUE
    return [(c["oxigeno"], "pop_low", 0.3), (c["como0"], "pop", 0.3),
            (c["p0"], "whoosh", 0.25), (c["sangre"], "swell", 0.3),
            (c["l0"], "ding", 0.3), (c["roja"], "tick", 0.25), (c["sensor"], "pop", 0.25),
            (c["o0"], "whoosh_down", 0.25), (c["c_roja"], "tick", 0.25), (c["c_ir"], "tick", 0.25),
            (c["u0"], "whoosh", 0.25), (c["pulso"], "thump", 0.35), (c["vaiven"], "ding", 0.35),
            (c["c0"], "whoosh_down", 0.25), (c["calcula"], "riser", 0.25), (c["n95"], "pop", 0.3),
            (c["l_0"], "whoosh", 0.25), (c["confundirlo"], "thump", 0.3), (c["tres"], "thump", 0.35),
            (c["k0"], "whoosh_down", 0.3), (c["late"], "swell", 0.4)]


def music_kw(tl):
    c = CUE
    return {"arp_from": c["l0"], "pulse": (c["u0"], c["c0"]), "quiet": [(c["l_0"] + 0.3, c["tres"])]}
