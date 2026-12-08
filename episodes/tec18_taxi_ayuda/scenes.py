"""Escenas — «Cuando un taxi sin chofer se confunde, ¿quién lo ayuda?» (stheq.ia, motion graphics).

Hilo visual: una calle vista desde arriba, siempre en el mismo lugar del cuadro. Cuadro 0: el taxi sin nadie al
volante, detenido frente a unos conos, con las intermitentes y un «?» → el auto maneja solo con sus sensores
(abanico de visión, cajas alrededor de lo que detecta) → aparece un camión detenido: dos opciones («¿pasa?»,
«¿espera?») y se detiene → pide ayuda (ondas y «?» que suben) → la calle se encoge dentro del monitor de una central
con una persona → volante tachado; la persona marca la pista cerrada y dibuja un camino → vuelve a la calle: el auto
revisa el camino con sus sensores y decide (sí / no) → dato: 70 personas para más de 3.000 autos → no todas igual
(Waymo aconseja; Tesla puede manejar a distancia como último recurso) → cierre: el auto sigue el camino sugerido.
"""
from __future__ import annotations
import math
import numpy as np
import skia
from PIL import Image
from reelforge import config as C
from reelforge import subtitles as SUB
from reelforge.draw import paint, vband
from reelforge.ease import clamp, lerp, prog, window, pulse, out_cubic, out_back, in_out_cubic, smooth
from reelforge import marca as L

COVER = False
TL = None; EP = {}; CUE = {}; CHUNKS = []
_IMG = {}
FADE = 0.35

# calle (coordenadas del mundo = pantalla cuando no hay zoom)
RX0, RX1, RMID = 290, 790, 540
LANE_L, LANE_R = 415, 665
CAR_Y = 1120              # centro del auto detenido
TRUCK_Y = 640             # centro del camión detenido
CONES = [(705, 832), (628, 822)]
SCR = (150, 520, 930, 1010)   # pantalla del monitor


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


# =============================================================== camino sugerido
def _bez(p0, p1, p2, p3, n=40):
    s = np.linspace(0, 1, n)[:, None]
    return ((1 - s) ** 3) * p0 + 3 * ((1 - s) ** 2) * s * p1 + 3 * (1 - s) * s ** 2 * p2 + s ** 3 * p3


def _build_path():
    A = np.array
    pts = [np.linspace(A([LANE_R, CAR_Y]), A([LANE_R, 990]), 10),
           _bez(A([LANE_R, 990]), A([LANE_R, 880]), A([LANE_L, 900]), A([LANE_L, 780])),
           np.linspace(A([LANE_L, 780]), A([LANE_L, 560]), 20),
           _bez(A([LANE_L, 560]), A([LANE_L, 450]), A([LANE_R, 470]), A([LANE_R, 360])),
           np.linspace(A([LANE_R, 360]), A([LANE_R, 100]), 20)]
    pts = np.concatenate(pts)
    seg = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]
    return pts, seg


PATH, PLEN = _build_path()
PATH_END = 0.80   # fracción visible del camino (hasta pasar el camión)


def path_at(u):
    """Punto y rumbo (grados, 0 = hacia arriba) a la fracción u del largo total."""
    L_ = u * PLEN[-1]
    i = int(np.clip(np.searchsorted(PLEN, L_) - 1, 0, len(PLEN) - 2))
    f = (L_ - PLEN[i]) / max(PLEN[i + 1] - PLEN[i], 1e-6)
    p = PATH[i] + f * (PATH[i + 1] - PATH[i])
    d = PATH[min(i + 2, len(PATH) - 1)] - PATH[max(i - 1, 0)]
    return p[0], p[1], math.degrees(math.atan2(d[0], -d[1]))


def draw_path(P, frac, a, solid=0.0, t=0.0, u0=0.0):
    if a <= 0 or frac <= 0: return
    L_ = PATH_END * PLEN[-1] * frac
    n = int(np.searchsorted(PLEN, L_))
    i0 = int(np.searchsorted(PLEN, u0 * PLEN[-1]))
    if n - i0 < 2: return
    p = skia.Path(); p.moveTo(*PATH[i0])
    for q in PATH[i0 + 1:n]: p.lineTo(*q)
    pa = paint(L.RED, 0.25 * a, 26); P.c.drawPath(p, pa)
    pd = paint(L.FG, a * (0.85 + 0.15 * solid), 7)
    if solid < 1:
        pd.setPathEffect(skia.DashPathEffect.Make([22, 16], -t * 30))
    P.c.drawPath(p, pd)
    end = PATH[n - 1]; prev = PATH[max(n - 4, 0)]
    if frac >= 0.999:
        P.arrow(prev[0], prev[1], end[0], end[1], L.FG, a, w=7, head=30)


