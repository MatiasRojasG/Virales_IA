"""Guion — «¿Cómo sabe el robot aspiradora que viene una escalera?» (metadato, no se muestra)

Fuentes:
- Roborock, soporte: «Why does robot cleaner refuse to clean the dark carpet?» — las alfombras oscuras activan los
  sensores de desnivel igual que un borde; no se pueden desactivar.
- eufy (Anker), soporte: «Why Is RoboVac Not Suitable for Black Flooring or Carpet?» — los sensores infrarrojos de
  caída confunden pisos o alfombras negras con un desnivel. eufy, «Do Robot Vacuums Fall Down Stairs?»: emisores IR
  bajo el robot; si la luz no vuelve, frena y retrocede; el polvo en los sensores afecta la detección.
- IEEE Spectrum, reseña del Roomba 980: un ingeniero de iRobot explica que la alfombra negra absorbe el infrarrojo de
  los sensores de desnivel y el robot cree que está por caer.
- ECOVACS, «Will Robot Vacuums Fall Down Stairs?»: sensores de desnivel infrarrojos; recomiendan zonas prohibidas.
Experimento propio (experiment.py): simulación 1D; luz que vuelve ∝ reflectancia / distancia²; madera 100 %,
alfombra negra ≈ 8 %, escalón < 1 %; umbral 20 %. Supuestos propios, no de un fabricante.
Tendencia: robótica, mediana top-10 de Shorts 3,43 M en 30 días («¿Acaban de engañar al robot» 4,6 M; «¿Por qué
este robot no agarra el lápiz?» 4,5 M).
"""
from reelforge.timeline import Beat, Ph
from reelforge import marca as M

EPISODE = {"num": 30, "slug": "tec30_robot_escalera",
           "title": "¿Cómo sabe el robot aspiradora que viene una escalera?", "tag": "", "fecha": "20 DIC 2026"}
VOICE, RATE, PITCH = M.VOICE, M.RATE, M.PITCH
Q = M.Q; WOW = M.WOW; SLOW = M.SLOW

BEATS = [
    Beat("hook", [
        Ph("El robot va directo a la escalera… y *frena* justo en el borde.", pause=0.35),
        Ph("¿Cómo supo que ahí no había *piso*?", pause=0.5, pitch=Q),
    ]),
    Beat("abajo", [
        Ph("Si lo das vuelta, adelante tiene unas ventanitas mirando al suelo.", pause=0.3),
        Ph("Son *sensores* de desnivel.", pause=0.4),
    ]),
    Beat("luz", [
        Ph("Cada uno lanza una luz que no vemos: *infrarroja*.", pause=0.3),
        Ph("Si hay piso, la luz *rebota* y vuelve.", pause=0.3),
        Ph("Si no hay piso… casi no vuelve nada.", pause=0.45),
    ]),
    Beat("prueba", [
        Ph("Lo simulamos: el robot cruza la pieza midiendo cuánta luz vuelve.", pause=0.3),
        Ph("Y justo en el borde, la señal se *desploma*.", pause=0.55, pitch=WOW),
    ]),
    Beat("regla", [
        Ph("La regla es simple: si vuelve muy poca luz, *frena* y retrocede.", pause=0.5),
    ]),
    Beat("alfombra", [
        Ph("Pero, ¿qué pasa con una alfombra *negra*?", pause=0.5, pitch=Q),
    ]),
    Beat("traga", [
        Ph("Lo negro se *traga* la luz.", pause=0.3),
        Ph("En este ejemplo vuelve *menos de un décimo*… bajo el límite.", pause=0.4, rate=SLOW),
        Ph("Para el robot, es un *precipicio*.", pause=0.55, pitch=WOW),
    ]),
    Beat("fabricantes", [
        Ph("Y no es un error raro: los fabricantes lo reconocen.", pause=0.25),
        Ph("Por eso tu robot a veces no limpia la alfombra *oscura*.", pause=0.5),
    ]),
    Beat("limite", [
        Ph("Ojo: si los sensores se llenan de polvo, también se confunden.", pause=0.25),
        Ph("Límpialos de vez en cuando.", pause=0.5),
    ]),
    Beat("cierre", [
        Ph("¿Cómo supo que venía la escalera?", pause=0.25, pitch=Q),
        Ph("No vio el hoyo: notó que su luz… *no volvió*.", pause=0.4, pitch=WOW),
    ]),
]
