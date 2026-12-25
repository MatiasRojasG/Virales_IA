"""Escenas — «¿Qué hace el auto si te desmayas manejando?» (stheq.ia, motion graphics).

Hilo visual: el conductor visto por el parabrisas; se le cierran los ojos y la cabeza cae → sus manos sueltan el volante y
el camino sigue pasando → dos señales (volante y pedales) que se vuelven planas → dos conductores distintos, la misma
señal plana: el auto no puede saber cuál es → aviso en la pantalla, alarma, tirón de freno → desde arriba: intermitentes,
el auto sigue en su pista y la velocidad baja de 100 a 0 → otro modelo se va a la orilla y llama → 1.000 puntos, 13 rojos
→ el auto se sale del camino → interruptor y mano que vuelve al volante → de nuevo el conductor del inicio (loop).
"""
from __future__ import annotations
import math
import numpy as np
import skia
from PIL import Image
from reelforge import config as C
from reelforge import subtitles as SUB
from reelforge import audio as AU
from reelforge.draw import paint
from reelforge.ease import clamp, lerp, prog, window, pulse, out_cubic, out_back, in_out_cubic
from reelforge import marca as L

TL = None; EP = {}; CUE = {}; CHUNKS = []
_IMG = {}
FADE = 0.35
LX, RX = 330, 750
CX = 540
V0 = 620.0                       # px/s del camino «a 100 km/h»


def T(beat, word=None, which=0, end=False):
    return TL.t(beat, word, which, end)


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


def poly(P, pts, rgb, a, stroke=None):
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]: p.lineTo(*q)
    p.close(); P.c.drawPath(p, paint(rgb, a, stroke))


# =============================================================== piezas
def wheel(P, x, y, r, ang=0.0, a=1.0, rgb=None):
    if a <= 0: return
    rgb = rgb or L.FG
    with P.layer(a):
        with P.transform(rot=ang, cx=x, cy=y):
            P.circle(x, y, r, rgb, 1, stroke=r * 0.16)
            for deg in (180, 0, 90):
                q = math.radians(deg)
                P.line(x + r * 0.2 * math.cos(q), y + r * 0.2 * math.sin(q), x + r * 0.92 * math.cos(q), y + r * 0.92 * math.sin(q), rgb, 1, w=r * 0.13)
            P.circle(x, y, r * 0.27, L.CARD, 1); P.circle(x, y, r * 0.27, rgb, 1, stroke=r * 0.08)
            P.rect(x - r * 0.1, y - r * 1.07, x + r * 0.1, y - r * 0.93, L.RED, 1, radius=4)


def face(P, x, y, s, lid=0.0, a=1.0, smile=0.0, look=0.0):
    """Cabeza genérica; lid = párpados (0 abiertos, 1 cerrados)."""
    if a <= 0: return
    with P.layer(a):
        L.head(P, x, y, s, eyes_closed=lid > 0.93, smile=smile)
        if 0 < lid <= 0.93:
            for dx in (-60, 60):
                ex, ey = x + dx * s, y - 10 * s
                P.rect(ex - 30 * s, ey - 17 * s, ex + 30 * s, ey - 17 * s + 31 * s * lid, L.SKIN, 1)
                P.line(ex - 27 * s, ey - 17 * s + 31 * s * lid, ex + 27 * s, ey - 17 * s + 31 * s * lid, L.hx("#2a2018"), 1, w=4 * s)


def road_persp(P, dist, a=1.0):
    """Camino que queda atrás, visto por la luneta (marcas que se alejan)."""
    if a <= 0: return
    with P.layer(a):
        poly(P, [(500, 610), (580, 610), (980, 1010), (100, 1010)], L.CARD, 1)
        P.line(500, 610, 100, 1010, L.DIM, 1, w=5); P.line(580, 610, 980, 1010, L.DIM, 1, w=5)
        for k in range(6):
            u = 1 - ((k / 6 + dist / 900) % 1.0); v = min(1.0, u + 0.07)
            for x in (-1, 1):
                ya, yb = 610 + 400 * u * u, 610 + 400 * v * v
                P.line(CX + x * (24 + 310 * u * u), ya, CX + x * (24 + 310 * v * v), yb, L.FG, 0.8 * clamp(u * 4), w=3 + 9 * u)


