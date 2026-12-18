"""Escenas — «¿Se puede volver a armar una hoja triturada?» (stheq.ia, motion graphics).

Hilo visual: una hoja «CONFIDENCIAL» entra a la trituradora y sale en tiras → las 20 tiras se desordenan y se
barajan; aparece la cifra de órdenes posibles (20! = 2.432.902.008.176.640.000) → acercamiento a dos tiras: la
cuchilla partió una «C» en dos; las tiras se juntan y la letra calza → una tira se compara con varias candidatas:
cada pareja recibe una nota (diferencia real de sus bordes); la mejor se une y luego otra → el experimento propio:
las 20 tiras mezcladas (orden real de `sim.json`) vuelven a su lugar en el orden de las uniones; contador 19/19 →
2011: una grilla de puntos (≈ 9.000 equipos), un programa propone parejas y una persona las revisa; 33 días →
tiras (se rearman) vs. papel picado (corte cruzado) → la hoja vuelve a la trituradora (loop con el cuadro 0).
"""
from __future__ import annotations
import json, math
import numpy as np
import skia
from PIL import Image
from reelforge import config as C
from reelforge import subtitles as SUB
from reelforge.draw import paint
from reelforge.ease import clamp, lerp, prog, window, pulse, out_cubic, out_back, in_out_cubic, smooth
from reelforge import marca as L

HERE = C.ROOT / "episodes" / "tec28_papel_triturado"
TL = None; EP = {}; CUE = {}; CHUNKS = []
_IMG = {}
FADE = 0.35
SIM = json.loads((HERE / "sim.json").read_text())
N = SIM["N"]
SRC_W, SRC_H = 1000, 1300
SW = SRC_W // N                      # ancho de una tira en la imagen fuente (px)


def T(beat, word=None, which=0, end=False):
    return TL.t(beat, word, which, end)


# =============================================================== recursos
def sheet_img():
    if "sheet" not in _IMG:
        g = np.asarray(Image.open(HERE / "hoja.png").convert("L"), dtype=np.float32) / 255.0
        paper = np.array([242, 242, 242], np.float32); ink = np.array([20, 20, 20], np.float32)
        rgb = ink[None, None, :] + (paper - ink)[None, None, :] * g[..., None]
        rgba = np.concatenate([rgb, np.full(g.shape + (1,), 255, np.float32)], axis=2).astype(np.uint8)
        _IMG["sheet"] = skia.Image.fromarray(np.ascontiguousarray(rgba), colorType=skia.kRGBA_8888_ColorType)
        _IMG["gray"] = g
    return _IMG["sheet"]


def edge_scores(ref, cands):
    """Diferencia real (promedio |borde derecho de ref − borde izquierdo de c|) para cada candidata."""
    sheet_img(); g = _IMG["gray"]
    r = g[:, (ref + 1) * SW - 1]
    return [float(np.mean(np.abs(r - g[:, c * SW]))) for c in cands]


def strip(P, k, x, y, h, a=1.0, rot=0.0, sy0=0, sy1=SRC_H, shadow=True):
    """Tira original k con esquina superior izquierda en (x, y) y alto h (recorte vertical sy0..sy1)."""
    if a <= 0: return
    im = sheet_img()
    s = h / (sy1 - sy0); w = SW * s
    with P.transform(0, 0, 1.0, rot=rot, cx=x + w / 2, cy=y + h / 2) if rot else _null():
        if shadow:
            P.rect(x + 3, y + 5, x + w + 3, y + h + 5, L.BG, 0.6 * a, blur=6)
        P.img_src(im, (k * SW, sy0, (k + 1) * SW, sy1), (x, y, x + w, y + h), a, nearest=False)
    return w


class _null:
    def __enter__(self): return self
    def __exit__(self, *a): return False


def page(P, x, y, h, a=1.0, sy0=0, sy1=SRC_H):
    if a <= 0: return
    im = sheet_img(); s = h / (sy1 - sy0)
    P.rect(x + 4, y + 8, x + SRC_W * s + 4, y + h + 8, L.BG, 0.6 * a, blur=10)
    P.img_src(im, (0, sy0, SRC_W, sy1), (x, y, x + SRC_W * s, y + h), a, nearest=False)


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