# =============================================================== objetos
def road(P, d=0.0, a=1.0, top=340):
    if a <= 0: return
    with P.layer(a):
        P.rect(RX0, top, RX1, 1340, L.CARD, 1)
        P.line(RX0, top, RX0, 1340, L.GRAY, 0.8, w=5)
        P.line(RX1, top, RX1, 1340, L.GRAY, 0.8, w=5)
        off = d % 90
        y = top - 90 + off
        while y < 1340:
            P.line(RMID, max(y, top), RMID, min(y + 50, 1340), L.FG, 0.55, w=6, cap="butt")
            y += 90


def car(P, x, y, s=1.0, a=1.0, rot=0.0, hazard=0.0, ring=0.0, t=0.0):
    """Taxi autónomo visto desde arriba: techo de vidrio con asientos vacíos y volante; sensor en el techo."""
    if a <= 0: return
    with P.layer(a), P.transform(x, y, s, rot=rot, cx=0, cy=0):
        P.rect(-62, -130, 78, 160, L.BG, 0.8, radius=40, blur=18)
        for sx in (-1, 1):
            for sy in (-1, 1):
                P.rect(sx * 72 - 7, sy * 92 - 22, sx * 72 + 7, sy * 92 + 22, L.DIM, 1, radius=5)
        P.rect(-70, -145, 70, 145, L.FG, 1, radius=42)
        P.rect(-84, -66, -68, -48, L.FG, 1, radius=5); P.rect(68, -66, 84, -48, L.FG, 1, radius=5)
        P.rect(-56, -82, 56, 100, L.BG, 1, radius=26)
        P.rect(-56, -82, 56, 100, L.GRAY, 0.8, stroke=3, radius=26)
        # asientos vacíos
        for sx in (-1, 1):
            P.rect(sx * 28 - 20, -36, sx * 28 + 20, 6, L.DIM, 1, radius=10)
            P.rect(sx * 28 - 20, 0, sx * 28 + 20, 12, L.LINE, 1, radius=5)
        P.rect(-46, 46, 46, 84, L.DIM, 1, radius=12)
        P.circle(-28, -56, 15, L.GRAY, 1, stroke=4)
        P.line(-43, -56, -13, -56, L.GRAY, 1, w=3)
        # sensor del techo (domo)
        P.circle(0, -104, 22, L.CARD, 1); P.circle(0, -104, 22, L.BG, 1, stroke=4)
        P.circle(0, -104, 9, L.FG, 0.9)
        # luces
        P.rect(-58, -146, -28, -136, L.WHITE, 0.9, radius=4); P.rect(28, -146, 58, -136, L.WHITE, 0.9, radius=4)
        hz = hazard * (0.5 + 0.5 * math.copysign(1, math.sin(t * 2 * math.pi * 1.4)))
        for (lx, ly) in ((-60, -140), (60, -140), (-60, 140), (60, 140)):
            P.rect(lx - 12, ly - 6, lx + 12, ly + 6, L.RED, 0.75 if ly > 0 else 0, radius=4)
            if hz > 0:
                P.circle(lx, ly, 26, L.RED, 0.55 * hz, blur=12)
                P.circle(lx, ly, 10, L.RED, hz)
        if ring > 0:
            P.circle(-28, -40, 46 + 6 * (1 - ring), L.RED, ring, stroke=6)


def sensors(P, x, y, a, t, rot=0.0):
    """Abanico de visión y barrido del sensor del techo."""
    if a <= 0: return
    with P.layer(a), P.transform(x, y, 1.0, rot=rot, cx=0, cy=0):
        cy = -104
        sh = skia.GradientShader.MakeRadial((0, cy), 520, [skia.Color4f(*L.FG, 0.16), skia.Color4f(*L.FG, 0.0)])
        p = skia.Path(); p.moveTo(0, cy)
        p.arcTo(skia.Rect(-520, cy - 520, 520, cy + 520), -90 - 32, 64, False); p.close()
        P.c.drawPath(p, skia.Paint(Shader=sh, AntiAlias=True))
        ang = (t * 160) % 360
        r = 330
        P.c.drawCircle(0, cy, r, paint(L.FG, 0.10, 2))
        xa, ya = r * math.sin(math.radians(ang)), cy - r * math.cos(math.radians(ang))
        P.line(0, cy, xa, ya, L.FG, 0.35, w=3)


