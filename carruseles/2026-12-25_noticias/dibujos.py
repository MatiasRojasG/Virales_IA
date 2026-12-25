"""Ilustraciones propias (sin logos de terceros) del carrusel del 25-dic-2026. Wikimedia Commons no respondió (429).

    python carruseles/2026-12-25_noticias/dibujos.py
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


def poly(c, pts, p):
    q = skia.Path(); q.moveTo(*pts[0]); [q.lineTo(*a) for a in pts[1:]]; q.close(); c.drawPath(q, p)


def lentes():
    """Lentes genéricos con cámara y luz indicadora."""
    arr, c = lienzo()
    for s in (-1, 1):
        x = 800 + s * 260
        rr(c, x - 205, 340, x + 205, 640, 110, pnt(DK)); rr(c, x - 205, 340, x + 205, 640, 110, pnt(FG, 34))
        c.drawLine(x + s * 200, 400, x + s * 330, 350, pnt(FG, 34))
        c.drawLine(x - 90, 570, x + 20, 420, pnt(GR, 10)); c.drawLine(x - 40, 580, x + 60, 445, pnt(GR, 10))
    q = skia.Path(); q.moveTo(745, 440); q.quadTo(800, 395, 855, 440); c.drawPath(q, pnt(FG, 34))
    for x in (330, 1270): c.drawCircle(x, 385, 46, pnt(FG)); c.drawCircle(x, 385, 30, pnt(DK)); c.drawCircle(x, 385, 12, pnt(GR))
    for k in range(3):
        r = 90 + k * 44; c.drawArc(R(1270 - r, 385 - r, 1270 + r, 385 + r), -75, 60, False, pnt(GR, 9))
    guardar(arr, "lentes.jpg")


def chip():
    """Chip con candado."""
    arr, c = lienzo(); x, y = 800, 510
    for k in range(7):
        d = -210 + k * 70
        for s in (-1, 1):
            c.drawLine(x + d, y + s * 270, x + d, y + s * 350, pnt(GR, 18)); c.drawLine(x + s * 270, y + d, x + s * 350, y + d, pnt(GR, 18))
    rr(c, x - 270, y - 270, x + 270, y + 270, 34, pnt(DK)); rr(c, x - 270, y - 270, x + 270, y + 270, 34, pnt(FG, 14))
    D.candado(c, x, y + 20, 0.95, abierto=False)
    c.drawCircle(x, y + 75, 26, pnt(DK)); rr(c, x - 10, y + 80, x + 10, y + 140, 6, pnt(DK))
    guardar(arr, "chip.jpg")


def estacion():
    """Estación espacial esquemática y un astronauta con cable de seguridad."""
    arr, c = lienzo()
    c.drawRect(R(170, 300, 1430, 336), pnt(GR))
    for x in (190, 360, 1130, 1300):
        for y0, y1 in ((90, 290), (346, 546)):
            c.drawRect(R(x, y0, x + 120, y1), pnt(DK)); c.drawRect(R(x, y0, x + 120, y1), pnt(FG, 6))
            for k in range(1, 5): c.drawLine(x, y0 + k * 40, x + 120, y0 + k * 40, pnt(GR, 4))
            c.drawLine(x + 60, y0, x + 60, y1, pnt(GR, 4))
    rr(c, 640, 240, 960, 390, 50, pnt(FG)); rr(c, 740, 150, 860, 480, 40, pnt(FG)); c.drawCircle(800, 315, 34, pnt(DK))
    q = skia.Path(); q.moveTo(860, 450); q.cubicTo(1000, 520, 900, 620, 850, 690); c.drawPath(q, pnt(GR, 7))
    x, y = 780, 740
    c.save(); c.rotate(-14, x, y)
    rr(c, x - 92, y - 40, x + 92, y + 110, 26, pnt(GR))
    for s in (-1, 1):
        c.drawLine(x + s * 70, y + 10, x + s * 150, y - 50, pnt(FG, 44)); c.drawLine(x + s * 36, y + 120, x + s * 60, y + 205, pnt(FG, 50))
    rr(c, x - 70, y - 30, x + 70, y + 130, 30, pnt(FG)); c.drawCircle(x, y - 80, 68, pnt(FG)); rr(c, x - 46, y - 112, x + 46, y - 50, 28, pnt(DK))
    rr(c, x - 34, y + 30, x + 34, y + 74, 8, pnt(DK)); c.restore()
    guardar(arr, "estacion.jpg")


def celular():
    """Celular que recibe un archivo por ondas."""
    arr, c = lienzo()
    rr(c, 880, 110, 1220, 890, 54, pnt(DK)); rr(c, 880, 110, 1220, 890, 54, pnt(FG, 16)); rr(c, 1000, 140, 1100, 164, 12, pnt(FG))
    q = [(975, 340), (1085, 340), (1135, 390), (1135, 590), (975, 590)]
    poly(c, q, pnt(FG)); poly(c, [(1085, 340), (1135, 390), (1085, 390)], pnt(GR))
    for k in range(4): rr(c, 1000, 430 + k * 34, 1110 - (k % 2) * 30, 444 + k * 34, 5, pnt(GR))
    rr(c, 330, 420, 640, 620, 16, pnt(DK)); rr(c, 330, 420, 640, 620, 16, pnt(FG, 12)); poly(c, [(285, 650), (685, 650), (720, 690), (250, 690)], pnt(FG))
    for k in range(3):
        r = 60 + k * 50; c.drawArc(R(660 - r, 500 - r, 660 + r, 500 + r), -42, 84, False, pnt(FG if k == 0 else GR, 14))
    guardar(arr, "celular.jpg")


def cupula():
    """Basílica con cúpula, dibujada de forma genérica, y nodos de red encima."""
    arr, c = lienzo(); x = 800
    c.drawRect(R(330, 640, 1270, 900), pnt(FG)); poly(c, [(600, 640), (1000, 640), (800, 560)], pnt(GR))
    for k in range(8): c.drawRect(R(372 + k * 116, 690, 412 + k * 116, 900), pnt(DK))
    c.drawRect(R(x - 170, 470, x + 170, 570), pnt(GR))
    for k in range(6): c.drawRect(R(x - 150 + k * 54, 486, x - 126 + k * 54, 560), pnt(DK))
    c.drawArc(R(x - 170, 270, x + 170, 670), 180, 180, True, pnt(FG))
    for a in (-90, -30, 30, 90): c.drawArc(R(x - abs(a), 270, x + abs(a), 670), 180 if a < 0 else 270, 90, False, pnt(GR, 5))
    c.drawRect(R(x - 26, 215, x + 26, 275), pnt(FG)); c.drawLine(x, 130, x, 215, pnt(FG, 12)); c.drawLine(x - 28, 160, x + 28, 160, pnt(FG, 12))
    P = [(300, 230), (420, 380), (500, 180), (1100, 180), (1190, 370), (1310, 230)]
    for a, b in ((0, 1), (1, 2), (0, 2), (3, 4), (4, 5), (3, 5)): c.drawLine(*P[a], *P[b], pnt(GR, 6))
    for p in P: c.drawCircle(*p, 24, pnt(FG)); c.drawCircle(*p, 11, pnt(DK))
    guardar(arr, "cupula.jpg")


def salud():
    """Ficha con cruz de salud y candado abierto."""
    arr, c = lienzo()
    rr(c, 480, 130, 940, 890, 30, pnt(FG)); rr(c, 620, 95, 800, 170, 20, pnt(GR))
    c.drawRect(R(680, 230, 740, 410), pnt(DK)); c.drawRect(R(620, 290, 800, 350), pnt(DK))
    for k in range(6):
        c.drawCircle(560, 490 + k * 62, 14, pnt(DK)); rr(c, 600, 480 + k * 62, 870 - (k * 53) % 110, 500 + k * 62, 8, pnt(GR))
    c.drawCircle(1040, 660, 205, pnt(DK)); c.drawCircle(1040, 660, 205, pnt(GR, 8)); D.candado(c, 1040, 670, 0.72)
    guardar(arr, "salud.jpg")


lentes(); chip(); estacion(); celular(); cupula(); salud()
