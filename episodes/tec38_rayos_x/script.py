"""Guion — «¿Cómo se fotografía un hueso sin abrir la mano?» (metadato, no se muestra)

Fuentes:
- Röntgen entregó «Sobre una nueva clase de rayos» el 28-dic-1895 (Sociedad Físico-Médica de Würzburg): Universidad de Würzburg
  (catálogo), Google Arts & Culture, APS News. «X» = lo desconocido.
- NIBIB (NIH), rayos X: el calcio del hueso absorbe más; carne y grasa, menos; un detector detrás recoge lo que pasa.
- RadiologyInfo (RSNA/ACR) y ACR Dose Reference Card: extremidad < 0,001 mSv ≈ menos de 3 h de radiación natural.
- experiment.py: 2 cm de carne dejan pasar 44,8 %; 1 cm de carne + 1 cm de hueso compacto, 5,2 % (30 keV, ICRU-44, xraylib).
Tendencia: «Como funciona uma MÁQUINA DE RAIO-X?», 2,43 M de vistas.
"""
from reelforge.timeline import Beat, Ph
from reelforge import marca as M

EPISODE = {"num": 38, "slug": "tec38_rayos_x",
           "title": "¿Cómo se fotografía un hueso sin abrir la mano?", "tag": "", "fecha": "28 DIC 2026"}
VOICE, RATE, PITCH = M.VOICE, M.RATE, M.PITCH
Q = M.Q; WOW = M.WOW; SLOW = M.SLOW

BEATS = [
    Beat("hook", [
        Ph("¿Cómo le sacas una foto a un *hueso*… sin abrir la mano?", pause=0.5, pitch=Q),
    ]),
    Beat("historia", [
        Ph("En *1895|mil_ochocientos_noventa_y_cinco*, un físico alemán presentó unos rayos que lo lograban.", pause=0.35, rate=SLOW),
        Ph("No sabía qué eran. Por eso los llamó… *equis*.", pause=0.42, pitch=WOW),
    ]),
    Beat("linterna", [
        Ph("Con una linterna no resulta: la luz *rebota* por todos lados, y el hueso se pierde.", pause=0.4),
    ]),
    Beat("rayo", [
        Ph("Los rayos equis también son luz, pero con *miles* de veces más energía.", pause=0.3),
        Ph("Por eso, muchos *atraviesan* la mano.", pause=0.4),
    ]),
    Beat("duda", [
        Ph("Pero si la atraviesan… ¿por qué se ve el *hueso*?", pause=0.5, pitch=Q),
    ]),
    Beat("freno", [
        Ph("Porque el hueso tiene *calcio*: átomos más pesados, que atrapan más rayos.", pause=0.45),
    ]),
    Beat("calculo", [
        Ph("Hicimos el cálculo: por dos centímetros de carne, pasa casi la *mitad*.", pause=0.35, rate=SLOW),
        Ph("Si uno es de hueso… pasa *uno* de cada *veinte*.", pause=0.55, rate=SLOW, pitch=WOW),
    ]),
    Beat("detector", [
        Ph("Detrás de la mano, espera un detector.", pause=0.25),
        Ph("Donde llegan muchos rayos, queda *oscuro*. Donde casi no llegan, queda *blanco*.", pause=0.5),
    ]),
    Beat("sombra", [
        Ph("Así que no es una foto del hueso… es su *sombra*.", pause=0.6, pitch=WOW),
    ]),
    Beat("dosis", [
        Ph("¿Y la radiación? En una mano, equivale a menos de *tres horas* de la que ya recibes del ambiente.", pause=0.45, rate=SLOW),
    ]),
    Beat("cierre", [
        Ph("Así se ve un hueso sin abrir la mano: por la luz que *no* llegó.", pause=0.4, pitch=WOW),
    ]),
]
