"""Cuatro serpientes, una sola es IA. La IA (Q-learning tabular) parte sin saber nada y aprende jugando sola.
Las otras tres siguen reglas fijas escritas a mano: azar, zigzag y directo a la comida (todas esquivan el choque inmediato)."""
import json, sys
from pathlib import Path
import numpy as np
N = 10; DIR = [(0, -1), (1, 0), (0, 1), (-1, 0)]; CTRL = [0, 100, 500, 2000, 20000]; HAMBRE = 300


def ciclo():                                            # recorrido que pasa una vez por cada casilla y vuelve al inicio
    c = [(0, y) for y in range(N - 1, -1, -1)]
    for y in range(N): c += [(x, y) for x in (range(1, N) if y % 2 == 0 else range(N - 1, 0, -1))]
    return {c[i]: c[(i + 1) % len(c)] for i in range(len(c))}
CIC = ciclo()


class Juego:
    def __init__(s, r): s.r = r; s.c = [(4, 4), (3, 4), (2, 4)]; s.d = 1; s.n = 0; s.vivo = True; s.sin = 0; s.pon()
    def pon(s):
        o = set(s.c); L = [(x, y) for y in range(N) for x in range(N) if (x, y) not in o]; s.f = L[int(s.r.random() * len(L))] if L else None
    def sig(s, d): return s.c[0][0] + DIR[d][0], s.c[0][1] + DIR[d][1]
    def libre(s, p): return 0 <= p[0] < N and 0 <= p[1] < N and p not in s.c[:-1]
    def abierto(s, p):                                  # ¿cabe la serpiente en la zona a la que lleva p?
        o = set(s.c[:-1]); v = {p}; q = [p]; m = len(s.c)
        while q and len(v) < m:
            x, y = q.pop()
            for a, b in DIR:
                z = (x + a, y + b)
                if 0 <= z[0] < N and 0 <= z[1] < N and z not in o and z not in v: v.add(z); q.append(z)
        return len(v) >= m
    def paso(s, d):
        p = s.sig(d)
        if not s.libre(p): s.vivo = False; return -1.
        s.d = d; s.c.insert(0, p); s.sin += 1
        if p == s.f: s.n += 1; s.sin = 0; s.pon(); s.vivo = s.f is not None; return 1.
        s.c.pop(); return 0.


def estado(g):                                          # lo único que ve la IA: 3 salidas (tapada/encierro/abierta) y hacia dónde queda la comida
    e = 0
    for a in (-1, 0, 1): p = g.sig((g.d + a) % 4); e = e * 3 + (0 if not g.libre(p) else 1 + g.abierto(p))
    dx, dy = g.f[0] - g.c[0][0], g.f[1] - g.c[0][1]; fx, fy = DIR[g.d]
    return e * 9 + 3 * (int(np.sign(dx * fx + dy * fy)) + 1) + int(np.sign(-dx * fy + dy * fx)) + 1


def azar(g, r): L = [d for a in (-1, 0, 1) if g.libre(g.sig(d := (g.d + a) % 4))]; return L[int(r.random() * len(L))] if L else g.d
def zigzag(g, r): q = CIC[g.c[0]]; return DIR.index((q[0] - g.c[0][0], q[1] - g.c[0][1]))
def directo(g, r):
    L = [d for a in (0, -1, 1) if g.libre(g.sig(d := (g.d + a) % 4))]
    return min(L, key=lambda d: abs(g.sig(d)[0] - g.f[0]) + abs(g.sig(d)[1] - g.f[1])) if L else g.d
def ia(Q): return lambda g, r: (g.d + int(Q[estado(g)].argmax()) - 1) % 4


def partida(pol, sd, tope=5000, log=False):
    g = Juego(np.random.default_rng(sd)); r = np.random.default_rng(sd + 10 ** 6); H = [(list(g.c), g.f, 0)]; k = 0
    while g.vivo and k < tope and g.sin < HAMBRE:
        g.paso(pol(g, r)); k += 1
        if log and g.vivo: H.append((list(g.c), g.f, g.n))
    return (g.n, k, g.vivo, H) if log else (g.n, k, g.vivo)


def media(pol, n=300, tope=5000): return round(float(np.mean([partida(pol, 50000 + i, tope)[0] for i in range(n)])), 1)


def train(sd=1):
    r = np.random.default_rng(sd); Q = np.zeros((243, 3)); log = {}; r0 = np.random.default_rng(9)
    log[0] = media(lambda g, _: (g.d + int(r0.random() * 3) - 1) % 4)     # sin práctica: todas las jugadas valen igual, elige al azar
    for n in range(1, CTRL[-1] + 1):
        g = Juego(r); eps = max(0., .2 * (1 - n / (.7 * CTRL[-1]))); lr = .1 * (1 - .9 * n / CTRL[-1]); e = estado(g)
        while g.vivo and g.sin < HAMBRE:
            a = int(r.random() * 3) if r.random() < eps else int((Q[e] + 1e-9 * r.random(3)).argmax())
            w = g.paso((g.d + a - 1) % 4)
            if g.vivo: e2 = estado(g); Q[e, a] += lr * (w + .95 * Q[e2].max() - Q[e, a]); e = e2
            else: Q[e, a] += lr * (w - Q[e, a])
        if n in CTRL: log[n] = media(ia(Q.copy())); print(n, log[n], flush=True)
    return Q, log


if __name__ == "__main__":
    T = Path(sys.argv[1])
    if not T.exists(): Q, log = train(); np.savez(T, Q=Q, log=json.dumps(log))
    z = np.load(T); Q = z["Q"]; log = json.loads(str(z["log"])); P = dict(zigzag=zigzag, directo=directo, ia=ia(Q), azar=azar); print(log)
    if len(sys.argv) < 3:
        R = {k: [partida(p, i, 400) for i in range(300)] for k, p in P.items()}
        for k, v in R.items(): print(k, "media 400 pasos", np.mean([a[0] for a in v]), "sobrevive %", 100 * np.mean([a[2] for a in v]))
        print("la IA come más que todas en", np.mean([all(R["ia"][i][0] > R[k][i][0] for k in P if k != "ia") for i in range(300)]))
        for i in range(300):
            if R["ia"][i][2] and R["azar"][i][1] > 60 and 130 < R["directo"][i][1] < 330: print(i, {k: v[i] for k, v in R.items()})
    else:
        sd = int(sys.argv[2]); tope = 400; o = {}
        for k, p in P.items(): n, s, v, H = partida(p, sd, tope, True); o[k] = dict(come=n, pasos=s, vive=v, hist=H)
        ref = {k: media(p, 300, tope) for k, p in P.items()}
        json.dump(dict(semilla=sd, tope=tope, practica=log, media_400=ref, partidas=o), open(Path(__file__).parent / "resultados.json", "w"), separators=(",", ":")); print(ref)
