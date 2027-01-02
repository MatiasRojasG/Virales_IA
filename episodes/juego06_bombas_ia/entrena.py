"""Juego 06 · Bombas: una red neuronal aprende a leer los números. python entrena.py pesos.npz [s1 s2 s3]"""
import json, sys
from pathlib import Path
import numpy as np
N = 5; CTRL = [0, 1000, 10000, 100000, 1000000]; LOTE = 100
VEC = [[y * N + x for y in range(max(0, j - 1), min(N, j + 2)) for x in range(max(0, i - 1), min(N, i + 2)) if (x, y) != (i, j)] for j in range(N) for i in range(N)]
ADY = np.zeros((25, 25), int)
for c, v in enumerate(VEC): ADY[c, v] = 1


def tableros(r, m):                                     # bombas al azar (4 a 10) y una parte de las casillas libres ya abierta
    b = r.random((m, 25)).argsort(1).argsort(1) < r.integers(4, 11, (m, 1)); a = ~b & (r.random((m, 25)) < r.uniform(.3, 1, (m, 1)))
    return b, a, b @ ADY
def ver(a, n):                                          # lo único que ve la IA: qué está tapado y los números abiertos
    X = np.zeros((len(a), 25, 10), np.float32); X[..., 9] = ~a; i, j = np.nonzero(a); X[i, j, n[i, j]] = 1; return X.reshape(len(a), -1)


class Red:
    def __init__(s, r, d=(250, 256, 128, 25)):
        s.P = [p for i in range(len(d) - 1) for p in (r.normal(0, (2 / d[i]) ** .5, (d[i], d[i + 1])).astype(np.float32), np.zeros(d[i + 1], np.float32))]; s.m = [0 * p for p in s.P]; s.v = [0 * p for p in s.P]; s.t = 0
    def f(s, X):
        s.A = [X]
        for i in range(0, len(s.P), 2): X = X @ s.P[i] + s.P[i + 1]; X = np.maximum(X, 0) if i < len(s.P) - 2 else X; s.A.append(X)
        return 1 / (1 + np.exp(-X))
    def paso(s, X, Y, M, lr):                           # entropía cruzada solo en las casillas tapadas, Adam
        g = (s.f(X) - Y) * M / M.sum(); G = [0] * len(s.P)
        for i in range(len(s.P) - 2, -1, -2):
            G[i] = s.A[i // 2].T @ g; G[i + 1] = g.sum(0)
            if i: g = (g @ s.P[i].T) * (s.A[i // 2] > 0)
        s.t += 1
        for k, q in enumerate(G):
            s.m[k] += .1 * (q - s.m[k]); s.v[k] += .001 * (q * q - s.v[k]); s.P[k] -= lr * (s.m[k] / (1 - .9 ** s.t)) / (np.sqrt(s.v[k] / (1 - .999 ** s.t)) + 1e-8)


def deduce(a, n):                                       # lógica paso a paso con un número a la vez: casilla -> (bomba?, paso en que se sabe)
    K = {}
    for p in range(1, 12):
        new = {}
        for c in np.nonzero(a)[0]:
            T = [v for v in VEC[c] if not a[v]]; B = [v for v in T if v in K and K[v][0]]; L = [v for v in T if v not in K]
            if L and n[c] == len(B): new.update({v: (False, p) for v in L})
            elif L and n[c] == len(B) + len(L): new.update({v: (True, p) for v in L})
        if not new: break
        K.update(new)
    return K


def reto(sd):                                           # 4 alternativas: 1 segura y 3 bombas, todas deducibles
    r = np.random.default_rng(sd)
    while True:
        b, a, n = (q[0] for q in tableros(r, 1)); K = deduce(a, n); S = [c for c in K if not K[c][0]]; M = [c for c in K if K[c][0]]
        if S and len(M) >= 3:
            s = int(r.choice(S)); o = sorted([s] + [int(c) for c in r.choice(M, 3, replace=False)]); assert not b[s] and all(b[c] for c in o if c != s)
            return dict(bombas=b.astype(int).tolist(), abierta=a.astype(int).tolist(), num=n.tolist(), op=o, ok=o.index(s) + 1, nivel=K[s][1], pasos=max(K[c][1] for c in o), tapadas=int((~a).sum()))


def responde(red, R):
    p = red.f(ver(np.array([q["abierta"] for q in R], bool), np.array([q["num"] for q in R]))); return np.array([[p[i, c] for c in q["op"]] for i, q in enumerate(R)])


if __name__ == "__main__":
    T = Path(sys.argv[1]); red = Red(np.random.default_rng(6))
    if not T.exists():
        r = np.random.default_rng(1); R = [reto(10 ** 6 + i) for i in range(5000)]; ok = np.array([q["ok"] for q in R]); log = {}
        for k in range(CTRL[-1] // LOTE + 1):
            if k * LOTE in CTRL: log[k * LOTE] = round(100 * float((responde(red, R).argmin(1) + 1 == ok).mean()), 1); print(k * LOTE, log[k * LOTE], flush=True)
            b, a, n = tableros(r, LOTE); red.paso(ver(a, n), b.astype(np.float32), ~a, 1e-3 * (1 - .95 * k * LOTE / CTRL[-1]))
        np.savez(T, log=json.dumps(log), **{f"p{i}": p for i, p in enumerate(red.P)})
    z = np.load(T); red.P = [z[f"p{i}"] for i in range(len(red.P))]; log = json.loads(str(z["log"])); print(log)
    if len(sys.argv) < 3:
        R = [reto(i) for i in range(6000)]; p = responde(red, R); e = p.argmin(1) + 1
        for nv in range(1, 7): I = [i for i, q in enumerate(R) if q["nivel"] == nv]; print("nivel", nv, len(I), "acierto", np.mean([e[i] == R[i]["ok"] for i in I]) if I else "-")
        for nv in (1, 2, 3, 4):
            for bien in (True, False):
                I = [i for i, q in enumerate(R) if q["nivel"] == nv and (e[i] == q["ok"]) == bien]; I.sort(key=lambda i: R[i]["tapadas"])
                print(nv, "acierta" if bien else "FALLA", [(i, R[i]["tapadas"], R[i]["ok"], int(e[i]), R[i]["pasos"]) for i in I[:14]])
    else:
        O = []
        for s in sys.argv[2:]: q = reto(int(s)); p = responde(red, [q])[0]; q.update(semilla=int(s), ia=int(p.argmin()) + 1, riesgo=[round(float(v), 3) for v in p]); O.append(q); print(s, q["ok"], q["ia"], q["riesgo"], q["nivel"])
        json.dump(dict(practica=log, rondas=O), open(Path(__file__).parent / "resultados.json", "w"), separators=(",", ":"))
