"""Escenas — «¿Por qué un robot de dos piernas no se cae?» (stheq.ia, motion graphics).

Hilo visual: un robot humanoide de perfil sobre el suelo; la cámara lo sigue cuando da pasos.
Gancho: una flecha roja (empujón) lo golpea, se inclina y da un paso → «?» → el peso (flecha hacia abajo) y la
superficie chica de apoyo → la regla: una línea baja desde el centro del peso hasta un punto rojo en el suelo; la zona
entre los pies se ilumina; el robot se inclina, el punto sale de la zona y el robot cae → retroceso → giroscopio y
acelerómetro en el pecho, «oído interno», flechas de fuerza del suelo en los tobillos → las tres correcciones
(tobillos, torso, paso) con empujones cada vez más fuertes → «punto de momento cero», ASIMO · Honda, 1968 →
cierre: siente, corrige, da un paso; el último cuadro vuelve al estado del cuadro 0 (empalme).
"""
from __future__ import annotations
import math
import numpy as np
import skia
from PIL import Image
from reelforge import config as C
from reelforge import subtitles as SUB
from reelforge.draw import paint
from reelforge.ease import clamp, lerp, lerp_c, prog, window, pulse, out_cubic, out_back, in_out_cubic
from reelforge import marca as L

TL = None; EP = {}; CHUNKS = []; CUE = {}
_IMG = {}
K = {}            # fotogramas clave por canal
STEPS = []        # (t0, t1, pie, x0, x1)
PUSH = []         # (t_golpe, fuerza)

G = 1240          # línea del suelo
S = 1.12          # zoom de la escena
THIGH, SHIN = 165, 165
TORSO = 200
FOOT_B, FOOT_F = 34, 96   # talón y punta respecto del tobillo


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


def feet(t):
    """Posición x (mundo) de los pies A y B y altura de levantamiento de cada uno."""
    x = {"A": 480.0, "B": 600.0}; lift = {"A": 0.0, "B": 0.0}
    for t0, t1, f, x0, x1 in STEPS:
        if t >= t1: x[f] = x1
        elif t > t0:
            u = (t - t0) / (t1 - t0)
            x[f] = lerp(x0, x1, in_out_cubic(u)); lift[f] = 55 * math.sin(math.pi * u)
    return x, lift


def pose(t):
    """Estado del robot en el cuadro t (coordenadas de mundo)."""
    fx, lift = feet(t)
    th = keyed(t, K["th"]) + 3.0 * math.sin(t * 4.2) * window(t, CUE["inclinando"] - 0.2, CUE["s_tob"] - 0.2, 0.4, 0.4)
    ta = keyed(t, K["ta"])
    mid = (fx["A"] + fx["B"]) / 2
    hx = mid + 0.35 * ta          # al echar el torso atrás, la cadera va adelante
    hy = G - 28 - 312
    lo = min(fx.values()) - FOOT_B; hi = max(fx.values()) + FOOT_F
    piv = hi if th >= 0 else lo
    # centro de masa (sin inclinar): cadera, torso, cabeza
    r = math.radians(ta)
    tmx = hx + math.sin(r) * TORSO * 0.5; tmy = hy - math.cos(r) * TORSO * 0.5
    hdx = hx + math.sin(r) * (TORSO + 70); hdy = hy - math.cos(r) * (TORSO + 70)
    cx = 0.45 * hx + 0.4 * tmx + 0.15 * hdx; cy = 0.45 * hy + 0.4 * tmy + 0.15 * hdy
    q = math.radians(th)
    cxr = piv + (cx - piv) * math.cos(q) - (cy - G) * math.sin(q)
    cyr = G + (cx - piv) * math.sin(q) + (cy - G) * math.cos(q)
    return dict(fx=fx, lift=lift, th=th, ta=ta, hx=hx, hy=hy, lo=lo, hi=hi, piv=piv, com=(cxr, cyr), dot=cxr)


def cam(t):
    return keyed(t, K["cam"])


# =============================================================== piezas
def limb(P, x0, y0, x1, y1, a, w=30, col=None):
    P.line(x0, y0, x1, y1, col or L.FG, a, w=w)
    P.line(x0, y0, x1, y1, L.CARD, a, w=w - 12)


