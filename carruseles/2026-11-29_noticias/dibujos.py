"""Ilustraciones dibujadas por código para el carrusel del 29-nov-2026.

Wikimedia Commons no es accesible desde la sesión (proxy 403): cada lámina lleva un dibujo propio en blanco
y negro, sin logos ni marcas de terceros.

    python carruseles/2026-11-29_noticias/dibujos.py
"""
import math
from pathlib import Path
import numpy as np
import skia
from PIL import Image

HERE = Path(__file__).resolve().parent
W, H = 1600, 1000
FG = skia.Color4f(0.95, 0.95, 0.95, 1)
GR = skia.Color4f(0.55, 0.55, 0.55, 1)
DK = skia.Color4f(0.22, 0.22, 0.22, 1)
BOLD = skia.Typeface("DejaVu Sans", skia.FontStyle.Bold())


def pnt(c, stroke=0, a=1.0):
    p = skia.Paint(AntiAlias=True, Color4f=skia.Color4f(c.fR, c.fG, c.fB, a))
    if stroke:
        p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(stroke)
        p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
    return p


def lienzo():
    arr = np.zeros((H, W, 4), np.uint8); s = skia.Surface(arr); c = s.getCanvas()
    sh = skia.GradientShader.MakeRadial((W * 0.5, H * 0.45), 900,
                                        [skia.Color4f(0.17, 0.17, 0.17, 1), skia.Color4f(0.03, 0.03, 0.03, 1)])
    c.drawPaint(skia.Paint(Shader=sh))
    for x in range(0, W, 80): c.drawLine(x, 0, x, H, pnt(GR, 1, 0.08))
    for y in range(0, H, 80): c.drawLine(0, y, W, y, pnt(GR, 1, 0.08))
    return arr, c


