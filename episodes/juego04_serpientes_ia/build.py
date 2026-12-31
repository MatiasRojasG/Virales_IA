"""Juego 04 · Cuatro serpientes: ¿cuál es la IA? — python build.py [--stills hoja.png]"""
import json, subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE.parents[1])]
from PIL import Image
from reelforge import bits as B
D = json.load(open(HERE / "resultados.json")); P = D["partidas"]; N, C = 10, 10
ORD = ["directo", "ia", "zigzag", "azar"]; COL = [B.FG, B.BLUE, B.YEL, B.GRN]; QUE = ["DIRECTO", "¡LA IA!", "ZIGZAG", "AZAR"]; OSC = [(120, 120, 120), (30, 74, 122), (122, 98, 26), (36, 96, 46)]
POS = [(26, 118), (144, 118), (26, 233), (144, 233)]; IA = ORD.index("ia") + 1; ultimo = max(range(4), key=lambda i: P[ORD[i]]["come"]); assert ultimo + 1 == IA
V0, V1, T_EL, RAMPA = 8, 32, 6.6, 1.5                   # pasos por segundo: lento para elegir, rápido después


def pasos(t):
    if t < T_EL: return V0 * t
    u = t - T_EL; r = min(u, RAMPA); return V0 * T_EL + V0 * u + (V1 - V0) * (r * r / 2 / RAMPA + max(0, u - RAMPA))
def cuando(n):                                          # segundo en que se da el paso n
    a, b = 0., 60.
    for _ in range(40): m = (a + b) / 2; a, b = (m, b) if pasos(m) < n else (a, m)
    return b


T_FIN = cuando(D["tope"]); T_REV = T_FIN + 1.6; T_AP = T_REV + 3.4; T_CTA = T_AP + 4.2; DUR = T_CTA + 2.6
MUERE = {i: cuando(P[k]["pasos"]) for i, k in enumerate(ORD) if not P[k]["vive"]}
LOGO = Image.open(HERE.parents[1] / "assets/marca/logo_blanco.png").convert("RGBA"); LOGO = LOGO.resize((round(LOGO.width * 11 / LOGO.height), 11), Image.LANCZOS)
AC = [(n, D["practica"][n]) for n in ("0", "100", "2000", "20000")]


def tablero(b, i, t, fin=False):
    x0, y0 = POS[i]; h = P[ORD[i]]["hist"]; k = min(int(pasos(t)), D["tope"]); c, f, n = h[min(k, len(h) - 1)]; muerta = i in MUERE and t >= MUERE[i]
    rev = t >= T_REV; gana = rev and i + 1 == IA; bl = int(t * 6) % 2 == 0; ap = muerta or (rev and not gana); col = OSC[i] if ap else COL[i]
    b.rect(x0, y0, x0 + 100, y0 + 100, (22, 22, 22)); b.frame(x0 - 2, y0 - 2, x0 + 102, y0 + 102, (B.FG if bl else COL[i]) if gana else B.DIM, 2 if gana else 1)
    if f and not ap: b.rect(x0 + f[0] * C + 2, y0 + f[1] * C + 2, x0 + f[0] * C + 8, y0 + f[1] * C + 8, B.RED)
    for j, (x, y) in enumerate(c):
        X, Y = x0 + x * C, y0 + y * C; b.rect(X + 1, Y + 1, X + 9, Y + 9, col)
        if j + 1 < len(c):                              # une cada tramo con el siguiente
            u, v = c[j + 1]; b.rect(X + 1 + 5 * (u - x), Y + 1 + 5 * (v - y), X + 9 + 5 * (u - x), Y + 9 + 5 * (v - y), col)
    X, Y = x0 + c[0][0] * C, y0 + c[0][1] * C; b.rect(X + 3, Y + 3, X + 7, Y + 7, B.RED if muerta else B.BG)
    if rev:
        b.rect(x0 + 8, y0 + 53, x0 + 92, y0 + 93, B.BG); b.text(QUE[i], x0 + 51, y0 + 60, COL[i]); b.text(f"COMIÓ {n}", x0 + 51, y0 + 78, B.FG if gana else B.GRAY); return
    b.rect(x0, y0, x0 + 18, y0 + 20, B.BG); b.text(str(i + 1), x0 + 9, y0 + 2, COL[i], 2)
    s = str(n); b.rect(x0 + 100 - 8 * len(s) - 3, y0, x0 + 100, y0 + 11, B.BG); b.text(s, x0 + 100, y0 + 2, B.FG, align="r")
    if muerta: b.rect(x0 + 18, y0 + 42, x0 + 82, y0 + 58, B.BG); b.text("¡CHOCÓ!", x0 + 51, y0 + 46, B.RED)