def leg(P, hx, hy, ax, ay, a, hl=0.0):
    d = math.hypot(ax - hx, ay - hy); d = min(d, THIGH + SHIN - 1)
    ang = math.atan2(ay - hy, ax - hx)
    k = math.acos(clamp((THIGH ** 2 + d ** 2 - SHIN ** 2) / (2 * THIGH * d), -1, 1))
    kx = hx + THIGH * math.cos(ang - k); ky = hy + THIGH * math.sin(ang - k)   # rodilla hacia adelante
    limb(P, hx, hy, kx, ky, a, 34)
    limb(P, kx, ky, ax, ay, a, 30)
    P.circle(kx, ky, 15, L.GRAY, a)
    col = lerp_c(L.GRAY, L.RED, hl)
    P.circle(ax, ay, 14, col, a)
    if hl > 0: P.circle(ax, ay, 34, L.RED, 0.5 * hl * a, blur=14)
    P.rect(ax - FOOT_B, ay + 2, ax + FOOT_F, ay + 28, L.CARD, a, radius=12)
    P.rect(ax - FOOT_B, ay + 2, ax + FOOT_F, ay + 28, L.FG, a, stroke=5, radius=12)


def gyro(P, x, y, t, a, hl):
    if a <= 0: return
    col = lerp_c(L.GRAY, L.RED, hl)
    if hl > 0: P.circle(x, y, 46, L.RED, 0.4 * hl * a, blur=16)
    P.circle(x, y, 26, col, a, stroke=5)
    s = abs(math.cos(t * 5))
    P.c.drawOval(skia.Rect(x - 26 * s, y - 26, x + 26 * s, y + 26), paint(col, a, 4))
    P.circle(x, y, 6, col, a)


def robot(P, t, ps, a=1.0, hl_gyro=0.0, hl_ank=0.0, hl_torso=0.0):
    fx, lift = ps["fx"], ps["lift"]
    hx, hy, ta = ps["hx"], ps["hy"], ps["ta"]
    with P.layer(a), P.transform(0, 0, 1.0, rot=ps["th"], cx=ps["piv"], cy=G):
        P.rect(ps["lo"] - 10, G - 4, ps["hi"] + 10, G + 14, L.BG, 0.6, radius=10, blur=10)
        ay = G - 28
        # pierna de atrás primero (la de menor x), un poco más oscura
        order = sorted(("A", "B"), key=lambda f: fx[f])
        for f in order:
            leg(P, hx, hy, fx[f], ay - lift[f], 1.0, hl_ank)
        # pelvis
        P.rect(hx - 58, hy - 26, hx + 58, hy + 26, L.CARD, 1, radius=20)
        P.rect(hx - 58, hy - 26, hx + 58, hy + 26, L.FG, 1, stroke=5, radius=20)
        with P.transform(0, 0, 1.0, rot=ta, cx=hx, cy=hy):
            ty0 = hy - TORSO
            col = lerp_c(L.FG, L.RED, hl_torso)
            # brazo de atrás
            sw = -ps["th"] * 1.5 - ta * 0.6 + 4 * math.sin(t * 1.3)
            for k, al in ((0, 0.6), (1, 1.0)):
                sx, sy = hx + (8 if k else -8), ty0 + 34
                r1 = math.radians(sw + (10 if k else -6))
                ex, ey = sx + 118 * math.sin(r1), sy + 118 * math.cos(r1)
                r2 = math.radians(sw + (22 if k else 8))
                wx, wy = ex + 108 * math.sin(r2), ey + 108 * math.cos(r2)
                if k == 1:
                    P.rect(hx - 78, ty0, hx + 78, hy - 20, L.CARD, 1, radius=34)
                    P.rect(hx - 78, ty0, hx + 78, hy - 20, col, 1, stroke=6, radius=34)
                    if hl_torso > 0: P.rect(hx - 78, ty0, hx + 78, hy - 20, L.RED, 0.3 * hl_torso, radius=34, blur=18)
                    gyro(P, hx + 8, ty0 + 92, t, 1.0, hl_gyro)
                    P.line(hx - 40, hy - 52, hx + 40, hy - 52, L.DIM, 1, w=6)
                limb(P, sx, sy, ex, ey, al, 26, L.FG if k else L.GRAY)
                limb(P, ex, ey, wx, wy, al, 24, L.FG if k else L.GRAY)
                P.circle(wx, wy, 14, L.FG if k else L.GRAY, al)
            # cuello y cabeza
            P.rect(hx - 14, ty0 - 34, hx + 14, ty0 + 4, L.GRAY, 1, radius=6)
            P.rect(hx - 54, ty0 - 132, hx + 58, ty0 - 30, L.CARD, 1, radius=40)
            P.rect(hx - 54, ty0 - 132, hx + 58, ty0 - 30, L.FG, 1, stroke=6, radius=40)
            P.rect(hx - 6, ty0 - 106, hx + 52, ty0 - 70, L.DIM, 1, radius=16)
            P.rect(hx + 22, ty0 - 98, hx + 42, ty0 - 80, L.FG, 0.85, radius=6)


