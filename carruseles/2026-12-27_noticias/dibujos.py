"""Ilustraciones propias (sin logos de terceros) del carrusel del 27-dic-2026.

    python carruseles/2026-12-27_noticias/dibujos.py
"""
import importlib.util, math
from pathlib import Path
import skia
HERE = Path(__file__).resolve().parent
sp = importlib.util.spec_from_file_location("dib", HERE.parent / "2026-11-29_noticias" / "dibujos.py")
D = importlib.util.module_from_spec(sp); sp.loader.exec_module(D)
D.HERE = HERE
FG, GR, DK, pnt, lienzo, guardar = D.FG, D.GR, D.DK, D.pnt, D.lienzo, D.guardar
R = skia.Rect


def rr(c, x0, y0, x1, y1, r, p): c.drawRRect(skia.RRect.MakeRectXY(R(x0, y0, x1, y1), r, r), p)


def poly(c, pts, p, close=True):
    q = skia.Path(); q.moveTo(*pts[0]); [q.lineTo(*a) for a in pts[1:]]
    if close: q.close()
    c.drawPath(q, p)


def ficha():
    """Ficha de cliente (nombre, dirección, teléfono) y candado abierto."""
    arr, c = lienzo()
    rr(c, 330, 230, 1030, 760, 40, pnt(FG)); rr(c, 380, 290, 600, 560, 24, pnt(GR))
    c.drawCircle(490, 385, 52, pnt(DK)); c.save(); c.clipRect(R(380, 290, 600, 560)); c.drawCircle(490, 560, 100, pnt(DK)); c.restore()
    for k, w in enumerate((330, 260, 300, 200)): rr(c, 650, 310 + k * 66, 650 + w, 336 + k * 66, 10, pnt(DK if k == 0 else GR))
    for k in range(2): rr(c, 380, 620 + k * 56, 900 - k * 160, 644 + k * 56, 10, pnt(GR))
    c.drawCircle(1090, 690, 200, pnt(DK)); c.drawCircle(1090, 690, 200, pnt(GR, 8)); D.candado(c, 1090, 700, 0.72)
    guardar(arr, "ficha.jpg")


def memoria():
    """Memoria apilada: ocho capas sobre una base."""
    arr, c = lienzo(); x, w, d = 800, 330, 150
    def capa(y, h, top, side):
        poly(c, [(x - w, y), (x, y + d), (x, y + d + h), (x - w, y + h)], pnt(side)); poly(c, [(x + w, y), (x, y + d), (x, y + d + h), (x + w, y + h)], pnt(DK))
        poly(c, [(x, y - d), (x + w, y), (x, y + d), (x - w, y)], pnt(top)); poly(c, [(x, y - d), (x + w, y), (x, y + d), (x - w, y)], pnt(DK, 5))
    w, d = 430, 195; capa(730, 34, GR, GR)
    w, d = 330, 150
    for k in range(8): capa(655 - k * 54, 30, FG if k == 7 else GR, FG)
    for i in range(-2, 3):
        for j in (-1, 0, 1):
            px, py = x + (i - j) * 52, 277 + (i + j) * 24; c.drawOval(R(px - 11, py - 6, px + 11, py + 6), pnt(DK))
    guardar(arr, "memoria.jpg")


def bomba():
    """Astronauta con herramienta frente al módulo de la bomba y sus mangueras."""
    arr, c = lienzo()
    for px, py, r in ((200, 160, 4), (420, 90, 3), (700, 140, 4), (1330, 100, 4), (1480, 260, 3), (150, 500, 3), (640, 820, 3)): c.drawCircle(px, py, r, pnt(FG))
    c.drawRect(R(850, 780, 1500, 830), pnt(GR))
    for k in range(6): c.drawLine(870 + k * 105, 830, 922 + k * 105, 900, pnt(GR, 10)); c.drawLine(922 + k * 105, 900, 975 + k * 105, 830, pnt(GR, 10))
    rr(c, 960, 380, 1360, 780, 34, pnt(FG)); rr(c, 1000, 420, 1320, 560, 18, pnt(DK)); c.drawCircle(1160, 665, 72, pnt(DK)); c.drawCircle(1160, 665, 72, pnt(GR, 12))
    for a in range(0, 360, 60): c.drawLine(1160, 665, 1160 + 52 * math.cos(math.radians(a)), 665 + 52 * math.sin(math.radians(a)), pnt(FG, 13))
    for k in range(4):
        y = 450 + k * 28; c.drawLine(1025, y, 1295 - k * 40, y, pnt(GR, 9))
    for k in range(2):
        q = skia.Path(); q.moveTo(1060 + k * 200, 380); q.cubicTo(1060 + k * 200, 230, 1180 + k * 200, 260, 1200 + k * 170, 120); c.drawPath(q, pnt(GR, 26))
    x, y = 540, 470; c.save(); c.rotate(12, x, y)
    rr(c, x - 150, y - 70, x + 60, y + 170, 36, pnt(GR))
    c.drawLine(x - 40, y + 190, x - 110, y + 340, pnt(FG, 76)); c.drawLine(x + 40, y + 190, x + 30, y + 350, pnt(FG, 76))
    rr(c, x - 100, y - 50, x + 100, y + 210, 48, pnt(FG)); c.drawLine(x + 60, y + 10, x + 260, y + 10, pnt(FG, 66)); c.drawLine(x - 70, y + 20, x - 180, y + 130, pnt(FG, 66))
    c.drawCircle(x + 10, y - 130, 108, pnt(FG)); rr(c, x - 40, y - 180, x + 105, y - 85, 44, pnt(DK)); rr(c, x - 50, y + 60, x + 50, y + 125, 12, pnt(DK))
    c.drawLine(x + 270, y + 10, x + 385, y - 20, pnt(GR, 28)); c.drawArc(R(x + 375, y - 60, x + 435, y + 5), 60, 260, False, pnt(GR, 18)); c.restore()
    guardar(arr, "bomba.jpg")


