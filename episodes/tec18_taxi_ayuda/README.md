# tec18 · Cuando un taxi sin chofer se confunde, ¿quién lo ayuda?
Reel de stheq.ia (motion graphics dibujados por código), 59,8 s, 1080×1920, 60 fps, H.264 + AAC 48 kHz,
−14,4 LUFS, pico −2,7 dBTP. Categoría: **autos y movilidad**. Producido el 8-dic-2026 (elección automática, ver
`propuestas/2026-12-08/propuestas.md`).

## Historia
Taxi sin nadie al volante, detenido frente a unos conos → normalmente maneja solo con cámaras y sensores → aparece un
camión detenido: ¿pasa o espera? → si no está seguro, se detiene → pide ayuda → en una central, una persona ve lo que
ven sus cámaras → no toma el volante: marca la pista cerrada o dibuja un camino → el auto lo revisa con sus sensores y
decide (puede decir que no) → Waymo: ~70 personas a la vez para más de 3.000 autos → no todas igual: Tesla dice que
su gente puede manejar a distancia como último recurso → cierre: una persona lejos que no maneja, solo aconseja.

## Fuentes
- Waymo, «Fleet response: Lending a helpful hand to Waymo's autonomously driven vehicles», blog, mayo 2024
  (https://waymo.com/blog/2024/05/fleet-response/): el vehículo pide ayuda ante situaciones ambiguas; fleet response
  puede indicar pistas cerradas, pedir una pista o proponer un camino; el Waymo Driver evalúa y sigue al mando.
- Waymo, «Advice, not control: the role of remote assistance» (blog) y declaraciones a Reuters / Congreso de EE. UU.
  (feb-2026): ~70 agentes de turno a la vez para más de 3.000 vehículos; no manejan; el auto puede rechazar sugerencias.
- Sen. Ed Markey, informe «Remote Backseat Operators» (31-mar-2026), https://www.markey.senate.gov/remote-assistance-operations-raos-report
  (cobertura: TechCrunch 31-mar-2026, Axios 31-mar-2026): Tesla dijo que sus operadores pueden asumir temporalmente el
  control directo como última escalada; otras empresas dicen que sus operadores nunca manejan.

## Simplificaciones
- Auto, camión, conos y central son dibujos esquemáticos; la pantalla de la central es una representación.
- La mayoría de las situaciones el auto las resuelve sin ayuda (lo dice Waymo); el video muestra el caso en que pide ayuda.
- «70 personas para más de 3.000 autos» es lo que Waymo informó en febrero de 2026 (se dice en la narración).
- Tendencia (solo el tema): «Toyota Built a Self-Driving Car for 5-Year-Olds» (18,1 M) y «Dubai's FIRST autonomous
  taxi» (4,1 M), YouTube, nov-2026.

## Control de calidad
ffprobe 1080×1920, 60 fps, h264, aac 48 kHz, 59,78 s. Hoja de cuadros cada 3 s revisada (sin solapamientos; un
camión que asomaba sobre la cabecera se corrigió con un recorte en y = 330). Diferencia máxima entre cuadros
consecutivos YAVG ≈ 9/255 (sin saltos aislados). Subtítulos alineados por palabra con la síntesis (sin Whisper).
Ritmo: 156 palabras en 59,8 s (≈ 3,3 palabras/s al hablar, con pausas diseñadas). No puedo escuchar el audio: se
verifica con métricas.

## Texto para publicar
Este taxi no tiene chofer… y se quedó quieto. ¿Quién lo ayuda? 🚕

Cuando un auto autónomo no está seguro (un camión detenido, conos, una calle cerrada), se detiene y pide ayuda.
En una central, una persona ve lo que ven sus cámaras y le da un consejo: «esta pista está cerrada» o un camino
posible. Pero en Waymo no toma el volante: el auto revisa la idea con sus sensores y decide él (Waymo, 2024). En
febrero, la empresa dijo tener unas 70 personas atentas a la vez para más de 3.000 autos. No todas lo hacen igual:
Tesla reconoció que su gente puede manejar a distancia como último recurso (informe del senador Ed Markey, mar-2026).

¿Te subirías a un taxi sin chofer? 👇
Guárdalo para no olvidarlo.

Fuentes: Waymo, «Fleet response» (mayo 2024); Waymo ante el Congreso de EE. UU. (feb-2026); informe «Remote Backseat
Operators», Sen. Ed Markey (31-mar-2026).

#stheqia #autosautonomos #robotaxi #waymo #tecnologia #movilidad #inteligenciaartificial

## Publicación (Metricool, marca stheticIA)
- Media: SHA `0f3e0f28d767ebbdd6bf09f1ec5e576a6c356ecf` (raw de `output/tec18_taxi_ayuda.mp4`; portada como miniatura en Instagram).
- Instagram Reel: 8-dic-2026 10:00 (America/Santiago), id 459203914.
- YouTube Short: 8-dic-2026 16:00, id 459204020, título «¿Quién ayuda a un taxi sin chofer cuando se confunde? 🚕 #shorts».