def ground(P, t, x0=-600, x1=1800):
    P.rect(x0, G + 14, x1, G + 260, L.CARD, 0.45)
    P.line(x0, G + 14, x1, G + 14, L.GRAY, 0.8, w=4)
    for k in range(-6, 22):
        x = k * 120
        P.line(x, G + 60, x + 50, G + 60, L.DIM, 0.6, w=5)


def push_arrows(P, t, ps):
    end = CUE["end"]
    for i, (th, s) in enumerate(PUSH):
        if i == 0:
            if t > th + 0.3: continue
            u = t / th; a = 1.0
        elif th > end:
            u = (t - end) / PUSH[0][0] + 0.0; a = clamp((t - (end - 0.8)) / 0.5)
            u = max(u, -0.5)
        else:
            if t < th - 0.6 or t > th + 0.3: continue
            u = (t - (th - 0.6)) / 0.6; a = clamp(u * 3)
        a *= 1 - prog(t, th, th + 0.3)
        if a <= 0: continue
        ue = out_cubic(clamp(u))
        yy = ps["hy"] - TORSO * 0.55
        xe = ps["hx"] - 95
        xs = xe - 160 - 90 * s
        off = (1 - ue) * 140
        P.arrow(xs - off, yy, xe - off * 0.6, yy, L.RED, a, w=10 + 4 * s, head=30 + 6 * s)


def zone(P, t, ps, a, col):
    if a <= 0: return
    P.rect(ps["lo"], G + 16, ps["hi"], G + 40, col, a * 0.85, radius=8)
    P.rect(ps["lo"], G + 16, ps["hi"], G + 40, col, a * 0.4, radius=8, blur=12)


def fmark(P, x, y, s, a):
    pth = skia.Path(); pth.moveTo(x - 30 * s, y); pth.lineTo(x - 8 * s, y + 24 * s); pth.lineTo(x + 34 * s, y - 26 * s)
    P.c.drawPath(pth, paint(L.FG, a, 12 * s))


