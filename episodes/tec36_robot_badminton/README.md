# tec36 · ¿Cómo sabe un robot dónde va a caer la pluma?

Reel de stheq.ia (motion graphics dibujados por código, 1080×1920, 60 fps, H.264 + AAC 48 kHz, 59,0 s, −14,5 LUFS, pico −2,7 dBFS). Categoría: **robótica**. Elección automática del 26-dic-2026 (`propuestas/2026-12-26/propuestas.md`, 48 puntos).

## Historia
Un robot le gana un set 21-4 a un campeón mundial → la pluma sale a más de 500 km/h, pero el aire la frena → por eso se desploma → correr a donde está ahora es llegar tarde → un robot de la ETH mira el comienzo del vuelo, calcula el resto y corrige → no la persigue, la espera → el humano nota que el brazo necesita tiempo → gana los otros dos sets → saber dónde cae no es lo mismo que llegar (loop).

## Fuentes
- Partido Shi Yuqi – Yulong No. 1 (Nanjing, 19-dic-2026; 4-21, 21-13, 23-21): SCMP (https://www.scmp.com/economy/china-economy/article/3378757/world-badminton-champion-shi-yuqi-outlasts-robot-real-world-ai-showdown), Global Times (https://www.globaltimes.cn/page/202612/1376573.shtml), VnExpress (https://e.vnexpress.net/news/tech/personalities/world-badminton-champion-shi-yuqi-narrowly-defeats-ai-powered-robot-5159366.html). El límite del brazo y el cambio de ritmo son declaraciones de Shi recogidas por la prensa.
- Ma, Cramariuc, Farshidian y Hutter (ETH Zúrich), «Learning coordinated badminton skills for legged manipulators», Science Robotics, 2025 (https://arxiv.org/abs/2505.22974): cámara a bordo, modelo de roce y filtro de Kalman extendido.
- Cohen et al., «The physics of badminton», New Journal of Physics 17, 063001 (2015).
- Collet, «Shuttlecock velocity decay after smash and slice shots in badminton», arXiv 2601.01412 (2026): más de 500 km/h; la mitad cada ≈ 3,35 m.

Las páginas no se pudieron abrir desde el entorno (red restringida): se verificaron por los resúmenes del buscador.

## Experimento propio (`experiment.py`)
Vuelo con gravedad y roce cuadrático (velocidad terminal de 6,9 m/s). Con 100 imágenes/s y un error de 10 cm por imagen, elegido a propósito para que se vea la corrección, el error típico de caída baja de 0,73 m (4 imágenes) a 0,42 m (8), 0,13 m (16) y 0,07 m (30). No son datos de la ETH.

## Simplificaciones
- No se encontró cómo calcula la pluma Yulong No. 1. Por eso el método se cuenta con el robot de la ETH, y la frase final «lo calcula» extiende esa idea.
- Fue un partido de exhibición. El marcador previo al 21-4 (15-2, etc.) es solo animación.
- La pelota de comparación es una parábola sin roce. Las figuras no están a escala con la cancha y el vuelo va en cámara lenta.
- 500 → 250 → 125 → 63 km/h aplica «la mitad cada 3,35 m» a un tiro de 500 km/h.
- Los tiempos de las barras «pluma» y «brazo» son ilustrativos.
- Audio verificado con métricas (3,4 palabras/s), no de oído.

## Texto para publicar
Este robot le ganó un set 21-4 a un campeón mundial de bádminton 🏸🤖 ¿Cómo sabía dónde iba a caer la pluma?

La pluma puede salir a más de 500 km/h, pero el aire la frena tanto que se desploma. Si corres hacia donde está, llegas tarde. Un robot de la ETH Zúrich muestra el truco: mira el comienzo del vuelo, calcula el resto y lo corrige con cada imagen.

¿Y cómo ganó Shi Yuqi? Notó que el brazo necesita tiempo para moverse, cambió el ritmo y se llevó los otros dos sets: 21-13 y 23-21.

¿Le ganarías un punto? 👇
Guárdalo para no olvidarlo.

Fuentes: SCMP y Global Times (dic 2026); Ma et al., Science Robotics 2025 (ETH Zúrich); Cohen et al., New Journal of Physics 2015; Collet, arXiv 2026; simulación propia.
Animación original de stheq.ia.

#stheqia #robot #badminton #tecnologia #robotica #comofunciona #datoscuriosos #ciencia

## Publicación (Metricool, stheticIA)
- Commit del media: `93fe3a276026a67969c18512bf02bce73883e140`.
- Instagram Reel: 26-dic-2026 10:00 (America/Santiago), post 486670962.
- YouTube Short: 26-dic-2026 16:00 (America/Santiago), post 486671019.
- Aviso: Metricool rechaza las publicaciones por límite de la cuenta desde el 9-dic; si sigue igual, estas quedarán en ERROR.