def check(P, x, y, r, a, rgb=None):
    if a <= 0: return
    rgb = rgb or L.RED
    P.circle(x, y, r, rgb, a)
    p = skia.Path(); p.moveTo(x - r * 0.45, y + r * 0.02); p.lineTo(x - r * 0.1, y + r * 0.36); p.lineTo(x + r * 0.5, y - r * 0.34)
    pt = paint(L.FG, a, r * 0.2); pt.setStrokeCap(skia.Paint.kRound_Cap); pt.setStrokeJoin(skia.Paint.kRound_Join)
    P.c.drawPath(p, pt)


# =============================================================== 1 · gancho: la trituradora
SLOT = 900; BODY = 112; HS = 395            # ranura, alto del cuerpo, alto de la hoja
HX0 = 540 - SRC_W * HS / SRC_H / 2


def shredder(P, a=1.0, run=0.0, t=0.0):
    if a <= 0: return
    with P.layer(a):
        P.rect(170, SLOT - 18, 910, SLOT + BODY, L.CARD, 1, radius=26)
        P.rect(170, SLOT - 18, 910, SLOT + BODY, L.LINE, 1, stroke=3, radius=26)
        P.rect(280, SLOT - 6, 800, SLOT + 6, L.BG, 1, radius=6)                  # ranura
        P.rect(280, SLOT + BODY - 10, 800, SLOT + BODY + 2, L.BG, 1, radius=4)   # salida
        P.circle(860, SLOT + 46, 10, L.RED, 0.35 + 0.65 * run)
        if run > 0:
            P.circle(860, SLOT + 46, 22, L.RED, 0.25 * run, blur=8)
        # vibración: rayas del motor
        for k in range(5):
            x = 220 + k * 16
            P.line(x, SLOT + 30, x, SLOT + 70, L.DIM, 1, w=5)


def feed(t):
    """Cuánto de la hoja (px de pantalla) ya pasó por la ranura."""
    return HS * lerp(0.36, 1.0, prog(t, 0.0, 3.2, lambda x: clamp(x)))


def hook_scene(P, t, a, tq=None):
    if a <= 0: return
    c = CUE
    tq = t if tq is None else tq
    f = feed(tq)
    sw = SW * HS / SRC_H
    with P.layer(a):
        # parte de la hoja que aún no entra
        with P.clip_rect(0, 0, C.W, SLOT):
            page(P, HX0, SLOT - HS + f, HS)
        # tiras que salen por abajo, separadas y meciéndose
        with P.clip_rect(0, SLOT + BODY - 4, C.W, 1305):
            y = SLOT + BODY - HS + f
            vis = clamp((f - 0) / HS)
            for k in range(N):
                gap = 13 * (k - (N - 1) / 2)
                sway = 4.0 * math.sin(tq * 2.3 + k * 0.9)
                strip(P, k, HX0 + k * sw + gap, y, HS, 1, rot=sway * vis, shadow=False)
        shredder(P, 1, run=1.0 if tq < 3.3 else 0.3, t=tq)
        qa = prog(t, c["armarla"] - 0.15, c["armarla"] + 0.35) if tq is t else 0
        qbadge(P, 905, 1170, qa, 46)


# =============================================================== 2 · problema: demasiados órdenes
SCX = [120 + i * 44.2 for i in range(N)]


def scatter_pos(i, t, shuffle=0.0):
    """Posición x, y, giro de la ranura i (tiras desordenadas)."""
    rng = (i * 7919) % 97 / 97.0
    y = 520 + 50 * math.sin(i * 1.7) + 6 * math.sin(t * 1.3 + i)
    rot = 7 * math.sin(i * 2.3 + 0.4) + 1.2 * math.sin(t * 1.1 + i * 0.7)
    return SCX[i], y, rot


