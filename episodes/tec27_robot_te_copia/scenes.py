"""Escenas — «¿Cómo te copia un robot en tiempo real?» (stheq.ia, motion graphics).

Hilo visual: una persona levanta el brazo y un humanoide a su lado lo levanta con ella → una cámara la mira; una IA
marca sus puntos (hombros, codos, rodillas) y los une en un esqueleto que se actualiza 25 veces por segundo → el
robot tiene otro cuerpo: brazos más cortos; si apunta al punto exacto de la mano, no llega → no copia posiciones,
copia ángulos: el codo dobla 90° y el del robot también → las piernas: si copia sin pensar, se cae → cerebro de
equilibrio entrenado en simulación: robots virtuales practican (40 h de movimiento) hasta no caerse → mientras
imita, aprende: 40 ejemplos y dobla un polerón solo → de vuelta a la persona y el robot; los brazos bajan y el
último cuadro empalma con el primero (loop).
"""
from __future__ import annotations
import math
import numpy as np
import skia
from PIL import Image
from reelforge import config as C
from reelforge import subtitles as SUB
from reelforge.draw import paint
from reelforge.ease import clamp, lerp, prog, window, pulse, out_cubic, out_back, in_out_cubic, smooth
from reelforge import marca as L

TL = None; EP = {}; CUE = {}; CHUNKS = []
_IMG = {}
FADE = 0.35
GY = 1215          # suelo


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


# =============================================================== figuras (vista de frente)
# Ángulos absolutos en grados: 0 = derecha, 90 = abajo, −90 = arriba, 180 = izquierda.
KEYS = ("lu", "lf", "ru", "rf", "lt", "ls", "rt", "rs")
REST = dict(lu=100, lf=95, ru=80, rf=85, lt=94, ls=91, rt=86, rs=89)
RAISE = dict(REST, ru=-62, rf=-72)                 # brazo derecho (de pantalla) arriba
BOTH = dict(REST, lu=-118, lf=-108, ru=-62, rf=-72)
REACH = dict(REST, ru=-38, rf=-38)                 # brazo estirado hacia un punto
ELB90 = dict(REST, ru=0, rf=-90)                   # codo a 90°
LEG = dict(REST, lu=150, lf=160, ru=30, rf=20, rt=38, rs=70)   # pierna de pantalla-derecha al costado
BAL = dict(LEG, lu=190, lf=200, ru=-5, rf=-10)                  # equilibrio: brazos compensan

HUMAN = dict(T=235, UA=128, FA=118, TH=160, SH=150, SW=66, HW=38, HEAD=46)
ROBOT = dict(T=225, UA=98, FA=88, TH=150, SH=140, SW=74, HW=44, HEAD=48)


def mix(a, b, u):
    return {k: lerp(a[k], b[k], u) for k in KEYS}


def _d(ang):
    r = math.radians(ang); return math.cos(r), math.sin(r)


def joints(pose, dims, x, gy, s=1.0, tilt=0.0):
    D = dims
    j = {"pel": (0.0, 0.0), "neck": (0.0, -D["T"])}
    j["head"] = (0.0, -D["T"] - D["HEAD"] - 10)
    j["shL"] = (-D["SW"], -D["T"] + 14); j["shR"] = (D["SW"], -D["T"] + 14)
    j["hipL"] = (-D["HW"], 0.0); j["hipR"] = (D["HW"], 0.0)
    def add(a, ang, l, name):
        dx, dy = _d(ang); j[name] = (j[a][0] + dx * l, j[a][1] + dy * l)
    add("shL", pose["lu"], D["UA"], "elL"); add("elL", pose["lf"], D["FA"], "haL")
    add("shR", pose["ru"], D["UA"], "elR"); add("elR", pose["rf"], D["FA"], "haR")
    add("hipL", pose["lt"], D["TH"], "knL"); add("knL", pose["ls"], D["SH"], "anL")
    add("hipR", pose["rt"], D["TH"], "knR"); add("knR", pose["rs"], D["SH"], "anR")
    foot = 16
    low = "anL" if j["anL"][1] >= j["anR"][1] else "anR"
    dy = -(j[low][1] + foot)
    j = {k: (x + px * s, gy + (py + dy) * s) for k, (px, py) in j.items()}
    if tilt:
        cx, cy = j[low][0], gy
        r = math.radians(tilt); co, si = math.cos(r), math.sin(r)
        j = {k: (cx + (px - cx) * co - (py - cy) * si, cy + (px - cx) * si + (py - cy) * co) for k, (px, py) in j.items()}
        over = max(py for px, py in j.values()) - (gy + 16 * s)
        if over > 0:
            j = {k: (px, py - over) for k, (px, py) in j.items()}
    j["_low"] = low
    return j