# =============================================================== escena principal
def scene(P, t):
    c = CUE
    ps = pose(t)
    inside = ps["lo"] - 2 <= ps["dot"] <= ps["hi"] + 2
    with P.transform(cam(t) * S, 0, S, cx=540, cy=G):
        ground(P, t)
        # zona de apoyo y punto
        za = max(window(t, c["chica"] - 0.2, c["s0"] - 0.1, 0.3, 0.4) * 0.8,
                 window(t, c["dentro"] - 0.2, c["s0"] + 0.1, 0.3, 0.4),
                 window(t, c["t0"] - 0.1, c["n_end"], 0.3, 0.4) * 0.7,
                 window(t, c["c_corr"] - 0.2, c["end"] - 0.7, 0.3, 0.4) * 0.6)
        out_c = 0.0 if inside else 1.0
        zone(P, t, ps, za, lerp_c(L.FG, L.RED, out_c * 0.9))
        da = max(window(t, c["punto"] - 0.2, c["s0"] + 0.1, 0.3, 0.4),
                 window(t, c["t0"] - 0.1, c["n_end"], 0.3, 0.4),
                 window(t, c["c_corr"] - 0.2, c["end"] - 0.7, 0.3, 0.4))
        if da > 0:
            cx, cy = ps["com"]
            fr = prog(t, c["punto"] - 0.1, c["punto"] + 0.5) if t < c["s0"] else 1.0
            n = 14
            for k in range(n):
                y0 = cy + (G - cy) * k / n; y1 = cy + (G - cy) * (k + 0.5) / n
                if k / n <= fr:
                    P.line(cx + (ps["dot"] - cx) * k / n, y0, cx + (ps["dot"] - cx) * (k + 0.5) / n, y1, L.FG, da * 0.7, w=4)
            P.circle(cx, cy, 14, L.FG, da, stroke=5)
            nm = pulse(t, c["cero"] - 0.2, 1.4)
            P.circle(ps["dot"], G + 28, 20 + 10 * nm, L.RED, da * fr)
            P.circle(ps["dot"], G + 28, 44, L.RED, da * fr * (0.35 + 0.4 * nm), blur=16)
            ok = window(t, c["dentro"] + 0.1, c["sale"] - 0.2, 0.3, 0.3) + window(t, c["centro"], c["torso_w"] - 0.3, 0.3, 0.3)
            fmark(P, ps["dot"] + 80, G + 80, 0.8, min(ok, 1) * da)
        # flechas de fuerza del suelo (tobillos)
        fa = window(t, c["fuerza"] - 0.3, c["t0"] + 0.6, 0.3, 0.4) + window(t, c["tobillos"] - 0.2, c["centro"] + 0.4, 0.3, 0.4)
        fa = min(fa, 1)
        if fa > 0:
            fxs = sorted(ps["fx"].values())
            share = clamp((ps["dot"] - fxs[0]) / max(fxs[1] - fxs[0], 1))
            for k, x in enumerate(fxs):
                ln = 70 + 150 * (share if k else 1 - share)
                P.arrow(x + 30, G + 105, x + 30, G + 105 - ln, L.RED, fa, w=9, head=24)
        # robot
        hlg = window(t, c["giroscopio"] - 0.15, c["oído"] + 0.9, 0.25, 0.4) + pulse(t, c["siente"] - 0.1, 0.9)
        hla = window(t, c["fuerza"] - 0.3, c["t0"] + 0.4, 0.3, 0.4) + window(t, c["tobillos"] - 0.15, c["centro"] + 0.3, 0.25, 0.4) \
            + pulse(t, c["c_corr"] - 0.1, 0.9)
        hlt = window(t, c["torso_w"] - 0.15, c["p0"] + 0.1, 0.25, 0.35)
        robot(P, t, ps, 1.0, min(hlg, 1), min(hla, 1), hlt)
        push_arrows(P, t, ps)
        # peso
        wa = window(t, c["peso"] - 0.2, c["chica"] + 0.2, 0.3, 0.4)
        if wa > 0:
            cx, cy = ps["com"]
            ln = 170 * prog(t, c["peso"] - 0.15, c["peso"] + 0.4)
            P.arrow(cx + 190, cy - 120, cx + 190, cy - 120 + ln, L.RED, wa, w=12, head=32)
            P.pill("peso", cx + 190, cy - 175, 40, L.RED, wa, fill_a=0.1)
        # etiquetas junto al robot
        hx = ps["hx"]; ty = ps["hy"] - TORSO
        sx = lambda X: (X - 540) / S + 540 - cam(t)
        P.pill("giroscopio", sx(225), ty + 40, 40, L.RED, window(t, c["giroscopio"] - 0.15, c["s_tob"] - 0.3, 0.3, 0.4), fill_a=0.1)
        P.pill("acelerómetro", sx(225), ty + 125, 40, L.FG, window(t, c["acelerómetro"] - 0.15, c["s_tob"] - 0.3, 0.3, 0.4), fill_a=0.06)
        P.pill("≈ oído interno", sx(840), ty - 60, 38, L.GRAY, window(t, c["oído"] - 0.2, c["s_tob"] - 0.3, 0.3, 0.4), fill_a=0.05)
        P.pill("fuerza del suelo", sx(840), G - 160, 38, L.RED, window(t, c["fuerza"] - 0.1, c["t0"] + 0.3, 0.3, 0.4), fill_a=0.1)
        P.pill("1 · tobillos", sx(850), G - 160, 42, L.FG, window(t, c["tobillos"] - 0.15, c["torso_w"] - 0.4, 0.3, 0.4), fill_a=0.08)
        P.pill("2 · torso", sx(850), ty + 20, 42, L.RED, window(t, c["torso_w"] - 0.15, c["p0"] + 0.2, 0.3, 0.4), fill_a=0.1)
        st = window(t, c["da"] - 0.1, c["n0"] + 0.3, 0.3, 0.4)
        P.pill("3 · paso", sx(930), G - 240, 44, L.RED, st, fill_a=0.12)
        # sello del nombre
        na = window(t, c["cero"] - 0.2, c["c0"] - 0.1, 0.3, 0.4)
        if na > 0:
            P.pill("punto de momento cero", sx(250), G - 200, 36, L.RED, na, fill_a=0.12)
        ya = window(t, c["1968"] - 0.2, c["c0"] - 0.1, 0.3, 0.4)
        if ya > 0:
            with P.transform(0, 0, 0.8 + 0.2 * out_back(prog(t, c["1968"] - 0.2, c["1968"] + 0.3)), cx=sx(850), cy=ty + 60):
                P.text("1968", sx(850), ty + 90, 96, L.RED, ya, face=C.FONT_BLACK)
        aa = window(t, c["asimo"] - 0.2, c["c0"] - 0.1, 0.3, 0.4)
        P.pill("ASIMO · Honda", sx(225), ty - 40, 40, L.FG, aa, fill_a=0.06)
        # signo de pregunta
        q = window(t, c["hace"] - 0.2, c["p_0"] + 0.4, 0.25, 0.3) + window(t, c["c0"] - 0.1, c["siente"] - 0.1, 0.25, 0.3)
        if q > 0:
            P.text("?", sx(850), ty + 60 + 6 * math.sin(t * 3), 190, L.RED, min(q, 1), face=C.FONT_BLACK)
        # «se cae»: alerta
        al = window(t, c["sale"] + 0.2, c["s0"], 0.2, 0.3)
        if al > 0 and not inside:
            P.text("!", ps["dot"] + 110, G - 40, 130, L.RED, al, face=C.FONT_BLACK)


