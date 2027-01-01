"""Un dibujo de 16×16 se destapa píxel a píxel. Una red neuronal (NumPy, pesos al azar al partir) aprende a reconocerlo viendo solo una parte.
python entrena.py modelo.npz            entrena y mide · python entrena.py modelo.npz s1 s2 s3   guarda las tres rondas en resultados.json"""
import json, sys
from pathlib import Path
import numpy as np
S = dict(
 cohete=".....##.....|....####....|....####....|...##..##...|...##..##...|...######...|...######...|..########..|.##########.|.##.####.##.|....#..#....|...#.##.#...",
 arbol=".....##.....|....####....|...######...|..########..|....####....|...######...|..########..|.##########.|############|.....##.....|.....##.....|....####....",
 pez="............|............|....####...#|..#######.##|.###########|##.#########|############|.###########|..#######.##|....####...#|............|............",
 casa="........##..|.....##.##..|....######..|...#######..|..########..|.##########.|############|.##########.|.##..###..#.|.##..###..#.|.##..######.|.##..######.",
 manzana="......##....|.....##.....|..###.####..|.##########.|############|##.#########|#.##########|############|############|.##########.|..########..|...##..##...",
 globo="...######...|..########..|.##########.|.##.#######.|.#.########.|.##########.|..########..|...######...|....####....|.....##.....|......#.....|.....#......",
 ampolleta="...######...|..########..|.##########.|.##########.|.###.##.###.|.####..####.|..###..###..|...##..##...|...######...|............|...######...|....####....",
 luna="....#####...|..#####.....|.####.......|.###........|####........|####........|####........|####.......#|.####.....##|.##########.|..########..|....####....",
 gato="#..........#|##........##|###......###|############|############|##..####..##|##..####..##|############|#####..#####|.####..####.|..########..|...######...",
 conejo="..##....##..|..##....##..|..##....##..|..##....##..|..##....##..|..########..|.##########.|.##.####.##.|.##########.|.####..####.|..########..|...######...",
 oso=".##......##.|####....####|############|.##########.|.##########.|.##.####.##.|.##########.|.####..####.|.###....###.|.####..####.|..########..|...######...",
 buho="##........##|############|#..######..#|#.#.####.#.#|#..######..#|#####..#####|#####..#####|############|.###.##.###.|.##########.|..########..|...##..##...")
NOM = list(S); G = [[0, 1, 2, 3], [4, 5, 6, 7], [8, 9, 10, 11]]
A = np.zeros((12, 16, 16), np.float32)
for i, k in enumerate(NOM):
    f = S[k].split("|"); assert len(f) == 12 and all(len(x) == 12 for x in f), k
    A[i, 2:14, 2:14] = [[c == "#" for c in x] for x in f]
CTRL = [0, 1000, 10000, 100000, 1000000]; SEG = .95; BUENAS = 3      # avisa cuando lleva 3 píxeles seguidos con ≥95 % de seguridad en el mismo dibujo


def lote(r, n, frac=None):                                          # dibujo corrido hasta 2 casillas, 3 % de píxeles cambiados, parte tapada
    y = r.integers(0, 12, n); dx, dy = r.integers(-2, 3, (2, n)); I = (np.arange(16)[None, :, None] - dy[:, None, None]) % 16; J = (np.arange(16)[None, None] - dx[:, None, None]) % 16
    x = A[y[:, None, None], I, J].reshape(n, 256); x = np.abs(x - (r.random((n, 256)) < .03)); q = r.random((n, 1)) ** 1.5 if frac is None else frac
    return (x * 2 - 1).astype(np.float32) * (r.random((n, 256)) < q), y


def red(W, x):
    a = np.maximum(0, x @ W[0] + W[1]); b = np.maximum(0, a @ W[2] + W[3]); return a, b, b @ W[4] + W[5]
def prob(z, L):                                                     # entre las 4 alternativas que ve el espectador
    z = z[:, L]; e = np.exp(z - z.max(1, keepdims=True)); return e / e.sum(1, keepdims=True)


