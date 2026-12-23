"""Ilustraciones propias (sin logos de terceros) del carrusel del 23-dic-2026.

Wikimedia Commons respondió 429 (límite de solicitudes) toda la mañana: Waymo y el Capitolio usan fotos de Commons ya
bajadas al repo; el resto son dibujos.    python carruseles/2026-12-23_noticias/dibujos.py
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


def torre():
    """La torre con el propulsor colgado y, al lado, la nave colgada."""
    arr, c = lienzo()
    for ox, nave in ((260, False), (870, True)):
        c.drawRect(R(ox, 90, ox + 90, 960), pnt(DK)); c.drawRect(R(ox, 90, ox + 90, 960), pnt(FG, 7))
        for k in range(9):
            y = 90 + k * 870 / 9; c.drawLine(ox, y, ox + 90, y + 870 / 9, pnt(GR, 5)); c.drawLine(ox + 90, y, ox, y + 870 / 9, pnt(GR, 5))
        x = ox + 290; w = 46
        if not nave:
            c.drawRect(R(x - w, 210, x + w, 900), pnt(FG))
            for s in (-1, 1):
                c.drawRect(R(x + s * 84 - 30, 235, x + s * 84 + 30, 290), pnt(DK)); c.drawRect(R(x + s * 84 - 30, 235, x + s * 84 + 30, 290), pnt(FG, 6))
                c.drawLine(x + s * 84, 235, x + s * 84, 290, pnt(FG, 4)); c.drawLine(x + s * 84 - 30, 262, x + s * 84 + 30, 262, pnt(FG, 4))
        else:
            for s in (-1, 1):
                poly(c, [(x + s * 40, 520), (x + s * 105, 590), (x + s * 105, 660), (x + s * 40, 660)], pnt(GR))
                poly(c, [(x + s * 30, 200), (x + s * 84, 265), (x + s * 84, 300), (x + s * 40, 305)], pnt(GR))
            q = skia.Path(); q.moveTo(x - w, 670); q.lineTo(x - w, 270); q.cubicTo(x - w, 190, x - 14, 130, x, 120)
            q.cubicTo(x + 14, 130, x + w, 190, x + w, 270); q.lineTo(x + w, 670); q.close(); c.drawPath(q, pnt(FG))
        rr(c, ox + 84, 330, x + 130, 366, 8, pnt(DK)); rr(c, ox + 84, 330, x + 130, 366, 8, pnt(FG, 7))
    c.drawLine(120, 962, 1480, 962, pnt(GR, 7))
    guardar(arr, "torre.jpg")


def control():
    """Control de juegos genérico y una nube sin conexión."""
    arr, c = lienzo()
    q = skia.Path(); q.moveTo(560, 470); q.cubicTo(640, 420, 960, 420, 1040, 470); q.cubicTo(1130, 520, 1200, 800, 1160, 880)
    q.cubicTo(1120, 950, 1040, 880, 980, 780); q.lineTo(620, 780); q.cubicTo(560, 880, 480, 950, 440, 880); q.cubicTo(400, 800, 470, 520, 560, 470); q.close()
    c.drawPath(q, pnt(FG))
    for x, y in ((620, 570), (900, 690)): c.drawCircle(x, y, 52, pnt(DK)); c.drawCircle(x, y, 30, pnt(GR))
    rr(c, 672, 630, 732, 750, 8, pnt(DK)); rr(c, 642, 660, 762, 720, 8, pnt(DK))
    for dx, dy in ((0, -46), (0, 46), (-46, 0), (46, 0)): c.drawCircle(990 + dx, 570 + dy, 22, pnt(DK))
    for x, y, r in ((730, 230, 70), (805, 190, 90), (885, 235, 66)): c.drawCircle(x, y, r, pnt(GR))
    c.drawRect(R(730, 230, 885, 301), pnt(GR))
    c.drawLine(680, 330, 930, 110, pnt(D.DK, 34)); c.drawLine(680, 330, 930, 110, pnt(FG, 16))
    guardar(arr, "control.jpg")


def semi():
    """Robot semihumanoide genérico: torso con brazos sobre una base con ruedas."""
    arr, c = lienzo(); x = 800
    rr(c, x - 68, 110, x + 68, 230, 46, pnt(FG)); rr(c, x - 50, 146, x + 50, 190, 20, pnt(DK)); c.drawRect(R(x - 20, 230, x + 20, 262), pnt(GR))
    rr(c, x - 125, 258, x + 125, 520, 40, pnt(FG)); c.drawCircle(x, 370, 24, pnt(DK))
    rr(c, x - 48, 520, x + 48, 780, 10, pnt(GR))
    rr(c, x - 190, 770, x + 190, 890, 40, pnt(FG))
    for s in (-1, 0, 1): c.drawCircle(x + s * 125, 905, 44, pnt(DK)); c.drawCircle(x + s * 125, 905, 44, pnt(FG, 10))
    for s in (-1, 1):
        c.drawCircle(x + s * 150, 300, 40, pnt(GR)); c.drawLine(x + s * 155, 310, x + s * 220, 460, pnt(FG, 46))
        c.drawCircle(x + s * 220, 460, 30, pnt(GR)); c.drawLine(x + s * 220, 465, x + s * 330, 400, pnt(FG, 38))
        for d in (-1, 1): c.drawLine(x + s * 340, 395, x + s * 385, 385 + d * 34, pnt(GR, 16))
    guardar(arr, "semi.jpg")


def contrato():
    """Contrato con lupa de letra chica y globos de publicación."""
    arr, c = lienzo()
    rr(c, 560, 90, 1040, 900, 20, pnt(FG))
    rr(c, 610, 150, 860, 184, 8, pnt(DK))
    for k in range(11): rr(c, 610, 240 + k * 46, 990 - (k * 67) % 130, 258 + k * 46, 6, pnt(GR))
    c.drawLine(610, 820, 800, 820, pnt(DK, 6))
    q = skia.Path(); q.moveTo(620, 805); q.cubicTo(650, 740, 670, 850, 700, 780); q.cubicTo(720, 740, 730, 830, 780, 790); c.drawPath(q, pnt(DK, 8))
    for ox, oy, s in ((230, 250, 1), (1130, 440, -1)):
        rr(c, ox, oy, ox + 250, oy + 160, 34, pnt(GR)); poly(c, [(ox + 70, oy + 155), (ox + 130, oy + 155), (ox + (50 if s > 0 else 150), oy + 215)], pnt(GR))
        for k in range(3): rr(c, ox + 36, oy + 40 + k * 34, ox + 210 - k * 40, oy + 54 + k * 34, 6, pnt(FG))
    guardar(arr, "contrato.jpg")


torre(); control(); semi(); contrato()
