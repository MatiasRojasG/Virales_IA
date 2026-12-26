"""Experimento propio (NumPy/SciPy): vuelo de una pluma de bádminton y predicción del punto de caída con pocas imágenes.

Modelo: gravedad + roce cuadrático, a = g − |v|v/L (Cohen et al. 2015). L = 3,35 m / ln 2 ≈ 4,83 m para que la velocidad
caiga a la mitad cada 3,35 m (Collet 2026); da una velocidad terminal de ≈ 6,9 m/s, como la medida (6,5–6,9 m/s).
Predicción: 16 intentos con una cámara simulada (100 imágenes/s, error de 10 cm) ajustan posición y velocidad inicial con las primeras
n imágenes y prolongan el vuelo hasta el suelo.
"""
import json
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares

G, LA, DT = 9.81, 3.35 / np.log(2), 0.005


def fly(s0, tmax=6.0, floor=True):
    s = np.array(s0, float); out = [s.copy()]
    def f(s):
        v = np.hypot(s[2], s[3])
        return np.array([s[2], s[3], -v * s[2] / LA, -G - v * s[3] / LA])
    for _ in range(int(tmax / DT)):
        k1 = f(s); k2 = f(s + DT / 2 * k1); k3 = f(s + DT / 2 * k2); k4 = f(s + DT * k3)
        s = s + DT / 6 * (k1 + 2 * k2 + 2 * k3 + k4); out.append(s.copy())
        if floor and s[1] <= 0: break
    return np.array(out)


def main():
    a = np.radians(52); v0 = 48.0
    tr = fly([1.2, 2.2, v0 * np.cos(a), v0 * np.sin(a)])
    rng = np.random.default_rng(36); stages = {}
    for n in (4, 8, 16, 30):
        paths, lands = [], []
        for _ in range(16):
            idx = np.arange(n) * 2
            obs = tr[idx, :2] + rng.normal(0, 0.10, (n, 2))
            fit = least_squares(lambda p: (fly(p, n * 0.01, False)[idx, :2] - obs).ravel(), tr[0] * [1, 1, .9, 1.1], max_nfev=12)
            p = fly(fit.x); paths.append(p[::10, :2].round(3).tolist()); lands.append(float(p[-1, 0]))
        stages[n] = dict(paths=paths, lands=lands)
        print(f"{n:3d} imágenes ({n*10} ms): error típico de caída {np.std(np.array(lands) - tr[-1, 0]):.2f} m")
    print(f"vuelo {len(tr)*DT:.2f} s · altura máx {tr[:,1].max():.1f} m · cae en x={tr[-1,0]:.2f} m · llega a {np.hypot(*tr[-1,2:])*3.6:.0f} km/h · terminal {np.sqrt(G*LA):.2f} m/s")
    json.dump(dict(dt=DT, traj=tr[:, :4].round(4).tolist(), stages=stages), open(Path(__file__).parent / "resultados.json", "w"))


if __name__ == "__main__":
    main()