def problem_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        h = 560
        perm = list(SIM["perm"])
        # barajado: mientras se dice la cifra, las tiras intercambian lugares
        swaps = []
        t0 = c["trill"] - 0.3
        if t > t0:
            nsw = int((t - t0) / 0.18)
            for n in range(min(nsw, 40)):
                i = (n * 7 + 3) % N; j = (n * 11 + 5) % N
                if i != j: swaps.append((i, j, t0 + n * 0.18))
        pos = {k: i for i, k in enumerate(perm)}
        mov = {}
        for i, j, ts in swaps:
            ki, kj = perm[i], perm[j]
            u = prog(t, ts, ts + 0.3, in_out_cubic)
            if u < 1:
                mov[ki] = (i, j, u); mov[kj] = (j, i, u)
            perm[i], perm[j] = kj, ki
        cnt = prog(t, c["veinte"] - 0.1, c["veinte"] + 0.8, lambda x: clamp(x))
        for i, k in enumerate(perm):
            if k in mov:
                a0, b0, u = mov[k]
                x0, y0, r0 = scatter_pos(a0, t); x1, y1, r1 = scatter_pos(b0, t)
                x, y, r = lerp(x0, x1, u), lerp(y0, y1, u) - 70 * math.sin(math.pi * u), lerp(r0, r1, u)
            else:
                x, y, r = scatter_pos(i, t)
            ia = prog(t, c["p0"] - 0.2 + 0.02 * i, c["p0"] + 0.3 + 0.02 * i)
            strip(P, k, x - 14, y, h, ia, rot=r)
            hl = pulse(t, c["veinte"] - 0.1 + 0.035 * i, 0.35) * (cnt > 0)
            if hl > 0:
                P.rect(x - 16, y - 4, x + 16, y + h + 4, L.RED, hl, stroke=4, radius=3)
        # la cifra
        na = prog(t, c["trill"] - 0.2, c["trill"] + 0.3)
        if na > 0:
            full = "2.432.902.008.176.640.000"
            k = int(len(full) * prog(t, c["trill"] - 0.2, c["trill"] + 0.9, lambda x: clamp(x)))
            shown = full[:k] + "".join("0123456789"[(int(t * 37) + j) % 10] if ch.isdigit() else ch
                                        for j, ch in enumerate(full[k:]))
            P.rect(60, 1150, 1020, 1290, L.BG, 0.85 * na, radius=30)
            P.text(shown, 540, 1248, 66, L.RED, na, face=C.FONT_BLACK)


# =============================================================== 3 · pista: la letra partida
CY0, CY1 = 330, 520                 # filas de «LA CLAVE» en la fuente
KL, KR = 7, 8                       # tiras vecinas que parten la «C»
ZS = 4.0


def clue_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        h = (CY1 - CY0) * ZS; w = SW * ZS
        y = 540
        join = prog(t, c["calzan"] - 0.5, c["calzan"] + 0.2, in_out_cubic)
        gap = lerp(300, 0, join)
        xl = 540 - w - gap / 2; xr = 540 + gap / 2
        ia = prog(t, c["c0"] - 0.1, c["c0"] + 0.5)
        sl = prog(t, c["c0"] - 0.1, c["c0"] + 0.6, out_back)
        strip(P, KL, xl - 120 * (1 - sl), y, h, ia, sy0=CY0, sy1=CY1)
        strip(P, KR, xr + 120 * (1 - sl), y, h, ia, sy0=CY0, sy1=CY1)
        # la cuchilla: una línea roja que baja por el corte
        ka = window(t, c["cuchilla"] - 0.2, c["mitad"] + 0.4, 0.2, 0.3)
        if ka > 0:
            u = prog(t, c["cuchilla"] - 0.1, c["cuchilla"] + 0.6, lambda x: clamp(x))
            P.line(540, y - 20, 540, y - 20 + (h + 40) * u, L.RED, ka, w=6, glow=True)
        # mitades de la letra
        for xx, word in ((xl, "mitad"), (xr, "vecina")):
            ha = window(t, c[word] - 0.1, c["calzan"] - 0.2, 0.3, 0.3)
            P.rect(xx - 6, y - 6, xx + w + 6, y + h + 6, L.RED, ha, stroke=5, radius=6)
        # bordes que calzan
        ea = window(t, c["bordes"] - 0.1, c["m0"] + 0.1, 0.3, 0.3)
        if ea > 0:
            P.line(xl + w, y, xl + w, y + h, L.RED, ea * (1 - join), w=8)
            P.line(xr, y, xr, y + h, L.RED, ea * (1 - join), w=8)
        ga = pulse(t, c["calzan"] - 0.05, 1.0)
        if ga > 0:
            P.line(540, y, 540, y + h, L.RED, ga, w=10, glow=True)
        ca = prog(t, c["calzan"] + 0.2, c["calzan"] + 0.6)
        check(P, 540, y + h + 90, 42, ca)