def guardar(arr, nombre):
    """Reduce el dibujo y lo baja para que la cabecera de marca (logo y fecha) no lo tape."""
    im = Image.fromarray(arr[..., :3].copy())
    from PIL import ImageFilter
    bg = Image.new("RGB", im.size, (8, 8, 8))
    sm = im.resize((round(W * 0.8), round(H * 0.8)), Image.LANCZOS)
    m = Image.new("L", sm.size, 0); m.paste(255, (60, 60, sm.width - 60, sm.height))
    m = m.filter(ImageFilter.GaussianBlur(40))
    bg.paste(sm, ((W - sm.width) // 2, H - sm.height), m)
    bg.save(HERE / "img" / nombre, quality=95)


def candado(c, cx, cy, s=1.0, abierto=True):
    body = skia.RRect.MakeRectXY(skia.Rect(cx - 140 * s, cy - 40 * s, cx + 140 * s, cy + 180 * s), 30 * s, 30 * s)
    c.drawRRect(body, pnt(FG))
    arco = skia.Path(); arco.moveTo(cx - 90 * s, cy - 40 * s); arco.lineTo(cx - 90 * s, cy - 120 * s)
    arco.arcTo(skia.Rect(cx - 90 * s, cy - 210 * s, cx + 90 * s, cy - 30 * s), 180, 180, False)
    arco.lineTo(cx + 90 * s, cy - (150 if abierto else 40) * s)
    if abierto:
        m = skia.Matrix(); m.setRotate(-28, cx + 90 * s, cy - 40 * s); arco.transform(m)
    c.drawPath(arco, pnt(FG, 30 * s))
    c.drawCircle(cx, cy + 50 * s, 26 * s, pnt(DK)); c.drawRect(skia.Rect(cx - 10 * s, cy + 60 * s, cx + 10 * s, cy + 130 * s), pnt(DK))


def candado(c, cx, cy, s=1.0, abierto=True):
    body = skia.RRect.MakeRectXY(skia.Rect(cx - 140 * s, cy - 40 * s, cx + 140 * s, cy + 180 * s), 30 * s, 30 * s)
    c.drawRRect(body, pnt(FG))
    arco = skia.Path(); arco.moveTo(cx - 90 * s, cy - 40 * s); arco.lineTo(cx - 90 * s, cy - 120 * s)
    arco.arcTo(skia.Rect(cx - 90 * s, cy - 210 * s, cx + 90 * s, cy - 30 * s), 180, 180, False)
    arco.lineTo(cx + 90 * s, cy - (150 if abierto else 40) * s)
    if abierto:
        m = skia.Matrix(); m.setRotate(-28, cx + 90 * s, cy - 40 * s); arco.transform(m)
    c.drawPath(arco, pnt(FG, 30 * s))
    c.drawCircle(cx, cy + 50 * s, 26 * s, pnt(DK)); c.drawRect(skia.Rect(cx - 10 * s, cy + 60 * s, cx + 10 * s, cy + 130 * s), pnt(DK))



def nube():
    """Gran nube de datos con un escudo agrietado y radares conectados."""
    arr, c = lienzo()
    cx, cy = 800, 400
    for x, y, r in ((620, 430, 170), (800, 340, 220), (990, 430, 170), (700, 500, 150), (900, 500, 150)):
        c.drawCircle(x, y, r, pnt(GR, 0, 0.9))
    c.drawRect(skia.Rect(470, 450, 1140, 650), pnt(GR, 0, 0.9))
    sh = skia.Path(); sh.moveTo(cx, 280); sh.lineTo(cx + 120, 330); sh.lineTo(cx + 110, 470); sh.quadTo(cx + 80, 560, cx, 600)
    sh.quadTo(cx - 80, 560, cx - 110, 470); sh.lineTo(cx - 120, 330); sh.close()
    c.drawPath(sh, pnt(FG))
    cr = skia.Path(); cr.moveTo(cx - 10, 290); cr.lineTo(cx + 25, 380); cr.lineTo(cx - 20, 440); cr.lineTo(cx + 15, 520); cr.lineTo(cx - 5, 590)
    c.drawPath(cr, pnt(DK, 10))
    for k, x in enumerate((300, 800, 1300)):
        y = 860
        c.drawLine(cx, 650, x, y - 60, pnt(FG, 3, 0.5))
        c.drawArc(skia.Rect(x - 80, y - 80, x + 80, y + 80), 200, 140, False, pnt(FG, 8))
        c.drawLine(x, y, x + 50, y - 50, pnt(FG, 6)); c.drawCircle(x, y, 12, pnt(FG))
    guardar(arr, "nube.jpg")


def municipios():
    """Casitas (municipios) conectadas a un servidor abierto del que salen fichas de datos."""
    arr, c = lienzo()
    sx, sy = 800, 470
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(sx - 110, sy - 200, sx + 110, sy + 200), 14, 14), pnt(DK))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(sx - 110, sy - 200, sx + 110, sy + 200), 14, 14), pnt(FG, 6))
    for j in range(6):
        y = sy - 170 + j * 60
        c.drawRect(skia.Rect(sx - 85, y, sx + 85, y + 36), pnt(GR, 0, 0.5)); c.drawCircle(sx + 65, y + 18, 7, pnt(FG))
    candado(c, sx, sy - 330, 0.38, True)
    rng = np.random.default_rng(3)
    pos = [(200, 220), (240, 520), (200, 800), (1400, 220), (1360, 520), (1400, 800), (470, 120), (1130, 120), (470, 880), (1130, 880)]
    for hx, hy in pos:
        c.drawLine(sx, sy, hx, hy, pnt(GR, 3, 0.45))
        roof = skia.Path(); roof.moveTo(hx - 55, hy); roof.lineTo(hx, hy - 50); roof.lineTo(hx + 55, hy); roof.close()
        c.drawPath(roof, pnt(FG)); c.drawRect(skia.Rect(hx - 42, hy, hx + 42, hy + 52), pnt(FG))
        c.drawRect(skia.Rect(hx - 10, hy + 20, hx + 10, hy + 52), pnt(DK))
    for k in range(9):
        x = sx + 140 + rng.uniform(0, 260); y = sy - 120 + rng.uniform(-40, 260)
        c.save(); c.rotate(rng.uniform(-20, 20), x, y)
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x, y, x + 70, y + 46), 6, 6), pnt(FG, 0, 0.85))
        c.drawLine(x + 10, y + 16, x + 58, y + 16, pnt(DK, 4)); c.drawLine(x + 10, y + 30, x + 44, y + 30, pnt(DK, 4))
        c.restore()
    guardar(arr, "municipios.jpg")


def humanoide():
    """Robot humanoide genérico de pie, tomando una caja con las manos."""
    arr, c = lienzo()
    cx = 800
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(cx - 70, 90, cx + 70, 230), 50, 50), pnt(FG))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(cx - 52, 135, cx + 52, 180), 20, 20), pnt(DK))
    c.drawRect(skia.Rect(cx - 22, 230, cx + 22, 262), pnt(GR))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(cx - 130, 262, cx + 130, 560), 40, 40), pnt(FG))
    c.drawCircle(cx, 380, 26, pnt(DK))
    for s in (-1, 1):
        sx = cx + s * 150
        c.drawCircle(sx, 290, 34, pnt(GR))
        c.drawLine(sx, 300, sx + s * 30, 430, pnt(FG, 46)); c.drawLine(sx + s * 30, 430, cx + s * 90, 520, pnt(FG, 40))
        c.drawLine(cx + s * 70, 570, cx + s * 85, 760, pnt(FG, 56)); c.drawLine(cx + s * 85, 760, cx + s * 85, 930, pnt(FG, 50))
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(cx + s * 85 - 50, 920, cx + s * 85 + 50, 955), 12, 12), pnt(FG))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(cx - 100, 470, cx + 100, 600), 8, 8), pnt(GR))
    c.drawLine(cx - 100, 520, cx + 100, 520, pnt(DK, 5))
    c.drawRect(skia.Rect(cx - 110, 570, cx + 110, 600), pnt(DK, 0, 0))
    guardar(arr, "humanoide.jpg")