def mar():
    """Cohete que despega desde una plataforma en el mar."""
    arr, c = lienzo()
    for k in range(9): c.drawCircle(800 + 26 * math.sin(k * 2.1), 560 + k * 26, 36 + k * 9, pnt(GR, 0, 0.35))
    poly(c, [(745, 440), (855, 440), (800, 640)], pnt(FG))
    q = skia.Path(); q.moveTo(752, 230); q.quadTo(800, 40, 848, 230); q.close(); c.drawPath(q, pnt(FG)); c.drawRect(R(752, 230, 848, 440), pnt(FG))
    c.drawRect(R(752, 300, 848, 318), pnt(DK)); c.drawRect(R(752, 400, 848, 412), pnt(DK))
    poly(c, [(440, 740), (1160, 740), (1090, 850), (510, 850)], pnt(FG)); c.drawRect(R(490, 640, 610, 740), pnt(GR))
    for k in range(3): c.drawRect(R(508 + k * 32, 662, 528 + k * 32, 688), pnt(DK))
    for j in range(3):
        q = skia.Path(); y = 850 + j * 44; q.moveTo(150, y)
        for k in range(13): q.quadTo(200 + k * 100, y + (26 if k % 2 else -26), 250 + k * 100, y)
        c.drawPath(q, pnt(FG if j == 0 else GR, 9))
    guardar(arr, "mar.jpg")


def fabrica():
    """Brazo industrial y humanoide genérico frente a una cinta."""
    arr, c = lienzo()
    c.drawRect(R(180, 800, 1420, 836), pnt(GR))
    for k in range(9): c.drawCircle(240 + k * 140, 862, 26, pnt(GR)); c.drawCircle(240 + k * 140, 862, 10, pnt(DK))
    rr(c, 300, 740, 480, 800, 12, pnt(FG)); P = [(390, 740), (330, 500), (560, 330), (740, 510)]
    for a, b, w in ((0, 1, 74), (1, 2, 62), (2, 3, 48)): c.drawLine(*P[a], *P[b], pnt(FG, w))
    for p in P[:3]: c.drawCircle(*p, 46, pnt(DK)); c.drawCircle(*p, 46, pnt(FG, 10))
    c.drawLine(740, 510, 740, 590, pnt(GR, 34)); c.drawLine(700, 600, 780, 600, pnt(FG, 20)); c.drawLine(700, 600, 700, 665, pnt(FG, 18)); c.drawLine(780, 600, 780, 665, pnt(FG, 18))
    rr(c, 680, 670, 800, 800, 10, pnt(GR)); rr(c, 900, 700, 1000, 800, 10, pnt(GR))
    x = 1200; c.drawCircle(x, 250, 74, pnt(GR)); rr(c, x - 50, 228, x + 50, 272, 20, pnt(DK)); rr(c, x - 100, 340, x + 100, 590, 40, pnt(GR))
    for s in (-1, 1):
        c.drawLine(x + s * 120, 370, x + s * 150, 500, pnt(GR, 42)); c.drawLine(x + s * 150, 500, x + s * 130, 610, pnt(GR, 36)); c.drawLine(x + s * 48, 610, x + s * 52, 780, pnt(GR, 50))
    guardar(arr, "fabrica.jpg")


def cerebro():
    """Corte de un cerebro: mitad borrosa (cuadros grandes) y mitad nítida."""
    arr, c = lienzo(); x, y = 800, 500
    def mitad(p, fino):
        q = skia.Path(); q.addOval(R(x - 300, y - 370, x + 300, y + 370)); c.drawPath(q, p)
        if not fino: return
        for k in range(7):
            yy = y - 270 + k * 88; z = skia.Path(); z.moveTo(x + 14, yy); L = 250 * math.sqrt(max(0, 1 - ((yy - y) / 370) ** 2))
            z.cubicTo(x + L * .35, yy - 60, x + L * .5, yy + 66, x + L, yy - 8); c.drawPath(z, pnt(DK, 15))
    c.save(); c.clipRect(R(x + 6, 0, 1600, 1000)); mitad(pnt(FG), True); z = skia.Path(); z.moveTo(x, y - 60); z.quadTo(x + 110, y - 40, x + 60, y + 90); z.close(); c.drawPath(z, pnt(DK)); c.restore()
    s = 60
    for i in range(6):
        for j in range(13):
            cx, cy = x - 36 - i * s, y - 360 + j * s
            if ((cx - x) / 300) ** 2 + ((cy - y) / 370) ** 2 < 1:
                v = 0.32 + 0.38 * abs(math.sin(i * 1.7 + j * 2.3)); c.drawRect(R(cx - 30, cy - 30, cx + 30, cy + 30), pnt(skia.Color4f(v, v, v, 1)))
    c.drawLine(x, 90, x, 910, pnt(FG, 8))
    guardar(arr, "cerebro.jpg")


ficha(); memoria(); bomba(); mar(); fabrica(); cerebro()
