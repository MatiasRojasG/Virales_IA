"""Una IA aprende gato (tres en línea) jugando solo contra sí misma (tabla de valores) y luego responde a cada jugada posible del espectador."""
import json, sys
from functools import lru_cache
from pathlib import Path
import numpy as np
LIN = [(0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6)]
CTRL = [0, 100, 1000, 5000, 20000, 50000]; NG = CTRL[-1]


def win(b): return next((b[i] for i, j, k in LIN if b[i] != "." and b[i] == b[j] == b[k]), None)
def free(b): return [i for i in range(9) if b[i] == "."]
def put(b, i, p): return b[:i] + p + b[i + 1:]
def otro(p): return "O" if p == "X" else "X"


@lru_cache(None)
def perf(b, p):                                         # juego perfecto: SOLO para comprobar, la IA no lo usa
    if win(b): return -1
    return max((-perf(put(b, i, p), otro(p)) for i in free(b)), default=0)


def best(V, b, p): return max(free(b), key=lambda i: (V.get((put(b, i, p), p), 0.), -i))


def valor(V, c, p):                                     # valor para p de haber dejado el tablero c
    if win(c): return 1.
    if not free(c): return 0.
    q = otro(p); return -.95 * max(V.get((put(c, i, q), q), 0.) for i in free(c))


def pierde(V):
    """Partidas distintas en que la IA pierde, probando TODAS las jugadas del rival, partiendo o respondiendo."""
    vis = {}
    def f(b, p, ia):
        if win(b): return int(win(b) != ia)
        if not free(b): return 0
        if (b, p, ia) not in vis: vis[b, p, ia] = f(put(b, best(V, b, p), p), otro(p), ia) if p == ia else sum(f(put(b, i, p), otro(p), ia) for i in free(b))
        return vis[b, p, ia]
    return f("." * 9, "X", "X") + f("." * 9, "X", "O")


def train(sd=2):
    r = np.random.default_rng(sd); V = {}; log = {0: pierde({})}
    for g in range(1, NG + 1):
        b, p = "." * 9, "X"
        while free(b) and not win(b):
            i = int(r.choice(free(b))) if r.random() < .6 else best(V, b, p)
            c = put(b, i, p); V[c, p] = V.get((c, p), 0.) + .5 * (valor(V, c, p) - V.get((c, p), 0.)); b, p = c, otro(p)
        if g in CTRL: log[g] = pierde(V)
    return V, log


def linea(V, b, i):
    """El espectador (O) juega i; responde la IA (X). Después O se defiende lo mejor posible (tapa si puede)."""
    b = put(b, i, "O"); L = [i]; p = "X"
    while free(b) and not win(b):
        def dano(j): c = put(b, j, "O"); return (-perf(c, "X"), -any(win(put(c, k, "X")) for k in free(c)), -j)
        j = best(V, b, "X") if p == "X" else max(free(b), key=dano)
        b = put(b, j, p); L.append(j); p = otro(p)
    return L, win(b)


if __name__ == "__main__":
    V, log = train(); print("partidas en que pierde, según práctica:", log)
    if "--buscar" in sys.argv:                         # posiciones con turno de O, sin amenaza a la vista
        seen = set()
        def rec(b, p):
            if b in seen or win(b): return
            seen.add(b); f = free(b)
            if p == "O" and 4 <= len(f) <= 8 and not any(win(put(b, i, q)) for i in f for q in "XO"):
                ok = [i + 1 for i in f if perf(put(b, i, "O"), "X") <= 0]
                if 0 < len(ok) < len(f): print(b[:3], b[3:6], b[6:], "libres", len(f), "se salvan", ok)
            for i in f: rec(put(b, i, p), otro(p))
        rec("." * 9, "X"); sys.exit()
    B0 = "..OX....X"; R = {}
    for i in free(B0):
        L, w = linea(V, B0, i); R[i] = dict(jugadas=L, gana=w); print(i + 1, L, w, "perfecto:", -perf(put(B0, i, "O"), "X"))
        assert (w == "X") == (perf(put(B0, i, "O"), "X") == 1)
    json.dump(dict(partidas=NG, derrotas=log, tablero=B0, lineas=R), open(Path(__file__).parent / "resultados.json", "w"))
