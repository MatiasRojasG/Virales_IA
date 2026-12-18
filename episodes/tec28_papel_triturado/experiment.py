"""Experimento propio: una hoja con texto se corta en 20 tiras verticales, se desordenan al azar y se vuelven a
armar solo comparando los bordes (NumPy). Sin saber el orden original.
- Diferencia entre tiras i→j = promedio de |columna derecha de i − columna izquierda de j| (escala de grises).
- Armado codicioso: se ordenan todos los pares de menor a mayor diferencia y se aceptan uniones mientras cada tira
  tenga como máximo una vecina a cada lado y no se formen ciclos (como armar un rompecabezas por las piezas más
  seguras primero). Dos orillas en blanco no se unen: son los bordes de la hoja.
Salida: hoja.png (la hoja original), sim.json (orden desordenado, uniones en el orden en que se aceptaron, aciertos).
"""
import json, itertools, math
import numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
FONT = HERE.parent.parent / "assets" / "fonts" / "Inter-Black.otf"
W, H, N = 1000, 1300, 20
SEED = 7

LINES = ["CONFIDENCIAL", "", "LA CLAVE", "DEL WIFI", "ES:", "GATO2026"]


def page():
    im = Image.new("L", (W, H), 255)
    d = ImageDraw.Draw(im)
    y = 120
    for k, l in enumerate(LINES):
        if not l: y += 60; continue
        size = 118 if k == 0 else 190
        f = ImageFont.truetype(str(FONT), size)
        w = d.textlength(l, font=f)
        if w > W - 60:
            size = int(size * (W - 60) / w); f = ImageFont.truetype(str(FONT), size); w = d.textlength(l, font=f)
        d.text(((W - w) / 2, y), l, font=f, fill=20)
        y += int(size * 1.12)
    return im


def main():
    im = page(); im.save(HERE / "hoja.png")
    a = np.asarray(im, dtype=float) / 255.0
    sw = W // N
    strips = [a[:, k * sw:(k + 1) * sw] for k in range(N)]
    rng = np.random.default_rng(SEED)
    perm = rng.permutation(N).tolist()          # posición mezclada p → tira original perm[p]
    sh = [strips[i] for i in perm]
    D = np.full((N, N), np.inf)
    for i in range(N):
        for j in range(N):
            if i != j:
                D[i, j] = np.mean(np.abs(sh[i][:, -1] - sh[j][:, 0]))
    pairs = sorted(((D[i, j], i, j) for i in range(N) for j in range(N) if i != j))
    right = [-1] * N; left = [-1] * N; joins = []
    def head(x):
        while left[x] != -1: x = left[x]
        return x
    blank = lambda col: col.min() > 0.98         # orilla en blanco = borde de la hoja: no aporta pistas
    for d, i, j in pairs:
        if right[i] != -1 or left[j] != -1 or head(i) == head(j): continue
        if blank(sh[i][:, -1]) and blank(sh[j][:, 0]): continue
        right[i] = j; left[j] = i; joins.append([i, j, round(float(d), 4)])
        if len(joins) == N - 1: break
    start = [k for k in range(N) if left[k] == -1][0]
    order = [start]
    while right[order[-1]] != -1: order.append(right[order[-1]])
    orig = [perm[k] for k in order]                  # orden original reconstruido
    good_joins = sum(1 for i, j, _ in joins if perm[j] == perm[i] + 1)
    exact = orig == list(range(N))
    combos = math.factorial(N)
    out = dict(N=N, seed=SEED, perm=perm, joins=joins, order=order, orig_order=orig,
               good_joins=good_joins, total_joins=N - 1, exact=exact, combos=combos)
    (HERE / "sim.json").write_text(json.dumps(out, indent=1))
    print("orden reconstruido:", orig)
    print(f"uniones correctas {good_joins}/{N-1} · exacto={exact} · {N}! = {combos:.3e}")


if __name__ == "__main__":
    main()
