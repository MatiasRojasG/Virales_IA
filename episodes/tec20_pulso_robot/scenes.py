"""Escenas — «¿Por qué no tiembla la mano de un robot cirujano?» (stheq.ia, motion graphics).

Hilo visual: una mano humana y un brazo robótico, cada uno con una pinza sobre un vaso sanguíneo; la punta de la mano
tiembla (lupa con el rastro rojo) y sobre el robot aparece un «?» → el temblor como onda: 10 vaivenes en 1 segundo,
≈0,1 mm, y la punta dentro de un vaso de pocos milímetros → consola y brazos del robot que copian el movimiento (con
temblor) → la señal se separa en lo lento (intención, blanco) y lo rápido (temblor, rojo) → un filtro deja pasar lo
lento y borra lo rápido → escala 7:1: la mano recorre 7 cm, la pinza 1 cm, y el temblor se achica → estudio de 2004:
pinzas comunes = solo filtro; con escala ✓ → simulación propia: temblor ÷ ≈40 → vuelve la escena inicial, ahora con
la punta del robot quieta (loop). Las curvas de temblor salen de experiment.py (datos.npz).
"""
from __future__ import annotations
import math, json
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

with np.load(HERE / "datos.npz") as _z:
    D = {k: _z[k] for k in _z.files}
RES = json.loads((HERE / "resultados.json").read_text())
FS = 250
N = len(D["t"])
_k = np.ones(5) / 5                          # suavizado leve solo para dibujar (quita el ruido fino)
for _n in ("tx", "ty"):
    D[_n] = np.convolve(np.r_[D[_n][-4:], D[_n]], _k, "valid")[:N]
def _hp(x, w=63):                            # quita la deriva lenta (retraso del filtro sobre la intención)
    xp = np.r_[x[-w:], x, x[:w]]
    return x - np.convolve(xp, np.ones(w) / w, "same")[w:-w]
D["rx"] = _hp(D["fx"] - D["ix"]); D["ry"] = _hp(D["fy"] - D["iy"])   # temblor que deja pasar el filtro


def trem(t, k=0):
    """Temblor (mm) en el instante t (en bucle)."""
    i = int(t * FS) % N
    return float(D["tx"][i]), float(D["ty"][(i + 97 * k) % N])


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
def path_poly(pts, close=False):
    p = skia.Path()
    for i, (x, y) in enumerate(pts):
        p.moveTo(x, y) if i == 0 else p.lineTo(x, y)
    if close: p.close()
    return p


def instrument(P, x0, y0, x1, y1, a=1.0, open_=0.3, rgb=None):
    """Pinza larga: vara de (x0,y0) a la punta (x1,y1) con dos mandíbulas."""
    if a <= 0: return
    rgb = rgb or L.FG
    P.line(x0, y0, x1, y1, rgb, a, w=9)
    ang = math.atan2(y1 - y0, x1 - x0)
    for s in (-1, 1):
        an = ang + s * (0.12 + 0.35 * open_)
        P.line(x1, y1, x1 + 34 * math.cos(an), y1 + 34 * math.sin(an), rgb, a, w=6)
    P.circle(x1, y1, 7, rgb, a)


def hand(P, x, y, a=1.0, s=1.0):
    """Mano estilizada que sostiene la pinza en (x,y): antebrazo arriba a la derecha."""
    if a <= 0: return
    with P.layer(a), P.transform(x, y, s, cx=0, cy=0):
        P.c.drawPath(path_poly([(30, -40), (250, -230), (320, -150), (110, 40)], True), paint(L.SKIN, 1))
        P.rect(-20, -70, 110, 50, L.SKIN, 1, radius=48)
        for k in range(3):
            P.rect(-48 + k * 6, -46 + k * 30, 40 + k * 6, -18 + k * 30, L.SKIN, 1, radius=14)
            P.rect(-48 + k * 6, -46 + k * 30, 40 + k * 6, -18 + k * 30, L.BROWN, 0.6, stroke=2.5, radius=14)
        P.rect(-60, -90, 30, -58, L.SKIN, 1, radius=16)
        P.rect(-60, -90, 30, -58, L.BROWN, 0.6, stroke=2.5, radius=16)
        P.rect(200, -250, 340, -130, L.CARD, 1, radius=26)  # manga


