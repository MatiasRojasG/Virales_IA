"""Escenas — «¿Cómo reconoce Shazam una canción en un bar lleno de ruido?» (stheq.ia, motion graphics).

Hilo visual: un celular en el centro de un bar ruidoso (voces, vasos, parlante) con un «?» → la onda limpia de la
canción se ensucia con el ruido; compararla con millones de ondas no funciona (✗) → la onda se convierte en un mapa
(espectrograma real del experimento) → quedan solo los picos: los que tapó el ruido se apagan, los de la canción
sobreviven → estrellas y constelación (huella) → pares de estrellas: tono 1, tono 2 y tiempo → código → la constelación
de la grabación se desliza sobre la de la canción y, en el desfase correcto, las coincidencias saltan y se alinean →
datos del experimento (300 canciones, ruido ×4, ≈7 % de códigos, 60/60) → el celular muestra la constelación y acierta.
Todos los puntos, el mapa y los conteos salen de experiment.py (datos.npz).
"""
from __future__ import annotations
import math
from pathlib import Path
import numpy as np
import skia
from PIL import Image
from reelforge import config as C
from reelforge import subtitles as SUB
from reelforge.draw import paint
from reelforge.ease import clamp, lerp, prog, window, pulse, out_cubic, out_back, in_out_cubic, smooth
from reelforge import marca as L

HERE = Path(__file__).resolve().parent
COVER = False
TL = None; EP = {}; CUE = {}; CHUNKS = []
_IMG = {}
FADE = 0.35

# ------------------------------------------------------------------ datos del experimento
with np.load(HERE / "datos.npz") as _z:
    D = {k: _z[k] for k in _z.files}
FMAX = 470                                  # bins de frecuencia que se muestran
NT = D["S_noisy"].shape[1]                  # cuadros de tiempo de la consulta (5 s)
OFF = int(D["meta"][1])                     # desfase real de la consulta dentro de la ventana de la canción


def _pts(f, t):
    m = f < FMAX
    return np.stack([t[m], f[m]], 1).astype(float)


QP = _pts(D["q_f"], D["q_t"])               # picos de la grabación con ruido
CP = _pts(D["c_f"], D["c_t"])               # picos de la canción limpia (mismo tramo)
SP = _pts(D["s_f"], D["s_t"])               # picos de la canción (ventana de 9 s)


def _match(A, B, df=3, dt=1):
    """Para cada punto de A, ¿hay uno de B cerca? (máscara)."""
    if len(A) == 0 or len(B) == 0: return np.zeros(len(A), bool)
    d_t = np.abs(A[:, None, 0] - B[None, :, 0]); d_f = np.abs(A[:, None, 1] - B[None, :, 1])
    return ((d_t <= dt) & (d_f <= df)).any(1)


Q_SURV = _match(QP, CP)                     # picos de la grabación que son de la canción
C_LOST = ~_match(CP, QP)                    # picos de la canción que tapó el ruido


def count_at(shift):
    return int(_match(QP + np.array([shift, 0.0]), SP).sum())


SHIFTS = np.arange(-30, OFF + 31)
COUNTS = {int(s): count_at(s) for s in SHIFTS}
BEST = COUNTS[OFF]

# mapa
MX0, MY0, MX1, MY1 = 120, 560, 960, 1150


def mxy(p):
    return MX0 + p[0] / (NT - 1) * (MX1 - MX0), MY1 - p[1] / FMAX * (MY1 - MY0)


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


# =============================================================== imágenes del espectrograma
def spec_img(key):
    if key not in _IMG:
        S = D[key][:FMAX][::-1]
        lo, hi = np.percentile(S, 35), np.percentile(S, 99.7)
        v = np.clip((S - lo) / (hi - lo), 0, 1) ** 1.6
        rgba = np.zeros(v.shape + (4,), np.uint8)
        rgba[..., 0] = rgba[..., 1] = rgba[..., 2] = 242
        rgba[..., 3] = (v * 255).astype(np.uint8)
        _IMG[key] = skia.Image.fromarray(np.ascontiguousarray(rgba), colorType=skia.kRGBA_8888_ColorType)
    return _IMG[key]


# =============================================================== piezas
def note(P, x, y, s=1.0, rgb=None, a=1.0):
    if a <= 0: return
    rgb = rgb or L.FG
    P.circle(x - 10 * s, y + 22 * s, 12 * s, rgb, a)
    P.line(x + 1 * s, y + 22 * s, x + 1 * s, y - 26 * s, rgb, a, w=5 * s)
    P.line(x + 1 * s, y - 26 * s, x + 20 * s, y - 14 * s, rgb, a, w=5 * s)


