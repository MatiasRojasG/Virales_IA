# tec10 · ¿Por qué un robot de dos piernas no se cae?

Reel de stheq.ia (motion graphics dibujados por código), 53,6 s, 1080×1920, 60 fps. Categoría: robótica.

## Fuentes
- M. Hirose y T. Takenaka (Honda R&D), «Development of the Humanoid Robot ASIMO», *Honda R&D Technical Review* 13(1), abril 2001 — https://global.honda/en/technical-review/PDF/013-1/013-1_1e.pdf · sensores: giroscopio y acelerómetro, sensor de fuerza de 6 ejes en cada tobillo; el centro de la fuerza de reacción del suelo no puede salir del área de las plantas; control de reacción del suelo (tobillos), control del ZMP deseado (mueve el torso), control de la posición de aterrizaje del pie (largo del paso).
- TU Delft OCW, «5.4.2 The ASIMO robot» — https://ocw.tudelft.nl/course-readings/5-4-2-the-asimo-robot/ · giroscopio en el cuerpo; torso en sentido contrario a la caída; ajuste del paso.
- Punto de momento cero: M. Vukobratović y D. Juričić, «Contribution to the Synthesis of Biped Gait» (1968); M. Vukobratović y B. Borovac, «Zero-Moment Point — Thirty Five Years of its Life», *Int. J. Humanoid Robotics* (2004).
- Contexto (solo en el texto de la publicación): Reuters, 28-nov-2026, «Samsung Electronics gears up for debut of its first humanoid robot» (fuentes anónimas; Samsung no comentó).

## Escenas
1. Gancho: flecha roja (empujón), el robot se inclina y da un paso. «?».
2. Peso arriba (flecha) y apoyo chico (zona bajo los pies).
3. Regla: línea desde el centro del peso hasta un punto rojo en el suelo; dentro de la zona → ✓; se inclina, el punto sale y el robot cae; retroceso.
4. Giroscopio (anillo que gira en el pecho), acelerómetro, «≈ oído interno», flechas de fuerza del suelo en los tobillos.
5. Correcciones: 1 · tobillos, 2 · torso, 3 · paso (empujones cada vez más fuertes; la cámara sigue al robot).
6. «ASIMO · Honda», «punto de momento cero», «1968».
7. Cierre: siente, corrige, da un paso; el último cuadro empalma con el primero.

## Simplificaciones
- El punto rojo es la proyección del centro de masa (válido casi quieto); con movimiento rápido el ZMP se calcula también con las aceleraciones.
- Las tres correcciones son las de ASIMO; los humanoides actuales combinan estas ideas con otras técnicas (por ejemplo, control aprendido en simulación). Por eso la narración dice «así lo hacía ASIMO».
- «Como tu oído interno» es una analogía.

## Control de calidad
- ffprobe: h264 1080×1920 60 fps, AAC 48 kHz, 53,58 s. Loudness −14,4 LUFS, pico verdadero −3,0 dBTP.
- Hoja de cuadros cada 3 s revisada: sin solapamientos ni pantallas vacías; textos dentro de 480–1300.
- Voz: es-CL-CatalinaNeural (+15 %, −10 Hz), ≈ 3,5 palabras/s (162 palabras en 45,8 s de habla). No se puede escuchar: verificado por métricas.

## Texto para publicar
¿Por qué un robot de dos piernas no se cae? 🤖

La regla: el punto donde su peso empuja el suelo tiene que quedar dentro de sus pies. Para saber si se inclina usa un giroscopio y un acelerómetro (como tu oído interno) y sensores de fuerza en los tobillos. Si lo empujas, corrige con los tobillos, después con el torso… y si no alcanza, da un paso justo donde iba a caer. Así lo hacía ASIMO, de Honda (Honda R&D, 2001). Y Samsung prepara su primer humanoide para enero, según Reuters.

¿Te atreverías a empujar uno? 👇
Guárdalo para no olvidarlo.

Fuentes: Hirose y Takenaka, «Development of the Humanoid Robot ASIMO», Honda R&D Technical Review (2001); Vukobratović y Borovac, «Zero-Moment Point», Int. J. Humanoid Robotics (2004); Reuters (28 nov 2026).
Animación: stheq.ia (sin fotos de terceros).

#stheqia #robotica #robots #humanoides #tecnologia #ciencia #ingenieria