def cabin(P, t, dist, lid, fall, a=1.0, hands=1.0, ang=0.0, drop=0.0):
    """Conductor visto por el parabrisas. fall = caída de la cabeza (0–1), drop = manos que caen (0–1)."""
    if a <= 0: return
    with P.layer(a):
        frame = [(210, 560), (870, 560), (985, 1130), (95, 1130)]
        P.c.save()
        q = skia.Path(); q.moveTo(*frame[0]); [q.lineTo(*p) for p in frame[1:]]; q.close()
        P.c.clipPath(q, doAntiAlias=True)
        P.rect(80, 540, 1000, 1140, L.hx("#101010"), 1)
        road_persp(P, dist)
        P.rect(385, 640, 695, 1120, L.LINE, 1, radius=60)                      # asiento
        P.rect(330, 905, 750, 1300, L.GRAY, 1, radius=110)                      # hombros
        P.line(400, 915, 640, 1135, L.DIM, 1, w=26, cap="butt")                 # cinturón
        with P.transform(rot=17 * fall, cx=CX, cy=940):
            face(P, CX, 772 + 26 * fall, 0.72, lid)
        P.c.restore()
        poly(P, frame, L.FG, 1, 8)
        P.line(60, 1140, 1020, 1140, L.FG, 1, w=8)
        wheel(P, CX, 1160, 128, ang)
        for s in (-1, 1):
            q = math.radians(-90 + s * 62 + ang)
            hx = CX + 128 * math.cos(q); hy = 1160 + 128 * math.sin(q)
            ex = CX + s * 205; ey = 1235
            hx, hy = lerp(hx, ex, drop), lerp(hy, ey, drop)
            P.line(CX + s * 205, 1040 + 40 * drop, hx, hy, L.GRAY, hands, w=44)
            P.circle(hx, hy, 31, L.SKIN, hands)


def car_top(P, x, y, a=1.0, yaw=0.0, hazard=0.0, t=0.0, s=1.0, brake=0.0):
    if a <= 0: return
    w, h = 190, 350
    with P.layer(a):
        with P.transform(s=s, rot=yaw, cx=x, cy=y):
            P.rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2, L.CARD, 1, radius=54)
            P.rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2, L.FG, 1, stroke=5, radius=54)
            poly(P, [(x - 74, y - 70), (x + 74, y - 70), (x + 60, y - 10), (x - 60, y - 10)], L.DIM, 1)
            poly(P, [(x - 66, y + 110), (x + 66, y + 110), (x + 74, y + 140), (x - 74, y + 140)], L.DIM, 1)
            P.rect(x - 60, y - 6, x + 60, y + 104, L.LINE, 1, radius=16)
            for d in (-1, 1):
                P.rect(x + d * 60 - 22, y - h / 2 + 6, x + d * 60 + 22, y - h / 2 + 22, L.FG, 1, radius=6)
                P.rect(x + d * 62 - 20, y + h / 2 - 20, x + d * 62 + 20, y + h / 2 - 6, L.RED, 0.45 + 0.55 * brake, radius=6)
                if brake > 0: P.rect(x + d * 62 - 24, y + h / 2 - 22, x + d * 62 + 24, y + h / 2 + 4, L.RED, 0.6 * brake, radius=6, blur=12)
            on = hazard * (1.0 if (t * 1.6) % 1.0 < 0.5 else 0.0)
            if on > 0:
                for dx in (-1, 1):
                    for dy in (-1, 1):
                        px, py = x + dx * 88, y + dy * 150
                        P.circle(px, py, 44, L.RED, 0.55 * on, blur=16); P.circle(px, py, 14, L.RED, on)


def road_top(P, dist, a=1.0, shoulder=False):
    if a <= 0: return
    with P.layer(a):
        P.rect(150, 480, 930, 1272, L.CARD, 0.55)
        with P.clip_rect(150, 480, 930, 1272):
            off = dist % 140
            for y in range(-140, 940, 140):
                P.line(LX, 480 + y + off, LX, 556 + y + off, L.FG, 1, w=12, cap="butt")
            P.line(RX, 480, RX, 1272, L.FG, 1, w=12, cap="butt")
            for y in range(-140, 940, 140):                      # textura de la berma
                P.line(800, 480 + y + off, 880, 430 + y + off, L.DIM, 0.8 if shoulder else 0.35, w=5)


