"""Cálculos propios del reel de los lentes con pantalla (óptica básica, NumPy).

1. Vidrio (n = 1,5) → aire: cuánta luz se refleja según la inclinación (Fresnel). Desde el ángulo crítico, toda.
2. Letra escrita en el lente a 2 cm del ojo, con el ojo enfocado lejos: tamaño del borrón frente al de la letra.
3. Cuatro espejos parciales: qué fracción debe desviar cada uno para que todos entreguen la misma luz.

    python episodes/tec37_lentes_mensaje/experiment.py
"""
import json
from pathlib import Path
import numpy as np
N = 1.5
deg = np.arange(0, 90)
i = np.radians(deg); s = N * np.sin(i); ci = np.cos(i)
ct = np.sqrt(np.clip(1 - s ** 2, 0, None))
rs = ((N * ci - ct) / (N * ci + ct)) ** 2; rp = ((ci - N * ct) / (ci + N * ct)) ** 2
refl = np.where(s >= 1, 1.0, (rs + rp) / 2)
crit = float(np.degrees(np.arcsin(1 / N)))
pupila, dist, letra = 4.0, 20.0, 5.0                              # mm
borron = float(np.degrees(pupila / dist)); ang_letra = float(np.degrees(letra / dist))
n = 4; out = 0.12                                                 # cada espejo entrega 12 % de la luz que entró
left, R = 1.0, []
for _ in range(n): R.append(out / left); left -= out
res = dict(critico=crit, reflejo=[round(float(v), 4) for v in refl], borron_grados=borron, letra_grados=ang_letra, espejos=[round(r, 3) for r in R])
json.dump(res, open(Path(__file__).parent / "resultados.json", "w"))
print({k: v for k, v in res.items() if k != "reflejo"}, "reflejo a 0, 30, 48 grados:", refl[[0, 30, 48]])