def robot_arm(P, bx, by, tx, ty, a=1.0, rgb=None, l1=300, l2=260, flip=False):
    """Brazo de 2 eslabones desde la base (bx,by) hasta la muñeca (tx,ty)."""
    if a <= 0: return
    rgb = rgb or L.GRAY
    dx, dy = tx - bx, ty - by
    d = min(math.hypot(dx, dy), l1 + l2 - 1)
    c2 = (d * d - l1 * l1 - l2 * l2) / (2 * l1 * l2)
    q2 = math.acos(clamp(c2, -1, 1)) * (1 if flip else -1)
    q1 = math.atan2(dy, dx) - math.atan2(l2 * math.sin(q2), l1 + l2 * math.cos(q2))
    ex, ey = bx + l1 * math.cos(q1), by + l1 * math.sin(q1)
    with P.layer(a):
        P.rect(bx - 70, by - 20, bx + 70, by + 40, L.DIM, 1, radius=14)
        P.line(bx, by, ex, ey, rgb, 1, w=46)
        P.line(ex, ey, tx, ty, rgb, 1, w=36)
        for (jx, jy, r) in ((bx, by, 34), (ex, ey, 30), (tx, ty, 24)):
            P.circle(jx, jy, r, L.DIM, 1); P.circle(jx, jy, r, rgb, 1, stroke=5)


def vessel(P, x0, x1, y, a=1.0, w=56):
    if a <= 0: return
    P.rect(x0, y - w / 2, x1, y + w / 2, L.RED, 0.16 * a, radius=w / 2)
    P.line(x0 + w / 2, y - w / 2, x1 - w / 2, y - w / 2, L.RED, 0.75 * a, w=4)
    P.line(x0 + w / 2, y + w / 2, x1 - w / 2, y + w / 2, L.RED, 0.75 * a, w=4)


def trace(P, t, x, y, scale, a, rgb, span=0.8, k=0, filt=0.0, w=4):
    """Rastro del temblor (últimos `span` s) dibujado alrededor de (x,y); filt mezcla hacia la salida filtrada."""
    if a <= 0: return
    n = int(span * FS); i1 = int(t * FS)
    pts = []
    for j in range(n):
        i = (i1 - n + j) % N
        tx_ = D["tx"][i]; ty_ = D["ty"][(i + 97 * k) % N]
        if filt > 0:
            fx = D["fx"][i] - D["ix"][i]; fy = D["fy"][i] - D["iy"][i]
            tx_ = lerp(tx_, fx, filt); ty_ = lerp(ty_, fy, filt)
        pts.append((x + tx_ * scale, y + ty_ * scale))
    p = path_poly(pts)
    P.c.drawPath(p, paint(rgb, a * 0.9, w))


def magnifier(P, x, y, r, a, t, scale, rgb, k=0, filt=0.0, label=None, span=0.6):
    """Lupa sobre la punta: el vaivén de la punta en el tiempo (onda que avanza) y la punta (punto) a la derecha."""
    if a <= 0: return
    with P.layer(a):
        P.circle(x, y, r, L.BG, 0.92)
        n = int(span * FS); i1 = int(t * FS)
        pts = []
        for j in range(n + 1):
            i = (i1 - n + j) % N
            v = lerp(D["tx"][(i + 97 * k) % N], D["rx"][(i + 97 * k) % N], filt)
            pts.append((x - r * 0.85 + 1.4 * r * j / n, y + v * scale))
        with P.clip_rect(x - r, y - r, x + r, y + r):
            P.line(x - r, y, x + r, y, L.DIM, 1, w=2)
            P.c.drawPath(path_poly(pts), paint(rgb, 1, 5))
            P.circle(pts[-1][0], pts[-1][1], 11, L.FG, 1)
        P.circle(x, y, r, L.FG, 0.9, stroke=5)
        if label: P.pill(label, x, y + r + 32, 26, L.GRAY, 1)


