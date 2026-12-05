# tec15 · ¿Cómo sabe Google Maps que hay taco?

Reel de stheq.ia (motion graphics, 59,1 s, 1080×1920, 60 fps). Categoría: **autos y movilidad**.
Elegido automáticamente el 5-dic-2026 (puntaje 48/50, ver `propuestas/2026-12-05/propuestas.md`).

## Fuentes
- Simon Weckert, *Google Maps Hacks* (Berlín, feb 2020): un carrito con 99 teléfonos Android de segunda mano con la
  ubicación activada hizo que Google Maps mostrara en rojo calles casi vacías. CNN, Vice, Irish Times, Android
  Authority (3–4 feb 2020). Google respondió que agradece los usos creativos de Maps.
- Google, «Google Maps 101: How AI helps predict traffic and determine routes» (blog oficial, 3 sep 2020): datos de
  ubicación agregados de quienes usan Maps; patrones históricos de cada calle combinados con las condiciones en vivo
  mediante aprendizaje automático (con DeepMind); predicciones consistentemente precisas en más del 97 % de los viajes.
- DeepMind, «Traffic prediction with advanced Graph Neural Networks» (3 sep 2020); Derrow-Pinion et al., «ETA
  Prediction with Graph Neural Networks in Google Maps», CIKM 2021.

## Simplificaciones
- En la app la capa de tráfico es verde, naranja y roja; aquí blanco = despejado y rojo = taco (paleta de la marca;
  la voz dice «despejada» y no nombra el verde).
- Maps también usa reportes de usuarios, datos de autoridades locales y cierres; el video se centra en los celulares.
- Los datos son agregados: no se identifica a cada persona. «Un viernes a las seis» es un ejemplo; la curva del
  gráfico es ilustrativa (no son datos reales de una calle).
- El 97 % es una cifra de la propia Google (no una medición independiente) y la narración lo atribuye.

## Producción
- Voz: Edge TTS es-CL-CatalinaNeural (+15 %, −10 Hz). Música procedural; SFX sintetizados.
- QC: 59,1 s, h264 1080×1920 60 fps + aac 48 kHz, −14,4 LUFS, pico −2,7 dBTP, máx. diferencia media entre cuadros 2,5/255 (sin saltos).
- `python episodes/tec15_taco_maps/build.py --stills` y `python episodes/tec15_taco_maps/build.py`.
