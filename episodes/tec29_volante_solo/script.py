"""Guion — «¿Cómo sabe el auto dónde está tu pista?» (metadato, no se muestra)

Fuentes:
- Transport Canada, «Lane keeping assistance»: la mayoría de los sistemas usa una cámara frontal que detecta las
  marcas de la pista; aplica una corrección de dirección; no funciona bien con marcas borradas, mal tiempo o
  cámara obstruida; el conductor debe mantener el control.
- Honda, manual del propietario (Lane Keeping Assist System, LKAS): cámara entre el parabrisas y el espejo
  retrovisor; aplica un leve torque al volante para mantener el auto al centro de la pista; la cámara puede
  perder las marcas con suciedad, niebla, lluvia, barro o nieve en el parabrisas, o con marcas desgastadas.
- Ford, «Lane-Keeping System»: la cámara mira las marcas a ambos lados; modo de alerta (vibración del volante)
  y modo de ayuda (torque en la dirección). Hyundai, manual (LKA): usa la cámara frontal; no corrige con el
  intermitente puesto.
- IIHS (Insurance Institute for Highway Safety), comunicado del 23-ago-2017 y Cicchino, Journal of Safety Research
  (2018): con alerta de salida de pista, 11 % menos choques de un solo vehículo, roces laterales y frontales, y
  21 % menos de esos choques con heridos (datos policiales de 25 estados, 2009–2015, seis marcas).
Experimento propio (experiment.py): imagen de camino sintética, saltos de brillo fila por fila, ajuste de dos
rectas con descarte de puntos lejanos; error < 1 px; corrimiento calculado 0,40 m (verdadero 0,39 m, suponiendo
una pista de 3,5 m). Es un método clásico simplificado, no el de un fabricante.
Tendencia: autos y movilidad, mediana top-10 de Shorts 6,14 M en 30 días («Toyota Built a Self-Driving Car for
5-Year-Olds» 22,4 M; «Dubai’s first autonomous taxi» 7,6 M).
"""
from reelforge.timeline import Beat, Ph
from reelforge import marca as M

EPISODE = {"num": 29, "slug": "tec29_volante_solo",
           "title": "¿Cómo sabe el auto dónde está tu pista?", "tag": "", "fecha": "19 DIC 2026"}
VOICE, RATE, PITCH = M.VOICE, M.RATE, M.PITCH
Q = M.Q; WOW = M.WOW; SLOW = M.SLOW

BEATS = [
    Beat("hook", [
        Ph("Te distraes un segundo… y el volante se *mueve* solo.", pause=0.35),
        Ph("¿Cómo supo el auto dónde estaba tu *pista*?", pause=0.5, pitch=Q),
    ]),
    Beat("camara", [
        Ph("Detrás del espejo hay una *cámara* mirando el camino.", pause=0.35),
    ]),
    Beat("pixeles", [
        Ph("Pero la cámara no ve líneas: solo puntitos claros y oscuros.", pause=0.3),
        Ph("¿Cuáles son la pista?", pause=0.45, pitch=Q),
    ]),
    Beat("salto", [
        Ph("La clave es el *contraste*: pintura blanca sobre asfalto oscuro.", pause=0.3),
        Ph("Fila por fila, busca dónde el brillo *salta*.", pause=0.4),
    ]),
    Beat("prueba", [
        Ph("Lo probamos en un camino dibujado: marcamos cada salto…", pause=0.3),
        Ph("y los puntos se alinearon en *dos* *rectas*.", pause=0.55, pitch=WOW),
    ]),
    Beat("centro", [
        Ph("Con las dos líneas sabe dónde está el *centro*…", pause=0.25),
        Ph("y en este ejemplo, que vas *40|cuarenta* centímetros corrido.", pause=0.5, rate=SLOW),
    ]),
    Beat("volante", [
        Ph("Si te acercas a la línea sin intermitente, te *avisa*…", pause=0.25),
        Ph("y si hace falta, gira el volante, *suave*, de vuelta al centro.", pause=0.5),
    ]),
    Beat("dato", [
        Ph("¿Y sirve?", pause=0.3, pitch=Q),
        Ph("En Estados Unidos lo midieron con autos que solo avisan:", pause=0.3, rate=SLOW),
        Ph("*11%|once_por_ciento* menos de esos choques… y *21%|veintiuno_por_ciento* menos con heridos.", pause=0.5, rate=SLOW),
    ]),
    Beat("limite", [
        Ph("Ojo: si la línea está borrada o el vidrio sucio, la puede perder.", pause=0.25),
        Ph("Las manos van en el *volante*.", pause=0.5),
    ]),
    Beat("cierre", [
        Ph("¿Cómo supo dónde estaba tu pista?", pause=0.25, pitch=Q),
        Ph("Buscó dónde la pintura brilla más que el asfalto… y la *siguió*.", pause=0.4, pitch=WOW),
    ]),
]