def qbadge(P, x, y, a):
    if a <= 0: return
    s = out_back(clamp(a))
    P.circle(x, y, 48 * s, L.RED, a)
    P.text("?", x, y + 24 * s, 72 * s, L.FG, a, face=C.FONT_BLACK)


def check(P, x, y, r, a):
    if a <= 0: return
    s = out_back(clamp(a))
    P.circle(x, y, r * s, L.RED, a)
    P.line(x - r * 0.42, y + r * 0.02, x - r * 0.1, y + r * 0.34, L.FG, a, w=r * 0.17)
    P.line(x - r * 0.1, y + r * 0.34, x + r * 0.46, y - r * 0.32, L.FG, a, w=r * 0.17)


# =============================================================== escena 1/7: mano vs robot (hook y cierre)
def duo(P, t, a, robot_a=1.0, q=0.0, still=0.0, ok=0.0):
    """Mano a la izquierda y robot a la derecha, con sus pinzas sobre el mismo vaso; lupas abajo."""
    if a <= 0: return
    with P.layer(a):
        VY = 960
        vessel(P, 70, 1010, VY, 1)
        dx, dy = trem(t, 0); amp = 55                  # temblor exagerado para que se vea
        tipx, tipy = 300 + dx * amp, VY - 25 + dy * amp
        instrument(P, tipx + 150, tipy - 330, tipx, tipy, 1)
        hand(P, tipx + 105, tipy - 235, 1, 0.75)
        magnifier(P, 270, 1160, 105, 1, t, 380, L.RED, k=0, label="tu mano")
        if robot_a > 0:
            rx, ry = trem(t, 1); ramp = 55 * (1 - still)
            rtx, rty = 730 + rx * ramp, VY - 25 + ry * ramp
            with P.layer(robot_a):
                robot_arm(P, 990, 560, rtx + 120, rty - 300, l1=170, l2=170, flip=True)
                instrument(P, rtx + 120, rty - 300, rtx, rty, 1)
                magnifier(P, 810, 1160, 105, 1, t, 380, L.RED if still < 0.5 else L.FG, k=1, filt=still,
                          label="robot")
                qbadge(P, 790, 540, q * (1 - ok))
                check(P, 790, 540, 48, ok)


def hook_scene(P, t, a):
    if a <= 0: return
    c = CUE
    ra = prog(t, c["robot"] - 0.4, c["robot"] + 0.3)
    duo(P, t, a, robot_a=ra, q=prog(t, c["temblar"] - 0.2, c["temblar"] + 0.3))


