"""Experimento propio: dos autos de 1700 kg y 150 kW de potencia máxima, uno eléctrico y uno a bencina.
Integra la aceleración 0–100 km/h con NumPy (paso 1 ms). Modelos simplificados, no son autos reales.
- Eléctrico: fuerza máxima constante (límite de corriente del motor) hasta la «velocidad base», luego potencia constante.
  Una sola marcha (reducción fija 9:1). Responde sin esperas.
- Bencina: curva de torque típica (sube con las rpm, máximo ≈ 4500 rpm, 150 kW a 6000 rpm), 6 marchas,
  0,35 s sin tracción en cada cambio, partida con embrague patinando a 2500 rpm.
Ambos: neumáticos con adherencia μ = 1,0 (límite de tracción), resistencia al aire y a la rodadura.
"""
import json, numpy as np
from pathlib import Path

m, g, r = 1700.0, 9.81, 0.33
rho, CdA, Crr, mu = 1.2, 0.65, 0.012, 1.0
P = 150e3
Fgrip = mu * m * g * 0.55          # peso sobre las ruedas motrices
def resist(v): return 0.5 * rho * CdA * v * v + Crr * m * g

def ev(v):
    G = 9.0; Tmax = 336.0           # N·m (≈ lo que agarran los neumáticos)
    F = Tmax * G / r                # ≈ 8455 N
    return min(F, P / max(v, 0.1), Fgrip)

rpm_pts = np.array([1000, 2000, 3000, 4000, 4500, 5000, 6000, 6500])
tq_pts  = np.array([150, 205, 240, 255, 258, 254, 239, 215])   # N·m (150 kW a 6000 rpm ≈ 239 N·m)
gears = [3.6, 2.2, 1.5, 1.15, 0.92, 0.75]; fd = 3.9
def ice_tq(rpm): return np.interp(rpm, rpm_pts, tq_pts)

def sim(kind, dt=1e-3, vmax=100/3.6):
    t = v = 0.0; gear = 0; shift = 0.0; ts, vs, shifts, pw, fs = [], [], [], [], []
    while v < vmax and t < 30:
        if kind == "ev":
            F = ev(v)
        else:
            ratio = gears[gear] * fd
            rpm = v / r * ratio * 60 / (2 * np.pi)
            if shift > 0:
                F = 0.0; shift -= dt
            else:
                if rpm >= 6400 and gear < len(gears) - 1:
                    gear += 1; shift = 0.35; shifts.append(round(t, 2)); F = 0.0
                else:
                    F = min(ice_tq(max(rpm, 2500)) * ratio / r, Fgrip)
        if kind == "ice" and t < 0.4: F *= t / 0.4     # el motor sube de vueltas al acelerar (0,4 s)
        pw.append(F * v); fs.append(F)
        a = (F - resist(v)) / m
        v += a * dt; t += dt
        ts.append(t); vs.append(v * 3.6)
    sim.pw = np.mean(pw) / P; sim.fs = np.array(fs)
    return t, np.array(ts), np.array(vs), shifts

out = {}
for k in ("ev", "ice"):
    t, ts, vs, sh = sim(k)
    idx = np.linspace(0, len(ts) - 1, 120).astype(int)
    out[k] = {"t100": round(t, 2), "curve": [[round(ts[i], 3), round(vs[i], 2), round(float(sim.fs[i]))] for i in np.linspace(0, len(ts) - 1, 400).astype(int)], "shifts": sh,
              "pmean": round(sim.pw, 2), "v1s": round(float(np.interp(1.0, ts, vs)), 1), "v2s": round(float(np.interp(2.0, ts, vs)), 1)}
    print(k, "0-100:", round(t, 2), "s · a 1 s:", out[k]["v1s"], "km/h · a 2 s:", out[k]["v2s"], "· cambios:", sh, "· potencia media usada:", round(sim.pw*100), "%")
# fuerza en la rueda vs velocidad (para el gráfico)
vv = np.linspace(0.5, 100, 100) / 3.6
out["force"] = {"v": list(np.round(vv * 3.6, 1)),
                "ev": [round(ev(x)) for x in vv],
                "ice": [round(max(min(ice_tq(max(x / r * gr * fd * 60 / (2 * np.pi), 2500)) * gr * fd / r, Fgrip) * (x / r * gr * fd * 60 / (2 * np.pi) <= 6500) for gr in gears)) for x in vv]}
Path(__file__).with_name("sim.json").write_text(json.dumps(out))
