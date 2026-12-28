"""Juego 01 · ¿Cuál IA gana? — python build.py [--stills]"""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[1]))
from PIL import Image
from reelforge import bits as B
D = json.load(open(HERE / "resultados.json")); MZ, PATHS, PR = D["laberinto"], D["caminos"], D["practica"]
COL = [B.BLUE, B.YEL, B.GRN, B.RED]; NOM = ["AZUL", "AMARILLA", "VERDE", "ROJA"]; N = 13; C = 8; S = N * C
LN = [len(p) - 1 for p in PATHS]; RANK = sorted(range(4), key=lambda i: LN[i]); WIN = RANK[0]
T_EL, T_CT, T_GO, V = 2.6, 6.2, 9.2, 4.6                    # elige · cuenta · parte · pasos por segundo
arr = lambda i: T_GO + LN[i] / V
T_W = arr(WIN); T_2 = arr(RANK[1]); T_REV = T_2 + 1.0; DUR = T_REV + 9.4
POS = [(22, 128), (138, 128), (22, 250), (138, 250)]
BOT = ["..####..", ".######.", ".#o##o#.", ".######.", "..####..", ".######.", ".#.##.#.", ".#....#."]
FLAG = ["#.......", "#oo#oo..", "#oo#oo..", "###oo#..", "#oo#oo..", "#.......", "#.......", "#......."]
CUP = ["########", "#.####.#", "#.####.#", ".######.", "..####..", "...##...", "..####..", ".######."]
LOGO = Image.open(HERE.parents[1] / "assets/marca/logo_blanco.png").convert("RGBA"); LOGO = LOGO.resize((round(LOGO.width * 11 / LOGO.height), 11), Image.LANCZOS)


def bot(b, x, y, col, t, k=1):
    r = BOT[:7] + (["..#..#.."] if int(t * 6) % 2 else [BOT[7]]); b.sprite(r, x, y, {"#": col, "o": B.BG}, k)