# =============================================================== escena 2: el temblor como onda
def problem_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        # onda de 1 s
        X0, X1, Y = 110, 970, 680
        P.rect(70, 520, 1010, 850, L.CARD, 0.55, radius=28)
        draw_u = prog(t, c["p0"] - 0.1, c["diez"] + 0.6, in_out_cubic)
        pts = []
        n = 250
        for j in range(int(n * draw_u) + 1):
            pts.append((X0 + (X1 - X0) * j / n, Y + D["tx"][(j + 40) % N] * 900))
        if len(pts) > 1: P.c.drawPath(path_poly(pts), paint(L.RED, 1, 5))
        # 10 vaivenes contados
        u = prog(t, c["diez"] - 0.2, c["diez"] + 1.0)
        if u > 0:
            peaks = []
            for j in range(1, n - 1):
                v = D["tx"][(j + 40) % N]
                if v > D["tx"][(j + 39) % N] and v >= D["tx"][(j + 41) % N] and v > 0.04 \
                        and (not peaks or j - peaks[-1] > 14):
                    peaks.append(j)
            for q, j in enumerate(peaks[:10]):
                v = clamp(u * 11 - q)
                x = X0 + (X1 - X0) * j / n
                P.text(str(q + 1), x, Y - 125, 30, L.FG, v, face=C.FONT_BOLD)
            P.line(X0, 815, X1, 815, L.GRAY, u, w=3)
            P.line(X0, 800, X0, 830, L.GRAY, u, w=3); P.line(X1, 800, X1, 830, L.GRAY, u, w=3)
            P.pill("1 segundo", 540, 815, 28, L.GRAY, u)
        # amplitud
        u = prog(t, c["decima"] - 0.2, c["decima"] + 0.5)
        if u > 0:
            amp = 0.1 * 900
            P.line(1030 - 40, Y - amp, 1030 - 40, Y + amp, L.FG, u, w=4)
            P.line(1030 - 56, Y - amp, 1030 - 24, Y - amp, L.FG, u, w=4)
            P.line(1030 - 56, Y + amp, 1030 - 24, Y + amp, L.FG, u, w=4)
            P.pill("≈ 0,1 mm", 880, 890, 30, L.FG, u)
        # vaso visto de frente (pocos mm) con la punta temblando adentro
        u = prog(t, c["vaso"] - 0.3, c["vaso"] + 0.5)
        if u > 0:
            cx, cy, R = 540, 1080, 170 * out_cubic(u)          # ≈ 3 mm de diámetro → 0,1 mm ≈ 11 px
            P.circle(cx, cy, R, L.RED, 0.14 * u)
            P.circle(cx, cy, R, L.RED, 0.8 * u, stroke=6)
            px_mm = 340 / 3.0
            trace(P, t, cx + 70, cy, px_mm, u, L.RED, span=0.6)
            dx, dy = trem(t)
            P.circle(cx + 70 + dx * px_mm, cy + dy * px_mm, 10, L.FG, u)
            P.text("pocos mm", cx - 300, cy + 12, 32, L.GRAY, u, face=C.FONT_BOLD)
            imp = pulse(t, c["importa"] - 0.1, 0.9)
            P.circle(cx, cy, R + 14, L.RED, 0.6 * imp, stroke=4, blur=6)


# =============================================================== escena 3: consola y brazos
def console_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        # intención lenta compartida
        i = int((t - c["k0"]) * FS * 0.6) % N
        ix_, iy_ = D["ix"][i], D["iy"][i]
        dx, dy = trem(t)
        # consola (izquierda)
        ca = prog(t, c["k0"] - 0.1, c["k0"] + 0.5)
        with P.layer(ca):
            P.rect(80, 820, 460, 1120, L.CARD, 1, radius=26)
            P.rect(80, 820, 460, 1120, L.GRAY, 0.8, stroke=4, radius=26)
            P.rect(140, 560, 400, 760, L.CARD, 1, radius=22)              # visor 3D
            P.rect(170, 600, 370, 690, L.BG, 1, radius=14)
            P.circle(230, 645, 24, L.FG, 0.6, stroke=4); P.circle(310, 645, 24, L.FG, 0.6, stroke=4)
            P.line(270, 760, 270, 820, L.GRAY, 1, w=12)
            hx, hy = 270 + ix_ * 6 + dx * 70, 900 + iy_ * 4 + dy * 70
            P.circle(hx, hy, 34, L.FG, 1, stroke=6)                   # control
            hand(P, hx + 40, hy - 10, 1, 0.5)
            P.pill("consola", 270, 1170, 30, L.GRAY, 1)
        # brazos del robot (derecha) sobre el paciente
        ra = prog(t, c["brazos"] - 0.4, c["brazos"] + 0.3)
        with P.layer(ra):
            P.rect(560, 1120, 1010, 1160, L.DIM, 1, radius=18)          # camilla
            P.rect(600, 1060, 980, 1120, L.CARD, 1, radius=30)          # paciente
            tx_, ty_ = 790 + ix_ * 6 + dx * 70, 1050 + iy_ * 4 + dy * 70
            robot_arm(P, 960, 600, tx_ + 90, ty_ - 230)
            instrument(P, tx_ + 90, ty_ - 230, tx_, ty_, 1)
            # señal entre consola y robot
            for k in range(6):
                ph = (t * 1.2 + k / 6) % 1
                P.circle(lerp(470, 620, ph), 900 - 40 * math.sin(math.pi * ph), 6, L.FG, 0.7 * math.sin(math.pi * ph))
        qa = prog(t, c["incluso"] - 0.2, c["incluso"] + 0.4)
        if qa > 0:
            magnifier(P, 820, 640, 120, qa, t, 260, L.RED, label="punta")
            qbadge(P, 930, 540, qa)


