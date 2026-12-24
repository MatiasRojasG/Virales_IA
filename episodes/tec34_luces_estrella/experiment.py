"""Experimento propio: ubicar 400 luces con 9 destellos y una «cámara» simulada.

Un cable en zigzag sobre la cara visible de un árbol. Cada luz parpadea el número que le tocó (1..400) en
binario, un bit por destello. La cámara (imagen con brillo variable y ruido) detecta los puntos en un cuadro con
todo encendido y lee 9 cuadros. Se compara lo leído con la posición real.  python experiment.py
"""
import json
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi

N, BITS = 400, 9
rng = np.random.default_rng(24)


def lay():
    """Posiciones (px) en un triángulo de 690 de alto y 330 de medio ancho, en orden de cable y sin encimarse."""
    rows = np.linspace(48, 676, 21); L = [2 * 330 * y / 690 - 22 for y in rows]
    path = []
    for k, (y, l) in enumerate(zip(rows, L)):
        n = max(2, int(l / 2)); xs = np.linspace(-l / 2, l / 2, n) * (1 if k % 2 == 0 else -1)
        path += [(x, y + 5 * np.sin(x / 40 + k)) for x in xs]
    path = np.array(path); idx = np.linspace(0, len(path) - 1, N).astype(int); pts = []
    for i in idx:
        for _ in range(400):
            p = path[i] + rng.uniform(-8, 8, 2)
            if all(np.hypot(*(p - q)) > 11 for q in pts): break
        pts.append(p)
    return np.array(pts)


def shot(px, on, W=800, H=800, noise=0.05):
    """Foto: manchas de luz de brillo distinto + ruido."""
    im = np.zeros((H, W)); yy, xx = np.mgrid[-9:10, -9:10]
    for (x, y), o, b in zip(px, on, BR):
        if not o: continue
        i, j = int(round(y)), int(round(x))
        im[i - 9:i + 10, j - 9:j + 10] += b * np.exp(-((xx - (x - j)) ** 2 + (yy - (y - i)) ** 2) / (2 * 1.8 ** 2))
    return np.clip(im + rng.normal(0, noise, im.shape), 0, 1.5)


pts = lay(); ids = np.arange(1, N + 1); BR = rng.uniform(0.6, 1.0, N)
px = pts + [400, 50]
ref = ndi.gaussian_filter(shot(px, np.ones(N)), 0.9)
pk = np.argwhere((ref == ndi.maximum_filter(ref, 7)) & (ref > 0.25))
code = np.zeros(len(pk), int)
for b in range(BITS):
    f = ndi.gaussian_filter(shot(px, (ids >> b) & 1), 0.9)
    code |= (f[pk[:, 0], pk[:, 1]] > 0.5 * ref[pk[:, 0], pk[:, 1]]).astype(int) << b
found = {}
for (y, x), c in zip(pk, code): found.setdefault(int(c), []).append((x, y))
ok, err = 0, []
for i in range(N):
    q = found.get(i + 1, [])
    if len(q) == 1:
        e = float(np.hypot(*(np.array(q[0]) - px[i]))); err.append(e); ok += e < 3
res = {"luces": N, "destellos": BITS, "codigos": 2 ** BITS, "puntos_detectados": len(pk), "ubicadas_bien": int(ok),
       "error_medio_px": round(float(np.mean(err)), 2), "pts": np.round(pts, 1).tolist()}
Path(__file__).with_name("experiment.json").write_text(json.dumps(res))
print({k: v for k, v in res.items() if k != "pts"})
