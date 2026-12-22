"""Escenas — «¿Por qué a la IA le cuesta contar las erres?» (stheq.ia, motion graphics).

Hilo visual: la palabra FERROCARRIL en fichas y una lupa que la recorre → STRAWBERRY y la respuesta equivocada →
lo que la IA sí hace vs contar → ojo (tú) y chip (IA) ante las mismas fichas → una cuchilla separa fer|roc|arr|il →
cada trozo gira y se vuelve número, y cae al chip → libro y su código de barras → fichas sueltas: las cuatro erres
son el mismo 428 y se cuentan → chat strawberry/cranberry → letras arriba, números abajo → vuelve la palabra (loop).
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
from reelforge.ease import clamp, lerp, lerp_c, prog, window, pulse, out_cubic, out_back, in_out_cubic
from reelforge import marca as L

HERE = Path(__file__).resolve().parent
TL = None; EP = {}; CUE = {}; CHUNKS = []
_IMG = {}
FADE = 0.35

EXP = json.loads((HERE / "experiment.json").read_text())["o200k_base"]
WORD = "FERROCARRIL"
CHUNK = [t.upper() for t in EXP["palabra"]["trozos"]]      # FER ROC ARR IL
IDS = EXP["palabra"]["ids"]
LIDS = EXP["deletreada"]["ids"]
GROUP = [g for g, s in enumerate(CHUNK) for _ in s]
RPOS = [i for i, ch in enumerate(WORD) if ch == "R"]
assert "".join(CHUNK) == WORD and len(LIDS) == 11 and len({LIDS[i] for i in RPOS}) == 1 and len(RPOS) == 4

TW, TG, TH = 74, 6, 112      # ficha: ancho, separación, alto
Y0 = 800                     # altura de la palabra en el gancho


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
def tile_x(i, n=11, w=TW, g=TG, spread=0.0):
    """Centro x de la ficha i; `spread` separa los cuatro trozos."""
    x = 540 - (n * w + (n - 1) * g) / 2 + i * (w + g) + w / 2
    if spread: x += (GROUP[i] - 1.5) * 30 * spread
    return x


def tile(P, x, y, ch, a=1.0, red=0.0, s=1.0, w=TW, h=TH, fs=66):
    """Ficha de letra; red (0..1) la enciende."""
    if a <= 0 or s <= 0: return
    w, h, fs = w * s, h * s, fs * s
    P.rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2, lerp_c(L.CARD, L.RED, red), a, radius=12 * s)
    P.rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2, lerp_c(L.GRAY, L.RED, red), a, stroke=3, radius=12 * s)
    P.text(ch, x, y + fs * 0.36, fs, L.FG, a, face=C.FONT_BLACK)


def magnifier(P, x, y, r=78, a=1.0):
    if a <= 0: return
    P.line(x + r * 0.72, y + r * 0.72, x + r * 1.55, y + r * 1.55, L.BG, 0.8 * a, w=30)
    P.line(x + r * 0.72, y + r * 0.72, x + r * 1.55, y + r * 1.55, L.FG, a, w=18)
    P.circle(x, y, r, L.FG, 0.08 * a)
    P.circle(x, y, r, L.FG, a, stroke=9)


def bubble(P, x0, y0, x1, y1, a=1.0, user=False, rgb=None):
    """Globo de chat: del usuario (a la derecha, relleno) o de la IA (a la izquierda, contorno)."""
    if a <= 0: return
    P.rect(x0, y0, x1, y1, L.LINE if user else L.BG, a, radius=34)
    P.rect(x0, y0, x1, y1, rgb or (L.LINE if user else L.GRAY), a, stroke=3, radius=34)


def cross(P, x, y, s, a=1.0, w=11):
    if a <= 0: return
    P.line(x - s, y - s, x + s, y + s, L.RED, a, w=w); P.line(x - s, y + s, x + s, y - s, L.RED, a, w=w)


def check(P, x, y, s, a=1.0, w=11, frac=1.0):
    if a <= 0: return
    P.line(x - s, y, x - s * 0.25, y + s * 0.75, L.FG, a, w=w, frac=clamp(frac * 2))
    if frac > 0.5: P.line(x - s * 0.25, y + s * 0.75, x + s, y - s * 0.75, L.FG, a, w=w, frac=clamp(frac * 2 - 1))


def eye(P, x, y, s=1.0, a=1.0, look=0.0):
    if a <= 0: return
    p = skia.Path()
    p.moveTo(x - 80 * s, y); p.quadTo(x, y - 84 * s, x + 80 * s, y); p.quadTo(x, y + 84 * s, x - 80 * s, y); p.close()
    P.c.drawPath(p, paint(L.BG, a)); P.c.drawPath(p, paint(L.FG, a, 6 * s))
    P.circle(x + look * 26 * s, y, 24 * s, L.FG, a); P.circle(x + look * 26 * s, y, 10 * s, L.BG, a)


def chip(P, x, y, s=1.0, a=1.0, glow=0.0, t=0.0):
    """La IA: un chip con una red que late."""
    if a <= 0: return
    r = 92 * s
    for k in range(5):
        d = (k - 2) * 34 * s
        for sx, sy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if sx: P.line(x + sx * r, y + d, x + sx * (r + 24 * s), y + d, L.GRAY, a, w=6 * s)
            else: P.line(x + d, y + sy * r, x + d, y + sy * (r + 24 * s), L.GRAY, a, w=6 * s)
    if glow > 0: P.rect(x - r, y - r, x + r, y + r, L.RED, 0.5 * glow * a, radius=20 * s, blur=24)
    P.rect(x - r, y - r, x + r, y + r, L.CARD, a, radius=20 * s)
    P.rect(x - r, y - r, x + r, y + r, lerp_c(L.FG, L.RED, glow), a, stroke=5 * s, radius=20 * s)
    cols = [[(-46, d) for d in (-40, 0, 40)], [(0, d) for d in (-52, -17, 17, 52)], [(46, d) for d in (-22, 22)]]
    for A, B in zip(cols, cols[1:]):
        for (ax, ay) in A:
            for (bx, by) in B: P.line(x + ax * s, y + ay * s, x + bx * s, y + by * s, L.GRAY, 0.45 * a, w=2 * s)
    for ci, col in enumerate(cols):
        for (ax, ay) in col:
            P.circle(x + ax * s, y + ay * s, 9 * s, L.FG, a * (0.6 + 0.4 * math.sin(t * 4 - ci * 1.2 + ay)))


def number_card(P, g, y, a=1.0, sy=1.0, hot=0.0, num=True):
    """Bloque del trozo g (ocupa el ancho de sus fichas ya separadas)."""
    if a <= 0 or sy <= 0.01: return
    idx = [i for i in range(11) if GROUP[i] == g]
    x0 = tile_x(idx[0], spread=1) - TW / 2; x1 = tile_x(idx[-1], spread=1) + TW / 2
    h = (TH / 2 + 8) * sy; xc = (x0 + x1) / 2
    P.rect(x0, y - h, x1, y + h, lerp_c(L.CARD, L.RED, 0.45 * hot), a, radius=14)
    P.rect(x0, y - h, x1, y + h, L.RED, a, stroke=4, radius=14)
    if num:
        P.c.save(); P.c.translate(xc, y); P.c.scale(1, sy); P.c.translate(-xc, -y)
        P.text(str(IDS[g]), xc, y + 22, 60, L.FG, a, face=C.FONT_BLACK)
        P.c.restore()


def number_center(g):
    idx = [i for i in range(11) if GROUP[i] == g]
    return (tile_x(idx[0], spread=1) + tile_x(idx[-1], spread=1)) / 2


# =============================================================== 1 · gancho
def hook_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        u = in_out_cubic(clamp((t + 0.35) / (c["ferro_end"] + 0.35)))
        mxx = lerp(120, 885, u) if u < 1 else 505 + 380 * math.cos((t - c["ferro_end"]) * 1.5); gone = prog(t, c["caer"] - 0.4, c["caer"])
        for i, ch in enumerate(WORD):
            x = tile_x(i)
            near = clamp(1 - abs(x - mxx) / 100) * (1 - gone)
            wob = 5 * math.sin(t * 2.2 + i * 0.55)
            tile(P, x, Y0 + wob - 16 * near, ch, 1, s=1 + 0.16 * near)
        magnifier(P, mxx, Y0 - 6, 84, 1 - gone)
        q = 1 - gone
        qs = 1 + 0.07 * math.sin(t * 5)
        P.text("¿Cuántas R?", 540, 610, 84 * (0.97 + 0.03 * qs), L.RED, q, face=C.FONT_BLACK)
        # la IA piensa… y duda
        k = prog(t, c["caer"] - 0.2, c["caer"] + 0.35, out_back)
        if k > 0:
            sh = 9 * math.sin(t * 38) * pulse(t, c["gpt"], 0.7)
            chip(P, 300 + sh, 1100, 0.95 * k, clamp(k), glow=pulse(t, c["gpt"] - 0.05, 1.6), t=t)
            bubble(P, 450, 1030, 850, 1170, clamp(k))
            ans = prog(t, c["gpt"], c["gpt"] + 0.25)
            for d in range(3):
                P.circle(575 + d * 75, 1100 - 14 * max(0, math.sin(t * 7 - d * 0.8)), 15, L.FG, clamp(k) * (1 - ans))
            P.text("¿…?", 650, 1126, 80, L.RED, ans, face=C.FONT_BLACK)


# =============================================================== 2 · strawberry
def fama_scene(P, t, a):
    if a <= 0: return
    c = CUE; w = "STRAWBERRY"; rs = [i for i, ch in enumerate(w) if ch == "R"]
    with P.layer(a):
        n = 0
        for i, ch in enumerate(w):
            x = tile_x(i, 10, 80, 7)
            k = prog(t, c["f0"] - 0.2 + 0.03 * i, c["f0"] + 0.2 + 0.03 * i, out_back)
            red = 0.0
            if ch == "R":
                tt = c["tres"] + 0.17 * rs.index(i)
                red = prog(t, tt, tt + 0.2)
                P.text(str(rs.index(i) + 1), x, 640 - 6 * pulse(t, tt, 0.4), 58, L.RED, red, face=C.FONT_BLACK)
            tile(P, x, 740 - 10 * pulse(t, c["tres"] + 0.17 * rs.index(i), 0.4) if ch == "R" else 740, ch, clamp(k), red, s=k, w=80, h=118, fs=70)
        b = prog(t, c["resp"] - 0.25, c["resp"] + 0.15, out_back)
        chip(P, 300, 1060, 0.95, prog(t, c["f0"], c["f0"] + 0.4), t=t)
        if b > 0:
            bubble(P, 450, 980, 850, 1140, clamp(b))
            d = prog(t, c["dos"] - 0.05, c["dos"] + 0.25, out_back)
            for j in range(3): P.circle(575 + j * 75, 1060 - 14 * max(0, math.sin(t * 7 - j * 0.8)), 15, L.FG, clamp(b) * (1 - clamp(d * 3)))
            P.text("2", 590, 1060 + 42, 118 * max(d, 0.01), L.FG, clamp(d), face=C.FONT_BLACK)
            cross(P, 730, 1060, 36 * prog(t, c["dos"] + 0.2, c["dos"] + 0.5, out_back), prog(t, c["dos"] + 0.2, c["dos"] + 0.4))


# =============================================================== 3 · sabe hacer lo difícil
def raro_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        for k, (key, y) in enumerate((("poemas", 610), ("programa", 850), ("contar", 1090))):
            u = prog(t, c[key] - 0.25, c[key] + 0.2, out_back)
            if u <= 0: continue
            x0 = 130 - 60 * (1 - u); A = clamp(u)
            last = key == "contar"
            P.rect(x0, y - 95, 950, y + 95, L.CARD, A, radius=26)
            P.rect(x0, y - 95, 950, y + 95, L.RED if last else L.GRAY, A, stroke=4, radius=26)
            g = clamp((t - c[key]) / 0.6)
            if key == "poemas":
                for j, wd in enumerate((420, 330, 450, 280)):
                    P.line(200, y - 54 + j * 36, 200 + wd, y - 54 + j * 36, L.FG, A, w=10, frac=clamp(g * 4 - j))
            elif key == "programa":
                P.text("</>", 260, y + 32, 90, L.FG, A, face=C.FONT_MONO_B)
                for j, (ind, wd) in enumerate(((0, 260), (50, 220), (50, 160), (0, 120))):
                    P.line(410 + ind, y - 54 + j * 36, 410 + ind + wd, y - 54 + j * 36, L.GRAY, A, w=10, frac=clamp(g * 4 - j))
            else:
                for j, ch in enumerate("RRRR"):
                    tile(P, 230 + j * 92, y + 5 * math.sin(t * 5 + j), ch, A, red=0.0, w=78, h=108)
                P.text("= ?", 660, y + 32, 90, L.RED, A, face=C.FONT_BLACK)
            if last: cross(P, 850, y, 34, prog(t, c[key] + 0.25, c[key] + 0.5))
            else: check(P, 850, y, 38, A, frac=prog(t, c[key] + 0.15, c[key] + 0.5))


# =============================================================== 4 · letras → corte → números (una sola toma)
YW = 800


def word_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        # tú: el ojo recorre las letras
        e = prog(t, c["l0"], c["letras"], out_cubic) * (1 - prog(t, c["c0"] - 0.1, c["c0"] + 0.3))
        look = math.sin((t - c["l0"]) * 3.2)
        eye(P, 540, 590, 1.0, e, look)
        dark = prog(t, c["ia_no"] - 0.1, c["ia_no"] + 0.3) * (1 - prog(t, c["c0"], c["c0"] + 0.4))
        chip_a = prog(t, c["ia_no"] - 0.25, c["ia_no"] + 0.15)
        # cuchillas
        sp = 0.0; blades = []
        for g in range(3):
            tc = c["cortes"][g]
            blades.append(prog(t, tc - 0.18, tc, in_out_cubic))
        sp = prog(t, c["cortes"][0], c["cortes"][2] + 0.35, out_cubic)
        flips = [clamp((t - (c["numero"] - 0.25 + 0.13 * g)) / 0.42) for g in range(4)]
        ask = window(t, c["erres"] - 0.7, c["b0"] + 0.3, 0.3, 0.2)
        for g in range(4):
            fl = flips[g]
            if fl < 0.5:                       # todavía letras
                sy = math.cos(math.pi * fl)
                P.c.save(); P.c.translate(0, YW); P.c.scale(1, max(sy, 0.02)); P.c.translate(0, -YW)
                join = prog(t, c["openai"] - 0.2, c["openai"] + 0.3)
                if join > 0: number_card(P, g, YW, join, num=False)
                for i in range(11):
                    if GROUP[i] != g: continue
                    x = tile_x(i, spread=sp)
                    sweep = clamp(1 - abs(x - (540 + look * 420)) / 90) * e * (1 - dark)
                    tile(P, x, YW - 10 * sweep, WORD[i], 1, s=1 + 0.06 * sweep)
                P.c.restore()
            else:
                number_card(P, g, YW, 1, sy=-math.cos(math.pi * fl), hot=pulse(t, c["recibe"] + 0.1 * g, 0.7))
        for g in range(3):
            b = blades[g]; tc = c["cortes"][g]
            i = max(j for j in range(11) if GROUP[j] == g)
            x = (tile_x(i, spread=sp) + tile_x(i + 1, spread=sp)) / 2
            al = window(t, tc - 0.2, tc + 0.5, 0.05, 0.3)
            if al > 0:
                P.line(x, lerp(560, YW + 100, b) - 260, x, lerp(560, YW + 100, b), L.RED, al, w=9, glow=True)
        if dark > 0:                           # la IA no ve las letras: fichas veladas
            for i in range(11):
                P.rect(tile_x(i) - TW / 2 - 2, YW - TH / 2 - 14, tile_x(i) + TW / 2 + 2, YW + TH / 2 + 4, L.BG, 0.9 * dark, radius=12)
                P.rect(tile_x(i) - TW / 2, YW - TH / 2, tile_x(i) + TW / 2, YW + TH / 2, L.DIM, dark, stroke=3, radius=12)
        # números que caen al chip
        rec = c["recibe"]
        for g in range(4):
            for j in range(2):
                u = clamp((t - (rec - 0.35 + 0.12 * g + 0.75 * j)) / 0.7)
                if 0 < u < 1:
                    x = lerp(number_center(g), 540, in_out_cubic(u)); y = lerp(YW + 112, 1040, in_out_cubic(u))
                    P.text(str(IDS[g]), x, y, lerp(50, 26, u), L.RED, min(1, u * 5) * (1 - 0.5 * u), face=C.FONT_BLACK)
        chip(P, 540, 1130, 1.0, chip_a, glow=pulse(t, rec + 0.2, 1.3), t=t)
        if ask > 0:
            magnifier(P, 540 + 380 * math.sin((t - c["erres"] + 0.7) * 1.9 - 1.3), YW, 88, ask)
            P.text("¿R?", 540, 610, 96, L.RED, ask, face=C.FONT_BLACK)


# =============================================================== 5 · el libro y su código de barras
BARS = [(int(x) % 4) + 1 for x in "".join(str(i) for i in IDS) * 3]


def barcode(P, x0, y0, x1, y1, a=1.0):
    tot = sum(b + 1.6 for b in BARS); k = (x1 - x0) / tot; x = x0
    for b in BARS:
        P.rect(x, y0, x + b * k, y1, L.BG, a); x += (b + 1.6) * k


def barras_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        op = prog(t, c["b0"] - 0.2, c["libro"] + 0.1, out_cubic)
        turn = clamp((t - (c["codigo"] - 0.45)) / 0.6); f = math.cos(math.pi * turn)
        zoom = prog(t, c["codigo"], c["codigo"] + 1.0, in_out_cubic)
        s = lerp(0.9, 1.0, op) * lerp(1, 1.12, zoom)
        cx, cy = 540, 870; w, h = 250 * s, 340 * s
        sx = max(abs(f), 0.02)
        P.c.save(); P.c.translate(cx, cy); P.c.scale(sx, 1); P.c.translate(-cx, -cy)
        P.rect(cx - w + 16, cy - h + 18, cx + w + 16, cy + h + 18, L.DIM, 1, radius=16)
        if f >= 0:                              # página llena de letras
            P.rect(cx - w, cy - h, cx + w, cy + h, L.CARD, 1, radius=16)
            P.rect(cx - w, cy - h, cx + w, cy + h, L.FG, 1, stroke=5, radius=16)
            txt = ["la erre rueda", "por el carril", "del ferrocarril", "y corre, corre", "sin parar", "tras la tierra", "de otro barrio"]
            for j, ln in enumerate(txt):
                P.text(ln, cx, cy - h + 100 * s + j * 82 * s, 54 * s, L.FG, prog(t, c["b0"] - 0.1 + 0.08 * j, c["b0"] + 0.25 + 0.08 * j), face=C.FONT_SEMI)
        else:                                   # contratapa
            P.rect(cx - w, cy - h, cx + w, cy + h, L.CARD, 1, radius=16)
            P.rect(cx - w, cy - h, cx + w, cy + h, L.FG, 1, stroke=5, radius=16)
            P.rect(cx - w * 0.82, cy - 170 * s, cx + w * 0.82, cy + 190 * s, L.FG, 1, radius=12)
            barcode(P, cx - w * 0.72, cy - 140 * s, cx + w * 0.72, cy + 110 * s)
            P.text(" ".join(str(i) for i in IDS), cx, cy + 164 * s, 29 * s, L.BG, 1, face=C.FONT_MONO_B)
        P.c.restore()
        m = prog(t, c["barras"] - 0.1, c["barras"] + 0.3)
        if m > 0:
            magnifier(P, 540 + 190 * math.sin((t - c["barras"]) * 2.6), cy - 10, 92, m)
            P.text("¿R?", 540, cy - 225 * s, 84, L.RED, m, face=C.FONT_BLACK)


# =============================================================== 6 · deletrear: la erre es siempre 428
def spell_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        yl, yn = 700, 880
        cnt = 0
        for i, ch in enumerate(WORD):
            x = tile_x(i)
            k = prog(t, c["d0"] - 0.1 + 0.07 * i, c["d0"] + 0.25 + 0.07 * i, out_back)
            y = lerp(YW, yl, clamp(k)) if k < 1 else yl
            isr = ch == "R"; same = prog(t, c["mismo"] - 0.1, c["mismo"] + 0.3) if isr else 0.0
            hit = 0.0
            if isr:
                tt = c["cuenta"][RPOS.index(i)]
                hit = pulse(t, tt - 0.05, 0.45); cnt += t >= tt
            tile(P, x, y - 18 * hit, ch, clamp(k), red=same, s=(0.6 + 0.4 * k) * (1 + 0.12 * hit))
            nn = prog(t, c["sola"] - 0.1 + 0.04 * i, c["sola"] + 0.25 + 0.04 * i, out_back)
            if nn > 0:
                P.line(x, yl + 66, x, yn - 46, L.DIM, clamp(nn), w=3)
                yy = yn - 20 * (1 - nn)
                P.rect(x - 37, yy - 36, x + 37, yy + 36, lerp_c(L.BG, L.RED, same), clamp(nn), radius=10)
                P.rect(x - 37, yy - 36, x + 37, yy + 36, lerp_c(L.DIM, L.RED, same), clamp(nn), stroke=3, radius=10)
                P.text(str(LIDS[i]), x, yy + 12, 33 * (1 + 0.2 * hit), lerp_c(L.GRAY, L.FG, same), clamp(nn), face=C.FONT_BLACK)
        if t >= c["cuenta"][0]:
            tt = c["cuenta"][cnt - 1]; pop = 1 + 0.22 * pulse(t, tt - 0.05, 0.4)
            if cnt == 4: P.circle(540, 1125, 150 + 60 * prog(t, tt, tt + 0.8), L.RED, 0.7 * (1 - prog(t, tt, tt + 0.8)), stroke=6)
            P.text(str(cnt), 540, 1205, 230 * pop, L.RED if cnt == 4 else L.FG, 1, face=C.FONT_BLACK)


# =============================================================== 7 · strawberry sí, cranberry no
def chat_scene(P, t, a):
    if a <= 0: return
    c = CUE
    rows = [("R en strawberry", c["cb0"] - 0.05, "3", True, 560, c["cb_straw"] + 0.2),
            ("R en cranberry", c["cran"] - 0.2, "2", False, 920, c["fallar"] - 0.1)]
    with P.layer(a):
        for q, tq, ans, ok, y, ta in rows:
            u = prog(t, tq, tq + 0.35, out_back)
            if u > 0:
                bubble(P, 400 + 80 * (1 - u), y - 62, 960 + 80 * (1 - u), y + 62, clamp(u), user=True)
                P.text(q, 680 + 80 * (1 - u), y + 18, 54, L.FG, clamp(u), face=C.FONT_BOLD)
            v = prog(t, tq + 0.3, tq + 0.65)
            if v > 0:
                yy = y + 165
                chip(P, 190, yy, 0.62, v, glow=0 if ok else pulse(t, ta, 1.2), t=t)
                bubble(P, 290, yy - 72, 640, yy + 72, v, rgb=L.GRAY if ok else lerp_c(L.GRAY, L.RED, prog(t, ta, ta + 0.2)))
                d = prog(t, ta, ta + 0.25, out_back)
                for j in range(3): P.circle(405 + j * 60, yy - 10 * max(0, math.sin(t * 7 - j * 0.8)), 12, L.FG, v * (1 - clamp(3 * d)))
                if d > 0:
                    P.text(ans, 400, yy + 36, 100 * d, L.FG, clamp(d), face=C.FONT_BLACK)
                    if ok: check(P, 530, yy, 36, 1, frac=prog(t, ta + 0.1, ta + 0.45))
                    else: cross(P, 530, yy, 32, prog(t, ta + 0.1, ta + 0.35))


# =============================================================== 8 · cierre
def close_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        back = prog(t, c["end"] - 0.85, c["end"] - 0.15, in_out_cubic)
        y1 = lerp(700, Y0, back)
        num = prog(t, c["k_ia"] - 0.1, c["k_ia"] + 0.35) * (1 - back)
        spell = c["deletree"]
        eye(P, 540, 560, 0.75, 1 - prog(t, c["end"] - 0.85, c["end"] - 0.5), math.sin(t * 2.5))
        for i, ch in enumerate(WORD):
            hit = pulse(t, spell - 0.1 + 0.07 * i, 0.35)
            r = prog(t, spell + 0.07 * i, spell + 0.2 + 0.07 * i) * (1 - back) if ch == "R" else 0
            tile(P, tile_x(i), y1 - 16 * hit + 5 * math.sin(t * 2.2 + i * 0.55) * back, ch, 1, red=r, s=1 + 0.08 * hit)
        for g in range(4):
            number_card(P, g, 930, num, hot=pulse(t, c["k_num"] + 0.08 * g, 0.7))
        chip(P, 540, 1145, 0.85, num, glow=pulse(t, c["k_num"], 1.2), t=t)
        P.text("¿Cuántas R?", 540, 610, 84, L.RED, prog(t, c["end"] - 0.45, c["end"] - 0.1), face=C.FONT_BLACK)


# =============================================================== composición
def setup(tl, data, episode):
    global TL, EP, CHUNKS, CUE
    TL, EP = tl, episode
    c = {}
    c["ferro_end"] = T("hook", "ferrocarril", end=True)
    c["caer"] = T("hook", "hecho"); c["gpt"] = T("hook", "ChatGPT")
    c["f0"] = T("fama"); c["tres"] = T("fama", "tres"); c["resp"] = T("fama", "respondía"); c["dos"] = T("fama", "dos")
    c["r0"] = T("raro"); c["poemas"] = T("raro", "poemas"); c["programa"] = T("raro", "programa"); c["contar"] = T("raro", "contar")
    c["l0"] = T("letras"); c["letras"] = T("letras", "letras"); c["ia_no"] = T("letras", "IA")
    c["c0"] = T("corte"); corta = T("corte", "corta"); ped = T("corte", "pedazos")
    c["cortes"] = [lerp(corta, ped, u) + 0.1 for u in (0, 0.5, 1)]
    c["openai"] = T("corte", "OpenAI")
    c["numero"] = T("numeros", "número"); c["recibe"] = T("numeros", "recibe"); c["erres"] = T("numeros", "erres")
    c["b0"] = T("barras"); c["libro"] = T("barras", "libro"); c["codigo"] = T("barras", "código"); c["barras"] = T("barras", "barras")
    c["d0"] = T("deletrear"); c["deletrear"] = T("deletrear", "deletrear"); c["sola"] = T("deletrear", "sola")
    c["mismo"] = T("deletrear", "mismo")
    c["cuenta"] = [T("deletrear", w) for w in ("Una", "dos", "tres", "cuatro")]
    c["cb0"] = T("cranberry"); c["cb_straw"] = T("cranberry", "strawberry"); c["cran"] = T("cranberry", "cranberry")
    c["fallar"] = T("cranberry", "fallar")
    c["k0"] = T("cierre"); c["k_ia"] = T("cierre", "IA"); c["k_num"] = T("cierre", "números"); c["deletree"] = T("cierre", "deletree")
    c["end"] = tl.duration
    CUE = c
    CHUNKS = tl.chunks(SUB.measure, max_words=4)


def compose(P, t):
    c = CUE
    def w(a, b, fin=FADE, fout=FADE): return window(t, a, b, fin, fout)
    hook_scene(P, t, w(-1, c["f0"] - 0.02, 0.01, 0.25))
    fama_scene(P, t, w(c["f0"] - 0.22, c["r0"] + 0.02, 0.2, 0.25))
    raro_scene(P, t, w(c["r0"] - 0.2, c["l0"], 0.2, 0.2))
    word_scene(P, t, w(c["l0"] - 0.03, c["b0"] - 0.02, 0.2, 0.25))
    barras_scene(P, t, w(c["b0"] - 0.22, c["d0"] + 0.05, 0.25, 0.25))
    spell_scene(P, t, w(c["d0"] - 0.1, c["cb0"] + 0.0, 0.2, 0.25))
    chat_scene(P, t, w(c["cb0"] - 0.2, c["k0"] + 0.0, 0.2, 0.25))
    close_scene(P, t, w(c["k0"] - 0.2, c["end"] + 1, 0.25, 0.01))


def draw_frame(P, t):
    c = CUE
    glow = 0.5 * pulse(t, c["numero"] - 0.1, 1.2) + 0.6 * pulse(t, c["cuenta"][3] - 0.1, 1.2)
    L.background(P, t, glow=glow)
    compose(P, t)
    L.vignette(P, 0.5)
    header(P)
    L.sub_band(P)
    SUB.draw(P, CHUNKS, t, **L.SUB_COLORS)


def draw_cover(P, t=0.0):
    L.background(P, 1.0, glow=0.6)
    lines = ["¿POR QUÉ A LA IA", "LE CUESTA CONTAR", "LAS ERRES?"]
    s1 = min(110, min(110 * 900 / P.text_width(l, 110, C.FONT_BLACK) for l in lines))
    for k, l in enumerate(lines):
        P.text(l, 540, 600 + k * (s1 * 1.1), s1, L.RED if k == 2 else L.FG, 1, face=C.FONT_BLACK)
    for i, ch in enumerate(WORD): tile(P, tile_x(i), 1000, ch, 1, red=1.0 if ch == "R" else 0.0)
    chip(P, 340, 1240, 1.0, 1, glow=0.6, t=0.4)
    P.text("= ?", 640, 1300, 170, L.FG, 1, face=C.FONT_BLACK)
    L.vignette(P, 0.4)
    header(P)


def sfx_cues(tl):
    c = CUE
    q = [(c["caer"], "pop", 0.3), (c["gpt"], "pop_low", 0.35), (c["f0"] - 0.1, "whoosh", 0.25)]
    q += [(c["tres"] + 0.17 * k, "tick", 0.3) for k in range(3)]
    q += [(c["dos"] + 0.2, "thump", 0.35), (c["poemas"], "pop", 0.25), (c["programa"], "pop", 0.25), (c["contar"] + 0.25, "pop_low", 0.35),
          (c["l0"], "whoosh", 0.25), (c["ia_no"], "thump", 0.3)]
    q += [(x, "tick", 0.45) for x in c["cortes"]]
    q += [(c["numero"] - 0.1, "whoosh", 0.3), (c["numero"] + 0.35, "ding", 0.3), (c["recibe"] + 0.3, "pop_low", 0.25),
          (c["b0"] - 0.1, "whoosh", 0.2), (c["codigo"] - 0.3, "whoosh_down", 0.25), (c["deletrear"], "riser", 0.15), (c["mismo"], "pop", 0.35)]
    q += [(x, "tick", 0.45) for x in c["cuenta"][:3]] + [(c["cuenta"][3], "ding", 0.45)]
    q += [(c["cb_straw"] + 0.2, "ding", 0.25), (c["cran"], "pop", 0.3), (c["fallar"], "thump", 0.35),
          (c["k0"] - 0.1, "whoosh", 0.3), (c["k_num"], "pop", 0.3), (c["deletree"], "swell", 0.3)]
    return q


def music_kw(tl):
    c = CUE
    return {"arp_from": c["c0"], "pulse": (c["d0"], c["cb0"]), "quiet": [(c["erres"], c["b0"]), (c["contar"], c["l0"])]}