# =============================================================== 4 · método: notas por pareja
REF = 8
CANDS = [15, 3, 9, 18]
MY0, MY1 = 330, 720
MS = 1.6


def method_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        h = (MY1 - MY0) * MS; w = SW * MS
        y = 520
        xr = 140
        sc = edge_scores(REF, CANDS)
        best = int(np.argmin(sc))
        mx = max(sc)
        cx = [430 + i * 140 for i in range(len(CANDS))]
        # tira de referencia
        strip(P, REF, xr, y, h, 1, sy0=MY0, sy1=MY1)
        P.line(xr + w, y, xr + w, y + h, L.RED, prog(t, c["borde"] - 0.1, c["borde"] + 0.3), w=6)
        joined = prog(t, c["une"] - 0.1, c["une"] + 0.7, in_out_cubic)
        nxt = prog(t, c["sigue"] - 0.1, c["sigue"] + 0.6, in_out_cubic)
        for i, k in enumerate(CANDS):
            ia = prog(t, c["m0"] + 0.1 * i, c["m0"] + 0.4 + 0.1 * i)
            x = cx[i]
            if i == best:
                x = lerp(cx[i], xr + w, joined)
            fade = 1 - 0.65 * joined * (i != best)
            strip(P, k, x, y, h, ia * fade, sy0=MY0, sy1=MY1)
            # comparación: el borde se ilumina en orden
            cmp = pulse(t, c["compara"] + 0.3 * i, 0.5)
            if cmp > 0 and joined < 0.05:
                P.line(x, y, x, y + h, L.RED, cmp, w=6, glow=True)
                P.line(xr + w + 4, y + h / 2, x - 4, y + h / 2, L.RED, cmp * 0.6, w=3)
            # nota: barra (más alta = se parecen más)
            ba = prog(t, c["compara"] + 0.3 * i + 0.1, c["compara"] + 0.3 * i + 0.5) * (1 - joined)
            if ba > 0:
                score = 0.12 + 0.88 * (mx - sc[i]) / (mx - min(sc))
                hb = 130 * score * ba
                good = i == best and t > c["nota"] - 0.1
                col = L.RED if good else L.GRAY
                P.rect(cx[i] + w / 2 - 22, 1290 - hb, cx[i] + w / 2 + 22, 1290, col, 0.95, radius=6)
        P.line(410, 1292, 950, 1292, L.DIM, 1 - joined, w=2)
        # la cadena sigue: la tira siguiente llega por la derecha
        if nxt > 0:
            strip(P, REF + 2, lerp(1100, xr + 2 * w, nxt), y, h, nxt, sy0=MY0, sy1=MY1)
        sa = pulse(t, c["une"] + 0.5, 0.8) + pulse(t, c["sigue"] + 0.45, 0.8)
        if sa > 0:
            P.line(xr + w, y, xr + w, y + h, L.RED, sa, w=6, glow=True)
            P.line(xr + 2 * w, y, xr + 2 * w, y + h, L.RED, sa * nxt, w=6, glow=True)


