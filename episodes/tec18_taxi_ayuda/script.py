"""Guion — «Cuando un taxi sin chofer se confunde, ¿quién lo ayuda?» (metadato, no se muestra)

Fuentes:
- Waymo, «Fleet response: Lending a helpful hand to Waymo's autonomously driven vehicles» (blog, mayo 2024): ante
  una situación ambigua, el propio vehículo pide ayuda; el equipo de «fleet response» puede indicar pistas cerradas,
  pedir que use una pista o, en los casos más complejos, proponer un camino; el Waymo Driver evalúa esa sugerencia y
  sigue al mando de la conducción (puede incluso detenerse). Ejemplo del post: calle angosta bloqueada por un camión.
- Waymo ante el Congreso de EE. UU. y declaraciones a Reuters (feb-2026): unas 70 personas de asistencia remota de
  turno a la vez para una flota de más de 3.000 vehículos; «no controlan, dirigen ni manejan directamente el
  vehículo», que puede rechazar una sugerencia.
- Sen. Ed Markey, informe «Remote Backseat Operators» (31-mar-2026, respuestas de 7 empresas; TechCrunch, Axios):
  Tesla dijo que sus operadores remotos pueden asumir temporalmente el control directo del vehículo como último
  recurso; las otras empresas dicen que sus operadores nunca manejan.
Tendencia: «Toyota Built a Self-Driving Car for 5-Year-Olds» (18,1 M), «Dubai's FIRST autonomous taxi» (4,1 M),
YouTube, nov-2026. Solo se toma el tema.
Simplificaciones: el auto, el camión y la central son dibujos esquemáticos; la vista de la central es una
representación (Waymo describe herramientas para ver lo que el auto encuentra); la mayoría de las situaciones el auto
las resuelve sin ayuda.
"""
from reelforge.timeline import Beat, Ph
from reelforge import marca as M

EPISODE = {"num": 18, "slug": "tec18_taxi_ayuda", "title": "Cuando un taxi sin chofer se confunde, ¿quién lo ayuda?",
           "tag": "", "fecha": "8 DIC 2026"}
VOICE, RATE, PITCH = M.VOICE, M.RATE, M.PITCH
Q = M.Q; WOW = M.WOW; SLOW = M.SLOW

BEATS = [
    Beat("hook", [
        Ph("Este taxi no tiene *chofer*...", pause=0.25),
        Ph("y se quedó *quieto*.", pause=0.3),
        Ph("¿Quién lo ayuda ahora?", pause=0.5, pitch=Q),
    ]),
    Beat("solo", [
        Ph("Casi siempre, maneja *solo*:", pause=0.2),
        Ph("sus *cámaras* y sensores miran todo alrededor.", pause=0.4),
    ]),
    Beat("raro", [
        Ph("Pero a veces aparece algo *raro*:", pause=0.2),
        Ph("un camión detenido, unos *conos*...", pause=0.3),
        Ph("¿Pasa por el lado? ¿Espera?", pause=0.3, pitch=Q),
        Ph("Si no está seguro, prefiere *detenerse*.", pause=0.55),
    ]),
    Beat("ayuda", [
        Ph("Y entonces, hace algo muy humano:", pause=0.3),
        Ph("pide *ayuda*.", pause=0.55, pitch=WOW),
        Ph("En una central, una persona ve lo que ven sus *cámaras*.", pause=0.4),
    ]),
    Beat("consejo", [
        Ph("Pero no toma el *volante*.", pause=0.3),
        Ph("Le da un *consejo*:", pause=0.2),
        Ph("esta pista está *cerrada*...", pause=0.2),
        Ph("o le dibuja un *camino* posible.", pause=0.4),
        Ph("El auto revisa esa idea con sus sensores...", pause=0.2),
        Ph("y decide *él*.", pause=0.3, pitch=WOW),
        Ph("Incluso puede decir que *no*.", pause=0.5),
    ]),
    Beat("dato", [
        Ph("¿Y cuántas personas hacen esto?", pause=0.3, pitch=Q),
        Ph("Waymo dijo en febrero tener unas *70* atentas a la vez...", pause=0.25, rate=SLOW),
        Ph("para más de *3.000* autos.", pause=0.6, rate=SLOW),
    ]),
    Beat("tesla", [
        Ph("Ojo: no todas lo hacen igual.", pause=0.25),
        Ph("*Tesla* reconoció que su gente sí puede manejar a distancia...", pause=0.2, rate=SLOW),
        Ph("como *último recurso*.", pause=0.5, rate=SLOW),
    ]),
    Beat("cierre", [
        Ph("Entonces, ¿quién ayuda al taxi sin chofer?", pause=0.3, pitch=Q),
        Ph("Una persona, lejos, que no maneja...", pause=0.2),
        Ph("solo le *aconseja*.", pause=0.55, pitch=WOW),
    ]),
]