def brackets(P, x0, y0, x1, y1, rgb, a, ln=22, w=4):
    if a <= 0: return
    for (cx, cy, sx, sy) in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
        P.line(cx, cy, cx + sx * ln, cy, rgb, a, w=w); P.line(cx, cy, cx, cy + sy * ln, rgb, a, w=w)


def truck(P, x, y, a=1.0):
    if a <= 0: return
    with P.layer(a):
        P.rect(x - 70, y - 140, x + 90, y + 170, L.BG, 0.8, radius=16, blur=18)
        P.rect(x - 78, y - 100, x + 78, y + 150, L.GRAY, 1, radius=10)          # carga
        for k in range(1, 5):
            P.line(x - 78, y - 100 + k * 50, x + 78, y - 100 + k * 50, L.DIM, 0.8, w=3)
        P.rect(x - 70, y - 150, x + 70, y - 104, L.FG, 1, radius=14)            # cabina
        P.rect(x - 56, y - 140, x + 56, y - 120, L.DIM, 1, radius=6)
        for sx in (-1, 1):
            P.rect(x + sx * 70 - 12 * (sx < 0), y + 140, x + sx * 70 + 12 * (sx > 0), y + 152, L.RED, 0.8, radius=3)


def cone(P, x, y, a=1.0, s=1.0):
    if a <= 0: return
    P.circle(x, y, 26 * s, L.RED, a)
    P.circle(x, y, 17 * s, L.FG, a)
    P.circle(x, y, 9 * s, L.RED, a)


def pedestrian(P, x, y, a=1.0):
    if a <= 0: return
    P.rect(x - 30, y - 12, x + 30, y + 14, L.GRAY, a, radius=13)
    P.circle(x, y, 16, L.FG, a)


def other_car(P, x, y, a=1.0):
    if a <= 0: return
    with P.layer(a):
        P.rect(x - 64, y - 130, x + 64, y + 130, L.DIM, 1, radius=38)
        P.rect(x - 50, y - 70, x + 50, y + 80, L.LINE, 1, radius=22)


def person(P, x, y, s=1.0, a=1.0, back=True):
    """Persona de espaldas (cabeza + hombros) o de frente, esquemática."""
    if a <= 0: return
    with P.layer(a), P.transform(x, y, s, cx=0, cy=0):
        P.rect(-110, 40, 110, 200, L.GRAY if back else L.FG, 1, radius=80)
        P.circle(0, -10, 58, L.BROWN if back else L.FG, 1)
        if back:
            P.circle(0, -10, 58, L.BG, 0.35, stroke=4)
            # audífonos
            P.c.drawArc(skia.Rect(-66, -78, 66, 54), 180, 180, False, paint(L.DIM, 1, 9))
            P.rect(-74, -22, -56, 16, L.DIM, 1, radius=6); P.rect(56, -22, 74, 16, L.DIM, 1, radius=6)


def wheel(P, x, y, r=60, a=1.0, rgb=None, crossed=0.0):
    if a <= 0: return
    rgb = rgb or L.FG
    with P.layer(a):
        P.circle(x, y, r, rgb, 1, stroke=r * 0.18)
        P.circle(x, y, r * 0.22, rgb, 1)
        for ang in (90, 210, 330):
            P.line(x, y, x + r * math.cos(math.radians(ang)), y + r * math.sin(math.radians(ang)), rgb, 1, w=r * 0.14)
        if crossed > 0:
            P.line(x - r * 1.2, y - r * 1.2, x + r * 1.2, y + r * 1.2, L.RED, crossed, w=r * 0.18, frac=crossed)


def bubble(P, x, y, s=1.0, a=1.0, txt="?", rgb=None):
    if a <= 0: return
    rgb = rgb or L.RED
    with P.layer(a), P.transform(x, y, s, cx=0, cy=0):
        P.rect(-46, -46, 46, 40, L.BG, 0.9, radius=22)
        P.rect(-46, -46, 46, 40, rgb, 1, stroke=5, radius=22)
        p = skia.Path(); p.moveTo(-14, 38); p.lineTo(-26, 64); p.lineTo(6, 40); p.close()
        P.c.drawPath(p, paint(rgb, 1))
        P.text(txt, 0, 18, 58, rgb, 1, face=C.FONT_BLACK)