# =============================================================== 5 · la prueba
PH5 = 680
PW5 = SRC_W * PH5 / SRC_H
PX5 = 540 - PW5 / 2
SW5 = SW * PH5 / SRC_H
PY5 = 520


def join_times():
    """Momento en que cada tira llega a su lugar (según el orden real de las uniones)."""
    c = CUE
    t0, t1 = c["azar"] + 0.5, c["uniones"] + 0.4
    perm = SIM["perm"]
    arr = {}
    joins = SIM["joins"]
    for n, (i, j, d) in enumerate(joins):
        tn = lerp(t0, t1, n / (len(joins) - 1))
        for p in (i, j):
            k = perm[p]
            if k not in arr: arr[k] = tn
    return arr, [lerp(t0, t1, n / (len(joins) - 1)) for n in range(len(joins))]


def test_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        perm = SIM["perm"]
        arr, jt = join_times()
        mix_u = prog(t, c["mezcl"] - 0.3, c["mezcl"] + 0.5, in_out_cubic)
        done = prog(t, c["armada"] - 0.2, c["armada"] + 0.4, in_out_cubic)
        for p, k in enumerate(perm):
            # inicio: hoja entera, se desordena al decir «mezcladas»
            xs = PX5 + k * SW5; ys = PY5; rs = 0.0
            xm = 70 + p * 48.5; ym = PY5 + 30 * math.sin(p * 1.9); rm = 6 * math.sin(p * 2.7 + 1)
            x = lerp(xs, xm, mix_u); y = lerp(ys, ym, mix_u); r = lerp(rs, rm, mix_u)
            u = prog(t, arr[k] - 0.05, arr[k] + 0.45, in_out_cubic)
            xf = PX5 + k * SW5 + 3 * (k - (N - 1) / 2) * (1 - done)
            x = lerp(x, xf, u); y = lerp(y, PY5, u); r = lerp(r, 0, u)
            strip(P, k, x, y, PH5, 1, rot=r)
        # chispa en cada unión
        for n, (i, j, d) in enumerate(SIM["joins"]):
            ka = pulse(t, jt[n] + 0.3, 0.5)
            if ka > 0:
                k = perm[j]
                xx = PX5 + k * SW5 + 3 * (k - (N - 1) / 2) * (1 - done) - 1.5
                P.line(xx, PY5, xx, PY5 + PH5, L.RED, ka, w=5, glow=True)
        # contador
        ca = prog(t, c["azar"] + 0.3, c["azar"] + 0.7)
        if ca > 0:
            n = sum(1 for x in jt if t >= x + 0.3)
            P.rect(330, 1220, 750, 1300, L.BG, 0.85 * ca, radius=40)
            P.text(f"{n}/19", 470, 1283, 62, L.RED if n == 19 else L.FG, ca, face=C.FONT_BLACK)
            P.text("uniones", 630, 1276, 32, L.FG, ca, face=C.FONT_SEMI)
        ga = pulse(t, c["armada"] - 0.05, 1.4)
        if ga > 0:
            P.rect(PX5 - 10, PY5 - 10, PX5 + PW5 + 10, PY5 + PH5 + 10, L.RED, ga, stroke=6, radius=8)


# =============================================================== 6 · el concurso real
def person(P, x, y, s, a, rgb=None):
    rgb = rgb or L.FG
    P.circle(x, y - 70 * s, 34 * s, rgb, a)
    p = skia.Path(); p.addRoundRect(skia.Rect(x - 62 * s, y - 26 * s, x + 62 * s, y + 70 * s), 48 * s, 48 * s)
    P.c.drawPath(p, paint(rgb, a))


