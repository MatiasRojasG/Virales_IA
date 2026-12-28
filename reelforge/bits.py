"""Estilo 8 bits de stheq.ia: lienzo de 270×480 px ampliado ×4 sin suavizar, tipografía de 8 px y música chiptune."""
import subprocess, wave
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
W, H, Z, FPS, SR = 270, 480, 4, 60, 48000
BG, FG, GRAY, DIM, RED = (10, 10, 10), (242, 242, 242), (154, 154, 154), (58, 58, 58), (224, 49, 49)
BLUE, YEL, GRN = (64, 156, 255), (255, 204, 51), (76, 201, 96)
_f = {}


def font(k=1): return _f.setdefault(k, ImageFont.truetype(str(ROOT / "assets/fonts/PressStart2P-Regular.ttf"), 8 * k))


class Bits:
    def __init__(self): self.im = Image.new("RGB", (W, H), BG); self.d = ImageDraw.Draw(self.im); self.d.fontmode = "1"
    def text(self, s, x, y, rgb=FG, k=1, align="c"):
        T = dict(zip("ÁÉÍÓÚÑ", "AEIOUN")); q = "".join(T.get(c, c) for c in s); f = font(k)
        w = self.d.textlength(q, font=f); x = round(x - (w / 2 if align == "c" else w if align == "r" else 0)); self.d.text((x, y), q, font=f, fill=rgb)
        for i, c in enumerate(s):                       # tildes propias: las de la fuente achican la mayúscula
            X = x + 8 * k * i
            if c == "Ñ": self.rect(X + k, y - 2 * k, X + 6 * k, y - k, rgb)
            elif c in T: self.rect(X + 4 * k, y - 3 * k, X + 6 * k, y - 2 * k, rgb); self.rect(X + 3 * k, y - 2 * k, X + 5 * k, y - k, rgb)
    def rect(self, x0, y0, x1, y1, rgb): self.d.rectangle([round(x0), round(y0), round(x1) - 1, round(y1) - 1], fill=rgb)
    def frame(self, x0, y0, x1, y1, rgb, w=1): self.d.rectangle([x0, y0, x1 - 1, y1 - 1], outline=rgb, width=w)
    def sprite(self, rows, x, y, pal, k=1):
        for j, r in enumerate(rows):
            for i, c in enumerate(r):
                if c in pal: self.rect(x + i * k, y + j * k, x + (i + 1) * k, y + (j + 1) * k, pal[c])
    def big(self): return self.im.resize((W * Z, H * Z), Image.NEAREST)


def tone(f, dur, kind="sq", vol=.2, f1=None, duty=.5, decay=4.0):
    t = np.arange(int(dur * SR)) / SR; fr = np.linspace(f, f1 or f, len(t)); p = np.cumsum(fr) / SR % 1
    y = np.where(p < duty, 1., -1.) if kind == "sq" else 4 * np.abs(p - .5) - 1 if kind == "tri" else np.repeat(np.random.default_rng(1).uniform(-1, 1, len(t) // 6 + 1), 6)[:len(t)]
    e = np.exp(-t * decay); e[-240:] *= np.linspace(1, 0, min(240, len(t))); return y * e * vol


def midi(n): return 440 * 2 ** ((n - 69) / 12)


def song(dur, bpm=150, fast=None):
    """Chiptune original: melodía cuadrada, bajo triangular y ruido. fast=(t0, t1): tramo con más densidad."""
    out = np.zeros(int(dur * SR) + SR); st = 60 / bpm / 2; ch = [(57, 60, 64), (53, 57, 60), (48, 52, 55), (55, 59, 62)]
    lead = [0, 1, 2, 1, 0, 2, 1, 2]
    def add(y, t): i = int(t * SR); out[i:i + len(y)] += y[:max(0, len(out) - i)]
    for k in range(int(dur / st)):
        t = k * st; c = ch[k // 8 % 4]; hot = fast and fast[0] <= t < fast[1]
        add(tone(midi(c[lead[k % 8]] + (24 if hot else 12)), st * .9, "sq", .055, duty=.25, decay=7), t)
        if k % 2 == 0 or hot: add(tone(midi(c[0] - 12), st * .95, "tri", .16, decay=3), t)
        if k % 4 == 2: add(tone(0, .09, "nz", .07, decay=40), t)
        if hot and k % 4 == 0: add(tone(140, .1, "tri", .22, f1=45, decay=20), t)
    return out[:int(dur * SR)]


SFX = dict(blip=lambda: tone(880, .07, vol=.16), sel=lambda: np.r_[tone(660, .06, vol=.16), tone(990, .1, vol=.16)], go=lambda: tone(1320, .35, vol=.18, decay=6),
           win=lambda: np.concatenate([tone(midi(n), .1, vol=.2, decay=5) for n in (72, 76, 79, 84)] + [tone(midi(88), .4, vol=.2)]),
           coin=lambda: np.r_[tone(988, .07, vol=.16, decay=2), tone(1319, .3, vol=.16)], low=lambda: tone(300, .3, vol=.18, f1=90))


def render(draw, dur, out, cues, fast=None):
    """draw(t) -> Bits. Codifica 1080×1920 a 60 fps y normaliza a ≈ −14,5 LUFS."""
    a = song(dur, fast=fast)
    for t, n, *g in cues:
        y = SFX[n]() * (g[0] if g else 1); i = int(t * SR); y = y[:max(0, len(a) - i)]; a[i:i + len(y)] += y
    a[-int(.05 * SR):] *= np.linspace(1, 0, int(.05 * SR)); a = np.clip(a / np.abs(a).max() * .8, -1, 1); wav = str(out) + ".wav"
    with wave.open(wav, "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.repeat((a * 32767).astype("<i2"), 2).tobytes())
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "60", "-i", "-", "-i", wav, "-vf", f"scale={W*Z}:{H*Z}:flags=neighbor",
                          "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", "-af", "loudnorm=I=-14.5:TP=-1.5:LRA=11", "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", str(out)], stdin=subprocess.PIPE)
    for i in range(round(dur * 60)): p.stdin.write(draw(i / 60).im.tobytes())
    p.stdin.close(); p.wait(); Path(wav).unlink()
