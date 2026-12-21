# tec31 · ¿Por qué el GPS te pone en la vereda de enfrente?

Reel de stheq.ia (motion graphics dibujados por código, 59,7 s, 1080×1920, 60 fps, H.264 + AAC 48 kHz, −14,5 LUFS, pico −3,1 dBFS). Categoría: **día a día**. Elección automática del 21-dic-2026 (`propuestas/2026-12-21/propuestas.md`, 45 puntos).
Tendencia: día a día, mediana top-10 de Shorts 1,09 M en 30 días; apps de transporte y autos sin chofer en el top («Já imaginou chamar um carro que dirige sozinho?» 2,4 M). Solo se tomó el tema.

## Historia
Pides un auto y el mapa te pone enfrente → el celular escucha satélites a ~20.000 km que mandan su hora → el tiempo de viaje se vuelve distancia y los círculos se cruzan en tu punto → a cielo abierto, ≈ 5 m → en la ciudad los edificios tapan satélites y llega la señal rebotada → el rebote es más largo, llega tarde, y tarde = «más lejos» → simulación propia: 3 rebotes de ~20 m extra te cruzan de calle → sin los rebotes vuelves a tu vereda; Android los detecta con modelos 3D de edificios (≈ −75 % de casos de vereda equivocada) → respuesta al gancho (loop).

## Fuentes
- GPS.gov, «GPS Accuracy» (https://www.gps.gov/systems/gps/performance/accuracy/): los teléfonos con GPS suelen acertar dentro de un radio de 4,9 m a cielo abierto; la precisión empeora cerca de edificios, puentes y árboles; causas: bloqueo y señales que rebotan en edificios o muros (multitrayecto). Altura de la constelación GPS ≈ 20.200 km (GPS.gov, «Space Segment»).
- Android Developers Blog, Frank van Diggelen, «Improving urban GPS accuracy for your app» (7-dic-2020, https://android-developers.googleblog.com/2020/12/improving-urban-gps-accuracy-for-your.html): en ciudades grandes muchas señales llegan reflejadas porque los edificios tapan las directas; el síntoma típico es aparecer en la vereda equivocada (o en otra manzana). Las correcciones con mapas 3D usan modelos de edificios de más de 3.850 ciudades para saber qué señales están tapadas o reflejadas; la versión 2 reduce cerca de 75 % los casos de vereda equivocada (peatones, Android 8 o superior).

## Experimento propio (`experiment.py` → `experiment.json`)
Calle de 20 m entre edificios de 25 m; peatón a 7 m del eje; 14 satélites a 20.200 km (direcciones al azar con semilla fija, elevación ≥ 15°); pseudodistancias con sesgo de reloj y ruido de 0,5 m; mínimos cuadrados (altura fija). Resultado: a cielo abierto el cálculo cae sobre el peatón; entre edificios llegan 10 señales, 3 rebotadas en la fachada de enfrente (+21,0, +21,6 y +24,7 m de camino) y el cálculo se corre ≈ 20 m, al otro lado de la calle; ignorando las rebotadas vuelve a su vereda. Son supuestos propios y simplificados (no es un receptor real); la narración lo dice («lo simulamos»). Los ≈ 5 m a cielo abierto vienen de GPS.gov, no de la simulación.

## Simplificaciones
- Los círculos de distancia se dibujan en 2D con 3 satélites; en la realidad son esferas y el celular usa al menos 4 (también calcula el error de su reloj) y varias constelaciones.
- Las correcciones 3D de Android hacen más que «ignorar» rebotes (también los aprovechan); el video muestra la idea central. El −75 % es la cifra de Google para su versión 2 (2020), en peatones.

## Texto para publicar
Pides un auto… y el mapa te pone en la vereda de enfrente. ¿Por qué el GPS se confunde justo entre edificios? 📍
Tu celular calcula dónde estás según cuánto tarda en llegar la señal de cada satélite. Entre edificios, muchas señales rebotan en los muros: llegan tarde y el celular cree que estás más lejos. Por eso Android usa modelos 3D de los edificios para detectar esos rebotes (Google: cerca de −75 % de errores de vereda).
¿Te ha pasado pidiendo un auto o un delivery? 👇
Guárdalo para no olvidarlo.
Fuentes: GPS.gov; Android Developers Blog (Google, 2020); simulación propia.
#stheqia #gps #tecnologia #celulares #mapas #ciencia #satelites

## Publicación (Metricool, stheticIA)
- Commit del media: `1fdd556711b6809955a8cf821199bb48793eda7f`.
- Instagram Reel: 21-dic-2026 11:00 (America/Santiago), post 478426930.
- YouTube Short: 21-dic-2026 16:00 (America/Santiago), post 478427053 — «¿Por qué el GPS te pone en la vereda de enfrente? #shorts».
- Carrusel de noticias del día: 10:00, post 478411169.
