"""Radiografía simulada de una mano (NumPy): ley de Beer-Lambert + conteo de fotones (ruido de Poisson).

Mano geométrica (mm): carne y huesos con corteza y centro esponjoso. Haz paralelo de 30 keV, sin dispersión.
Coeficientes: composición ICRU-44, calculados con xraylib. Genera resultados.json y mano.npz (radiografía por etapas y piel).
"""
import json
from pathlib import Path
import numpy as np
from scipy import ndimage as ND

HERE = Path(__file__).parent
KEV = 30.0
SOFT = ({1: .102, 6: .143, 7: .034, 8: .708, 11: .002, 15: .003, 16: .003, 17: .002, 19: .003}, 1.06)
BONE = ({1: .034, 6: .155, 7: .042, 8: .435, 11: .001, 12: .002, 15: .103, 16: .003, 20: .225}, 1.92)
S = 4                                   # px por mm
W, H = 160, 215


def mu(mat):
    import xraylib as X
    comp, rho = mat
    return sum(w * X.CS_Total(z, KEV) for z, w in comp.items()) / sum(comp.values()) * rho      # 1/cm


yy, xx = np.mgrid[0:H * S, 0:W * S] / S
xx = xx + 5                              # deja aire a la derecha del pulgar


def capsule(a, b):
    a, b = np.array(a, float), np.array(b, float); d = b - a
    u = np.clip(((xx - a[0]) * d[0] + (yy - a[1]) * d[1]) / (d @ d), 0, 1)
    return np.hypot(xx - a[0] - u * d[0], yy - a[1] - u * d[1]), u


MCP = [(104, 108), (84, 102), (64, 107), (46, 118)]
TIP = [(117, 38), (88, 22), (55, 34), (22, 62)]
BASE = [(98, 147), (86, 146), (75, 148), (65, 152)]
RAD = [8.6, 8.8, 8.3, 7.2]
THUMB = [(111, 157), (131, 129), (145, 104), (152, 82)]


def build():
    m = np.zeros(xx.shape, bool)
    for p, q, r in zip(MCP, TIP, RAD): m |= capsule(p, q)[0] < r
    for p, q in zip(MCP, BASE): m |= capsule(p, q)[0] < 12
    for p, q, r in ((THUMB[0], THUMB[1], 14), (THUMB[1], THUMB[2], 10.5), (THUMB[2], THUMB[3], 9.5), ((82, 150), (110, 150), 20),
                    ((66, 230), (68, 160), 17), ((94, 230), (92, 160), 17), ((80, 230), (80, 150), 17), ((104, 118), (118, 140), 11)):
        m |= capsule(p, q)[0] < r
    m = ND.gaussian_filter(m.astype(float), 2.0 * S) > 0.5
    pad = np.pad(m, ((0, 60 * S), (0, 0)), mode="edge")
    d = ND.distance_transform_edt(pad)[:H * S] / S
    R = 9.0; e = np.minimum(d, R)
    T = 2 * np.sqrt(R * R - (R - e) ** 2) + 0.5 * np.clip(d - R, 0, 16)
    T = ND.gaussian_filter(T, 0.6 * S) * m

    B = np.zeros_like(T)
    def bone(a, b, rs, r0, r1):
        nonlocal B
        dd, u = capsule(a, b)
        r = rs + np.where(u < .5, r0 - rs, r1 - rs) * np.abs(2 * u - 1) ** 3
        f = lambda rr: 2 * np.sqrt(np.clip(rr * rr - dd * dd, 0, None))
        hollow = 0.62 * (1 - 0.5 * np.abs(2 * u - 1) ** 3)
        B = np.maximum(B, f(r) - 0.72 * f(r * hollow))
    def seg(p, q, u0, u1, g=1.2):
        p, q = np.array(p, float), np.array(q, float); L = np.hypot(*(q - p)); return p + (q - p) * (u0 + g / L), p + (q - p) * (u1 - g / L)
    for b, p, q, r in zip(BASE, MCP, TIP, RAD):
        k = r / 8.6
        bone(*seg(b, p, .06, .93), 3.7 * k, 6.0 * k, 6.4 * k)
        bone(*seg(p, q, .09, .47), 3.7 * k, 5.8 * k, 4.9 * k)
        bone(*seg(p, q, .55, .76), 3.1 * k, 4.8 * k, 4.0 * k)
        bone(*seg(p, q, .835, .965), 2.1 * k, 4.0 * k, 2.9 * k)
    bone(*seg(THUMB[0], THUMB[1], .1, .88), 4.8, 6.8, 6.6)
    bone(*seg(THUMB[1], THUMB[2], .2, .85), 4.1, 5.9, 5.0)
    bone(*seg(THUMB[2], THUMB[3], .2, .92), 2.9, 5.0, 3.6)
    for x, y, a, b in ((100, 157, 6.2, 5.5), (88, 157, 6.6, 6.2), (76, 159, 6.0, 6.0), (66, 163, 4.8, 5.2), (102, 169, 6.6, 6.0), (88, 171, 7.0, 6.0), (74, 172, 5.6, 5.4)):
        q = np.clip(1 - ((xx - x) / a) ** 2 - ((yy - y) / b) ** 2, 0, None); B = np.maximum(B, 1.45 * a * np.sqrt(q))
    bone((97, 235), (95, 189), 7.0, 7.0, 11.5); bone((66, 235), (67, 190), 5.4, 5.4, 7.2)
    B = np.minimum(ND.gaussian_filter(B, 0.25 * S), T * 0.9)
    return T, B, m


