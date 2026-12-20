"""Experimento propio — sensor de desnivel de un robot aspiradora (simulación 1D con NumPy).

El robot avanza en línea recta por una pieza: piso de madera clara, una alfombra negra, más madera y,
al final, el borde de una escalera (escalón de 17 cm). Debajo lleva un sensor que emite luz infrarroja
hacia el suelo y mide cuánta vuelve.

Modelo (simplificado, supuestos propios, no de un fabricante):
- luz que vuelve ∝ reflectancia del suelo / distancia²  (fuente puntual y superficie difusa);
- sensor a 1,5 cm del piso; escalón de 17 cm → 18,5 cm;
- reflectancia infrarroja supuesta: madera clara 0,50; alfombra negra 0,04 (valores típicos de orden de magnitud);
- ruido de medición gaussiano del 2 % de la señal de la madera;
- regla del robot: si vuelve menos del 20 % de lo que devuelve el piso normal, «no hay piso» → frena.

Resultado esperado: el borde hace caer la señal a casi cero, y la alfombra negra también queda bajo el umbral,
por eso el robot la trata como un vacío (el fenómeno que describen Roborock, eufy e iRobot).
"""
import json
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
rng = np.random.default_rng(7)

x = np.linspace(0, 300, 601)                 # posición en cm
R_WOOD, R_RUG = 0.50, 0.04
H0, STEP = 1.5, 17.0
RUG = (110, 165)
EDGE = 250

refl = np.where((x >= RUG[0]) & (x < RUG[1]), R_RUG, R_WOOD)
h = np.where(x < EDGE, H0, H0 + STEP)
sig = refl / h ** 2
ref = R_WOOD / H0 ** 2
s = sig / ref                                # 1 = madera
s = np.clip(s + rng.normal(0, 0.02, s.size), 0, None)
THR = 0.20
alarm = s < THR

first_rug = float(x[np.argmax(alarm)])
after_rug = x > RUG[1]
first_edge = float(x[after_rug][np.argmax(alarm[after_rug])])
out = {
    "x": x[::2].round(2).tolist(), "s": s[::2].round(4).tolist(),
    "umbral": THR, "alfombra": RUG, "borde": EDGE,
    "media_madera": round(float(s[(x < RUG[0])].mean()), 3),
    "media_alfombra": round(float(s[(x >= RUG[0]) & (x < RUG[1])].mean()), 3),
    "media_vacio": round(float(s[x >= EDGE].mean()), 4),
    "alarma_alfombra_cm": first_rug, "alarma_borde_cm": first_edge,
    "supuestos": {"R_madera": R_WOOD, "R_alfombra": R_RUG, "altura_sensor_cm": H0, "escalon_cm": STEP},
}
(HERE / "experiment.json").write_text(json.dumps(out, indent=1))
print({k: v for k, v in out.items() if k not in ("x", "s")})