def pen(P, x, y, a=1.0):
    if a <= 0: return
    P.circle(x, y, 16, L.RED, a); P.circle(x, y, 30, L.RED, 0.4 * a, stroke=3)


# =============================================================== estado de la calle
def drive(t):
    """(recorrido total, distancia que le falta para quedar detenido frente al camión)."""
    c = CUE
    ta, tb, tc = c["s0"] - 0.4, c["raro"] - 0.3, c["detenerse"]
    R0 = 600.0
    Tt = max(tc - tb, 0.5)
    V = 3 * R0 / Tt
    if t < ta: return 0.0, R0 + 1e4
    if t < tb: return V * (t - ta), R0 + V * (tb - t)
    r = R0 * (1 - prog(t, tb, tc, out_cubic))
    return V * (tb - ta) + (R0 - r), r


def world(P, t, d, rem, truck_a=1.0, sens=0.0, hazard=0.0, ring=0.0, ped=0.0, oth=None, opts=(0, 0),
          closed=0.0, pathf=0.0, solid=0.0, carpos=None, top=340, help_=0.0):
    road(P, d, 1, top=top)
    if closed > 0:
        with P.layer(closed), P.clip_rect(RMID + 4, top, RX1 - 3, 900):
            P.rect(RMID, top, RX1, 900, L.RED, 0.16)
            p = paint(L.RED, 0.55, 6)
            for k in range(-12, 20):
                x0 = RMID + k * 46
                P.c.drawLine(x0, 900, x0 + 560, 340, p)
        P.pill("cerrada", 870, 640, 30, L.RED, closed, fill_a=0.14) if top < 500 else None
    ty = TRUCK_Y - rem
    if ty > -200:
        truck(P, LANE_R, ty, truck_a)
        for (cx, cy) in CONES:
            cone(P, cx, cy - rem, truck_a)
    if ped > 0:
        py = 360 + d - CUE.get("_d_s0", 0)
        if 300 < py < 1400:
            pedestrian(P, 920, py, ped)
            brackets(P, 870, py - 50, 970, py + 50, L.FG, ped * sens)
    if oth is not None:
        oy, oa = oth
        other_car(P, LANE_L, oy, oa)
        brackets(P, LANE_L - 90, oy - 156, LANE_L + 90, oy + 156, L.FG, oa * sens)
    draw_path(P, pathf, 1.0 if pathf > 0 else 0, solid=solid, t=t)
    cx, cy, rot = carpos if carpos else (LANE_R, CAR_Y, 0.0)
    sensors(P, cx, cy, sens, t, rot)
    car(P, cx, cy, 1.0, 1.0, rot=rot, hazard=hazard, ring=ring, t=t)
    # opciones: pasar por el lado / esperar
    oa, wa = opts
    if oa > 0:
        p = skia.Path(); p.moveTo(LANE_R, 975); p.cubicTo(LANE_R, 900, LANE_L, 920, LANE_L, 760)
        pd = paint(L.FG, 0.85 * oa, 6); pd.setPathEffect(skia.DashPathEffect.Make([18, 14], -t * 30))
        P.c.drawPath(p, pd)
        P.arrow(LANE_L, 800, LANE_L, 740, L.FG, 0.85 * oa, w=6, head=24)
        P.text("?", LANE_L - 4, 700, 70, L.RED, oa, face=C.FONT_BLACK, shadow=True)
    if wa > 0:
        with P.layer(wa):
            P.circle(880, 1000, 56, L.BG, 0.85); P.circle(880, 1000, 56, L.FG, 1, stroke=5)
            P.rect(860, 975, 873, 1025, L.FG, 1, radius=4); P.rect(887, 975, 900, 1025, L.FG, 1, radius=4)
            P.text("?", 965, 1025, 70, L.RED, 1, face=C.FONT_BLACK, shadow=True)
    if help_ > 0:
        for k in range(3):
            ph = ((t * 1.1) + k / 3) % 1
            P.circle(cx, cy - 104, 30 + 230 * ph, L.RED, help_ * 0.8 * (1 - ph), stroke=5)