def star(P, x, y, r, rgb, a, tw=0.0):
    if a <= 0: return
    P.circle(x, y, r * 2.6, rgb, 0.22 * a, blur=r * 1.2)
    P.circle(x, y, r * (1 + 0.18 * tw), rgb, a)


def phone(P, x, y, a=1.0, t=0.0, listen=1.0, found=0.0, stars=0.0):
    """Celular de frente; pantalla con ondas de «escuchando», la constelación o el ✓ final."""
    if a <= 0: return
    w, h = 300, 560
    with P.layer(a):
        P.rect(x - w / 2 - 8, y - h / 2 + 20, x + w / 2 + 8, y + h / 2 + 30, L.BG, 0.8, radius=52, blur=22)
        P.rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2, L.FG, 1, radius=48)
        P.rect(x - w / 2 + 14, y - h / 2 + 14, x + w / 2 - 14, y + h / 2 - 14, L.BG, 1, radius=36)
        P.rect(x - 40, y - h / 2 + 26, x + 40, y - h / 2 + 40, L.CARD, 1, radius=7)
        cy = y - 30
        if listen > 0:
            for k in range(3):
                ph = (t * 0.6 + k / 3) % 1
                P.circle(x, cy, 60 + 120 * ph, L.FG, 0.5 * listen * (1 - ph), stroke=4)
            P.circle(x, cy, 58, L.FG, listen)
            # micrófono
            P.rect(x - 14, cy - 30, x + 14, cy + 10, L.BG, listen, radius=14)
            P.c.drawArc(skia.Rect(x - 24, cy - 14, x + 24, cy + 22), 0, 180, False, paint(L.BG, listen, 5))
            P.line(x, cy + 22, x, cy + 32, L.BG, listen, w=5)
        if stars > 0:
            n = len(CP)
            for i, p in enumerate(CP):
                u = clamp(stars * 1.4 - i / n * 0.4)
                if u <= 0: continue
                px = x - 115 + p[0] / (NT - 1) * 230; py = cy + 95 - p[1] / FMAX * 220
                star(P, px, py, 4.5, L.FG, u * (1 - 0.6 * found), tw=math.sin(t * 5 + i))
        if found > 0:
            s = out_back(clamp(found))
            P.circle(x, cy, 66 * s, L.RED, found)
            P.line(x - 28, cy + 2, x - 6, cy + 24, L.FG, found, w=11)
            P.line(x - 6, cy + 24, x + 32, cy - 22, L.FG, found, w=11)
            note(P, x - 40, y + 165, 1.0, L.FG, found)
            P.rect(x - 10, y + 150, x + 100, y + 164, L.FG, 0.8 * found, radius=7)
            P.rect(x - 10, y + 180, x + 70, y + 192, L.GRAY, 0.8 * found, radius=6)


def person(P, x, y, s=1.0, a=1.0, rgb=None):
    if a <= 0: return
    rgb = rgb or L.GRAY
    P.circle(x, y - 60 * s, 34 * s, rgb, a)
    P.rect(x - 58 * s, y - 16 * s, x + 58 * s, y + 90 * s, rgb, a, radius=40 * s)


def speech(P, x, y, a, t, k=0):
    if a <= 0: return
    P.rect(x - 62, y - 34, x + 62, y + 34, L.CARD, a, radius=30)
    P.rect(x - 62, y - 34, x + 62, y + 34, L.GRAY, 0.7 * a, stroke=3, radius=30)
    for i in range(3):
        b = 0.5 + 0.5 * math.sin(t * 7 + i * 1.3 + k)
        P.circle(x - 30 + 30 * i, y, 8, L.FG, a * (0.4 + 0.6 * b))


def glasses(P, x, y, a, t, clink=0.0):
    if a <= 0: return
    ang = 8 * math.sin(t * 5)
    for sx in (-1, 1):
        with P.transform(x + sx * 40, y, 1.0, rot=sx * (12 + ang), cx=0, cy=0):
            p = skia.Path(); p.moveTo(-30, -60); p.lineTo(30, -60); p.lineTo(22, 60); p.lineTo(-22, 60); p.close()
            P.c.drawPath(p, paint(L.FG, 0.85 * a, 5))
            P.rect(-24, -10, 24, 56, L.GRAY, 0.35 * a)
    if clink > 0:
        for k in range(6):
            an = k * math.pi / 3
            P.line(x + 34 * math.cos(an), y - 80 + 34 * math.sin(an), x + 56 * math.cos(an), y - 80 + 56 * math.sin(an),
                   L.RED, clink * a, w=5)


