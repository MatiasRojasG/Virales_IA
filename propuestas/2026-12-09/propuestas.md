# Propuestas stheq.ia · 2026-12-09 (miércoles)

**Tendencias** (`tools/tendencias_decalogo.py --dias 30`): mediana top 10 — autos y movilidad 2,67 M (máx. 18,4 M);
robótica 2,20 M; día a día 0,81 M; ciberseguridad 0,68 M (máx. 17,9 M); energía 0,32 M; espacio 0,25 M; medicina
0,22 M (máx. 7,1 M); IA aplicada 0,19 M. `tools/tendencias.py --amplio`: «Are These People Real or AI?» (58,4 M),
«I bought every product from AI scam ads» (17,9 M), «um perfil de IA tava ROUBANDO TODOS os vídeos dessa menina» (7,3 M).
Ayer fue **autos y movilidad** (tec18): hoy no se repite. Carrusel: el último es del 7-dic → hoy toca (publicado 10:00).
Solo se toma el tema; nunca se copia nada.

## A · DÍA A DÍA — «¿Cómo reconoce Shazam una canción en un bar lleno de ruido?» (huella acústica) ✅ ELEGIDA (tec19_shazam)
- Tendencia: día a día 0,81 M de mediana; videos de contenido «robado» y reconocido por plataformas (7,3 M).
- Gancho: un bar ruidoso, el celular escucha… ¿cómo sabe qué canción es?
- Escenas: la música llega mezclada con voces y vasos · comparar onda por onda no funciona · el sonido se vuelve un
  mapa (espectrograma) · solo quedan los picos: el ruido tapa muchos, los de la canción sobreviven · estrellas →
  constelación = huella · pares de estrellas: dos tonos + tiempo = código · la grabación se desliza sobre la canción
  y las coincidencias se alinean en un desfase · experimento propio: 300 canciones, ruido ×4, ≈7 % de códigos, 60/60 ·
  cierre: busca su constelación.
- Fuentes: Avery Wang (Shazam), «An Industrial-Strength Audio Search Algorithm», ISMIR 2003; experimento propio
  (`episodes/tec19_shazam/experiment.py`).
- Puntuación: tracción 6 · gancho 9 · interés 9 · visual 10 · fuentes 10 = **44**

## B · ROBÓTICA — «¿Cómo copia un robot tus movimientos en tiempo real?» (teleoperación con captura de movimiento)
- Tendencia: «This Mocap Actress Can Control 6 Robots at Once» (3,1 M); robótica 2,20 M de mediana.
- Gancho: una actriz se mueve y seis robots la imitan al instante.
- Escenas: el traje mide ángulos · el robot tiene otro cuerpo (proporciones) → «retargeting» · equilibrio: no basta
  copiar, hay que no caerse · política entrenada en simulación.
- Fuentes: He et al., «Learning Human-to-Humanoid Real-Time Whole-Body Teleoperation» (H2O, IROS 2024); OmniH2O (2024).
- Puntuación: tracción 9 · gancho 8 · interés 7 · visual 8 · fuentes 8 = **40**

## C · MEDICINA Y SALUD — «¿Por qué la mano de un robot cirujano no tiembla?» (filtrado del temblor y escalado)
- Tendencia: «Robotic heart surgery in India» (7,1 M).
- Gancho: la mano humana siempre tiembla un poquito… ¿cómo se opera con puntos de un milímetro?
- Escenas: temblor fisiológico · el robot filtra · escalado de movimiento · el robot no decide: sigue al cirujano.
- Fuentes: revisión PMC3459596; patente Intuitive US7865269.
- Puntuación: tracción 8 · gancho 7 · interés 8 · visual 9 · fuentes 7 = **39**

**Elección automática:** A (44): gancho de algo que todos usaron, mecanismo muy visual (mapa → estrellas → códigos →
alineación) con datos reales del repo y fuente primaria (el artículo de Shazam). B queda como reserva.
