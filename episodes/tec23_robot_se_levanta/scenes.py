"""Escenas — «¿Cómo se levanta solo un robot?» (stheq.ia, motion graphics).

Hilo visual: un humanoide se cae de espaldas → en el suelo, puntos rojos donde el cuerpo toca y flechas de roce →
una receta fija de 3 pasos que funciona… y falla cuando cae un poco distinto → una simulación con 12 robots que
intentan y caen; los que avanzan reciben un «+» → una mano invisible (cable con flecha) que lo levanta y se va
soltando (barras «ayuda» y «aprende») → dos pasos: brusco (con estela) y suave → 78 vs 42 de cada 100 en cuadrículas
→ robot con una caja que resbala y se levanta → el robot se levanta y vuelve a inclinarse hacia atrás (loop).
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
TL = None; EP = {}; CUE = {}; CHUNKS = []
_IMG = {}
FADE = 0.35
GROUND = 1150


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


# =============================================================== el robot (2D, de perfil)
# Ángulos absolutos en grados (0 = derecha, 90 = abajo, −90 = arriba). px = corrimiento de la pelvis.
KEYS = ("px", "t", "ua", "fa", "th", "sh", "ft")
STAND = dict(px=0, t=-90, ua=96, fa=84, th=90, sh=90, ft=0)
TIP = dict(px=-20, t=-118, ua=-35, fa=-60, th=68, sh=66, ft=-20)
FALL = dict(px=-90, t=-150, ua=-60, fa=-80, th=20, sh=30, ft=-50)
LIE = dict(px=-150, t=-180, ua=5, fa=0, th=0, sh=0, ft=-80)
ELB = dict(px=-150, t=-150, ua=125, fa=100, th=0, sh=0, ft=-80)
SIT = dict(px=-140, t=-112, ua=118, fa=96, th=-38, sh=96, ft=0)
CROUCH = dict(px=-60, t=-50, ua=82, fa=78, th=-18, sh=112, ft=0)
SQUAT = dict(px=-20, t=-72, ua=70, fa=60, th=40, sh=122, ft=0)
GETUP = [LIE, ELB, SIT, CROUCH, SQUAT, STAND]          # nivel 0 (tendido) → 5 (de pie)
FALLSEQ = [STAND, TIP, FALL, LIE]
ON_SIDE = dict(px=-150, t=-170, ua=-20, fa=-40, th=15, sh=-10, ft=-90)   # cayó «un poco distinto»
CARRY = dict(px=0, t=-88, ua=70, fa=-5, th=90, sh=90, ft=0)

LEN = dict(t=150, ua=82, fa=78, th=104, sh=100, ft=40)


def mix(a, b, u):
    return {k: lerp(a[k], b[k], u) for k in KEYS}


def seq(keys, level):
    """Pose a lo largo de una secuencia de poses; level ∈ [0, len−1]."""
    level = clamp(level, 0, len(keys) - 1)
    i = min(int(level), len(keys) - 2)
    return mix(keys[i], keys[i + 1], smooth(level - i))


def _d(ang):
    r = math.radians(ang); return math.cos(r), math.sin(r)


def joints(pose, s=1.0, jit=None):
    j = {}
    def add(a, ang, l, name):
        dx, dy = _d(ang); j[name] = (j[a][0] + dx * l * s, j[a][1] + dy * l * s)
    j["pel"] = (0.0, 0.0)
    add("pel", pose["t"], LEN["t"], "neck")
    add("neck", pose["t"], 52, "head")
    add("neck", pose["ua"], LEN["ua"], "elb")
    add("elb", pose["fa"], LEN["fa"], "hand")
    add("pel", pose["th"], LEN["th"], "knee")
    add("knee", pose["sh"], LEN["sh"], "ank")
    add("ank", pose["ft"], LEN["ft"], "toe")
    # apoyo en el suelo: el punto más bajo toca y = 0
    ys = [p[1] for k, p in j.items() if k != "head"] + [j["head"][1] + 34 * s]
    dy = -max(ys)
    return {k: (x + pose["px"] * s, y + dy) for k, (x, y) in j.items()}


def robot(P, pose, gx, gy, s=1.0, a=1.0, body=None, contacts=0.0, visor=None, box=False):
    """Dibuja el humanoide; (gx, gy) = punto de referencia sobre el suelo. Devuelve las articulaciones en pantalla."""
    if a <= 0: return None
    body = body or L.FG
    J = joints(pose, s)
    J = {k: (gx + x, gy + y) for k, (x, y) in J.items()}
    far = L.DIM if body == L.FG else L.LINE
    with P.layer(a):
        # sombra
        xs = [p[0] for p in J.values()]
        P.rect(min(xs) - 10 * s, gy - 6 * s, max(xs) + 10 * s, gy + 6 * s, (0, 0, 0), 0.5, radius=6 * s, blur=8 * s)
        # brazo y pierna del lado lejano (algo desfasados)
        off = 10 * s
        def cap(p0, p1, w, col):
            P.line(p0[0], p0[1], p1[0], p1[1], col, 1, w=w)
        def o(p): return (p[0] - off * 0.6, p[1] - off * 0.4)
        cap(o(J["pel"]), o(J["knee"]), 30 * s, far); cap(o(J["knee"]), o(J["ank"]), 26 * s, far)
        cap(o(J["ank"]), o(J["toe"]), 18 * s, far)
        cap(o(J["neck"]), o(J["elb"]), 22 * s, far); cap(o(J["elb"]), o(J["hand"]), 20 * s, far)
        # torso
        cap(J["pel"], J["neck"], 58 * s, body)
        mx, my = (J["pel"][0] + J["neck"][0]) / 2, (J["pel"][1] + J["neck"][1]) / 2
        P.circle(mx, my, 9 * s, L.RED, 0.9)
        # cabeza: cápsula con visor
        hx, hy = J["head"]
        dx, dy = _d(math.degrees(math.atan2(J["head"][1] - J["neck"][1], J["head"][0] - J["neck"][0])))
        P.circle(hx, hy, 36 * s, body, 1)
        # visor hacia «adelante» (perpendicular al torso, a la derecha del eje)
        vx, vy = hx - dy * 16 * s, hy + dx * 16 * s
        P.circle(vx, vy, 11 * s, visor or L.BG, 1)
        # pierna y brazo cercanos
        cap(J["pel"], J["knee"], 32 * s, body); cap(J["knee"], J["ank"], 28 * s, body)
        cap(J["ank"], J["toe"], 18 * s, body)
        for k in ("knee", "pel"):
            P.circle(*J[k], 9 * s, L.DIM, 1)
        if box:
            hx2, hy2 = J["hand"]
            P.rect(hx2 - 10 * s, hy2 - 90 * s, hx2 + 100 * s, hy2 + 10 * s, L.BROWN, 1, radius=8 * s)
            P.line(hx2 + 45 * s, hy2 - 90 * s, hx2 + 45 * s, hy2 + 10 * s, L.BG, 0.4, w=4 * s)
        cap(J["neck"], J["elb"], 24 * s, body); cap(J["elb"], J["hand"], 22 * s, body)
        P.circle(*J["elb"], 7 * s, L.DIM, 1)
        P.circle(*J["hand"], 13 * s, body, 1)
        if contacts > 0:
            for k in ("head", "neck", "pel", "elb", "hand", "knee", "ank", "toe"):
                x, y = J[k]
                lim = gy - (34 * s if k == "head" else 34 * s)
                if y >= lim - 4:
                    P.circle(x, gy - 2, 16 * s * contacts, L.RED, 0.9 * contacts)
                    P.circle(x, gy - 2, 34 * s * contacts, L.RED, 0.25 * contacts, blur=10)
    return J


def floor(P, a, y=GROUND, x0=60, x1=1020):
    if a <= 0: return
    P.line(x0, y + 2, x1, y + 2, L.GRAY, a, w=3)
    for k in range(int((x1 - x0) / 46)):
        xx = x0 + 20 + k * 46
        P.line(xx, y + 8, xx - 18, y + 30, L.DIM, a * 0.7, w=2)


# =============================================================== 1 · hook: se cae
RX = 600


def fall_level(t):
    """Nivel 1 (inclinado) → 3 (tendido) en el primer segundo y medio."""
    return 1 + 2 * prog(t, 0.15, 1.35, lambda x: x * x)


def hook_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        floor(P, 1)
        robot(P, seq(FALLSEQ, fall_level(t)), RX, GROUND, 1.3)
        # impacto
        im = pulse(t, 1.3, 0.6)
        if im > 0:
            for k in range(5):
                ang = math.pi + k * math.pi / 4
                P.line(470 + 80 * math.cos(ang), GROUND - 10 + 40 * math.sin(ang),
                       470 + 130 * math.cos(ang), GROUND - 10 + 65 * math.sin(ang), L.GRAY, im, w=4)
        P.pill("nadie lo ayuda", 540, 780, 28, L.GRAY, prog(t, c["nadie"] - 0.1, c["nadie"] + 0.3) *
               (1 - prog(t, c["como"], c["como"] + 0.3)))
        qbadge(P, 540, 800, prog(t, c["como"] - 0.15, c["como"] + 0.3))


# =============================================================== 2 · todo el cuerpo toca
def body_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        z = prog(t, c["c0"] - 0.2, c["c0"] + 0.8, in_out_cubic)
        s = lerp(1.3, 1.6, z)
        gx = lerp(RX, 720, z)
        floor(P, 1)
        # se apoya en los codos para mostrar más contactos
        lv = prog(t, c["espalda"] - 0.2, c["espalda"] + 0.8, in_out_cubic)
        J = robot(P, mix(LIE, ELB, lv * 0.0), gx, GROUND, s, contacts=prog(t, c["toca"] - 0.1, c["toca"] + 0.3))
        # flechas de roce en direcciones distintas
        ra = prog(t, c["roce"] - 0.1, c["roce"] + 0.4)
        if ra > 0 and J:
            dirs = {"head": -150, "elb": -200, "hand": 200, "pel": 20, "ank": -20, "toe": 160}
            for k, ang in dirs.items():
                x, y = J[k]
                if y < GROUND - 50 * s: continue
                wob = 6 * math.sin(t * 9 + len(k))
                r = math.radians(ang)
                P.arrow(x, GROUND - 30, x + (90 + wob) * math.cos(r), GROUND - 30 - 70 * abs(math.sin(r)) - 20,
                        L.RED, ra, w=5, head=18)
        

# =============================================================== 3 · la receta fija falla
def recipe_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        floor(P, 1)
        # tarjeta de receta
        P.rect(150, 490, 930, 610, L.CARD, 1, radius=24)
        steps = ["1 · codos", "2 · sentarse", "3 · pararse"]
        run = prog(t, c["receta"] - 0.2, c["paso"] + 0.6, lambda x: x)
        for k, s_ in enumerate(steps):
            on = run * 3 > k
            P.text(s_, 280 + k * 260, 562, 34, L.FG if on else L.GRAY, 1, face=C.FONT_BOLD)
        # primer intento: funciona (cae siempre igual)
        t_ok0, t_ok1 = c["receta"] - 0.1, c["falla"] - 0.5
        if t < t_ok1:
            lv = 5 * prog(t, t_ok0, t_ok1, in_out_cubic)
            robot(P, seq(GETUP, lv), 560, GROUND, 1.25)
            P.pill("cae siempre igual", 540, 680, 26, L.GRAY, prog(t, t_ok0, t_ok0 + 0.4))
        else:
            # segundo intento: cayó de lado; la receta lo deja a medias y se vuelve a caer
            u = prog(t, t_ok1, c["end_receta"] - 0.1, lambda x: x)
            if u < 0.15:
                pose = mix(STAND, ON_SIDE, smooth(u / 0.15))
            elif u < 0.55:
                pose = mix(ON_SIDE, mix(SIT, TIP, 0.45), smooth((u - 0.15) / 0.4))
            else:
                pose = mix(mix(SIT, TIP, 0.45), ON_SIDE, smooth((u - 0.55) / 0.3))
            robot(P, pose, 560, GROUND, 1.25)
            fa = prog(t, c["falla"] - 0.1, c["falla"] + 0.3)
            P.rect(150, 490, 930, 610, L.RED, fa, stroke=5, radius=24)
            xs = 1 + 0.3 * pulse(t, c["falla"], 0.4)
            P.line(860 - 50 * xs, 760 - 50 * xs, 860 + 50 * xs, 760 + 50 * xs, L.RED, fa, w=14)
            P.line(860 + 50 * xs, 760 - 50 * xs, 860 - 50 * xs, 760 + 50 * xs, L.RED, fa, w=14)
            P.pill("cayó distinto", 860, 870, 26, L.RED, prog(t, c["distinto"] - 0.1, c["distinto"] + 0.3))


# =============================================================== 4 · simulación: prueba y error
def _h(i, k):
    return (math.sin(i * 12.9898 + k * 78.233) * 43758.5453) % 1.0


def mini_level(i, tau, learn):
    """Nivel de un robot de la simulación (0 = tendido, 5 = de pie) con ciclos de intento."""
    per = 1.9 + 0.3 * _h(i, 99)
    x = tau / per + _h(i, 7)
    k = int(x); u = x - k
    p_ok = lerp(0.0, 0.85, learn)
    ok = _h(i, k) < p_ok
    top = 5.0 if ok else lerp(0.8, 2.8, _h(i + 3, k)) * lerp(0.7, 1.0, learn)
    if u < 0.55:
        return top * smooth(u / 0.55), False
    if ok:
        return 5.0, u > 0.6
    return top * (1 - smooth(clamp((u - 0.6) / 0.3))), False


def sim_scene(P, t, a, learn_over=None):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        x0, y0, cw, ch = 90, 560, 300, 245
        ent = prog(t, c["s0"] - 0.2, c["simulacion"] + 0.3, in_out_cubic)
        P.rect(x0 - 20, y0 - 50, x0 + 3 * cw + 20, y0 + 3 * ch - 10, L.CARD, ent, radius=26)
        P.rect(x0 - 20, y0 - 50, x0 + 3 * cw + 20, y0 + 3 * ch - 10, L.LINE, ent, stroke=3, radius=26)
        tau = max(0.0, t - c["s0"])
        learn = 0.12 if learn_over is None else learn_over
        rew = prog(t, c["premia"] - 0.1, c["premia"] + 0.3)
        for i in range(9):
            gx = x0 + (i % 3) * cw + cw * 0.62
            gy = y0 + (i // 3) * ch + ch - 70
            P.line(gx - 125, gy + 1, gx + 95, gy + 1, L.DIM, ent, w=2)
            lv, _ = mini_level(i, tau, learn)
            hot = rew * clamp((lv - 1.8) / 0.8)
            robot(P, seq(GETUP, lv), gx, gy, 0.42, ent, body=L.FG if hot < 0.5 else L.FG)
            if hot > 0:
                P.circle(gx + 70, gy - 150, 22, L.RED, hot)
                P.text("+", gx + 70, gy - 139, 36, L.FG, hot, face=C.FONT_BLACK)
        P.pill("simulación", 540, y0 - 50, 26, L.FG, ent)


# =============================================================== 5 · la mano invisible
def hand_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        floor(P, 1, x0=60, x1=760)
        gx = 600
        # 1) casi nunca lo logra: sube un poco y cae
        if t < c["equipo"]:
            u = prog(t, c["m0"], c["equipo"], lambda x: x)
            lv = 1.9 * math.sin(math.pi * clamp(u * 1.1))
            help_ = 0.0
        else:
            help_ = prog(t, c["equipo"], c["invisible"] + 0.2)
            lv = 5 * prog(t, c["invisible"] - 0.2, c["arriba"] + 0.6, in_out_cubic)
        J = robot(P, seq(GETUP, lv), gx, GROUND, 1.25)
        # soltando: la ayuda baja a cero
        let = prog(t, c["soltando"] - 0.2, c["aprende"] + 0.5, in_out_cubic)
        h = help_ * (1 - let)
        if h > 0 and J:
            mx = (J["neck"][0] + J["pel"][0]) / 2; my = (J["neck"][1] + J["pel"][1]) / 2
            yy = 520
            n = int((my - yy) / 28)
            for k in range(n):
                P.line(mx, yy + k * 28, mx, yy + k * 28 + 14, L.RED, h, w=5)
            P.circle(mx, my, 18, L.RED, h)
            P.arrow(mx + 70, my - 20, mx + 70, my - 150, L.RED, h, w=6, head=22)
        # barras: ayuda y aprende
        ba = prog(t, c["equipo"], c["equipo"] + 0.4)
        for k, (lab, v, col) in enumerate((("ayuda", h if t > c["equipo"] else 0, L.RED),
                                           ("aprende", 0.1 + 0.9 * let, L.FG))):
            x = 840 + k * 120
            y0, y1 = 640, 1130
            P.rect(x - 34, y0, x + 34, y1, L.CARD, ba, radius=14)
            P.rect(x - 34, y1 - (y1 - y0) * clamp(v), x + 34, y1, col, ba, radius=14)
            P.rect(x - 34, y0, x + 34, y1, L.LINE, ba, stroke=3, radius=14)
            P.text(lab, x, y1 + 50, 26, L.GRAY, ba, face=C.FONT_SEMI)
        P.pill("casi nunca", 420, 640, 26, L.GRAY, window(t, c["m0"], c["equipo"], 0.3, 0.3))


# =============================================================== 6 · dos pasos: brusco → suave
def stage_panel(P, t, y0, a, t0, t1, rough):
    if a <= 0: return
    with P.layer(a):
        P.rect(70, y0, 1010, y0 + 370, L.CARD, 1, radius=26)
        gy = y0 + 330
        P.line(110, gy + 2, 970, gy + 2, L.DIM, 1, w=3)
        u = prog(t, t0, t1, lambda x: x)
        if rough:
            lv = 5 * clamp(1.25 * smooth(clamp(u * 1.6)))
        else:
            lv = 5 * in_out_cubic(u)
        def pose_at(l, tt):
            p = seq(GETUP, l)
            if rough and l < 4.95:
                for k, amp in (("t", 14), ("ua", 30), ("th", 18), ("sh", 14)):
                    p[k] += amp * math.sin(tt * 23 + len(k) * 1.7)
            return p
        # trayectoria de la cabeza
        pts = []
        for k in range(0, 41):
            uu = u * k / 40
            if rough:
                l2 = 5 * clamp(1.25 * smooth(clamp(uu * 1.6)))
            else:
                l2 = 5 * in_out_cubic(uu)
            J = joints(pose_at(l2, t0 + uu * (t1 - t0)), 0.62)
            pts.append((560 + J["head"][0], gy + J["head"][1]))
        if len(pts) > 1:
            pth = skia.Path(); pth.moveTo(*pts[0])
            for q in pts[1:]: pth.lineTo(*q)
            P.c.drawPath(pth, paint(L.RED if rough else L.FG, 0.7, 4))
        if rough:   # estela
            for k in range(1, 4):
                tt = t - 0.06 * k
                uu = prog(tt, t0, t1, lambda x: x)
                l2 = 5 * clamp(1.25 * smooth(clamp(uu * 1.6)))
                robot(P, pose_at(l2, tt), 560, gy, 0.62, 0.18 / k)
        robot(P, pose_at(lv, t), 560, gy, 0.62, 1)


def stage_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        a1 = prog(t, c["e0"] - 0.1, c["e0"] + 0.4)
        a2 = prog(t, c["despues"] - 0.3, c["despues"] + 0.2)
        stage_panel(P, t, 500, a1, c["cualquier"] - 0.2, c["brusca"] + 0.2, True)
        stage_panel(P, t, 900, a2, c["despues"] + 0.1, c["suave"] + 0.6, False)
        P.pill("1 · cualquier forma", 260, 540, 24, L.RED, a1)
        P.pill("2 · lento y suave", 250, 940, 24, L.FG, a2)


# =============================================================== 7 · el dato: 78 vs 42 de cada 100
def grid(P, cx, cy, n, a, col, cell=30):
    for k in range(100):
        r, q = divmod(k, 10)
        x = cx - 4.5 * cell + q * cell
        y = cy + 4.5 * cell - r * cell
        on = k < n
        P.circle(x, y, cell * 0.36, col if on else L.LINE, a)


def data_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        ga = prog(t, c["d0"] - 0.2, c["d0"] + 0.4)
        n1 = int(78 * prog(t, c["n78"] - 0.6, c["n78"] + 0.3, in_out_cubic))
        n2 = int(42 * prog(t, c["n42"] - 0.6, c["n42"] + 0.3, in_out_cubic))
        a2 = prog(t, c["control"] - 0.3, c["control"] + 0.2)
        for cx, n, col, lab, aa, num in ((290, n1, L.RED, "aprendió en simulación", ga, n1),
                                         (790, n2, L.FG, "control de fábrica", a2, n2)):
            grid(P, cx, 820, n, aa, col, cell=40)
            P.text(f"{num}", cx, 1130, 110, col, aa, face=C.FONT_BLACK)
            P.text("de cada 100", cx, 1185, 26, L.GRAY, aa, face=C.FONT_SEMI)
            P.text(lab, cx, 570, 26, L.GRAY, aa, face=C.FONT_SEMI)
        P.pill("robot real", 540, 1240, 24, L.FG, ga)


# =============================================================== 8 · por qué importa: resbala y se levanta
def matter_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        floor(P, 1)
        t_slip = c["caer"] - 0.6
        walk = prog(t, c["i0"] - 0.2, t_slip, lambda x: x)
        x = lerp(320, 560, walk)
        # charco
        P.rect(560, GROUND - 6, 760, GROUND + 6, L.GRAY, 0.5, radius=6)
        if t < t_slip:
            ph = (t - c["i0"]) * 6
            p = dict(CARRY); p["th"] = 90 + 22 * math.sin(ph); p["sh"] = 90 + 22 * math.sin(ph) + 12 * max(0, math.cos(ph))
            robot(P, p, x, GROUND, 1.15, box=True)
        else:
            up_t0 = c["suelo"] - 1.6
            if t < up_t0:
                lv = 1 + 2 * prog(t, t_slip, t_slip + 0.7, lambda q: q * q)
                robot(P, seq([CARRY, TIP, FALL, LIE], lv), x, GROUND, 1.15)
                # la caja sale volando
                u = prog(t, t_slip, t_slip + 0.8, lambda q: q)
                bx = x + 120 + 260 * u; by = GROUND - 200 + 900 * (u - 0.45) ** 2 - 180
                by = min(by, GROUND - 90)
                with P.transform(0, 0, 1, rot=200 * u, cx=bx + 50, cy=by + 50):
                    P.rect(bx, by, bx + 100, by + 100, L.BROWN, 1, radius=8)
            else:
                lv = 5 * prog(t, up_t0, c["suelo"] + 0.3, in_out_cubic)
                robot(P, seq(GETUP, lv), x + 40, GROUND, 1.15)
                P.rect(860, GROUND - 100, 960, GROUND, L.BROWN, 1, radius=8)
            P.pill("se va a caer", 540, 640, 26, L.RED, prog(t, c["caer"] - 0.1, c["caer"] + 0.3) *
                   (1 - prog(t, c["clave"] - 0.2, c["clave"] + 0.2)))
            P.pill("pero no se queda ahí", 540, 640, 26, L.FG, prog(t, c["clave"], c["clave"] + 0.3))


# =============================================================== 9 · cierre: se levanta y vuelve a empezar
def close_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        # fantasmas de la simulación detrás
        ga = prog(t, c["sim2"] - 0.3, c["sim2"] + 0.4) * (1 - prog(t, c["end"] - 0.9, c["end"] - 0.3))
        if ga > 0:
            for i, gx in enumerate((120, 260, 900)):
                lv, _ = mini_level(i + 20, t - c["k0"], 0.8)
                robot(P, seq(GETUP, lv), gx, 760, 0.3, 0.35 * ga, body=L.GRAY)
        floor(P, 1)
        up = 5 * prog(t, c["veces"] - 0.6, c["veces"] + 1.4, in_out_cubic)
        tip = prog(t, c["end"] - 0.75, c["end"] - 0.05, in_out_cubic)
        if tip > 0:
            pose = mix(STAND, TIP, tip)
        else:
            pose = seq(GETUP, up)
        robot(P, pose, RX, GROUND, 1.3)


# =============================================================== setup
def setup(tl, data, episode):
    global TL, EP, CHUNKS, CUE
    TL, EP = tl, episode
    c = {}
    c["nadie"] = T("hook", "Nadie"); c["como"] = T("hook", "Cómo")
    c["c0"] = T("cuerpo"); c["espalda"] = T("cuerpo", "Espalda"); c["toca"] = T("cuerpo", "toca")
    c["roce"] = T("cuerpo", "roce")
    c["r0"] = T("receta"); c["receta"] = T("receta", "receta"); c["paso"] = T("receta", "paso", 1)
    c["falla"] = T("receta", "falla"); c["distinto"] = T("receta", "distinto"); c["end_receta"] = T("simula")
    c["s0"] = T("simula"); c["simulacion"] = T("simula", "simulación"); c["premia"] = T("simula", "premia")
    c["m0"] = T("mano"); c["equipo"] = T("mano", "equipo"); c["invisible"] = T("mano", "invisible")
    c["arriba"] = T("mano", "arriba"); c["soltando"] = T("mano", "soltando"); c["aprende"] = T("mano", "aprende")
    c["e0"] = T("etapas"); c["cualquier"] = T("etapas", "cualquier"); c["brusca"] = T("etapas", "brusca")
    c["despues"] = T("etapas", "Después"); c["suave"] = T("etapas", "suave")
    c["d0"] = T("dato"); c["n78"] = T("dato", "78"); c["control"] = T("dato", "control"); c["n42"] = T("dato", "42")
    c["i0"] = T("importa"); c["caer"] = T("importa", "caer"); c["clave"] = T("importa", "clave")
    c["suelo"] = T("importa", "suelo")
    c["k0"] = T("cierre"); c["veces"] = T("cierre", "veces"); c["sim2"] = T("cierre", "simulación")
    c["end"] = tl.duration
    CUE = c
    CHUNKS = tl.chunks(SUB.measure, max_words=4)


def scene_alpha(t):
    c = CUE
    return {
        "hook": window(t, -1, c["c0"] + 0.15, 0.01, FADE),
        "body": window(t, c["c0"] - 0.15, c["r0"] + 0.15, FADE, FADE),
        "recipe": window(t, c["r0"] - 0.15, c["s0"] + 0.15, FADE, FADE),
        "sim": window(t, c["s0"] - 0.15, c["m0"] + 0.15, FADE, FADE),
        "hand": window(t, c["m0"] - 0.15, c["e0"] + 0.15, FADE, FADE),
        "stage": window(t, c["e0"] - 0.15, c["d0"] + 0.15, FADE, FADE),
        "data": window(t, c["d0"] - 0.15, c["i0"] + 0.15, FADE, FADE),
        "matter": window(t, c["i0"] - 0.15, c["k0"] + 0.15, FADE, FADE),
        "close": window(t, c["k0"] - 0.15, c["end"] + 1, FADE, 0.01),
    }


def compose(P, t):
    al = scene_alpha(t)
    hook_scene(P, t, al["hook"])
    body_scene(P, t, al["body"])
    recipe_scene(P, t, al["recipe"])
    sim_scene(P, t, al["sim"], learn_over=None)
    hand_scene(P, t, al["hand"])
    stage_scene(P, t, al["stage"])
    data_scene(P, t, al["data"])
    matter_scene(P, t, al["matter"])
    close_scene(P, t, al["close"])


def draw_frame(P, t):
    c = CUE
    glow = 0.5 * pulse(t, c["invisible"] - 0.1, 1.2) + 0.5 * pulse(t, c["n42"] - 0.1, 1.2) \
        + 0.5 * pulse(t, c["sim2"] - 0.1, 1.2)
    L.background(P, t, glow=glow)
    compose(P, t)
    L.vignette(P, 0.5)
    header(P)
    L.sub_band(P)
    SUB.draw(P, CHUNKS, t, **L.SUB_COLORS)


def draw_cover(P, t=0.0):
    L.background(P, 1.0, glow=0.6)
    with P.transform(0, 190, 1.0, cx=540, cy=1000):
        floor(P, 1)
        robot(P, seq(FALLSEQ, 1.6), RX, GROUND, 1.3)
        qbadge(P, 820, 860, 1.0, s0=60)
    lines = ["¿CÓMO SE", "LEVANTA", "SOLO?"]
    s1 = min(110, min(110 * 900 / P.text_width(l, 110, C.FONT_BLACK) for l in lines))
    for k, l in enumerate(lines):
        P.text(l, 540, 520 + k * 122, s1, L.RED if k == 1 else L.FG, 1, face=C.FONT_BLACK)
    L.vignette(P, 0.4)
    header(P)


def sfx_cues(tl):
    c = CUE
    return [(1.3, "thump", 0.45), (c["como"], "pop_low", 0.3),
            (c["c0"], "whoosh", 0.25), (c["toca"], "pop", 0.3), (c["roce"], "tick", 0.25),
            (c["r0"], "whoosh_down", 0.25), (c["falla"], "thump", 0.35),
            (c["s0"], "whoosh", 0.25), (c["premia"], "ding", 0.3),
            (c["m0"], "whoosh_down", 0.25), (c["invisible"], "swell", 0.35), (c["soltando"], "riser", 0.2),
            (c["e0"], "whoosh", 0.25), (c["despues"], "pop", 0.25),
            (c["d0"], "whoosh_down", 0.3), (c["n78"], "tick", 0.3), (c["n42"], "ding", 0.4),
            (c["i0"], "whoosh", 0.25), (c["caer"] - 0.6, "thump", 0.35), (c["clave"], "pop", 0.25),
            (c["k0"], "whoosh_down", 0.3), (c["sim2"], "swell", 0.4)]


def music_kw(tl):
    c = CUE
    return {"arp_from": c["s0"], "pulse": (c["d0"], c["i0"]), "quiet": [(c["r0"] + 0.5, c["s0"])]}