def noise_wave(P, x0, y, x1, a, t, amp=26, seed=0, rgb=None):
    if a <= 0: return
    p = skia.Path(); n = 60
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        v = math.sin(i * 0.9 + t * 9 + seed) + 0.6 * math.sin(i * 2.3 - t * 13 + seed * 2) + 0.4 * math.sin(i * 4.1 + t * 17)
        yy = y + amp * v / 2
        p.moveTo(x, yy) if i == 0 else p.lineTo(x, yy)
    P.c.drawPath(p, paint(rgb or L.GRAY, a, 4))


def wave(P, arr, x0, x1, y, amp, a, rgb, w=3, n=420):
    if a <= 0: return
    idx = np.linspace(0, len(arr) - 1, n).astype(int)
    seg = len(arr) // n
    vals = np.array([np.max(np.abs(arr[i:i + max(seg, 1)])) for i in idx])
    vals = vals / (np.percentile(vals, 98) + 1e-6)
    p = skia.Path()
    for i, v in enumerate(vals):
        x = x0 + (x1 - x0) * i / (n - 1)
        h = amp * min(v, 1.1)
        p.moveTo(x, y - h); p.lineTo(x, y + h)
    P.c.drawPath(p, paint(rgb, a, w))


def cross(P, x, y, r, a):
    if a <= 0: return
    s = out_back(clamp(a))
    P.circle(x, y, r * s, L.RED, 0.9 * a)
    P.line(x - r * 0.4, y - r * 0.4, x + r * 0.4, y + r * 0.4, L.FG, a, w=12)
    P.line(x + r * 0.4, y - r * 0.4, x - r * 0.4, y + r * 0.4, L.FG, a, w=12)


# =============================================================== escenas
def bar(P, t, a, noise=1.0, listen=1.0, found=0.0, stars=0.0, qmark=0.0):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        # parlante con música (arriba a la izquierda)
        P.rect(110, 500, 230, 660, L.CARD, 1, radius=18)
        P.rect(110, 500, 230, 660, L.GRAY, 0.8, stroke=3, radius=18)
        P.circle(170, 545, 22, L.GRAY, 1, stroke=4); P.circle(170, 615, 32, L.GRAY, 1, stroke=4)
        for k in range(3):
            ph = (t * 0.5 + k / 3) % 1
            P.c.drawArc(skia.Rect(170 - 90 - 130 * ph, 580 - 90 - 130 * ph, 170 + 90 + 130 * ph, 580 + 90 + 130 * ph),
                        -40, 80, False, paint(L.FG, 0.55 * (1 - ph), 4))
        for k in range(2):
            ph = (t * 0.35 + k / 2) % 1
            note(P, 280 + 120 * ph, 560 - 60 * ph + 10 * math.sin(t * 3 + k), 0.9, L.FG, 0.9 * math.sin(math.pi * ph))
        # gente hablando y vasos
        person(P, 150, 1060, 0.9, noise); speech(P, 215, 860, noise, t, 0)
        person(P, 930, 960, 0.9, noise); speech(P, 860, 760, noise, t, 2)
        glasses(P, 900, 1225, noise, t, clink=noise * (0.5 + 0.5 * math.sin(t * 6)))
        noise_wave(P, 260, 1180, 390, 0.7 * noise, t, seed=1)
        noise_wave(P, 690, 700, 820, 0.7 * noise, t, seed=2)
        noise_wave(P, 690, 1100, 820, 0.6 * noise, t, seed=3, rgb=L.RED)
        phone(P, 540, 930, 1, t, listen=listen, found=found, stars=stars)
        if qmark > 0:
            s = out_back(clamp(qmark))
            P.circle(700, 640, 48 * s, L.RED, qmark)
            P.text("?", 700, 640 + 24 * s, 72 * s, L.FG, qmark, face=C.FONT_BLACK)


def hook_scene(P, t, a):
    if a <= 0: return
    c = CUE
    bar(P, t, a, noise=1.0, listen=1.0, qmark=prog(t, c["como"] - 0.1, c["como"] + 0.3))


