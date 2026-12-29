"""Juego 02 · Gato contra la IA: ¿dónde juegas? — python build.py [--stills hoja.png]"""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[1]))
from PIL import Image
from reelforge import bits as B
D = json.load(open(HERE / "resultados.json")); B0 = D["tablero"]; R = {int(k): v for k, v in D["lineas"].items()}
OPC = sorted(R)                                         # casillas libres; el espectador las ve como 1–6
SALVA = [i for i in OPC if R[i]["gana"] is None]; assert len(SALVA) == 1; OK = SALVA[0]; NOK = OPC.index(OK) + 1
CEN = 4; assert R[CEN]["gana"] == "X"
LIN = [(0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6)]
CO, CX = B.BLUE, B.RED
CAEN = [i for i in OPC[::-1] if i not in (OK, CEN)] + [CEN]   # orden en que se revelan las derrotas; el centro al final
T_EL, T_CT, T_GO = 2.8, 6.4, 9.4
PLY = [.4, 1.6, 2.8]; T_REV = T_GO + 8.6; T_WHY = T_REV + 3.0; T_IA = T_WHY + 6.4; T_FIN = T_IA + 3.2; DUR = T_FIN + 3.0


def ply(i, k): return T_GO + (PLY[k] if k < 3 else 4.2 + .55 * CAEN.index(i) if i != OK else 7.1 + .5 * (k - 3))


SX = ["#.....#", "##...##", ".##.##.", "..###..", ".##.##.", "##...##", "#.....#"]
SO = [".#####.", "##...##", "#.....#", "#.....#", "#.....#", "##...##", ".#####."]
LOGO = Image.open(HERE.parents[1] / "assets/marca/logo_blanco.png").convert("RGBA"); LOGO = LOGO.resize((round(LOGO.width * 11 / LOGO.height), 11), Image.LANCZOS)


def linea(b): return next((l for l in LIN if b[l[0]] != "." and b[l[0]] == b[l[1]] == b[l[2]]), None)


