"""Juego 05 · Píxel a píxel: ¿qué dibujo es? — python build.py [--stills hoja.png]"""
import json, subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE.parents[1])]
from PIL import Image
from reelforge import bits as B
D = json.load(open(HERE / "resultados.json")); R = D["rondas"]; NOM = D["nombres"]; DIB = D["dibujos"]; TIL = dict(arbol="ÁRBOL", buho="BÚHO")
C, X0, Y0 = 10, 55, 110; K0, K1, T_V, P = 6, 150, 5.2, 1.7   # píxeles a la vista al partir y al final, duración y curva de la ronda
INTRO = [1.3, .5, .5]; VER = 2.1; INI = []; t = 0.
for i in INTRO: INI.append(t); t += i + T_V + VER
T_AP = t; T_CTA = T_AP + 4.4; DUR = T_CTA + 2.8
VA = [a + i for a, i in zip(INI, INTRO)]; FIN = [v + T_V for v in VA]
def vistos(u): return K0 if u <= 0 else min(K1, int(K0 + (K1 - K0) * (u / T_V) ** P))
def cuando(n): return T_V * (max(0, n - K0) / (K1 - K0)) ** (1 / P)   # segundo de la ronda en que se ven n píxeles
AVISA = [v + cuando(r["avisa"]) for v, r in zip(VA, R)]; assert all(r["dice"] == r["correcta"] for r in R)
LOGO = Image.open(HERE.parents[1] / "assets/marca/logo_blanco.png").convert("RGBA"); LOGO = LOGO.resize((round(LOGO.width * 11 / LOGO.height), 11), Image.LANCZOS)
AC = [(n, D["practica"][n]) for n in ("0", "10000", "100000", "1000000")]
def nombre(k): return TIL.get(NOM[k], NOM[k].upper())


def dibujo(b, r, n, rgb):
    s = DIB[4 * r["grupo"] + r["correcta"]]; b.frame(X0 - 3, Y0 - 3, X0 + 163, Y0 + 163, B.DIM)
    for j, p in enumerate(r["orden"]):
        y, x = divmod(p, 16); on = 2 <= x < 14 and 2 <= y < 14 and s[y - 2][x - 2] == "#"; X, Y = X0 + x * C, Y0 + y * C
        if j < n: b.rect(X, Y, X + 10, Y + 10, rgb if on else (52, 52, 52) if n < 256 else (24, 24, 24))
        else: b.rect(X + 4, Y + 4, X + 6, Y + 6, (52, 52, 52))


def opciones(b, r, rev, bl):
    for i in range(4):
        x = 31 + 56 * i; y = 284; ok = rev and i == r["correcta"]; col = B.FG if not rev else B.GRN if ok else B.DIM
        b.frame(x - 4, y - 4, x + 44, y + 52, (B.FG if bl else B.GRN) if ok else B.DIM, 2 if ok else 1)
        b.sprite(DIB[4 * r["grupo"] + i], x + 2, y, {"#": col}, 3); b.text(str(i + 1), x + 21, y + 41, B.DIM if rev and not ok else B.GRN if ok else B.RED)


def barras(b, s):
    b.text("ACIERTOS VIENDO SOLO", 135, 116); b.text("1 DE CADA 10 PÍXELES", 135, 132)
    for j, (n, a) in enumerate(AC):
        t0 = .3 + .6 * j; y = 162 + 44 * j
        if s < t0: continue
        q = min(1, (s - t0) / .5); c = B.BLUE if j == 3 else B.FG
        b.text("SIN PRACTICAR" if n == "0" else f"{int(n):,} VISTOS".replace(",", "."), 24, y, B.GRAY, align="l"); b.rect(24, y + 13, 246, y + 27, (34, 34, 34)); b.rect(24, y + 13, 25 + 221 * a / 100 * q, y + 27, c); b.text(f"{round(a * q)}%", 246, y - 1, c, align="r")