def draw(t):
    b = B.Bits(); go = t >= T_GO; rev = t >= T_REV; bl = int(t * 4) % 2 == 0
    b.im.paste(LOGO, (16, 63), LOGO); b.text("stheq.ia", 20 + LOGO.width, 65, align="l"); b.text("JUEGO 01", 254, 65, B.GRAY, align="r")
    if not rev: b.text("¿QUÉ IA GANA?", 135, 86, B.FG, 2)
    else: b.text(f"¡GANA LA {WIN + 1}!", 135, 86, COL[WIN] if bl or t > T_REV + 2 else B.FG, 2)
    for i, (x0, y0) in enumerate(POS):
        col = COL[i]; b.text(f"{i + 1}", x0, y0 - 11, col, align="l")
        s = max(0, (t - T_GO) * V) if go else 0; k = min(int(s), LN[i]); done = k == LN[i]
        if t >= T_REV + .6 + .7 * RANK[::-1].index(i): b.text(f"{PR[i]} VECES", x0 + S, y0 - 11, B.FG, align="r")
        elif rev: b.text("PRACTICÓ ?", x0 + S, y0 - 11, B.GRAY, align="r")
        elif go: b.text("¡LLEGÓ!" if done else f"{k} PASOS", x0 + S, y0 - 11, col if done else B.GRAY, align="r")
        else: b.text(NOM[i], x0 + S, y0 - 11, B.GRAY, align="r")
        for yy in range(N):
            for xx in range(N):
                if MZ[yy][xx]: b.rect(x0 + xx * C, y0 + yy * C, x0 + xx * C + C - 1, y0 + yy * C + C - 1, B.DIM)
        for (px, py) in set(map(tuple, PATHS[i][:k])): b.rect(x0 + px * C + 3, y0 + py * C + 3, x0 + px * C + 5, y0 + py * C + 5, col)
        b.sprite(FLAG, x0 + (N - 2) * C, y0 + (N - 2) * C, {"#": B.FG, "o": B.RED if bl else B.FG})
        p, q = PATHS[i][k], PATHS[i][min(k + 1, LN[i])]; f = min(1, (s - k) * 2) if go and not done else 0
        if rev and not done: p, f = PATHS[i][min(LN[i], k)], 0
        hop = 1 if not go and int(t * 4 + i) % 2 else 0
        bot(b, x0 + (p[0] + (q[0] - p[0]) * f) * C, y0 + (p[1] + (q[1] - p[1]) * f) * C - hop, col, t + i)
        if (T_EL <= t < T_CT and int((t - T_EL) * 3.4) % 4 == i) or (done and go): b.frame(x0 - 3, y0 - 3, x0 + S + 2, y0 + S + 2, col, 1)
    if t < T_EL: L = [("MISMO LABERINTO", B.FG), ("4 IA, DISTINTA PRÁCTICA", B.GRAY)]
    elif t < T_CT: L = [("ELIGE: 1, 2, 3 O 4", B.FG), ("COMENTA ANTES DE PARTIR", B.RED if bl else B.FG)]
    elif t < T_GO: L = [("COMENTA TU NÚMERO", B.FG), ("Y NO VALE CAMBIARLO", B.GRAY)]
    elif t < T_GO + 3: L = [("¡PARTIERON!", B.FG), ("NADIE LES DIJO EL CAMINO", B.GRAY)]
    elif t < T_W: L = [("CADA UNA RECUERDA LO QUE", B.FG), ("APRENDIÓ PRACTICANDO", B.FG)]
    elif t < T_REV: L = [(f"¡LLEGÓ LA {NOM[WIN]}!", COL[WIN]), ("¿ERA LA TUYA?", B.FG)]
    elif T_REV + 3.6 <= t < T_REV + 6: L = [("MÁS PRÁCTICA,", B.FG), ("MENOS VUELTAS", COL[WIN])]
    elif t < T_REV + 3.8: L = [("¿CUÁNTO PRACTICÓ", B.FG), ("CADA UNA?", B.FG)]
    else: L = [("¿ACERTASTE? COMENTA", B.FG), ("Y ELIGE EL PRÓXIMO JUEGO", B.RED if bl else B.FG)]
    for j, (s_, c_) in enumerate(L): b.text(s_, 132, 366 + 14 * j, c_)
    if T_CT <= t < T_GO:
        n = 3 - int(t - T_CT); b.rect(107, 208, 163, 264, B.BG); b.frame(107, 208, 163, 264, B.FG, 3); b.text(str(n), 137, 217, B.RED, 5)
    if rev and t < T_REV + 9:
        x0, y0 = POS[WIN]; b.rect(x0 + 34, y0 + 34, x0 + 70, y0 + 70, B.BG); b.frame(x0 + 34, y0 + 34, x0 + 70, y0 + 70, COL[WIN], 2); b.sprite(CUP, x0 + 40, y0 + 40 - (int(t * 3) % 2), {"#": B.YEL}, 3)
    return b


def cover():
    b = draw(0); b.rect(0, 80, B.W, 110, B.BG); b.text("¿QUÉ IA GANA?", 135, 86, B.RED, 2); b.rect(0, 360, B.W, 400, B.BG); b.text("ELIGE 1, 2, 3 O 4", 135, 372); return b


if __name__ == "__main__":
    print("duración", round(DUR, 1), "llegadas", LN, "ganadora", WIN + 1, PR); out = HERE / "output"; out.mkdir(exist_ok=True)
    if "--stills" in sys.argv:
        ts = [0, 3, 6.6, T_GO + 1.5, T_GO + 5, T_W + .3, T_2 + .3, T_REV + .3, T_REV + 3.4, T_REV + 6]; s = Image.new("RGB", (270 * 6, 960))
        for j, im in enumerate([draw(t).im for t in ts] + [cover().im]): s.paste(im, (j % 6 * 270, j // 6 * 480))
        s.resize((1944, 1152), Image.NEAREST).save(sys.argv[-1]); sys.exit()
    cover().big().save(out / "portada.png")
    cues = [(T_EL + .3 * i, "blip") for i in range(4)] + [(T_CT + i, "blip", 1.3) for i in range(3)] + [(T_GO, "go"), (T_W, "win"), (T_2, "coin")] + [(T_REV + .6 + .7 * j, "sel") for j in range(4)] + [(T_REV + 3.6, "coin"), (T_REV + 6, "sel")]
    B.render(draw, DUR, out / "juego01_carrera_ia.mp4", cues, fast=(T_GO, T_W))
