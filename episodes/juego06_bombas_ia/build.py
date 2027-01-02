"""Juego 06 · Bombas escondidas: ¿cuál es segura? — python build.py [--stills hoja.png]"""
import json, subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE.parents[1])]
import numpy as np
from PIL import Image
from reelforge import bits as B
D = json.load(open(HERE / "resultados.json")); R = D["rondas"]; C, X0, Y0 = 42, 30, 114
PIENSA = [6.8, 5.2, 6.4]; DUDA = .9; VER = [1.9, 1.9, 3.0]; INI = []; t = 0.
for p, v in zip(PIENSA, VER): INI.append(t); t += p + DUDA + v
T_AP = t; T_CTA = T_AP + 4.2; DUR = T_CTA + 2.7
CERO = [a + p for a, p in zip(INI, PIENSA)]; ABRE = [c + DUDA for c in CERO]
CLAVE = [(14, "EL 0 NO TOCA NINGUNA"), (14, "ESE 1 YA TOCABA LA B"), (7, "EL 3 YA TENÍA SUS 3")]   # casilla que delata la respuesta
assert [r["ok"] for r in R] == [2, 3, 1] and [r["ia"] == r["ok"] for r in R] == [True, True, False] and [r["num"][c] for r, (c, _) in zip(R, CLAVE)] == [0, 1, 3]
LOGO = Image.open(HERE.parents[1] / "assets/marca/logo_blanco.png").convert("RGBA"); LOGO = LOGO.resize((round(LOGO.width * 11 / LOGO.height), 11), Image.LANCZOS)
AC = [(n, D["practica"][n]) for n in ("0", "10000", "100000", "1000000")]
BOMBA = ["........YY..", ".......#..Y.", "......#.....", "....####....", "..########..", ".##WW######.", ".#WW#######.", ".#W########.", ".##########.", "..########..", "...######...", "............"]


