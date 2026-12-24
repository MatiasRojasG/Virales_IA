# tec34 · ¿Cómo dibuja una app en un enredo de luces?

Reel de stheq.ia (motion graphics dibujados por código, 1080×1920, 60 fps, H.264 + AAC 48 kHz, 59,9 s, −14,5 LUFS, pico −2,8 dBFS). Categoría: **día a día**. Elección automática del 24-dic-2026 (`propuestas/2026-12-24/propuestas.md`, 44 puntos).

## Historia
Luces enrolladas como caigan → una app dibuja una estrella → para el celular son un cable numerado: no sabe dónde quedó cada luz → una por foto: 400 fotos → todas parpadean a la vez, cada una con su ritmo → con 9 destellos se distinguen más de 500 → la cámara arma el mapa → la estrella → si el cable se mueve, escanear de nuevo → se le pregunta a cada luz dónde está (loop).

## Experimento propio (`experiment.py`)
400 luces en un cable en zigzag; cada una parpadea su número en binario (9 destellos, 2⁹ = 512 códigos). Una cámara simulada, con ruido y brillo variable, detectó los 400 puntos y ubicó bien 400/400, con error medio de 0,39 px. El video usa esas posiciones y esos códigos.

## Fuentes
- La app escanea cada LED con la cámara y arma un mapa virtual; si se mueve la instalación, hay que repetirlo: Twinkly (https://help.twinkly.com/en/help/how-to-map-my-twinkly, https://twinkly.com/blogs/magazine/explore-the-twinkly-magic-the-most-powerful-app-in-decorative-smart-led-lighting).
- Cada LED cambia de color en una secuencia propia, como un código que la cámara lee: leds.shop (https://www.leds.shop/blogs/twinkly/wie-funktioniert-das-twinkly-mapping).
- Cada LED destella su número en binario y los ciclos crecen con log n; calibraron 250 luces con 8 cuadros de cámara (2⁸ = 256): N. Wiley y L. Gaitskell, informe estudiantil ADULI-LED, MIT, 2024 (https://fpga.mit.edu/videos/2024/team35/report.pdf).
- Un cuadro de video por bit del patrón: LightWork (https://github.com/asdlei99/lightwork).

Las páginas no se pudieron abrir desde el entorno (red restringida): se verificaron por los resúmenes del buscador.

## Simplificaciones
- Se muestra el método binario (prendida/apagada). Las marcas no publican su código exacto; algunas usan colores.
- 9 destellos es el mínimo teórico para 400 luces; un producto real puede usar más para corregir errores.
- Es una vista de frente: con un solo escaneo, las luces de atrás no se ven.
- Solo sirve con luces direccionables (cada LED se controla por separado), no con guirnaldas comunes.
- Audio verificado con métricas, no de oído.

## Texto para publicar
Enrollas las luces en el árbol como caigan… y una app dibuja una estrella encima 🎄 ¿Cómo sabe dónde quedó cada luz?

El truco: todas parpadean a la vez, cada una con su propio ritmo. Ese ritmo es su nombre. Con solo 9 destellos se pueden distinguir más de 500 luces; la cámara los lee y arma un mapa. Estudiantes del MIT ubicaron 250 luces con solo 8 cuadros de cámara.

¿Qué dibujarías en tu árbol? 👇
Guárdalo para no olvidarlo.

Fuentes: centro de ayuda de Twinkly; leds.shop; Wiley y Gaitskell, ADULI-LED (MIT, 2024); simulación propia.
Animación original de stheq.ia.

#stheqia #navidad #lucesdenavidad #tecnologia #comofunciona #datoscuriosos #ciencia #led

## Publicación (Metricool, stheticIA)
- Commit del media: `d75c17e868d0d7832fb21308624e49932c7ee5db`.
- Instagram Reel: 24-dic-2026 10:00 (America/Santiago), post 484088025.
- YouTube Short: 24-dic-2026 16:00 (America/Santiago), post 484088113.
- Aviso: Metricool rechaza las publicaciones por límite de la cuenta («You have reached your Metricool account limit») desde el 9-dic; si sigue igual, estas quedarán en ERROR.