def signal(P, x0, y, w, t, flat, a=1.0, rgb=None):
    """Señal que se mueve y se aplana de derecha a izquierda (flat = 0–1)."""
    if a <= 0: return
    P.rect(x0, y - 70, x0 + w, y + 70, L.CARD, 0.8 * a, radius=14)
    p = skia.Path(); n = 90
    for i in range(n + 1):
        u = i / n
        amp = 42 * clamp((1 - flat * 1.15 - u) * 8 + 0.0) if flat > 0 else 42
        ph = u * 20 + t * 5
        v = amp * (0.6 * math.sin(ph) + 0.4 * math.sin(ph * 2.3 + 1))
        xx, yy = x0 + 16 + (w - 32) * u, y - v
        p.moveTo(xx, yy) if i == 0 else p.lineTo(xx, yy)
    P.c.drawPath(p, paint(rgb or (L.RED if flat >= 0.85 else L.FG), a, 6))


def pedals(P, x, y, a=1.0, press=0.0):
    if a <= 0: return
    with P.layer(a):
        for k, (dx, w, h) in enumerate(((-52, 78, 66), (48, 52, 118))):
            d = 14 * press if k else 0
            P.line(x + dx, y - 110, x + dx, y + d, L.GRAY, 1, w=12)
            P.rect(x + dx - w / 2, y - h / 2 + 20 + d, x + dx + w / 2, y + h / 2 + 20 + d, L.CARD, 1, radius=12)
            P.rect(x + dx - w / 2, y - h / 2 + 20 + d, x + dx + w / 2, y + h / 2 + 20 + d, L.FG, 1, stroke=6, radius=12)
            for j in (-1, 0, 1): P.line(x + dx - w * 0.26, y + 20 + d + j * 16, x + dx + w * 0.26, y + 20 + d + j * 16, L.GRAY, 1, w=5)


# =============================================================== 1–2 · gancho y manos que sueltan
def hook_scene(P, t, a):
    if a <= 0: return
    c = CUE
    lid = lerp(0.35, 1.0, prog(t, c["desmayas"] - 0.5, c["desmayas"] + 0.15, in_out_cubic)) + (0.12 * math.sin(t * 3) if t < c["desmayas"] - 0.5 else 0)
    fall = prog(t, c["desmayas"] - 0.1, c["desmayas"] + 0.7, in_out_cubic)
    drop = prog(t, c["sueltan"] - 0.1, c["sueltan"] + 0.6, in_out_cubic)
    ang = 5 * math.sin(t * 2.2) * (1 - fall) + 11 * prog(t, c["sueltan"], c["sueltan"] + 1.5, in_out_cubic)
    cabin(P, t, t * V0, lid, fall, a, drop=drop, ang=ang)
    qbadge(P, 830, 640, prog(t, c["frena"] - 0.1, c["frena"] + 0.4) * a * (1 - prog(t, c["sueltan"] - 0.4, c["sueltan"])), 52)


# =============================================================== 3 · nadie mueve nada
def notice_scene(P, t, a):
    if a <= 0: return
    c = CUE
    f1 = prog(t, c["volante"] - 0.35, c["volante"] + 0.45, in_out_cubic)
    f2 = prog(t, c["pedales"] - 0.45, c["pedales"] + 0.4, in_out_cubic)
    with P.layer(a):
        wheel(P, 260, 700, 105, 12 * math.sin(t * 2.6) * (1 - f1))
        signal(P, 440, 700, 480, t, f1)
        pedals(P, 260, 1060, 1, (0.5 + 0.5 * math.sin(t * 3)) * (1 - f2))
        signal(P, 440, 1060, 480, t + 3, f2)


