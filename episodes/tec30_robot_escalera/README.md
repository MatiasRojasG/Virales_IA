# tec30 · ¿Cómo sabe el robot aspiradora que viene una escalera?

Reel de stheq.ia (motion graphics dibujados por código, 57,5 s, 1080×1920, 60 fps, H.264 + AAC 48 kHz, −14,4 LUFS, pico −3,3 dBFS). Categoría: **robótica**. Elección automática del 20-dic-2026 (`propuestas/2026-12-20/propuestas.md`, 45 puntos).
Tendencia: robótica, mediana top-10 de Shorts 3,43 M en 30 días («¿Acaban de engañar al robot» 4,6 M; «¿Por qué este robot no agarra el lápiz?» 4,5 M). Solo se tomó el tema.

## Fuentes
- Roborock, centro de soporte: «Why does robot cleaner refuse to clean the dark carpet?» — las alfombras oscuras activan los sensores de desnivel igual que un borde (support.roborock.com).
- eufy (Anker), soporte: «Why Is RoboVac Not Suitable for Black Flooring or Carpet?» y blog «Do Robot Vacuums Fall Down Stairs?» — emisores infrarrojos bajo el robot; si la luz no vuelve, frena y retrocede; lo oscuro absorbe el infrarrojo; el polvo en los sensores afecta la detección.
- IEEE Spectrum, reseña del iRobot Roomba 980 — un ingeniero de iRobot explica que la alfombra negra absorbe el infrarrojo de los sensores de desnivel.
- ECOVACS, «Will Robot Vacuums Fall Down Stairs?» — sensores de desnivel infrarrojos.

## Experimento propio (`experiment.py`)
Simulación 1D con NumPy: luz que vuelve ∝ reflectancia / distancia²; sensor a 1,5 cm del piso; escalón de 17 cm; reflectancias supuestas madera 0,50 y alfombra negra 0,04; ruido 2 %; umbral 20 %. Resultado: madera 100 %, alfombra ≈ 8 % («menos de un décimo»), vacío < 1 %; ambas caen bajo el límite. Son supuestos propios de orden de magnitud, no datos de un fabricante; la narración lo dice («lo simulamos», «en este ejemplo»).

## Simplificaciones
- Se dibujan 4 sensores; el número y la posición cambian según el modelo. Algunos modelos usan otros sensores o permiten marcar alfombras oscuras en la app.
- La pieza vista desde arriba es un recorrido ilustrativo.

## Texto para publicar
El robot va directo a la escalera… y frena justo en el borde. ¿Cómo supo que ahí no había piso? 🤖
Debajo lleva sensores que lanzan luz infrarroja al suelo: si rebota, hay piso; si no vuelve, frena. Por eso una alfombra negra le parece un precipicio (lo reconocen Roborock, eufy e iRobot).
¿A tu robot le pasa con alguna alfombra? 👇
Guárdalo para no olvidarlo.
Fuentes: soporte de Roborock y eufy; IEEE Spectrum (reseña Roomba 980); simulación propia.
#stheqia #robotaspiradora #robotica #tecnologia #sensores #hogarinteligente #ciencia

## Publicación (Metricool, stheticIA)
- Commit del media: `21d02527fdc4537b7a23b2486d06bca7f21252a3`.
- Instagram Reel: 20-dic-2026 10:00 (America/Santiago), post 476910201.
- YouTube Short: 20-dic-2026 16:00 (America/Santiago), post 476910260 — «¿Cómo sabe el robot aspiradora que viene una escalera? #shorts».
