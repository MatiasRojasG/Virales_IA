"""Cuatro IA iguales (Q-learning) practican el mismo laberinto distinta cantidad de partidas y luego compiten."""
import json, sys
from pathlib import Path
import numpy as np
N = 13; DIR = [(0, -1), (1, 0), (0, 1), (-1, 0)]; EPS = .05


def maze(rng):
    m = np.ones((N, N), int); st = [(1, 1)]; m[1, 1] = 0
    while st:
        x, y = st[-1]; o = [(dx, dy) for dx, dy in DIR if 0 < x + 2 * dx < N - 1 and 0 < y + 2 * dy < N - 1 and m[y + 2 * dy, x + 2 * dx]]
        if not o: st.pop(); continue
        dx, dy = o[rng.integers(len(o))]; m[y + dy, x + dx] = m[y + 2 * dy, x + 2 * dx] = 0; st.append((x + 2 * dx, y + 2 * dy))
    k = 0
    while k < 5:                                       # atajos: hay más de un camino
        x, y = rng.integers(1, N - 1, 2)
        if m[y, x] and ((m[y, x-1] == m[y, x+1] == 0 and m[y-1, x] and m[y+1, x]) or (m[y-1, x] == m[y+1, x] == 0 and m[y, x-1] and m[y, x+1])): m[y, x] = 0; k += 1
    return m


G = (N - 2, N - 2)


def step(m, s, a): x, y = s[0] + DIR[a][0], s[1] + DIR[a][1]; return s if m[y, x] else (x, y)


def pick(q, m, s, rng, e):                              # ve los muros: solo elige pasillos libres
    o = [a for a in range(4) if step(m, s, a) != s]
    if rng.random() < e: return o[rng.integers(len(o))]
    v = q[s[1], s[0], o]; return o[rng.choice(np.flatnonzero(v == v.max()))]


def learn(q, m, s, a):
    z = step(m, s, a); r = 1. if z == G else -.01
    q[s[1], s[0], a] += .3 * (r + (0 if z == G else .95 * q[z[1], z[0]].max()) - q[s[1], s[0], a]); return z


def train(m, n, rng):
    q = np.zeros((N, N, 4))
    for _ in range(n):
        s = (1, 1)
        for _ in range(2000):
            s = learn(q, m, s, pick(q, m, s, rng, .2))
            if s == G: break
    return q


def race(m, q, rng, mx=400):                            # en la carrera siguen aprendiendo
    s = (1, 1); p = [s]
    while s != G and len(p) < mx: s = learn(q, m, s, pick(q, m, s, rng, EPS)); p.append(s)
    return p


def short(m):
    d = {(1, 1): 0}; f = [(1, 1)]
    for s in f:
        for a in range(4):
            z = step(m, s, a)
            if z not in d: d[z] = d[s] + 1; f.append(z)
    return d[G]


PRACT = [10, 50, 80, 200]
ORDER = [2, 0, 3, 1]                                   # qué práctica lleva cada jugador (1–4)


def trial(sd):
    r = np.random.default_rng(sd); m = maze(r); L = short(m)
    return sd, L, m, ([race(m, train(m, n, r), r) for n in PRACT] if L >= 28 or sd >= 10 ** 6 else None)


if __name__ == "__main__":
    from multiprocessing import Pool
    with Pool(4) as p:
        # laberinto elegido a propósito: camino largo y llegada estrecha (ver README)
        for sd, L, m, ps in p.imap(trial, range(4000), 20):
            if ps is None: continue
            a, b, c, d = [len(q) - 1 for q in ps]
            if d <= 46 and 2 <= c - d <= 10 and b > c + 2 and a > c + 2: p.terminate(); break
        else: sys.exit("sin semilla")
    print("semilla", sd, "camino mínimo", L, "pasos por práctica", dict(zip(PRACT, (a, b, c, d))))
    with Pool(4) as p: T = p.map(trial, range(10 ** 6, 10 ** 6 + 100))      # qué tan típico es: 100 laberintos al azar
    ok = [sum(len(t[3][i]) - 1 <= 1.5 * t[1] for t in T) for i in range(4)]
    print("llegan casi directo en 100 laberintos:", dict(zip(PRACT, ok)), "| la más entrenada llega primera o empata:", sum(len(t[3][3]) == min(map(len, t[3])) for t in T))
    json.dump(dict(semilla=sd, minimo=L, laberinto=m.tolist(), practica=[PRACT[i] for i in ORDER], caminos=[ps[i] for i in ORDER], de_100=ok),
              open(Path(__file__).parent / "resultados.json", "w"))