# =============================================================== 4 · ¿desmayado o relajado?
def doubt_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        a1 = prog(t, c["desmayaste"] - 0.35, c["desmayaste"] + 0.1); a2 = prog(t, c["relajado"] - 0.4, c["relajado"] + 0.1)
        for k, (x, al) in enumerate(((300, a1), (780, a2))):
            if al <= 0: continue
            with P.layer(al):
                P.rect(x - 200, 500, x + 200, 960, L.CARD, 0.7, radius=30)
                with P.clip_rect(x - 200, 500, x + 200, 960):
                    P.rect(x - 150, 850, x + 150, 1100, L.GRAY, 1, radius=80)
                    if k == 0:
                        with P.transform(rot=17, cx=x, cy=880): face(P, x, 735, 0.6, 1.0)
                    else:
                        with P.transform(rot=2.5 * math.sin(t * 2.4), cx=x, cy=880): face(P, x, 715, 0.6, 0.0, smile=1.0)
        sa = prog(t, c["nosabe"] - 0.3, c["nosabe"] + 0.2)
        for x in (300, 780):                                        # la misma señal en los dos
            signal(P, x - 200, 1050, 400, t, 1.0, max(sa, 0.0))
        qbadge(P, 540, 1190, prog(t, c["pregunta"] - 0.1, c["pregunta"] + 0.35), 58)
        if t > c["pregunta"]:
            u = ((t - c["pregunta"]) * 0.9) % 1
            P.circle(540, 1190, 58 + 60 * u, L.RED, 0.6 * (1 - u), stroke=5)


# =============================================================== 5 · tres avisos
def alerts_scene(P, t, a):
    if a <= 0: return
    c = CUE
    s2 = prog(t, c["alarma"] - 0.35, c["alarma"], in_out_cubic); s3 = prog(t, c["frenazo"] - 0.55, c["frenazo"] - 0.15, in_out_cubic)
    with P.layer(a):
        # tablero con aviso y alarma
        a12 = 1 - s3
        if a12 > 0:
            with P.layer(a12):
                P.rect(190, 540, 890, 1020, L.CARD, 1, radius=50); P.rect(190, 540, 890, 1020, L.FG, 1, stroke=6, radius=50)
                on = prog(t, c["pantalla"] - 0.4, c["pantalla"])
                blink = 1.0 if s2 <= 0 else (1.0 if (t * 3) % 1 < 0.6 else 0.25)
                rgb = L.RED if s2 > 0.5 else L.FG
                wheel(P, 540, 780, 130, 0, on * blink, rgb=rgb)
                for s in (-1, 1):
                    P.circle(540 + s * lerp(215, 142, 0.5 + 0.5 * math.sin(t * 4)), 760, 30, L.SKIN, on * blink)
                if s2 > 0:
                    for k in range(3):
                        u = ((t * 1.3 + k / 3) % 1)
                        for s in (-1, 1):
                            r = 60 + 120 * u; xc = 540 + s * 300
                            P.c.drawArc(skia.Rect.MakeLTRB(xc - r, 780 - r, xc + r, 780 + r), -40 if s > 0 else 140, 80, False,
                                        paint(L.RED, s2 * (1 - u), 9))
        # el tirón de freno, desde arriba
        if s3 > 0:
            with P.layer(s3):
                j = pulse(t, c["frenazo"] - 0.02, 0.55)
                dist = t * V0 - 90 * prog(t, c["frenazo"], c["frenazo"] + 0.4)
                with P.clip_rect(150, 480, 930, 1120):
                    road_top(P, dist)
                    car_top(P, CX, 810 + 34 * j, 1, brake=j)
        # tres pasos
        for k, key in enumerate(("pantalla", "alarma", "frenazo")):
            u = prog(t, c[key] - 0.1, c[key] + 0.3)
            x = 340 + k * 200
            if k < 2: P.line(x + 44, 1210, x + 156, 1210, L.DIM, 1, w=6)
            P.circle(x, 1210, 40, L.DIM, 1, stroke=6)
            if u > 0: P.circle(x, 1210, 40 * out_back(u), L.RED, u)
            P.text(str(k + 1), x, 1226, 44, L.FG, 0.45 + 0.55 * u, face=C.FONT_BLACK)


# =============================================================== 6 · el auto se detiene
def stop_u(t):
    c = CUE
    return clamp((t - c["frena2"]) / (c["detenerse"] + 0.7 - c["frena2"]))


def stop_dist(t):
    c = CUE
    t0 = c["frena2"]; D = c["detenerse"] + 0.7 - t0
    if t <= t0: return t * V0
    q = min(t - t0, D)
    return t0 * V0 + V0 * (q - q * q / (2 * D))


