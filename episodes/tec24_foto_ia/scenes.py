"""Escenas — «¿Cómo se sabe si una foto la hizo una IA?» (stheq.ia, motion graphics).

Hilo visual: dos fotos casi iguales con un «?» → una mano de seis dedos y un letrero sin sentido que se corrigen →
100 intentos: 62 aciertos frente a la moneda (50) → una lupa entra en la foto → la foto se vuelve píxeles: cambios de
±1 que no se ven y un escáner que revela un patrón rojo escondido, que sigue ahí tras un filtro → un archivo con sello
firmado («creada con IA») que se rompe si alguien altera la imagen → una captura de pantalla que copia la foto sin el
sello; un generador sin marca; «sin marca ≠ real» → las dos fotos; el escáner revela el patrón en una (loop).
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


def poly(P, pts, rgb, a=1.0, stroke=None):
    if a <= 0: return
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]: p.lineTo(*q)
    p.close()
    P.c.drawPath(p, paint(rgb, a, stroke))


def g(v):  # gris
    return (v, v, v)


def check(P, x, y, s, rgb, a, w=8):
    P.line(x - s * 0.5, y, x - s * 0.12, y + s * 0.38, rgb, a, w=w)
    P.line(x - s * 0.12, y + s * 0.38, x + s * 0.55, y - s * 0.4, rgb, a, w=w)


def cross(P, x, y, s, rgb, a, w=8):
    P.line(x - s / 2, y - s / 2, x + s / 2, y + s / 2, rgb, a, w=w)
    P.line(x - s / 2, y + s / 2, x + s / 2, y - s / 2, rgb, a, w=w)


# =============================================================== la foto (paisaje dibujado)
# Patrón escondido (coordenadas relativas 0..1): una cuadrícula irregular de puntos.
_rng = np.random.default_rng(24)
WM = [(x, y) for x, y in _rng.uniform(0.06, 0.94, (46, 2))]


def photo(P, x0, y0, w, h, var=0, a=1.0, wm=0.0, scan=None, frame=True):
    """Paisaje: cielo, sol, montañas, lago. var=1 cambia levemente la composición. wm: patrón rojo revelado."""
    if a <= 0: return
    x1, y1 = x0 + w, y0 + h
    with P.layer(a):
        if frame:
            P.rect(x0 - 12, y0 - 12, x1 + 12, y1 + 12, L.FG, 1, radius=10)
        with P.clip_rect(x0, y0, x1, y1):
            sh = skia.GradientShader.MakeLinear([(x0, y0), (x0, y0 + h * 0.62)],
                                                [color4(g(0.78)), color4(g(0.42))])
            P.c.drawRect(skia.Rect(x0, y0, x1, y1), skia.Paint(Shader=sh, AntiAlias=True))
            sx = x0 + w * (0.68 if var == 0 else 0.34); sy = y0 + h * (0.26 if var == 0 else 0.3)
            P.circle(sx, sy, w * 0.11, g(0.97), 1)
            P.circle(sx, sy, w * 0.2, g(0.97), 0.25, blur=w * 0.06)
            # montañas
            poly(P, [(x0, y0 + h * 0.6), (x0 + w * 0.22, y0 + h * 0.36), (x0 + w * 0.42, y0 + h * 0.52),
                     (x0 + w * 0.62, y0 + h * 0.3), (x0 + w * 0.86, y0 + h * 0.5), (x1, y0 + h * 0.42),
                     (x1, y0 + h * 0.66), (x0, y0 + h * 0.66)], g(0.3))
            poly(P, [(x0, y0 + h * 0.66), (x0 + w * 0.3, y0 + h * 0.5), (x0 + w * 0.55, y0 + h * 0.62),
                     (x0 + w * 0.78, y0 + h * 0.54), (x1, y0 + h * 0.64), (x1, y0 + h * 0.68),
                     (x0, y0 + h * 0.68)], g(0.18))
            # nieve en la cumbre
            poly(P, [(x0 + w * 0.62, y0 + h * 0.3), (x0 + w * 0.57, y0 + h * 0.36), (x0 + w * 0.6, y0 + h * 0.35),
                     (x0 + w * 0.63, y0 + h * 0.37), (x0 + w * 0.67, y0 + h * 0.34)], g(0.9))
            # lago
            P.rect(x0, y0 + h * 0.68, x1, y1, g(0.22), 1)
            for k in range(7):
                yy = y0 + h * (0.72 + k * 0.04)
                ww = w * (0.18 - k * 0.015)
                P.line(sx - ww, yy, sx + ww, yy, g(0.75), 0.55 - k * 0.06, w=max(2, h * 0.008))
            # árbol en la orilla
            tx = x0 + w * (0.16 if var == 0 else 0.82)
            poly(P, [(tx, y0 + h * 0.5), (tx - w * 0.07, y0 + h * 0.7), (tx + w * 0.07, y0 + h * 0.7)], g(0.08))
            P.rect(tx - w * 0.012, y0 + h * 0.69, tx + w * 0.012, y0 + h * 0.74, g(0.08), 1)
            if wm > 0:
                for (u, v) in WM:
                    P.circle(x0 + u * w, y0 + v * h, max(3, w * 0.014), L.RED, wm)
                    P.circle(x0 + u * w, y0 + v * h, max(6, w * 0.03), L.RED, 0.25 * wm, blur=4)
            if scan is not None and 0 < scan < 1:
                yy = y0 + scan * h
                P.rect(x0, yy - h * 0.12, x1, yy, L.RED, 0.10)
                P.line(x0, yy, x1, yy, L.RED, 1, w=4, glow=True)


PA = (95, 610, 400, 520)   # x0, y0, w, h
PB = (585, 610, 400, 520)


def two_photos(P, a, wmB=0.0, scan=None, labels=1.0):
    photo(P, *PA, var=0, a=a, scan=scan)
    photo(P, *PB, var=1, a=a, wm=wmB, scan=scan)
    if labels > 0:
        P.text("A", PA[0] + PA[2] / 2, 1215, 48, L.FG, a * labels, face=C.FONT_BLACK)
        P.text("B", PB[0] + PB[2] / 2, 1215, 48, L.FG, a * labels, face=C.FONT_BLACK)


# =============================================================== 1 · hook
def hook_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        two_photos(P, 1)
        P.pill("una es IA", 540, 530, 30, L.RED, 1)
        qbadge(P, 540, 870, prog(t, c["cual"] - 0.15, c["cual"] + 0.35), 50)


# =============================================================== 2 · los errores de antes
def hand(P, cx, cy, s, fingers6, a):
    """Mano abierta; fingers6 ∈ [0,1]: 1 = seis dedos (el sexto se encoge al corregirse)."""
    col = L.SKIN
    P.rect(cx - 95 * s, cy - 60 * s, cx + 95 * s, cy + 120 * s, col, a, radius=60 * s)
    P.rect(cx - 70 * s, cy + 80 * s, cx + 70 * s, cy + 200 * s, col, a, radius=24 * s)
    n = 4 + fingers6
    for k in range(5):
        if k == 4 and fingers6 <= 0.02: break
        u = k / max(1, n - 1)
        x = cx + lerp(-78, lerp(78, 100, fingers6), u) * s
        ln = (150 - 18 * abs(k - 1.5)) * s
        if k == 4:
            ln *= fingers6
        P.line(x, cy - 40 * s, x + (k - 2) * 6 * s, cy - 40 * s - ln, col, a, w=lerp(36, 30, fingers6) * s)
    # pulgar
    P.line(cx - 80 * s, cy + 40 * s, cx - 170 * s, cy - 40 * s, col, a, w=40 * s)


def eyes_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        fix = prog(t, c["raros"] - 0.2, c["raros"] + 0.6, in_out_cubic)
        ha = prog(t, c["o0"] - 0.1, c["o0"] + 0.5)
        hand(P, 300, 900, 1.15, 1 - fix, ha)
        # aviso sobre el dedo de más
        ea = prog(t, c["seis"] - 0.1, c["seis"] + 0.3) * (1 - fix)
        P.circle(415, 700, 70, L.RED, ea, stroke=6)
        P.text("6", 415, 600, 56, L.RED, ea, face=C.FONT_BLACK)
        # letrero
        la = prog(t, c["letras"] - 0.15, c["letras"] + 0.3)
        P.rect(600, 640, 990, 820, L.CARD, la, radius=14)
        P.rect(600, 640, 990, 820, L.FG, la * 0.8, stroke=4, radius=14)
        P.line(700, 820, 700, 1150, L.GRAY, la, w=10); P.line(890, 820, 890, 1150, L.GRAY, la, w=10)
        P.text("CAEF ABRTIO", 795, 750, 52, L.RED, la * (1 - fix), face=C.FONT_BLACK)
        P.text("CAFÉ ABIERTO", 795, 750, 46, L.FG, la * fix, face=C.FONT_BLACK)
        ok = prog(t, c["raros"] + 0.3, c["raros"] + 0.7)
        check(P, 300, 1250, 60, L.FG, ok); check(P, 795, 1250, 60, L.FG, ok)


# =============================================================== 3 · 62 de cada 100
GX0, GY0, CELL = 150, 600, 42


def data_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        appear = prog(t, c["microsoft"] - 0.1, c["adivinar"] + 0.2, lambda x: x)
        judge = prog(t, c["acertaron"], c["n62"] + 0.4, lambda x: x)
        rng = np.random.default_rng(7)
        wrong = set(rng.choice(100, 38, replace=False).tolist())
        for i in range(100):
            r, q = divmod(i, 10)
            x, y = GX0 + q * CELL, GY0 + r * CELL
            ai = clamp(appear * 100 - i * 0.92)
            if ai <= 0: continue
            col = L.FG
            if judge * 100 > i:
                col = L.RED if i in wrong else L.FG
            P.circle(x, y, 13 * out_back(ai), col if judge * 100 > i else L.GRAY, ai)
        P.pill("+12.500 personas", GX0 + 4.5 * CELL, GY0 - 70, 28, L.FG,
               prog(t, c["doce"] - 0.1, c["doce"] + 0.3))
        # cifra grande
        na = prog(t, c["n62"] - 0.1, c["n62"] + 0.3)
        P.text("62", 790, 820, 210, L.FG, na, face=C.FONT_BLACK)
        P.text("de cada 100", 790, 885, 36, L.GRAY, na, face=C.FONT_SEMI)
        # barra 0–100: moneda (50) vs personas (62)
        ba = prog(t, c["moneda"] - 0.2, c["moneda"] + 0.3)
        bx0, bx1, by = 150, 930, 1150
        if ba > 0:
            P.line(bx0, by, bx1, by, L.DIM, ba, w=14)
            P.text("0", bx0, by + 60, 28, L.GRAY, ba); P.text("100", bx1, by + 60, 28, L.GRAY, ba)
            x50 = lerp(bx0, bx1, 0.5); x62 = lerp(bx0, bx1, 0.62)
            fa = prog(t, c["n50"] - 0.1, c["n50"] + 0.5)
            P.line(bx0, by, lerp(bx0, x50, fa), by, L.GRAY, ba, w=14)
            # moneda girando sobre el 50
            spin = abs(math.cos((t - c["moneda"]) * 9)) if t < c["n50"] + 0.3 else 1.0
            P.c.save(); P.c.translate(x50, by - 90); P.c.scale(max(0.08, spin), 1)
            P.circle(0, 0, 44, L.GRAY, ba); P.circle(0, 0, 34, L.DIM, ba, stroke=4)
            P.text("50", 0, 13, 36, L.BG, ba, face=C.FONT_BLACK)
            P.c.restore()
            pa = ba * prog(t, c["n50"] + 0.2, c["n50"] + 0.7)
            P.line(x62, by - 30, x62, by + 30, L.FG, pa, w=6)
            P.text("62", x62 + 60, by - 38, 40, L.FG, pa, face=C.FONT_BLACK)


# =============================================================== 4 · ¿dónde buscar? En la foto
def lens(P, x, y, r, a):
    P.circle(x, y, r, L.FG, a, stroke=10)
    P.line(x + r * 0.72, y + r * 0.72, x + r * 1.45, y + r * 1.45, L.FG, a, w=22)


def turn_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        z = prog(t, c["foto"] - 0.3, c["g_end"] + 0.1, in_out_cubic)
        cx, cy = PB[0] + PB[2] / 2, PB[1] + PB[3] / 2
        with P.transform(0, 0, 1 + 1.4 * z, cx=cx, cy=cy):
            two_photos(P, 1 - 0.6 * z, labels=1 - z)
        u = prog(t, c["donde"] - 0.4, c["foto"], in_out_cubic)
        lx = lerp(270, cx - 30, u); ly = lerp(1000, cy - 20, u) + 20 * math.sin(t * 3) * (1 - u)
        lens(P, lx, ly, lerp(90, 150, z), 1 - z)


# =============================================================== 5 · marca de agua en los píxeles
N = 8; MX0, MY0, MS = 160, 540, 95
WMC = {(1, 1), (1, 4), (2, 6), (3, 2), (4, 5), (5, 1), (5, 3), (6, 6), (6, 4), (2, 3)}


def cell_val(i, j):
    """Valor de gris (0–255) de un píxel ampliado: cielo claro arriba, montaña oscura abajo."""
    v = 205 - i * 20 - 6 * math.sin(j * 1.3 + i)
    if i >= 4 and 2 <= j <= 5: v -= 40
    return int(clamp(v / 255) * 255)


def mark_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        ga = prog(t, c["m0"] - 0.2, c["m0"] + 0.4)
        nums = prog(t, c["cambios"] - 0.1, c["cambios"] + 0.4) * (1 - prog(t, c["programa"] - 0.1, c["programa"] + 0.3))
        plus = prog(t, c["pixeles"] - 0.1, c["pixeles"] + 0.4)
        scan = prog(t, c["programa"], c["lee"] + 0.5, lambda x: x)
        filt = prog(t, c["resistir"] - 0.1, c["resistir"] + 0.5, in_out_cubic)
        for i in range(N):
            for j in range(N):
                v = cell_val(i, j)
                if filt > 0:  # filtro: más contraste y un tono distinto
                    v = int(clamp((v / 255 - 0.5) * (1 + 0.6 * filt) + 0.5 + 0.08 * filt) * 255)
                x, y = MX0 + j * MS, MY0 + i * MS
                ai = ga * clamp(ga * 2.5 - (i + j) * 0.08)
                P.rect(x + 3, y + 3, x + MS - 3, y + MS - 3, g(v / 255), ai, radius=6)
                if (i, j) in WMC:
                    tc = L.BG if v > 120 else L.FG
                    if nums > 0:
                        P.text(str(v + (1 if plus > 0.5 else 0)), x + MS / 2, y + MS / 2 + 12, 32,
                               L.RED if plus > 0.5 else tc, nums, face=C.FONT_MONO_B)
                    found = clamp((scan * (N + 1) - i) * 1.5)
                    if found > 0:
                        P.rect(x + 3, y + 3, x + MS - 3, y + MS - 3, L.RED, 0.85 * found, stroke=6, radius=6)
                        P.rect(x + 3, y + 3, x + MS - 3, y + MS - 3, L.RED, 0.25 * found, radius=6)
        if 0 < scan < 1:
            yy = MY0 + scan * N * MS
            P.line(MX0 - 20, yy, MX0 + N * MS + 20, yy, L.RED, 1, w=5, glow=True)
        P.pill("+1", 540, 500, 30, L.RED, plus * nums)
        P.pill("SynthID", 540, 500, 30, L.FG, prog(t, c["synthid"] - 0.1, c["synthid"] + 0.3))


# =============================================================== 6 · el sello firmado
def file_card(P, x0, y0, w, a, seal=1.0, broken=0.0, stroke=0.0, sealed_box=True):
    h = w * 1.25
    if a <= 0: return
    with P.layer(a):
        P.rect(x0, y0, x0 + w, y0 + h, L.CARD, 1, radius=18)
        P.rect(x0, y0, x0 + w, y0 + h, L.GRAY, 0.8, stroke=4, radius=18)
        pw = w - 60
        photo(P, x0 + 30, y0 + 30, pw, pw * 0.7, var=1, a=1, frame=False)
        if stroke > 0:  # alguien la altera: un trazo encima
            P.line(x0 + 60, y0 + 30 + pw * 0.55, lerp(x0 + 60, x0 + pw, stroke), y0 + 30 + pw * 0.2,
                   L.FG, 1, w=w * 0.04)
        ly = y0 + 30 + pw * 0.7 + 30
        if sealed_box:
            fs = w * 0.055
            P.text("creada con: generador de IA", x0 + 30, ly + fs, fs, L.FG, seal, face=C.FONT_SEMI, align="left")
            P.line(x0 + 30, ly + fs * 2.3, x0 + w * 0.62, ly + fs * 2.3, L.DIM, seal, w=fs * 0.5)
            P.line(x0 + 30, ly + fs * 3.6, x0 + w * 0.5, ly + fs * 3.6, L.DIM, seal, w=fs * 0.5)
        # sello
        sx, sy, sr = x0 + w - w * 0.17, y0 + h - w * 0.17, w * 0.11
        if seal > 0:
            s = out_back(clamp(seal))
            col = L.RED if broken < 0.5 else L.GRAY
            P.circle(sx, sy, sr * s, col, seal)
            P.circle(sx, sy, sr * 0.78 * s, L.BG, 0.5 * seal, stroke=3)
            if broken < 0.5:
                check(P, sx, sy, sr * 0.9 * s, L.FG, seal, w=sr * 0.16)
            else:
                cross(P, sx, sy, sr * 0.8, L.FG, seal, w=sr * 0.16)
                P.line(sx - sr * 1.3, sy - sr * 0.2, sx + sr * 1.3, sy + sr * 0.3, L.RED, seal, w=5)
        elif sealed_box is False:
            pass


def seal_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        ca = prog(t, c["s0"] - 0.2, c["s0"] + 0.4)
        sa = prog(t, c["sello"] - 0.1, c["sello"] + 0.4)
        tx = prog(t, c["anota"] - 0.1, c["anota"] + 0.4)
        st = prog(t, c["altera"] - 0.1, c["altera"] + 0.6, in_out_cubic)
        br = 1.0 if t > c["calzar"] - 0.05 else 0.0
        with P.transform(0, 30 * (1 - ca), 1):
            file_card(P, 260, 530, 560, ca, seal=sa, broken=br, stroke=st, sealed_box=True)
        # la línea de texto aparece con «anota»
        if tx < 1:
            P.rect(285, 935, 800, 1070, L.CARD, ca * (1 - tx))
        P.pill("firma ✓" if False else "firma válida", 540, 1290, 28, L.FG, sa * (1 - br))
        P.pill("no calza", 540, 1290, 28, L.RED, br)


# =============================================================== 7 · los límites
def brackets(P, x0, y0, x1, y1, a, ln=60):
    for (x, y, dx, dy) in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
        P.line(x, y, x + dx * ln, y, L.FG, a, w=8); P.line(x, y, x, y + dy * ln, L.FG, a, w=8)


def limit_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        ph1 = 1 - prog(t, c["todas"] - 0.35, c["todas"] + 0.05)
        ph2 = prog(t, c["todas"] - 0.1, c["todas"] + 0.3)
        if ph1 > 0:
            with P.layer(ph1):
                file_card(P, 80, 600, 400, 1, seal=1)
                ba = prog(t, c["captura"] - 0.2, c["captura"] + 0.3)
                brackets(P, 60, 580, 500, 1120, ba * (1 - prog(t, c["borra"], c["borra"] + 0.4)))
                P.rect(0, 0, C.W, C.H, L.FG, 0.35 * pulse(t, c["captura"] + 0.25, 0.35))
                ca = prog(t, c["borra"] - 0.25, c["borra"] + 0.35)
                P.arrow(510, 860, 570, 860, L.GRAY, ca, w=6, head=20)
                with P.transform(40 * (1 - ca), 0, 1):
                    file_card(P, 600, 600, 400, ca, seal=0, sealed_box=False)
                    P.circle(600 + 400 - 68, 600 + 500 - 68, 44, L.GRAY, ca, stroke=4)
                    P.pill("sin sello", 800, 1180, 26, L.RED, ca)
        if ph2 > 0:
            with P.layer(ph2):
                # generador sin marca → foto → escáner: nada
                P.rect(120, 640, 400, 860, L.CARD, 1, radius=20)
                P.rect(120, 640, 400, 860, L.GRAY, 1, stroke=4, radius=20)
                P.text("IA", 260, 780, 90, L.FG, 1, face=C.FONT_BLACK)
                P.arrow(420, 750, 540, 750, L.GRAY, 1, w=6, head=22)
                sc = prog(t, c["encuentres"] - 0.3, c["encuentres"] + 0.9, lambda x: x)
                photo(P, 570, 600, 380, 300, var=0, a=1, scan=sc)
                ra = prog(t, c["encuentres"] + 0.6, c["encuentres"] + 1.0)
                P.pill("sin marca", 760, 990, 30, L.GRAY, ra)
                qa = prog(t, c["prueba"] - 0.1, c["prueba"] + 0.3)
                P.text("≠  real", 540, 1170, 110, L.RED, qa, face=C.FONT_BLACK)


# =============================================================== 8 · cierre
def close_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        sc = prog(t, c["kojos"] - 0.2, c["respuesta"], lambda x: x)
        wm = prog(t, c["respuesta"] - 0.1, c["respuesta"] + 0.5) * (1 - prog(t, c["end"] - 1.2, c["end"] - 0.4))
        two_photos(P, 1, wmB=wm, scan=sc if sc < 1 else None)
        P.pill("una es IA", 540, 530, 30, L.RED, 1)
        qa = prog(t, c["k0"] - 0.1, c["k0"] + 0.3) * (1 - prog(t, c["kojos"], c["kojos"] + 0.3)) \
            + prog(t, c["end"] - 0.6, c["end"] - 0.1)
        qbadge(P, 540, 870, clamp(qa), 50)


# =============================================================== setup
def setup(tl, data, episode):
    global TL, EP, CHUNKS, CUE
    TL, EP = tl, episode
    c = {}
    c["cual"] = T("hook", "Cuál")
    c["o0"] = T("ojo"); c["seis"] = T("ojo", "seis"); c["letras"] = T("ojo", "letras"); c["raros"] = T("ojo", "raros")
    c["d0"] = T("dato"); c["microsoft"] = T("dato", "Microsoft"); c["doce"] = T("dato", "doce")
    c["adivinar"] = T("dato", "adivinar"); c["acertaron"] = T("dato", "Acertaron"); c["n62"] = T("dato", "62")
    c["moneda"] = T("dato", "moneda"); c["n50"] = T("dato", "50")
    c["g0"] = T("giro"); c["donde"] = T("giro", "dónde"); c["foto"] = T("giro", "foto"); c["g_end"] = T("marca")
    c["m0"] = T("marca"); c["cambios"] = T("marca", "cambios"); c["pixeles"] = T("marca", "píxeles")
    c["programa"] = T("marca", "programa"); c["lee"] = T("marca", "lee"); c["synthid"] = T("marca", "SynthID")
    c["resistir"] = T("marca", "resistir")
    c["s0"] = T("sello"); c["sello"] = T("sello", "sello"); c["anota"] = T("sello", "anota")
    c["altera"] = T("sello", "altera"); c["calzar"] = T("sello", "calzar")
    c["l0"] = T("limite"); c["captura"] = T("limite", "captura"); c["borra"] = T("limite", "borra")
    c["todas"] = T("limite", "todas"); c["encuentres"] = T("limite", "encuentres"); c["prueba"] = T("limite", "prueba")
    c["k0"] = T("cierre"); c["kojos"] = T("cierre", "ojos"); c["respuesta"] = T("cierre", "respuesta")
    c["end"] = tl.duration
    CUE = c
    CHUNKS = tl.chunks(SUB.measure, max_words=4)


def scene_alpha(t):
    c = CUE
    return {
        "hook": window(t, -1, c["o0"] + 0.15, 0.01, FADE),
        "eyes": window(t, c["o0"] - 0.15, c["d0"] + 0.15, FADE, FADE),
        "data": window(t, c["d0"] - 0.15, c["g0"] + 0.15, FADE, FADE),
        "turn": window(t, c["g0"] - 0.15, c["m0"] + 0.15, FADE, FADE),
        "mark": window(t, c["m0"] - 0.15, c["s0"] + 0.15, FADE, FADE),
        "seal": window(t, c["s0"] - 0.15, c["l0"] + 0.15, FADE, FADE),
        "limit": window(t, c["l0"] - 0.15, c["k0"] + 0.15, FADE, FADE),
        "close": window(t, c["k0"] - 0.15, c["end"] + 1, FADE, 0.01),
    }


def compose(P, t):
    al = scene_alpha(t)
    hook_scene(P, t, al["hook"])
    eyes_scene(P, t, al["eyes"])
    data_scene(P, t, al["data"])
    turn_scene(P, t, al["turn"])
    mark_scene(P, t, al["mark"])
    seal_scene(P, t, al["seal"])
    limit_scene(P, t, al["limit"])
    close_scene(P, t, al["close"])


def draw_frame(P, t):
    c = CUE
    glow = 0.5 * pulse(t, c["n50"] - 0.1, 1.2) + 0.5 * pulse(t, c["lee"] - 0.1, 1.2) \
        + 0.5 * pulse(t, c["respuesta"] - 0.1, 1.2)
    L.background(P, t, glow=glow)
    compose(P, t)
    L.vignette(P, 0.5)
    header(P)
    L.sub_band(P)
    SUB.draw(P, CHUNKS, t, **L.SUB_COLORS)


def draw_cover(P, t=0.0):
    L.background(P, 1.0, glow=0.6)
    with P.transform(0, 170, 0.92, cx=540, cy=900):
        two_photos(P, 1)
        qbadge(P, 540, 870, 1.0, 60)
    lines = ["¿FOTO REAL", "O HECHA", "CON IA?"]
    s1 = min(110, min(110 * 900 / P.text_width(l, 110, C.FONT_BLACK) for l in lines))
    for k, l in enumerate(lines):
        P.text(l, 540, 470 + k * 118, s1, L.RED if k == 2 else L.FG, 1, face=C.FONT_BLACK)
    L.vignette(P, 0.4)
    header(P)


def sfx_cues(tl):
    c = CUE
    return [(c["cual"], "pop_low", 0.3),
            (c["o0"], "whoosh", 0.25), (c["seis"], "pop", 0.3), (c["letras"], "tick", 0.25), (c["raros"], "ding", 0.25),
            (c["d0"], "whoosh_down", 0.25), (c["n62"], "pop", 0.3), (c["moneda"], "tick", 0.3), (c["n50"], "ding", 0.4),
            (c["g0"], "whoosh", 0.25), (c["foto"], "swell", 0.35),
            (c["pixeles"], "pop", 0.25), (c["programa"], "riser", 0.25), (c["lee"], "ding", 0.35),
            (c["s0"], "whoosh_down", 0.25), (c["sello"], "pop", 0.3), (c["calzar"], "thump", 0.35),
            (c["l0"], "whoosh", 0.25), (c["captura"] + 0.25, "tick", 0.35), (c["prueba"], "thump", 0.3),
            (c["k0"], "whoosh_down", 0.3), (c["respuesta"], "swell", 0.4)]


def music_kw(tl):
    c = CUE
    return {"arp_from": c["g0"], "pulse": (c["m0"], c["s0"]), "quiet": [(c["d0"] + 0.3, c["n50"])]}