def cohete4():
    """Cohete despegando y cuatro satélites pequeños separándose en órbita."""
    arr, c = lienzo()
    rng = np.random.default_rng(8)
    for _ in range(90): c.drawCircle(rng.uniform(0, W), rng.uniform(0, 650), rng.uniform(1, 3), pnt(FG, 0, rng.uniform(0.2, 0.7)))
    c.drawArc(skia.Rect(250, 60, 1900, 900), 190, 70, False, pnt(GR, 4, 0.6))
    for k, (sx, sy) in enumerate(((760, 230), (950, 170), (1140, 150), (1330, 170))):
        c.drawRect(skia.Rect(sx - 24, sy - 24, sx + 24, sy + 24), pnt(FG))
        c.drawRect(skia.Rect(sx - 90, sy - 12, sx - 30, sy + 12), pnt(GR)); c.drawRect(skia.Rect(sx + 30, sy - 12, sx + 90, sy + 12), pnt(GR))
    cx, top, bot = 380, 330, 760
    for k in range(10):
        c.drawCircle(cx + rng.uniform(-70, 70), bot + 110 + k * 20, 60 + k * 9, pnt(GR, 0, 0.18))
    nose = skia.Path(); nose.moveTo(cx - 40, top + 90); nose.quadTo(cx, top - 40, cx + 40, top + 90); nose.close()
    c.drawPath(nose, pnt(FG)); c.drawRect(skia.Rect(cx - 40, top + 90, cx + 40, bot), pnt(FG))
    c.drawRect(skia.Rect(cx - 40, top + 220, cx + 40, top + 236), pnt(DK))
    fl = skia.Path(); fl.moveTo(cx - 30, bot); fl.quadTo(cx - 14, bot + 120, cx, bot + 170); fl.quadTo(cx + 14, bot + 120, cx + 30, bot); fl.close()
    c.drawPath(fl, pnt(FG, 0, 0.9))
    c.drawRect(skia.Rect(0, 930, W, H), pnt(DK))
    guardar(arr, "cohete4.jpg")


def router():
    """Router con antenas y un símbolo de wifi cortado; un celular sin señal al lado."""
    arr, c = lienzo()
    rx, ry = 650, 640
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(rx - 280, ry - 70, rx + 280, ry + 90), 30, 30), pnt(FG))
    for k in range(5): c.drawCircle(rx - 180 + k * 70, ry + 10, 12, pnt(DK if k % 2 else GR))
    for s in (-1, 1): c.drawLine(rx + s * 200, ry - 70, rx + s * 250, ry - 330, pnt(FG, 22))
    wx, wy = rx, ry - 160
    for k, r in enumerate((90, 170, 250)):
        c.drawArc(skia.Rect(wx - r, wy - r, wx + r, wy + r), 225, 90, False, pnt(GR, 26, 0.8))
    c.drawCircle(wx, wy, 24, pnt(GR))
    c.drawLine(wx - 230, wy - 230, wx + 120, wy + 60, pnt(FG, 22))
    px, py = 1250, 520
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(px - 120, py - 240, px + 120, py + 240), 34, 34), pnt(FG))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(px - 100, py - 200, px + 100, py + 200), 16, 16), pnt(DK))
    ar = skia.Path(); ar.addArc(skia.Rect(px - 45, py - 45, px + 45, py + 45), 0, 300)
    c.drawPath(ar, pnt(GR, 14))
    guardar(arr, "router.jpg")


def portadas():
    for n in ("nube", "humanoide", "cohete4", "municipios"):
        im = Image.open(HERE / "img" / f"{n}.jpg")
        bg = Image.new("RGB", im.size, im.getpixel((5, 5)))
        sm = im.resize((round(im.width * 0.72), round(im.height * 0.72)), Image.LANCZOS)
        bg.paste(sm, ((im.width - sm.width) // 2, im.height - sm.height))
        bg.save(HERE / "img" / f"{n}_p.jpg", quality=95)


if __name__ == "__main__":
    (HERE / "img").mkdir(exist_ok=True)
    nube(); municipios(); humanoide(); cohete4(); router(); portadas()
    print("ok")
