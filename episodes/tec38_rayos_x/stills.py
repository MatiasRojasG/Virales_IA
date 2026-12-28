"""Cuadros de control en paralelo: python stills.py salida.png t1 t2 … (o un paso en s, p. ej. p2)."""
import sys; from pathlib import Path
from multiprocessing import Pool
sys.path[:0] = [str(Path(__file__).resolve().parents[2]), str(Path(__file__).resolve().parent)]
from PIL import Image
from reelforge.timeline import Timeline
from reelforge import render as R
import scenes; from script import *
H = Path(__file__).resolve().parent
tl = Timeline(BEATS, H / "build/tts", voice=VOICE, rate=RATE, pitch=PITCH); scenes.setup(tl, None, EPISODE)
def one(t): return R.render_still(scenes.draw_frame if t >= 0 else scenes.draw_cover, max(t, 0), H / f"build/s_{t:.2f}.png")
if __name__ == "__main__":
    a = sys.argv[2:]
    ts = [float(a[0][1:]) * k + .05 for k in range(int(tl.duration / float(a[0][1:])) + 1)] if a[0][0] == "p" else [float(x) if x[0].isdigit() or x[0] == "-" else scenes.CUE[x.split("+")[0]] + float(x.split("+")[1]) for x in a]
    print(f"{tl.duration:.2f} s", [round(t, 1) for t in ts])
    with Pool(4) as p: fs = p.map(one, ts)
    W = 7; ims = [Image.open(f).resize((288, 512)) for f in fs]; s = Image.new("RGB", (288 * W, 512 * -(-len(ims) // W)))
    for i, im in enumerate(ims): s.paste(im, (i % W * 288, i // W * 512))
    s.save(sys.argv[1])