# =============================================================== escena 4: lento vs rápido → filtro
def wave_row(P, x0, x1, y, kind, a, t, amp=1.0, filt=0.0, w=5, rgb=None):
    """kind: 'mix' (intención + temblor), 'slow', 'fast'. La ventana se desplaza con el tiempo."""
    if a <= 0: return
    n = 220; off = int(t * FS * 0.35)
    pts = []
    for j in range(n + 1):
        i = (off + j * 3) % N
        s = (D["ix"][i] / 12) * 90 * amp
        f = D["tx"][i] * 380 * amp
        if kind == "slow": v = s
        elif kind == "fast": v = f
        else: v = s + f * (1 - filt)
        pts.append((x0 + (x1 - x0) * j / n, y + v))
    P.c.drawPath(path_poly(pts), paint(rgb or L.FG, a, w))


def filter_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        sp = prog(t, c["filtro"] - 0.5, c["filtro"] + 0.4, in_out_cubic)   # 0: tres filas, 1: tubería
        # fase A: separar
        if sp < 1:
            with P.layer(1 - sp):
                P.pill("tu mano", 180, 520, 28, L.GRAY, 1)
                wave_row(P, 110, 970, 650, "mix", prog(t, c["f0"] - 0.2, c["f0"] + 0.4), t, amp=0.8, rgb=L.FG)
                ua = prog(t, c["lento"] - 0.3, c["lento"] + 0.4)
                wave_row(P, 110, 970, 900, "slow", ua, t, amp=0.8, rgb=L.FG)
                P.pill("lo que quiere: lento", 260, 790, 28, L.FG, ua)
                ub = prog(t, c["rapido"] - 0.3, c["rapido"] + 0.4)
                wave_row(P, 110, 970, 1150, "fast", ub, t, rgb=L.RED)
                P.pill("temblor: rápido", 225, 1070, 28, L.RED, ub)
        # fase B: filtro
        if sp > 0:
            with P.layer(sp):
                Y = 860
                wave_row(P, 90, 400, Y, "mix", 1, t, amp=0.8, rgb=L.FG)
                P.rect(420, Y - 150, 660, Y + 150, L.CARD, 1, radius=30)
                P.rect(420, Y - 150, 660, Y + 150, L.FG, 0.9, stroke=5, radius=30)
                # icono de colador: líneas
                for k in range(5):
                    P.line(460, Y - 80 + k * 40, 620, Y - 80 + k * 40, L.GRAY, 0.6, w=3)
                P.text("filtro", 540, Y + 215, 36, L.FG, 1, face=C.FONT_BOLD)
                ub = prog(t, c["borra"] - 0.3, c["borra"] + 0.6)
                wave_row(P, 680, 990, Y, "mix", 1, t, amp=0.8, filt=0.4 + 0.6 * ub, rgb=L.FG)
                # partículas rojas: lo rápido que se borra
                for k in range(10):
                    ph = (t * 0.9 + k / 10) % 1
                    x = 420 + 30 * ph; y = Y - 130 + 26 * k + 10 * math.sin(t * 8 + k)
                    P.circle(x - 30, y, 5, L.RED, (0.4 + 0.6 * ub) * (1 - ph))
                P.pill("pasa lo lento", 835, Y - 170, 28, L.FG, prog(t, c["filtro"], c["filtro"] + 0.5))
                P.pill("se borra lo rápido", 540, Y + 290, 28, L.RED, ub)
                P.circle(540, Y, 190, L.RED, 0.5 * pulse(t, c["borra"] - 0.05, 1.0), stroke=4, blur=8)


