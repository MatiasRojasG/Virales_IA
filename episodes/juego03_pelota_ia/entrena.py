"""Una red neuronal aprende, viendo tiros, por cuál de 5 puertas sale una pelota que rebota escondida tras una cortina.
Nadie le da la regla del rebote: solo ve por dónde entra, con qué inclinación y, después, por dónde salió."""
import json, sys
from pathlib import Path
import numpy as np
X0, X1, R = 24, 246, 3                                  # paredes de la cancha y radio de la pelota (px del lienzo)
YE, YS = 166, 312                                       # y donde entra a la cortina / donde cruza las puertas
KM, L = 4.6, X1 - X0 - 2 * R
CTRL = [0, 100, 1000, 10000, 50000, 200000]


def pos(x, k, dy):                                      # física exacta: rebote perfecto en las dos paredes
    u = (x - X0 - R + k * dy) % (2 * L); return X0 + R + np.where(u > L, 2 * L - u, u)
def puerta(x): return np.clip(((x - X0) / ((X1 - X0) / 5)).astype(int), 0, 4)
def rebotes(x, k): return np.abs(np.floor((x - X0 - R + k * (YS - YE)) / L)).astype(int)
def tiros(r, n): x = r.uniform(X0 + R, X1 - R, n); k = r.uniform(-KM, KM, n); return x, k, puerta(pos(x, k, YS - YE))
def ent(x, k): return np.c_[(x - (X0 + X1) / 2) / (L / 2), k / KM]


class Red:                                              # 2 → 64 → 64 → 5, Adam
    def __init__(s, r):
        n = [2, 64, 64, 5]; s.P = [r.normal(0, np.sqrt(2 / a), (a, b)) for a, b in zip(n, n[1:])] + [r.uniform(-1, 1, b) * (b != 5) for b in n[1:]]
        s.M = [0 * p for p in s.P]; s.V = [0 * p for p in s.P]; s.t = 0
    def f(s, X):
        A = [X]
        for i in range(3): z = A[-1] @ s.P[i] + s.P[3 + i]; A.append(np.maximum(z, 0) if i < 2 else z)
        e = np.exp(A[3] - A[3].max(1, keepdims=True)); return A, e / e.sum(1, keepdims=True)
    def paso(s, X, y, lr):
        A, p = s.f(X); g = p.copy(); g[np.arange(len(y)), y] -= 1; g /= len(y); G = [0] * 6
        for i in (2, 1, 0): G[i] = A[i].T @ g; G[3 + i] = g.sum(0); g = (g @ s.P[i].T) * (A[i] > 0)
        s.t += 1
        for i, d in enumerate(G):
            s.M[i] = .9 * s.M[i] + .1 * d; s.V[i] = .999 * s.V[i] + .001 * d * d
            s.P[i] -= lr * s.M[i] / (1 - .9 ** s.t) / (np.sqrt(s.V[i] / (1 - .999 ** s.t)) + 1e-8)


def train(sd=3):
    r = np.random.default_rng(sd); net = Red(r); xt, kt, yt = tiros(np.random.default_rng(999), 20000); b = rebotes(xt, kt); log, porreb = {}, {}
    def mide(n):
        ok = net.f(ent(xt, kt))[1].argmax(1) == yt; log[n] = round(float(ok.mean()) * 100, 1); porreb[n] = [round(float(ok[b == j].mean()) * 100, 1) for j in range(5) if (b == j).sum() > 50]
    mide(0); n = 0; nets = {}
    while n < CTRL[-1]:                                 # cada tiro se ve una sola vez
        x, k, y = tiros(r, 20); net.paso(ent(x, k), y, 3e-3 * (1 - .9 * n / CTRL[-1])); n += 20
        if n in CTRL: mide(n); nets[n] = [p.copy() for p in net.P]
    return net, log, porreb


if __name__ == "__main__":
    net, log, pr = train(); print("acierto % según tiros vistos:", log); print("por rebotes escondidos:", pr[CTRL[-1]])
    r = np.random.default_rng(7); x, k, y = tiros(r, 4000); p = net.f(ent(x, k))[1]; a = p.argmax(1); b = rebotes(x, k); s = pos(x, k, YS - YE)
    cen = np.abs((s - X0) % 44.4 - 22.2) < 9            # solo tiros que salen claros por el centro de una puerta
    for j in (1, 2, 3):
        m = cen & (b == j); print(j, "rebotes: candidatos", m.sum(), "falla en", (m & (a != y)).sum())
        for i in np.where(m & (a != y))[0][:6]: print("   FALLA", i, round(x[i], 1), round(k[i], 2), "sale", y[i] + 1, "IA", a[i] + 1, p[i].round(2))
        for i in np.where(m & (a == y))[0][:6]: print("   ok", i, round(x[i], 1), round(k[i], 2), "sale", y[i] + 1)
    if len(sys.argv) > 1:
        ids = [int(i) for i in sys.argv[1:]]
        json.dump(dict(tiros=CTRL[-1], acierto=log, por_rebotes=pr[CTRL[-1]], rondas=[dict(x=float(x[i]), k=float(k[i]), rebotes=int(b[i]), sale=int(y[i]) + 1, ia=int(a[i]) + 1, prob=[round(float(q), 3) for q in p[i]]) for i in ids]), open(Path(__file__).parent / "resultados.json", "w"), indent=1)
