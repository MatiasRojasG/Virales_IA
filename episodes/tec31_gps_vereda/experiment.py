"""Experimento propio: ¿por qué el GPS te cruza de vereda entre edificios? (NumPy)

Calle de 20 m entre dos edificios altos (eje x cruza la calle; y a lo largo de ella; z hacia arriba).
Peatón en la vereda izquierda (x = -7 m). 8 satélites a 20.200 km en direcciones repartidas por el cielo.
Pseudodistancia = distancia + sesgo de reloj del teléfono + ruido de 0,5 m.
- Cielo abierto: todas las señales directas.
- Entre edificios: las señales cuya línea directa choca con un edificio no llegan; si la señal rebota en la
  fachada de enfrente y alcanza al peatón, llega con un camino más largo (reflexión especular en el plano de la
  fachada). Las que no llegan ni directas ni rebotadas se descartan.
Solución por mínimos cuadrados (Gauss-Newton) con 4 incógnitas (x, y, z, sesgo); la altura se fija al suelo
(como hacen muchos receptores en la calle) para comparar solo la posición horizontal.
Supuestos propios, simplificados: no es un modelo de un receptor real.
"""
import json
from pathlib import Path
import numpy as np

R_SAT = 20_200_000.0
HALF = 10.0        # media calle (fachadas en x = ±10)
HB = 25.0          # altura de los edificios (unos 8 pisos)
USER = np.array([-7.0, 0.0, 1.2])
rng = np.random.default_rng(7)

# cielo: 14 satélites con azimut uniforme y elevación ≥ 15° (semilla fija; varias constelaciones)
_r = np.random.default_rng(100)
SKY = list(zip(_r.uniform(0, 360, 14).round(), np.degrees(np.arcsin(_r.uniform(np.sin(np.radians(15)), 1, 14))).round()))


def unit(az, el):
    a, e = np.radians(az), np.radians(el)
    return np.array([np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e)])


def blocked(p, u):
    """¿La línea desde p en dirección u choca con un edificio (|x| >= HALF, z < HB)?"""
    if abs(u[0]) < 1e-9: return False
    wall = HALF if u[0] > 0 else -HALF
    s = (wall - p[0]) / u[0]
    return s > 0 and p[2] + s * u[2] < HB


def paths(city):
    out = []
    for az, el in SKY:
        u = unit(az, el); sat = USER + R_SAT * u
        if not city or not blocked(USER, u):
            out.append(dict(az=az, el=el, kind="directa", extra=0.0, sat=sat)); continue
        # rebote en la fachada contraria a la dirección del satélite
        wall = -HALF if u[0] > 0 else HALF
        img = USER.copy(); img[0] = 2 * wall - USER[0]          # imagen especular del peatón
        d_img = np.linalg.norm(sat - img); d = np.linalg.norm(sat - USER)
        # punto de rebote y comprobación: el tramo satélite→rebote no debe chocar con el otro edificio
        v = (img - sat) / d_img
        s = (wall - sat[0]) / v[0]; hit = sat + s * v
        if hit[2] < HB and hit[2] > 0 and not blocked(hit, -v):
            out.append(dict(az=az, el=el, kind="rebotada", extra=float(d_img - d), sat=sat))
    return out


def solve(obs, fix_z=True):
    x = np.array([0.0, 0.0, USER[2], 0.0])
    for _ in range(20):
        H, r = [], []
        for o in obs:
            d = np.linalg.norm(o["sat"] - x[:3])
            H.append(np.r_[-(o["sat"] - x[:3]) / d, 1.0]); r.append(o["rho"] - (d + x[3]))
        H, r = np.array(H), np.array(r)
        if fix_z: H[:, 2] = 0
        dx = np.linalg.lstsq(H, r, rcond=None)[0]; x += dx
        if np.linalg.norm(dx) < 1e-6: break
    return x


def run(city, n=200, solo_directas=False):
    obs = paths(city); sols = []
    if solo_directas: obs = [o for o in obs if o["kind"] == "directa"]
    for k in range(n):
        for o in obs:
            o["rho"] = np.linalg.norm(o["sat"] - USER) + 30.0 + o["extra"] + rng.normal(0, 0.5)
        sols.append(solve(obs)[:2])
    return obs, np.array(sols)


res = {}
for name, city, sd in (("abierto", False, False), ("ciudad", True, False), ("corregido", True, True)):
    obs, s = run(city, solo_directas=sd)
    m = s.mean(0)
    res[name] = dict(n=len(obs), rebotadas=sum(o["kind"] == "rebotada" for o in obs),
                     extras=[round(o["extra"], 1) for o in obs if o["kind"] == "rebotada"],
                     x=round(float(m[0]), 2), y=round(float(m[1]), 2),
                     error=round(float(np.hypot(m[0] - USER[0], m[1] - USER[1])), 2),
                     nube=[[round(float(a), 2), round(float(b), 2)] for a, b in s[:40]])
    print(name, {k: v for k, v in res[name].items() if k != "nube"})
res["usuario"] = USER[:2].tolist(); res["media_calle"] = HALF; res["alto"] = HB
res["cielo"] = [dict(az=float(a), el=float(e), tipo=next((o["kind"] for o in paths(True) if o["az"] == a and o["el"] == e), "tapada"))
                for a, e in SKY]
Path(__file__).with_name("experiment.json").write_text(json.dumps(res, ensure_ascii=False))
