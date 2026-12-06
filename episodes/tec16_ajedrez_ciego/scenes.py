"""Escenas — «¿Por qué ChatGPT hace jugadas ilegales en ajedrez?» (stheq.ia, motion graphics).

Hilo visual: un tablero de ajedrez visto desde arriba (piezas como discos con su inicial). Cuadro 0: en el tablero
aparece un alfil fantasma (rojo, punteado) que se desliza: «jugada ilegal» → las reglas: diagonales del alfil y un
programa que siempre las cumple → el tablero se tacha con un ojo: ChatGPT solo recibe una lista de jugadas (chat)
→ a la izquierda la lista, a la derecha un tablero imaginado que se arma pieza a pieza: «a ciegas» → predicción de
la siguiente palabra y un árbol de partidas que se abre: arriba muchas partidas iguales, abajo una posición nueva
→ dos tableros, real e imaginado: el alfil es capturado en el real pero sigue en el imaginado; las diferencias se
acumulan y el alfil fantasma se mueve → «seguimiento del estado»: mostrarle el tablero o un programa que revisa
(✓ ✓ ✗) → cierre: el tablero del inicio, a ciegas, con el alfil fantasma (empalma con el cuadro 0).
"""
from __future__ import annotations
import math, random
import numpy as np
import skia
from PIL import Image
from reelforge import config as C
from reelforge import subtitles as SUB
from reelforge.draw import paint
from reelforge.ease import clamp, lerp, prog, window, pulse, out_cubic, out_back, in_out_cubic, smooth
from reelforge import marca as L

COVER = False
TL = None; EP = {}; CUE = {}; CHUNKS = []
_IMG = {}
FADE = 0.35

LIGHT = (0.20, 0.20, 0.20)
DARK = (0.115, 0.115, 0.115)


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


# =============================================================== tablero y piezas
def sq(name):
    return "abcdefgh".index(name[0]), int(name[1]) - 1


def parse(s):
    """'Kg1 Qd1 Pa2 ...' (mayúscula = blancas, minúscula = negras) -> {casilla: (letra, color)}."""
    out = {}
    for tok in s.split():
        k = tok[0]
        out[tok[1:]] = (k.upper(), "w" if k.isupper() else "b")
    return out


HOOK = parse("Kg1 Qd1 Rf1 Ra1 Nf3 Bc4 Pa2 Pb2 Pc2 Pf2 Pg2 Ph2 Pd4 Pe4 "
             "kg8 qd8 rf8 ra8 nc6 pa7 pb7 pc7 pf7 pg7 ph7 pd6 pe5")
LETTER = {"K": "R", "Q": "D", "R": "T", "B": "A", "N": "C", "P": ""}   # iniciales en español


class Board:
    def __init__(self, x0, y0, size):
        self.x0, self.y0, self.s = x0, y0, size
        self.q = size / 8

    def c(self, name):
        f, r = sq(name) if isinstance(name, str) else name
        return self.x0 + (f + 0.5) * self.q, self.y0 + (7 - r + 0.5) * self.q

    def draw(self, P, a=1.0, dashed=0.0):
        if a <= 0: return
        q = self.q
        with P.layer(a):
            for f in range(8):
                for r in range(8):
                    x = self.x0 + f * q; y = self.y0 + (7 - r) * q
                    P.rect(x, y, x + q, y + q, LIGHT if (f + r) % 2 else DARK, 1 - 0.75 * dashed)
            if dashed > 0:
                p = paint(L.GRAY, dashed, 2.5)
                p.setPathEffect(skia.DashPathEffect.Make([10, 9], 0))
                for k in range(9):
                    P.c.drawLine(self.x0 + k * q, self.y0, self.x0 + k * q, self.y0 + self.s, p)
                    P.c.drawLine(self.x0, self.y0 + k * q, self.x0 + self.s, self.y0 + k * q, p)
            P.rect(self.x0, self.y0, self.x0 + self.s, self.y0 + self.s, L.LINE, 1 - dashed, stroke=3)

    def mark(self, P, name, rgb, a):
        if a <= 0: return
        x, y = self.c(name); h = self.q / 2
        P.rect(x - h, y - h, x + h, y + h, rgb, 0.28 * a)
        P.rect(x - h + 2, y - h + 2, x + h - 2, y + h - 2, rgb, a, stroke=4)

    def dot(self, P, name, rgb, a):
        if a <= 0: return
        x, y = self.c(name)
        P.circle(x, y, self.q * 0.13, rgb, a)