# =============================================================== escenas
def hook_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        z = prog(t, c["quieto"] - 0.3, c["quieto"] + 0.8, in_out_cubic)
        s = lerp(1.7, 1.0, z)
        with P.clip_rect(0, 330, C.W, C.H), P.transform(lerp(540 - LANE_R, 0, z), lerp(880 - 1050, 0, z), s, cx=LANE_R, cy=1050):
            world(P, t, 0, 0, hazard=1.0, ring=prog(t, c["chofer"] - 0.1, c["chofer"] + 0.3, out_back))
        vband(P, 330, 470, 1, 0, rgb=L.BG)
        qa = 1 - prog(t, c["quieto"] - 0.2, c["quieto"] + 0.2) + prog(t, c["quien"] - 0.2, c["quien"] + 0.3, out_back)
        qa = clamp(qa)
        bubble(P, lerp(870, 870, z), lerp(700, 960, z), lerp(1.4, 1.2, z) * (1 + 0.05 * math.sin(t * 4)), qa)


def street_scene(P, t, a):
    """Un solo plano continuo: maneja solo → algo raro → se detiene → pide ayuda → central → consejo → decide."""
    if a <= 0: return
    c = CUE
    d, rem = drive(t)
    with P.layer(a):
        # monitor: la calle se encoge dentro de la pantalla de una central
        k = prog(t, c["central"] - 0.7, c["central"] + 0.3, in_out_cubic) * \
            (1 - prog(t, c["revisa"] - 0.6, c["revisa"] + 0.1, in_out_cubic))
        sens = clamp(prog(t, c["camaras1"] - 0.3, c["camaras1"] + 0.3) - prog(t, c["detenerse"] - 0.2, c["detenerse"] + 0.4)
                     + prog(t, c["revisa"] + 0.1, c["revisa"] + 0.5) - prog(t, c["decide"] + 0.2, c["decide"] + 0.8))
        oy = 640 - 1400 * prog(t, c["raro"] - 0.6, c["raro"] + 1.2, lambda u: clamp(u) ** 2)
        oa = prog(t, c["s0"] - 0.2, c["s0"] + 0.3)
        opts = (window(t, c["pasa"] - 0.15, c["detenerse"] - 0.1, 0.3, 0.3),
                window(t, c["espera"] - 0.15, c["detenerse"] - 0.1, 0.3, 0.3))
        haz = prog(t, c["detenerse"] - 0.1, c["detenerse"] + 0.2)
        help_ = window(t, c["ayuda"] - 0.15, c["central"], 0.2, 0.4)
        closed = prog(t, c["cerrada"] - 0.1, c["cerrada"] + 0.4)
        pathf = prog(t, c["camino"] - 0.2, c["camino"] + 1.3, in_out_cubic)
        solid = prog(t, c["decide"] - 0.2, c["decide"] + 0.4)
        x0, y0, x1, y1 = SCR
        clip = (lerp(0, x0, k), lerp(330, y0, k), lerp(C.W, x1, k), lerp(C.H, y1, k))
        if k > 0:
            # marco del monitor y soporte
            with P.layer(k):
                P.rect(x0 - 22, y0 - 22, x1 + 22, y1 + 22, L.LINE, 1, radius=26)
                P.rect(x0 - 22, y0 - 22, x1 + 22, y1 + 22, L.GRAY, 0.8, stroke=3, radius=26)
                P.rect(490, y1 + 22, 590, y1 + 70, L.LINE, 1)
                P.rect(400, y1 + 62, 680, y1 + 80, L.LINE, 1, radius=8)
        with P.clip_rect(*clip):
            if k > 0: P.rect(*clip, L.BG, 1)
            with P.transform(0, -105 * k, lerp(1.0, 0.6, k), cx=540, cy=870):
                world(P, t, d, rem, sens=sens, hazard=haz, ped=oa * (1 - haz), oth=(oy, oa) if oy > -300 else None,
                      opts=opts, closed=closed, pathf=pathf, solid=solid, top=lerp(340, -200, k), help_=help_)
            if k > 0:
                P.pill("lo que ven sus cámaras", 540, y0 + 40, 26, L.FG, prog(t, c["camaras2"] - 0.2, c["camaras2"] + 0.3) * k,
                       fill_a=0.08)
        if k < 1:
            vband(P, 330, 470, 1 - k, 0, rgb=L.BG)
        # «?» que sube desde el auto hasta la central
        fly = prog(t, c["ayuda"] - 0.1, c["central"] + 0.2, in_out_cubic)
        if 0 < fly < 1:
            bubble(P, LANE_R + (880 - LANE_R) * fly, lerp(900, 470, fly), lerp(0.8, 1.0, fly), clamp(4 * fly) * clamp(4 * (1 - fly)))
        if k > 0:
            bubble(P, x1 - 40, y0 + 50, 0.7, k * prog(t, c["central"] + 0.1, c["central"] + 0.4) *
                   (1 - prog(t, c["volante"] - 0.4, c["volante"])))
            pa = prog(t, c["persona"] - 0.3, c["persona"] + 0.4)
            person(P, 540, lerp(1260, 1150, pa), 0.95, pa * k)
            wa = window(t, c["volante"] - 0.2, c["cerrada"], 0.3, 0.4)
            wheel(P, 850, 1170, 58, wa * k, crossed=prog(t, c["volante"] + 0.1, c["volante"] + 0.5))
            # lápiz de la persona: sigue el final del camino
            if pathf > 0:
                xx, yy, _ = path_at(PATH_END * pathf)
                sx_, sy_ = 540 + (xx - 540) * 0.6, 870 - 105 + (yy - 870) * 0.6
                pen(P, sx_, sy_, k * window(t, c["camino"] - 0.3, c["revisa"] - 0.4, 0.2, 0.3))
            elif closed > 0:
                pen(P, 780, 640, k * window(t, c["cerrada"] - 0.3, c["camino"], 0.2, 0.2))
            P.pill("consejo", 250, 1120, 34, L.RED, k * window(t, c["consejo"] - 0.1, c["revisa"] - 0.5, 0.3, 0.3), fill_a=0.14)
        # decisión del auto
        da = window(t, c["decide"] - 0.2, 1e9, 0.3, 0.3)
        if da > 0:
            sa = prog(t, c["el"] - 0.1, c["el"] + 0.3); na = prog(t, c["no"] - 0.1, c["no"] + 0.3)
            P.text("decide", 925, 880, 32, L.FG, da, face=C.FONT_BOLD)
            P.pill("sí", 925, 960, 44, L.FG, da, fill_a=0.08 + 0.3 * sa * (1 - na))
            P.pill("no", 925, 1060, 44, L.RED if na > 0 else L.GRAY, da, fill_a=0.06 + 0.3 * na)


