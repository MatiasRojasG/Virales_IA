"""Juego 03 · La pelota escondida: ¿dónde sale? — python build.py [--stills hoja.png]"""
import json, subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE.parents[1]), str(HERE)]
from PIL import Image
from reelforge import bits as B
from entrena import X0, X1, YE, YS, pos
D = json.load(open(HERE / "resultados.json")); RD = D["rondas"]; G = (X1 - X0) / 5; YT, YL, YB = 120, 126, 334
assert all(r["sale"] == r["ia"] for r in RD)
TIRO, DICE, SALE, FIN = 1.2, 1.0, 2.3, 1.1; PENSAR = [4.3, 3.5, 3.5]
T0 = [0.]
for p in PENSAR: T0.append(T0[-1] + TIRO + p + DICE + SALE + FIN)
T_AP = T0[3]; T_CTA = T_AP + 4.4; DUR = T_CTA + 2.5
LOGO = Image.open(HERE.parents[1] / "assets/marca/logo_blanco.png").convert("RGBA"); LOGO = LOGO.resize((round(LOGO.width * 11 / LOGO.height), 11), Image.LANCZOS)
BOLA = [".####.", "######", "######", "######", "######", ".####."]
AC = [(n, D["acierto"][n]) for n in ("100", "10000", "50000", "200000")]


def en(r, y): return float(pos(r["x"], r["k"], y - YE))
def bola(b, x, y): b.sprite(BOLA, round(x) - 3, round(y) - 3, {"#": B.FG})


def estela(b, r, y0, y1, c):                            # puntos a distancia pareja sobre el recorrido real
    paso = 9 / (1 + r["k"] ** 2) ** .5; y = y0
    while y < y1 - 2: x = en(r, y); b.rect(x - 1, y - 1, x + 1, y + 1, c); y += paso


def cancha(b, hot=None):
    b.rect(X0 - 4, YT, X0, YB, B.GRAY); b.rect(X1, YT, X1 + 4, YB, B.GRAY); b.rect(X0 - 4, YT - 3, X1 + 4, YT, B.GRAY)
    for g in range(5):
        x = X0 + g * G; c = (hot or {}).get(g + 1)
        if c: b.rect(x + 2, YS + 2, x + G - 1, YB, c)
        if g: b.rect(x - 1, YS + 2, x + 1, YB, B.GRAY)
        b.text(str(g + 1), x + G / 2 + 1, YS + 4, B.BG if c in (B.YEL, B.GRN) else B.FG, 2)


def cortina(b, q):                                      # q: 0 cerrada → 1 abierta (se recoge hacia los lados)
    m = (X1 - X0) / 2 * (1 - q)
    for lado in (0, 1):
        for i in range(int(m)):
            x = X0 + i if lado == 0 else X1 - 1 - i; b.rect(x, YE, x + 1, YS, (92, 22, 22) if i * (1 + 2 * q) % 16 < 8 else (62, 16, 16))
    if q == 0: b.text("?", 137, 216, B.FG, 5)


def barras(b, s):
    for j, (n, a) in enumerate(AC):
        t0 = .3 + .6 * j; y = 134 + 46 * j
        if s < t0: continue
        q = min(1, (s - t0) / .5); c = B.GRN if j == 3 else B.FG
        b.text(f"{int(n):,} TIROS".replace(",", "."), 24, y, B.GRAY, align="l"); b.rect(24, y + 13, 246, y + 27, (34, 34, 34)); b.rect(24, y + 13, 25 + 221 * a / 100 * q, y + 27, c)
        b.text(f"{round(a * q)}%", 246, y - 1, c, align="r")


