# tec27 · ¿Cómo te copia un robot en tiempo real? (stheq.ia)

Reel de stheq.ia (motion graphics dibujados por código, 59,9 s, 1080×1920, 60 fps). Categoría: robótica.

## Fuentes
- Fu, Zhao, Wu, Wetzstein y Finn (Stanford), «HumanPlus: Humanoid Shadowing and Imitation from Humans», CoRL 2024 (arXiv 2406.10454; PMLR 270): una sola cámara RGB; estimación de pose del cuerpo y retargeting a 25 fps; política de bajo nivel entrenada en simulación con aprendizaje por refuerzo sobre AMASS (≈ 40 h de movimiento humano) y llevada al robot real sin reentrenar; con hasta 40 demostraciones aprende tareas como doblar un polerón, ponerse un zapato o escribir (60–100 % de éxito).
- He, Luo y otros (Carnegie Mellon), «Learning Human-to-Humanoid Real-Time Whole-Body Teleoperation» (H2O, IROS 2024) y «OmniH2O» (CoRL 2024): teleoperación de cuerpo completo con cámara RGB, imitador entrenado en simulación y retargeting de movimientos humanos al robot.

## Simplificaciones
- «Copia tus ángulos»: el retargeting real además ajusta proporciones y límites de cada articulación del robot.
- «Cerebro de equilibrio» = la política de control de bajo nivel (Humanoid Shadowing Transformer en HumanPlus).
- Las cifras (25 por segundo, 40 h, 40 ejemplos) son de HumanPlus; otros sistemas usan trajes de captura de movimiento o visores de realidad virtual. Se dice en la voz que aún es investigación.
- La animación de la simulación (robots que caen cada vez menos) es ilustrativa, no datos del artículo.

## Créditos
Animación, guion, SFX y música procedural: stheq.ia. Voz: Edge TTS es-CL-CatalinaNeural. Sin fotos de terceros.

## Texto para publicar
**YouTube (título):** ¿Cómo te copia un robot en tiempo real? #shorts

**Descripción / Instagram:**
Levantas el brazo… y el robot lo levanta contigo. ¿Cómo sabe qué hacer? 🤖

Una cámara te mira y una IA marca tus puntos clave (hombros, codos, rodillas). En HumanPlus, de Stanford, eso pasa 25 veces por segundo. Como el robot tiene otro cuerpo, no copia dónde está tu mano: copia tus ángulos. Y para no caerse usa un controlador de equilibrio entrenado en simulación con unas 40 horas de movimiento humano.

Con hasta 40 ejemplos grabados así, el robot aprendió a hacer solo tareas como doblar un polerón. Todavía es investigación.

¿Le enseñarías a un robot a hacer tus tareas? 👇
Guárdalo para no olvidarlo.

Fuentes: Fu et al., HumanPlus (Stanford, CoRL 2024) · He et al., H2O y OmniH2O (Carnegie Mellon, 2024).
Animación original de stheq.ia.

#stheqia #robotica #robots #inteligenciaartificial #tecnologia #humanoides #ciencia

## Control de calidad
- ffprobe: h264 1080×1920 60 fps · AAC 48 kHz · 59,93 s.
- Volumen: −14,5 LUFS integrado, pico −2,7 dBFS.
- Hoja de cuadros cada 3 s: `output/hoja_qc.png` (sin solapamientos; todo entre y≈480 y 1300).
- Ritmo: ≈ 165 palabras en 59,9 s con pausas diseñadas (≈ 3,3 palabras/s al hablar). Subtítulos alineados por palabra con la síntesis. No puedo escuchar el audio: verificado con métricas.

## Publicación
Programado en Metricool (stheticIA, blogId 8154202) con el commit 3325659:
- Instagram Reel: 17 dic 2026, 12:00 (America/Santiago) — id 472726674, con portada.
- YouTube Short: 17 dic 2026, 16:00 (America/Santiago) — id 472726813.
- Carrusel de noticias 17-dic (commit f60236c): Instagram, 10:00 — id 472725294 (5 noticias: Samsung Texas, Apple–Micron, demanda de 4 estados a empresas de IA, ataque al Departamento de Justicia, pacto de IA de la Casa Blanca).