def data_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        pa = prog(t, c["n70"] - 0.3, c["n70"] + 0.2)
        ga = prog(t, c["d0"] - 0.1, c["d0"] + 0.5)
        qa = ga * (1 - pa)
        P.text("?", 280, 640, 120, L.RED, qa, face=C.FONT_BLACK, shadow=True)
        P.text("?", 790, 640, 110, L.FG, ga * (1 - prog(t, c["n3000"] - 0.3, c["n3000"] + 0.2)), face=C.FONT_BLACK, shadow=True)
        P.rect(590, 750, 990, 1248, L.FG, 0.08 * ga, radius=6)
        n = int(round(70 * prog(t, c["n70"] - 0.2, c["n70"] + 0.9, out_cubic)))
        P.text(str(n), 280, 640, 120, L.RED, pa, face=C.FONT_BLACK, shadow=True)
        P.text("personas", 280, 700, 34, L.GRAY, pa, face=C.FONT_SEMI)
        for i in range(70):
            r, q = divmod(i, 7)
            x, y = 130 + q * 50, 770 + r * 50
            on = i < n
            al = max(ga * 0.15, pa * (1 if on else 0.15))
            P.circle(x, y - 8, 9, L.FG, al)
            P.rect(x - 15, y + 4, x + 15, y + 22, L.FG, al, radius=8)
        ca = prog(t, c["n3000"] - 0.3, c["n3000"] + 0.2)
        fill = prog(t, c["n3000"] - 0.2, c["n3000"] + 1.4, out_cubic)
        m = int(3000 * fill)
        P.text(f"+{m:,}".replace(",", "."), 790, 640, 110, L.FG, ca, face=C.FONT_BLACK, shadow=True)
        P.text("autos", 790, 700, 34, L.GRAY, ca, face=C.FONT_SEMI)
        if ca > 0:
            pts = []
            pp = paint(L.FG, 0.9 * ca)
            for i in range(m):
                r, q = divmod(i, 50)
                P.c.drawRect(skia.Rect(590 + q * 8, 750 + r * 8.3, 590 + q * 8 + 5, 750 + r * 8.3 + 6), pp)
        P.pill("a la vez", 280, 1300, 32, L.FG, prog(t, c["vez"] - 0.2, c["vez"] + 0.3), fill_a=0.08)