def stop_scene(P, t, a):
    if a <= 0: return
    c = CUE
    u = stop_u(t); hz = 1.0 if t > c["intermitentes"] - 0.1 else 0.0
    with P.layer(a):
        road_top(P, stop_dist(t))
        la = window(t, c["pista"] - 0.3, c["frena2"] + 0.4, 0.3, 0.5)
        if la > 0: P.rect(LX + 8, 480, RX - 8, 1272, L.FG, 0.10 * la)
        car_top(P, CX, 960, 1, hazard=hz, t=t, brake=1.0 if u > 0 else 0.0)
        sa = prog(t, c["intermitentes"] - 0.3, c["intermitentes"] + 0.2)
        km = round(100 * (1 - u))
        P.text(f"{km}", CX, 640, 150, L.RED if km == 0 else L.FG, sa, face=C.FONT_BLACK)
        P.text("km/h", CX, 700, 40, L.GRAY, sa, face=C.FONT_BOLD)


# =============================================================== 7 · la orilla y la llamada
def extra_scene(P, t, a):
    if a <= 0: return
    c = CUE
    u = prog(t, c["orilla"] - 1.0, c["orilla"] + 0.4, in_out_cubic)
    t0, D = c["x0"] - 0.2, c["orilla"] + 0.6 - c["x0"] + 0.2
    q = clamp(t - t0, 0, D); dist = 260 * (q - q * q / (2 * D))
    with P.layer(a):
        road_top(P, dist, shoulder=True)
        yaw = 13 * math.sin(math.pi * u)
        car_top(P, lerp(CX, 836, u), 960, 1, yaw=yaw, hazard=1, t=t, brake=1, s=0.86)
        ea = prog(t, c["emergencias"] - 0.35, c["emergencias"] + 0.1)
        if ea > 0:
            x, y = 540, 640
            for k in range(3):
                r = 90 + ((t * 90 + k * 45) % 135)
                P.circle(x, y, r, L.RED, ea * (1 - (r - 90) / 135) * 0.8, stroke=5)
            s = out_back(ea)
            P.circle(x, y, 82 * s, L.FG, ea)
            P.rect(x - 16 * s, y - 50 * s, x + 16 * s, y + 50 * s, L.RED, ea, radius=5)
            P.rect(x - 50 * s, y - 16 * s, x + 50 * s, y + 16 * s, L.RED, ea, radius=5)


# =============================================================== 8 · el dato
_rng = np.random.default_rng(7)
REDS = set(int(i) for i in _rng.choice(1000, 13, replace=False))


def stat_scene(P, t, a):
    if a <= 0: return
    c = CUE
    sw = prog(t, c["pero"] - 0.25, c["pero"] + 0.15, in_out_cubic)
    with P.layer(a):
        if sw < 1:
            with P.layer(1 - sw):
                hl = prog(t, c["uno"] - 0.1, c["uno"] + 0.6)
                g = prog(t, c["d0"] - 0.15, c["d0"] + 0.9)
                for i in range(1000):
                    col, row = i % 40, i // 40
                    al = clamp(g * 1.6 - (col + row) / 65 * 0.6)
                    if al <= 0: continue
                    x, y = 150 + col * 20, 500 + row * 20
                    if i in REDS and hl > 0: P.circle(x, y, 7 + 6 * out_back(hl), L.RED, al)
                    else: P.circle(x, y, 7, L.GRAY, al * (1 - 0.55 * hl))
                P.text("1,3 %", CX, 1180, 150, L.RED, prog(t, c["uno"], c["uno"] + 0.4), face=C.FONT_BLACK)
        if sw > 0:
            with P.layer(sw):
                with P.clip_rect(150, 480, 930, 1272):
                    road_top(P, t * V0 * 0.6, shoulder=True)
                    u = prog(t, c["salga"] - 1.3, c["salga"] + 0.6, in_out_cubic)
                    car_top(P, lerp(CX, 900, u), 900 - 60 * u, 1, yaw=20 * u, s=0.86)
                    if u > 0.35:
                        P.rect(RX - 26, 480, RX + 26, 1272, L.RED, 0.45 * clamp((u - 0.35) * 3), blur=14)