def monitor(P, x, y, a, t, prop=0.0):
    with P.layer(a):
        P.rect(x - 150, y - 110, x + 150, y + 90, L.FG, 1, radius=16)
        P.rect(x - 136, y - 96, x + 136, y + 76, L.BG, 1, radius=8)
        P.rect(x - 30, y + 90, x + 30, y + 120, L.FG, 1)
        P.rect(x - 70, y + 118, x + 70, y + 132, L.FG, 1, radius=6)
        # dentro: dos pedacitos que el programa propone como pareja
        g = lerp(46, 0, prop)
        strip(P, 11, x - 50 - g, y - 80, 140, 1, sy0=570, sy1=710, shadow=False)
        strip(P, 12, x + g, y - 80, 140, 1, sy0=570, sy1=710, shadow=False)
        if prop > 0:
            pt = paint(L.RED, prop, 4); pt.setPathEffect(skia.DashPathEffect.Make([8, 6], -(t * 40) % 14))
            P.c.drawLine(x, y - 90, x, y + 70, pt)


def real_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        # equipos: grilla de puntos (cada punto, muchos equipos)
        ga = window(t, c["r0"] - 0.1, c["gano"] + 0.2, 0.3, 0.4)
        if ga > 0:
            P.text("2011", 540, 610, 110, L.FG, ga * prog(t, c["r0"] - 0.1, c["r0"] + 0.4), face=C.FONT_BLACK)
            fill = prog(t, c["nueve"] - 0.6, c["nueve"] + 0.5, lambda x: clamp(x))
            cols, rows = 30, 15
            for r in range(rows):
                for q in range(cols):
                    idx = r * cols + q
                    on = idx < fill * cols * rows
                    x = 135 + q * 28; y = 700 + r * 28
                    P.circle(x, y, 8, L.RED if on else L.DIM, ga * (1 if on else 0.5))
            na = prog(t, c["nueve"] - 0.1, c["nueve"] + 0.3) * ga
            P.text("9.000", 450, 1210, 92, L.RED, na, face=C.FONT_BLACK)
            P.text("equipos", 690, 1200, 40, L.FG, na, face=C.FONT_SEMI)
        # programa + personas
        ba = window(t, c["gano"] - 0.1, c["k0"] + 0.15, 0.35, 0.35)
        if ba > 0:
            with P.layer(ba):
                prop = prog(t, c["parejas"] - 0.2, c["parejas"] + 0.5)
                monitor(P, 300, 720, 1, t, prop)
                pa = prog(t, c["personas"] - 0.2, c["personas"] + 0.4)
                person(P, 790, 760, 1.1, pa)
                P.arrow(470, 720, 650, 720, L.RED, prog(t, c["parejas"], c["personas"] + 0.1), w=6, head=24,
                        frac=prog(t, c["parejas"], c["personas"] + 0.1))
                check(P, 870, 650, 34, prog(t, c["revisaban"] - 0.1, c["revisaban"] + 0.3))
                # 33 días
                da = prog(t, c["dias"] - 0.4, c["dias"] + 0.2)
                if da > 0:
                    n = int(round(33 * prog(t, c["dias"] - 0.5, c["dias"] + 0.4, lambda x: clamp(x))))
                    for k in range(35):
                        x = 200 + (k % 7) * 58; y = 960 + (k // 7) * 58
                        on = k < n
                        P.rect(x, y, x + 46, y + 46, L.RED if on else L.DIM, da * (1 if on else 0.4), radius=8)
                    P.text("33", 790, 1130, 150, L.RED, da, face=C.FONT_BLACK)
                    P.text("días", 790, 1190, 44, L.FG, da, face=C.FONT_SEMI)


# =============================================================== 7 · cierre: tiras vs. papel picado
CH = 470
CW = SRC_W * CH / SRC_H
LX, RX, CYY = 290 - CW / 2, 790 - CW / 2, 560


def confetti(P, x0, y0, h, u, a, t):
    """La hoja (x0, y0, alto h) partida en 10 × 13 papelitos que se dispersan con u."""
    im = sheet_img(); s = h / SRC_H
    nx, ny = 10, 13
    pw, ph = SRC_W / nx, SRC_H / ny
    for j in range(ny):
        for i in range(nx):
            seed = (i * 73 + j * 151) % 997
            dx = (math.sin(seed * 1.3) * 0.5) * 150 * u
            dy = (math.cos(seed * 0.7) * 0.5) * 130 * u + 40 * u
            rot = math.sin(seed) * 80 * u
            x = x0 + i * pw * s + dx; y = y0 + j * ph * s + dy
            g = 3 * u
            with P.transform(0, 0, 1.0, rot=rot, cx=x + pw * s / 2, cy=y + ph * s / 2):
                P.img_src(im, (i * pw, j * ph, (i + 1) * pw, (j + 1) * ph),
                          (x + g, y + g, x + pw * s - g, y + ph * s - g), a, nearest=False)


def close_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        # izquierda: tiras rearmadas (con costuras rojas)
        la = prog(t, c["k0"] - 0.1, c["k0"] + 0.4)
        sw = SW * CH / SRC_H
        for k in range(N):
            strip(P, k, LX + k * sw + 2 * (k - (N - 1) / 2) * 0.3, CYY, CH, la, shadow=k == 0)
        sa = prog(t, c["tiras"] - 0.1, c["tiras"] + 0.4)
        for k in range(1, N):
            P.line(LX + k * sw, CYY, LX + k * sw, CYY + CH, L.RED, 0.55 * sa * pulse(t, c["delatan"] - 0.2 + 0.03 * k, 0.9) + 0.2 * sa, w=2)
        check(P, 290, CYY + CH + 90, 38, prog(t, c["si"] - 0.1, c["si"] + 0.3), rgb=L.RED)
        # derecha: papel picado
        ra = prog(t, c["eso"] - 0.2, c["eso"] + 0.3)
        u = prog(t, c["tritura"] - 0.1, c["tritura"] + 0.9, out_cubic)
        if ra > 0:
            confetti(P, RX, CYY, CH, u, ra, t)
            qbadge(P, 790, CYY + CH + 90, prog(t, c["picado"] - 0.1, c["picado"] + 0.3), 38)
        P.text("TIRAS", 290, 520, 34, L.GRAY, la * (1 - _loop(t)), face=C.FONT_BOLD, tracking=3)
        P.text("PAPEL PICADO", 790, 520, 34, L.GRAY, ra * (1 - _loop(t)), face=C.FONT_BOLD, tracking=3)


def _loop(t):
    return prog(t, CUE["end"] - 0.9, CUE["end"] - 0.1, in_out_cubic)


# =============================================================== setup
def setup(tl, data, episode):
    global TL, EP, CHUNKS, CUE
    TL, EP = tl, episode
    c = {}
    c["armarla"] = T("hook", "armarla")
    c["p0"] = T("problema"); c["veinte"] = T("problema", "20"); c["trill"] = T("problema", "trillones")
    c["c0"] = T("pista"); c["cuchilla"] = T("pista", "cuchilla"); c["mitad"] = T("pista", "mitad")
    c["vecina"] = T("pista", "vecina"); c["bordes"] = T("pista", "bordes"); c["calzan"] = T("pista", "calzan")
    c["m0"] = T("metodo"); c["compara"] = T("metodo", "compara"); c["borde"] = T("metodo", "borde")
    c["nota"] = T("metodo", "nota"); c["une"] = T("metodo", "Une"); c["sigue"] = T("metodo", "sigue")
    c["t0"] = T("prueba"); c["mezcl"] = T("prueba", "mezcladas"); c["azar"] = T("prueba", "azar")
    c["acerto"] = T("prueba", "Acertó"); c["uniones"] = T("prueba", "uniones"); c["armada"] = T("prueba", "armada")
    c["r0"] = T("real"); c["nueve"] = T("real", "9.000"); c["gano"] = T("real", "Ganó")
    c["parejas"] = T("real", "parejas"); c["personas"] = T("real", "personas")
    c["revisaban"] = T("real", "revisaban"); c["dias"] = T("real", "días")
    c["k0"] = T("cierre"); c["tiras"] = T("cierre", "tiras"); c["si"] = T("cierre", "sí", which=1)
    c["delatan"] = T("cierre", "delatan"); c["eso"] = T("cierre", "eso"); c["tritura"] = T("cierre", "tritura"); c["picado"] = T("cierre", "picado")
    c["end"] = tl.duration
    CUE = c
    CHUNKS = tl.chunks(SUB.measure, max_words=4)


def scene_alpha(t):
    c = CUE
    return {
        "hook": window(t, -1, c["p0"] + 0.15, 0.01, FADE),
        "problem": window(t, c["p0"] - 0.15, c["c0"] + 0.15, FADE, FADE),
        "clue": window(t, c["c0"] - 0.15, c["m0"] + 0.15, FADE, FADE),
        "method": window(t, c["m0"] - 0.15, c["t0"] + 0.15, FADE, FADE),
        "test": window(t, c["t0"] - 0.15, c["r0"] + 0.15, FADE, FADE),
        "real": window(t, c["r0"] - 0.15, c["k0"] + 0.15, FADE, FADE),
        "close": window(t, c["k0"] - 0.15, c["end"] + 1, FADE, 0.01) * (1 - _loop(t)),
    }


def compose(P, t):
    al = scene_alpha(t)
    hook_scene(P, t, al["hook"])
    problem_scene(P, t, al["problem"])
    clue_scene(P, t, al["clue"])
    method_scene(P, t, al["method"])
    test_scene(P, t, al["test"])
    real_scene(P, t, al["real"])
    close_scene(P, t, al["close"])
    lp = _loop(t)
    if lp > 0:
        hook_scene(P, t, lp, tq=0.0)          # vuelve al cuadro 0 (loop)


def draw_frame(P, t):
    c = CUE
    glow = 0.5 * pulse(t, c["calzan"] - 0.1, 1.2) + 0.5 * pulse(t, c["armada"] - 0.1, 1.4) \
        + 0.4 * pulse(t, c["picado"] - 0.1, 1.2)
    L.background(P, t, glow=glow)
    compose(P, t)
    L.vignette(P, 0.5)
    header(P)
    L.sub_band(P)
    SUB.draw(P, CHUNKS, t, **L.SUB_COLORS)


def draw_cover(P, t=0.0):
    L.background(P, 1.0, glow=0.6)
    with P.transform(0, 170, 0.92, cx=540, cy=960):
        hook_scene(P, 2.4, 1, tq=2.4)
    lines = ["¿SE PUEDE", "VOLVER A ARMAR", "UNA HOJA TRITURADA?"]
    s1 = min(100, min(100 * 920 / P.text_width(l, 100, C.FONT_BLACK) for l in lines))
    for k, l in enumerate(lines):
        P.rect(60, 420 + k * 108, 1020, 420 + k * 108 + 4, L.BG, 0)
        P.text(l, 540, 520 + k * 108, s1, L.RED if k == 1 else L.FG, 1, face=C.FONT_BLACK, shadow=True)
    L.vignette(P, 0.4)
    header(P)


def sfx_cues(tl):
    c = CUE
    return [(0.2, "whoosh", 0.2), (c["armarla"], "pop", 0.25),
            (c["p0"], "whoosh_down", 0.25), (c["veinte"], "tick", 0.25), (c["trill"], "riser", 0.2),
            (c["c0"], "whoosh", 0.25), (c["cuchilla"], "tick", 0.3), (c["calzan"], "ding", 0.4),
            (c["m0"], "whoosh_down", 0.25), (c["nota"], "pop", 0.3), (c["une"] + 0.5, "tick", 0.3),
            (c["t0"], "whoosh", 0.25), (c["mezcl"], "whoosh_down", 0.2), (c["armada"], "swell", 0.35),
            (c["r0"], "whoosh_down", 0.25), (c["nueve"], "tick", 0.25), (c["revisaban"], "pop", 0.3),
            (c["dias"], "ding", 0.3),
            (c["k0"], "whoosh", 0.25), (c["picado"], "pop", 0.3)]


def music_kw(tl):
    c = CUE
    return {"arp_from": c["calzan"], "pulse": (c["t0"], c["armada"]), "quiet": [(c["c0"] + 0.3, c["calzan"])]}
