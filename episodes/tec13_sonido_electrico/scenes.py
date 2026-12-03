"""Escenas — «¿Por qué los autos eléctricos hacen un sonido falso?» (stheq.ia, motion graphics).

Hilo visual: una calle con un paso de cebra y una persona mirando el celular. Cuadro 0: un auto eléctrico entra
con ondas suaves que salen de su frente («zumbido») y un «?» → rayos X: el motor está quieto, tachado → aparece un
parlante rojo en el frente: «sonido falso» → comparación: auto a bencina con ondas de ruido ásperas y medidor alto;
eléctrico sin ondas y medidor plano → la calle otra vez: el eléctrico se acerca en silencio a la persona (alerta
roja) → barras del estudio: a baja velocidad, los híbridos chocaban más con peatones → primer plano del auto: el
parlante del frente se enciende y suena «a propósito» → «AVAS» y «2021» → velocímetro: zona hasta 20 km/h (Europa)
y 30 km/h (EE. UU.); sobre eso el parlante se calla y aparecen el ruido de las ruedas y el viento → el tono sube
con la velocidad (ondas más juntas y una onda más apretada en el recuadro) → cierre: el auto vuelve a acercarse,
ahora con su zumbido; la persona levanta la vista a tiempo (✓) y el último cuadro empalma con el primero.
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
TL = None; EP = {}; CHUNKS = []; CUE = {}
_IMG = {}
K = {}
ACC = {}
DT = 1 / 120

G = 1150                 # suelo de la calle
PX = 770                 # persona en el paso de cebra
FADE = 0.35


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


# =============================================================== piezas
def car(P, x, gy, s=1.0, a=1.0, kind="ev", spin=0.0, spk=0.0, spk_hl=0.0, xray=0.0, motor_x=0.0):
    """Auto de perfil mirando a la derecha; (x, gy) = centro sobre el suelo."""
    if a <= 0: return
    with P.layer(a), P.transform(x, gy, s, cx=0, cy=0):
        body = skia.Path()
        body.moveTo(-192, -30); body.lineTo(-196, -70); body.quadTo(-192, -94, -160, -98)
        body.lineTo(-112, -102); body.lineTo(-72, -152); body.lineTo(58, -154); body.lineTo(118, -106)
        body.lineTo(168, -98); body.quadTo(198, -92, 200, -62); body.lineTo(198, -30); body.close()
        P.c.drawPath(body, paint(L.CARD, 1)); P.c.drawPath(body, paint(L.FG, 1, 4))
        for pts in (((-64, -142), (-8, -143), (-8, -108), (-100, -106)), ((4, -143), (54, -145), (102, -108), (4, -108))):
            wp = skia.Path(); wp.moveTo(*pts[0])
            for q in pts[1:]: wp.lineTo(*q)
            wp.close()
            P.c.drawPath(wp, paint(L.BG, 1)); P.c.drawPath(wp, paint(L.GRAY, 1, 3))
        P.line(-2, -104, -2, -34, L.DIM, 1, w=3)
        P.rect(178, -80, 196, -66, L.FG, 1, radius=3)          # foco delantero
        P.rect(-196, -82, -186, -66, L.RED, 0.9, radius=2)     # foco trasero
        if kind == "gas":
            P.rect(-214, -40, -190, -30, L.GRAY, 1, radius=3)  # tubo de escape
        else:                                                   # rayo en la puerta
            bp = skia.Path(); bp.moveTo(-40, -96); bp.lineTo(-54, -70); bp.lineTo(-42, -70); bp.lineTo(-52, -46)
            bp.lineTo(-28, -76); bp.lineTo(-40, -76); bp.lineTo(-30, -96); bp.close()
            P.c.drawPath(bp, paint(L.GRAY, 0.9))
        if xray > 0:   # motor eléctrico en el eje delantero
            mx, my = 118, -56
            P.circle(mx, my, 30, L.BG, xray)
            P.circle(mx, my, 30, L.GRAY, xray, stroke=4)
            for k in range(6):
                q = k * math.pi / 3
                P.line(mx + 10 * math.cos(q), my + 10 * math.sin(q), mx + 24 * math.cos(q), my + 24 * math.sin(q), L.GRAY, xray, w=3)
            if motor_x > 0:
                P.line(mx - 22, my - 22, mx + 22, my + 22, L.RED, motor_x * xray, w=6)
                P.line(mx + 22, my - 22, mx - 22, my + 22, L.RED, motor_x * xray, w=6)
        for wx in (-118, 120):
            P.circle(wx, -30, 34, L.BG, 1); P.circle(wx, -30, 34, L.FG, 1, stroke=5)
            P.circle(wx, -30, 11, L.GRAY, 1)
            for k in range(3):
                q = spin + k * 2 * math.pi / 3
                P.line(wx + 12 * math.cos(q), -30 + 12 * math.sin(q), wx + 26 * math.cos(q), -30 + 26 * math.sin(q), L.GRAY, 1, w=3)
        if spk > 0:    # parlante en el frente
            sx, sy = 186, -46
            col = lerp_c(L.FG, L.RED, spk_hl)
            if spk_hl > 0: P.circle(sx, sy, 34, L.RED, 0.35 * spk_hl * spk, blur=12)
            P.rect(sx - 12, sy - 9, sx - 2, sy + 9, col, spk)
            cp = skia.Path(); cp.moveTo(sx - 2, sy - 9); cp.lineTo(sx + 12, sy - 18); cp.lineTo(sx + 12, sy + 18)
            cp.lineTo(sx - 2, sy + 9); cp.close()
            P.c.drawPath(cp, paint(col, spk))


def hum(P, x, y, ph, a, s=1.0, n=4, reach=260, ang=55, col=None, w=5):
    """Ondas suaves que salen del frente (sonido del parlante). ph: fase acumulada."""
    if a <= 0: return
    col = col or L.FG
    for k in range(n):
        f = (ph + k / n) % 1.0
        r = (24 + reach * f) * s
        al = a * min(1, f * 5) * (1 - f)
        P.c.drawArc(skia.Rect(x - r, y - r, x + r, y + r), -ang, 2 * ang, False, paint(col, al, w * s))


def noise(P, x, y, ph, a, s=1.0, n=4, reach=300, seed=1, col=None, w=5, a0=0, a1=360):
    """Ondas ásperas (ruido) alrededor de un punto."""
    if a <= 0: return
    col = col or L.GRAY
    for k in range(n):
        f = (ph + k / n) % 1.0
        r = (30 + reach * f) * s
        al = a * min(1, f * 5) * (1 - f)
        rnd = random.Random(seed * 100 + int((ph + k / n) // 1) * 7 + k)
        p = skia.Path()
        m = 36
        for i in range(m + 1):
            q = math.radians(a0 + (a1 - a0) * i / m)
            rr = r + rnd.uniform(-0.12, 0.12) * r
            (p.moveTo if i == 0 else p.lineTo)(x + rr * math.cos(q), y + rr * math.sin(q))
        P.c.drawPath(p, paint(col, al, w * s))


def person(P, x, gy, s=1.0, look=0.0, alert=0.0, ok=0.0, t=0.0, a=1.0):
    """Persona de pie en el paso de cebra, mirando el celular (look=1: levanta la vista hacia la izquierda)."""
    if a <= 0: return
    with P.layer(a), P.transform(x, gy, s, cx=0, cy=0):
        if alert > 0:
            P.circle(0, -140, 120, L.RED, 0.3 * alert, blur=24)
            P.circle(0, -140, 104 + 8 * math.sin(t * 12), L.RED, 0.9 * alert, stroke=5)
        col = L.FG
        P.line(-4, -96, -20, 0, col, 1, w=9)
        P.line(4, -96, 18, 0, col, 1, w=9)
        P.line(0, -190, 0, -96, col, 1, w=10)
        # brazo con el celular (baja cuando mira)
        hx, hy = lerp(30, 16, look), lerp(-150, -112, look)
        P.line(0, -176, hx, hy, col, 1, w=8)
        P.rect(hx - 4, hy - 26, hx + 12, hy + 2, L.BG, 1, radius=3)
        P.rect(hx - 4, hy - 26, hx + 12, hy + 2, L.GRAY, 1, stroke=3, radius=3)
        P.circle(hx + 4, hy - 12, 22, L.FG, 0.25 * (1 - look), blur=10)
        # cabeza: inclinada hacia el celular → mira a la izquierda
        hxc = lerp(10, -6, look); hyc = lerp(-206, -218, look)
        P.circle(hxc, hyc, 24, L.SKIN, 1)
        hp = skia.Path(); hp.addArc(skia.Rect(hxc - 25, hyc - 27, hxc + 25, hyc + 14), 180, 180); hp.close()
        P.c.drawPath(hp, paint((0.14, 0.11, 0.09), 1))
        ex = hxc + lerp(12, -14, look); ey = hyc + lerp(6, 0, look)
        P.circle(ex, ey, 3.5, L.BG, 1)
        if ok > 0:
            cx, cy = 62, -262
            P.circle(cx, cy, 28, L.BG, ok); P.circle(cx, cy, 28, L.FG, ok, stroke=4)
            P.line(cx - 12, cy + 1, cx - 3, cy + 10, L.FG, ok, w=5)
            P.line(cx - 3, cy + 10, cx + 13, cy - 10, L.FG, ok, w=5)


def road(P, gy, scroll=0.0, zebra=None, a=1.0):
    P.rect(0, gy, 1080, gy + 70, L.CARD, a)
    P.line(0, gy, 1080, gy, L.GRAY, a, w=3)
    off = (scroll * 1.0) % 160
    for k in range(-1, 9):
        x0 = k * 160 - off
        P.line(x0, gy + 46, x0 + 70, gy + 46, L.DIM, a, w=5)
    if zebra is not None:
        for k in range(5):
            xx = zebra - 70 + k * 35
            P.rect(xx, gy + 6, xx + 18, gy + 64, L.FG, 0.55 * a)


# =============================================================== escenas
def street(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        road(P, G, zebra=PX)
        x = keyed(t, K["cx"])
        spin = x / 34
        # ondas del zumbido (gancho y cierre)
        ha = max(window(t, 0, c["motor"] + 0.1, 0.01, 0.35), window(t, c["c0"] - 0.1, c["end"] + 1, 0.4, 0.3),
                 window(t, c["falso"] - 0.05, c["s0"] + 0.1, 0.3, 0.3))
        xr = window(t, c["motor"] - 0.25, c["falso"] + 0.4, 0.35, 0.4)
        mx = prog(t, c["motor"] + 0.15, c["motor"] + 0.5)
        spk = window(t, c["falso"] - 0.15, c["s0"] + 0.2, 0.3, 0.3)
        car(P, x, G, 1.0, 1.0, "ev", spin, spk=spk, spk_hl=spk, xray=xr, motor_x=mx)
        hum(P, x + 196, G - 46, acc("hum", t), ha, col=lerp_c(L.FG, L.RED, spk))
        alert = window(t, c["silencioW"] - 0.1, c["e0"] + 0.1, 0.25, 0.35)
        look = prog(t, c["escuches"] - 0.6, c["escuches"] + 0.2) * (1 - prog(t, c["end"] - 0.45, c["end"] - 0.05))
        ok = window(t, c["tiempo"] - 0.15, c["end"] - 0.05, 0.3, 0.35)
        person(P, PX, G, 1.0, look, alert, ok, t)
        # «?» del gancho
        q = window(t, c["parte"] - 0.2, c["motor"] - 0.1, 0.3, 0.3)
        if q > 0:
            P.text("?", 560, 820 + 6 * math.sin(t * 3), 180, L.RED, q, face=C.FONT_BLACK)
        P.pill("motor", x + 118, G - 230, 34, L.GRAY, window(t, c["motor"] - 0.15, c["falso"] - 0.1, 0.25, 0.3), fill_a=0.06)
        P.pill("sonido falso", 560, 760, 46, L.RED, (0 if COVER else 1) * window(t, c["falso"] - 0.05, c["s0"] + 0.2, 0.25, 0.3), fill_a=0.12)
        P.pill("en silencio", 560, 760, 46, L.RED, window(t, c["silencioW"] - 0.05, c["e0"] + 0.1, 0.25, 0.3), fill_a=0.12)


def meter(P, x, y, level, col, a, t):
    for k in range(6):
        h = 18 + 16 * k
        on = level * 6 > k + 0.3 * (1 + math.sin(t * 9 + k))
        P.rect(x + k * 22, y - h, x + k * 22 + 14, y, col if on else L.LINE, a, radius=3)


def compare(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        for gy, kind, lab, lvl_k in ((830, "gas", "bencina", "ruido"), (1180, "ev", "eléctrico", "oye")):
            road(P, gy, scroll=acc("road", t) * 120)
            spin = acc("road", t) * 120 / 34
            car(P, 330, gy, 0.85, 1.0, kind, spin)
            if kind == "gas":
                la = prog(t, c["ruido"] - 0.3, c["ruido"] + 0.2)
                noise(P, 330 + 60, gy - 60, acc("hum", t) * 0.8, la, s=0.85, seed=3, reach=190)
                meter(P, 800, gy - 40, 0.95 * la, L.FG, 1, t)
            else:
                la = prog(t, c["el2"] - 0.2, c["el2"] + 0.3)
                fade = 1 - prog(t, c["oye"] - 0.3, c["oye"] + 0.3)
                noise(P, 330 + 60, gy - 60, acc("hum", t) * 0.8, la * fade * 0.6, s=0.6, seed=5, reach=150)
                meter(P, 800, gy - 40, 0.35 * fade * la, L.FG, la, t)
            P.pill(lab, 330, gy - 205, 34, L.FG if kind == "gas" else L.RED,
                   prog(t, c["s0"] + (0.0 if kind == "gas" else 0.0), c["s0"] + 0.4) if kind == "gas" else la, fill_a=0.06)
        P.pill("casi no se oye", 860, 1150 - 160, 32, L.RED, prog(t, c["oye"] - 0.1, c["oye"] + 0.3), fill_a=0.1)


def bars(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        P.text("choques con peatones", 540, 610, 40, L.FG, prog(t, c["e0"], c["e0"] + 0.5), face=C.FONT_BOLD)
        P.text("a baja velocidad", 540, 662, 34, L.GRAY, prog(t, c["baja"] - 0.2, c["baja"] + 0.3), face=C.FONT_SEMI)
        base = 1180
        g1 = prog(t, c["baja"] - 0.1, c["baja"] + 0.7)
        g2 = prog(t, c["mas"] - 0.35, c["mas"] + 0.6)
        H1 = 250; H2 = H1 * 1.66
        for x, h, col, lab, g in ((370, H1, L.GRAY, "a bencina", g1), (710, H2, L.RED, "híbridos", g2)):
            P.rect(x - 95, base - h * g, x + 95, base, col, 0.9, radius=10)
            if col == L.RED and g > 0: P.rect(x - 95, base - h * g, x + 95, base, L.RED, 0.3 * g, radius=10, blur=18)
            P.text(lab, x, base + 56, 36, col if col == L.RED else L.FG, max(g, 0.4 if g1 > 0 else 0), face=C.FONT_BOLD)
        P.line(220, base, 860, base, L.GRAY, 1, w=3)
        P.pill("más choques", 710, base - H2 * g2 - 56, 34, L.RED, prog(t, c["mas"], c["mas"] + 0.3), fill_a=0.1)


def closeup(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        cx, gy, s = 430, 1170, 1.6
        road(P, gy + 4, scroll=0)
        hl = max(pulse(t, c["parlante"] - 0.1, 1.2), prog(t, c["proposito"] - 0.2, c["proposito"] + 0.2))
        spk = prog(t, c["parlante"] - 0.2, c["parlante"] + 0.3)
        car(P, cx, gy, s, 1.0, "ev", 0.0, spk=spk, spk_hl=hl)
        sx, sy = cx + 186 * s, gy - 46 * s
        if spk > 0:
            P.circle(sx, sy, 70 + 6 * math.sin(t * 6), L.RED, 0.8 * pulse(t, c["adelante"] - 0.3, 1.2), stroke=4)
        wa = prog(t, c["proposito"] - 0.25, c["proposito"] + 0.3)
        hum(P, sx, sy, acc("hum", t), wa, s=1.0, reach=230, col=L.RED, w=6)
        P.pill("parlante", sx - 30, sy - 200, 38, L.RED, window(t, c["parlante"] - 0.1, c["l0"] + 0.1, 0.3, 0.3), fill_a=0.1)
        # AVAS y 2021
        av = prog(t, c["avas"] - 0.15, c["avas"] + 0.3, out_back)
        if av > 0:
            with P.transform(0, 0, 0.8 + 0.2 * av, cx=540, cy=590):
                P.text("AVAS", 540, 625, 104, L.FG, clamp(av), face=C.FONT_BLACK, tracking=6)
        ob = prog(t, c["obligatorio"] - 0.2, c["obligatorio"] + 0.3)
        P.text("obligatorio en Europa", 540, 700, 40, L.GRAY, ob, face=C.FONT_BOLD)
        yr = prog(t, c["y2021"] - 0.2, c["y2021"] + 0.3, out_back)
        if yr > 0:
            P.pill("desde 2021", 540, 778, 44, L.RED, clamp(yr), fill_a=0.12)


def gauge(P, cx, cy, R, v, a, t, labels=1.0):
    if a <= 0: return
    VMAX = 60
    def ang(val): return 180 + 180 * val / VMAX
    rect = skia.Rect(cx - R, cy - R, cx + R, cy + R)
    P.c.drawArc(rect, 180, 180, False, paint(L.LINE, a, 14))
    # zonas: hasta 30 (EE. UU., gris) y hasta 20 (Europa, rojo)
    z30 = prog(t, CUE["v30"] - 0.3, CUE["v30"] + 0.4)
    z20 = prog(t, CUE["v20"] - 0.3, CUE["v20"] + 0.4)
    R2 = R + 26
    P.c.drawArc(skia.Rect(cx - R2, cy - R2, cx + R2, cy + R2), 180, 180 * 30 / VMAX * z30, False, paint(L.GRAY, a, 8))
    P.c.drawArc(rect, 180, 180 * 20 / VMAX * z20, False, paint(L.RED, a, 14))
    for k in range(0, VMAX + 1, 10):
        q = math.radians(ang(k))
        P.line(cx + (R - 30) * math.cos(q), cy + (R - 30) * math.sin(q), cx + (R - 14) * math.cos(q), cy + (R - 14) * math.sin(q), L.GRAY, a, w=3)
    P.text("20", cx + (R + 60) * math.cos(math.radians(ang(20))), cy + (R + 60) * math.sin(math.radians(ang(20))) + 12, 30,
           L.RED, a * z20, face=C.FONT_BOLD)
    P.text("30", cx + (R + 60) * math.cos(math.radians(ang(30))), cy + (R + 60) * math.sin(math.radians(ang(30))) + 4, 30,
           L.GRAY, a * z30, face=C.FONT_BOLD)
    q = math.radians(ang(v))
    P.line(cx, cy, cx + (R - 36) * math.cos(q), cy + (R - 36) * math.sin(q), L.FG, a, w=7)
    P.circle(cx, cy, 14, L.FG, a)
    P.text(f"{v:.0f}", cx, cy + 92, 78, L.FG if v <= 20 else L.GRAY, a, face=C.FONT_BLACK)
    P.text("km/h", cx, cy + 138, 30, L.GRAY, a, face=C.FONT_SEMI)
    P.text("Europa", cx - 250, cy + 40, 30, L.RED, a * z20 * labels, face=C.FONT_BOLD)
    P.text("EE. UU.", cx + 250, cy + 40, 30, L.GRAY, a * z30 * labels, face=C.FONT_BOLD)


def speed(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        v = keyed(t, K["v"])
        gy, cx, s = 1190, 400, 1.05
        road(P, gy, scroll=acc("dist", t) * 9)
        car(P, cx, gy, s, 1.0, "ev", acc("dist", t) * 9 / 34, spk=1.0, spk_hl=0.6)
        sx, sy = cx + 186 * s, gy - 46 * s
        on = clamp((24 - v) / 4)
        hum(P, sx, sy, acc("hum", t), on, s=1.0, reach=240, col=lerp_c(L.FG, L.RED, 0.3))
        # ruido de ruedas y viento
        rw = clamp((v - 26) / 10) * (1 - prog(t, c["t0"] - 0.4, c["t0"] + 0.1))
        for wx in (-118, 120):
            noise(P, cx + wx * s, gy - 10, acc("dist", t) * 0.05, rw * 0.9, s=0.6, seed=7 + wx, reach=150,
                  a0=180, a1=360)
        if rw > 0:
            for k in range(6):
                f = (acc("dist", t) * 0.03 + k / 6) % 1.0
                yy = gy - 200 - 26 * (k % 3)
                xx = 1080 - f * 1200
                P.line(xx, yy, xx + 120, yy, L.GRAY, rw * 0.8 * min(1, f * 4) * (1 - f), w=4)
        P.pill("ruedas", cx - 120 * s, gy + 105, 32, L.FG, window(t, c["ruedas"] - 0.1, c["t0"], 0.3, 0.3) * rw, fill_a=0.06)
        P.pill("viento", 820, gy - 300, 32, L.FG, window(t, c["viento"] - 0.1, c["t0"], 0.3, 0.3) * rw, fill_a=0.06)
        P.pill("se calla", sx + 70, sy - 120, 32, L.RED, window(t, c["despues"] - 0.05, c["ruedas"] - 0.2, 0.3, 0.3), fill_a=0.1)
        ga = 1 - prog(t, c["t0"] - 0.3, c["t0"] + 0.2)
        gauge(P, 540, 790, 190, v, ga, t)
        # recuadro del tono
        ta = window(t, c["t0"] - 0.1, c["c0"] + 0.05, 0.4, 0.35)
        if ta > 0:
            x0, x1, y0, y1 = 120, 960, 560, 860
            P.rect(x0, y0, x1, y1, L.BG, 0.94 * ta, radius=26)
            P.rect(x0, y0, x1, y1, L.LINE, ta, stroke=3, radius=26)
            pth = skia.Path(); n = 220
            cyc = 2 + v / 3.2
            for i in range(n + 1):
                f = i / n; xx = 170 + 740 * f
                yy = 730 - 62 * math.sin(2 * math.pi * (cyc * f - acc("hum", t) * 2))
                (pth.moveTo if i == 0 else pth.lineTo)(xx, yy)
            P.c.drawPath(pth, paint(lerp_c(L.FG, L.RED, prog(t, c["sube"] - 0.2, c["sube"] + 0.6)), ta, 5))
            P.text("tono", 170, 620, 32, L.GRAY, ta, face=C.FONT_BOLD, align="left")
            P.text(f"{v:.0f} km/h", 910, 620, 32, L.FG, ta, face=C.FONT_BOLD, align="right")
            P.pill("más agudo = más rápido", 540, 930, 34, L.RED, prog(t, c["rapido2"] - 0.2, c["rapido2"] + 0.3) * ta, fill_a=0.1)


# =============================================================== setup
def _sfx_hum(dur=1.8, f0=330.0, f1=None):
    sr = AU.SR; n = int(dur * sr); tt = np.arange(n) / sr
    f1 = f1 or f0
    fr = f0 + (f1 - f0) * tt / dur
    ph = 2 * np.pi * np.cumsum(fr) / sr
    y = 0.6 * np.sin(ph) + 0.35 * np.sin(1.5 * ph) + 0.2 * np.sin(2.01 * ph)
    y *= 1 + 0.15 * np.sin(2 * np.pi * 5 * tt)
    env = np.minimum(1, tt / 0.25) * np.minimum(1, (dur - tt) / 0.5)
    return (y * env * 0.16).astype(np.float32)


def _sfx_engine(dur=1.6):
    sr = AU.SR; n = int(dur * sr); tt = np.arange(n) / sr
    rnd = np.random.default_rng(4).standard_normal(n)
    rum = np.sin(2 * np.pi * 42 * tt) * (0.6 + 0.4 * np.sin(2 * np.pi * 21 * tt))
    y = 0.7 * rum + 0.3 * AU._lowpass(rnd, 300)
    env = np.minimum(1, tt / 0.15) * np.minimum(1, (dur - tt) / 0.5)
    return (y * env * 0.22).astype(np.float32)


AU.SFX["avas"] = _sfx_hum
AU.SFX["avas_up"] = lambda: _sfx_hum(2.6, 260.0, 520.0)
AU.SFX["engine"] = _sfx_engine


def setup(tl, data, episode):
    global TL, EP, CHUNKS, CUE
    TL, EP = tl, episode
    c = {}
    c["zumbido"] = T("hook", "zumbido"); c["parte"] = T("hook", "parte"); c["nave"] = T("hook", "nave")
    c["motor"] = T("hook", "motor"); c["falso"] = T("hook", "falso")
    c["s0"] = T("silencio"); c["ruido"] = T("silencio", "ruido"); c["el2"] = T("silencio", "eléctrico")
    c["oye"] = T("silencio", "oye")
    c["p0"] = T("peligro"); c["celular"] = T("peligro", "celular"); c["silencioW"] = T("peligro", "silencio")
    c["e0"] = T("estudio"); c["baja"] = T("estudio", "baja"); c["mas"] = T("estudio", "más")
    c["pa0"] = T("parlante"); c["parlante"] = T("parlante", "parlante"); c["adelante"] = T("parlante", "adelante")
    c["proposito"] = T("parlante", "propósito")
    c["l0"] = T("ley"); c["avas"] = T("ley", "avas"); c["obligatorio"] = T("ley", "obligatorio")
    c["y2021"] = T("ley", "2021")
    c["v0"] = T("velocidad"); c["lento"] = T("velocidad", "lento"); c["v20"] = T("velocidad", "20")
    c["v30"] = T("velocidad", "30"); c["despues"] = T("velocidad", "después")
    c["w0"] = T("viento"); c["ruedas"] = T("viento", "ruedas"); c["viento"] = T("viento", "viento")
    c["t0"] = T("tono"); c["sube"] = T("tono", "sube"); c["acelera"] = T("tono", "acelera")
    c["rapido2"] = T("tono", "rápido")
    c["c0"] = T("cierre"); c["escuches"] = T("cierre", "escuches"); c["tiempo"] = T("cierre", "tiempo")
    c["end"] = tl.duration
    CUE = c
    E = c["end"]
    # posición del auto en la calle: entra (gancho) · vuelve a entrar en silencio (peligro) · vuelve con zumbido (cierre)
    K["cx"] = [(0, -120), (c["falso"], 330), (c["s0"], 340), (c["p0"] - 0.01, -260), (c["p0"] + 0.2, -260),
               (c["silencioW"] + 0.3, 400), (c["e0"], 410), (c["c0"] - 0.01, -260), (c["c0"] + 0.05, -260),
               (c["tiempo"] - 0.2, 400), (E, 400)]
    # velocidad (km/h) en la escena del velocímetro
    K["v"] = [(0, 8), (c["v0"], 8), (c["lento"] + 0.3, 10), (c["v20"] - 0.2, 10), (c["v20"] + 0.5, 20),
              (c["v30"] - 0.2, 20), (c["v30"] + 0.5, 30), (c["despues"] - 0.1, 30), (c["despues"] + 0.9, 45),
              (c["t0"] - 0.35, 45), (c["t0"] + 0.15, 5), (c["sube"] - 0.1, 5), (c["rapido2"] + 0.4, 20), (E, 20)]
    n = int((E + 1) / DT) + 2
    h = np.zeros(n); r = np.zeros(n); d = np.zeros(n)
    for i in range(1, n):
        tt = i * DT
        v = keyed(tt, K["v"]) if c["v0"] - 0.5 < tt < c["c0"] + 0.5 else 12
        h[i] = h[i - 1] + (0.55 + v / 40) * DT
        r[i] = r[i - 1] + 1.6 * DT
        d[i] = d[i - 1] + v * DT
    ACC["hum"] = h; ACC["road"] = r; ACC["dist"] = d
    CHUNKS = tl.chunks(SUB.measure, max_words=4)


def scene_alpha(t):
    c = CUE
    return {
        "street": max(window(t, -1, c["s0"] + 0.15, 0.01, FADE), window(t, c["p0"] - 0.15, c["e0"] + 0.15, FADE, FADE),
                      window(t, c["c0"] - 0.15, c["end"] + 1, FADE, 0.01)),
        "compare": window(t, c["s0"] - 0.15, c["p0"] + 0.15, FADE, FADE),
        "bars": window(t, c["e0"] - 0.15, c["pa0"] + 0.15, FADE, FADE),
        "closeup": window(t, c["pa0"] - 0.15, c["v0"] + 0.15, FADE, FADE),
        "speed": window(t, c["v0"] - 0.15, c["c0"] + 0.15, FADE, FADE),
    }


def compose(P, t):
    al = scene_alpha(t)
    with P.transform(0, 0, 1.35, cx=540, cy=G):
        street(P, t, al["street"])
    compare(P, t, al["compare"])
    bars(P, t, al["bars"])
    closeup(P, t, al["closeup"])
    speed(P, t, al["speed"])


def draw_frame(P, t):
    c = CUE
    glow = 0.5 * pulse(t, c["falso"] - 0.1, 1.2) + 0.5 * pulse(t, c["proposito"] - 0.1, 1.2) + 0.4 * pulse(t, c["mas"] - 0.1, 1.2)
    L.background(P, t, glow=glow)
    compose(P, t)
    L.vignette(P, 0.5)
    header(P)
    L.sub_band(P)
    SUB.draw(P, CHUNKS, t, **L.SUB_COLORS)


def draw_cover(P, t=0.0):
    global COVER
    COVER = True
    tt = CUE["falso"] + 0.5
    L.background(P, 1.0, glow=0.6)
    with P.transform(0, 80, 1.0, cx=540, cy=G):
        with P.transform(0, 0, 1.35, cx=540, cy=G):
            street(P, tt, 1.0)
    COVER = False
    l1, l2 = "¿POR QUÉ TU AUTO ELÉCTRICO", "SUENA FALSO?"
    s1 = min(70, 70 * 940 / P.text_width(l1, 70, C.FONT_BLACK))
    s2 = min(110, 110 * 940 / P.text_width(l2, 110, C.FONT_BLACK))
    P.text(l1, 540, 500, s1, L.FG, 1, face=C.FONT_BLACK)
    P.text(l2, 540, 615, s2, L.RED, 1, face=C.FONT_BLACK)
    L.vignette(P, 0.4)
    header(P)


def sfx_cues(tl):
    c = CUE
    return [(0.0, "avas", 0.7), (c["parte"], "avas", 0.5), (c["motor"], "tick", 0.35), (c["falso"], "ding", 0.5),
            (c["s0"], "whoosh", 0.3), (c["ruido"] - 0.1, "engine", 0.8), (c["oye"], "whoosh_down", 0.3),
            (c["p0"], "whoosh", 0.25), (c["silencioW"], "thump", 0.5),
            (c["e0"], "whoosh", 0.3), (c["baja"], "pop_low", 0.35), (c["mas"], "ding", 0.45),
            (c["pa0"], "whoosh", 0.3), (c["parlante"], "pop", 0.4), (c["proposito"], "avas", 0.8),
            (c["avas"], "ding", 0.45), (c["y2021"], "pop", 0.4),
            (c["v0"], "whoosh", 0.3), (c["v20"], "tick", 0.4), (c["v30"], "tick", 0.4), (c["despues"], "whoosh_down", 0.3),
            (c["ruedas"], "pop_low", 0.35), (c["viento"], "whoosh", 0.35),
            (c["sube"] - 0.1, "avas_up", 0.9), (c["rapido2"], "ding", 0.4),
            (c["c0"], "avas", 0.6), (c["tiempo"], "ding", 0.45), (c["end"] - 0.6, "swell", 0.3)]


def music_kw(tl):
    c = CUE
    return {"arp_from": c["pa0"], "pulse": (c["v0"], c["c0"]), "quiet": [(c["p0"], c["e0"])]}