def piece(P, x, y, q, kind, color, a=1.0, ghost=0.0, s=1.0):
    if a <= 0: return
    pawn = kind == "P"
    r = q * (0.25 if pawn else 0.37) * s
    if ghost > 0:
        P.circle(x, y, r * 1.35, L.RED, 0.25 * a * ghost, blur=r * 0.5)
        P.circle(x, y, r, L.BG, 0.7 * a)
        p = paint(L.RED, a, max(3, q * 0.05))
        p.setPathEffect(skia.DashPathEffect.Make([q * 0.11, q * 0.07], 0))
        P.c.drawCircle(x, y, r, p)
        P.text(LETTER[kind], x, y + r * 0.42, r * 1.15, L.RED, a, face=C.FONT_BLACK)
        return
    if color == "w":
        P.circle(x, y, r, L.FG, a)
        if not pawn:
            P.text(LETTER[kind], x, y + r * 0.42, r * 1.15, L.BG, a, face=C.FONT_BLACK)
    else:
        P.circle(x, y, r, L.BG, a)
        P.circle(x, y, r, L.FG, a, stroke=max(2.5, q * 0.045))
        if not pawn:
            P.text(LETTER[kind], x, y + r * 0.42, r * 1.15, L.FG, a, face=C.FONT_BLACK)


def pieces(P, B, pos, a=1.0, skip=(), alpha=None):
    for name, (k, col) in pos.items():
        if name in skip: continue
        x, y = B.c(name)
        piece(P, x, y, B.q, k, col, a * (alpha(name) if alpha else 1.0))


def eye(P, x, y, s, a, slash=0.0):
    if a <= 0: return
    with P.layer(a), P.transform(x, y, s, cx=0, cy=0):
        pth = skia.Path(); pth.moveTo(-150, 0); pth.quadTo(0, -120, 150, 0); pth.quadTo(0, 120, -150, 0); pth.close()
        P.c.drawPath(pth, paint(L.BG, 1)); P.c.drawPath(pth, paint(L.FG, 1, 8))
        P.circle(0, 0, 48, L.FG, 1); P.circle(0, 0, 20, L.BG, 1)
        if slash > 0:
            P.line(-150, -110, lerp(-150, 150, slash), lerp(-110, 110, slash), L.BG, 1, w=26)
            P.line(-150, -110, lerp(-150, 150, slash), lerp(-110, 110, slash), L.RED, 1, w=12)


def check(P, x, y, s, rgb, a):
    if a <= 0: return
    P.line(x - 14 * s, y, x - 4 * s, y + 11 * s, rgb, a, w=6 * s)
    P.line(x - 4 * s, y + 11 * s, x + 16 * s, y - 13 * s, rgb, a, w=6 * s)


def cross(P, x, y, s, rgb, a):
    if a <= 0: return
    P.line(x - 12 * s, y - 12 * s, x + 12 * s, y + 12 * s, rgb, a, w=6 * s)
    P.line(x + 12 * s, y - 12 * s, x - 12 * s, y + 12 * s, rgb, a, w=6 * s)


def slide(B, a_sq, b_sq, f):
    (x0, y0), (x1, y1) = B.c(a_sq), B.c(b_sq)
    f = in_out_cubic(clamp(f))
    return lerp(x0, x1, f), lerp(y0, y1, f)


BIG = Board(160, 520, 760)          # tablero principal (y 520–1280)
MOVES = ["1. e4   e5", "2. Cf3   Cc6", "3. Ac4   Ac5", "4. d4   exd4", "5. 0-0   d6", "6. ...   ?"]