def problem_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        mix = prog(t, c["voces"] - 0.3, c["voces"] + 0.6, in_out_cubic)
        y = 700 - 120 * prog(t, c["millones"] - 0.4, c["millones"] + 0.3, in_out_cubic)
        P.rect(70, y - 150, 1010, y + 150, L.CARD, 0.6, radius=28)
        wave(P, D["wave_clean"], 110, 970, y, 110, 1 - mix, L.FG)
        wave(P, D["wave_noisy"], 110, 970, y, 110, mix, L.GRAY)
        # el ruido entra desde los costados
        if 0 < mix < 1 or t < c["voces"] + 0.6:
            for k, (sx, yy) in enumerate(((-1, y - 60), (1, y + 40))):
                u = prog(t, c["voces"] - 0.5 + 0.15 * k, c["voces"] + 0.5)
                x = lerp(-80 if sx < 0 else 1160, 540, u)
                speech(P, x, yy, (1 - u) * 1.2 if u > 0 else 0, t, k)
        note(P, 120, y - 120, 0.8, L.FG, 1 - mix)
        P.pill("con ruido", 870, y - 110, 28, L.RED, mix)
        # millones de ondas para comparar
        ga = prog(t, c["millones"] - 0.3, c["millones"] + 0.4)
        if ga > 0:
            with P.layer(ga), P.clip_rect(60, 760, 1020, 1300):
                scroll = (t - c["millones"]) * 70
                for r in range(-1, 6):
                    for col in range(4):
                        x0 = 80 + col * 235; y0 = 790 + r * 120 - (scroll % 120)
                        P.rect(x0, y0, x0 + 215, y0 + 96, L.CARD, 1, radius=14)
                        seed = (int(scroll // 120) + r) * 4 + col
                        noise_wave(P, x0 + 14, y0 + 48, x0 + 200, 0.8, 0.3 * seed, amp=40, seed=seed, rgb=L.DIM)
            cross(P, 540, 1030, 90, prog(t, c["funcionaria"] - 0.2, c["funcionaria"] + 0.3))


def map_scene(P, t, a):
    """Mapa (espectrograma) → picos → estrellas → pares → código."""
    if a <= 0: return
    c = CUE
    with P.layer(a):
        rev = prog(t, c["mapa"] - 0.4, c["mapa"] + 1.0, in_out_cubic)
        # la onda con ruido se aplana hacia el mapa
        wa = 1 - prog(t, c["m0"], c["mapa"] + 0.4)
        wave(P, D["wave_noisy"], 110, 970, lerp(580, 855, prog(t, c["m0"], c["mapa"])), 110 * (1 - 0.6 * (1 - wa)), wa, L.GRAY)
        sa = (1 - 0.75 * prog(t, c["estrellas"] - 0.4, c["estrellas"] + 0.4)) * (1 - prog(t, c["huella"], c["huella"] + 0.8))
        pk = prog(t, c["intensos"] - 0.3, c["intensos"] + 0.6)
        sa *= 1 - 0.55 * pk
        if rev > 0:
            P.rect(MX0 - 10, MY0 - 10, MX1 + 10, MY1 + 10, L.CARD, 0.5 * sa, radius=16)
            with P.clip_rect(MX0, MY0, MX0 + (MX1 - MX0) * rev, MY1):
                P.img(spec_img("S_noisy"), MX0, MY0, MX1, MY1, sa, nearest=False)
            if rev < 1:
                xs = MX0 + (MX1 - MX0) * rev
                P.line(xs, MY0, xs, MY1, L.RED, 0.9, w=4)
        # ejes
        ax = prog(t, c["lado"] - 0.3, c["lado"] + 0.4) * (1 - prog(t, c["estrellas"] - 0.3, c["estrellas"] + 0.3))
        P.arrow(MX0, MY1 + 40, MX1, MY1 + 40, L.FG, ax, w=4, head=18)
        P.text("tiempo", MX1, MY1 + 90, 34, L.FG, ax, face=C.FONT_BOLD, align="right")
        ay = prog(t, c["arriba"] - 0.3, c["arriba"] + 0.4) * (1 - prog(t, c["estrellas"] - 0.3, c["estrellas"] + 0.3))
        P.arrow(MX0 - 40, MY1, MX0 - 40, MY0, L.FG, ay, w=4, head=18)
        P.text("agudos", MX0, MY0 - 28, 30, L.FG, ay, face=C.FONT_BOLD, align="left")
        P.text("graves", MX0, MY1 + 90, 30, L.GRAY, ay, face=C.FONT_BOLD, align="left")
        # picos de la grabación
        tap = prog(t, c["tapa"] - 0.2, c["tapa"] + 0.5)
        sob = prog(t, c["sobrevivir"] - 0.3, c["sobrevivir"] + 0.4)
        stars_a = prog(t, c["estrellas"] - 0.3, c["estrellas"] + 0.5)
        qa = pk * (1 - stars_a)
        if qa > 0:
            n = len(QP)
            for i, p in enumerate(QP):
                u = clamp((pk * 1.5) - i / n * 0.5)
                x, y = mxy(p)
                if Q_SURV[i]:
                    star(P, x, y, 6 + 3 * pulse(t, c["sobrevivir"], 0.7), L.FG, qa * u)
                else:
                    rgb = tuple(lerp(L.FG[j], L.RED[j], tap) for j in range(3))
                    P.circle(x, y, 6, rgb, qa * u * (1 - 0.6 * sob))
            # los que tapó el ruido
            for p in CP[C_LOST]:
                x, y = mxy(p)
                P.circle(x, y, 9, L.GRAY, 0.8 * tap * (1 - sob) * qa, stroke=3)
        # constelación limpia de la canción (estrellas)
        if stars_a > 0:
            pa = prog(t, c["pares"] - 0.3, c["pares"] + 0.4)
            ha = prog(t, c["huella"] - 0.3, c["huella"] + 0.9)
            # líneas de constelación (vecino siguiente en el tiempo)
            for i in range(len(CP) - 1):
                x0, y0 = mxy(CP[i]); x1, y1 = mxy(CP[i + 1])
                P.line(x0, y0, x1, y1, L.GRAY, 0.35 * ha * (1 - pa) * stars_a, w=2, frac=ha)
            for i, p in enumerate(CP):
                x, y = mxy(p)
                star(P, x, y, 6, L.FG, stars_a * (1 - 0.55 * pa), tw=math.sin(t * 4 + i * 1.7))
        pairs_part(P, t)


def _pair_targets():
    """Ancla cerca del centro y sus vecinos en la zona objetivo (misma regla que experiment.py)."""
    mid = np.argmin(np.abs(CP[:, 0] - NT * 0.35) + np.abs(CP[:, 1] - FMAX * 0.45) * 0.3)
    a = CP[mid]
    tg = [j for j in range(len(CP)) if 1 <= CP[j, 0] - a[0] <= 50 and abs(CP[j, 1] - a[1]) <= 80][:4]
    return mid, tg


ANCHOR, TARGETS = None, None


def pairs_part(P, t):
    c = CUE
    pa = prog(t, c["pares"] - 0.3, c["pares"] + 0.4)
    if pa <= 0: return
    fade = 1 - prog(t, c["mt0"] - 0.4, c["mt0"] + 0.1)
    if fade <= 0: return
    with P.layer(fade):
        ax, ay = mxy(CP[ANCHOR])
        # zona objetivo
        zx1, _ = mxy((CP[ANCHOR][0] + 50, 0))
        _, zy0 = mxy((0, min(FMAX, CP[ANCHOR][1] + 80))); _, zy1 = mxy((0, max(0, CP[ANCHOR][1] - 80)))
        P.rect(ax + 6, zy0, zx1, zy1, L.FG, 0.06 * pa, radius=12)
        P.rect(ax + 6, zy0, zx1, zy1, L.GRAY, 0.6 * pa, stroke=2, radius=12)
        for k, j in enumerate(TARGETS):
            u = prog(t, c["pares"] + 0.15 * k, c["pares"] + 0.15 * k + 0.5)
            x, y = mxy(CP[j])
            P.line(ax, ay, x, y, L.RED if k == 0 else L.FG, (1.0 if k == 0 else 0.6) * pa, w=5 if k == 0 else 3, frac=u)
            star(P, x, y, 8, L.FG, pa * u)
        star(P, ax, ay, 11, L.RED, pa)
        # tono 1, tono 2 y tiempo (primer par)
        j = TARGETS[0]; bx, by = mxy(CP[j])
        l1 = prog(t, c["tonos"] - 0.2, c["tonos"] + 0.3)
        P.pill("tono 1", ax - 10, ay - 62, 28, L.FG, l1)
        l2 = prog(t, c["tonos"] + 0.1, c["tonos"] + 0.5)
        P.pill("tono 2", bx + 20, by - 62, 28, L.FG, l2)
        l3 = prog(t, c["tiempo2"] - 0.2, c["tiempo2"] + 0.3)
        yb = max(ay, by) + 60
        P.line(ax, yb, bx, yb, L.RED, l3, w=4, frac=l3)
        P.line(ax, yb - 14, ax, yb + 14, L.RED, l3, w=4); P.line(bx, yb - 14, bx, yb + 14, L.RED, l3, w=4)
        P.pill("tiempo", (ax + bx) / 2, yb + 48, 28, L.RED, l3)
        # código
        ca = prog(t, c["codigo"] - 0.2, c["codigo"] + 0.4, out_back)
        if ca > 0:
            f1, f2 = int(CP[ANCHOR][1]), int(CP[j][1]); dt = int(CP[j][0] - CP[ANCHOR][0])
            P.pill(f"{f1} · {f2} · {dt}", 540, 1235, 44, L.RED, ca, fill_a=0.2)
        # todos los pares: muchos códigos
        allp = prog(t, c["buscar"] - 0.6, c["buscar"] + 0.4)
        if allp > 0:
            for i in range(len(CP)):
                if i == ANCHOR: continue
                x0, y0 = mxy(CP[i]); cnt = 0
                for j2 in range(i + 1, len(CP)):
                    if CP[j2, 0] - CP[i, 0] > 50: break
                    if CP[j2, 0] - CP[i, 0] < 1 or abs(CP[j2, 1] - CP[i, 1]) > 80: continue
                    x1, y1 = mxy(CP[j2])
                    P.line(x0, y0, x1, y1, L.FG, 0.22 * allp, w=2, frac=allp)
                    cnt += 1
                    if cnt >= 3: break


# ---------------------------------------------------------------- coincidencias
SX0, SX1 = 70, 1010
SC = (SX1 - SX0) / (SP[:, 0].max() + 1)
SY0, SY1 = 600, 850          # franja de la canción
QY0, QY1 = 990, 1240         # franja de la grabación


def sxy(p, y0, y1, shift=0.0):
    return SX0 + (p[0] + shift) * SC, y1 - p[1] / FMAX * (y1 - y0)


def match_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        # canción
        P.pill("canción", 160, 545, 28, L.FG, 1)
        P.rect(SX0 - 10, SY0 - 20, SX1 + 10, SY1 + 20, L.CARD, 0.5, radius=16)
        for i, p in enumerate(SP):
            x, y = sxy(p, SY0, SY1)
            star(P, x, y, 5, L.FG, 0.85)
        # grabación
        qin = prog(t, c["mt0"] - 0.1, c["mt0"] + 0.6)
        sh = lerp(-30, OFF, prog(t, c["si"] - 0.2, c["alineados"] - 0.1, in_out_cubic))
        up = prog(t, c["alineados"] + 0.1, c["alineados"] + 1.0, in_out_cubic)
        y0, y1 = lerp(QY0, SY0, up), lerp(QY1, SY1, up)
        P.pill("tu grabación", 190, lerp(QY0 - 50, SY1 + 60, up), 28, L.RED, qin)
        lost = prog(t, c["pierden"] - 0.2, c["pierden"] + 0.4)
        shi = int(round(sh))
        hit = _match(QP + np.array([shi, 0.0]), SP)
        aligned = abs(sh - OFF) < 0.6
        for i, p in enumerate(QP):
            x, y = sxy(p, y0, y1, sh)
            if not (SX0 - 20 < x < SX1 + 20): continue
            u = clamp(qin * 1.6 - i / len(QP) * 0.6)
            if hit[i]:
                if up < 0.01:
                    xs, ys = sxy(p, SY0, SY1, sh)
                    pd = paint(L.RED, 0.7 * u, 3); pd.setPathEffect(skia.DashPathEffect.Make([10, 8], 0))
                    P.c.drawLine(x, y, xs, ys, pd)
                star(P, x, y, 7 + 3 * (aligned and pulse(t, c["alineados"], 0.8)), L.RED, u)
            else:
                P.circle(x, y, 6, L.RED, u * (1 - 0.7 * lost))
        # contador
        n = COUNTS.get(shi, count_at(shi))
        ca = prog(t, c["si"] - 0.3, c["si"] + 0.2)
        P.text("coinciden", 1000, 935, 30, L.GRAY, ca * (1 - up), face=C.FONT_BOLD, align="right")
        P.text(str(n), 1000, 900, 64, L.RED if aligned else L.FG, ca * (1 - up), face=C.FONT_BLACK, align="right")
        # al alinearse: todos en la misma vertical del tiempo → histograma con un pico
        ha = prog(t, c["alineados"] + 0.6, c["alineados"] + 1.3)
        if ha > 0:
            base = 1220; xs = np.array(sorted(COUNTS))
            bw = (SX1 - SX0) / len(xs)
            P.text("desfase", SX1, base + 46, 28, L.GRAY, ha, face=C.FONT_BOLD, align="right")
            for k, s_ in enumerate(xs):
                v = COUNTS[int(s_)]; h = 300 * v / max(BEST, 1) * ha
                P.rect(SX0 + k * bw, base - h, SX0 + (k + 0.8) * bw, base, L.RED if s_ == OFF else L.GRAY,
                       ha if s_ == OFF else 0.6 * ha)
            P.line(SX0, base, SX1, base, L.GRAY, 0.7 * ha, w=2)


def stat(P, num, lab, y, a, rgb=None):
    w = P.text(num, 520, y + 30, 86, rgb or L.FG, a, face=C.FONT_BLACK, align="left")
    P.text(lab, 520 + w + 18, y + 30, 34, L.GRAY, a, face=C.FONT_BOLD, align="left")


def data_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        rows = [600, 790, 980, 1170]
        # 1) 300 canciones
        u = prog(t, c["n300"] - 0.3, c["n300"] + 0.6)
        if u > 0:
            for k in range(300):
                i, j = k % 25, k // 25
                P.circle(110 + i * 14, rows[0] - 80 + j * 14, 4.5, L.FG, clamp(u * 1.5 - k / 300 * 0.5))
            stat(P, "300", "canciones", rows[0], u)
        # 2) ruido ×4
        u = prog(t, c["ruido"] - 0.3, c["ruido"] + 0.6)
        if u > 0:
            P.rect(110, rows[1] - 50, 110 + 90 * u, rows[1] - 14, L.FG, u, radius=8)
            P.rect(110, rows[1] + 4, 110 + 360 * u, rows[1] + 40, L.RED, u, radius=8)
            note(P, 85, rows[1] - 32, 0.45, L.FG, u)
            stat(P, "×4", "más ruido", rows[1], u, L.RED)
        # 3) ≈7 % de los códigos
        u = prog(t, c["n7"] - 0.3, c["n7"] + 0.6)
        if u > 0:
            red = set([3, 18, 27, 41, 56, 72, 88])
            for k in range(100):
                i, j = k % 20, k // 20
                rgb = L.RED if k in red else L.DIM
                P.rect(110 + i * 18, rows[2] - 60 + j * 18, 110 + i * 18 + 13, rows[2] - 60 + j * 18 + 13, rgb,
                       clamp(u * 1.5 - k / 100 * 0.5), radius=3)
            stat(P, "≈7 %", "calzó", rows[2], u)
        # 4) 60 de 60
        u = prog(t, c["n60"] - 0.3, c["n60"] + 0.6)
        if u > 0:
            s = out_back(u)
            P.circle(220, rows[3], 56 * s, L.RED, u)
            P.line(192, rows[3] + 2, 212, rows[3] + 22, L.FG, u, w=10); P.line(212, rows[3] + 22, 250, rows[3] - 20, L.FG, u, w=10)
            stat(P, "60/60", "aciertos", rows[3], u)


def close_scene(P, t, a):
    if a <= 0: return
    c = CUE
    st = prog(t, c["entera"] - 0.3, c["constelacion"] + 0.2)
    fd = prog(t, c["constelacion"] + 0.2, c["constelacion"] + 0.8)
    bar(P, t, a, noise=1.0, listen=1 - st, stars=st, found=fd)


# =============================================================== setup
def setup(tl, data, episode):
    global TL, EP, CHUNKS, CUE, ANCHOR, TARGETS
    TL, EP = tl, episode
    c = {}
    c["ruido0"] = T("hook", "ruido"); c["reconoce"] = T("hook", "reconoce"); c["como"] = T("hook", "Cómo")
    c["p0"] = T("problema"); c["voces"] = T("problema", "voces"); c["vasos"] = T("problema", "vasos")
    c["millones"] = T("problema", "millones"); c["funcionaria"] = T("problema", "funcionaría")
    c["m0"] = T("mapa"); c["mapa"] = T("mapa", "mapa"); c["lado"] = T("mapa", "lado"); c["arriba"] = T("mapa", "arriba")
    c["k0"] = T("picos"); c["intensos"] = T("picos", "intensos"); c["tapa"] = T("picos", "tapa")
    c["sobrevivir"] = T("picos", "sobrevivir"); c["estrellas"] = T("picos", "estrellas"); c["huella"] = T("picos", "huella")
    c["pr0"] = T("pares"); c["pares"] = T("pares", "pares"); c["tonos"] = T("pares", "tonos")
    c["tiempo2"] = T("pares", "tiempo"); c["codigo"] = T("pares", "código"); c["buscar"] = T("pares", "buscar")
    c["mt0"] = T("match"); c["pierden"] = T("match", "pierden"); c["si"] = T("match", "Sí")
    c["calzan"] = T("match", "calzan"); c["alineados"] = T("match", "alineados")
    c["d0"] = T("dato"); c["n300"] = T("dato", "300"); c["ruido"] = T("dato", "ruido"); c["n7"] = T("dato", "7")
    c["n60"] = T("dato", "60")
    c["c0"] = T("cierre"); c["entera"] = T("cierre", "entera"); c["constelacion"] = T("cierre", "constelación")
    c["end"] = tl.duration
    CUE = c
    ANCHOR, TARGETS = _pair_targets()
    CHUNKS = tl.chunks(SUB.measure, max_words=4)


def scene_alpha(t):
    c = CUE
    return {
        "hook": window(t, -1, c["p0"] + 0.15, 0.01, FADE),
        "problem": window(t, c["p0"] - 0.15, c["m0"] + 0.25, FADE, FADE),
        "map": window(t, c["m0"] - 0.1, c["mt0"] + 0.15, FADE, FADE),
        "match": window(t, c["mt0"] - 0.15, c["d0"] + 0.15, FADE, FADE),
        "data": window(t, c["d0"] - 0.15, c["c0"] + 0.15, FADE, FADE),
        "close": window(t, c["c0"] - 0.15, c["end"] + 1, FADE, 0.01),
    }


def compose(P, t):
    al = scene_alpha(t)
    hook_scene(P, t, al["hook"])
    problem_scene(P, t, al["problem"])
    map_scene(P, t, al["map"])
    match_scene(P, t, al["match"])
    data_scene(P, t, al["data"])
    close_scene(P, t, al["close"])


def draw_frame(P, t):
    c = CUE
    glow = 0.4 * pulse(t, c["huella"] - 0.1, 1.0) + 0.5 * pulse(t, c["alineados"] - 0.1, 1.2) \
        + 0.5 * pulse(t, c["constelacion"] - 0.1, 1.2)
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
    with P.transform(0, 260, 0.78, cx=540, cy=1000):
        bar(P, 0.4, 1, noise=1.0, listen=1.0, qmark=1.0)
    COVER = False
    lines = ["¿CÓMO RECONOCE", "UNA CANCIÓN CON", "TANTO RUIDO?"]
    s1 = min(96, min(96 * 940 / P.text_width(l, 96, C.FONT_BLACK) for l in lines))
    for k, l in enumerate(lines):
        P.text(l, 540, 450 + k * 110, s1, L.RED if k == 2 else L.FG, 1, face=C.FONT_BLACK)
    L.vignette(P, 0.4)
    header(P)


def sfx_cues(tl):
    c = CUE
    return [(c["ruido0"], "pop_low", 0.3), (c["como"], "tick", 0.3),
            (c["p0"], "whoosh", 0.3), (c["voces"], "pop", 0.25), (c["millones"], "whoosh", 0.25),
            (c["funcionaria"], "thump", 0.4),
            (c["m0"], "whoosh", 0.3), (c["mapa"], "riser", 0.25),
            (c["intensos"], "pop", 0.25), (c["sobrevivir"], "pop", 0.25), (c["huella"], "swell", 0.35),
            (c["pares"], "tick", 0.25), (c["codigo"], "pop", 0.3),
            (c["mt0"], "whoosh_down", 0.3), (c["pierden"], "pop_low", 0.3), (c["alineados"], "ding", 0.4),
            (c["d0"], "whoosh", 0.3), (c["n300"], "pop", 0.25), (c["ruido"], "pop", 0.25), (c["n7"], "pop", 0.25),
            (c["n60"], "riser", 0.3),
            (c["c0"], "whoosh_down", 0.3), (c["constelacion"], "swell", 0.35)]


def music_kw(tl):
    c = CUE
    return {"arp_from": c["k0"], "pulse": (c["mt0"], c["c0"]), "quiet": [(c["p0"], c["funcionaria"] + 0.4)]}
