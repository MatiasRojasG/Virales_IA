# tec28 · ¿Se puede volver a armar una hoja triturada? (stheq.ia)

Reel de stheq.ia (motion graphics dibujados por código, 58,9 s, 1080×1920, 60 fps). Categoría: IA aplicada.
Tendencia: «ChatGPT can put shredded documents back together??» (8,6 M vistas en 2 días). Solo se tomó el tema.

## Escenas
1. Gancho: una hoja «CONFIDENCIAL» entra a la trituradora y sale en tiras. ¿Se puede volver a armar?
2. 20 tiras desordenadas que se barajan; 20! = 2.432.902.008.176.640.000 órdenes (más de dos trillones).
3. La pista: la cuchilla parte una «C»; una mitad en cada tira; los bordes calzan.
4. El método: una tira se compara con varias candidatas; cada pareja recibe una nota (diferencia real de los bordes); se une la mejor y se sigue.
5. Experimento propio: 20 tiras mezcladas al azar vuelven a su lugar en el orden real de las uniones; 19/19.
6. DARPA Shredder Challenge 2011: casi 9.000 equipos; ganó uno que combinó un programa con personas, en 33 días.
7. Cierre: tiras (se rearman) vs. papel picado (corte cruzado); la hoja vuelve a la trituradora (loop).

## Fuentes
- DARPA Shredder Challenge (27-oct a 4-dic-2011): casi 9.000 equipos inscritos; ganó «All Your Shreds Are Belong to U.S.» en 33 días (premio de 50.000 dólares), con algoritmos que proponían parejas de pedazos y personas que las confirmaban. Comunicado de DARPA (2-dic-2011); TechCrunch; Communications of the ACM; Route Fifty (dic-2011).
- DIN 66399: P-2 = tiras (≤ 6 mm de ancho); P-4 = corte cruzado (partículas ≤ 160 mm²). HSM y Fellowes.
- Experimento propio: `experiment.py` (NumPy). Hoja de 1000×1300 px cortada en 20 tiras, mezclada con semilla 7 y rearmada comparando solo los bordes (armado codicioso, sin unir dos orillas en blanco): 19 de 19 uniones correctas (`sim.json`). 20! calculado en Python.

## Simplificaciones
- La hoja del experimento tiene letras grandes y tiras anchas; con texto chico, tiras de 6 mm o muchas hojas mezcladas es mucho más difícil. Los equipos reales combinan programa y personas (se dice en la voz).
- «Nota» = diferencia promedio entre los píxeles de los dos bordes (menor diferencia = mejor nota). Las barras de la animación usan esos valores reales, reescalados.
- «Papel picado» = corte cruzado. No significa imposible: significa muchas más piezas y menos pistas por borde.

## Créditos
Animación, guion, experimento, SFX y música procedural: stheq.ia. Voz: Edge TTS es-CL-CatalinaNeural. Sin fotos de terceros.

## Texto para publicar
**YouTube (título):** ¿Se puede volver a armar una hoja triturada? #shorts

**Descripción / Instagram:**
Tu hoja confidencial pasó por la trituradora… ¿alguien podría volver a armarla? 🧩

Con solo 20 tiras hay más de dos trillones de formas de ordenarlas. Pero la cuchilla deja una pista: cada letra queda partida entre dos tiras vecinas, y sus bordes calzan. Un computador compara el borde de cada tira con todas las demás y une primero las parejas que más se parecen.

Lo probamos con 20 tiras mezcladas al azar: acertó las 19 uniones. Y en 2011, el concurso de documentos triturados de DARPA (Pentágono) lo ganó un equipo que combinó un programa con personas, en 33 días.

¿Tú trituras tus papeles importantes? 👇
Guárdalo para no olvidarlo.

Fuentes: DARPA Shredder Challenge 2011 (DARPA; TechCrunch; ACM) · norma DIN 66399 · experimento propio de stheq.ia.
Animación original de stheq.ia.

#stheqia #tecnologia #inteligenciaartificial #ciberseguridad #privacidad #datoscuriosos #ciencia

## Control de calidad
- ffprobe: h264 1080×1920 60 fps · AAC 48 kHz · 58,88 s.
- Volumen: −14,5 LUFS integrado, pico −2,6 dBTP.
- Hoja de cuadros cada 3 s: `output/hoja_qc.png` (sin solapamientos; contenido entre y≈480 y 1300).
- Ritmo: ≈ 150 palabras en 58,9 s con pausas diseñadas. Subtítulos alineados por palabra con la síntesis. No puedo escuchar el audio: verificado con métricas.

## Publicación
Programado en Metricool (stheticIA, blogId 8154202) con el commit fc79660:
- Instagram Reel: 18 dic 2026, 10:00 (America/Santiago), id 474360297, con portada.
- YouTube Short: 18 dic 2026, 16:00 (America/Santiago), id 474360508.
- Sin carrusel hoy: el último fue el 17-dic (va día por medio).
