"""Experimento propio: huella acústica al estilo de Wang (2003, ISMIR) con NumPy.

    python episodes/tec19_shazam/experiment.py

1. Se crean N «canciones» sintéticas (melodía con armónicos + bajo + percusión), 30 s, 8 kHz.
2. Huella: espectrograma → picos locales («constelación») → pares de picos (ancla + vecinos) → código (f1, f2, Δt).
3. Consulta: 5 s de una canción mezclada con «ruido de bar» (voces simuladas + ruido rosa + golpes de vasos)
   con MÁS potencia que la música (SNR negativa).
4. Búsqueda: cada código de la consulta se busca en el índice; se cuenta cuántos coinciden con el MISMO desfase
   temporal por canción. Gana la canción con más coincidencias alineadas.
Guarda resultados.json y datos.npz (constelaciones para las animaciones).
"""
from __future__ import annotations
import json
from collections import defaultdict
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
FS = 8000; NFFT = 1024; HOP = 256
rng = np.random.default_rng(7)


def song(seed, dur=30.0):
    r = np.random.default_rng(seed)
    n = int(dur * FS); x = np.zeros(n); t = np.arange(n) / FS
    scale = np.array([0, 2, 3, 5, 7, 8, 10, 12, 14, 15])
    root = r.uniform(180, 330)
    pos = 0
    while pos < n:
        d = int(FS * r.choice([0.15, 0.25, 0.25, 0.5, 0.75]))
        f = root * 2 ** (r.choice(scale) / 12)
        seg = slice(pos, min(pos + d, n)); tt = t[seg] - t[pos]
        env = np.exp(-tt * r.uniform(2, 6)) * (1 - np.exp(-tt * 200))
        for h, a in ((1, 1.0), (2, 0.5), (3, 0.3), (4, 0.15)):
            x[seg] += a * env * np.sin(2 * np.pi * f * h * tt + r.uniform(0, 6.28))
        pos += d
    # bajo
    pos = 0; bass = root / 4
    while pos < n:
        d = int(FS * 0.5); seg = slice(pos, min(pos + d, n)); tt = t[seg] - t[pos]
        fb = bass * 2 ** (r.choice([0, 5, 7, 3]) / 12)
        x[seg] += 0.6 * np.exp(-tt * 3) * np.sin(2 * np.pi * fb * tt); pos += d
    # percusión
    for k in range(0, n, int(FS * 0.25)):
        if r.random() < 0.6:
            L = min(400, n - k); x[k:k + L] += 0.3 * r.standard_normal(L) * np.exp(-np.arange(L) / 60)
    return x / np.std(x)


