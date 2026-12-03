# tec13 · ¿Por qué los autos eléctricos hacen un sonido falso? (AVAS)

Reel de stheq.ia (motion graphics, 59,2 s, 1080×1920, 60 fps). Categoría: **autos y movilidad**.
Elegido automáticamente el 3-dic-2026 (puntaje 45/50, ver `propuestas/2026-12-03/propuestas.md`).

## Fuentes
- Reglamento (UE) n.º 540/2014, art. 8 y anexo VIII (modificado por el Reglamento Delegado (UE) 2017/1576): AVAS
  obligatorio en nuevos tipos de eléctricos e híbridos desde el 1-jul-2019 y en todos los nuevos desde el 1-jul-2021;
  debe sonar desde que el vehículo parte hasta aprox. 20 km/h y en reversa.
- Reglamento CEPE/ONU n.º 138, párr. 6.2.3 (cambio de frecuencia): el tono del AVAS varía con la velocidad.
- NHTSA, FMVSS n.º 141, regla final del 14-dic-2016 (81 FR 90416): sonido mínimo en eléctricos e híbridos hasta 30 km/h.
- NHTSA, DOT HS 811 526 (2011): en maniobras a baja velocidad, los híbridos tuvieron mayor probabilidad de choque con
  peatones que los autos a combustión (razón de probabilidades 1,66). En el gráfico, la barra roja es 1,66 veces la gris.

## Simplificaciones
- «Bencina» = motor a combustión. El estudio es sobre híbridos (no eléctricos puros) y mide probabilidad relativa.
- «Parlante en la parte de adelante»: suele ir en el frontal; la norma no fija la posición exacta.
- «Zumbido como de nave espacial»: cada fabricante diseña su sonido.
- «Obligatorio en los eléctricos nuevos desde 2021» (UE): también aplica a híbridos.
- Sobre 20–30 km/h el ruido de neumáticos y viento basta y el AVAS puede callarse.
- El cambio de tono con la velocidad es requisito europeo (R138); en EE. UU. la FMVSS 141 lo trata de otra forma.

## Producción
- Voz: Edge TTS es-CL-CatalinaNeural (+15 %, −10 Hz). 169 palabras; ≈ 3,3 palabras/s al hablar.
- Sonido del AVAS, motor y SFX sintetizados en `scenes.py`; música procedural (`reelforge/audio.py`).
- QC: −14,4 LUFS, pico −2,8 dBFS, h264 + aac 48 kHz, sin saltos aislados (máx. diferencia entre cuadros 9,6/255).
- `python episodes/tec13_sonido_electrico/build.py --stills` y `python episodes/tec13_sonido_electrico/build.py`.

## Texto para publicar
¿Has notado el zumbido de un auto eléctrico cuando parte? 🚗🔊 No es el motor: es un parlante que suena a propósito.

Los motores eléctricos casi no se oyen a baja velocidad, y eso es un riesgo para quien cruza la calle. Por eso en
Europa es obligatorio un sistema de aviso acústico (AVAS) en los eléctricos e híbridos nuevos desde 2021: suena hasta
unos 20 km/h (30 km/h en EE. UU.) y su tono sube cuando el auto acelera.

¿Te ha pasado que no escuchaste venir un auto eléctrico? 👇

Guárdalo para no olvidarlo.

Fuentes: Reglamento (UE) 540/2014 y 2017/1576 · Reglamento ONU n.º 138 · NHTSA FMVSS 141 (2016) · NHTSA DOT HS 811 526 (2011)

#stheqia #autoselectricos #tecnologia #seguridadvial #movilidad #autos #electromovilidad
