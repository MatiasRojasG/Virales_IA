# Propuestas stheq.ia · 2026-12-10 (jueves)

**Tendencias** (`tools/tendencias_decalogo.py --dias 30`): mediana top 10 — autos y movilidad 2,72 M (máx. 18,9 M);
robótica 2,26 M; día a día 0,83 M; ciberseguridad 0,61 M (máx. 18,0 M); energía 0,59 M; medicina 0,26 M (máx. 7,3 M);
espacio 0,22 M; IA aplicada 0,19 M. `tools/tendencias.py --amplio`: «Are These People Real or AI?» (59,2 M),
«I bought every product from AI scam ads» (18,0 M).
Ayer fue **día a día** (tec19): hoy no se repite. Carrusel: el último es del 9-dic → hoy no toca (día por medio).
Solo se toma el tema; nunca se copia nada.

## A · MEDICINA Y SALUD — «¿Por qué no tiembla la mano de un robot cirujano?» (filtro del temblor y escala) ✅ ELEGIDA (tec20_pulso_robot)
- Tendencia: «Robotic heart surgery in India» (7,3 M); medicina 0,26 M de mediana.
- Gancho: tu mano tiembla ahora mismo… ¿cómo opera un robot cirujano sin temblar?
- Escenas: temblor fisiológico ≈10 veces/s y ≈0,1 mm · en un vaso de pocos mm importa · consola y brazos que copian
  el movimiento · lento (intención) vs rápido (temblor) → filtro · escala 7:1 (7 cm de la mano = 1 cm de pinza) ·
  estudio 2004: solo filtro = pinzas comunes; con escala, mejor · simulación propia: temblor ≈40 veces menor · cierre.
- Fuentes: Prasad et al., J Am Coll Surg 2004;199(6):863–868; Camarillo, Krummel y Salisbury, Am J Surg 2004;
  revisiones sobre temblor fisiológico en microcirugía (8–12 Hz; 50–200 µm); experimento propio.
- Puntuación: tracción 8 · gancho 9 · interés 9 · visual 10 · fuentes 9 = **45**

## B · ROBÓTICA — «¿Cómo copia un robot tus movimientos en tiempo real?» (teleoperación con captura de movimiento)
- Tendencia: «This Mocap Actress Can Control 6 Robots at Once» (3,2 M); robótica 2,26 M de mediana.
- Gancho: una persona se mueve y varios robots la imitan al instante.
- Escenas: el traje mide ángulos · otro cuerpo, otras proporciones (retargeting) · no basta copiar: hay que no caerse ·
  política entrenada en simulación.
- Fuentes: He et al., «Learning Human-to-Humanoid Real-Time Whole-Body Teleoperation» (H2O, IROS 2024); OmniH2O (2024).
- Puntuación: tracción 8 · gancho 8 · interés 7 · visual 8 · fuentes 8 = **39**

## C · IA APLICADA — «¿Cómo se sabe si una foto la hizo una IA?» (marcas de agua invisibles y credenciales de contenido)
- Tendencia: «Are These People Real or AI?» (59,2 M); «Real vs AI Image!» (9,9 M).
- Gancho: dos caras, una es falsa… ¿cómo lo sabría un computador?
- Escenas: a simple vista ya no se distingue · marca de agua invisible en los píxeles · credenciales firmadas que viajan
  con el archivo · por qué se pueden borrar y qué significa que no haya marca.
- Fuentes: Google DeepMind, SynthID (2023–2025); C2PA, especificación de Content Credentials.
- Puntuación: tracción 10 · gancho 8 · interés 9 · visual 6 · fuentes 8 = **41**

**Elección automática:** A (45 puntos). Gancho que el espectador siente en su propio cuerpo, mecanismo muy dibujable
(onda lenta + vaivén rápido → filtro; reglas 7:1) y un estudio controlado que da un giro inesperado (la escala importa
más que el filtro).