# =============================================================== composición
def setup(tl, data, episode):
    global TL, EP, CHUNKS, CUE, K, STEPS, PUSH
    TL, EP = tl, episode
    c = {}
    c["empujón"] = T("hook", "empujón"); c["cae_h"] = T("hook", "cae"); c["hace"] = T("hook", "hace")
    c["p_0"] = T("problema"); c["difícil"] = T("problema", "difícil"); c["peso"] = T("problema", "peso")
    c["chica"] = T("problema", "chica")
    c["r0"] = T("regla"); c["punto"] = T("regla", "punto"); c["dentro"] = T("regla", "dentro")
    c["sale"] = T("regla", "sale"); c["cae_r"] = T("regla", "cae")
    c["s0"] = T("sentir"); c["inclinando"] = T("sentir", "inclinando"); c["giroscopio"] = T("sentir", "giroscopio")
    c["acelerómetro"] = T("sentir", "acelerómetro"); c["oído"] = T("sentir", "oído")
    c["s_tob"] = T("sentir", "tobillos"); c["fuerza"] = T("sentir", "fuerza")
    c["t0"] = T("tobillo"); c["corrige"] = T("tobillo", "corrige"); c["tobillos"] = T("tobillo", "tobillos")
    c["centro"] = T("tobillo", "centro")
    c["to0"] = T("torso"); c["inclina"] = T("torso", "inclina"); c["torso_w"] = T("torso", "torso")
    c["otro"] = T("torso", "otro")
    c["p0"] = T("paso"); c["alcanza"] = T("paso", "alcanza"); c["da"] = T("paso", "da"); c["caer"] = T("paso", "caer")
    c["n0"] = T("nombre"); c["asimo"] = T("nombre", "ASIMO"); c["cero"] = T("nombre", "cero")
    c["1968"] = T("nombre", "1968"); c["n_end"] = T("nombre", end=True)
    c["c0"] = T("cierre"); c["siente"] = T("cierre", "Siente"); c["c_corr"] = T("cierre", "corrige")
    c["c_paso"] = T("cierre", "paso")
    c["end"] = tl.duration
    CUE = c
    h1 = c["empujón"] + 0.25
    STEPS[:] = [(c["cae_h"] - 0.4, c["cae_h"] + 0.25, "A", 480, 720),
                (c["da"] - 0.15, c["da"] + 0.45, "B", 600, 840),
                (c["c_paso"] - 0.15, c["c_paso"] + 0.45, "A", 720, 960)]
    PUSH[:] = [(h1, 1.0), (c["corrige"], 0.2), (c["to0"] - 0.05, 0.5), (c["p0"] + 0.05, 1.0),
               (c["siente"] - 0.05, 0.6), (c["end"] + h1, 1.0)]
    K["th"] = [(0, 0), (h1, 0), (c["cae_h"] - 0.4, 12), (c["cae_h"] + 0.3, 0),
               (c["sale"] - 0.5, 0), (c["sale"] + 0.5, 17), (c["cae_r"], 20), (c["cae_r"] + 0.7, 40),
               (c["s0"] - 0.3, 40), (c["s0"] + 0.3, 0),
               (c["corrige"], 0), (c["corrige"] + 0.45, 6), (c["tobillos"] + 0.1, 6), (c["centro"], 0),
               (c["to0"] - 0.05, 0), (c["inclina"] + 0.3, 11), (c["torso_w"] + 0.1, 11), (c["otro"] + 0.2, 0),
               (c["p0"] + 0.05, 0), (c["da"] - 0.15, 19), (c["da"] + 0.5, 0),
               (c["siente"] - 0.05, 0), (c["siente"] + 0.4, 6), (c["c_corr"] + 0.2, 4), (c["c_paso"] - 0.15, 13),
               (c["c_paso"] + 0.5, 0)]
    K["ta"] = [(0, 0), (c["torso_w"] - 0.1, 0), (c["torso_w"] + 0.45, -17), (c["p0"] - 0.2, -17), (c["p0"] + 0.3, 0)]
    K["cam"] = [(0, 0), (c["cae_h"] + 0.3, 0), (c["p_0"] + 0.9, -120), (c["da"] + 0.5, -120), (c["n0"] + 0.6, -240),
                (c["c_paso"] + 0.45, -240), (c["end"] - 0.5, -360)]
    CHUNKS = tl.chunks(SUB.measure, max_words=4)