def tablero(b, bd, x0, y0, c, k, nums=None, hot=None, gris=False):
    """Tablero de casillas de c px con fichas a escala k. nums: opciones visibles; hot: casillas que parpadean."""
    for j in (1, 2):
        b.rect(x0 + j * c - 1, y0, x0 + j * c + 1, y0 + 3 * c, B.GRAY); b.rect(x0, y0 + j * c - 1, x0 + 3 * c, y0 + j * c + 1, B.GRAY)
    for i in range(9):
        x, y = x0 + i % 3 * c, y0 + i // 3 * c; o = (c - 7 * k) // 2 + (1 if c % 2 else 0)
        if hot and i in hot: b.rect(x + 3, y + 3, x + c - 3, y + c - 3, hot[i])
        if bd[i] != ".": b.sprite(SX if bd[i] == "X" else SO, x + o, y + o, {"#": B.DIM if gris else CX if bd[i] == "X" else CO}, k)
        elif nums and i in nums: b.text(str(OPC.index(i) + 1), x + c // 2 + 1, y + c // 2 - 8, nums[i], 2)


def draw(t):
    b = B.Bits(); bl = int(t * 4) % 2 == 0; X0, Y0, C = 42, 124, 62
    b.im.paste(LOGO, (16, 63), LOGO); b.text("stheq.ia", 20 + LOGO.width, 65, align="l"); b.text("JUEGO 02", 254, 65, B.GRAY, align="r")
    tit, col = "¿DÓNDE JUEGAS?", B.FG
    if t < T_GO or t >= T_IA:                           # tablero grande con las opciones
        sel = int((t - T_EL) * 4) % 6 if T_EL <= t < T_CT else -1
        tablero(b, B0, X0, Y0, C, 6, {i: B.YEL if j == sel else B.FG for j, i in enumerate(OPC)}, {OPC[sel]: B.DIM} if sel >= 0 else None)
    elif t < T_WHY:                                     # seis partidas a la vez
        tit = "RESPONDE LA IA" if t < T_REV else f"¡ERA LA {NOK}!"; col = B.FG if t < T_REV else B.GRN if bl or t > T_REV + 1.5 else B.FG
        for j, i in enumerate(OPC):
            x, y = 24 + j % 3 * 78, 136 + j // 3 * 106; bd = B0; n = 0
            for k, m in enumerate(R[i]["jugadas"]):
                if t >= ply(i, k): bd = bd[:m] + "OX"[k % 2] + bd[m + 1:]; n = k + 1
            fin = n == len(R[i]["jugadas"]); w = linea(bd); u = R[i]["jugadas"][n - 1] if n else None; hot = {}
            if n and t - ply(i, n - 1) < .3: hot = {u: B.DIM}
            if w: hot = {q: (90, 20, 20) for q in w} if t - ply(i, n - 1) > .4 or bl else {}
            tablero(b, bd, x, y, 22, 2, None, hot); b.text(str(j + 1), x, y - 12, B.FG, align="l")
            if fin: b.text("PIERDE" if w else "EMPATA", x + 66, y - 12, B.RED if w else B.GRN, align="r")
            if fin and not w and (bl or t > T_REV + 1.5): b.frame(x - 5, y - 16, x + 71, y + 71, B.GRN, 2)
    else:                                               # por qué pierde el centro
        s = t - T_WHY; J = R[CEN]["jugadas"]; bd = B0; tit = "¿Y EL CENTRO?"
        for k, tk in enumerate((.6, 1.6, 4.6, 5.3)):
            if s >= tk: m = J[k]; bd = bd[:m] + "OX"[k % 2] + bd[m + 1:]
        hot = {}
        if 2.4 <= s < 4.6: hot = {J[2]: (120, 100, 20), J[3]: (120, 100, 20)} if bl else {}
        elif linea(bd): hot = {q: (90, 20, 20) for q in linea(bd)}
        tablero(b, bd, X0, Y0, C, 6, None, hot)
    b.text(tit, 135, 86, col, 2)
    if t < T_EL: L = [("TE TOCA: ERES LA O", CO), ("LA IA ES LA X", CX)]
    elif t < T_CT: L = [("SOLO UNA TE SALVA", B.FG), ("COMENTA TU NÚMERO", B.RED if bl else B.FG)]
    elif t < T_GO: L = [("ELIGE ANTES DEL CERO", B.FG), None]
    elif t < T_GO + PLY[1]: L = [("JUGAMOS LAS SEIS", B.FG), ("A LA VEZ", B.FG)]
    elif t < T_GO + 4.2: L = [("LA IA CONTESTA", CX), ("Y TÚ TE DEFIENDES", CO)]
    elif t < T_GO + 7.0: L = [("VAN CAYENDO...", B.FG), ("¿SIGUE VIVA LA TUYA?", B.YEL)]
    elif t < T_REV: L = [("QUEDA UNA SOLA", B.FG), None]
    elif t < T_WHY: L = [("OBLIGA A LA IA A TAPAR", B.FG), ("ANTES DE ATACAR", B.FG)]
    elif t < T_WHY + 1.6: L = [("PARECE LA MEJOR", B.FG), ("CASILLA...", B.FG)]
    elif t < T_WHY + 2.4: L = [("PERO LA IA TE TAPA", CX), None]
    elif t < T_WHY + 4.6: L = [("Y AMENAZA DOS A LA VEZ", B.YEL), ("SOLO PUEDES TAPAR UNA", B.FG)]
    elif t < T_IA: L = [("TAPAS UNA...", CO), ("GANA POR LA OTRA", CX) if t > T_WHY + 5.3 else None]
    elif t < T_FIN: L = [("APRENDIÓ SOLA, JUGANDO", B.FG), (f"{D['partidas']:,} PARTIDAS".replace(",", "."), B.YEL)]
    else: L = [("¿CAÍSTE EN EL CENTRO?", B.FG), ("COMENTA QUÉ ELEGISTE", B.RED if bl else B.FG)]
    y = 346 if T_CT <= t < T_GO else 366 if t >= T_GO and t < T_WHY else 340
    for j, l in enumerate(L):
        if l: b.text(l[0], 135, y + 16 * j, l[1])
    if T_CT <= t < T_GO: b.text(str(3 - int(t - T_CT)), 137, 362, B.RED, 4)
    return b


def cover():
    b = draw(0); b.rect(0, 336, B.W, 372, B.BG); b.text("SOLO UNA", 135, 338, B.RED, 2); b.text("TE SALVA", 135, 362, B.RED, 2); return b


if __name__ == "__main__":
    print("duración", round(DUR, 1), "salva", NOK); out = HERE / "output"; out.mkdir(exist_ok=True)
    if "--stills" in sys.argv:
        ts = [0, 4, 7.5, T_GO + 1, T_GO + 3.2, T_GO + 5.6, T_REV - .8, T_REV + 2, T_WHY + 1, T_WHY + 3.1, T_WHY + 6, T_IA + 1, T_FIN + 1]; s = Image.new("RGB", (270 * 7, 960))
        for j, im in enumerate([draw(t).im for t in ts] + [cover().im]): s.paste(im, (j % 7 * 270, j // 7 * 480))
        s.save(sys.argv[-1]); sys.exit()
    cover().big().save(out / "portada.png")
    cues = [(T_EL + .5 * i, "blip", .7) for i in range(6)] + [(T_CT + i, "blip", 1.3) for i in range(3)] + [(T_GO, "go"), (T_GO + PLY[0], "sel"), (T_GO + PLY[1], "low", .7), (T_GO + PLY[2], "sel")]
    cues += [(ply(i, 3), "low") for i in CAEN] + [(ply(OK, 3), "blip"), (ply(OK, 4), "blip"), (ply(OK, 5), "blip"), (T_REV, "win"), (T_WHY + .6, "sel"), (T_WHY + 1.6, "low", .7), (T_WHY + 2.4, "coin"), (T_WHY + 4.6, "sel"), (T_WHY + 5.3, "low"), (T_IA, "coin"), (T_FIN, "sel")]
    B.render(draw, DUR, out / "juego02_gato_ia.mp4", cues, fast=(T_GO, T_REV))
    import subprocess                                   # baja 0,7 dB: deja el pico real bajo −1 dBTP tras el AAC
    f = out / "juego02_gato_ia.mp4"; g = out / "_tmp.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(f), "-c:v", "copy", "-af", "volume=-0.7dB", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(g)], check=True); g.replace(f)
