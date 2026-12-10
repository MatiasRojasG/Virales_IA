# tec20 · ¿Por qué no tiembla la mano de un robot cirujano?

Reel de stheq.ia (Instagram + YouTube Shorts), 58 s, motion graphics dibujados por código (`reelforge/`).
Categoría: **medicina y salud**. Tendencia: «Robotic heart surgery in India» (7,3 M de vistas, YouTube, 30 días). Solo se tomó el tema.

## Historia
Tu mano tiembla ahora mismo → ese temblor (≈10 veces por segundo, ≈0,1 mm) importa en un vaso de pocos milímetros →
con un robot, el cirujano opera desde una consola y los brazos copian el movimiento → ¿también el temblor? → lo que
el cirujano quiere es lento y el temblor es rápido: un filtro deja pasar lo lento y borra lo rápido → segundo truco,
la escala: con 7:1, 7 cm de la mano son 1 cm de pinza y el temblor que queda se achica → estudio de 2004: solo el
filtro no superó a las pinzas comunes; con escala, sí → en nuestra simulación el temblor en la punta quedó ≈40 veces
más chico → respuesta: borra lo que vibra y achica todo lo demás.

## Fuentes
- Prasad SM, Prasad SM, Maniar HS, Chu C, Schuessler RB, Damiano RJ Jr. «Surgical robotics: impact of motion scaling on
  task performance». *J Am Coll Surg* 2004;199(6):863–868. doi:10.1016/j.jamcollsurg.2004.08.027 — 15 personas sin
  experiencia quirúrgica perforaron blancos microscópicos con una aguja 29G; con solo filtro de temblor (1:1) la
  precisión no fue distinta de la de instrumentos laparoscópicos; con escala 2,5:1 y 7:1 mejoró significativamente.
  Conclusión de los autores: la escala de movimiento, más que el filtro de temblor, explica la mayor precisión.
- Camarillo DB, Krummel TM, Salisbury JK. «Robotic technology in surgery: past, present, and future». *Am J Surg*
  2004 — filtrado del temblor y escala de movimiento en sistemas teleoperados (da Vinci).
- Lanfranco AR et al. «Robotic surgery: a current perspective». *Ann Surg* 2004 (PMC1356187) — consola, brazos,
  escala y filtrado del temblor.
- Temblor fisiológico en cirugía: típicamente 8–12 Hz; en microcirugía, del orden de 50–200 µm RMS (Riviere y
  Khosla, CMU; Coulson et al. 2016; revisiones en PMC). Se narra como «unas diez veces por segundo» y «cerca de una
  décima de milímetro».
- **Experimento propio** (`experiment.py`, NumPy/SciPy): temblor sintético de 10 Hz (≈141 µm RMS en 2D) sobre una
  trayectoria lenta; filtro pasa-bajos Butterworth de 4 Hz → ≈22 µm; más escala 7:1 → ≈3,2 µm (≈44 veces menos;
  se narra «unas cuarenta veces»). Es un modelo simple, no el algoritmo de ningún robot comercial
  (`resultados.json`).

## Simplificaciones
- Mano, consola, brazos y vaso son dibujos; el temblor de la escena inicial está exagerado para que se vea.
- Las curvas de temblor, filtro y punta salen del experimento propio.
- «Pinzas comunes» = instrumentos laparoscópicos manuales del estudio.
- No se dice qué frecuencia de corte usa un robot comercial (no hay fuente pública verificada); el 4 Hz es de nuestra simulación.

## Créditos
Voz: Edge TTS es-CL-CatalinaNeural. Música y SFX procedurales (`reelforge/audio.py`). Sin fotos de terceros.

## Publicación (Metricool, marca stheticIA)
- Commit del video: `4950691af3b5bbbdf731d4089045eceefee51db8`.
- Instagram Reel: jueves 10-dic-2026, 10:00 (America/Santiago), post 462287293.
- YouTube Short: jueves 10-dic-2026, 16:00 (America/Santiago), post 462287390. Título: «¿Por qué no tiembla la mano de un robot cirujano? #shorts».
- Control de calidad: 1080×1920, 60 fps, H.264 + AAC 48 kHz, 58,6 s; −14,5 LUFS, pico −2,7 dBTP; subtítulos alineados por palabra desde la misma línea de tiempo de la voz.

### Texto
Tu mano está temblando ahora mismo… ¿cómo opera un robot cirujano sin temblar? 🤖🫀 — Dos trucos: un filtro que deja
pasar lo lento y borra el vaivén rápido del temblor, y la escala (7 a 1). Prasad et al., J Am Coll Surg 2004. —
¿Te dejarías operar por un robot manejado por un cirujano? — Guárdalo para no olvidarlo. — Fuentes. —
#stheqia #cirugiarobotica #robotica #medicina #tecnologia #ciencia #salud