# =============================================================== escenas
def hook_board(P, t, a, closing=False):
    """Tablero principal: gancho (alfil fantasma), reglas y cierre."""
    if a <= 0: return
    c = CUE
    with P.layer(a):
        blind = prog(t, c["ciegas2"] - 0.2, c["ciegas2"] + 0.5) * (1 - prog(t, c["piezas2"] - 0.1, c["piezas2"] + 0.5)) \
            if closing else 0.0
        BIG.draw(P, 1, dashed=blind)
        # reglas: diagonales del alfil blanco de c4
        da = window(t, c["claras"] - 0.15, c["iaq"] + 0.2, 0.35, 0.3)
        if da > 0:
            BIG.mark(P, "c4", L.FG, da)
            for i, s in enumerate(["b5", "a6", "d5", "e6", "f7", "b3", "d3", "e2"]):
                BIG.dot(P, s, L.FG, da * clamp((t - c["claras"]) * 4 - i * 0.25))
        pieces(P, BIG, HOOK, 1 - 0.6 * blind)
        # alfil fantasma: aparece en a5 y se desliza hasta d2
        if closing:
            ga = prog(t, c["c0"] - 0.1, c["c0"] + 0.4)
            gf = 1.0
        else:
            ga = (0.7 + 0.3 * prog(t, c["alfil"] - 0.1, c["alfil"] + 0.35)) * (1 - prog(t, c["r0"] - 0.1, c["r0"] + 0.3))
            gf = prog(t, c["noexiste"] - 0.1, c["noexiste"] + 0.9, smooth)
        if ga > 0:
            x, y = slide(BIG, "a5", "d2", gf)
            if gf > 0.02:
                (xa, ya) = BIG.c("a5")
                P.line(xa, ya, x, y, L.RED, 0.45 * ga, w=5)
            piece(P, x, y, BIG.q, "B", "b", ga, ghost=1.0, s=1 + 0.12 * pulse(t, c["noexiste"] + 0.8, 0.5))
        if not closing:
            P.pill("jugada ilegal", 540, 470, 38, L.RED, window(t, c["noexiste"] + 0.5, c["r0"] + 0.1, 0.3, 0.3),
                   fill_a=0.12)
            q = window(t, c["trampa"] - 0.25, c["r0"] + 0.1, 0.3, 0.3)
            if q > 0:
                P.text("?", 540, 960 + 6 * math.sin(t * 3), 230, L.RED, q, face=C.FONT_BLACK, shadow=True)
            # reglas: programa que siempre las cumple
            pa = window(t, c["programa"] - 0.15, c["iaq"] + 0.1, 0.3, 0.3)
            if pa > 0:
                P.pill("programa de ajedrez", 470, 470, 32, L.FG, pa, fill_a=0.06)
                check(P, 735, 468, 1.3, L.FG, pa * prog(t, c["siempre"] - 0.1, c["siempre"] + 0.3))
            q2 = window(t, c["iaq"] - 0.2, c["t0"] + 0.1, 0.3, 0.3)
            if q2 > 0:
                P.pill("IA", 540, 900, 60, L.RED, q2, fill_a=0.15)
                P.text("?", 540, 1110 + 6 * math.sin(t * 3), 150, L.RED, q2, face=C.FONT_BLACK, shadow=True)
        else:
            P.pill("a ciegas", 540, 470, 38, L.RED, prog(t, c["ciegas2"] - 0.1, c["ciegas2"] + 0.3), fill_a=0.12)


def text_scene(P, t, a):
    """No ve el tablero: recibe una lista de jugadas."""
    if a <= 0: return
    c = CUE
    with P.layer(a):
        # tablero que se encoge y se tacha
        sh = prog(t, c["t0"], c["t0"] + 0.6)
        out = prog(t, c["texto"] - 0.2, c["texto"] + 0.4)
        if out < 1:
            s = lerp(1.0, 0.6, sh)
            with P.layer(1 - out), P.transform(0, 0, s, cx=540, cy=880):
                BIG.draw(P, 0.6)
                pieces(P, BIG, HOOK, 0.45)
            eye(P, 540, 880, 0.9, (1 - out) * prog(t, c["t0"] + 0.1, c["t0"] + 0.5, out_back),
                slash=prog(t, c["tablero"] - 0.05, c["tablero"] + 0.35))
        # chat con la lista de jugadas
        if out > 0:
            with P.layer(out):
                X0, Y0, X1, Y1 = 170, 540, 910, 1260
                P.rect(X0, Y0, X1, Y1, L.CARD, 0.85, radius=34)
                P.rect(X0, Y0, X1, Y1, L.LINE, 1, stroke=3, radius=34)
                P.text("lo que recibe ChatGPT", 540, Y0 + 66, 32, L.GRAY, 1, face=C.FONT_SEMI)
                n = (t - c["texto"]) / 0.55
                for i, m in enumerate(MOVES):
                    f = clamp(n - i)
                    if f <= 0: continue
                    y = Y0 + 160 + i * 98
                    last = i == len(MOVES) - 1
                    P.text(m, 250 + 18 * (1 - out_cubic(f)), y, 52, L.RED if last else L.FG, out_cubic(f),
                           face=C.FONT_BOLD, align="left")
                P.pill("solo texto", 540, Y1 - 46, 32, L.RED, prog(t, c["lista"] - 0.1, c["lista"] + 0.3), fill_a=0.1)