def draw(t):
    b = B.Bits(); bl = int(t * 4) % 2 == 0; b.im.paste(LOGO, (16, 63), LOGO); b.text("stheq.ia", 20 + LOGO.width, 65, align="l"); b.text("JUEGO 03", 254, 65, B.GRAY, align="r")
    tit, col, L, cd = "¿DÓNDE SALE?", B.FG, [], None
    if t < T_AP or t >= T_CTA:
        fin = t >= T_CTA; n = 0 if fin else max(i for i in range(3) if t >= T0[i]); r = RD[n]; s = t - T0[n] if not fin else 0.
        a, c, d, e = TIRO, TIRO + PENSAR[n], TIRO + PENSAR[n] + DICE, TIRO + PENSAR[n] + DICE + SALE; hot = {}
        if c <= s: hot[r["ia"]] = B.YEL
        if s >= e: hot = {r["sale"]: B.GRN if bl or s > e + .7 else B.YEL}
        cancha(b, hot); y = YL + (YE - YL + 4) * min(1, s / a)
        if s >= d: y = YE + (YS - YE + 11) * min(1, (s - d) / SALE)
        if s >= d: estela(b, r, YE, min(y, YS), B.YEL)
        estela(b, r, YL, min(y, YE), B.GRAY)
        if s < e: bola(b, en(r, y), y)
        cortina(b, 0 if s < c + .6 else min(1, (s - c - .6) / .4)) if s < d else None
        hechas = n + (s >= e); b.text(f"RONDA {n + 1} DE 3", 24, 107, B.GRAY, align="l")
        b.text("IA", 206, 107, B.YEL, align="l")
        for i in range(3): b.rect(225 + 8 * i, 108, 231 + 8 * i, 114, B.GRN if i < hechas else B.DIM)
        if fin: L = [("¿CUÁNTAS ACERTASTE?", B.FG), ("COMENTA: 0, 1, 2 O 3", B.RED if bl else B.FG)]; tit = "¿Y TÚ?"; b.rect(20, 106, 250, 116, B.BG)
        elif s < c - 3: L = [[("LA PELOTA REBOTA", B.FG), ("DETRÁS DE LA CORTINA", B.FG)] if s < 1.4 else [("ELIGE UNA PUERTA", B.FG), ("DEL 1 AL 5", B.RED if bl else B.FG)], [("AHORA CON", B.FG), ("DOS REBOTES", B.YEL)], [("LA DIFÍCIL:", B.FG), ("TRES REBOTES", B.YEL)]][n]
        elif s < c: L = [("ELIGE ANTES DEL CERO", B.FG)]; cd = str(3 - int(s - c + 3))
        elif s < d: L = [(f"LA IA DICE: {r['ia']}", B.YEL), ("¿Y TÚ?", B.FG)]
        elif s < e: L = [(f"LA IA DICE: {r['ia']}", B.YEL), ("MIRA...", B.FG)]
        else: tit, col = f"¡ERA LA {r['sale']}!", B.GRN; L = [("LA IA ACERTÓ", B.YEL), ("¿ACERTASTE TÚ?", B.FG)]
    else:
        tit = "IA: 3 DE 3"; col = B.YEL; s = t - T_AP; barras(b, s)
        L = [("ACIERTOS SEGÚN PRÁCTICA", B.FG), ("AL PRINCIPIO, PURO AZAR", B.GRAY) if s < 2.2 else ("NADIE LE EXPLICÓ NADA", B.FG)]
    b.text(tit, 135, 84, col, 2)
    for j, l in enumerate(L): b.text(l[0], 135, 346 + 16 * j, l[1])
    if cd: b.text(cd, 137, 364, B.RED, 4)
    return b


def cover():
    b = draw(1.0); b.rect(0, 340, B.W, 400, B.BG); b.text("¿LE GANAS", 135, 346, B.RED, 2); b.text("A LA IA?", 135, 370, B.RED, 2); return b


if __name__ == "__main__":
    print("duración", round(DUR, 1)); out = HERE / "output"; out.mkdir(exist_ok=True); f = out / "juego03_pelota_ia.mp4"
    if "--stills" in sys.argv:
        ts = [0, 1.0, 2.0, 4.2, 6.0, 6.45, 7.8, 9.3, T0[1] + 2, T0[1] + 7.2, T0[2] + .8, T0[2] + 7.6, T0[2] + 9, T_AP + 1.5, T_AP + 4, T_CTA + 1]; s = Image.new("RGB", (270 * 6, 1440))
        for j, im in enumerate([draw(t).im for t in ts] + [cover().im]): s.paste(im, (j % 6 * 270, j // 6 * 480))
        s.save(sys.argv[-1]); sys.exit()
    cover().big().save(out / "portada.png"); cues = [(T_AP, "win")] + [(T_AP + .3 + .6 * j, "blip") for j in range(4)] + [(T_CTA, "sel")]
    for n, r in enumerate(RD):
        c = T0[n] + TIRO + PENSAR[n]; cues += [(T0[n], "go", .7), (T0[n] + TIRO, "low", .7), (c, "sel"), (c + DICE + SALE, "coin")] + [(c - 3 + i, "blip", 1.3) for i in range(3)]
        lo, hi = X0 + 3, X1 - 3; x, k = r["x"], abs(r["k"]); q = (hi - x if r["k"] > 0 else x - lo) / k   # un golpe por rebote, a tiempo con la imagen
        while q < YS - YE: cues.append((c + DICE + SALE * q / (YS - YE + 11), "blip", 1.4)); q += (hi - lo) / k
    B.render(draw, DUR, f, cues, fast=(T0[2] + TIRO, T_AP)); g = out / "_tmp.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(f), "-c:v", "copy", "-af", "volume=-0.7dB", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(g)], check=True); g.replace(f)