def tesla_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        la = prog(t, c["ojo"] - 0.1, c["ojo"] + 0.4)
        ra = prog(t, c["tesla"] - 0.2, c["tesla"] + 0.3)
        for (x0, x1, aa, name, hl) in ((80, 520, la, "Waymo", 0), (560, 1000, ra, "Tesla", ra)):
            if aa <= 0: continue
            with P.layer(aa):
                P.rect(x0, 560, x1, 1180, L.CARD, 1, radius=30)
                P.rect(x0, 560, x1, 1180, L.RED if hl else L.LINE, 0.4 + 0.6 * hl if hl else 1, stroke=3, radius=30)
                P.text(name, (x0 + x1) / 2, 650, 50, L.FG, 1, face=C.FONT_BLACK)
        cx = 300
        if la > 0:
            with P.layer(la):
                person(P, cx - 40, 870, 0.55, 1, back=False)
                bubble(P, cx + 80, 790, 0.8, 1, txt="…", rgb=L.FG)
                wheel(P, cx, 1030, 44, 1, rgb=L.GRAY, crossed=1.0)
                P.text("aconseja", cx, 1130, 36, L.FG, 1, face=C.FONT_BOLD)
        cx = 780
        if ra > 0:
            with P.layer(ra):
                person(P, cx - 60, 870, 0.55, 1, back=False)
                wheel(P, cx + 80, 880, 50, 1, rgb=L.FG)
                for k in range(3):
                    ph = ((t * 1.2) + k / 3) % 1
                    P.c.drawArc(skia.Rect(cx - 20 - 30 * ph * 2, 880 - 30 - 40 * ph, cx + 20 + 30 * ph * 2, 880 + 30 + 40 * ph),
                                -40, 80, False, paint(L.RED, 0.8 * (1 - ph), 4))
                P.text("puede manejar", cx, 1050, 36, L.FG, 1, face=C.FONT_BOLD)
                P.text("a distancia", cx, 1092, 36, L.FG, 1, face=C.FONT_BOLD)
                P.pill("último recurso", cx, 1250, 34, L.RED, prog(t, c["ultimo"] - 0.1, c["ultimo"] + 0.3, out_back), fill_a=0.14)


def close_scene(P, t, a):
    if a <= 0: return
    c = CUE
    with P.layer(a):
        u = 0.5 * prog(t, c["c0"] + 0.2, c["end"] - 0.4, in_out_cubic)
        x, y, rot = path_at(u)
        with P.clip_rect(0, 330, C.W, C.H):
            world(P, t, 0, 0, sens=0.6, closed=0.6, pathf=1.0, solid=1.0, carpos=(x, y, rot))
        vband(P, 330, 470, 1, 0, rgb=L.BG)
        # la central, chica, conectada al auto
        ba = prog(t, c["persona2"] - 0.3, c["persona2"] + 0.3)
        if ba > 0:
            with P.layer(ba):
                P.rect(60, 500, 250, 690, L.CARD, 1, radius=24)
                P.rect(60, 500, 250, 690, L.GRAY, 0.8, stroke=3, radius=24)
                person(P, 155, 590, 0.55, 1, back=False)
                pd = paint(L.RED, 0.8, 4); pd.setPathEffect(skia.DashPathEffect.Make([12, 10], -t * 40))
                P.c.drawLine(250, 600, x - 20, y - 60, pd)
                wheel(P, 155, 760, 30, 1, rgb=L.GRAY, crossed=prog(t, c["maneja"] - 0.1, c["maneja"] + 0.4))
        bubble(P, 250, 470, 0.75, prog(t, c["aconseja"] - 0.2, c["aconseja"] + 0.3, out_back), txt="…", rgb=L.FG)


