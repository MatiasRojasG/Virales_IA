"""Escenas — «Robots con láser que les quitan los piojos a los salmones» (stheq.ia, motion graphics).

Hilo visual: bajo el agua (rayos de luz, burbujas), un robot cilíndrico cuelga de un cable con su cámara y su
cañón de luz. Cuadro 0: un salmón entra nadando; al decir «láser» el robot dispara un pulso rojo a un punto oscuro de
su lomo; el salmón sigue nadando; «?» → zoom al punto: es un piojo de mar; la piel alrededor se marca → jaula vista
desde arriba: muchos salmones en círculo y puntos rojos que se multiplican → hoy: gotas de químico y piojos con
escudo («resistentes»); un salmón sale por un tubo a un estanque con chorros y termómetro; marcas rojas de heridas
→ visor de cámara: el salmón pasa, un recuadro se fija en el piojo, dos fotos con ✓ → láser: el piojo oscuro absorbe
la luz (se quema y se suelta) y la escama brillante la refleja (rayo que rebota) → dos estudios: barras 100 → 50 y
barras iguales en 54 días, «?» en medio → cierre: el salmón vuelve a entrar y el robot apunta (empalma con el inicio).
La luz real del láser es verde (532 nm); se dibuja en rojo por la paleta de la marca (no se nombra el color).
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

FY = 940            # altura del salmón en la escena del mar
RX, RY = 190, 700   # robot (centro)
LICE = (-40, -58)   # piojo en el lomo, relativo al centro del salmón (s=1)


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
def salmon(P, x, y, s=1.0, a=1.0, t=0.0, lice=1.0, lice_r=1.0, wounds=0.0, dim=0.0, lice_pos=None, sway=1.0):
    """Salmón de perfil mirando a la izquierda; (x, y) = centro. lice: opacidad del piojo."""
    if a <= 0: return
    w = math.sin(t * 6.0) * sway
    with P.layer(a), P.transform(x, y, s, cx=0, cy=0):
        col = lerp_c(L.FG, L.GRAY, dim)
        # cola (se mueve)
        tail = skia.Path()
        tail.moveTo(225, -6); tail.lineTo(300, -62 + 10 * w); tail.quadTo(284, -4 + 6 * w, 300, 54 + 10 * w)
        tail.lineTo(225, 8); tail.close()
        P.c.drawPath(tail, paint(L.CARD, 1)); P.c.drawPath(tail, paint(col, 1, 4))
        # aletas
        for pts in (((-20, -78), (30, -128), (70, -82)), ((110, -62), (128, -88), (150, -56)),
                    ((-90, 50), (-70, 92), (-40, 56)), ((90, 54), (120, 84), (140, 50))):
            fp = skia.Path(); fp.moveTo(*pts[0]); fp.lineTo(*pts[1]); fp.lineTo(*pts[2]); fp.close()
            P.c.drawPath(fp, paint(L.CARD, 1)); P.c.drawPath(fp, paint(col, 1, 3))
        # cuerpo
        body = skia.Path()
        body.moveTo(-260, 6)
        body.cubicTo(-240, -60, -120, -92, 0, -84)
        body.cubicTo(120, -76, 200, -30, 232, -4)
        body.cubicTo(200, 24, 120, 66, 0, 70)
        body.cubicTo(-120, 72, -236, 50, -260, 6)
        body.close()
        P.c.drawPath(body, paint(L.CARD, 1))
        # vientre más claro
        with P.clip_rect(-300, 14, 300, 120):
            P.c.drawPath(body, paint(L.LINE, 0.9))
        P.c.drawPath(body, paint(col, 1, 5))
        # escamas (pequeños arcos) y manchas
        rnd = random.Random(3)
        for i in range(34):
            sx = rnd.uniform(-190, 180); sy = rnd.uniform(-60, 30)
            P.c.drawArc(skia.Rect(sx - 9, sy - 9, sx + 9, sy + 9), 200, 140, False, paint(L.DIM, 0.9, 2))
        for i in range(10):
            sx = rnd.uniform(-170, 160); sy = rnd.uniform(-62, -20)
            P.circle(sx, sy, 4, L.GRAY, 0.8)
        P.line(-180, -2, 220, -6, L.DIM, 1, w=3)           # línea lateral
        # opérculo, ojo y boca
        P.c.drawArc(skia.Rect(-210, -52, -150, 48), 300, 120, False, paint(col, 1, 4))
        P.circle(-215, -14, 12, col, 1); P.circle(-218, -15, 5.5, L.BG, 1)
        P.line(-258, 10, -238, 14, col, 1, w=3)
        # heridas alrededor del piojo
        lx, ly = lice_pos or LICE
        if wounds > 0:
            rw = random.Random(9)
            for k in range(6):
                q = rw.uniform(0, 2 * math.pi); rr = rw.uniform(22, 48)
                wx, wy = lx + rr * math.cos(q), ly + 0.6 * rr * math.sin(q)
                P.circle(wx, wy, rw.uniform(5, 10) * wounds, L.RED, 0.55 * wounds)
        if lice > 0:
            louse(P, lx, ly, 0.5 * lice_r, lice, t)


def louse(P, x, y, s=1.0, a=1.0, t=0.0, burn=0.0):
    """Piojo de mar (hembra) visto desde arriba: escudo ancho, cuerpo corto y dos sacos de huevos largos."""
    if a <= 0: return
    with P.layer(a), P.transform(x, y, s, cx=0, cy=0):
        body = lerp_c((0.30, 0.27, 0.24), (0.06, 0.06, 0.06), burn)
        rim = lerp_c(L.GRAY, L.RED, burn)
        # sacos de huevos (cuentas)
        for sgn in (-1, 1):
            for k in range(7):
                P.circle(sgn * (7 + k * 0.8), 34 + k * 7, 3.6, rim, 0.85)
        # segmento genital y abdomen
        P.c.drawOval(skia.Rect(-11, 8, 11, 32), paint(body, 1)); P.c.drawOval(skia.Rect(-11, 8, 11, 32), paint(rim, 1, 2))
        # escudo (cefalotórax) en forma de herradura
        sh = skia.Path()
        sh.moveTo(-6, 12); sh.cubicTo(-30, 10, -30, -34, 0, -34); sh.cubicTo(30, -34, 30, 10, 6, 12); sh.close()
        P.c.drawPath(sh, paint(body, 1)); P.c.drawPath(sh, paint(rim, 1, 2.5))
        P.line(0, -26, 0, 4, rim, 0.5, w=1.5)
        P.circle(0, -24, 2.2, L.BG, 1)


def robot(P, x, y, s=1.0, a=1.0, t=0.0, aim=0.0, flash=0.0, lens_hl=0.0):
    """Unidad submarina: cilindro colgado de un cable, con cámara (arriba) y cañón de luz (abajo), mirando a la derecha."""
    if a <= 0: return
    with P.layer(a), P.transform(x, y, s, cx=0, cy=0):
        P.line(0, -320, 0, -150, L.DIM, 1, w=4)                 # cable a la superficie
        P.rect(-58, -150, 58, 150, L.CARD, 1, radius=46)
        P.rect(-58, -150, 58, 150, L.FG, 1, stroke=4, radius=46)
        for yy in (-100, 100):
            P.line(-58, yy, 58, yy, L.DIM, 1, w=3)
        # cámara
        P.circle(30, -40, 26, L.BG, 1); P.circle(30, -40, 26, lerp_c(L.FG, L.RED, lens_hl), 1, stroke=4)
        P.circle(30, -40, 10, lerp_c(L.GRAY, L.RED, lens_hl), 1)
        # cañón
        P.rect(30, 26, 84, 58, L.CARD, 1, radius=8); P.rect(30, 26, 84, 58, L.FG, 1, stroke=4, radius=8)
        P.circle(84, 42, 7, L.RED, 0.4 + 0.6 * max(aim, flash))
        if flash > 0:
            P.circle(84, 42, 30, L.RED, 0.5 * flash, blur=14)


def beam(P, x0, y0, x1, y1, a, w=8):
    if a <= 0: return
    P.c.drawLine(x0, y0, x1, y1, paint(L.RED, 0.35 * a, w * 4, blur=w * 2))
    P.c.drawLine(x0, y0, x1, y1, paint(L.RED, a, w))
    P.c.drawLine(x0, y0, x1, y1, paint(L.WHITE, 0.7 * a, w * 0.35))


def water(P, t, a=1.0):
    """Rayos de luz desde la superficie y burbujas."""
    if a <= 0: return
    for k in range(5):
        x = 120 + k * 220 + 30 * math.sin(t * 0.4 + k)
        pth = skia.Path(); pth.moveTo(x - 30, 330); pth.lineTo(x + 30, 330); pth.lineTo(x + 170, 1320); pth.lineTo(x + 40, 1320); pth.close()
        P.c.drawPath(pth, paint(L.FG, a * (0.025 + 0.012 * math.sin(t * 0.7 + k * 2))))
    rnd = random.Random(5)
    for k in range(22):
        bx = rnd.uniform(40, 1040); sp = rnd.uniform(40, 90); ph = rnd.uniform(0, 1400)
        by = 1300 - ((t * sp + ph) % 900)
        P.circle(bx + 8 * math.sin(t * 2 + k), by, rnd.uniform(3, 7), L.GRAY, a * 0.35, stroke=2)


# =============================================================== escenas
def sea(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        water(P, t, 1)
        fx = keyed(t, K["fx"])
        lwx, lwy = fx + LICE[0], FY + LICE[1]
        # zoom al piojo
        z = prog(t, c["blanco"] - 0.3, c["esto"] + 0.2, in_out_cubic) * (1 - prog(t, c["j0"] + 0.3, c["c0"] - 0.3))
        zs = 1 + 2.4 * z
        tx, ty = lerp(0, 540 - lwx, z), lerp(0, 860 - lwy, z)
        dim = prog(t, c["blanco"], c["pez"] + 0.3) * (1 - prog(t, c["esto"] - 0.1, c["esto"] + 0.3))
        wounds = prog(t, c["come"] - 0.3, c["come"] + 0.5) * (1 - prog(t, c["j0"] + 0.3, c["c0"] - 0.3))
        aim = max(window(t, 0.6, c["laser"] + 0.3, 0.4, 0.2), window(t, c["c0"] + 0.4, c["end"] + 1, 0.4, 0.01))
        flash = pulse(t, c["laser"] - 0.05, 0.45) + 0.0
        with P.transform(tx, ty, zs, cx=lwx, cy=lwy):
            robot(P, RX, RY, 1.0, 1.0, t, aim=aim, flash=flash, lens_hl=aim)
            salmon(P, fx, FY, 1.0, 1.0, t, lice=1.0, dim=dim, wounds=wounds)
            # rayo del gancho
            ba = pulse(t, c["laser"] - 0.05, 0.4)
            beam(P, RX + 84, RY + 42, lwx, lwy, ba, w=6)
            if ba > 0: P.circle(lwx, lwy, 26, L.RED, 0.6 * ba, blur=10)
            # mira de cierre (apunta al piojo)
            ma = max(window(t, 0.6, c["laser"] + 0.1, 0.4, 0.2), window(t, c["c0"] + 0.5, c["end"] + 1, 0.4, 0.01))
            if ma > 0:
                r = 34 + 6 * math.sin(t * 5)
                P.circle(lwx, lwy, r, L.RED, ma, stroke=3)
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    P.line(lwx + dx * (r - 10), lwy + dy * (r - 10), lwx + dx * (r + 14), lwy + dy * (r + 14), L.RED, ma, w=3)
        q = window(t, c["porque"] - 0.15, c["p0"] + 0.1, 0.3, 0.3)
        if q > 0:
            P.text("?", 840, 640 + 6 * math.sin(t * 3), 170, L.RED, q, face=C.FONT_BLACK)
        P.pill("piojo de mar", 540, 1110, 44, L.RED, window(t, c["piojo"] - 0.1, c["j0"] + 0.05, 0.3, 0.3), fill_a=0.12)
        P.pill("≈ 1 cm", 760, 860, 34, L.FG, window(t, c["piojo"] + 0.3, c["j0"] + 0.05, 0.3, 0.3), fill_a=0.06)


def cage(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        cx, cy, R = 540, 880, 330
        # red: anillo flotante y malla
        P.circle(cx, cy, R + 14, L.GRAY, 1, stroke=10)
        P.circle(cx, cy, R, L.LINE, 1, stroke=2)
        for k in range(24):
            q = k * math.pi / 12
            P.line(cx, cy, cx + R * math.cos(q), cy + R * math.sin(q), L.LINE, 0.6, w=1.5)
        for rr in (110, 220):
            P.circle(cx, cy, rr, L.LINE, 0.6, stroke=1.5)
        # salmones (siluetas pequeñas que giran en círculo)
        rnd = random.Random(11)
        n = 60
        nlice = 0
        grow = prog(t, c["multiplican"] - 0.6, c["multiplican"] + 1.6, smooth)
        fish_a = prog(t, c["j0"] - 0.1, c["miles"] + 0.4)
        for i in range(n):
            r0 = rnd.uniform(60, R - 40); ph = rnd.uniform(0, 2 * math.pi); sp = rnd.uniform(0.25, 0.4)
            q = ph + t * sp
            x, y = cx + r0 * math.cos(q), cy + r0 * math.sin(q)
            dirq = q + math.pi / 2
            with P.transform(x, y, 1.0, rot=math.degrees(dirq) + 180, cx=0, cy=0):
                fp = skia.Path(); fp.moveTo(-22, 0); fp.quadTo(0, -9, 18, 0); fp.quadTo(0, 9, -22, 0); fp.close()
                P.c.drawPath(fp, paint(L.FG, 0.8 * fish_a))
                P.line(18, 0, 28, -6, L.FG, 0.8 * fish_a, w=2); P.line(18, 0, 28, 6, L.FG, 0.8 * fish_a, w=2)
            # piojos: aparecen y se multiplican
            th = rnd.uniform(0, 1)
            if grow > th * 0.98:
                P.circle(x + 4, y - 4, 5.5, L.RED, min(1, (grow - th * 0.98) * 8))
            if grow > 0.55 + th * 0.44:
                P.circle(x - 8, y + 3, 4.5, L.RED, min(1, (grow - 0.55 - th * 0.44) * 8))
        P.pill("miles de salmones", cx, cy - R - 70, 36, L.FG, prog(t, c["miles"] - 0.1, c["miles"] + 0.3), fill_a=0.06)
        P.pill("se multiplican", cx, cy + R + 70, 36, L.RED, prog(t, c["multiplican"] - 0.1, c["multiplican"] + 0.3), fill_a=0.1)
        q = window(t, c["sacan"] - 0.4, c["h0"] + 0.1, 0.3, 0.3)
        if q > 0:
            P.text("?", cx, cy + 60, 200, L.RED, q, face=C.FONT_BLACK)


def shield(P, x, y, s, a):
    pth = skia.Path()
    pth.moveTo(x, y - 22 * s); pth.lineTo(x + 18 * s, y - 14 * s); pth.quadTo(x + 18 * s, y + 12 * s, x, y + 24 * s)
    pth.quadTo(x - 18 * s, y + 12 * s, x - 18 * s, y - 14 * s); pth.close()
    P.c.drawPath(pth, paint(L.FG, a, 3))


def today(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        # --- arriba: químicos (gotas sobre piojos que resisten)
        top = window(t, c["h0"] - 0.2, c["e0"] + 0.2, 0.3, 0.3)
        y0 = 720
        if top > 0:
            with P.layer(top):
                P.text("químicos", 230, 560, 36, L.GRAY, 1, face=C.FONT_BOLD)
                # frasco
                bx, by = 230, 640
                P.rect(bx - 40, by, bx + 40, by + 110, L.CARD, 1, radius=12); P.rect(bx - 40, by, bx + 40, by + 110, L.FG, 1, stroke=4, radius=12)
                P.rect(bx - 16, by - 26, bx + 16, by, L.FG, 1, stroke=4, radius=4)
                for k in range(5):
                    f = ((t - c["h0"]) * 0.9 + k / 5) % 1.0
                    dx = 420 + k * 110
                    P.circle(dx, 600 + 200 * f, 8, L.GRAY, 0.8 * (1 - f) * prog(t, c["quimicos"] - 0.2, c["quimicos"] + 0.3))
                res = prog(t, c["resistentes"] - 0.3, c["resistentes"] + 0.3, out_back)
                for k in range(5):
                    lx = 420 + k * 110
                    louse(P, lx, 790, 0.7, 1, t)
                    if res > 0:
                        shield(P, lx, 792, 1.6 * clamp(res), clamp(res))
                P.pill("resistentes", 640, 890, 34, L.RED, prog(t, c["resistentes"] - 0.1, c["resistentes"] + 0.3), fill_a=0.1)
        # --- abajo: sacarlos y lavarlos (tubo → estanque con chorros y termómetro)
        bot = prog(t, c["sacandolos"] - 0.4, c["sacandolos"] + 0.1)
        if bot > 0:
            with P.layer(bot):
                lift = prog(t, c["sacandolos"] - 0.1, c["lavarlos"] + 0.4, in_out_cubic)
                # tubo
                P.line(110, 1240, 110, 1060, L.GRAY, 1, w=40); P.line(110, 1060, 380, 1060, L.GRAY, 1, w=40)
                P.line(110, 1240, 110, 1060, L.BG, 1, w=30); P.line(110, 1060, 380, 1060, L.BG, 1, w=30)
                # estanque
                P.rect(380, 1020, 980, 1260, L.CARD, 1, radius=20); P.rect(380, 1020, 980, 1260, L.FG, 1, stroke=4, radius=20)
                fx = lerp(110, 700, lift); fy = lerp(1230, 1150, prog(t, c["sacandolos"] - 0.1, c["sacandolos"] + 0.4))
                wnd = prog(t, c["heridas"] - 0.3, c["heridas"] + 0.4)
                salmon(P, fx, fy, 0.5, 1, t, lice=1 - lift, wounds=wnd, lice_pos=(-40, -58))
                if wnd > 0:
                    rw = random.Random(4)
                    for k in range(7):
                        wx = fx + rw.uniform(-110, 100); wy = fy + rw.uniform(-35, 25)
                        P.line(wx - 14 * wnd, wy - 6 * wnd, wx + 14 * wnd, wy + 6 * wnd, L.RED, 0.9 * wnd, w=5)
                # chorros (presión) y termómetro (agua tibia)
                ja = prog(t, c["presion"] - 0.3, c["presion"] + 0.2)
                for k in range(4):
                    jx = 480 + k * 140
                    f = (t * 2.2 + k * 0.3) % 1.0
                    P.line(jx, 1030, jx + 20, 1030 + 90 * f, L.FG, 0.7 * ja, w=4)
                ta = prog(t, c["tibia"] - 0.3, c["tibia"] + 0.2)
                tx = 920
                P.rect(tx - 12, 1030, tx + 12, 1180, L.BG, ta, radius=12); P.rect(tx - 12, 1030, tx + 12, 1180, L.FG, ta, stroke=3, radius=12)
                P.rect(tx - 6, lerp(1170, 1080, ta), tx + 6, 1176, L.RED, ta, radius=6)
                P.circle(tx, 1190, 18, L.RED, ta)
                P.pill("agua tibia o a presión", 680, 965, 32, L.FG, ja * (1 - prog(t, c["heridas"] - 0.4, c["heridas"])), fill_a=0.06)
        # --- heridas: gran alerta
        ha = prog(t, c["heridas"] - 0.1, c["heridas"] + 0.3)
        if ha > 0:
            P.pill("heridas", 680, 800, 46, L.RED, ha, fill_a=0.12)
            P.text("principal causa de muerte", 680, 880, 38, L.FG, prog(t, c["principal"] - 0.2, c["principal"] + 0.3), face=C.FONT_BOLD)
            P.text("en Noruega, según sus veterinarios", 680, 930, 28, L.GRAY, prog(t, c["principal"] - 0.2, c["principal"] + 0.3), face=C.FONT_SEMI)


def viewfinder(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        # robot pequeño a la izquierda y el campo de visión
        x0, y0, x1, y1 = 120, 560, 960, 1090
        hand = window(t, c["r0"] - 0.2, c["camaras"] - 0.1, 0.3, 0.3)
        # «sin tocar»: mano tachada sobre el pez
        fx = keyed(t, K["vx"])
        salmon(P, fx, 840, 1.1, 1, t, lice=1.0)
        lx, ly = fx + LICE[0] * 1.1, 840 + LICE[1] * 1.1
        if hand > 0:
            hx, hy = 470, 590
            P.rect(hx - 22, hy - 6, hx + 22, hy + 40, L.FG, hand, radius=12)
            for k in range(4):
                P.rect(hx - 22 + k * 12, hy - 34 + abs(k - 1.5) * 5, hx - 13 + k * 12, hy, L.FG, hand, radius=5)
            P.circle(hx, hy + 4, 62, L.RED, hand, stroke=6)
            P.line(hx - 44, hy - 40, hx + 44, hy + 48, L.RED, hand, w=6)
            P.text("sin tocar", hx + 90, hy + 16, 38, L.RED, hand, face=C.FONT_BOLD, align="left")
        va = prog(t, c["camaras"] - 0.3, c["camaras"] + 0.2)
        if va > 0:
            L_ = 60
            for (xx, yy, dx, dy) in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
                P.line(xx, yy, xx + dx * L_, yy, L.FG, va, w=5); P.line(xx, yy, xx, yy + dy * L_, L.FG, va, w=5)
            P.circle(x0 + 40, y0 + 40, 9, L.RED, va * (0.5 + 0.5 * math.sin(t * 6)))
            P.text("REC", x0 + 62, y0 + 50, 26, L.FG, va, face=C.FONT_BOLD, align="left")
        # recuadro que se fija en el piojo
        lk = prog(t, c["reconoce"] - 0.2, c["reconoce"] + 0.4)
        if lk > 0:
            r = lerp(140, 46, lk)
            P.rect(lx - r, ly - r, lx + r, ly + r, L.RED, lk, stroke=4, radius=6)
            P.pill("piojo", lx, ly - r - 40, 30, L.RED, lk, fill_a=0.1)
        # dos fotos con ✓
        for k, w in enumerate(("dos", "fotos")):
            f = prog(t, c[w] - 0.15, c[w] + 0.25, out_back)
            if f <= 0: continue
            bx = 360 + k * 360; by = 1200
            with P.transform(0, 0, 0.7 + 0.3 * clamp(f), cx=bx, cy=by):
                P.rect(bx - 120, by - 70, bx + 120, by + 70, L.CARD, clamp(f), radius=10)
                P.rect(bx - 120, by - 70, bx + 120, by + 70, L.FG, clamp(f), stroke=3, radius=10)
                louse(P, bx - 30, by - 6, 0.7, clamp(f), t)
                P.text(f"{k + 1}", bx - 96, by - 36, 26, L.GRAY, clamp(f), face=C.FONT_BOLD)
                ok = prog(t, c["confirman"] - 0.2 + 0.15 * k, c["confirman"] + 0.2 + 0.15 * k)
                if ok > 0:
                    P.circle(bx + 60, by, 26, L.RED, ok, stroke=4)
                    P.line(bx + 49, by + 1, bx + 57, by + 10, L.RED, ok, w=5); P.line(bx + 57, by + 10, bx + 72, by - 9, L.RED, ok, w=5)


def lightsc(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        # superficie de la piel en primer plano: escamas grandes
        sy = 1000
        for row in range(4):
            for k in range(-1, 9):
                xx = k * 140 + (70 if row % 2 else 0)
                yy = sy + row * 60
                P.c.drawArc(skia.Rect(xx - 70, yy - 70, xx + 70, yy + 70), 200, 140, False, paint(L.GRAY, 0.9, 4))
                P.c.drawArc(skia.Rect(xx - 56, yy - 56, xx + 56, yy + 56), 230, 80, False, paint(L.FG, 0.35, 3))
        # piojo
        lx, ly = 330, 960
        ab = prog(t, c["absorbe"] - 0.1, c["absorbe"] + 0.8)
        drop = prog(t, c["absorbe"] + 0.6, c["escamas"] + 0.2)
        louse(P, lx, ly + 120 * drop, 2.2, (1 - drop * 0.9) * prog(t, c["l0"] - 0.2, c["l0"] + 0.3), t, burn=ab)
        # rayo 1: al piojo (se absorbe)
        b1 = window(t, c["piojo2"] - 0.2, c["escamas"], 0.15, 0.3)
        beam(P, 200, 540, lx, ly - 10, b1, w=10)
        if b1 > 0:
            P.circle(lx, ly - 10, 60 + 20 * ab, L.RED, 0.45 * b1 * ab, blur=20)
        P.pill("absorbe", lx, 700, 36, L.RED, window(t, c["absorbe"] - 0.1, c["escamas"] + 0.1, 0.25, 0.3), fill_a=0.1)
        # rayo 2: a la escama (se refleja)
        b2 = window(t, c["escamas"] - 0.1, c["f0"] + 0.1, 0.25, 0.3)
        hx, hy = 760, 990
        fin = prog(t, c["escamas"] - 0.1, c["escamas"] + 0.3)
        beam(P, 560, 540, lerp(560, hx, fin), lerp(540, hy, fin), b2, w=10)
        rf = prog(t, c["reflejan"] - 0.25, c["reflejan"] + 0.3)
        if rf > 0:
            beam(P, hx, hy, lerp(hx, 1060, rf), lerp(hy, 560, rf), b2 * rf, w=10)
            P.circle(hx, hy, 34, L.WHITE, 0.6 * b2 * pulse(t, c["reflejan"] - 0.1, 0.6), blur=12)
        P.pill("refleja", 900, 1150, 36, L.FG, window(t, c["reflejan"] - 0.1, c["f0"] + 0.1, 0.25, 0.3), fill_a=0.08)
        P.pill("como un espejo", 760, 640, 40, L.RED, window(t, c["espejo"] - 0.2, c["f0"] + 0.1, 0.3, 0.3), fill_a=0.12)
        P.text("piojo", lx, 1220, 32, L.GRAY, prog(t, c["l0"], c["l0"] + 0.4) * (1 - drop), face=C.FONT_BOLD)
        P.text("escama", hx, 1220, 32, L.GRAY, prog(t, c["l0"], c["l0"] + 0.4), face=C.FONT_BOLD)


def studies(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        base = 1130
        for k, (tit, sub, key) in enumerate((("estudio ligado", "a la empresa", "estudio"), ("estudio", "independiente", "otro"))):
            cx = 290 + k * 500
            ca = prog(t, c[key] - 0.2, c[key] + 0.3)
            if ca <= 0: continue
            with P.layer(ca):
                P.rect(cx - 220, 560, cx + 220, 1240, L.CARD, 0.6, radius=24)
                P.rect(cx - 220, 560, cx + 220, 1240, L.LINE, 1, stroke=3, radius=24)
                P.text(tit, cx, 630, 34, L.FG, 1, face=C.FONT_BOLD)
                P.text(sub, cx, 674, 30, L.GRAY, 1, face=C.FONT_SEMI)
                H = 330
                if k == 0:
                    g = prog(t, c["mitad"] - 0.2, c["mitad"] + 0.6)
                    P.rect(cx - 150, base - H, cx - 30, base, L.GRAY, 0.9, radius=8)
                    P.rect(cx + 30, base - H * lerp(1, 0.5, g), cx + 150, base, L.RED, 0.9, radius=8)
                    P.text("sin láser", cx - 90, base + 44, 26, L.GRAY, 1, face=C.FONT_SEMI)
                    P.text("con láser", cx + 90, base + 44, 26, L.RED, 1, face=C.FONT_SEMI)
                    P.text("tratamientos", cx, 740, 28, L.GRAY, 1, face=C.FONT_SEMI)
                    P.pill("la mitad", cx + 90, base - H * 0.5 - 50, 30, L.RED, g, fill_a=0.1)
                else:
                    g = prog(t, c["diferencia"] - 0.2, c["diferencia"] + 0.5)
                    h = H * 0.6
                    P.rect(cx - 150, base - h, cx - 30, base, L.GRAY, 0.9, radius=8)
                    P.rect(cx + 30, base - h * lerp(0.4, 1, g), cx + 150, base, L.FG, 0.9, radius=8)
                    P.text("sin láser", cx - 90, base + 44, 26, L.GRAY, 1, face=C.FONT_SEMI)
                    P.text("con láser", cx + 90, base + 44, 26, L.FG, 1, face=C.FONT_SEMI)
                    P.text("piojos", cx, 740, 28, L.GRAY, 1, face=C.FONT_SEMI)
                    P.pill("54 días", cx, 800, 32, L.FG, prog(t, c["d54"] - 0.2, c["d54"] + 0.3), fill_a=0.08)
                    P.pill("sin diferencia", cx, base - h - 50, 30, L.FG, g, fill_a=0.08)
        q = prog(t, c["discute"] - 0.4, c["discute"] + 0.2, out_back)
        if q > 0.02:
            P.circle(540, 900, 60 * clamp(q), L.BG, 1)
            P.circle(540, 900, 60 * clamp(q), L.RED, 1, stroke=5)
            P.text("?", 540, 932, 90 * clamp(q), L.RED, 1, face=C.FONT_BLACK)


# =============================================================== setup
def _sfx_zap(dur=0.35):
    sr = AU.SR; n = int(dur * sr); tt = np.arange(n) / sr
    fr = 2400 * np.exp(-tt * 9) + 300
    ph = 2 * np.pi * np.cumsum(fr) / sr
    y = np.sign(np.sin(ph)) * 0.4 + 0.6 * np.sin(ph)
    env = np.minimum(1, tt / 0.005) * np.exp(-tt * 10)
    return (y * env * 0.18).astype(np.float32)


def _sfx_bubbles(dur=1.6):
    sr = AU.SR; n = int(dur * sr); y = np.zeros(n, np.float32)
    rnd = np.random.default_rng(7)
    for k in range(14):
        st = int(rnd.uniform(0, dur - 0.1) * sr); L_ = int(0.06 * sr)
        tt = np.arange(L_) / sr; f = rnd.uniform(500, 1100)
        b = np.sin(2 * np.pi * (f + 4000 * tt) * tt) * np.exp(-tt * 60)
        y[st:st + L_] += (b * 0.12).astype(np.float32)
    return y


AU.SFX["zap"] = _sfx_zap
AU.SFX["bubbles"] = _sfx_bubbles


def setup(tl, data, episode):
    global TL, EP, CHUNKS, CUE
    TL, EP = tl, episode
    c = {}
    c["laser"] = T("hook", "láser"); c["nadando"] = T("hook", "nadando"); c["porque"] = T("hook", "por")
    c["p0"] = T("piojo"); c["blanco"] = T("piojo", "blanco"); c["pez"] = T("piojo", "pez")
    c["esto"] = T("piojo", "esto"); c["piojo"] = T("piojo", "piojo"); c["come"] = T("piojo", "come")
    c["j0"] = T("jaula"); c["miles"] = T("jaula", "miles"); c["multiplican"] = T("jaula", "multiplican")
    c["sacan"] = T("jaula", "sacan")
    c["h0"] = T("hoy"); c["quimicos"] = T("hoy", "químicos"); c["resistentes"] = T("hoy", "resistentes")
    c["sacandolos"] = T("hoy", "sacándolos"); c["lavarlos"] = T("hoy", "lavarlos"); c["tibia"] = T("hoy", "tibia")
    c["presion"] = T("hoy", "presión"); c["heridas"] = T("hoy", "heridas"); c["principal"] = T("hoy", "principal")
    c["r0"] = T("robot"); c["tocar"] = T("robot", "tocar"); c["camaras"] = T("robot", "cámaras")
    c["reconoce"] = T("robot", "reconoce"); c["dos"] = T("robot", "dos"); c["fotos"] = T("robot", "fotos")
    c["confirman"] = T("robot", "confirman")
    c["l0"] = T("laser"); c["piojo2"] = T("laser", "piojo"); c["absorbe"] = T("laser", "absorbe")
    c["escamas"] = T("laser", "escamas"); c["reflejan"] = T("laser", "reflejan"); c["espejo"] = T("laser", "espejo")
    c["f0"] = T("funciona"); c["estudio"] = T("funciona", "estudio"); c["mitad"] = T("funciona", "mitad")
    c["otro"] = T("funciona", "otro"); c["diferencia"] = T("funciona", "diferencia"); c["d54"] = T("funciona", "54")
    c["discute"] = T("funciona", "discute")
    c["c0"] = T("cierre"); c["come2"] = T("cierre", "come")
    c["e0"] = c["heridas"] - 0.15
    c["end"] = tl.duration
    CUE = c
    E = c["end"]
    # salmón en el mar: entra por la derecha (gancho) · se queda (zoom) · vuelve a entrar (cierre, loop)
    K["fx"] = [(0, 1150), (c["laser"], 720), (c["nadando"] + 0.6, 560), (c["p0"] + 0.4, 540), (c["j0"], 540),
               (c["c0"] - 0.01, 1150), (c["c0"] + 0.05, 1150), (E, 720 + (1150 - 720) * 0.02)]
    K["vx"] = [(0, 1100), (c["r0"] - 0.2, 1100), (c["r0"] + 0.6, 640), (c["reconoce"], 580), (c["confirman"] + 1, 520)]
    CHUNKS = tl.chunks(SUB.measure, max_words=4)


def scene_alpha(t):
    c = CUE
    return {
        "sea": max(window(t, -1, c["j0"] + 0.15, 0.01, FADE), window(t, c["c0"] - 0.15, c["end"] + 1, FADE, 0.01)),
        "cage": window(t, c["j0"] - 0.15, c["h0"] + 0.15, FADE, FADE),
        "today": window(t, c["h0"] - 0.15, c["r0"] + 0.15, FADE, FADE),
        "view": window(t, c["r0"] - 0.15, c["l0"] + 0.15, FADE, FADE),
        "light": window(t, c["l0"] - 0.15, c["f0"] + 0.15, FADE, FADE),
        "studies": window(t, c["f0"] - 0.15, c["c0"] + 0.15, FADE, FADE),
    }


def compose(P, t):
    al = scene_alpha(t)
    sea(P, t, al["sea"])
    cage(P, t, al["cage"])
    today(P, t, al["today"])
    viewfinder(P, t, al["view"])
    lightsc(P, t, al["light"])
    studies(P, t, al["studies"])


def draw_frame(P, t):
    c = CUE
    glow = 0.5 * pulse(t, c["laser"] - 0.1, 1.0) + 0.5 * pulse(t, c["reflejan"] - 0.1, 1.2) + 0.4 * pulse(t, c["piojo"] - 0.1, 1.2)
    L.background(P, t, glow=glow)
    compose(P, t)
    L.vignette(P, 0.5)
    header(P)
    L.sub_band(P)
    SUB.draw(P, CHUNKS, t, **L.SUB_COLORS)


def draw_cover(P, t=0.0):
    global COVER
    COVER = True
    tt = CUE["laser"] + 0.05
    L.background(P, 1.0, glow=0.6)
    with P.transform(0, 120, 1.0, cx=540, cy=900):
        sea(P, tt, 1.0)
    COVER = False
    l1, l2 = "ROBOTS CON LÁSER", "CONTRA PIOJOS DE SALMÓN"
    s1 = min(96, 96 * 940 / P.text_width(l1, 96, C.FONT_BLACK))
    s2 = min(80, 80 * 940 / P.text_width(l2, 80, C.FONT_BLACK))
    P.text(l1, 540, 500, s1, L.FG, 1, face=C.FONT_BLACK)
    P.text(l2, 540, 600, s2, L.RED, 1, face=C.FONT_BLACK)
    L.vignette(P, 0.4)
    header(P)


def sfx_cues(tl):
    c = CUE
    return [(0.0, "bubbles", 0.5), (c["laser"] - 0.05, "zap", 0.8), (c["porque"], "tick", 0.3),
            (c["blanco"], "whoosh", 0.3), (c["piojo"], "ding", 0.45), (c["come"], "thump", 0.4),
            (c["j0"], "whoosh", 0.3), (c["multiplican"], "pop", 0.35), (c["sacan"], "tick", 0.3),
            (c["h0"], "whoosh", 0.3), (c["resistentes"], "pop_low", 0.4), (c["sacandolos"], "bubbles", 0.4),
            (c["heridas"], "thump", 0.5),
            (c["r0"], "whoosh", 0.3), (c["reconoce"], "tick", 0.4), (c["dos"], "pop", 0.35), (c["fotos"], "pop", 0.35),
            (c["confirman"], "ding", 0.4),
            (c["l0"], "whoosh", 0.3), (c["piojo2"] - 0.15, "zap", 0.6), (c["escamas"], "zap", 0.5),
            (c["reflejan"], "ding", 0.5),
            (c["f0"], "whoosh", 0.3), (c["mitad"], "pop", 0.4), (c["diferencia"], "pop_low", 0.4), (c["discute"], "tick", 0.35),
            (c["c0"], "bubbles", 0.4), (c["come2"], "swell", 0.3)]


def music_kw(tl):
    c = CUE
    return {"arp_from": c["r0"], "pulse": (c["l0"], c["f0"]), "quiet": [(c["h0"] + 5, c["r0"])]}