def draw(t):
    b = B.Bits(); bl = int(t * 4) % 2 == 0; b.im.paste(LOGO, (16, 63), LOGO); b.text("stheq.ia", 20 + LOGO.width, 65, align="l"); b.text("JUEGO 05", 254, 65, B.GRAY, align="r")
    tit, col = "¿QUÉ DIBUJO ES?", B.FG
    if T_AP <= t < T_CTA: tit, col = "¿CÓMO APRENDIÓ?", B.BLUE; barras(b, t - T_AP); L = [("PARTIÓ SIN SABER NADA", B.FG), ("MIRÓ DIBUJOS TAPADOS", B.FG)]
    else:
        k = min(2, sum(t >= i for i in INI) - 1); r = R[k]; rev = t >= FIN[k]; n = 256 if rev else vistos(t - VA[k])
        dibujo(b, r, n, B.GRN if rev else B.FG); opciones(b, r, rev, int(t * 6) % 2 == 0)
        if t >= T_CTA: tit = "¿LE GANASTE?"; L = [("COMENTA CUÁNTAS VECES:", B.FG), ("0, 1, 2 O 3", B.RED if bl else B.FG)]
        elif rev: tit, col = f"¡{nombre(4 * r['grupo'] + r['correcta'])}!", B.GRN; L = [(f"LA IA LO SUPO CON {r['avisa']}", B.BLUE), ("DE LOS 256 PÍXELES", B.BLUE)]
        elif t >= AVISA[k]: L = [("¡LA IA YA LO SABE!", B.BLUE if bl or t - AVISA[k] > 1 else B.FG), ("¿Y TÚ?", B.FG)]
        else: L = [(f"RONDA {k + 1} DE 3", B.GRAY), ("ELIGE ANTES QUE LA IA", B.RED if bl else B.FG)]
    b.text(tit, 135, 86, col, 2)
    for j, l in enumerate(L): b.text(l[0], 135, 350 + 16 * j, l[1])
    return b


def cover():
    b = draw(VA[2] + 2.0); b.rect(0, 340, B.W, 400, B.BG); b.text("¿LO VES ANTES", 135, 348, B.RED, 2); b.text("QUE LA IA?", 135, 372, B.RED, 2); return b


if __name__ == "__main__":
    print("duración", round(DUR, 1), "avisa", [round(a, 1) for a in AVISA], "se destapa", [round(f, 1) for f in FIN]); out = HERE / "output"; out.mkdir(exist_ok=True); f = out / "juego05_pixeles_ia.mp4"
    if "--stills" in sys.argv:
        ts = [0, 2.5, AVISA[0] + .2, FIN[0] - .05, FIN[0] + .5, INI[1] + .2, AVISA[1] - .05, FIN[1] - .05, FIN[1] + .5, VA[2] + 1, AVISA[2] + .2, FIN[2] - .05, FIN[2] + 1, T_AP + 1.2, T_AP + 3.6, T_CTA + 1, DUR - .02]; s = Image.new("RGB", (270 * 6, 1440))
        for j, im in enumerate([draw(t).im for t in ts] + [cover().im]): s.paste(im, (j % 6 * 270, j // 6 * 480))
        s.save(sys.argv[-1]); sys.exit()
    cover().big().save(out / "portada.png"); cues = [(0, "go", .6), (T_CTA, "sel")] + [(a, "sel", 1.3) for a in AVISA] + [(x, "win" if i == 2 else "coin") for i, x in enumerate(FIN)] + [(x, "go", .5) for x in INI[1:]] + [(T_AP + .3 + .6 * j, "blip") for j in range(4)]
    cues += [(v + cuando(n), "blip", .3) for v in VA for n in range(K0 + 6, K1, 9)]
    B.render(draw, DUR, f, cues, fast=(VA[2], FIN[2])); g = out / "_tmp.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(f), "-c:v", "copy", "-af", "volume=-0.7dB,aresample=192000,alimiter=limit=0.72:level=false:attack=2:release=40,aresample=48000", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(g)], check=True); g.replace(f)