# =============================================================== setup
def setup(tl, data, episode):
    global TL, EP, CHUNKS, CUE
    TL, EP = tl, episode
    c = {}
    c["chofer"] = T("hook", "chofer"); c["quieto"] = T("hook", "quieto"); c["quien"] = T("hook", "Quién")
    c["s0"] = T("solo"); c["solo"] = T("solo", "solo"); c["camaras1"] = T("solo", "cámaras")
    c["r0"] = T("raro"); c["raro"] = T("raro", "raro"); c["camion"] = T("raro", "camión"); c["conos"] = T("raro", "conos")
    c["pasa"] = T("raro", "Pasa"); c["espera"] = T("raro", "Espera"); c["detenerse"] = T("raro", "detenerse")
    c["a0"] = T("ayuda"); c["ayuda"] = T("ayuda", "ayuda"); c["central"] = T("ayuda", "central")
    c["persona"] = T("ayuda", "persona"); c["camaras2"] = T("ayuda", "cámaras")
    c["k0"] = T("consejo"); c["volante"] = T("consejo", "volante"); c["consejo"] = T("consejo", "consejo")
    c["cerrada"] = T("consejo", "cerrada"); c["camino"] = T("consejo", "camino"); c["revisa"] = T("consejo", "revisa")
    c["decide"] = T("consejo", "decide"); c["el"] = T("consejo", "él", 1); c["no"] = T("consejo", "no", 1)
    c["d0"] = T("dato"); c["n70"] = T("dato", "70"); c["vez"] = T("dato", "vez"); c["n3000"] = T("dato", "3.000")
    c["t0"] = T("tesla"); c["ojo"] = T("tesla", "Ojo"); c["tesla"] = T("tesla", "Tesla"); c["ultimo"] = T("tesla", "último")
    c["c0"] = T("cierre"); c["persona2"] = T("cierre", "persona"); c["maneja"] = T("cierre", "maneja")
    c["aconseja"] = T("cierre", "aconseja")
    c["end"] = tl.duration
    CUE = c
    c["_d_s0"] = 0.0
    c["_d_s0"] = drive(c["s0"])[0]
    CHUNKS = tl.chunks(SUB.measure, max_words=4)


def scene_alpha(t):
    c = CUE
    return {
        "hook": window(t, -1, c["s0"] + 0.15, 0.01, FADE),
        "street": window(t, c["s0"] - 0.15, c["d0"] + 0.15, FADE, FADE),
        "data": window(t, c["d0"] - 0.15, c["t0"] + 0.15, FADE, FADE),
        "tesla": window(t, c["t0"] - 0.15, c["c0"] + 0.15, FADE, FADE),
        "close": window(t, c["c0"] - 0.15, c["end"] + 1, FADE, 0.01),
    }


def compose(P, t):
    al = scene_alpha(t)
    hook_scene(P, t, al["hook"])
    street_scene(P, t, al["street"])
    data_scene(P, t, al["data"])
    tesla_scene(P, t, al["tesla"])
    close_scene(P, t, al["close"])


def draw_frame(P, t):
    c = CUE
    glow = 0.4 * pulse(t, c["ayuda"] - 0.1, 1.0) + 0.5 * pulse(t, c["el"] - 0.1, 1.2) \
        + 0.5 * pulse(t, c["aconseja"] - 0.1, 1.2)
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
    with P.transform(0, 230, 0.78, cx=540, cy=1000):
        world(P, 0.3, 0, 0, hazard=1.0, ring=1.0, top=360)
        bubble(P, 880, 960, 1.5, 1)
    vband(P, 330, 760, 1, 0, rgb=L.BG)
    COVER = False
    l1, l2 = "¿QUIÉN AYUDA A UN", "TAXI SIN CHOFER?"
    s1 = min(96, 96 * 940 / P.text_width(l1, 96, C.FONT_BLACK))
    P.text(l1, 540, 470, s1, L.FG, 1, face=C.FONT_BLACK)
    P.text(l2, 540, 590, s1, L.RED, 1, face=C.FONT_BLACK)
    L.vignette(P, 0.4)
    header(P)


def sfx_cues(tl):
    c = CUE
    return [(c["chofer"], "pop_low", 0.35), (c["quieto"], "thump", 0.35), (c["quien"], "tick", 0.3),
            (c["s0"], "whoosh", 0.3), (c["camaras1"], "pop", 0.25),
            (c["raro"], "pop_low", 0.35), (c["pasa"], "tick", 0.25), (c["espera"], "tick", 0.25),
            (c["detenerse"], "thump", 0.4),
            (c["ayuda"], "riser", 0.3), (c["central"], "whoosh", 0.3),
            (c["volante"], "pop_low", 0.35), (c["cerrada"], "pop", 0.3), (c["camino"], "whoosh", 0.25),
            (c["revisa"], "whoosh_down", 0.3), (c["el"], "ding", 0.35), (c["no"], "pop_low", 0.3),
            (c["d0"], "whoosh", 0.3), (c["n70"], "pop", 0.3), (c["n3000"], "riser", 0.3),
            (c["t0"], "whoosh", 0.3), (c["tesla"], "pop", 0.3), (c["ultimo"], "thump", 0.35),
            (c["c0"], "whoosh_down", 0.3), (c["aconseja"], "swell", 0.35)]


def music_kw(tl):
    c = CUE
    return {"arp_from": c["a0"], "pulse": (c["d0"], c["c0"]), "quiet": [(c["r0"], c["detenerse"] + 0.4)]}
