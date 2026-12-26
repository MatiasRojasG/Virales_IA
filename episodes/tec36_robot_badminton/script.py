"""Guion — «¿Cómo sabe un robot dónde va a caer la pluma?» (metadato, no se muestra)

Fuentes:
- Partido Shi Yuqi vs. Yulong No. 1 (Nanjing, 19-dic-2026): SCMP, Global Times, VnExpress. 4-21, 21-13, 23-21. Shi: el robot no
  tiene puntos débiles claros, salvo que la pluma llegue demasiado rápido, porque mover el brazo toma tiempo; cambió el ritmo.
- Ma, Cramariuc, Farshidian y Hutter (ETH Zúrich), «Learning coordinated badminton skills for legged manipulators», Science
  Robotics 2025 (arXiv 2505.22974): cámaras a bordo, modelo de roce con el aire y filtro que corrige con cada observación.
- Cohen et al., «The physics of badminton», New Journal of Physics 17 (2015) 063001: la pluma cae casi en vertical.
- Collet, arXiv 2601.01412 (2026): velocidad inicial de más de 500 km/h; se reduce a la mitad cada ≈ 3,35 m.
- experiment.py: simulación propia del vuelo y de la predicción.
Tendencia: «Shi Yuqi vs AI Badminton Robot», 12,7 M de vistas en 6 días.
"""
from reelforge.timeline import Beat, Ph
from reelforge import marca as M

EPISODE = {"num": 36, "slug": "tec36_robot_badminton",
           "title": "¿Cómo sabe un robot dónde va a caer la pluma?", "tag": "", "fecha": "26 DIC 2026"}
VOICE, RATE, PITCH = M.VOICE, M.RATE, M.PITCH
Q = M.Q; WOW = M.WOW; SLOW = M.SLOW

BEATS = [
    Beat("hook", [
        Ph("Este robot le ganó un set de bádminton a un *campeón mundial*:", pause=0.25),
        Ph("*21-4|veintiuno_a_cuatro*.", pause=0.45, pitch=WOW, rate=SLOW),
        Ph("¿Cómo sabía dónde iba a *caer* la pluma?", pause=0.5, pitch=Q),
    ]),
    Beat("rapido", [
        Ph("No es fácil: la pluma puede salir a más de *500|quinientos* kilómetros por hora.", pause=0.35, rate=SLOW),
        Ph("Pero el aire la frena muchísimo: cada tres metros y algo, pierde la *mitad* de su velocidad.", pause=0.45, rate=SLOW),
    ]),
    Beat("cae", [
        Ph("Por eso no vuela como una pelota.", pause=0.25),
        Ph("Sube… y de pronto, se *desploma*.", pause=0.45),
    ]),
    Beat("tarde", [
        Ph("Si corres hacia donde está *ahora*… llegas *tarde*.", pause=0.5),
    ]),
    Beat("truco", [
        Ph("¿Entonces?", pause=0.3, pitch=Q),
        Ph("Un robot de la universidad ETH|e_te_hache de *Zúrich* muestra el truco.", pause=0.4),
    ]),
    Beat("calcula", [
        Ph("Sus cámaras ven apenas el *comienzo* del vuelo.", pause=0.3),
        Ph("Con eso, calcula cuánto la va a frenar el aire… y dibuja el camino que *falta*.", pause=0.4),
        Ph("Con cada imagen nueva, lo *corrige*.", pause=0.45),
    ]),
    Beat("llega", [
        Ph("Así, no persigue la pluma: la *espera*.", pause=0.6, pitch=WOW),
    ]),
    Beat("humano", [
        Ph("¿Y cómo le ganó el humano?", pause=0.35, pitch=Q),
        Ph("Shi|Shi Yuqi|Yuchi notó que el brazo necesita *tiempo* para moverse.", pause=0.35),
    ]),
    Beat("gana", [
        Ph("Así que cambió el *ritmo*… y ganó los dos sets que quedaban.", pause=0.3),
        Ph("El último, *23-21|veintitrés_a_veintiuno*.", pause=0.55, rate=SLOW, pitch=WOW),
    ]),
    Beat("cierre", [
        Ph("El robot sabe dónde va a caer, porque lo *calcula*.", pause=0.35),
        Ph("Pero saber dónde… no es lo mismo que *llegar*.", pause=0.4, pitch=WOW),
    ]),
]