def casilla(b, r, i, rev, u, bl):
    x, y = X0 + i % 5 * C, Y0 + i // 5 * C; op = r["op"].index(i) if i in r["op"] else None
    if r["abierta"][i]: b.rect(x + 1, y + 1, x + C - 1, y + C - 1, (24, 24, 24)); n = r["num"][i]; b.text(str(n), x + 22, y + 14, (96, 96, 96) if n == 0 else B.FG, 2); return
    if rev and r["bombas"][i]:
        mia = op == r["ia"] - 1; b.rect(x + 1, y + 1, x + C - 1, y + C - 1, B.RED if mia and bl else (92, 22, 22) if op is not None else (40, 20, 20)); b.sprite(BOMBA, x + 9, y + 8, {"#": (0, 0, 0) if op is not None else (150, 150, 150), "W": B.FG, "Y": B.YEL}, 2)
    else:
        q = B.GRN if rev and op is not None else B.FG if op is not None else (84, 84, 84); lo = tuple(v * 6 // 10 for v in q)
        b.rect(x + 1, y + 1, x + C - 1, y + C - 1, lo); b.rect(x + 1, y + 1, x + C - 4, y + C - 4, q)
    if op is not None:
        if rev and r["bombas"][i]: b.text("ABCD"[op], x + 7, y + C - 11, B.FG)
        else: b.text("ABCD"[op], x + 21, y + 9, B.BG if rev else B.RED, 3)


def tablero(b, k, t, rev, duda, bl):
    r = R[k]; u = t - ABRE[k]; b.rect(X0 - 2, Y0 - 2, X0 + 5 * C + 2, Y0 + 5 * C + 2, B.DIM)
    for i in range(25): casilla(b, r, i, rev, u, bl)
    i = r["op"][r["ia"] - 1]; x, y = X0 + i % 5 * C, Y0 + i // 5 * C
    if duda and bl or (rev and r["ia"] == r["ok"]): b.frame(x - 1, y - 1, x + C + 1, y + C + 1, B.BLUE, 4)
    if rev and u > .7: i = CLAVE[k][0]; x, y = X0 + i % 5 * C, Y0 + i // 5 * C; b.frame(x, y, x + C, y + C, B.YEL, 3)
    if rev and r["ia"] != r["ok"] and u < .8:            # chispas de la explosión
        g = np.random.default_rng(3); i = r["op"][r["ia"] - 1]; cx, cy = X0 + i % 5 * C + 21, Y0 + i // 5 * C + 21
        for a, v, s in zip(g.uniform(0, 6.28, 44), g.uniform(30, 150, 44), g.integers(2, 7, 44)): X, Y = cx + np.cos(a) * v * u, cy + np.sin(a) * v * u; b.rect(X, Y, X + s, Y + s, B.YEL if s % 2 else B.RED)


def barras(b, s):
    b.text("ENCUENTRA LA SEGURA:", 24, 118, B.FG, align="l")
    for j, (n, a) in enumerate(AC):
        t0 = .3 + .6 * j; y = 144 + 46 * j
        if s < t0: continue
        q = min(1, (s - t0) / .5); c = B.BLUE if j == 3 else B.FG
        b.text("SIN PRACTICAR" if n == "0" else f"{int(n):,} TABLEROS".replace(",", "."), 24, y, B.GRAY, align="l"); b.rect(24, y + 13, 246, y + 27, (34, 34, 34)); b.rect(24, y + 13, 25 + 221 * a / 100 * q, y + 27, c); b.text(f"{round(a * q)}%", 246, y - 1, c, align="r")


def draw(t):
    b = B.Bits(); bl = int(t * 4) % 2 == 0; b.im.paste(LOGO, (16, 63), LOGO); b.text("stheq.ia", 20 + LOGO.width, 65, align="l"); b.text("JUEGO 06", 254, 65, B.GRAY, align="r")
    tit, col, cd = "¿CUÁL ES SEGURA?", B.FG, None
    if T_AP <= t < T_CTA: tit, col = "¿CÓMO APRENDIÓ?", B.BLUE; barras(b, t - T_AP); L = [("PRACTICÓ HASTA ACERTAR", B.FG), ("CASI SIEMPRE. CASI.", B.RED)]
    elif t >= T_CTA: tablero(b, 0, 0, False, False, bl); tit = "¿LE GANASTE?"; L = [("LA IA HIZO 2 DE 3. ¿Y TÚ?", B.FG), ("COMENTA: 0, 1, 2 O 3", B.RED if bl else B.FG)]
    else:
        k = sum(t >= i for i in INI) - 1; r = R[k]; rev = t >= ABRE[k]; duda = CERO[k] <= t < ABRE[k]; tablero(b, k, t, rev, duda, int(t * 8) % 2 == 0); ia = "ABCD"[r["ia"] - 1]; ok = "ABCD"[r["ok"] - 1]
        if rev and r["ia"] != r["ok"]: tit, col = ("¡LA IA EXPLOTÓ!", B.RED) if t - ABRE[k] < 1.5 else (f"¡ERA LA {ok}!", B.GRN); L = [(f"ABRIÓ LA {ia}. ERA LA {ok}", B.FG), (CLAVE[k][1], B.YEL)]
        elif rev: tit, col = f"¡ERA LA {ok}!", B.GRN; L = [("LA IA SE SALVÓ. ¿Y TÚ?", B.BLUE), (CLAVE[k][1], B.YEL)]
        elif duda: L = [(f"LA IA ABRE LA {ia}...", B.BLUE)]
        elif t >= CERO[k] - 3: L = [("ELIGE: A, B, C O D", B.FG)]; cd = str(3 - int(t - CERO[k] + 3))
        elif k == 0: L = [("3 LETRAS TIENEN BOMBA, 1 NO", B.RED if bl else B.FG), ("CADA NÚMERO DICE CUÁNTAS", B.FG), ("TOCA, TAMBIÉN EN DIAGONAL", B.FG)]
        else: L = [(f"RONDA {k + 1} DE 3", B.GRAY), ("MÁS DIFÍCIL..." if k == 1 else "LA MÁS DIFÍCIL", B.RED if bl else B.FG)]
        if rev and r["ia"] != r["ok"] and t - ABRE[k] < .5: u = t - ABRE[k]; b.im.paste(b.im.copy(), (round(5 * (1 - 2 * u) * np.sin(u * 90)), round(4 * (1 - 2 * u) * np.cos(u * 70))))
    b.text(tit, 135, 86, col, 2)
    for j, l in enumerate(L): b.text(l[0], 135, 340 + 16 * j, l[1])
    if cd: b.text(cd, 137, 360, B.RED, 4)
    return b


def cover():
    b = draw(.1); b.rect(0, 334, B.W, 400, B.BG); b.text("3 TIENEN BOMBA", 135, 346, B.RED, 2); b.text("¿CUÁL ABRES?", 135, 372, B.RED, 2); return b


if __name__ == "__main__":
    print("duración", round(DUR, 1), "cero", [round(a, 1) for a in CERO], "abre", [round(f, 1) for f in ABRE]); out = HERE / "output"; out.mkdir(exist_ok=True); f = out / "juego06_bombas_ia.mp4"
    if "--stills" in sys.argv:
        ts = [0, 2, 4.5, CERO[0] + .1, ABRE[0] + .3, ABRE[0] + 1.3, INI[1] + .3, CERO[1] - 1.5, ABRE[1] + 1.3, INI[2] + 1, CERO[2] + .3, ABRE[2] + .25, ABRE[2] + 1.2, ABRE[2] + 2.5, T_AP + 1.2, T_AP + 3.6, T_CTA + 1]; s = Image.new("RGB", (270 * 6, 1440))
        for j, im in enumerate([draw(t).im for t in ts] + [cover().im]): s.paste(im, (j % 6 * 270, j // 6 * 480))
        s.save(sys.argv[-1]); sys.exit()
    cover().big().save(out / "portada.png"); cues = [(0, "go", .6), (T_CTA, "sel")] + [(c - 3 + i, "blip", 1.3) for c in CERO for i in range(3)] + [(c, "sel") for c in CERO] + [(ABRE[0], "coin"), (ABRE[1], "coin"), (ABRE[2], "low", 2.2), (ABRE[2] + 1.5, "win", .8)] + [(x, "go", .5) for x in INI[1:]] + [(T_AP + .3 + .6 * j, "blip") for j in range(4)]
    B.render(draw, DUR, f, cues, fast=(INI[2], CERO[2])); g = out / "_tmp.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(f), "-c:v", "copy", "-af", "volume=-0.7dB,aresample=192000,alimiter=limit=0.72:level=false:attack=2:release=40,aresample=48000", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(g)], check=True); g.replace(f)