# =============================================================== escena 5: escala 7:1
def scale_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        X0 = 150; U = 100                      # 1 cm = 100 px arriba
        mv = prog(t, c["siete"] - 0.2, c["uno"] + 0.4, in_out_cubic)
        # mano: 7 cm
        P.pill("tu mano", 540, 530, 28, L.GRAY, 1)
        for k in range(8):
            P.line(X0 + k * U, 760, X0 + k * U, 740 if k % 7 else 720, L.GRAY, 1, w=3)
        P.line(X0, 760, X0 + 7 * U, 760, L.GRAY, 1, w=3)
        dx, dy = trem(t)
        hxp = X0 + 7 * U * mv
        sh = prog(t, c["achica"] - 0.3, c["achica"] + 0.5)
        tr = sh * 40
        trace(P, t, hxp, 660, tr * 6, sh, L.RED, span=0.5)
        P.circle(hxp + dx * tr * 6, 660 + dy * tr * 6, 30, L.FG, 1, stroke=6)
        hand(P, hxp + dx * tr * 6 + 36, 650 + dy * tr * 6, 1, 0.42)
        P.text("7 cm", X0 + 7 * U * mv, 830, 44, L.FG, prog(t, c["siete"], c["siete"] + 0.4), face=C.FONT_BLACK)
        # pinza: 1 cm
        P.pill("pinza", 540, 935, 28, L.GRAY, 1)
        for k in range(8):
            P.line(X0 + k * U, 1150, X0 + k * U, 1130 if k % 7 else 1110, L.DIM, 1, w=3)
        P.line(X0, 1150, X0 + 7 * U, 1150, L.DIM, 1, w=3)
        pxp = X0 + U * mv
        trace(P, t, pxp, 1050, tr * 6 / 7, sh, L.RED, span=0.5)
        instrument(P, pxp + 110, 1050 - 120, pxp + dx * tr * 6 / 7, 1050 + dy * tr * 6 / 7, 1)
        P.text("1 cm", X0 + U * mv + 40, 1215, 44, L.RED, prog(t, c["uno"], c["uno"] + 0.4), face=C.FONT_BLACK)
        P.pill("7 : 1", 950, 880, 40, L.RED, prog(t, c["s0"] + 0.2, c["s0"] + 0.8))


# =============================================================== escena 6: estudio de 2004
def target(P, x, y, r, a):
    if a <= 0: return
    for k, rr in enumerate((1.0, 0.72, 0.44, 0.18)):
        P.circle(x, y, r * rr, L.RED if k == 3 else L.FG, a * (1 if k == 3 else 0.85), stroke=None if k == 3 else 5)