# =============================================================== 9 · límites
def limit_scene(P, t, a):
    if a <= 0: return
    c = CUE
    sw = prog(t, c["despiertas"] - 0.45, c["despiertas"] - 0.05, in_out_cubic)
    with P.layer(a):
        if sw < 1:
            with P.layer(1 - sw):
                # tres autos: solo uno lo trae
                for k, x in enumerate((270, 540, 810)):
                    al = prog(t, c["l0"] + 0.12 * k, c["l0"] + 0.4 + 0.12 * k)
                    has = prog(t, c["todos"], c["todos"] + 0.4)
                    car_top(P, x, 720, al * (1 if k == 1 else 1 - 0.65 * has), s=0.8, hazard=has if k == 1 else 0, t=t)
                on = prog(t, c["activarlo"] - 0.1, c["activarlo"] + 0.3, in_out_cubic)
                ta = prog(t, c["algunos"] - 0.3, c["algunos"] + 0.1)
                P.rect(420, 1030, 660, 1150, L.DIM, ta, radius=60)
                P.rect(420, 1030, 660, 1150, L.RED, ta * on, radius=60)
                P.circle(lerp(480, 600, on), 1090, 47, L.FG, ta)
        if sw > 0:
            lid = 1 - prog(t, c["despiertas"] - 0.1, c["despiertas"] + 0.4)
            fall = 1 - prog(t, c["despiertas"], c["despiertas"] + 0.6, in_out_cubic)
            drop = 1 - prog(t, c["mueves"] - 0.3, c["mueves"] + 0.3, in_out_cubic)
            ang = 22 * math.sin((t - c["mueves"]) * 3.2) * window(t, c["mueves"] + 0.1, c["tu"] + 0.3, 0.3, 0.5)
            cabin(P, t, t * V0, lid, fall, sw, drop=drop, ang=ang)


# =============================================================== 10 · cierre (loop)
def close_scene(P, t, a):
    if a <= 0: return
    c = CUE
    aw = prog(t, c["veces"] + 0.45, c["end"] - 0.05, in_out_cubic)          # vuelve al cuadro inicial
    lid = lerp(1.0, 0.35, aw); fall = 1 - aw
    cabin(P, t, t * V0, lid, fall, a, drop=fall, ang=11 * fall)
    k0 = c["auto2"]
    fade = 1 - prog(t, c["veces"] + 0.4, c["veces"] + 0.8)
    for k in range(3):                                                      # las tres preguntas
        qbadge(P, 340 + 200 * k, 510, prog(t, c["preguntarte"] + 0.28 * k, c["preguntarte"] + 0.3 + 0.28 * k) * a * fade, 40)


# =============================================================== sonidos
def _alarm():
    sr = getattr(AU, "SR", 48000); n = int(0.7 * sr); tt = np.arange(n) / sr
    gate = ((tt * 5) % 1 < 0.55).astype(float)
    k = max(1, int(0.004 * sr)); gate = np.convolve(gate, np.ones(k) / k, "same")
    env = np.minimum(1, (0.7 - tt) / 0.05)
    return (np.sin(2 * np.pi * 1180 * tt) * gate * env * 0.16).astype(np.float32)


AU.SFX["alarm"] = _alarm


def setup(tl, data, episode):
    global TL, EP, CHUNKS, CUE
    TL, EP = tl, episode
    CUE = dict(
        desmayas=T("hook", "desmayas"), frena=T("hook", "frena"),
        s0=T("suelto"), sueltan=T("suelto", "sueltan"),
        n0=T("nota"), volante=T("nota", "volante"), pedales=T("nota", "pedales"),
        u0=T("duda"), desmayaste=T("duda", "desmayaste"), relajado=T("duda", "relajado"), nosabe=T("duda", "sabe"), pregunta=T("duda", "pregunta"),
        a0=T("avisos"), pantalla=T("avisos", "pantalla"), alarma=T("avisos", "alarma"), nada=T("avisos", "Nada"), frenazo=T("avisos", "frenazo"),
        e0=T("decide"), esperar=T("decide", "esperar"), intermitentes=T("decide", "intermitentes"), pista=T("decide", "pista"),
        frena2=T("decide", "frena"), detenerse=T("decide", "detenerse"),
        x0=T("extra"), orilla=T("extra", "orilla"), emergencias=T("extra", "emergencias"),
        d0=T("dato"), estudio=T("dato", "estudio"), uno=T("dato", "1,3%"), pero=T("dato", "cuando"), salga=T("dato", "salirse"),
        l0=T("limite"), todos=T("limite", "todos"), algunos=T("limite", "veces"), activarlo=T("limite", "activarlo"),
        despiertas=T("limite", "despiertas"), mueves=T("limite", "mueves"), tu=T("limite", "tú"),
        k0=T("cierre"), auto2=T("cierre", "auto"), preguntarte=T("cierre", "preguntarte"), veces=T("cierre", "veces"), end=tl.duration)
    CHUNKS = tl.chunks(SUB.measure, max_words=4)


