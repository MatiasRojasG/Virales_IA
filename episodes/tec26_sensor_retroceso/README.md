# tec26 · ¿Cómo sabe el sensor de retroceso a cuánto está la pared?

Reel de stheq.ia (motion graphics dibujados por código, 59,9 s, 1080×1920, 60 fps). Categoría: autos y movilidad.

## Fuentes
- Bosch, ficha de los sensores ultrasónicos de 6.ª generación (Bosch Mobility Aftermarket, 2023): técnica de eco con frecuencia ultrasónica variable entre 43 y 60 kHz; alcance de 15 cm hasta 2,5 / 4,5 / 5,5 m según la variante.
- Texas Instruments, notas de aplicación sobre ultrasonido (SLAA907, SLAA911): el mismo transductor emite y escucha; tiempo de vuelo de ida y vuelta; ≈ 343 m/s en el aire a 20 °C; la temperatura cambia la velocidad del sonido y se compensa.
- Kia, manuales del propietario («Reverse Parking Distance Warning» y sus limitaciones): pitido intermitente entre 120 y 60 cm, más frecuente entre 60 y 30 cm y continuo bajo 30 cm; cuerdas, cadenas, postes delgados, nieve o un sensor cubierto de nieve o hielo pueden no detectarse; el sistema es un apoyo y el conductor debe mirar.
- Mazda, manual del MX-5 («Parking Sensor System»): el pitido se acelera al acercarse y es continuo a unos 35 cm.
- Oído humano: hasta ≈ 20 000 Hz (referencia general de audiología).

## Cálculo propio
1 m de distancia = 2 m de ida y vuelta; 2 m ÷ 343 m/s = 0,0058 s ≈ 6 milésimas (el cronómetro muestra 0,006 s). En el cierre, 1,6 m → 0,009 s.

## Simplificaciones
- Las distancias de los pitidos (120/60/30 cm) son las de Kia; cambian según la marca («en muchos autos»).
- El dibujo del sonido es un arco que viaja; el haz real es más ancho y en 3D, y los sensores vecinos también escuchan.
- «Más de 40 000 por segundo» resume el rango 43–60 kHz de Bosch.

## Créditos
Animación, guion, pitidos y música procedural: stheq.ia. Voz: Edge TTS es-CL-CatalinaNeural. Sin fotos de terceros.

## Texto para publicar
**YouTube (título):** ¿Cómo sabe el sensor de retroceso a cuánto está la pared? #shorts

**Descripción / Instagram:**
Retrocedes y el pitido se acelera… pero atrás no hay cámara ni ojos. ¿Cómo sabe cuánto falta? 🚗🔊

Los circulitos del parachoques lanzan un sonido tan agudo que no lo oímos (ultrasonido, entre 43 y 60 mil vibraciones por segundo en los sensores de Bosch), escuchan el eco y cronometran la vuelta. A 343 m/s, un eco que tarda 6 milésimas significa que la pared está a 1 metro.

En muchos autos el pitido se vuelve continuo a unos 30 cm. Ojo: un poste delgado o la nieve pueden devolver poco eco, así que igual hay que mirar.

¿Tu auto tiene sensor o te estacionas a la antigua? 👇
Guárdalo para no olvidarlo.

Fuentes: Bosch, sensores ultrasónicos 6.ª generación (2023) · Texas Instruments, notas de aplicación de ultrasonido · manuales del propietario de Kia y Mazda.
Animación original de stheq.ia.

#stheqia #autos #tecnologia #sensores #estacionar #ciencia #ultrasonido

## Control de calidad
- ffprobe: h264 1080×1920 60 fps · AAC 48 kHz · 59,88 s.
- Volumen: −14,4 LUFS integrado, pico verdadero −3,1 dBTP.
- Hoja de cuadros cada 3 s: `output/hoja_qc.png` (sin solapamientos; arcos de sonido recortados sobre el suelo).
- Ritmo: ≈ 170 palabras en 59,9 s con pausas diseñadas (≈ 3,3 palabras/s al hablar). No puedo escuchar el audio: verificado con métricas.

## Publicación
Programado en Metricool (stheticIA, blogId 8154202) con el commit 3addfff:
- Instagram Reel: 16 dic 2026, 10:00 (America/Santiago) — id 471022916, con portada.
- YouTube Short: 16 dic 2026, 16:00 (America/Santiago) — id 471023039.
- Sin carrusel hoy (el último fue el 15-dic; día por medio → próximo el 17-dic).
