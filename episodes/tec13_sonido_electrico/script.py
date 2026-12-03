"""Guion — «¿Por qué los autos eléctricos hacen un sonido falso?» (AVAS; metadato, no se muestra)

Fuentes:
- Reglamento (UE) n.º 540/2014, art. 8 y anexo VIII (modificado por el Reglamento Delegado (UE) 2017/1576):
  los fabricantes deben instalar un sistema de aviso acústico de vehículos (AVAS) en los nuevos tipos de vehículos
  eléctricos e híbridos desde el 1-jul-2019 y en todos los vehículos nuevos de esas clases desde el 1-jul-2021.
  El AVAS debe sonar automáticamente desde que el vehículo parte hasta aproximadamente 20 km/h y en reversa.
- Reglamento CEPE/ONU n.º 138, párrafo 6.2.3 («frequency shift»), al que remite el Reglamento 2017/1576: la
  frecuencia (el tono) del sonido debe variar con la velocidad del vehículo, para que el peatón note si acelera.
- NHTSA, FMVSS n.º 141 «Minimum Sound Requirements for Hybrid and Electric Vehicles», regla final del
  14-dic-2016 (81 FR 90416): sonido mínimo en eléctricos e híbridos livianos hasta 30 km/h, para que peatones,
  personas ciegas y ciclistas los detecten.
- NHTSA, «Incidence Rates of Pedestrian and Pedalcyclist Crashes by Hybrid Electric Passenger Vehicles: An Update»
  (DOT HS 811 526, 2011): en maniobras a baja velocidad, los híbridos tuvieron mayor probabilidad de estar en un
  choque con un peatón que los autos a combustión (razón de probabilidades 1,66; 1,39 con límites de 35 mph o menos).
Simplificaciones: «bencina» = motor a combustión; «parlante en la parte de adelante» = el AVAS suele montarse en el
frontal (la norma no fija la posición exacta); «zumbido como de nave espacial» describe el sonido de muchos modelos,
pero cada fabricante diseña el suyo; el estudio es sobre híbridos (no eléctricos puros) y mide probabilidad relativa,
no cantidad de choques; sobre 20–30 km/h el ruido de neumáticos y viento domina y el AVAS puede callarse.
"""
from reelforge.timeline import Beat, Ph
from reelforge import marca as M

EPISODE = {"num": 13, "slug": "tec13_sonido_electrico", "title": "¿Por qué los autos eléctricos hacen un sonido falso?",
           "tag": "", "fecha": "3 DIC 2026"}
VOICE, RATE, PITCH = M.VOICE, M.RATE, M.PITCH
Q = M.Q; WOW = M.WOW; SLOW = M.SLOW

BEATS = [
    Beat("hook", [
        Ph("¿Has escuchado el *zumbido* de un auto eléctrico cuando parte?", pause=0.25, pitch=Q),
        Ph("Como de nave espacial...", pause=0.45),
        Ph("No es el motor.", pause=0.3),
        Ph("Es un sonido *falso*.", pause=0.6, pitch=WOW),
    ]),
    Beat("silencio", [
        Ph("Un auto a bencina avisa solo: su motor hace *ruido*.", pause=0.3),
        Ph("Pero un motor eléctrico, a baja velocidad, casi *no se oye*.", pause=0.5),
    ]),
    Beat("peligro", [
        Ph("Imagina que cruzas la calle mirando el celular...", pause=0.2),
        Ph("y viene uno, en *silencio*.", pause=0.5, pitch=WOW),
    ]),
    Beat("estudio", [
        Ph("Un estudio en Estados Unidos vio que, a baja velocidad,", pause=0.12),
        Ph("los híbridos chocaban *más* con peatones que los autos a bencina.", pause=0.5, rate=SLOW),
    ]),
    Beat("parlante", [
        Ph("¿La solución?", pause=0.35, pitch=Q),
        Ph("Un *parlante* en la parte de adelante del auto...", pause=0.2),
        Ph("que suena *a propósito*.", pause=0.5, pitch=WOW),
    ]),
    Beat("ley", [
        Ph("Se llama *AVAS|avas*,", pause=0.2),
        Ph("y en Europa es *obligatorio* en los eléctricos nuevos desde *2021*.", pause=0.45, rate=SLOW),
    ]),
    Beat("velocidad", [
        Ph("Pero solo suena cuando vas *lento*:", pause=0.2),
        Ph("hasta unos *20* kilómetros por hora en Europa, y *30* en Estados Unidos.", pause=0.4, rate=SLOW),
        Ph("¿Y después?", pause=0.35, pitch=Q),
    ]),
    Beat("viento", [
        Ph("Más rápido, las *ruedas* y el *viento* ya hacen bastante ruido.", pause=0.4),
    ]),
    Beat("tono", [
        Ph("Y en Europa, su tono *sube* cuando acelera:", pause=0.2),
        Ph("así sabes, de oído, si viene más *rápido*.", pause=0.55),
    ]),
    Beat("cierre", [
        Ph("Ese zumbido no es una falla.", pause=0.25),
        Ph("Está ahí para que lo *escuches*... a tiempo.", pause=0.6),
    ]),
]
