"""Escenas — «¿Por qué una foto tuya no desbloquea tu iPhone?» (stheq.ia, motion graphics).

Hilo visual: una cara genérica dibujada al centro y un celular abajo con un candado en la pantalla.
Gancho: una foto de la cara frente al celular → candado rojo, no abre; la foto sale, entra la cara real → abre; «?» →
foto y cara lado a lado («iguales») → sus perfiles: la foto es una línea, la cara tiene relieve («forma») → desde
arriba del celular, luz infrarroja lanza una grilla de puntos sobre la cara → zoom a la nariz: los puntos se corren
respecto de su lugar de referencia → la cámara infrarroja los lee y los puntos toman brillo según la distancia → la
cara desaparece y queda la nube de puntos, que gira en 3D → la nube de la foto: al girar, es un plano (profundidad 0,
no abre) → a oscuras los puntos siguen ahí; ojos cerrados no abre, abiertos sí → «< 1 en 1 000 000», gemelos →
«luz estructurada» → cierre: la nube gira («relieve») y la foto vuelve a ponerse delante (empalme con el cuadro 0).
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
K = {}

FY = 790            # centro de la cara
PH_X, PH_Y0, PH_Y1 = 540, 1088, 1290   # celular
EMIT = (522, 1104); CAM = (560, 1104)

# ------------------------------------------------------------------ modelo de la cara (coordenadas de cara, s = 1)
_g = []
STEP = 12
for v in np.arange(-190, 196, STEP):
    for u in np.arange(-150, 151, STEP):
        nu, nv = u / 150.0, (v - 5) / 195.0
        if nu * nu + nv * nv < 0.97:
            _g.append((u, v))
GRID = np.array(_g, dtype=float)
U, V = GRID[:, 0], GRID[:, 1]


def depth(u, v):
    nu, nv = u / 150.0, (v - 5) / 195.0
    z = 75 * np.sqrt(np.clip(1 - nu * nu - nv * nv, 0, 1))
    z += 58 * np.exp(-((u + 4) ** 2 / 20 ** 2 + (v - 42) ** 2 / 42 ** 2))           # nariz
    z -= 20 * np.exp(-(((np.abs(u) - 60) ** 2) / 32 ** 2 + (v + 8) ** 2 / 24 ** 2))  # cuencas de los ojos
    z += 12 * np.exp(-((u ** 2) / 70 ** 2 + (v + 48) ** 2 / 16 ** 2))               # cejas
    z += 12 * np.exp(-((u ** 2) / 45 ** 2 + (v - 112) ** 2 / 16 ** 2))              # labios
    z += 10 * np.exp(-((u ** 2) / 40 ** 2 + (v - 165) ** 2 / 22 ** 2))              # mentón
    return z


Z = depth(U, V)
ZN = (Z - Z.min()) / (Z.max() - Z.min())
RADF = np.sqrt((U / 150.0) ** 2 + ((V - 5) / 195.0) ** 2)


def T(beat, word=None, which=0, end=False):
    return TL.t(beat, word, which, end)


def keyed(t, keys):
    if t <= keys[0][0]: return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            return lerp(v0, v1, in_out_cubic((t - t0) / max(t1 - t0, 1e-6)))
    return keys[-1][1]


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
def face(P, x, y, s, a, eyes_closed=False):
    if a <= 0.01: return
    with P.layer(a):
        L.head(P, x, y, s, eyes_closed=eyes_closed)


def photo(P, x, y, s, a, rot=0.0):
    """Foto impresa de la misma cara: marco blanco, fondo gris, cara plana."""
    if a <= 0.01: return
    w, h = 190 * s, 240 * s
    with P.layer(a), P.transform(0, 0, 1.0, rot=rot, cx=x, cy=y):
        P.rect(x - w + 10, y - h + 16, x + w + 10, y + h + 16, L.BG, 0.7, radius=10, blur=14)
        P.rect(x - w, y - h, x + w, y + h, L.FG, 1, radius=8)
        bw = 16 * s
        P.rect(x - w + bw, y - h + bw, x + w - bw, y + h - bw * 3, L.DIM, 1, radius=4)
        with P.clip_rect(x - w + bw, y - h + bw, x + w - bw, y + h - bw * 3):
            L.head(P, x, y - 10 * s, 0.86 * s)


def profile(P, x, y, s, a, flat):
    """Perfil lateral: la foto es una línea; la cara tiene relieve (sale de depth(0, v))."""
    if a <= 0.01: return
    if flat:
        P.rect(x - 5, y - 200 * s, x + 5, y + 200 * s, L.FG, a, radius=4)
        return
    vs = np.arange(-190, 201, 4.0)
    zs = depth(np.zeros_like(vs), vs)
    pth = skia.Path()
    pth.moveTo(x - 40 * s, y - 190 * s)
    for v, z in zip(vs, zs):
        pth.lineTo(x + (z - 40) * s, y + v * s)
    pth.cubicTo(x - 20 * s, y + 230 * s, x - 200 * s, y + 200 * s, x - 210 * s, y + 20 * s)
    pth.cubicTo(x - 220 * s, y - 170 * s, x - 120 * s, y - 230 * s, x - 40 * s, y - 190 * s)
    P.c.drawPath(pth, paint(L.CARD, a))
    P.c.drawPath(pth, paint(L.FG, a, 6))
    P.circle(x + 10 * s, y - 10 * s, 6, L.FG, a)


def cloud(P, x, y, s, a, phi=0.0, shift=0.0, col=0.0, reveal=1.0, flat=False, ghost=0.0, rays=0.0):
    """Nube de puntos de la cara. phi: giro (rad); shift: corrimiento por profundidad; col: 0 rojo → 1 gris por
    distancia; reveal: crecimiento radial; flat: la foto (profundidad 0)."""
    if a <= 0.01: return
    z = np.zeros_like(Z) if flat else Z
    zn = np.zeros_like(ZN) + 0.5 if flat else ZN
    X = U * math.cos(phi) + z * math.sin(phi) + shift * z
    dz = -U * math.sin(phi) + z * math.cos(phi)
    order = np.argsort(dz)
    for i in order:
        if RADF[i] > reveal * 1.15: continue
        fa = clamp((reveal * 1.15 - RADF[i]) / 0.12)
        px, py = x + X[i] * s, y + V[i] * s
        if ghost > 0 and abs(shift * z[i]) > 4:
            gx = x + U[i] * s
            P.circle(gx, py, 4.2, L.GRAY, ghost * a * fa, stroke=1.6)
            P.line(gx, py, px, py, L.RED, 0.6 * ghost * a * fa, w=2)
        if rays > 0 and i % 23 == 0:
            P.line(px, py, CAM[0], CAM[1], L.RED, 0.08 * rays * a * fa, w=1.5)
        gcol = lerp_c(L.DIM, L.WHITE, float(zn[i]) ** 1.2)
        c = lerp_c(L.RED, gcol, col)
        r = 3.6 + (1.6 * float(zn[i]) * col)
        P.circle(px, py, r, c, a * fa)


def lock(P, x, y, op, a, err=0.0):
    col = lerp_c(L.FG, L.RED, err)
    lift = 14 * op
    pth = skia.Path()
    pth.moveTo(x - 15, y - 2 - (0 if op < 0.5 else lift))
    pth.lineTo(x - 15, y - 16 - lift)
    pth.arcTo(skia.Rect(x - 15, y - 31 - lift, x + 15, y - 1 - lift), 180, 180, False)
    pth.lineTo(x + 15, y - 2 - lift * (1 if op < 0.5 else 1.0))
    if op > 0.5:
        pth = skia.Path(); pth.moveTo(x - 15, y - 8 - lift)
        pth.lineTo(x - 15, y - 16 - lift)
        pth.arcTo(skia.Rect(x - 15, y - 31 - lift, x + 15, y - 1 - lift), 180, 180, False)
        pth.lineTo(x + 15, y - 2)
    P.c.drawPath(pth, paint(col, a, 6))
    P.rect(x - 24, y - 4, x + 24, y + 32, col, a, radius=7)
    P.circle(x, y + 12, 5, L.BG, a)
    if err > 0:
        P.circle(x, y + 10, 46, L.RED, 0.35 * err * a, blur=16)


def phone(P, t, a, op, err, emit=0.0, cam=0.0):
    if a <= 0.01: return
    x0, x1 = PH_X - 78, PH_X + 78
    P.rect(x0, PH_Y0, x1, PH_Y1 + 40, L.CARD, a, radius=28)
    P.rect(x0, PH_Y0, x1, PH_Y1 + 40, L.FG, a, stroke=5, radius=28)
    P.rect(PH_X - 34, PH_Y0 + 9, PH_X + 34, PH_Y0 + 29, L.BG, a, radius=10)
    P.circle(EMIT[0], EMIT[1] - 5, 5, lerp_c(L.DIM, L.RED, emit), a)
    if emit > 0: P.circle(EMIT[0], EMIT[1] - 5, 16, L.RED, 0.5 * emit * a, blur=8)
    P.circle(CAM[0], CAM[1] - 5, 6, lerp_c(L.GRAY, L.RED, cam), a)
    if cam > 0: P.circle(CAM[0], CAM[1] - 5, 18, L.RED, 0.5 * cam * a, blur=8)
    lock(P, PH_X, 1175, op, a, err)


def fan(P, a, x, y, s):
    if a <= 0.01: return
    pth = skia.Path(); pth.moveTo(*EMIT)
    pth.lineTo(x - 160 * s, y - 190 * s); pth.lineTo(x + 160 * s, y - 190 * s); pth.close()
    P.c.drawPath(pth, paint(L.RED, 0.06 * a))
    pth2 = skia.Path(); pth2.moveTo(*EMIT); pth2.lineTo(x - 160 * s, y + 190 * s); pth2.lineTo(x + 160 * s, y + 190 * s); pth2.close()
    P.c.drawPath(pth2, paint(L.RED, 0.04 * a))


def xmark(P, x, y, s, a):
    if a <= 0.01: return
    P.line(x - 26 * s, y - 26 * s, x + 26 * s, y + 26 * s, L.RED, a, w=12 * s)
    P.line(x - 26 * s, y + 26 * s, x + 26 * s, y - 26 * s, L.RED, a, w=12 * s)


# =============================================================== composición
def setup(tl, data, episode):
    global TL, EP, CHUNKS, CUE
    TL, EP = tl, episode
    c = {}
    for k, (b, w) in {"foto_h": ("hook", "foto"), "desb_h": ("hook", "desbloquea"), "tiro": ("hook", "tiro"),
                      "que_h": ("hook", "Qué"),
                      "iguales": ("problema", "iguales"), "dif": ("problema", "diferencia"), "forma": ("problema", "forma"),
                      "infra": ("puntos", "infrarroja"), "miles": ("puntos", "miles"),
                      "nariz": ("corre", "nariz"), "corre": ("corre", "corre"), "una": ("corre", "Una"),
                      "dist": ("corre", "distancia"),
                      "mapa": ("mapa", "mapa"), "3d": ("mapa", "3D"),
                      "yla": ("foto", "foto"), "plano": ("foto", "plano"), "cero": ("foto", "cero"),
                      "desb_f": ("foto", "desbloquea"),
                      "oscuras": ("extra", "oscuras"), "ojos": ("extra", "ojos"), "abiertos": ("extra", "abiertos"),
                      "apple": ("cifra", "Apple"), "millon": ("cifra", "millón"), "gemelos": ("cifra", "gemelos"),
                      "luz": ("nombre", "luz"),
                      "que_c": ("cierre", "Qué"), "relieve": ("cierre", "Relieve")}.items():
        c[k] = T(b, w)
    for b in ("problema", "puntos", "corre", "mapa", "foto", "extra", "cifra", "nombre", "cierre"):
        c[b] = T(b)
    c["end"] = tl.duration
    CUE = c
    # cara: x, escala
    K["fx"] = [(0, 540), (c["problema"], 540), (c["problema"] + 0.7, 760), (c["infra"] - 0.5, 760), (c["infra"] + 0.2, 540),
               (c["yla"] - 0.1, 540), (c["yla"] + 0.6, 760), (c["extra"] - 0.4, 760), (c["extra"] + 0.2, 540)]
    K["fs"] = [(0, 0.92), (c["problema"], 0.92), (c["problema"] + 0.7, 0.66), (c["infra"] - 0.5, 0.66), (c["infra"] + 0.2, 0.92),
               (c["yla"] - 0.1, 0.92), (c["yla"] + 0.6, 0.7), (c["extra"] - 0.4, 0.7), (c["extra"] + 0.2, 0.92)]
    # foto: x, escala
    K["px"] = [(0, 540), (c["tiro"] - 0.15, 540), (c["tiro"] + 0.5, -320), (c["problema"], -320), (c["problema"] + 0.7, 320),
               (c["infra"] - 0.5, 320), (c["infra"] + 0.1, -320),
               (c["relieve"] + 0.5, -320), (c["end"] - 0.35, 540)]
    K["ps"] = [(0, 1.0), (c["tiro"], 1.0), (c["problema"], 0.7), (c["puntos"], 0.7), (c["cierre"], 1.0)]
    # giro de la nube
    K["phi"] = [(0, 0.0), (c["3d"] - 0.2, 0.0), (c["3d"] + 1.2, 0.95), (c["yla"] + 0.2, 0.55), (c["plano"] - 0.1, 0.55),
                (c["plano"] + 0.8, 1.45), (c["desb_f"] + 0.3, 1.45), (c["extra"] + 0.1, 0.0),
                (c["relieve"] - 0.25, 0.0), (c["relieve"] + 0.5, 0.85), (c["end"] - 0.6, 0.85), (c["end"] - 0.15, 0.0)]
    K["zoom"] = [(0, 1.0), (c["corre"] - 1.3, 1.0), (c["nariz"] + 0.3, 1.9), (c["una"] - 0.1, 1.9), (c["una"] + 0.6, 1.0)]
    # candado: 0 cerrado, 1 abierto
    K["lock"] = [(0, 0), (c["tiro"] + 0.1, 0), (c["tiro"] + 0.45, 1), (c["problema"] - 0.2, 1), (c["problema"] + 0.2, 0),
                 (c["3d"], 0), (c["3d"] + 0.35, 1), (c["yla"] - 0.2, 1), (c["yla"] + 0.2, 0),
                 (c["oscuras"] + 0.1, 0), (c["oscuras"] + 0.45, 1), (c["ojos"] - 0.55, 1), (c["ojos"] - 0.3, 0),
                 (c["abiertos"] + 0.25, 0), (c["abiertos"] + 0.6, 1), (c["cifra"] - 0.1, 1), (c["cifra"] + 0.3, 0),
                 (c["luz"] - 0.3, 0), (c["luz"] + 0.1, 1), (c["cierre"] - 0.1, 1), (c["end"] - 0.45, 1), (c["end"] - 0.2, 0)]
    CHUNKS = tl.chunks(SUB.measure, max_words=4)


def scene(P, t):
    c = CUE
    fx, fs = keyed(t, K["fx"]), keyed(t, K["fs"])
    px, ps = keyed(t, K["px"]), keyed(t, K["ps"])
    phi = keyed(t, K["phi"])
    zoom = keyed(t, K["zoom"])
    dark = window(t, c["oscuras"] - 0.3, c["ojos"] - 0.7, 0.4, 0.4)
    eyes_closed = c["ojos"] - 0.5 < t < c["abiertos"] + 0.2

    # opacidades
    fa = min(prog(t, c["tiro"] - 0.15, c["tiro"] + 0.4), 1 - window(t, c["forma"] - 0.35, c["infra"] - 0.2, 0.4, 0.4))
    fa = min(fa, 1 - window(t, c["relieve"] - 0.2, c["end"] + 1, 0.4, 0.3))
    fa = min(fa, 1 - window(t, c["mapa"] - 0.1, c["extra"] - 0.15, 0.5, 0.45))
    fa = min(fa, 1 - window(t, c["cifra"] - 0.2, c["luz"] - 0.4, 0.4, 0.4))
    fa *= 1 - 0.88 * dark
    photo_a = 1 - window(t, c["forma"] - 0.35, c["relieve"] + 0.4, 0.4, 0.2)
    prof_a = window(t, c["forma"] - 0.35, c["infra"] + 0.1, 0.4, 0.4)
    # puntos sobre la cara
    reveal = prog(t, c["miles"] - 0.5, c["miles"] + 0.9, fn=in_out_cubic) if t < c["yla"] else 1.0
    da = window(t, c["infra"] + 0.2, c["cifra"] - 0.1, 0.3, 0.4) + window(t, c["luz"] - 0.5, c["end"] + 1, 0.4, 0.3)
    da = min(da, 1)
    shift = 0.42 * window(t, c["corre"] - 0.6, c["mapa"] - 0.2, 0.5, 0.5)
    ghost = window(t, c["corre"] - 0.4, c["una"] + 0.2, 0.4, 0.4)
    col = prog(t, c["dist"] - 0.3, c["dist"] + 0.5) if t < c["cifra"] else 1 - prog(t, c["luz"] - 0.5, c["luz"]) * 0
    rays = window(t, c["una"], c["mapa"] - 0.1, 0.4, 0.4)
    emit = max(window(t, c["infra"] - 0.2, c["mapa"], 0.3, 0.4), window(t, c["oscuras"] - 0.4, c["cifra"] - 0.1, 0.3, 0.3),
               window(t, c["luz"] - 0.5, c["end"] - 0.6, 0.3, 0.3))
    camh = window(t, c["una"] - 0.1, c["mapa"], 0.3, 0.4)

    with P.transform(0, 0, zoom, cx=540, cy=FY + 45):
        # perfiles (problema)
        profile(P, px, FY, ps * 0.95, prof_a, True)
        profile(P, fx, FY, fs * 1.0, prof_a, False)
        # cara
        face(P, fx, FY, fs, fa, eyes_closed)
        # fan(P, emit * (1 - 0.5 * (phi > 0.05)) * (fs > 0.85) * (1 - window(t, c["mapa"], c["extra"] - 0.1, 0.3, 0.3)), fx, FY, fs)
        # nube de la cara
        cloud(P, fx, FY, fs, da, phi=phi, shift=shift, col=col, reveal=reveal, ghost=ghost, rays=rays)
        # nube de la foto
        fpa = window(t, c["yla"] + 0.2, c["extra"] - 0.2, 0.4, 0.4)
        cloud(P, 320, FY, 0.7, fpa, phi=phi, col=1.0, flat=True)
        # foto
        photo(P, px, FY, ps, photo_a, rot=-4 * (1 - prog(t, c["problema"], c["problema"] + 0.6)) if t < c["infra"] else -4)

    # etiquetas
    P.pill("tú", 760, 1050, 36, L.FG, window(t, c["iguales"] - 0.2, c["infra"] - 0.5, 0.3, 0.3), fill_a=0.06)
    P.pill("foto", 320, 1050, 36, L.GRAY, window(t, c["iguales"] - 0.2, c["infra"] - 0.5, 0.3, 0.3), fill_a=0.05)
    eq = window(t, c["iguales"] - 0.1, c["dif"] - 0.1, 0.3, 0.3)
    P.text("≈", 540, 830, 120, L.FG, eq, face=C.FONT_BLACK)
    P.pill("luz infrarroja · invisible", 540, 1040 if t < c["puntos"] + 4 else 1040, 34, L.RED,
           window(t, c["infra"] - 0.1, c["corre"] - 0.2, 0.3, 0.4), fill_a=0.1)
    P.pill("cámara infrarroja", 540, 1040, 34, L.RED, window(t, c["una"] - 0.1, c["mapa"] - 0.1, 0.3, 0.4), fill_a=0.1)
    P.pill("cerca", 860, 640, 32, L.FG, window(t, c["dist"] - 0.1, c["mapa"] - 0.1, 0.3, 0.4), fill_a=0.08)
    P.pill("lejos", 860, 700, 32, L.GRAY, window(t, c["dist"] - 0.1, c["mapa"] - 0.1, 0.3, 0.4), fill_a=0.04)
    a3 = window(t, c["3d"] - 0.15, c["yla"] - 0.2, 0.3, 0.4)
    if a3 > 0:
        with P.transform(0, 0, 0.85 + 0.15 * out_back(prog(t, c["3d"] - 0.15, c["3d"] + 0.35)), cx=880, cy=560):
            P.text("3D", 880, 590, 100, L.RED, a3, face=C.FONT_BLACK)
    P.pill("profundidad: 0", 320, 1040, 36, L.RED, window(t, c["cero"] - 0.15, c["extra"] - 0.2, 0.3, 0.4), fill_a=0.12)
    xmark(P, 320, 560, 1.0, window(t, c["desb_f"] - 0.1, c["extra"] - 0.2, 0.25, 0.4))
    P.pill("ojos abiertos", 540, 1040, 34, L.FG, window(t, c["ojos"] - 0.1, c["cifra"] - 0.2, 0.3, 0.4), fill_a=0.08)
    # cifra
    ca = window(t, c["cifra"] - 0.1, c["gemelos"] - 0.2, 0.4, 0.4)
    if ca > 0:
        n = int(924 * prog(t, c["cifra"], c["millon"] + 0.2, fn=in_out_cubic))
        k = 0
        for j in range(21):
            for i in range(44):
                if k >= n: break
                P.circle(118 + i * 19.6, 520 + j * 19.6, 4, L.DIM, ca * 0.8)
                k += 1
        P.circle(118 + 30 * 19.6, 520 + 14 * 19.6, 9, L.RED, ca * prog(t, c["millon"] - 0.3, c["millon"] + 0.2))
        ma = ca * prog(t, c["millon"] - 0.4, c["millon"] + 0.2)
        P.rect(150, 935, 930, 1080, L.BG, 0.85 * ma, radius=24)
        P.text("menos de", 540, 980, 40, L.GRAY, ma, face=C.FONT_SEMI)
        P.text("1 en 1 000 000", 540, 1058, 84, L.RED, ma, face=C.FONT_BLACK)
    ga = window(t, c["gemelos"] - 0.25, c["nombre"] + 0.1, 0.35, 0.35)
    if ga > 0:
        face(P, 370, 760, 0.62, ga); face(P, 710, 760, 0.62, ga)
        P.pill("más probable", 540, 1040, 36, L.RED, ga * prog(t, c["gemelos"] + 0.3, c["gemelos"] + 0.8), fill_a=0.1)
    P.pill("luz estructurada", 540, 1040, 40, L.RED, window(t, c["luz"] - 0.15, c["cierre"] + 0.2, 0.3, 0.4), fill_a=0.12)
    # preguntas
    q = window(t, c["que_h"] - 0.15, c["problema"] + 0.3, 0.25, 0.3) + window(t, c["que_c"] - 0.15, c["relieve"] - 0.1, 0.25, 0.3)
    if q > 0:
        P.text("?", 900, 700 + 6 * math.sin(t * 3), 180, L.RED, min(q, 1), face=C.FONT_BLACK)
    # celular
    err = window(t, c["desb_h"] - 0.1, c["tiro"] - 0.1, 0.2, 0.3) + window(t, c["desb_f"] - 0.1, c["extra"] - 0.2, 0.2, 0.3) \
        + window(t, c["ojos"] - 0.3, c["abiertos"] + 0.25, 0.2, 0.3)
    pa = min(1 - window(t, c["cifra"] - 0.1, c["luz"] - 0.5, 0.4, 0.4), 1 - clamp((zoom - 1) / 0.4))
    sh = 10 * (pulse(t, c["desb_h"] + 0.1, 0.4) + pulse(t, c["desb_f"] + 0.1, 0.4)) * math.sin(t * 60)
    with P.transform(sh, 0):
        phone(P, t, pa, keyed(t, K["lock"]), min(err, 1), emit, camh)


def draw_frame(P, t):
    c = CUE
    glow = 0.5 * pulse(t, c["tiro"], 1.2) + 0.6 * pulse(t, c["3d"] - 0.1, 1.3) + 0.5 * pulse(t, c["relieve"] - 0.1, 1.2)
    dark = window(t, c["oscuras"] - 0.3, c["ojos"] - 0.7, 0.4, 0.4)
    L.background(P, t, glow=glow * (1 - dark))
    if dark > 0:
        P.rect(0, 0, C.W, C.H, (0, 0, 0), 0.6 * dark)
    scene(P, t)
    L.vignette(P, 0.5)
    header(P)
    L.sub_band(P)
    SUB.draw(P, CHUNKS, t, **L.SUB_COLORS)


def draw_cover(P, t=0.0):
    L.background(P, 1.0, glow=0.6)
    P.text("¿POR QUÉ UNA FOTO", 540, 500, 92, L.FG, 1, face=C.FONT_BLACK)
    P.text("NO LO DESBLOQUEA?", 540, 610, 92, L.RED, 1, face=C.FONT_BLACK)
    photo(P, 300, 930, 0.72, 1.0, rot=-6)
    xmark(P, 300, 700, 1.0, 1.0)
    cloud(P, 770, 930, 0.78, 1.0, phi=0.6, col=1.0)
    L.vignette(P, 0.4)
    header(P)


def sfx_cues(tl):
    c = CUE
    return [(0.0, "swell", 0.3), (c["desb_h"], "pop_low", 0.45), (c["tiro"] + 0.2, "ding", 0.45), (c["que_h"], "pop", 0.35),
            (c["problema"] + 0.1, "whoosh", 0.3), (c["iguales"], "tick", 0.35), (c["forma"], "ding", 0.45),
            (c["puntos"] - 0.2, "whoosh", 0.3), (c["miles"], "riser", 0.3), (c["corre"], "pop", 0.4),
            (c["una"], "tick", 0.3), (c["dist"], "pop", 0.35), (c["mapa"], "whoosh", 0.3), (c["3d"], "ding", 0.55),
            (c["yla"], "whoosh", 0.3), (c["plano"] + 0.4, "tick", 0.35), (c["cero"], "pop_low", 0.4),
            (c["desb_f"], "thump", 0.45), (c["oscuras"], "whoosh_down", 0.35), (c["oscuras"] + 0.4, "ding", 0.35),
            (c["abiertos"] + 0.5, "ding", 0.35), (c["cifra"], "whoosh", 0.3), (c["millon"], "ding", 0.5),
            (c["gemelos"], "pop", 0.35), (c["luz"], "ding", 0.45), (c["que_c"] - 0.1, "whoosh", 0.3),
            (c["relieve"], "ding", 0.55), (c["end"] - 0.35, "whoosh", 0.25)]


def music_kw(tl):
    c = CUE
    return {"arp_from": c["puntos"], "pulse": (c["mapa"], c["cifra"]), "quiet": [(c["dif"] - 0.1, c["forma"] + 0.1)]}
