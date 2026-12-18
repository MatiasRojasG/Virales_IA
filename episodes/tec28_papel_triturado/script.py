"""Guion — «¿Se puede volver a armar una hoja triturada?» (metadato, no se muestra)

Fuentes:
- DARPA Shredder Challenge (27-oct a 4-dic-2011): cinco rompecabezas de documentos triturados; casi 9.000 equipos
  inscritos; ganó «All Your Shreds Are Belong to U.S.» (San Francisco) en 33 días, premio de 50.000 dólares, con
  algoritmos propios que proponían parejas de pedazos y personas que las confirmaban (comunicado de DARPA, 2-dic-2011;
  TechCrunch; Communications of the ACM; Route Fifty).
- DIN 66399 (niveles de seguridad de destrucción de documentos): P-2 = tiras (ancho ≤ 6 mm); P-4 = corte cruzado,
  partículas ≤ 160 mm² (HSM, Fellowes).
- Experimento propio (`experiment.py`, NumPy): hoja cortada en 20 tiras, mezclada al azar y rearmada solo comparando
  los bordes: 19 de 19 uniones correctas. 20! = 2.432.902.008.176.640.000 órdenes posibles (más de dos trillones).
Simplificaciones: la hoja del experimento tiene letras grandes y tiras anchas; con texto chico, tiras de 6 mm y
miles de hojas mezcladas es mucho más difícil, y los sistemas reales combinan computador y personas.
Tendencia: «ChatGPT can put shredded documents back together??» 8,6 M en 2 días (IA aplicada).
"""
from reelforge.timeline import Beat, Ph
from reelforge import marca as M

EPISODE = {"num": 28, "slug": "tec28_papel_triturado",
           "title": "¿Se puede volver a armar una hoja triturada?", "tag": "", "fecha": "18 DIC 2026"}
VOICE, RATE, PITCH = M.VOICE, M.RATE, M.PITCH
Q = M.Q; WOW = M.WOW; SLOW = M.SLOW

BEATS = [
    Beat("hook", [
        Ph("Tu hoja *confidencial* pasó por la trituradora… y quedó en tiras.", pause=0.3),
        Ph("¿Alguien podría volver a *armarla*?", pause=0.5, pitch=Q),
    ]),
    Beat("problema", [
        Ph("A mano, parece imposible.", pause=0.25),
        Ph("Con solo *20|veinte* tiras, hay más de *dos trillones* de formas de ordenarlas.", pause=0.5, rate=SLOW),
    ]),
    Beat("pista", [
        Ph("Pero las tiras dejan una *pista*.", pause=0.3),
        Ph("La cuchilla parte cada letra: una mitad queda en una tira… y la otra, en la *vecina*.", pause=0.35),
        Ph("Los bordes que estaban juntos… *calzan*.", pause=0.6, pitch=WOW),
    ]),
    Beat("metodo", [
        Ph("Entonces, el computador compara el borde de cada tira con todas las demás.", pause=0.2),
        Ph("Mientras más se parecen, mejor *nota*.", pause=0.3),
        Ph("Une primero las parejas más seguras… y sigue.", pause=0.45),
    ]),
    Beat("prueba", [
        Ph("Lo probamos: *20|veinte* tiras, mezcladas al azar.", pause=0.35, rate=SLOW),
        Ph("Acertó las *19|diecinueve* uniones.", pause=0.25, rate=SLOW),
        Ph("La hoja quedó *armada*.", pause=0.8, pitch=WOW),
    ]),
    Beat("real", [
        Ph("En 2011|dos_mil_once, una agencia del Pentágono le puso este desafío a casi *9.000|nueve_mil* equipos.", pause=0.3, rate=SLOW),
        Ph("Ganó uno que juntó un programa que proponía parejas… con *personas* que las revisaban.", pause=0.2),
        Ph("En *33|treinta_y_tres* días.", pause=0.45, rate=SLOW),
    ]),
    Beat("cierre", [
        Ph("¿Se puede volver a armar?", pause=0.2, pitch=Q),
        Ph("Si son tiras, sí: sus bordes la delatan.", pause=0.3),
        Ph("Por eso, lo importante… se tritura en *papel picado*.", pause=0.45, pitch=WOW),
    ]),
]