BONES = [("neck", "pel"), ("shL", "shR"), ("hipL", "hipR"), ("shL", "elL"), ("elL", "haL"), ("shR", "elR"),
         ("elR", "haR"), ("hipL", "knL"), ("knL", "anL"), ("hipR", "knR"), ("knR", "anR"), ("neck", "head")]
DOTS = ["head", "shL", "shR", "elL", "elR", "haL", "haR", "hipL", "hipR", "knL", "knR", "anL", "anR"]
GROUP = {"sh": ("shL", "shR"), "el": ("elL", "elR"), "kn": ("knL", "knR")}


def human(P, J, s=1.0, a=1.0, col=None):
    if a <= 0: return
    col = col or L.GRAY
    with P.layer(a):
        w = 30 * s
        for p, q in (("hipL", "knL"), ("knL", "anL"), ("hipR", "knR"), ("knR", "anR")):
            P.line(*J[p], *J[q], col, 1, w=w)
        for an, sg in (("anL", -1), ("anR", 1)):
            P.line(J[an][0], J[an][1] + 6 * s, J[an][0] + sg * 26 * s, J[an][1] + 10 * s, col, 1, w=16 * s)
        # torso
        p = skia.Path()
        p.moveTo(*J["shL"]); p.lineTo(*J["shR"]); p.lineTo(J["hipR"][0] + 6 * s, J["hipR"][1])
        p.lineTo(J["hipL"][0] - 6 * s, J["hipL"][1]); p.close()
        P.c.drawPath(p, paint(col, 1)); P.c.drawPath(p, paint(col, 1, 26 * s))
        for p0, p1 in (("shL", "elL"), ("elL", "haL"), ("shR", "elR"), ("elR", "haR")):
            P.line(*J[p0], *J[p1], col, 1, w=26 * s)
        for h in ("haL", "haR"):
            P.circle(*J[h], 17 * s, col, 1)
        P.line(*J["neck"], *J["head"], col, 1, w=24 * s)
        P.circle(*J["head"], HUMAN["HEAD"] * s, L.SKIN, 1)
        P.circle(J["head"][0], J["head"][1] - 18 * s, HUMAN["HEAD"] * 0.86 * s, L.BROWN, 1)
        P.circle(*J["head"], HUMAN["HEAD"] * 0.78 * s, L.SKIN, 1)


def robot(P, J, s=1.0, a=1.0, eye=0.0, chip=0.0):
    if a <= 0: return
    with P.layer(a):
        for p, q, w in (("hipL", "knL", 30), ("knL", "anL", 26), ("hipR", "knR", 30), ("knR", "anR", 26)):
            P.line(*J[p], *J[q], L.FG, 1, w=w * s)
        for an in ("anL", "anR"):
            x, y = J[an]
            P.rect(x - 26 * s, y, x + 26 * s, y + 16 * s, L.FG, 1, radius=6 * s)
        # torso: placa con ángulo
        p = skia.Path()
        p.moveTo(J["shL"][0] - 10 * s, J["shL"][1] - 8 * s); p.lineTo(J["shR"][0] + 10 * s, J["shR"][1] - 8 * s)
        p.lineTo(J["hipR"][0] + 4 * s, J["hipR"][1] + 6 * s); p.lineTo(J["hipL"][0] - 4 * s, J["hipL"][1] + 6 * s); p.close()
        P.c.drawPath(p, paint(L.FG, 1))
        mx = (J["neck"][0] + J["pel"][0]) / 2; my = (J["neck"][1] + J["pel"][1]) / 2
        P.circle(mx, my - 20 * s, 15 * s, L.BG, 1)
        P.circle(mx, my - 20 * s, 9 * s, L.RED, 0.9)
        if chip > 0:
            P.circle(mx, my - 20 * s, 34 * s, L.RED, 0.5 * chip, blur=14)
        for p0, p1 in (("shL", "elL"), ("elL", "haL"), ("shR", "elR"), ("elR", "haR")):
            P.line(*J[p0], *J[p1], L.FG, 1, w=22 * s)
        for k in ("shL", "shR", "elL", "elR", "knL", "knR"):
            P.circle(*J[k], 10 * s, L.DIM, 1)
        for h in ("haL", "haR"):
            P.circle(*J[h], 15 * s, L.FG, 1)
        P.line(*J["neck"], *J["head"], L.DIM, 1, w=20 * s)
        hx, hy = J["head"]; r = ROBOT["HEAD"] * s
        P.rect(hx - r, hy - r * 0.92, hx + r, hy + r * 0.92, L.FG, 1, radius=r * 0.45)
        P.rect(hx - r * 0.72, hy - r * 0.22, hx + r * 0.72, hy + r * 0.22, L.BG, 1, radius=r * 0.22)
        P.line(hx - r * 0.45, hy, hx + r * 0.45, hy, L.RED, 0.75 + 0.25 * eye, w=6 * s)
        if eye > 0:
            P.line(hx - r * 0.45, hy, hx + r * 0.45, hy, L.RED, 0.6 * eye, w=6 * s, glow=True)


