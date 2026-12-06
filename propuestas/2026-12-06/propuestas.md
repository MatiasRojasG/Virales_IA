# Propuestas stheq.ia · 2026-12-06 (domingo)

**Tendencias** (`tools/tendencias_decalogo.py --dias 30`, la API de YouTube respondió): mediana top 10 — autos y
movilidad 2,25 M; robótica 1,78 M; día a día 1,30 M; ciberseguridad 0,67 M; energía 0,43 M; espacio 0,21 M;
IA aplicada 0,19 M; medicina 0,18 M (máx. 20,4 M). `tools/tendencias.py --amplio`: «ChatGPT Called My Checkmate
Invalid» (10,4 M), «chat gpt knows better» (8,9 M, ajedrez), «"Ai will take over the world" chatgpt» (7,3 M, ajedrez),
«This Mocap Actress Can Control 6 Robots at Once» (3,0 M). Ayer fue **autos y movilidad** (taco en Maps): hoy no se
repite. Carrusel: el último es del 5-dic → hoy no toca (día por medio; además es domingo). Solo se toma el tema.

## A · IA APLICADA — «¿Por qué ChatGPT hace jugadas ilegales en ajedrez?» ✅ ELEGIDA (tec16_ajedrez_ciego)
- Tendencia: tres shorts de ChatGPT jugando ajedrez suman ~26,6 M de vistas en 30 días (10,4 M; 8,9 M; 7,3 M).
- Gancho: juegas contra ChatGPT y de repente mueve un alfil que ya no existe. ¿Hace trampa?
- Escenas: alfil fantasma · reglas claras que cualquier programa cumple · no ve el tablero: recibe una lista de
  jugadas · imagina el tablero a ciegas · aprendió adivinando la siguiente palabra; aperturas repetidas vs.
  posiciones nuevas · real vs. imaginado: el alfil capturado sigue en su cabeza · seguimiento del estado; mejor con
  el tablero o un programa que revisa · cierre: no hace trampa, juega a ciegas.
- Fuentes: Toshniwal et al., «Chess as a Testbed for Language Model State Tracking», AAAI-22; Kuo, Hsueh y Tsai,
  «Large Language Models on the Chessboard» (arXiv 2308.15118, 2023); «Hallucinations on the Board» (arXiv
  2608.04240, 2026).
- Puntuación: tracción 10 · gancho 9 · interés 9 · visual 9 · fuentes 8 = **45**

## B · ROBÓTICA — «¿Cómo copia un robot tus movimientos en tiempo real?» (teleoperación por captura de movimiento)
- Tendencia: robótica 1,78 M de mediana; «This Mocap Actress Can Control 6 Robots at Once» 3,0 M.
- Gancho: una persona levanta el brazo… y seis robots lo levantan a la vez.
- Escenas: captura de movimiento (ángulos de articulaciones) · el robot tiene otras proporciones: «retargeting» ·
  el control de equilibrio corrige para que no se caiga · latencia.
- Fuentes: He et al., «H2O: Learning Human-to-Humanoid Real-Time Whole-Body Teleoperation» (CMU, IROS 2024); Fu et
  al., «HumanPlus» (Stanford, CoRL 2024).
- Puntuación: tracción 8 · gancho 8 · interés 7 · visual 9 · fuentes 8 = **40**

## C · DÍA A DÍA — «¿Por qué tu celular se pone lento cuando se calienta?» (limitación térmica)
- Tendencia: día a día 1,30 M de mediana.
- Gancho: juegas en el celular al sol y de pronto todo se traba.
- Escenas: el chip produce calor al trabajar · si sube mucho la temperatura, baja la frecuencia para protegerse ·
  menos calor, menos velocidad · consejos.
- Fuentes: Apple, «If your iPhone or iPad gets too hot or too cold» (soporte); Android Developers, «Thermal API».
- Puntuación: tracción 7 · gancho 8 · interés 9 · visual 8 · fuentes 8 = **40**

**Elección:** A (45): la tendencia más vista del día por lejos, un gancho con humor que todos entienden (la IA «hace
trampa») y un mecanismo muy visual (tablero real vs. tablero imaginado). No se citan cifras de tasas de error porque
varían mucho entre modelos; la voz dice «suele». B y C quedan como reserva.
