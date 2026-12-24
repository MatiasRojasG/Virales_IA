"""Guion — «¿Cómo dibuja una app en un enredo de luces?» (metadato, no se muestra)

Fuentes (detalle en README.md):
- Twinkly, centro de ayuda: la app usa la cámara del teléfono para escanear cada LED y armar un mapa virtual;
  si se mueve la instalación, hay que repetir el mapeo.
- leds.shop: cada LED cambia de color en una secuencia propia, una especie de código que la cámara lee.
- MIT 6.205 (2024), informe «ADULI-LED»: cada LED destella su número en binario; los ciclos crecen con log n.
- LightWork (GitHub): un cuadro de video por cada bit del patrón.
- experiment.py: 400 luces, 9 destellos, cámara simulada.
"""
from reelforge.timeline import Beat, Ph
from reelforge import marca as M

EPISODE = {"num": 34, "slug": "tec34_luces_estrella",
           "title": "¿Cómo dibuja una app en un enredo de luces?", "tag": "", "fecha": "24 DIC 2026"}
VOICE, RATE, PITCH = M.VOICE, M.RATE, M.PITCH
Q = M.Q; WOW = M.WOW; SLOW = M.SLOW

BEATS = [
    Beat("hook", [
        Ph("Enrollas las luces en el árbol… como caigan.", pause=0.3),
        Ph("¿Cómo logra una app dibujar ahí… una *estrella*?", pause=0.45, pitch=Q),
    ]),
    Beat("cable", [
        Ph("Para el celular, son solo un *cable*: la luz uno, la dos, la tres…", pause=0.3),
        Ph("Puede prender cualquiera… pero no sabe *dónde* quedó.", pause=0.45),
    ]),
    Beat("una", [
        Ph("¿Y si prende una por foto?", pause=0.25, pitch=Q),
        Ph("Con *cuatrocientas* luces… son cuatrocientas fotos.", pause=0.45, rate=SLOW),
    ]),
    Beat("ritmo", [
        Ph("Mejor, que parpadeen todas a la vez… cada una con su propio *ritmo*.", pause=0.35),
        Ph("Prendida, apagada, prendida… Ese ritmo es su *nombre*.", pause=0.5, pitch=WOW),
    ]),
    Beat("cuantos", [
        Ph("¿Cuántos destellos hacen falta?", pause=0.25, pitch=Q),
        Ph("Con uno, distingues dos luces. Con dos, cuatro. Con tres, *ocho*.", pause=0.3, rate=SLOW),
        Ph("Se va *duplicando*… y con *nueve*, pasas de *quinientas*.", pause=0.5, rate=SLOW),
    ]),
    Beat("mapa", [
        Ph("La cámara lee el ritmo de cada punto… y anota dónde está.", pause=0.35),
        Ph("Así, el enredo se convierte en un *mapa*.", pause=0.5, pitch=WOW),
    ]),
    Beat("dibujo", [
        Ph("Ahora pones una estrella encima… y se prenden solo las luces de *adentro*.", pause=0.45),
    ]),
    Beat("mover", [
        Ph("¿Y si alguien mueve el cable?", pause=0.2, pitch=Q),
        Ph("El mapa ya no sirve: a escanear de *nuevo*.", pause=0.45),
    ]),
    Beat("cierre", [
        Ph("¿Cómo se dibuja en un enredo de luces?", pause=0.3, pitch=Q),
        Ph("No ordenas el cable… le preguntas a cada luz *dónde* está.", pause=0.6, pitch=WOW),
    ]),
]