SEQ = [("e2", "e4", "P", "w"), ("e7", "e5", "P", "b"), ("g1", "f3", "N", "w"), ("b8", "c6", "N", "b"),
       ("f1", "c4", "B", "w"), ("f8", "c5", "B", "b")]
START = parse("Ke1 Qd1 Ra1 Rh1 Bc1 Bf1 Nb1 Ng1 Pa2 Pb2 Pc2 Pd2 Pe2 Pf2 Pg2 Ph2 "
              "ke8 qd8 ra8 rh8 bc8 bf8 nb8 ng8 pa7 pb7 pc7 pd7 pe7 pf7 pg7 ph7")


def blind_scene(P, t, a):
    """Lista a la izquierda; tablero imaginado (punteado) que se arma jugada a jugada."""
    if a <= 0: return
    c = CUE
    B = Board(430, 620, 560)
    with P.layer(a):
        # lista
        k = clamp((t - c["imaginar"]) / ((c["memoria"] + 0.8 - c["imaginar"]) / 6.0), 0, 6)   # jugadas aplicadas
        for i, (fr, to, kind, col) in enumerate(SEQ):
            y = 690 + i * 92
            act = clamp(k - i)
            name = {"P": "", "N": "C", "B": "A"}[kind] + to
            P.text(f"{name}", 110, y, 46, L.RED if 0 < act < 1 else (L.FG if act >= 1 else L.DIM), 1,
                   face=C.FONT_BOLD, align="left")
        P.line(330, 640, 330, 1180, L.LINE, 1, w=3)
        # tablero imaginado
        wob = 3 * math.sin(t * 2.1)
        with P.transform(0, wob, 1.0):
            B.draw(P, 0.9, dashed=1.0)
            pos = dict(START)
            moving = None
            for i, (fr, to, kind, col) in enumerate(SEQ):
                f = clamp(k - i)
                if f <= 0: break
                if f >= 1:
                    pos.pop(fr, None); pos[to] = (kind, col)
                else:
                    pos.pop(fr, None); moving = (fr, to, kind, col, f)
            pieces(P, B, pos, 0.75)
            if moving:
                fr, to, kind, col, f = moving
                x, y = slide(B, fr, to, f)
                piece(P, x, y, B.q, kind, col, 1)
                B.mark(P, to, L.RED, 1 - f)
        # nube de pensamiento: "imagina"
        P.pill("imagina", 710, 560, 34, L.FG, prog(t, c["imaginar"] - 0.1, c["imaginar"] + 0.3), fill_a=0.06)
        P.pill("de memoria", 200, 1250, 32, L.GRAY, prog(t, c["memoria"] - 0.1, c["memoria"] + 0.3), fill_a=0.05)
        ca = prog(t, c["ciegas"] - 0.1, c["ciegas"] + 0.35, out_back)
        if ca > 0:
            P.pill("a ciegas", 710, 1250, 40, L.RED, clamp(ca), fill_a=0.12)