def prueba(W):                                                      # % de acierto con 1 de cada 10 píxeles a la vista, 4 alternativas
    r = np.random.default_rng(77); x, y = lote(r, 20000, .1); z = red(W, x)[2]; g = y // 4
    return round(100 * float(np.mean([z[i, 4 * g[i]:4 * g[i] + 4].argmax() == y[i] % 4 for i in range(len(y))])), 1)


def train(sd=1, n=100):
    r = np.random.default_rng(sd); d = [256, 128, 64, 12]; W = []
    for a, b in zip(d, d[1:]): W += [(r.normal(0, (2 / a) ** .5, (a, b))).astype(np.float32), np.zeros(b, np.float32)]
    m = [0 * w for w in W]; v = [0 * w for w in W]; log = {0: prueba(W)}
    for k in range(1, CTRL[-1] // n + 1):
        x, y = lote(r, n); a, b, z = red(W, x); p = prob(z, slice(None)); p[np.arange(n), y] -= 1; p /= n
        gb = (p @ W[4].T) * (b > 0); ga = (gb @ W[2].T) * (a > 0); g = [x.T @ ga, ga.sum(0), a.T @ gb, gb.sum(0), b.T @ p, p.sum(0)]; lr = .002 * (1 - .9 * k * n / CTRL[-1])
        for i in range(6): m[i] = .9 * m[i] + .1 * g[i]; v[i] = .999 * v[i] + .001 * g[i] ** 2; W[i] = W[i] - lr * (m[i] / (1 - .9 ** k)) / ((v[i] / (1 - .999 ** k)) ** .5 + 1e-8)
        if k * n in CTRL: log[k * n] = prueba(W); print(k * n, log[k * n], flush=True)
    return W, log


def ronda(W, g, sd):                                                # dibujo limpio y sin correr, igual al de las alternativas
    r = np.random.default_rng(sd); c = int(r.integers(4)); o = r.permutation(256); x = A[G[g][c]].reshape(256) * 2 - 1
    X = np.tril(np.ones((256, 256), np.float32))[:, np.argsort(o)] * x; P = prob(red(W, X)[2], G[g]); q = P.argmax(1); k = 0
    for i in range(256):
        k = k + 1 if P[i].max() >= SEG and (k == 0 or q[i] == q[i - 1]) else int(P[i].max() >= SEG)
        if k >= BUENAS: return dict(grupo=g, correcta=c, orden=o.tolist(), avisa=i + 1, dice=int(q[i]), seguridad=round(float(P[i].max()), 3))


if __name__ == "__main__":
    T = Path(sys.argv[1])
    if not T.exists(): W, log = train(); np.savez(T, *W, log=json.dumps(log))
    z = np.load(T); W = [z[f"arr_{i}"] for i in range(6)]; log = json.loads(str(z["log"])); print(log); ref = []
    for g in range(3):
        R = [ronda(W, g, 9000 + i) for i in range(1000)]; a = [q["avisa"] for q in R]
        ref.append(dict(acierta=round(100 * float(np.mean([q["dice"] == q["correcta"] for q in R])), 1), mediana=float(np.median(a)), p10=float(np.percentile(a, 10)), p90=float(np.percentile(a, 90)))); print(g, ref[-1])
    if len(sys.argv) > 2:
        R = [ronda(W, g, int(s)) for g, s in enumerate(sys.argv[2:5])]; json.dump(dict(semillas=sys.argv[2:5], practica=log, referencia=ref, nombres=NOM, dibujos=[S[k].split("|") for k in NOM], rondas=R), open(Path(__file__).parent / "resultados.json", "w"), separators=(",", ":"))
        print([(NOM[G[q["grupo"]][q["correcta"]]], q["correcta"] + 1, q["avisa"], q["dice"] + 1) for q in R])
    else:
        for g in range(3): print(g, [(s, q["correcta"] + 1, q["avisa"], q["dice"] == q["correcta"]) for s in range(14) for q in [ronda(W, g, s)]])