def skeleton(P, J, a=1.0, s=1.0, frac=1.0, dots=1.0, hl=None, col=None):
    """Puntos clave (rojo) y huesos que los unen."""
    if a <= 0: return
    col = col or L.RED
    hl = hl or {}
    with P.layer(a):
        if frac > 0:
            for p, q in BONES:
                P.line(*J[p], *J[q], col, 0.9, w=7 * s, frac=frac)
        for k in DOTS:
            sc = 1.0
            for g, ks in GROUP.items():
                if k in ks: sc += 0.9 * hl.get(g, 0)
            r = 11 * s * sc * out_back(clamp(dots))
            if r <= 0: continue
            P.circle(*J[k], r * 2.0, col, 0.18 * clamp(dots), blur=6)
            P.circle(*J[k], r, col, 1)
            P.circle(*J[k], r * 0.42, L.WHITE, 1)


def angle_arc(P, J, j0, j, j1, r, a, label=None, rgb=None, size=40, lx=0, ly=0):
    if a <= 0: return
    rgb = rgb or L.RED
    x, y = J[j]
    a0 = math.degrees(math.atan2(J[j0][1] - y, J[j0][0] - x))
    a1 = math.degrees(math.atan2(J[j1][1] - y, J[j1][0] - x))
    sw = (a1 - a0 + 540) % 360 - 180
    P.c.drawArc(skia.Rect(x - r, y - r, x + r, y + r), a0, sw * clamp(a), False, paint(rgb, a, 7))
    if label:
        mid = math.radians(a0 + sw / 2)
        P.text(label, x + math.cos(mid) * (r + 48) + lx, y + math.sin(mid) * (r + 48) + 14 + ly, size, rgb, a,
               face=C.FONT_BLACK)


def ground(P, a=1.0, x0=70, x1=1010, y=GY):
    if a <= 0: return
    P.line(x0, y + 2, x1, y + 2, L.GRAY, a, w=3)


# =============================================================== poses en el tiempo
HX, RX = 300, 780


def hook_pose(t):
    """Brazo de la persona y del robot (el robot sigue con un pequeño retraso)."""
    c = CUE
    uh = prog(t, 0.25, 1.15, in_out_cubic)
    ur = prog(t, 0.45, 1.35, in_out_cubic)
    return mix(REST, RAISE, uh), mix(REST, RAISE, ur)


# =============================================================== 1 · gancho
def hook_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        ph, pr = hook_pose(t)
        ground(P, 1)
        human(P, joints(ph, HUMAN, HX, GY))
        robot(P, joints(pr, ROBOT, RX, GY), eye=pulse(t, 0.45, 0.9))
        # hilo entre los dos: algo pasa de uno a otro
        qa = prog(t, c["como0"] - 0.1, c["como0"] + 0.4)
        if qa > 0:
            pt = paint(L.RED, qa, 5); pt.setPathEffect(skia.DashPathEffect.Make([14, 12], -(t * 60) % 26))
            P.c.drawLine(HX + 130, 760, RX - 130, 760, pt)
        qbadge(P, 540, 700, qa, 44)


# =============================================================== 2 · puntos y esqueleto
PX = 600


def camera(P, x, y, a, rec=0.0):
    if a <= 0: return
    with P.layer(a):
        P.rect(x - 62, y - 40, x + 52, y + 40, L.FG, 1, radius=12)
        P.rect(x + 52, y - 22, x + 84, y + 22, L.FG, 1, radius=6)
        P.circle(x - 5, y, 26, L.BG, 1)
        P.circle(x - 5, y, 15, L.GRAY, 1)
        P.circle(x - 40, y - 24, 7, L.RED, 0.4 + 0.6 * rec)


def wave_pose(t, t0):
    """La persona mueve el brazo mientras la cámara la sigue."""
    u = 0.5 + 0.5 * math.sin((t - t0) * 2.2 - 1.5)
    return mix(dict(REST, ru=20, rf=-40), dict(REST, ru=-50, rf=-80), u)