def learn_scene(P, t, a):
    """Adivinar la siguiente palabra; árbol de partidas que se abre."""
    if a <= 0: return
    c = CUE
    with P.layer(a):
        # fila de palabras: e4 e5 Cf3 → ?
        toks = ["e4", "e5", "Cf3", "Cc6"]
        ta = prog(t, c["leyendo"] - 0.2, c["leyendo"] + 0.4)
        nx = prog(t, c["despues"] - 0.1, c["despues"] + 0.3, out_back)
        xs = [190, 370, 560, 790]
        for i, s in enumerate(toks):
            f = clamp(ta * 1.4 - i * 0.12)
            if i == 3:
                q = 1 - clamp(nx * 2)
                P.pill("?", xs[i], 560, 46, L.RED, f * max(q, 0) if nx < 0.5 else 0, fill_a=0.12)
                if nx > 0:
                    P.pill(s, xs[i], 560, 46, L.RED, clamp(nx), fill_a=0.12)
            else:
                P.pill(s, xs[i], 560, 46, L.FG, f, fill_a=0.06)
            if i < 3:
                P.arrow(xs[i] + 62, 560, xs[i + 1] - 66, 560, L.GRAY, f, w=3, head=12)
        # árbol: tronco grueso (muchas partidas) que se abre en ramas cada vez más finas
        tr = prog(t, c["primeras"] - 0.2, c["primeras"] + 1.0, in_out_cubic)
        br = prog(t, c["nueva"] - 0.3, c["nueva"] + 1.2, in_out_cubic)
        cop = prog(t, c["copiar"] - 0.1, c["copiar"] + 0.4)
        top, lvl = 680, 120
        if tr > 0:
            P.c.drawLine(540, top, 540, lerp(top, top + lvl * 1.5, tr), paint(L.FG, 0.9, 34))
            P.pill("miles de partidas", 800, top + 70, 30, L.FG, prog(t, c["miles"] - 0.1, c["miles"] + 0.3), fill_a=0.06)
            check(P, 395, top + 70, 1.4, L.FG, prog(t, c["acierta"] - 0.1, c["acierta"] + 0.3))
        if br > 0:
            rnd = random.Random(5)
            nodes = [(540, top + lvl * 1.5)]
            for d in range(1, 4):
                nxt = []
                spread = 250 / (1.75 ** (d - 1))
                for (x, y) in nodes:
                    nb = 3
                    for j in range(nb):
                        x2 = x + (j - 1) * spread + rnd.uniform(-10, 10)
                        y2 = y + lvl
                        f = clamp(br * 3 - (d - 1))
                        if f > 0:
                            w = max(2, 20 / (2.2 ** d))
                            P.line(x, y, lerp(x, x2, f), lerp(y, y2, f), L.FG, 0.85 - 0.18 * d, w=w)
                        nxt.append((x2, y2))
                nodes = nxt
            if cop > 0:
                x, y = nodes[10]
                P.circle(x, y, 16, L.RED, cop); P.circle(x, y, 34 * cop, L.RED, 0.5 * cop, stroke=3)
                P.pill("posición nueva", 540, 1270, 36, L.RED, cop, fill_a=0.12)


ERR0 = parse("Kg1 Rf1 Nf3 Pd4 Pf2 Pg2 Ph2 kg8 qd8 bc5 pd6 pf7 pg7 ph7")


def error_scene(P, t, a):
    """Tablero real vs. tablero imaginado: el alfil capturado sigue en la cabeza."""
    if a <= 0: return
    c = CUE
    R = Board(70, 640, 440)
    I = Board(570, 640, 440)
    cap = prog(t, c["capturado"] - 0.3, c["capturado"] + 0.5, smooth)      # d4xc5 en ambos? solo en el real
    arr = prog(t, c["arrastra"] - 0.2, c["arrastra"] + 0.8, smooth)      # el peón también "falta" en la cabeza
    gh = prog(t, c["fantasma"] - 0.6, c["fantasma"] + 0.4, smooth)       # el alfil imaginado se mueve a f2
    with P.layer(a):
        P.pill("tablero real", 290, 580, 30, L.FG, 1, fill_a=0.06)
        P.pill("lo que imagina", 790, 580, 30, L.RED, 1, fill_a=0.1)
        R.draw(P, 1); I.draw(P, 1, dashed=1.0)
        # --- real: el peón de d4 captura el alfil de c5
        real = dict(ERR0); real.pop("d4"); real.pop("c5")
        pieces(P, R, real)
        if cap < 1:
            piece(P, *R.c("c5"), R.q, "B", "b", 1 - cap)
        x, y = slide(R, "d4", "c5", cap)
        piece(P, x, y, R.q, "P", "w", 1)
        if cap > 0:
            R.mark(P, "c5", L.RED, window(t, c["capturado"] - 0.1, c["capturado"] + 1.3, 0.2, 0.5))
        # fantasma en el real
        if gh > 0:
            piece(P, *R.c("f2"), R.q, "B", "b", gh, ghost=1.0)
        # --- imaginado: no registra la captura
        img = dict(ERR0); img.pop("c5")
        pieces(P, I, img, 0.8)
        bx, by = slide(I, "c5", "f2", gh)
        piece(P, bx, by, I.q, "B", "b", 0.95)
        # diferencias acumuladas
        da = prog(t, c["capturado"] + 0.4, c["capturado"] + 0.8)
        I.mark(P, "c5", L.RED, da * (1 - gh))
        I.mark(P, "d4", L.RED, arr)
        I.mark(P, "c5" if gh < 0.5 else "f2", L.RED, 0)
        n = int(da > 0.5) + int(arr > 0.5)
        if n:
            P.pill(f"{n} error" + ("es" if n > 1 else ""), 790, 1150, 34, L.RED, min(da, 1) * (1 - gh * 0.0), fill_a=0.12)
        P.pill("pieza fantasma", 290, 1150, 36, L.RED, prog(t, c["fantasma"] - 0.1, c["fantasma"] + 0.3), fill_a=0.12)