def barras(b, s):
    b.text("COMIDAS POR PARTIDA", 24, 118, B.FG, align="l")
    for j, (n, a) in enumerate(AC):
        t0 = .3 + .6 * j; y = 142 + 46 * j
        if s < t0: continue
        q = min(1, (s - t0) / .5); c = B.BLUE if j == 3 else B.FG
        b.text("SIN PRACTICAR" if n == "0" else f"{int(n):,} PARTIDAS".replace(",", "."), 24, y, B.GRAY, align="l"); b.rect(24, y + 13, 246, y + 27, (34, 34, 34)); b.rect(24, y + 13, 25 + 221 * a / 40 * q, y + 27, c)
        b.text(str(round(a * q)), 246, y - 1, c, align="r")


def draw(t):
    b = B.Bits(); bl = int(t * 4) % 2 == 0; b.im.paste(LOGO, (16, 63), LOGO); b.text("stheq.ia", 20 + LOGO.width, 65, align="l"); b.text("JUEGO 04", 254, 65, B.GRAY, align="r")
    tit, col, cd = "¿CUÁL ES LA IA?", B.FG, None; hoy = {i: t - m for i, m in MUERE.items() if 0 <= t - m < 1.7}
    if T_AP <= t < T_CTA:
        tit, col = "¿CÓMO APRENDIÓ?", B.BLUE; barras(b, t - T_AP); L = [("JUGÓ SOLA, UNA Y OTRA VEZ", B.FG), ("PREMIO: COMER", B.GRN) if t - T_AP < 2.1 else ("CASTIGO: CHOCAR", B.RED)]
    else:
        for i in range(4): tablero(b, i, t)
        if t < T_EL - 3: L = [("4 SERPIENTES, UNA ES IA", B.FG), ("ELIGE: 1, 2, 3 O 4", B.RED if bl else B.FG)]
        elif t < T_EL: L = [("ELIGE ANTES DEL CERO", B.FG)]; cd = str(3 - int(t - T_EL + 3))
        elif hoy and t < T_FIN: i = max(hoy, key=lambda i: MUERE[i]); L = [(f"¡CHOCÓ LA {i + 1}!", B.RED), ("¿ERA LA TUYA?", B.FG)]
        elif t < T_FIN: L = [("NO VALE CAMBIARSE", B.FG), ("MÁS RÁPIDO...", B.GRAY)]
        elif t < T_REV: tit, col = "¡TIEMPO!", B.RED; L = [("LA IA ES LA...", B.FG)]
        elif t < T_AP: tit, col = f"¡ERA LA {IA}!", COL[IA - 1]; L = [("LAS OTRAS SIGUEN", B.FG), ("UNA REGLA FIJA", B.FG)]
        else: tit = "¿LA PILLASTE?"; L = [("COMENTA QUÉ NÚMERO", B.FG), ("ELEGISTE TÚ", B.RED if bl else B.FG)]
    b.text(tit, 135, 86, col, 2)
    for j, l in enumerate(L): b.text(l[0], 135, 346 + 16 * j, l[1])
    if cd: b.text(cd, 137, 364, B.RED, 4)
    return b


def cover():
    b = draw(3.4); b.rect(0, 340, B.W, 400, B.BG); b.text("UNA APRENDIÓ", 135, 348, B.RED, 2); b.text("SOLA", 135, 372, B.RED, 2); return b


if __name__ == "__main__":
    print("duración", round(DUR, 1), "fin", round(T_FIN, 1), "choques", {k + 1: round(v, 1) for k, v in MUERE.items()}); out = HERE / "output"; out.mkdir(exist_ok=True); f = out / "juego04_serpientes_ia.mp4"
    if "--stills" in sys.argv:
        ts = [0, 2, 4.2, 6.4, 8.5, 11] + [m + .5 for m in sorted(MUERE.values())] + [T_FIN - .1, T_FIN + .5, T_REV + .3, T_REV + 2, T_AP + 1.2, T_AP + 3.6, T_CTA + 1, DUR - .02]; s = Image.new("RGB", (270 * 6, 1440))
        for j, im in enumerate([draw(t).im for t in ts] + [cover().im]): s.paste(im, (j % 6 * 270, j // 6 * 480))
        s.save(sys.argv[-1]); sys.exit()
    cover().big().save(out / "portada.png"); cues = [(0, "go", .6), (T_EL, "go"), (T_FIN, "sel"), (T_REV, "win"), (T_CTA, "sel")] + [(T_EL - 3 + i, "blip", 1.3) for i in range(3)] + [(m, "low", 1.4) for m in MUERE.values()] + [(T_AP + .3 + .6 * j, "blip") for j in range(4)]
    h = P["ia"]["hist"]; cues += [(cuando(k), "blip", .45) for k in range(1, len(h)) if h[k][2] > h[k - 1][2]]      # todas suenan igual al comer: el sonido no delata a la IA
    for o in ("directo", "zigzag", "azar"): h = P[o]["hist"]; cues += [(cuando(k), "blip", .45) for k in range(1, len(h)) if h[k][2] > h[k - 1][2]]
    B.render(draw, DUR, f, cues, fast=(T_EL, T_FIN)); g = out / "_tmp.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(f), "-c:v", "copy", "-af", "volume=-0.7dB", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(g)], check=True); g.replace(f)