def bar_noise(n, seed):
    r = np.random.default_rng(seed); t = np.arange(n) / FS
    # ruido rosa
    w = r.standard_normal(n); W = np.fft.rfft(w); f = np.fft.rfftfreq(n, 1 / FS); f[0] = 1
    pink = np.fft.irfft(W / np.sqrt(f), n)
    # voces: varias personas hablando (tono que sube y baja + formantes, en sílabas)
    voices = np.zeros(n)
    for p in range(6):
        f0 = r.uniform(100, 240) * (1 + 0.08 * np.sin(2 * np.pi * r.uniform(0.5, 2) * t + r.uniform(0, 6)))
        ph = 2 * np.pi * np.cumsum(f0) / FS
        v = sum(np.sin(h * ph) / h for h in range(1, 12))
        syl = (np.sin(2 * np.pi * r.uniform(3, 5) * t + r.uniform(0, 6)) > r.uniform(-0.3, 0.3)).astype(float)
        on = np.repeat(r.random(int(n / FS * 2) + 1) < 0.7, FS // 2)[:n]
        voices += v * syl * on
    # golpes de vasos
    clinks = np.zeros(n)
    for _ in range(int(n / FS * 1.5)):
        k = r.integers(0, n - 800); fc = r.uniform(2000, 3600)
        tt = np.arange(800) / FS; clinks[k:k + 800] += np.sin(2 * np.pi * fc * tt) * np.exp(-tt * 40)
    z = pink / np.std(pink) + 1.3 * voices / np.std(voices) + 0.5 * clinks / (np.std(clinks) + 1e-9)
    return z / np.std(z)


def spec(x):
    win = np.hanning(NFFT); n = 1 + (len(x) - NFFT) // HOP
    fr = np.stack([x[i * HOP:i * HOP + NFFT] * win for i in range(n)])
    return 20 * np.log10(np.abs(np.fft.rfft(fr, axis=1)).T + 1e-6)     # (freq, tiempo)


def peaks(S, nb=(9, 9), per_sec=12):
    from scipy.ndimage import maximum_filter
    m = (S == maximum_filter(S, size=(2 * nb[0] + 1, 2 * nb[1] + 1))) & (S > np.median(S) + 10)
    f, t = np.nonzero(m)
    secs = S.shape[1] * HOP / FS; keep = int(per_sec * secs)
    o = np.argsort(S[f, t])[::-1][:keep]
    f, t = f[o], t[o]; o = np.argsort(t)
    return f[o], t[o]


def hashes(f, t, fan=6, dt_max=50, df_max=80):
    out = []
    for i in range(len(t)):
        c = 0
        for j in range(i + 1, len(t)):
            dt = t[j] - t[i]
            if dt > dt_max: break
            if dt < 1 or abs(int(f[j]) - int(f[i])) > df_max: continue
            out.append(((int(f[i]), int(f[j]), int(dt)), int(t[i]))); c += 1
            if c >= fan: break
    return out


def main(N=300, Q=60, snr_db=-6.0, qdur=5.0):
    songs = [song(1000 + k) for k in range(N)]
    index = defaultdict(list); nh = 0
    for k, s in enumerate(songs):
        f, t = peaks(spec(s))
        for h, t1 in hashes(f, t):
            index[h].append((k, t1)); nh += 1
    ok = 0; fracs = []; margins = []; demo = None
    for q in range(Q):
        k = int(rng.integers(0, N)); st = int(rng.uniform(0, 30 - qdur - 0.5) * FS)
        clean = songs[k][st:st + int(qdur * FS)]
        noise = bar_noise(len(clean), 5000 + q) * 10 ** (-snr_db / 20)
        x = clean + noise
        f, t = peaks(spec(x)); hq = hashes(f, t)
        votes = defaultdict(int)
        for h, tq in hq:
            for (kk, ts) in index.get(h, ()):
                votes[(kk, ts - tq)] += 1
        best = defaultdict(int)
        for (kk, off), v in votes.items(): best[kk] = max(best[kk], v)
        ranking = sorted(best.items(), key=lambda kv: -kv[1])
        win = ranking[0][0] if ranking else -1
        ok += win == k
        true_off = st // HOP
        good = max((v for (kk, off), v in votes.items() if kk == k and abs(off - true_off) <= 1), default=0)
        fracs.append(good / max(len(hq), 1))
        other = max((v for kk, v in best.items() if kk != k), default=0)
        margins.append((good, other))
        if demo is None and win == k:
            fs_, ts_ = peaks(spec(songs[k][st - 2 * FS: st + int((qdur + 2) * FS)]))
            fc, tc = peaks(spec(clean))
            demo = dict(song=k, q_f=f, q_t=t, s_f=fs_, s_t=ts_, c_f=fc, c_t=tc, off=2 * FS // HOP,
                        S_noisy=spec(x).astype(np.float32), S_clean=spec(clean).astype(np.float32),
                        wave_clean=clean[:FS * 2].astype(np.float32), wave_noisy=x[:FS * 2].astype(np.float32),
                        good=good, nq=len(hq))
    pm = float(10 * np.log10(np.mean(clean ** 2) / np.mean(noise ** 2)))
    res = dict(canciones=N, consultas=Q, segundos_consulta=qdur, snr_db=snr_db,
               ruido_vs_musica=f"ruido {10 ** (-snr_db / 10):.1f} veces más potente que la música",
               aciertos=ok, porcentaje_aciertos=round(100 * ok / Q, 1),
               mediana_codigos_alineados_pct=round(100 * float(np.median(fracs)), 1),
               mediana_alineados=int(np.median([g for g, o in margins])),
               mediana_mejor_otra=int(np.median([o for g, o in margins])),
               codigos_indice=nh, demo_alineados=demo["good"], demo_codigos=demo["nq"])
    (HERE / "resultados.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
    np.savez_compressed(HERE / "datos.npz", **{k: v for k, v in demo.items() if not isinstance(v, int)},
                        meta=np.array([demo["song"], demo["off"], demo["good"], demo["nq"]]))
    print(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
