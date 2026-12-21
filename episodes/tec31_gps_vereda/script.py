"""Guion — «¿Por qué el GPS te pone en la vereda de enfrente?» (metadato, no se muestra)

Fuentes:
- GPS.gov, «GPS Accuracy»: los teléfonos con GPS suelen tener una precisión de unos 4,9 m de radio a cielo abierto;
  empeora cerca de edificios, puentes y árboles; causas: bloqueo de la señal y señales que rebotan (multitrayecto).
  Satélites GPS a unos 20.200 km de altura (GPS.gov, «Space Segment»).
- Android Developers Blog, F. van Diggelen, «Improving urban GPS accuracy for your app» (7-dic-2020): en las
  ciudades muchas señales llegan reflejadas porque los edificios tapan las directas; el síntoma típico es aparecer en
  la vereda equivocada. Las correcciones con mapas 3D (modelos de edificios de más de 3.850 ciudades) calculan qué
  señales están tapadas o reflejadas; la versión 2 reduce ≈ 75 % los casos de vereda equivocada (peatones, Android 8+).
Experimento propio (experiment.py): calle de 20 m entre edificios de 25 m, peatón a 7 m del eje, 14 satélites;
entre edificios llegan 10 (3 rebotadas, +21 a +25 m de camino); el cálculo se corre ≈ 20 m, al otro lado de la
calle; sin las rebotadas vuelve a su vereda. Supuestos propios.
Tendencia: día a día, mediana top-10 de Shorts 1,09 M en 30 días; autos sin chofer y apps de transporte
(«Já imaginou chamar um carro que dirige sozinho?» 2,4 M). Solo se tomó el tema.
"""
from reelforge.timeline import Beat, Ph
from reelforge import marca as M

EPISODE = {"num": 31, "slug": "tec31_gps_vereda",
           "title": "¿Por qué el GPS te pone en la vereda de enfrente?", "tag": "", "fecha": "21 DIC 2026"}
VOICE, RATE, PITCH = M.VOICE, M.RATE, M.PITCH
Q = M.Q; WOW = M.WOW; SLOW = M.SLOW

BEATS = [
    Beat("hook", [
        Ph("Pides un auto… y el mapa te pone en la vereda de *enfrente*.", pause=0.35),
        Ph("¿Por qué el GPS se confunde entre *edificios*?", pause=0.5, pitch=Q),
    ]),
    Beat("satelites", [
        Ph("Tu celular escucha *satélites* a veinte mil kilómetros de altura.", pause=0.3, rate=SLOW),
        Ph("Cada uno avisa la *hora* exacta en que mandó su señal.", pause=0.3),
    ]),
    Beat("distancia", [
        Ph("El celular mide cuánto *tardó* en llegar… y eso lo vuelve distancia.", pause=0.3),
        Ph("Con varios, busca el punto que calza con *todas*.", pause=0.4),
    ]),
    Beat("cielo", [
        Ph("A cielo abierto, un celular suele acertar a unos *cinco metros*.", pause=0.35, rate=SLOW),
    ]),
    Beat("ciudad", [
        Ph("Pero en la ciudad, los edificios *tapan* muchos satélites.", pause=0.3),
        Ph("Y a veces llega la señal *rebotada* en un muro.", pause=0.45),
    ]),
    Beat("tarde", [
        Ph("El rebote es un camino más largo: la señal llega *tarde*.", pause=0.3),
        Ph("Y para el celular, tarde significa… *más lejos*.", pause=0.45, pitch=WOW),
    ]),
    Beat("prueba", [
        Ph("Lo simulamos: tres señales rebotan en el edificio de enfrente, con unos *veinte metros* extra.", pause=0.35, rate=SLOW),
        Ph("Y el cálculo te cruza de *calle*.", pause=0.6, pitch=WOW),
    ]),
    Beat("arreglo", [
        Ph("Si ignoras las rebotadas, el punto *vuelve* a tu vereda.", pause=0.3),
        Ph("Android las detecta con modelos *3D|tres_D* de los edificios,", pause=0.2),
        Ph("y así bajó cerca de un *75 %|setenta_y_cinco_por_ciento* los errores de vereda.", pause=0.45, rate=SLOW),
    ]),
    Beat("cierre", [
        Ph("¿Por qué te puso enfrente?", pause=0.25, pitch=Q),
        Ph("Una señal rebotó… y llegó *tarde*.", pause=0.4, pitch=WOW),
    ]),
]
