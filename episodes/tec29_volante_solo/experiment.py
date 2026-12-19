"""Experimento propio — encontrar las líneas de la pista solo con saltos de brillo (NumPy).

Imagen de cámara sintética (dibujada por nosotros, no es una foto real): asfalto oscuro con ruido, manchas y una
sombra; línea izquierda continua y línea derecha segmentada, en perspectiva; el auto va corrido hacia la derecha.
Método clásico y simple (no es el de ningún fabricante):
  1) fila por fila, derivada horizontal del brillo;
  2) un borde de línea = subida fuerte seguida de bajada fuerte a pocos píxeles (pintura clara sobre asfalto oscuro);
  3) se ajusta una recta a los puntos de cada lado, descartando los que quedan lejos (outliers);
  4) con las dos rectas se calcula el centro de la pista al pie de la imagen y cuánto se corre el auto.

    python episodes/tec29_volante_solo/experiment.py   → escribe experiment.json
"""
from __future__ import annotations
import json
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
W, H = 180, 240          # imagen vertical (la parte de abajo de lo que ve la cámara)
HOR = 40                 # fila del horizonte
LANE_M = 3.5             # ancho de pista supuesto (m), típico de autopista
SHIFT = 16               # px que el auto va corrido hacia la derecha (al pie)


def truth(y):
    """Bordes verdaderos (centro de cada línea) en la fila y."""
    k = (y - HOR) / (H - HOR)
    vx = W / 2 - SHIFT * 0.0
    left = vx + (-72 - SHIFT) * k
    right = vx + (72 - SHIFT) * k
    return left, right, max(1.0, 7 * k)


def make_image(seed=7):
    rng = np.random.default_rng(seed)
    img = np.full((H, W), 0.18) + rng.normal(0, 0.06, (H, W))
    # manchas del asfalto (parches) y una sombra de árbol
    yy, xx = np.mgrid[0:H, 0:W]
    for _ in range(6):
        cx, cy, r = rng.uniform(0, W), rng.uniform(HOR, H), rng.uniform(8, 25)
        img -= 0.05 * np.exp(-((xx - cx) ** 2 + (yy - cy) ** 2) / (2 * r * r))
    img[(xx > 20) & (xx < 90) & (yy > 150) & (yy < 185)] *= 0.55
    # parche claro (reparación del asfalto): crea bordes falsos que hay que descartar
    img[(xx > 112) & (xx < 124) & (yy > 95) & (yy < 112)] += 0.45
    # líneas
    for y in range(HOR, H):
        l, r, hw = truth(y)
        img[y, np.abs(xx[y] - l) < hw] += 0.6
        if (y // 18) % 2 == 0:   # segmentada
            img[y, np.abs(xx[y] - r) < hw] += 0.6
    img[:HOR] = 0.05
    return np.clip(img, 0, 1)


def detect(img, thr=0.18):
    pts = []
    for y in range(HOR + 6, H):
        row = img[y]
        g = np.gradient(row)                                     # derivada horizontal del brillo
        ups = np.where(g > thr)[0]; downs = np.where(g < -thr)[0]
        for u in ups:
            d = downs[(downs > u) & (downs < u + 20)]
            if len(d):
                pts.append((float((u + d[0]) / 2), float(y)))
    # quitar duplicados vecinos
    out = []
    for p in pts:
        if not out or abs(p[0] - out[-1][0]) > 3 or p[1] != out[-1][1]:
            out.append(p)
    return out


def fit(pts, iters=3):
    """Recta x = a*y + b por mínimos cuadrados, descartando puntos lejanos."""
    p = np.array(pts)
    keep = np.ones(len(p), bool)
    for _ in range(iters):
        a, b = np.polyfit(p[keep, 1], p[keep, 0], 1)
        res = np.abs(p[:, 0] - (a * p[:, 1] + b))
        keep = res < max(3.0, 2.5 * np.median(res[keep]))
    return float(a), float(b), keep


def main():
    img = make_image()
    pts = detect(img)
    yb = H - 1
    # separar por lado según la posición en su fila respecto del centro de la imagen
    left = [p for p in pts if p[0] < W / 2 - 5]
    right = [p for p in pts if p[0] > W / 2 + 5]
    aL, bL, kL = fit(left); aR, bR, kR = fit(right)
    xl, xr = aL * yb + bL, aR * yb + bR
    tl, tr, _ = truth(yb)
    centro = (xl + xr) / 2
    px_m = (xr - xl) / LANE_M
    corr_m = (W / 2 - centro) / px_m                      # >0: el auto está a la derecha del centro
    res = {
        "imagen": [W, H], "horizonte": HOR,
        "puntos": len(pts), "puntos_izq": len(left), "puntos_der": len(right),
        "descartados": int((~kL).sum() + (~kR).sum()),
        "recta_izq": [aL, bL], "recta_der": [aR, bR],
        "pie_detectado": [xl, xr], "pie_verdadero": [tl, tr],
        "error_px": [abs(xl - tl), abs(xr - tr)],
        "corrimiento_m": corr_m,
        "corrimiento_verdadero_m": (W / 2 - (tl + tr) / 2) / ((tr - tl) / LANE_M),
    }
    (HERE / "experiment.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    np.save(HERE / "experiment_img.npy", img.astype(np.float32))
    json.dump({"pts": pts, "keepL": kL.tolist(), "keepR": kR.tolist(), "left": left, "right": right},
              open(HERE / "experiment_pts.json", "w"))
    print(json.dumps({k: v for k, v in res.items() if k not in ("recta_izq", "recta_der")}, indent=1))


if __name__ == "__main__":
    main()