def study_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        u = prog(t, c["d0"] - 0.2, c["diminutos"] + 0.3)
        target(P, 540, 690, 140 * out_cubic(u), u)
        nd = prog(t, c["aguja"] - 0.3, c["aguja"] + 0.6, in_out_cubic)
        P.line(lerp(980, 700, nd), lerp(520, 640, nd), lerp(1060, 780, nd), lerp(486, 606, nd), L.GRAY, nd, w=6)
        P.pill("2004", 160, 545, 30, L.GRAY, u)
        # pinzas = filtro
        v = prog(t, c["solo"] - 0.3, c["comunes"] + 0.3)
        y = 960
        if v > 0:
            P.rect(80, y - 70, 470, y + 70, L.CARD, v, radius=24)
            P.text("pinzas comunes", 275, y + 12, 34, L.FG, v, face=C.FONT_BOLD)
            P.rect(610, y - 70, 1000, y + 70, L.CARD, v, radius=24)
            P.text("solo filtro", 805, y + 12, 34, L.FG, v, face=C.FONT_BOLD)
            P.text("=", 540, y + 26, 80, L.GRAY, prog(t, c["superó"] - 0.2, c["superó"] + 0.3), face=C.FONT_BLACK)
        w = prog(t, c["escala"] - 0.2, c["si"] + 0.3)
        y2 = 1170
        if w > 0:
            P.rect(250, y2 - 70, 830, y2 + 70, L.CARD, w, radius=24)
            P.rect(250, y2 - 70, 830, y2 + 70, L.RED, w * 0.9, stroke=4, radius=24)
            P.text("con escala", 470, y2 + 14, 40, L.FG, w, face=C.FONT_BLACK)
            check(P, 730, y2, 46, prog(t, c["si"] - 0.1, c["si"] + 0.4))