def fix_scene(P, t, a):
    """Seguimiento del estado; mostrarle el tablero o un programa que revisa."""
    if a <= 0: return
    c = CUE
    with P.layer(a):
        st = prog(t, c["s0"], c["s0"] + 0.5)
        P.pill("seguimiento del estado", 540, 560, 44, L.RED, prog(t, c["seguimiento"] - 0.1, c["seguimiento"] + 0.3),
               fill_a=0.12)
        # izquierda: tablero que se le muestra
        B = Board(110, 700, 380)
        ba = prog(t, c["tablero2"] - 0.3, c["tablero2"] + 0.3)
        if st > 0:
            with P.layer(st):
                B.draw(P, 1)
                pieces(P, B, HOOK, 1)
                # estado actualizado: cada cambio se refleja
                k = int((t - c["s0"]) * 1.5) % 4
                B.mark(P, ["f3", "e4", "d6", "c6"][k], L.FG, 0.6 * (1 - ba))
        # flecha hacia el chat
        if ba > 0:
            P.arrow(510, 890, 610, 890, L.FG, ba, w=5, head=18)
            P.rect(640, 800, 980, 980, L.CARD, ba, radius=30)
            P.rect(640, 800, 980, 980, L.FG, ba, stroke=3, radius=30)
            P.text("ChatGPT", 810, 905, 40, L.FG, ba, face=C.FONT_BOLD)
            check(P, 810, 1040, 1.6, L.FG, ba * prog(t, c["tablero2"] + 0.2, c["tablero2"] + 0.5))
        # abajo: un programa revisa cada jugada
        ra = prog(t, c["revisa"] - 0.3, c["revisa"] + 0.3)
        if ra > 0:
            rows = [("Cf3", True), ("Ac4", True), ("Aa5–d2", False)]
            for i, (m, ok) in enumerate(rows):
                f = clamp((t - c["revisa"] + 0.2) * 3 - i * 0.6)
                if f <= 0: continue
                x = 230 + i * 310
                P.pill(m, x, 1210, 36, L.FG if ok else L.RED, f, fill_a=0.06 if ok else 0.12)
                (check if ok else cross)(P, x, 1140, 1.3, L.FG if ok else L.RED, f)


# =============================================================== setup
def setup(tl, data, episode):
    global TL, EP, CHUNKS, CUE
    TL, EP = tl, episode
    c = {}
    c["alfil"] = T("hook", "alfil"); c["noexiste"] = T("hook", "existe"); c["trampa"] = T("hook", "trampa")
    c["r0"] = T("reglas"); c["claras"] = T("reglas", "clarísimas"); c["programa"] = T("reglas", "programa")
    c["siempre"] = T("reglas", "cumple"); c["iaq"] = T("reglas", "IA")
    c["t0"] = T("texto"); c["tablero"] = T("texto", "tablero"); c["texto"] = T("texto", "recibe")
    c["lista"] = T("texto", "lista")
    c["b0"] = T("ciegas"); c["imaginar"] = T("ciegas", "imaginar"); c["memoria"] = T("ciegas", "memoria")
    c["ciegas"] = T("ciegas", "ciegas")
    c["a0"] = T("aprende"); c["leyendo"] = T("aprende", "aprendió"); c["despues"] = T("aprende", "después")
    c["primeras"] = T("aprende", "primeras"); c["miles"] = T("aprende", "miles"); c["acierta"] = T("aprende", "acierta")
    c["nueva"] = T("aprende", "nueva"); c["copiar"] = T("aprende", "copiar")
    c["e0"] = T("error"); c["capturado"] = T("error", "capturado"); c["arrastra"] = T("error", "arrastra")
    c["fantasma"] = T("error", "fantasma")
    c["s0"] = T("solucion"); c["seguimiento"] = T("solucion", "seguimiento"); c["tablero2"] = T("solucion", "tablero")
    c["revisa"] = T("solucion", "revisa")
    c["c0"] = T("cierre"); c["ciegas2"] = T("cierre", "ciegas"); c["piezas2"] = T("cierre", "piezas")
    c["end"] = tl.duration
    CUE = c
    CHUNKS = tl.chunks(SUB.measure, max_words=4)