def draw_frame(P, t):
    c = CUE
    glow = 0.5 * pulse(t, c["dentro"] - 0.2, 1.3) + 0.6 * pulse(t, c["da"] - 0.2, 1.3) + 0.5 * pulse(t, c["cero"] - 0.1, 1.2)
    L.background(P, t, glow=glow)
    shake = 6 * pulse(t, c["empujón"] + 0.25, 0.3) + 7 * pulse(t, c["cae_r"] + 0.7, 0.35) + 6 * pulse(t, c["p0"] + 0.05, 0.3)
    with P.transform(shake * math.sin(t * 70), 0):
        scene(P, t)
    L.vignette(P, 0.5)
    header(P)
    L.sub_band(P)
    SUB.draw(P, CHUNKS, t, **L.SUB_COLORS)


def draw_cover(P, t=0.0):
    L.background(P, 1.0, glow=0.6)
    P.text("¿POR QUÉ", 540, 500, 116, L.FG, 1, face=C.FONT_BLACK)
    P.text("NO SE CAE?", 540, 625, 124, L.RED, 1, face=C.FONT_BLACK)
    with P.transform(0, 175, 1.0, cx=540, cy=G):
        ground(P, 0.0)
        ps = pose(c_t := CUE["empujón"] + 0.7)
        robot(P, 1.0, ps, 1.0)
        push_arrows(P, CUE["empujón"] + 0.1, ps)
    L.vignette(P, 0.4)
    header(P)


def sfx_cues(tl):
    c = CUE
    return [(0.0, "swell", 0.3), (c["empujón"] + 0.25, "thump", 0.5), (c["cae_h"], "pop_low", 0.4), (c["hace"], "pop", 0.4),
            (c["peso"], "pop_low", 0.4), (c["chica"], "tick", 0.35),
            (c["punto"], "tick", 0.35), (c["dentro"], "ding", 0.45), (c["sale"] + 0.3, "pop", 0.35),
            (c["cae_r"] + 0.6, "thump", 0.55), (c["s0"] - 0.35, "rewind", 0.35),
            (c["giroscopio"], "pop", 0.4), (c["acelerómetro"], "tick", 0.3), (c["fuerza"], "pop", 0.35),
            (c["corrige"], "thump", 0.3), (c["tobillos"], "pop", 0.4), (c["centro"], "tick", 0.35),
            (c["to0"], "thump", 0.4), (c["torso_w"], "whoosh", 0.35),
            (c["p0"] + 0.05, "thump", 0.5), (c["alcanza"], "riser", 0.3), (c["da"], "ding", 0.6),
            (c["asimo"], "pop", 0.35), (c["cero"], "ding", 0.5), (c["1968"], "pop", 0.4),
            (c["c0"] - 0.2, "whoosh", 0.35), (c["siente"], "thump", 0.35), (c["c_paso"], "ding", 0.45)]


def music_kw(tl):
    c = CUE
    return {"arp_from": c["s0"], "pulse": (c["t0"], c["n0"]), "quiet": [(c["alcanza"] - 0.1, c["da"] + 0.1)]}
