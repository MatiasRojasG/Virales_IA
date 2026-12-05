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

## Publicación (Metricool, programada el 5-dic-2026)
- Instagram Reel 10:00 (id 455316638) · YouTube Short 16:00 (id 455316704) · media con SHA 89dc34a.
- Título YouTube: «¿Cómo sabe Google Maps que hay taco? 🚗 #shorts»

## Texto para publicar
Esta calle está vacía… pero Google Maps la marca en rojo 🚗🔴

En 2020, el artista Simon Weckert caminó por Berlín tirando un carrito con 99 celulares, y el mapa dibujó un taco.
¿Por qué? Google no ve las calles en vivo: usa la ubicación y la velocidad (agregadas) de los celulares que van en los
autos. Muchos puntos lentos = taco. Y para saber cómo estará cuando llegues, una IA mezcla la historia de cada calle
con lo que pasa ahora; según Google, acierta en más del 97 % de los viajes.

¿Confías en el tiempo que te da Maps o siempre llegas tarde? 👇

Guárdalo para no olvidarlo.

Fuentes: Google, «Google Maps 101: How AI helps predict traffic» (2020) · DeepMind (2020) · Simon Weckert, «Google Maps Hacks» (2020)

#stheqia #googlemaps #tecnologia #inteligenciaartificial #trafico #santiago #movilidad