def main():
    ms, mb = mu(SOFT), mu(BONE)
    soft2 = float(np.exp(-ms * 2)); mix = float(np.exp(-ms * 1 - mb * 1))
    print(f"mu/rho 30 keV: carne {ms/1.06:.3f}, hueso {mb/1.92:.3f} cm2/g | 2 cm de carne pasa {soft2:.1%} | 1 cm carne + 1 cm hueso compacto {mix:.1%}")
    T, B, m = build()
    tr = np.exp(-(ms * (T - B) + mb * B) / 10)
    rng = np.random.default_rng(38)
    small = tr.reshape(H * S // 2, 2, W * S // 2, 2).mean((1, 3))
    lo, hi = 0.0, float(np.quantile(-np.log(tr[m]), .965))
    show = lambda q: np.clip((-np.log(np.clip(q, 1e-3, None)) - lo) / (hi - lo), 0, 1) ** 1.05
    N = [0.4, 1, 2.5, 6, 16, 45, 140, 600]; acc = np.zeros_like(small); prev = 0; st = []
    for n in N:
        acc += rng.poisson(small * (n - prev)); prev = n
        st.append((show(acc / n) * 255).astype(np.uint8))
    final = (show(tr) * 255).astype(np.uint8)
    # piel: relieve iluminado con la misma geometría
    d = ND.distance_transform_edt(np.pad(m, ((0, 240), (0, 0)), mode="edge"))[:H * S] / S
    lum = 0.70 + 0.30 * np.clip(ND.gaussian_filter(np.minimum(d, 6) / 6, 0.8 * S), 0, 1)
    for p, q, r in [*zip(MCP, TIP, RAD), (THUMB[1], THUMB[3], 9.5)]:
        p, q = np.array(p, float), np.array(q, float); u = (q - p) / np.hypot(*(q - p)); v = np.array([-u[1], u[0]])
        for f in ((.5, .8) if r != 9.5 else (.5,)):                                            # pliegues de los nudillos
            c = p + (q - p) * f
            for o in (-1.3, 1.3): lum *= 1 - .20 * np.exp(-(((xx - c[0]) * u[0] + (yy - c[1]) * u[1] - o) / .45) ** 2 - (((xx - c[0]) * v[0] + (yy - c[1]) * v[1]) / (r * .5)) ** 4)
    skin = np.clip(lum[..., None] * np.array([201, 162, 126]), 0, 255)
    for p, q, r in [*zip(MCP, TIP, RAD), (THUMB[2], THUMB[3], 9.0)]:                            # uñas
        p, q = np.array(p, float), np.array(q, float); u = (q - p) / np.hypot(*(q - p)); c = q + u * r * .15
        l = (xx - c[0]) * u[0] + (yy - c[1]) * u[1]; w = (xx - c[0]) * -u[1] + (yy - c[1]) * u[0]
        k = np.clip((1 - (np.abs(l) / (r * .68)) ** 3 - (np.abs(w) / (r * .56)) ** 3) * 6, 0, 1)[..., None]
        skin = skin * (1 - k) + np.array([232, 203, 180]) * k
    edge = ND.gaussian_filter(m.astype(float), 0.25 * S)
    np.savez_compressed(HERE / "mano.npz", etapas=np.array(st), final=final, piel=np.dstack([skin, edge * 255]).astype(np.uint8))
    json.dump(dict(kev=KEV, mu_carne=ms, mu_hueso=mb, pasa_carne_2cm=soft2, pasa_1cm_carne_1cm_hueso=mix, fotones=N), open(HERE / "resultados.json", "w"), indent=1)
    return final, st, skin, edge


if __name__ == "__main__":
    main()