def scene_alpha(t):
    c = CUE
    return {
        "hook": window(t, -1, c["t0"] + 0.15, 0.01, FADE),
        "text": window(t, c["t0"] - 0.15, c["b0"] + 0.15, FADE, FADE),
        "blind": window(t, c["b0"] - 0.15, c["a0"] + 0.15, FADE, FADE),
        "learn": window(t, c["a0"] - 0.15, c["e0"] + 0.15, FADE, FADE),
        "error": window(t, c["e0"] - 0.15, c["s0"] + 0.15, FADE, FADE),
        "fix": window(t, c["s0"] - 0.15, c["c0"] + 0.15, FADE, FADE),
        "close": window(t, c["c0"] - 0.15, c["end"] + 1, FADE, 0.01),
    }


def compose(P, t):
    al = scene_alpha(t)
    hook_board(P, t, al["hook"])
    text_scene(P, t, al["text"])
    blind_scene(P, t, al["blind"])
    learn_scene(P, t, al["learn"])
    error_scene(P, t, al["error"])
    fix_scene(P, t, al["fix"])
    hook_board(P, t, al["close"], closing=True)


def draw_frame(P, t):
    c = CUE
    glow = 0.4 * pulse(t, c["noexiste"] - 0.1, 1.0) + 0.5 * pulse(t, c["tablero"] - 0.1, 1.2) \
        + 0.5 * pulse(t, c["fantasma"] - 0.1, 1.2)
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
    with P.transform(0, 170, 0.9, cx=540, cy=900):
        BIG.draw(P, 1)
        pieces(P, BIG, HOOK, 1)
        (xa, ya), (x, y) = BIG.c("a5"), BIG.c("d2")
        P.line(xa, ya, x, y, L.RED, 0.5, w=5)
        piece(P, x, y, BIG.q, "B", "b", 1, ghost=1.0)
        P.pill("jugada ilegal", 540, 470, 38, L.RED, 1, fill_a=0.12)
    COVER = False
    l1, l2 = "¿POR QUÉ CHATGPT", "HACE TRAMPA?"
    s1 = min(90, 90 * 940 / P.text_width(l1, 90, C.FONT_BLACK))
    s2 = min(116, 116 * 940 / P.text_width(l2, 116, C.FONT_BLACK))
    P.text(l1, 540, 470, s1, L.FG, 1, face=C.FONT_BLACK)
    P.text(l2, 540, 595, s2, L.RED, 1, face=C.FONT_BLACK)
    L.vignette(P, 0.4)
    header(P)


def sfx_cues(tl):
    c = CUE
    return [(c["alfil"], "pop_low", 0.4), (c["noexiste"] + 0.8, "thump", 0.45), (c["trampa"], "tick", 0.3),
            (c["r0"], "whoosh", 0.3), (c["siempre"], "ding", 0.3), (c["iaq"], "tick", 0.3),
            (c["t0"], "whoosh", 0.3), (c["tablero"], "thump", 0.4), (c["texto"], "pop", 0.3),
            (c["b0"], "whoosh", 0.3), (c["ciegas"], "ding", 0.4),
            (c["a0"], "whoosh", 0.3), (c["despues"], "pop", 0.3), (c["nueva"], "riser", 0.3), (c["copiar"], "pop_low", 0.35),
            (c["e0"], "whoosh", 0.3), (c["capturado"], "thump", 0.4), (c["fantasma"], "ding", 0.5),
            (c["s0"], "whoosh", 0.3), (c["seguimiento"], "ding", 0.35), (c["revisa"], "tick", 0.3),
            (c["c0"], "whoosh_down", 0.3), (c["piezas2"], "swell", 0.35)]


def music_kw(tl):
    c = CUE
    return {"arp_from": c["b0"], "pulse": (c["e0"], c["c0"]), "quiet": [(c["t0"], c["b0"] - 0.3)]}