# =============================================================== escena 7: simulación y cierre
def sim_part(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        P.pill("simulación", 540, 545, 28, L.GRAY, 1)
        magnifier(P, 280, 830, 190, 1, t, 520, L.RED, k=0, label="mano")
        u = prog(t, c["cuarenta"] - 0.4, c["cuarenta"] + 0.5)
        # punta: filtro + escala 7:1 → amplitud ÷ ≈44
        k = RES["temblor_mano_um"] / RES["tras_filtro_y_escala_7_um"]
        magnifier(P, 800, 830, 190, 1, t, lerp(520, 520 / 7, u), L.RED, k=0,
                  filt=u, label="punta del robot")
        P.text("÷ 40", 540, 1130, 96, L.RED, u, face=C.FONT_BLACK)


def close_scene(P, t, a):
    if a <= 0: return
    c = CUE
    back = prog(t, c["porque"] - 0.3, c["porque"] + 0.15, in_out_cubic)
    sim_part(P, t, a * (1 - back))
    still = prog(t, c["vibra"] - 0.2, c["demas"] + 0.3)
    duo(P, t, a * back, robot_a=1, q=1, still=still, ok=prog(t, c["demas"] - 0.1, c["demas"] + 0.4))


# =============================================================== setup
def setup(tl, data, episode):
    global TL, EP, CHUNKS, CUE
    TL, EP = tl, episode
    c = {}
    c["temblando"] = T("hook", "temblando"); c["robot"] = T("hook", "robot"); c["temblar"] = T("hook", "temblar")
    c["p0"] = T("problema"); c["diez"] = T("problema", "diez"); c["decima"] = T("problema", "décima")
    c["vaso"] = T("problema", "vaso"); c["importa"] = T("problema", "importa")
    c["k0"] = T("consola"); c["consola"] = T("consola", "consola"); c["brazos"] = T("consola", "brazos")
    c["incluso"] = T("consola", "Incluso")
    c["f0"] = T("filtro"); c["lento"] = T("filtro", "lento"); c["rapido"] = T("filtro", "rápido")
    c["filtro"] = T("filtro", "filtro"); c["borra"] = T("filtro", "borra")
    c["s0"] = T("escala"); c["escala0"] = T("escala", "escala"); c["siete"] = T("escala", "siete", 1)
    c["uno"] = T("escala", "uno", 1); c["achica"] = T("escala", "achica")
    c["d0"] = T("dato"); c["aguja"] = T("dato", "aguja"); c["diminutos"] = T("dato", "diminutos")
    c["solo"] = T("dato", "Solo"); c["superó"] = T("dato", "superó"); c["comunes"] = T("dato", "comunes")
    c["escala"] = T("dato", "escala"); c["si"] = T("dato", "sí")
    c["c0"] = T("cierre"); c["cuarenta"] = T("cierre", "cuarenta"); c["porque"] = T("cierre", "Por", 0)
    c["vibra"] = T("cierre", "vibra"); c["demas"] = T("cierre", "demás")
    c["end"] = tl.duration
    CUE = c
    CHUNKS = tl.chunks(SUB.measure, max_words=4)


def scene_alpha(t):
    c = CUE
    return {
        "hook": window(t, -1, c["p0"] + 0.15, 0.01, FADE),
        "problem": window(t, c["p0"] - 0.15, c["k0"] + 0.15, FADE, FADE),
        "console": window(t, c["k0"] - 0.15, c["f0"] + 0.15, FADE, FADE),
        "filter": window(t, c["f0"] - 0.15, c["s0"] + 0.15, FADE, FADE),
        "scale": window(t, c["s0"] - 0.15, c["d0"] + 0.15, FADE, FADE),
        "study": window(t, c["d0"] - 0.15, c["c0"] + 0.15, FADE, FADE),
        "close": window(t, c["c0"] - 0.15, c["end"] + 1, FADE, 0.01),
    }


def compose(P, t):
    al = scene_alpha(t)
    hook_scene(P, t, al["hook"])
    problem_scene(P, t, al["problem"])
    console_scene(P, t, al["console"])
    filter_scene(P, t, al["filter"])
    scale_scene(P, t, al["scale"])
    study_scene(P, t, al["study"])
    close_scene(P, t, al["close"])


def draw_frame(P, t):
    c = CUE
    glow = 0.5 * pulse(t, c["borra"] - 0.1, 1.2) + 0.5 * pulse(t, c["si"] - 0.1, 1.2) \
        + 0.5 * pulse(t, c["demas"] - 0.1, 1.2)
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
    with P.transform(0, 230, 0.8, cx=540, cy=900):
        duo(P, 0.37, 1, robot_a=1, q=1)
    COVER = False
    lines = ["¿POR QUÉ NO", "TIEMBLA UN ROBOT", "CIRUJANO?"]
    s1 = min(96, min(96 * 940 / P.text_width(l, 96, C.FONT_BLACK) for l in lines))
    for k, l in enumerate(lines):
        P.text(l, 540, 450 + k * 110, s1, L.RED if k == 2 else L.FG, 1, face=C.FONT_BLACK)
    L.vignette(P, 0.4)
    header(P)


def sfx_cues(tl):
    c = CUE
    return [(c["temblando"], "pop_low", 0.3), (c["robot"], "whoosh", 0.25), (c["temblar"], "tick", 0.3),
            (c["p0"], "whoosh", 0.3), (c["diez"], "tick", 0.25), (c["decima"], "pop", 0.25),
            (c["importa"], "thump", 0.4),
            (c["k0"], "whoosh", 0.3), (c["brazos"], "pop", 0.25), (c["incluso"], "pop_low", 0.3),
            (c["f0"], "whoosh_down", 0.3), (c["lento"], "pop", 0.2), (c["rapido"], "pop", 0.2),
            (c["filtro"], "riser", 0.25), (c["borra"], "swell", 0.35),
            (c["s0"], "whoosh", 0.3), (c["siete"], "tick", 0.25), (c["uno"], "pop", 0.3), (c["achica"], "pop_low", 0.25),
            (c["d0"], "whoosh_down", 0.3), (c["superó"], "thump", 0.3), (c["si"], "ding", 0.4),
            (c["c0"], "whoosh", 0.3), (c["cuarenta"], "riser", 0.3), (c["demas"], "swell", 0.35)]


def music_kw(tl):
    c = CUE
    return {"arp_from": c["f0"], "pulse": (c["s0"], c["c0"]), "quiet": [(c["k0"] + 2.0, c["f0"])]}