def points_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        ground(P, 1, 300, 900)
        # pose cuantizada a 25 Hz en la parte final
        q = prog(t, c["n25"] - 0.2, c["n25"] + 0.3)
        tq = math.floor(t * 25) / 25 if q > 0 else t
        ph = wave_pose(tq, c["p0"]) if t > c["esq"] else mix(REST, wave_pose(t, c["p0"]), prog(t, c["p0"], c["p0"] + 1.0))
        J = joints(ph, HUMAN, PX, GY, 1.0)
        cam_a = prog(t, c["camara"] - 0.2, c["camara"] + 0.3)
        # cono de visión
        if cam_a > 0:
            cx, cy = 200, 600
            p = skia.Path(); p.moveTo(cx + 84, cy); p.lineTo(PX + 220, 470); p.lineTo(PX + 220, GY); p.close()
            P.c.drawPath(p, paint(L.FG, 0.06 * cam_a))
            P.line(cx + 84, cy, PX + 220, 470, L.DIM, cam_a, w=2); P.line(cx + 84, cy, PX + 220, GY, L.DIM, cam_a, w=2)
        body_a = 1 - 0.6 * prog(t, c["esq"] - 0.1, c["esq"] + 0.6)
        human(P, J, 1.0, body_a)
        camera(P, 200, 600, cam_a, rec=0.5 + 0.5 * math.sin(t * 6))
        hl = {"sh": pulse(t, c["hombros"] - 0.1, 0.7), "el": pulse(t, c["codos"] - 0.1, 0.7),
              "kn": pulse(t, c["rodillas"] - 0.1, 0.7)}
        skeleton(P, J, 1, 1.0, frac=prog(t, c["esq"] - 0.1, c["esq"] + 0.7),
                 dots=prog(t, c["puntos"] - 0.1, c["puntos"] + 0.4), hl=hl)
        # 25 por segundo: cuadros que pasan
        if q > 0:
            n = int(clamp((t - c["n25"] + 0.2) / 0.04, 0, 25))
            P.text("25", 210, 900, 110, L.RED, q, face=C.FONT_BLACK)
            P.text("por segundo", 210, 950, 32, L.FG, q, face=C.FONT_SEMI)
            for k in range(25):
                x = 112 + (k % 5) * 40; y = 1000 + (k // 5) * 36
                on = k < n
                P.rect(x, y, x + 30, y + 26, L.RED if on else L.DIM, q * (0.95 if on else 0.6), radius=5)


# =============================================================== 3 · otro cuerpo
SKX, RBX = 290, 720


def target_of(J):
    return J["haR"]


def body_scene(P, t, a, ang=0.0):
    """Esqueleto (izq.) y robot (der.). ang ∈ [0,1]: pasa de buscar la posición a copiar ángulos."""
    if a <= 0: return
    c = CUE
    with P.layer(a):
        ground(P, 1)
        # pose del esqueleto
        u_reach = prog(t, c["no"] - 0.4, c["no"] + 0.4, in_out_cubic)
        u90 = prog(t, c["codo"] - 0.1, c["noventa"] + 0.3, in_out_cubic)
        ph = mix(mix(REST, REACH, u_reach), ELB90, u90)
        JH = joints(ph, HUMAN, SKX, GY)
        skeleton(P, JH, 1, 1.0)
        # objetivo: el punto exacto de la mano, trasladado al robot
        tx = JH["haR"][0] - SKX + RBX; ty = JH["haR"][1] - JH["pel"][1]
        # robot: intenta alcanzar ese punto con su brazo más corto
        rr = prog(t, c["apunta"] - 0.2, c["apunta"] + 0.6, in_out_cubic)
        r90 = prog(t, c["suyo"] - 0.2, c["suyo"] + 0.6, in_out_cubic)
        pr = mix(mix(REST, REACH, rr), ELB90, r90)
        JR = joints(pr, ROBOT, RBX, GY)
        ty = JR["pel"][1] + ty
        ra = prog(t, c["b0"] - 0.1, c["b0"] + 0.4)
        robot(P, JR, 1, ra)
        # brazos: cotas de largo
        ca = window(t, c["brazos"] - 0.1, c["ang0"] + 0.1, 0.3, 0.3)
        if ca > 0:
            for J, col in ((JH, L.RED), (JR, L.FG)):
                P.line(J["shR"][0], J["shR"][1] - 46, J["haR"][0], J["haR"][1] - 46, col, ca * 0.9, w=4)
        # el punto objetivo y la distancia que falta
        ta = window(t, c["apunta"] - 0.1, c["dnd"] + 0.3, 0.3, 0.4)
        if ta > 0:
            P.circle(tx, ty, 26, L.RED, ta, stroke=5)
            P.circle(tx, ty, 6, L.RED, ta)
            ga = prog(t, c["llega"] - 0.1, c["llega"] + 0.3) * ta
            if ga > 0:
                hx, hy = JR["haR"]
                pt = paint(L.RED, ga, 5); pt.setPathEffect(skia.DashPathEffect.Make([10, 8], 0))
                P.c.drawLine(hx, hy, tx, ty, pt)
                xm, ym = (hx + tx) / 2, (hy + ty) / 2
                P.line(xm - 16, ym - 16 - 40, xm + 16, ym + 16 - 40, L.RED, ga, w=7)
                P.line(xm - 16, ym + 16 - 40, xm + 16, ym - 16 - 40, L.RED, ga, w=7)
        # ángulos
        aa = prog(t, c["angulos"] - 0.1, c["angulos"] + 0.5)
        if aa > 0:
            lab = "90°" if u90 > 0.95 else None
            angle_arc(P, JH, "shR", "elR", "haR", 44, aa, lab, lx=-30, ly=24)
            angle_arc(P, JH, "neck", "shR", "elR", 36, aa * 0.8)
        ra2 = prog(t, c["suyo"] + 0.3, c["suyo"] + 0.8)
        if ra2 > 0:
            angle_arc(P, JR, "shR", "elR", "haR", 40, ra2, "90°" if r90 > 0.95 else None, lx=-30, ly=24)
            angle_arc(P, JR, "neck", "shR", "elR", 32, ra2 * 0.8)
        # traduce: flecha de un cuerpo al otro
        fa = prog(t, c["traduce"] - 0.1, c["traduce"] + 0.5)
        if fa > 0:
            y = 1000
            P.arrow(SKX + 110, y, RBX - 110, y, L.RED, fa, w=6, head=24, frac=fa)


# =============================================================== 4 · las piernas
def legs_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        ground(P, 1)
        uh = prog(t, c["l0"] + 0.1, c["piernas"] + 0.6, in_out_cubic)
        JH = joints(mix(REST, LEG, uh), HUMAN, SKX, GY)
        skeleton(P, JH, 1, 1.0)
        ur = prog(t, c["copia_p"] - 0.1, c["copia_p"] + 0.5, in_out_cubic)
        fall = prog(t, c["cae"] - 0.25, c["cae"] + 0.35, lambda x: clamp(x) ** 2)
        JR = joints(mix(REST, LEG, ur), ROBOT, RBX - 60, GY, tilt=(6 * ur + 34 * fall))
        robot(P, JR, 1, 1.0)
        if fall > 0:
            fx = JR[JR["_low"]][0] + 120
            P.circle(fx, GY - 10, 60 * out_back(clamp(fall)), L.RED, 0.18 * fall, blur=18)
        # inclinación peligrosa
        wa = prog(t, c["copia_p"] + 0.4, c["copia_p"] + 0.8) * (1 - fall)
        if wa > 0:
            P.arrow(RBX - 20, 560, RBX + 70, 600, L.RED, wa, w=6, head=22)


# =============================================================== 5 · cerebro de equilibrio (simulación)
def mini(P, x, y, s, fallen, a, rgb=None):
    """Robot virtual pequeño dentro de su celda."""
    pose = LEG
    J = joints(pose, ROBOT, x, y, s, tilt=fallen * 70)
    robot(P, J, s, a)


def sim_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        # cerebro: el robot real con un chip que se enciende (arranque de la escena)
        ba = window(t, c["c0"] - 0.2, c["simul"] + 0.2, 0.3, 0.35)
        if ba > 0:
            JR = joints(REST, ROBOT, 540, GY)
            ground(P, ba, 300, 780)
            robot(P, JR, 1, ba, chip=prog(t, c["cerebro"] - 0.1, c["cerebro"] + 0.3), eye=1)
            r = 110 * prog(t, c["cerebro"] - 0.1, c["cerebro"] + 0.5)
            mx = 540; my = (JR["neck"][1] + JR["pel"][1]) / 2 - 20
            P.circle(mx, my, r, L.RED, 0.6 * ba * (1 - prog(t, c["cerebro"] + 0.4, c["equilibrio"] + 0.6)), stroke=4)
        # simulación: 3 × 3 celdas
        sa = prog(t, c["simul"] - 0.1, c["simul"] + 0.5)
        if sa > 0:
            learn = prog(t, c["robots"], c["caerse"], lambda x: clamp(x))
            cw, ch = 270, 215; x0, y0 = 135, 500
            for i in range(9):
                cx = x0 + (i % 3) * (cw + 10); cy = y0 + (i // 3) * (ch + 10)
                ia = sa * prog(t, c["simul"] - 0.1 + 0.05 * i, c["simul"] + 0.4 + 0.05 * i)
                P.rect(cx, cy, cx + cw, cy + ch, L.CARD, ia * 0.8, radius=14)
                P.rect(cx, cy, cx + cw, cy + ch, L.LINE, ia, stroke=2, radius=14)
                P.line(cx + 20, cy + ch - 22, cx + cw - 20, cy + ch - 22, L.DIM, ia, w=2)
                # intentos: al principio caen casi todos; al final, ninguno
                per = 1.6 + 0.23 * i
                ph = ((t + 0.37 * i) % per) / per
                thr = 0.15 + 0.85 * learn
                falls = ((i * 7 + int((t + 0.37 * i) / per) * 3) % 10) / 10.0 > thr
                fallen = prog(ph, 0.35, 0.8, lambda x: clamp(x) ** 2) if falls else 0.0
                fallen *= (1 - prog(t, c["caerse"] - 0.4, c["caerse"]))
                with P.clip_rect(cx, cy, cx + cw, cy + ch):
                    mini(P, cx + cw / 2 - 10, cy + ch - 22, 0.27, fallen, ia)
                if fallen > 0.6:
                    P.rect(cx, cy, cx + cw, cy + ch, L.RED, ia * 0.8, stroke=4, radius=14)
            # horas de movimiento humano
            ha = prog(t, c["n40"] - 0.15, c["n40"] + 0.3)
            if ha > 0:
                h = int(round(40 * prog(t, c["n40"] - 0.1, c["humanos"] + 0.2, lambda x: clamp(x))))
                P.rect(300, 1200, 780, 1290, L.BG, 0.85 * ha, radius=45)
                P.text(f"{h} h", 450, 1268, 64, L.RED, ha, face=C.FONT_BLACK)
                P.text("de movimiento", 640, 1258, 30, L.FG, ha, face=C.FONT_SEMI)


def balance_scene(P, t, a):
    """Cierre de la escena del cerebro: el robot real hace la pose sin caerse."""
    if a <= 0: return
    c = CUE
    with P.layer(a):
        ground(P, 1, 300, 780)
        u = prog(t, c["caerse"] - 0.1, c["caerse"] + 0.6, in_out_cubic)
        sway = 2.5 * math.sin(t * 3.0) * (1 - u * 0.6)
        JR = joints(mix(REST, BAL, u), ROBOT, 540, GY, tilt=sway)
        robot(P, JR, 1, 1, chip=0.8, eye=0.6)
        P.circle(JR[JR["_low"]][0], GY + 2, 70, L.RED, 0.2 * u, blur=14)


# =============================================================== 6 · para qué sirve
def sweater(P, x, y, fold, a):
    """Polerón visto desde arriba; fold ∈ [0,1]: mangas adentro y luego doblado a la mitad."""
    if a <= 0: return
    with P.layer(a):
        f1 = prog(fold, 0.0, 0.5, in_out_cubic); f2 = prog(fold, 0.5, 1.0, in_out_cubic)
        w, h = 200, 230
        top = y - h / 2 + f2 * h / 2
        P.rect(x - w / 2, top, x + w / 2, y + h / 2, L.DIM, 1, radius=16)
        P.rect(x - w / 2, top, x + w / 2, y + h / 2, L.FG, 1, stroke=5, radius=16)
        P.rect(x - 34, top - 8, x + 34, top + 18, L.BG, 1 - f2, radius=12)
        for sg in (-1, 1):
            # manga: de estirada hacia afuera a doblada sobre el cuerpo
            sx = x + sg * (w / 2 - 6); sy = top + 30
            ex = lerp(x + sg * (w / 2 + 120), x - sg * 40, f1); ey = lerp(top + 150, top + 95, f1)
            P.line(sx, sy, ex, ey, L.FG, 1, w=58)
            P.line(sx, sy, ex, ey, L.DIM, 1, w=48)
        P.line(x - w / 2 + 10, y + h / 2 - 22, x + w / 2 - 10, y + h / 2 - 22, L.DIM, 1, w=6)


def learn_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        ground(P, 1)
        # la persona sale de escena cuando el robot lo hace solo
        out = prog(t, c["dobla"] - 0.4, c["dobla"] + 0.3)
        back = prog(t, c["nosotros"] - 0.6, c["nosotros"] + 0.2)
        ha = (1 - out) + back * out
        mv = 0.5 + 0.5 * math.sin((t - c["s0"]) * 2.4)
        ph = mix(dict(REST, lu=60, lf=10, ru=120, rf=170), dict(REST, lu=40, lf=-10, ru=140, rf=190), mv)
        JH = joints(ph, HUMAN, 230, GY, 0.85)
        human(P, JH, 0.85, ha)
        # robot frente a una mesa
        fold = prog(t, c["dobla"], c["dobla"] + 2.6, lambda x: clamp(x))
        if t < c["dobla"]:
            pr = ph
        else:
            mv2 = 0.5 + 0.5 * math.sin((t - c["dobla"]) * 3.0)
            pr = mix(dict(REST, lu=60, lf=10, ru=120, rf=170), dict(REST, lu=40, lf=-10, ru=140, rf=190), mv2)
        JR = joints(pr, ROBOT, 720, GY, 0.85)
        robot(P, JR, 0.85, 1, eye=0.5)
        # mesa
        P.rect(560, 1010, 900, 1030, L.DIM, 1, radius=6)
        P.line(590, 1030, 590, GY, L.DIM, 1, w=8); P.line(870, 1030, 870, GY, L.DIM, 1, w=8)
        with P.transform(0, 0, 0.5, cx=720, cy=960):
            sweater(P, 720, 960, fold, 1)
        # grabando ejemplos: 40 puntos
        ra = window(t, c["s0"] + 0.2, c["dobla"] + 0.8, 0.3, 0.4)
        if ra > 0:
            P.circle(110, 560, 12, L.RED, ra * (0.5 + 0.5 * (math.sin(t * 7) > 0)))
            P.text("REC", 132, 572, 30, L.FG, ra, face=C.FONT_BOLD, align="left")
            n = int(round(40 * prog(t, c["cuarenta"] - 0.4, c["cuarenta"] + 0.5, lambda x: clamp(x))))
            for k in range(40):
                x = 290 + (k % 20) * 30; y = 552 + (k // 20) * 30
                on = k < n
                P.circle(x, y, 10, L.RED if on else L.DIM, ra * (1 if on else 0.6))
            if n > 0:
                P.text(f"{n}", 920, 588, 64, L.RED, ra, face=C.FONT_BLACK)


# =============================================================== 7 · cierre (vuelve al gancho)
def close_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        down = prog(t, c["end"] - 1.0, c["end"] - 0.15, in_out_cubic)
        up = prog(t, c["k0"] - 0.2, c["k0"] + 0.6, in_out_cubic)
        pose = mix(mix(REST, RAISE, up), REST, down)
        ground(P, 1)
        JH = joints(pose, HUMAN, HX, GY); JR = joints(pose, ROBOT, RX, GY)
        human(P, JH)
        robot(P, JR, chip=pulse(t, c["cerebro2"] - 0.1, 1.4), eye=pulse(t, c["pie"] - 0.2, 1.0))
        da = window(t, c["ve"] - 0.1, c["end"] - 0.5, 0.3, 0.4)
        skeleton(P, JH, da, 1.0, frac=da, dots=da)
        aa = window(t, c["traduce2"] - 0.1, c["end"] - 0.5, 0.3, 0.4)
        angle_arc(P, JH, "shR", "elR", "haR", 40, aa)
        angle_arc(P, JR, "shR", "elR", "haR", 36, aa)
        if aa > 0:
            pt = paint(L.RED, aa, 5); pt.setPathEffect(skia.DashPathEffect.Make([14, 12], -(t * 60) % 26))
            P.c.drawLine(HX + 130, 760, RX - 130, 760, pt)
        P.circle(RX, GY + 2, 80, L.RED, 0.22 * window(t, c["pie"] - 0.3, c["end"] - 0.3, 0.3, 0.4), blur=16)


# =============================================================== setup
def setup(tl, data, episode):
    global TL, EP, CHUNKS, CUE
    TL, EP = tl, episode
    c = {}
    c["como0"] = T("hook", "Cómo")
    c["p0"] = T("puntos"); c["camara"] = T("puntos", "cámara"); c["puntos"] = T("puntos", "puntos")
    c["hombros"] = T("puntos", "hombros"); c["codos"] = T("puntos", "codos"); c["rodillas"] = T("puntos", "rodillas")
    c["esq"] = T("puntos", "esqueleto"); c["n25"] = T("puntos", "25")
    c["b0"] = T("problema"); c["no"] = T("problema", "no"); c["brazos"] = T("problema", "brazos")
    c["apunta"] = T("problema", "apunta"); c["llega"] = T("problema", "llega")
    c["ang0"] = T("angulos"); c["dnd"] = T("angulos", "dónde"); c["angulos"] = T("angulos", "ángulos")
    c["codo"] = T("angulos", "codo"); c["noventa"] = T("angulos", "noventa"); c["suyo"] = T("angulos", "suyo")
    c["traduce"] = T("angulos", "traduce")
    c["l0"] = T("piernas"); c["piernas"] = T("piernas", "piernas"); c["copia_p"] = T("piernas", "copia")
    c["cae"] = T("piernas", "cae")
    c["c0"] = T("cerebro"); c["cerebro"] = T("cerebro", "cerebro"); c["equilibrio"] = T("cerebro", "equilibrio")
    c["simul"] = T("cerebro", "simulación"); c["robots"] = T("cerebro", "Robots"); c["n40"] = T("cerebro", "40")
    c["humanos"] = T("cerebro", "humanos"); c["caerse"] = T("cerebro", "caerse")
    c["s0"] = T("sirve"); c["aprende"] = T("sirve", "aprende"); c["cuarenta"] = T("sirve", "cuarenta")
    c["dobla"] = T("sirve", "dobló"); c["inv"] = T("sirve", "investigación"); c["nosotros"] = T("sirve", "nosotros")
    c["k0"] = T("cierre"); c["ve"] = T("cierre", "Ve"); c["traduce2"] = T("cierre", "traduce")
    c["cerebro2"] = T("cierre", "cerebro"); c["pie"] = T("cierre", "pie")
    c["end"] = tl.duration
    CUE = c
    CHUNKS = tl.chunks(SUB.measure, max_words=4)


def scene_alpha(t):
    c = CUE
    return {
        "hook": window(t, -1, c["p0"] + 0.15, 0.01, FADE),
        "points": window(t, c["p0"] - 0.15, c["b0"] + 0.15, FADE, FADE),
        "body": window(t, c["b0"] - 0.15, c["l0"] + 0.15, FADE, FADE),
        "legs": window(t, c["l0"] - 0.15, c["c0"] + 0.15, FADE, FADE),
        "sim": window(t, c["c0"] - 0.15, c["caerse"] + 0.1, FADE, FADE),
        "bal": window(t, c["caerse"] - 0.25, c["s0"] + 0.15, FADE, FADE),
        "learn": window(t, c["s0"] - 0.15, c["k0"] + 0.15, FADE, FADE),
        "close": window(t, c["k0"] - 0.15, c["end"] + 1, FADE, 0.01),
    }


def compose(P, t):
    al = scene_alpha(t)
    hook_scene(P, t, al["hook"])
    points_scene(P, t, al["points"])
    body_scene(P, t, al["body"])
    legs_scene(P, t, al["legs"])
    sim_scene(P, t, al["sim"])
    balance_scene(P, t, al["bal"])
    learn_scene(P, t, al["learn"])
    close_scene(P, t, al["close"])


def draw_frame(P, t):
    c = CUE
    glow = 0.5 * pulse(t, c["angulos"] - 0.1, 1.2) + 0.5 * pulse(t, c["caerse"] - 0.1, 1.4) \
        + 0.4 * pulse(t, c["pie"] - 0.1, 1.2)
    L.background(P, t, glow=glow)
    compose(P, t)
    L.vignette(P, 0.5)
    header(P)
    L.sub_band(P)
    SUB.draw(P, CHUNKS, t, **L.SUB_COLORS)


def draw_cover(P, t=0.0):
    L.background(P, 1.0, glow=0.6)
    with P.transform(0, 290, 0.8, cx=540, cy=960):
        ground(P, 1)
        JH = joints(RAISE, HUMAN, HX, GY); JR = joints(RAISE, ROBOT, RX, GY)
        human(P, JH); robot(P, JR, eye=1)
        skeleton(P, JH, 1, 1.0)
        pt = paint(L.RED, 1, 5); pt.setPathEffect(skia.DashPathEffect.Make([14, 12], 0))
        P.c.drawLine(HX + 130, 760, RX - 130, 760, pt)
    lines = ["¿CÓMO TE COPIA", "UN ROBOT", "EN TIEMPO REAL?"]
    s1 = min(104, min(104 * 900 / P.text_width(l, 104, C.FONT_BLACK) for l in lines))
    for k, l in enumerate(lines):
        P.text(l, 540, 500 + k * 112, s1, L.RED if k == 1 else L.FG, 1, face=C.FONT_BLACK)
    L.vignette(P, 0.4)
    header(P)


def sfx_cues(tl):
    c = CUE
    return [(0.3, "whoosh", 0.2), (c["como0"], "pop", 0.25),
            (c["p0"], "whoosh", 0.25), (c["camara"], "tick", 0.3), (c["puntos"], "pop", 0.3),
            (c["esq"], "ding", 0.25), (c["n25"], "tick", 0.25),
            (c["b0"], "whoosh_down", 0.25), (c["llega"], "pop", 0.3),
            (c["angulos"], "ding", 0.35), (c["traduce"], "whoosh", 0.2),
            (c["l0"], "whoosh_down", 0.25), (c["cae"] + 0.2, "thump", 0.45),
            (c["c0"], "whoosh", 0.25), (c["simul"], "tick", 0.25), (c["n40"], "riser", 0.2),
            (c["caerse"], "ding", 0.4),
            (c["s0"], "whoosh_down", 0.25), (c["cuarenta"], "tick", 0.25), (c["dobla"], "pop", 0.3),
            (c["k0"], "whoosh_down", 0.3), (c["pie"], "swell", 0.35)]


def music_kw(tl):
    c = CUE
    return {"arp_from": c["ang0"], "pulse": (c["c0"], c["caerse"]), "quiet": [(c["l0"] + 0.8, c["cae"] + 0.4)]}