SEQ = (("n0", "hook", hook_scene), ("u0", "n0", notice_scene), ("a0", "u0", doubt_scene), ("e0", "a0", alerts_scene), ("x0", "e0", stop_scene),
       ("d0", "x0", extra_scene), ("l0", "d0", stat_scene), ("k0", "l0", limit_scene), (None, "k0", close_scene))


def compose(P, t):
    c = CUE
    for end, ini, fn in SEQ:
        t0 = -1 if ini == "hook" else c[ini] - 0.15
        t1 = c[end] + 0.15 if end else c["end"] + 1
        fn(P, t, window(t, t0, t1, 0.01 if ini == "hook" else FADE, FADE if end else 0.01))


def draw_frame(P, t):
    c = CUE
    L.background(P, t, glow=0.5 * pulse(t, c["esperar"] - 0.1, 1.2) + 0.5 * pulse(t, c["uno"] - 0.1, 1.2) + 0.4 * pulse(t, c["auto2"] - 0.1, 1.2))
    compose(P, t)
    L.vignette(P, 0.5)
    header(P)
    L.sub_band(P)
    SUB.draw(P, CHUNKS, t, **L.SUB_COLORS)


def draw_cover(P, t=0.0):
    L.background(P, 1.0, glow=0.6)
    with P.transform(0, 270, 0.9, cx=540, cy=900):
        cabin(P, 0, 200, 1.0, 1.0, 1, drop=1, ang=11)
    lines = ["TE DESMAYAS", "MANEJANDO.", "¿QUIÉN FRENA?"]
    s1 = min(110, min(110 * 900 / P.text_width(l, 110, C.FONT_BLACK) for l in lines))
    for k, l in enumerate(lines):
        P.text(l, 540, 480 + k * 116, s1, L.RED if k == 2 else L.FG, 1, face=C.FONT_BLACK)
    L.vignette(P, 0.4)
    header(P)


def sfx_cues(tl):
    c = CUE
    return [(c["desmayas"], "whoosh_down", 0.35), (c["frena"], "pop", 0.3), (c["sueltan"], "whoosh_down", 0.25),
            (c["n0"], "whoosh", 0.25), (c["volante"], "tick", 0.3), (c["pedales"], "tick", 0.3),
            (c["u0"], "whoosh", 0.25), (c["pregunta"], "pop", 0.35),
            (c["pantalla"], "ding", 0.3), (c["alarma"], "alarm", 0.5), (c["frenazo"], "whoosh_down", 0.45),
            (c["esperar"], "swell", 0.3), (c["intermitentes"], "tick", 0.35), (c["intermitentes"] + 0.62, "tick", 0.3),
            (c["frena2"], "whoosh_down", 0.3), (c["detenerse"] + 0.3, "ding", 0.35),
            (c["orilla"], "whoosh", 0.25), (c["emergencias"], "pop", 0.35),
            (c["d0"], "whoosh", 0.25), (c["uno"], "pop", 0.35), (c["salga"], "whoosh_down", 0.3),
            (c["activarlo"], "tick", 0.4), (c["mueves"], "whoosh", 0.25),
            (c["auto2"], "ding", 0.35), (c["veces"], "swell", 0.3)]


def music_kw(tl):
    c = CUE
    return {"arp_from": c["n0"], "pulse": (c["e0"], c["d0"]), "quiet": [(c["nada"], c["frenazo"])]}
