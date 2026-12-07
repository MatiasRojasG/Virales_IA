"""Guion — «¿Por qué a los robots les cuesta agarrar un huevo?» (metadato, no se muestra)

Fuentes:
- Moravec, H. «Mind Children» (Harvard University Press, 1988, pp. 15–16): las computadoras igualan a un adulto en
  tests o en juegos como las damas, pero cuesta darles la percepción y la motricidad de un niño de un año
  («paradoja de Moravec»).
- Johansson, R. S. y Vallbo, Å. B. (1979, J Physiol 286: 283–300; revisión en Trends in Neurosciences, 1983):
  unas 17.000 unidades mecanorreceptoras inervan la piel lampiña (palma y dedos) de la mano humana.
- Johansson, R. S. y Westling, G. (1984, Exp Brain Res 56: 550–564; 1987, Exp Brain Res 66: 141–154): la fuerza de
  agarre se ajusta automáticamente a la carga; ante un microdeslizamiento, la fuerza sube con una latencia de
  ≈ 74 ms (menos de una décima de segundo), gracias a los receptores de la piel de los dedos.
- Yuan, Dong y Adelson, «GelSight: High-Resolution Robot Tactile Sensors for Estimating Geometry and Force»,
  Sensors 17(12): 2762 (MIT, 2017): un gel blando con una cámara adentro que ve cómo se deforma; de ahí se
  estiman la forma, la fuerza y el deslizamiento.
- OpenAI, «Solving Rubik's Cube with a Robot Hand» (blog y arXiv 1910.07113, octubre 2019): unos 13.000 años de
  experiencia acumulada en simulación; resuelve el cubo 60 % de las veces (20 % en las mezclas más difíciles);
  un intento falla si el cubo se cae.
Tendencia: «Why Robots Suck At Hands» (Cleo Abram, 2,96 M) y «¿Por qué este robot no agarra el lápiz?» (2,6 M),
YouTube, nov 2026. Solo se toma el tema.
Simplificaciones: la pinza, la mano y el sensor de gel son dibujos esquemáticos; «muchos robots se guían sobre
todo con cámaras» describe pinzas industriales comunes sin sensores de tacto (hay robots con sensores de fuerza);
«unos 17.000 sensores» se refiere a unidades receptoras de la palma y los dedos.
"""
from reelforge.timeline import Beat, Ph
from reelforge import marca as M

EPISODE = {"num": 17, "slug": "tec17_manos_robot", "title": "¿Por qué a los robots les cuesta agarrar un huevo?",
           "tag": "", "fecha": "7 DIC 2026"}
VOICE, RATE, PITCH = M.VOICE, M.RATE, M.PITCH
Q = M.Q; WOW = M.WOW; SLOW = M.SLOW

BEATS = [
    Beat("hook", [
        Ph("Una computadora le gana al campeón mundial de *ajedrez*...", pause=0.25),
        Ph("pero a muchos robots les cuesta agarrar un *huevo*.", pause=0.3),
        Ph("¿Por qué?", pause=0.45, pitch=Q),
    ]),
    Beat("apretar", [
        Ph("Para agarrarlo, hay que apretar *justo*.", pause=0.3),
        Ph("Muy poco, y se resbala.", pause=0.25),
        Ph("Demasiado, y se *rompe*.", pause=0.45),
    ]),
    Beat("tacto", [
        Ph("Tú lo haces sin pensar, porque tu mano *siente*.", pause=0.3),
        Ph("Tiene unos *17.000* sensores de tacto.", pause=0.35, rate=SLOW),
        Ph("Si el huevo empieza a resbalar, lo notas...", pause=0.2),
        Ph("y en menos de una *décima de segundo*, aprietas un poco más.", pause=0.5, rate=SLOW),
    ]),
    Beat("robot", [
        Ph("Muchos robots, en cambio, se guían sobre todo con *cámaras*.", pause=0.25),
        Ph("Ven el huevo...", pause=0.2),
        Ph("pero no lo *sienten*.", pause=0.6, pitch=WOW),
    ]),
    Beat("paradoja", [
        Ph("Para una máquina, el ajedrez es lo *fácil*...", pause=0.2),
        Ph("y lo que tú haces sin pensar, es lo *difícil*.", pause=0.3),
        Ph("Se llama *paradoja de Moravec*.", pause=0.55, pitch=WOW),
    ]),
    Beat("solucion", [
        Ph("Por eso les están dando *tacto*:", pause=0.2),
        Ph("un gel con una *cámara* adentro, que ve cómo se aplasta.", pause=0.4),
        Ph("Y una mano robótica de OpenAI practicó *13.000 años* en simulación para resolver un *cubo* Rubik...", pause=0.25, rate=SLOW),
        Ph("y aun así, a veces se le *caía*.", pause=0.5),
    ]),
    Beat("cierre", [
        Ph("¿Entonces por qué les cuesta tanto?", pause=0.3, pitch=Q),
        Ph("Porque agarrar no es solo apretar...", pause=0.2),
        Ph("es *sentir*, y corregir a cada instante.", pause=0.6, pitch=WOW),
    ]),
]
