"""Experimento propio (NumPy/SciPy): temblor de la mano, filtro y escala de movimiento.

Modelo simple (no es el algoritmo de ningún robot comercial):
- Mano: trayectoria lenta (la intención, < 1 Hz) + temblor fisiológico de ≈10 Hz y ≈0,1 mm de amplitud
  (la literatura lo sitúa en 8–12 Hz y unas decenas a ~200 µm; ver README).
- Filtro: pasa-bajos Butterworth de 2.º orden a 4 Hz (deja pasar lo lento, atenúa lo rápido).
- Escala 7:1 (como el ajuste «fino» de Prasad et al., 2004): la punta se mueve 1/7 de lo que se mueve la mano.
Mide la amplitud RMS del temblor que llega a la punta en cada etapa.
"""
import json
from pathlib import Path
import numpy as np
from scipy.signal import butter, lfilter

HERE = Path(__file__).resolve().parent
rng = np.random.default_rng(7)
FS = 1000
t = np.arange(0, 3.0, 1 / FS)
# intención: curva suave en 2D (mm)
ix = 12 * np.sin(2 * np.pi * 0.25 * t) ; iy = 6 * np.sin(2 * np.pi * 0.4 * t + 0.6)
# temblor ≈10 Hz con amplitud y fase que varían lentamente, amplitud RMS ≈ 0,1 mm
def tremor(seed):
    r = np.random.default_rng(seed)
    f = 10 + 0.6 * np.sin(2 * np.pi * 0.3 * t + r.uniform(0, 6))
    ph = 2 * np.pi * np.cumsum(f) / FS + r.uniform(0, 6)
    amp = 1 + 0.25 * np.sin(2 * np.pi * 0.5 * t + r.uniform(0, 6))
    s = amp * np.sin(ph) + 0.15 * r.standard_normal(len(t))
    return 0.1 * s / np.sqrt(np.mean(s ** 2))
tx, ty = tremor(1), tremor(2)
hx, hy = ix + tx, iy + ty
b, a = butter(2, 4 / (FS / 2))
fx, fy = lfilter(b, a, hx), lfilter(b, a, hy)
# temblor residual = salida filtrada − intención filtrada (quita el retraso del filtro de la comparación)
gx, gy = lfilter(b, a, ix), lfilter(b, a, iy)
skip = FS // 2
rms = lambda x, y: float(np.sqrt(np.mean(x[skip:] ** 2 + y[skip:] ** 2)) * 1000)  # µm
res = {
    "temblor_mano_um": rms(tx, ty),
    "tras_filtro_um": rms(fx - gx, fy - gy),
    "tras_filtro_y_escala_7_um": rms(fx - gx, fy - gy) / 7,
    "solo_escala_7_um": rms(tx, ty) / 7,
}
res["reduccion_total_x"] = res["temblor_mano_um"] / res["tras_filtro_y_escala_7_um"]
print(json.dumps(res, indent=1))
(HERE / "resultados.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
ds = 4  # 250 Hz para la animación
np.savez_compressed(HERE / "datos.npz", t=t[::ds], ix=ix[::ds], iy=iy[::ds], tx=tx[::ds], ty=ty[::ds],
                    fx=fx[::ds], fy=fy[::ds])
