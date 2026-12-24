"""Escenas — «¿Cómo dibuja una app en un enredo de luces?» (stheq.ia, motion graphics).

Hilo visual: el mismo árbol con 400 luces durante todo el video. Enredo + celular con una estrella → el árbol se
desarma en un cable numerado → una luz por foto → tres luces con su ritmo → 1, 2, 4, 8… 512 → la cámara lee los
ritmos y arma el mapa en la pantalla → la estrella cae sobre el árbol → el cable se mueve y se rompe → cierre (loop).
Las posiciones y los parpadeos salen de experiment.json (código real de cada luz: su número en binario).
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
from reelforge.ease import clamp, lerp, prog, window, pulse, out_cubic, out_back, in_out_cubic, in_cubic
from reelforge import marca as L

TL = None; EP = {}; CUE = {}; CHUNKS = []
_IMG = {}
FADE = 0.35
PTS = np.array(json.loads(Path(__file__).with_name("experiment.json").read_text())["pts"])   # x centrado, y 0..690
N = len(PTS); IDS = np.arange(1, N + 1); BITS = 9
TOP, YG = 540, 1284
RNG = np.random.default_rng(5)
PH = RNG.uniform(0, 6.28, N); SHAKE = np.stack([RNG.uniform(-75, 75, N), RNG.uniform(-55, 55, N)], 1)
SHAKE = np.stack([np.convolve(SHAKE[:, k], np.ones(9) / 4, "same") for k in (0, 1)], 1)    # el cable se mueve por tramos
STAR_C, STAR_R = (0, 420), 178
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


def star_pts(cx, cy, r, rot=0.0):
    return [(cx + (r if k % 2 == 0 else r * 0.45) * math.sin(k * math.pi / 5 + rot),
             cy - (r if k % 2 == 0 else r * 0.45) * math.cos(k * math.pi / 5 + rot)) for k in range(10)]


def in_star(p):
    q = star_pts(*STAR_C, STAR_R); ins = np.zeros(len(p), bool); j = 9
    for i in range(10):
        (xi, yi), (xj, yj) = q[i], q[j]
        ins ^= ((yi > p[:, 1]) != (yj > p[:, 1])) & (p[:, 0] < (xj - xi) * (p[:, 1] - yi) / (yj - yi) + xi)
        j = i
    return ins


INS = in_star(PTS)
FIND = 236                       # la luz que se prende «en alguna parte»


def tree_body(P, cx, a=1.0, s=1.0, top=TOP):
    """Silueta del árbol: tres faldones muy oscuros y el tronco."""
    if a <= 0: return
    P.rect(cx - 30 * s, top + 690 * s, cx + 30 * s, top + 742 * s, L.BROWN, a, radius=4)
    pts = [(0, -34), (150, 235), (106, 235), (262, 470), (206, 470), (362, 706)]
    q = [(cx + x * s, top + y * s) for x, y in pts] + [(cx - x * s, top + y * s) for x, y in reversed(pts)]
    poly(P, q, L.CARD, a); poly(P, q, L.DIM, a, 4)


def wire(P, q, a, n=N, w=2.5, rgb=L.DIM):
    if a <= 0 or n < 2: return
    p = skia.Path(); p.moveTo(*map(float, q[0]))
    for x, y in q[1:n]: p.lineTo(float(x), float(y))
    P.c.drawPath(p, paint(rgb, a, w))


def leds(P, q, lv, red=None, r=5.0, a=1.0):
    """Luces: lv = brillo 0..1 por luz; red = máscara (0..1) de las que van en rojo."""
    for i, (x, y) in enumerate(q):
        if x < -40 or x > 1120: continue
        v = float(lv[i]); x = float(x); y = float(y)
        P.circle(x, y, r * 0.72, L.DIM, a)
        if v <= 0.02: continue
        rgb = L.RED if red is not None and red[i] > 0.5 else L.FG
        if v > 0.3: P.circle(x, y, r * 2.6, rgb, 0.20 * v * a)
        P.circle(x, y, r * (0.8 + 0.35 * v), rgb, v * a)


def place(cx, s=1.0, top=TOP, pts=None):
    return (PTS if pts is None else pts) * s + [cx, top]


def twinkle(t, lo=0.35, hi=0.85):
    return lo + (hi - lo) * (0.5 + 0.5 * np.sin(1.7 * t + PH))


def bitlv(t, t0, step):
    """Brillo de cada luz según su código: un bit cada `step` s, con subida y bajada suaves."""
    k = (t - t0) / step
    if k < 0: return np.full(N, 0.5)
    b = int(k) % BITS; u = clamp((k - int(k)) / 0.35)
    now = (IDS >> b) & 1; prv = (IDS >> ((b - 1) % BITS)) & 1
    return 0.08 + 0.92 * (prv + (now - prv) * u)


def phone(P, x, y, w=230, h=430, a=1.0):
    if a <= 0: return
    P.rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2, L.BG, a, radius=34)
    P.rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2, L.FG, a, stroke=6, radius=34)
    P.rect(x - 28, y - h / 2 + 16, x + 28, y - h / 2 + 24, L.GRAY, a, radius=4)


def flash(P, x, y, v):
    if v > 0:
        P.circle(x, y, 26, L.FG, v); P.circle(x, y, 80, L.FG, 0.35 * v, blur=24)


# =============================================================== 1 · gancho
def hook_scene(P, t, a):
    if a <= 0: return
    c = CUE; cx = 392
    with P.layer(a):
        tree_body(P, cx)
        q = place(cx)
        n = int(lerp(150, N, prog(t, 0.0, c["como0"] - 0.35, in_out_cubic)))
        wire(P, q, 1, n)
        st = prog(t, c["estrella"] - 0.1, c["estrella"] + 0.45)
        lv = twinkle(t) * (np.arange(N) < n) * (1 - 0.88 * st * ~INS)
        lv = np.where(INS, lerp(0, 1, st) + lv * (1 - st), lv)
        leds(P, q, lv, red=INS * st)
        if n < N:
            x, y = q[n - 1]; P.circle(x, y, 13, L.RED, 1)
        px, py = 878, 960
        phone(P, px, py)
        da = prog(t, c["app"] - 0.1, c["dibujar"] + 0.5, in_out_cubic)
        sp = star_pts(px, py, 78); sp.append(sp[0])
        k = da * 10
        for i in range(10):
            f = clamp(k - i)
            if f > 0: P.line(*sp[i], *sp[i + 1], L.RED, 1, w=9, frac=f)
        qbadge(P, px, py, (1 - prog(t, c["app"] - 0.35, c["app"] - 0.1)), 46)
        for j in range(3):
            u = (t * 0.9 + j / 3) % 1
            P.c.drawArc(skia.Rect(px - 140 - 70 * u, py - 300 - 70 * u, px + 20 + 70 * u, py - 140 + 70 * u), 150, 60, False,
                        paint(L.RED, 0.8 * st * math.sin(math.pi * u), 6))


# =============================================================== 2 · un cable numerado
def cable_scene(P, t, a):
    if a <= 0: return
    c = CUE; cx = 540
    with P.layer(a):
        go = prog(t, c["b_cable"] - 0.35, c["b_cable"] + 0.6, in_out_cubic); back = prog(t, c["pero"] - 0.35, c["pero"] + 0.65, in_out_cubic)
        u = go * (1 - back)
        body = 1 - u
        tree_body(P, cx, body)
        base = place(lerp(392, cx, prog(t, c["c0"] - 0.15, c["c0"] + 0.5, in_out_cubic)))
        i = np.arange(N); off = -60 * max(0, t - c["b_cable"] - 0.6)
        lx = 150 + 118 * i + off * 0.9; ly = 850 + 42 * np.sin(lx / 118)
        q = base * (1 - u) + np.stack([lx, ly], 1) * u
        wire(P, q, 1, w=lerp(2.5, 7, u))
        r = lerp(5, 24, u)
        lv = twinkle(t) * (1 - u) * (1 - back) + 0.12 * u + 0.0
        red = np.zeros(N)
        for k, key in enumerate(("uno", "dos", "tres")):
            v = prog(t, c[key] - 0.05, c[key] + 0.15); lv[k] = max(lv[k], v * u); 
        on = prog(t, c["cualquiera"] - 0.1, c["cualquiera"] + 0.15)
        # «cualquiera»: una en rojo que, al volver, queda perdida en el árbol
        sel = 7
        red[sel] = 1; lv[sel] = max(lv[sel], on * (1 - back)) if on > 0 else lv[sel]
        if on <= 0: red[sel] = 0
        leds(P, q, lv, red, r=r)
        for k in range(14):
            na = clamp((u - 0.85) / 0.15)
            if 0 < q[k][0] < 1080: P.text(str(k + 1), float(q[k][0]), float(q[k][1]) + 84, 44, L.RED if k == sel and on > 0 else L.FG, na * (1 if k > 2 else 1), face=C.FONT_BOLD)
        if back > 0.6:
            b2 = clamp((back - 0.6) / 0.4)
            P.circle(cx, TOP + 380, 300, L.BG, 0.0)
            qbadge(P, cx, TOP + 400, prog(t, c["donde"] - 0.15, c["donde"] + 0.2), 92)
            for k in range(3):
                x = cx + 250 * math.cos(t * 1.6 + k * 2.1); y = TOP + 420 + 170 * math.sin(t * 1.6 + k * 2.1)
                P.circle(x, y, 34, L.RED, 0.9 * b2 * prog(t, c["donde"] - 0.1, c["donde"] + 0.2), stroke=6)


# =============================================================== 3 · una por una
def one_scene(P, t, a):
    if a <= 0: return
    c = CUE; cx = 392
    with P.layer(a):
        tree_body(P, cx); q = place(cx); wire(P, q, 1)
        slow = max(0.0, (t - c["prende"]) / 0.62) + 1
        fast = prog(t, c["cuatro"] - 0.1, c["fotos"] + 0.3, in_cubic)
        n = slow if t < c["cuatro"] - 0.1 else lerp((c["cuatro"] - 0.1 - c["prende"]) / 0.62 + 1, N, fast)
        k = int(clamp(n, 1, N)); fr = n - int(n)
        lv = np.zeros(N); lv[k - 1] = 1
        if fast > 0: lv[max(0, k - 12):k] = np.linspace(0.2, 1, min(12, k))
        red = np.ones(N)
        leds(P, q, np.where(np.arange(N) < k - 1, np.maximum(lv, 0.10), lv), red)
        x, y = q[k - 1]; P.circle(float(x), float(y), 24, L.RED, 1, stroke=5)
        px, py = 878, 960; phone(P, px, py)
        flash(P, px, py - 285, (1 - fr) ** 3 if fast == 0 else 0.5 + 0.2 * math.sin(t * 9))
        P.text(str(k), px, py + 22, 92, L.RED if k == N else L.FG, 1, face=C.FONT_BLACK)
        P.text("foto" if k == 1 else "fotos", px, py + 78, 40, L.GRAY, 1, face=C.FONT_BOLD)


# =============================================================== 4 · el ritmo
ROW_Y = (640, 860, 1080); ROW_ID = (181, 90, 311)


def rhythm_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        zoom = prog(t, c["ritmo"] - 0.75, c["ritmo"] + 0.05, in_out_cubic)
        step = 0.42; t0 = c["todas"] - 0.2
        q = place(540); lv = bitlv(t, t0, step)
        if zoom < 1:
            with P.layer(1 - zoom):
                tree_body(P, 540); wire(P, q, 1); leds(P, q, lv)
        t1 = c["ritmo"] - 0.1
        for y1, idn in zip(ROW_Y, ROW_ID):
            x, y = q[idn - 1]
            if zoom <= 0: continue
            k = (t - t1) / step; kk = clamp(k, 0, 999)
            xx, yy = lerp(x, 180, zoom), lerp(y, y1, zoom); r = lerp(6, 52, zoom)
            b = int(kk) % BITS; on = (idn >> b) & 1
            v = lv[idn - 1] if k < 0 else on * 1.0
            if k >= 0:
                p0 = (idn >> ((b - 1) % BITS)) & 1; f = clamp((kk - int(kk)) / 0.3); v = p0 + (on - p0) * f
            P.circle(xx, yy, r, L.CARD, 1); P.circle(xx, yy, r, L.GRAY, 1, stroke=4)
            P.circle(xx, yy, r * 1.7, L.FG, 0.3 * v * zoom, blur=22); P.circle(xx, yy, r * 0.86, L.FG, v)
            for j in range(BITS):
                ca = clamp(zoom * 2 - 1); x0 = 290 + j * 78; bit = (idn >> j) & 1
                seen = j <= kk if k >= 0 else False
                P.rect(x0, y1 - 32, x0 + 60, y1 + 32, L.CARD, ca, radius=10)
                if seen and bit: P.rect(x0, y1 - 32, x0 + 60, y1 + 32, L.FG, ca, radius=10)
                P.rect(x0, y1 - 32, x0 + 60, y1 + 32, L.RED if j == b and k >= 0 else L.DIM, ca, stroke=5 if j == b else 3, radius=10)
            na = prog(t, c["nombre"] - 0.15, c["nombre"] + 0.3)
            P.text(f"luz {idn}", 290, y1 - 58, 44, L.RED, na, face=C.FONT_BLACK, align="left")


# =============================================================== 5 · cada destello duplica
def double_scene(P, t, a):
    if a <= 0: return
    c = CUE
    ts = [c["d1"], c["d2"], c["d3"]]
    a0, a1 = c["dupl"], c["nueve"] + 0.15
    ts += [a0 + (a1 - a0) * k / 5 for k in range(6)]
    with P.layer(a):
        Y = [700 + k * 58 for k in range(10)]
        def xs(l): n = 2 ** l; return [540 + 900 * ((i + 0.5) / n - 0.5) for i in range(n)]
        lev = 0
        for l in range(10):
            u = 1.0 if l == 0 else prog(t, ts[l - 1] - 0.1, ts[l - 1] + 0.3)
            if u <= 0: break
            if l > 0 and t >= ts[l - 1]: lev = l
            X = xs(l); par = xs(l - 1) if l else None
            r = max(1.6, 13 - 1.5 * l)
            for i, x in enumerate(X):
                y = Y[l]
                if l:
                    xp = par[i // 2]; x = lerp(xp, x, u); y = lerp(Y[l - 1], Y[l], u)
                    if l < 8: P.line(xp, Y[l - 1], x, y, L.DIM, 0.9, w=max(1, 4 - 0.5 * l))
                P.circle(x, y, r, L.RED if l == 9 else L.FG, 1 if (i % 2 == 0 or l == 0 or l == 9) else 0.55)
        q0 = 1 - prog(t, c["d1"] - 0.35, c["d1"] - 0.05)
        qbadge(P, 540, 590, q0 * prog(t, c["n0"], c["n0"] + 0.3), 60)
        if lev:
            s = 1 + 0.12 * pulse(t, ts[lev - 1] - 0.05, 0.35)
            P.text(f"{2 ** lev}", 770, 628, 150 * s, L.RED if lev in (3, 9) else L.FG, 1, face=C.FONT_BLACK)
            P.text("luces", 770, 672, 36, L.GRAY, 1, face=C.FONT_BOLD)
            P.text(f"{lev}", 300, 628, 150, L.FG, 1, face=C.FONT_BLACK)
            P.text("destello" if lev == 1 else "destellos", 300, 672, 36, L.GRAY, 1, face=C.FONT_BOLD)
            P.arrow(430, 580, 560, 580, L.GRAY, 1, w=6, head=24)


# =============================================================== 6 · el mapa  ·  7 · la estrella  ·  8 · se mueve
def mini(P, px, py, n_on, a, star=0.0, moved=0.0):
    s = 0.30
    for i in range(N):
        if i < n_on:
            x, y = px + PTS[i, 0] * s, py - 105 + PTS[i, 1] * s
            P.circle(x, y, 2.7, L.RED if star > 0.5 and INS[i] else L.FG, a * (0.35 if star > 0.5 and not INS[i] else 1))


def map_scene(P, t, a):
    if a <= 0: return
    c = CUE; cx = 388; px, py = 886, 930
    with P.layer(a):
        tree_body(P, cx)
        mv = prog(t, c["mueve"] - 0.1, c["mueve"] + 0.7, in_out_cubic)
        q = place(cx, pts=PTS + SHAKE * mv); wire(P, q, 1)
        t0 = c["m0"] - 0.1; step = (c["anota"] - 0.1 - t0) / BITS
        scan = prog(t, c["anota"] - 0.1, c["mapa"] + 0.1, lambda u: clamp(u))
        st = prog(t, c["prenden"] - 0.15, c["prenden"] + 0.35)
        lv = bitlv(t, t0, step) if t < c["anota"] - 0.1 else np.full(N, 0.55)
        n = int(scan * N)
        # la estrella baja sobre el árbol
        fall = prog(t, c["pones"] - 0.1, c["encima"] + 0.15, in_out_cubic)
        lv = np.where(INS, lerp(0.6, 1.0, st), lerp(0.6, 0.06, st)) if t > c["pones"] - 0.2 else lv
        re = prog(t, c["nuevo"] - 0.35, c["nuevo"] + 0.05)
        if re > 0: lv = lv * (1 - re) + bitlv(t, c["nuevo"] - 0.35, 0.4) * re
        leds(P, q, lv, red=INS * st * (1 - re))
        if 0 < scan < 1:                                   # la que se está anotando
            x, y = q[min(N - 1, n)]; P.circle(float(x), float(y), 22, L.RED, 1, stroke=5)
            P.line(float(x) + 24, float(y), px - 116, py - 105 + PTS[min(N - 1, n), 1] * 0.30, L.RED, 0.5, w=3)
        # visor de la cámara
        va = window(t, c["m0"], c["mapa"] + 0.2, 0.3, 0.4)
        for sx in (-1, 1):
            for sy in (-1, 1):
                X, Y = cx + sx * 345, 880 + sy * 392
                P.line(X, Y, X - sx * 60, Y, L.RED, va, w=7); P.line(X, Y, X, Y - sy * 60, L.RED, va, w=7)
        phone(P, px, py, 236, 480)
        mini(P, px, py, n, 1 - re, star=st)
        P.text("mapa", px, py - 160, 46, L.RED, prog(t, c["mapa"] - 0.1, c["mapa"] + 0.25) * (1 - mv), face=C.FONT_BLACK)
        P.text(str(n), px, py + 190, 44, L.GRAY, window(t, c["anota"], c["pones"] - 0.2, 0.2, 0.3), face=C.FONT_BOLD)
        if fall > 0 and mv < 1:
            cy = lerp(300, TOP + STAR_C[1], fall); o = star_pts(cx, cy, STAR_R * lerp(1.15, 1, fall))
            poly(P, o, L.RED, clamp(fall * 3) * (1 - mv), 6)
        xa = prog(t, c["sirve"] - 0.1, c["sirve"] + 0.2) * (1 - re)
        if xa > 0:
            P.line(px - 90, py - 110, px + 90, py + 130, L.RED, xa, w=14, frac=xa); P.line(px + 90, py - 110, px - 90, py + 130, L.RED, xa, w=14, frac=xa)
        if re > 0:
            with P.transform(0, 0, 1, rot=t * 200, cx=px, cy=py):
                P.c.drawArc(skia.Rect(px - 62, py - 62, px + 62, py + 62), 0, 280, False, paint(L.RED, re, 13))
                P.arrow(px + 62 * math.cos(math.radians(262)), py + 62 * math.sin(math.radians(262)), px + 62 * math.cos(math.radians(296)), py + 62 * math.sin(math.radians(296)), L.RED, re, w=2, head=40)


# =============================================================== 9 · cierre
def close_scene(P, t, a):
    if a <= 0: return
    c = CUE; cx = 392
    with P.layer(a):
        tree_body(P, cx); q = place(cx); wire(P, q, 1)
        w = prog(t, c["pregunta"], c["donde2"] + 0.35, in_out_cubic)
        # una ola de arriba abajo: cada luz «responde»
        front = w * 760; near = np.exp(-((PTS[:, 1] - front) / 45) ** 2) * (1 if 0 < w < 1 else 0)
        done = PTS[:, 1] < front - 20
        lv = twinkle(t, 0.3, 0.6)
        lv = np.where(done, np.where(INS, 1.0, 0.10), lv); lv = np.maximum(lv, near)
        leds(P, q, lv, red=INS & done)
        px, py = 878, 960; phone(P, px, py)
        qa = prog(t, c["k0"] - 0.05, c["k0"] + 0.3) * (1 - prog(t, c["pregunta"] - 0.3, c["pregunta"]))
        qbadge(P, px, py, qa, 46)
        sp = star_pts(px, py, 78); poly(P, sp, L.RED, prog(t, c["pregunta"], c["pregunta"] + 0.4), 9)


# =============================================================== setup
def setup(tl, data, episode):
    global TL, EP, CHUNKS, CUE
    TL, EP = tl, episode
    c = {}
    c["como0"] = T("hook", "Cómo"); c["app"] = T("hook", "app"); c["dibujar"] = T("hook", "dibujar"); c["estrella"] = T("hook", "estrella")
    c["c0"] = T("cable"); c["b_cable"] = T("cable", "cable"); c["uno"] = T("cable", "uno"); c["dos"] = T("cable", "dos"); c["tres"] = T("cable", "tres")
    c["cualquiera"] = T("cable", "cualquiera"); c["pero"] = T("cable", "pero"); c["donde"] = T("cable", "dónde")
    c["u0"] = T("una"); c["prende"] = T("una", "prende"); c["cuatro"] = T("una", "cuatrocientas"); c["fotos"] = T("una", "fotos", end=True)
    c["r0"] = T("ritmo"); c["todas"] = T("ritmo", "parpadeen"); c["ritmo"] = T("ritmo", "ritmo"); c["nombre"] = T("ritmo", "nombre")
    c["n0"] = T("cuantos"); c["d1"] = T("cuantos", "dos"); c["d2"] = T("cuantos", "cuatro"); c["d3"] = T("cuantos", "ocho")
    c["dupl"] = T("cuantos", "duplicando"); c["nueve"] = T("cuantos", "nueve"); c["quin"] = T("cuantos", "quinientas")
    c["m0"] = T("mapa"); c["anota"] = T("mapa", "anota"); c["mapa"] = T("mapa", "mapa")
    c["e0"] = T("dibujo"); c["pones"] = T("dibujo", "pones"); c["encima"] = T("dibujo", "encima"); c["prenden"] = T("dibujo", "prenden")
    c["v0"] = T("mover"); c["mueve"] = T("mover", "mueve"); c["sirve"] = T("mover", "sirve"); c["nuevo"] = T("mover", "nuevo")
    c["k0"] = T("cierre"); c["pregunta"] = T("cierre", "preguntas"); c["donde2"] = T("cierre", "dónde")
    c["end"] = tl.duration
    CUE = c
    CHUNKS = tl.chunks(SUB.measure, max_words=4)


def scene_alpha(t):
    c = CUE
    def w(a, b): return window(t, a - 0.15, b + 0.15, FADE, FADE)
    return {"hook": window(t, -1, c["c0"] + 0.15, 0.01, FADE), "cable": w(c["c0"], c["u0"]), "one": w(c["u0"], c["r0"]),
            "rhythm": w(c["r0"], c["n0"]), "double": w(c["n0"], c["m0"]), "map": w(c["m0"], c["k0"]),
            "close": window(t, c["k0"] - 0.15, c["end"], FADE, 0.5), "loop": prog(t, c["end"] - 0.5, c["end"] - 0.05)}


def compose(P, t):
    al = scene_alpha(t)
    hook_scene(P, t, al["hook"]); cable_scene(P, t, al["cable"]); one_scene(P, t, al["one"]); rhythm_scene(P, t, al["rhythm"])
    double_scene(P, t, al["double"]); map_scene(P, t, al["map"]); close_scene(P, t, al["close"])
    if al["loop"] > 0: hook_scene(P, t - CUE["end"], al["loop"])


def draw_frame(P, t):
    c = CUE
    glow = 0.6 * pulse(t, c["estrella"] - 0.1, 1.2) + 0.5 * pulse(t, c["quin"] - 0.1, 1.2) + 0.7 * pulse(t, c["prenden"], 1.4)
    L.background(P, t, glow=glow)
    compose(P, t)
    L.vignette(P, 0.5)
    header(P)
    L.sub_band(P)
    SUB.draw(P, CHUNKS, t, **L.SUB_COLORS)


def draw_cover(P, t=0.0):
    L.background(P, 1.0, glow=0.6)
    with P.transform(0, 330, 1.0, cx=540, cy=960):
        tree_body(P, 540); q = place(540); wire(P, q, 1)
        leds(P, q, np.where(INS, 1.0, 0.25), red=INS, r=6)
    lines = ["¿CÓMO DIBUJAS", "UNA ESTRELLA EN", "ESTE ENREDO?"]
    s1 = min(110, min(110 * 900 / P.text_width(l, 110, C.FONT_BLACK) for l in lines))
    for k, l in enumerate(lines):
        P.text(l, 540, 450 + k * 112, s1, L.RED if k == 2 else L.FG, 1, face=C.FONT_BLACK)
    L.vignette(P, 0.4)
    header(P)


def sfx_cues(tl):
    c = CUE
    return [(0.0, "whoosh", 0.22), (c["app"], "pop", 0.25), (c["estrella"], "ding", 0.35), (c["b_cable"] - 0.3, "whoosh", 0.25),
            (c["uno"], "tick", 0.35), (c["dos"], "tick", 0.35), (c["tres"], "tick", 0.35), (c["cualquiera"], "pop", 0.3),
            (c["pero"] - 0.2, "whoosh_down", 0.25), (c["donde"], "thump", 0.3), (c["prende"], "tick", 0.3), (c["cuatro"], "riser", 0.2),
            (c["fotos"], "thump", 0.3), (c["todas"], "whoosh", 0.22), (c["ritmo"], "pop", 0.3), (c["nombre"], "ding", 0.35),
            (c["d1"], "tick", 0.35), (c["d2"], "tick", 0.35), (c["d3"], "pop", 0.3), (c["dupl"], "riser", 0.2), (c["quin"], "ding", 0.4),
            (c["m0"], "whoosh", 0.22), (c["anota"], "tick", 0.3), (c["mapa"], "ding", 0.35), (c["pones"], "whoosh_down", 0.25),
            (c["prenden"], "swell", 0.3), (c["mueve"], "whoosh", 0.3), (c["sirve"], "thump", 0.35), (c["nuevo"], "pop", 0.3),
            (c["k0"], "whoosh_down", 0.22), (c["donde2"], "swell", 0.35)]


def music_kw(tl):
    c = CUE
    return {"arp_from": c["r0"], "pulse": (c["n0"], c["m0"]), "quiet": [(c["donde"] - 0.2, c["u0"])]}
