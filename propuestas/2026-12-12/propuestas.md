# Propuestas stheq.ia · 2026-12-12 (sábado)

**Tendencias** (`tools/tendencias_decalogo.py --dias 30`): mediana top 10 — autos y movilidad 2,59 M (máx. 20,3 M);
robótica 2,31 M; día a día 0,89 M; energía 0,78 M; ciberseguridad 0,65 M; medicina 0,30 M; espacio 0,22 M;
IA aplicada 0,19 M. `tools/tendencias.py --amplio`: humor con ChatGPT domina (22,4 M; 21,7 M), «Real vs AI Image!» (10,6 M).
Ayer fue **ciberseguridad** (tec21): hoy no se repite. Carrusel: el último es del 11-dic → hoy no toca (día por medio).
Solo se toma el tema; nunca se copia nada.

## A · AUTOS Y MOVILIDAD — «¿Por qué un auto eléctrico sale tan rápido del semáforo?» (fuerza desde cero vueltas) ✅ ELEGIDA (tec22_auto_electrico)
- Tendencia: «Toyota Built a Self-Driving Car for 5-Year-Olds» (20,3 M); autos 2,59 M de mediana (48 videos);
  «BYD … carro elétrico que ultrapassou os 500 km/h» (1,5 M).
- Gancho: semáforo en verde; un auto eléctrico familiar, sin ruido, sale primero.
- Escenas: el motor a bencina tiene que «tomar vueltas» (su fuerza crece con las rpm) · cambios de marcha = instantes
  sin empujar · el eléctrico empuja con imanes: fuerza máxima desde parado · una sola marcha · experimento propio:
  misma potencia y peso → 0–100 en 6,2 s vs 7,6 s · a alta velocidad la ventaja se achica · cierre.
- Fuentes: Edmunds «Do Electric Cars Have Transmissions?»; Mazda USA «How Does EV Instant Torque Work?»;
  Volkswagen UK «Electric motors explained»; experimento propio (`experiment.py`, NumPy).
- Puntuación: tracción 10 · gancho 9 · interés 9 · visual 9 · fuentes 8 = **45**

## B · ROBÓTICA — «¿Cómo se levanta un robot humanoide después de caerse?»
- Tendencia: «Somnia Robotics … humanoid robot rolling from its stomach» (1,5 M); robótica 2,31 M de mediana.
- Gancho: el robot cae de cara al piso… y se levanta solo.
- Escenas: muchas posturas posibles · reglas escritas a mano fallan · aprendizaje por refuerzo en simulación con miles
  de caídas · pasar de la simulación al robot real.
- Fuentes: Huang et al., «Learning Humanoid Standing-up Control across Diverse Postures» (HoST, RSS 2025).
- Puntuación: tracción 9 · gancho 8 · interés 7 · visual 8 · fuentes 7 = **39**

## C · ENERGÍA — «¿Cómo graba de noche una cámara solar?» (panel + batería + bajo consumo)
- Tendencia: «Câmera Wifi Solar #cctv» (1,7 M); «Câmera de Segurança Solar…» (1,4 M); energía 0,78 M de mediana.
- Gancho: una cámara sin enchufe sigue grabando a las 3 de la mañana.
- Escenas: el panel llena una batería de día · la cámara duerme y despierta con un sensor de movimiento (PIR) ·
  balance de energía diario · por qué falla después de varios días nublados.
- Fuentes: fichas técnicas de fabricantes; U.S. DOE «Solar Photovoltaic Technology Basics».
- Puntuación: tracción 8 · gancho 8 · interés 7 · visual 8 · fuentes 6 = **37**

**Elección automática:** A (45 puntos). Es la categoría con más vistas, el gancho es una escena que todos han visto
(un auto silencioso que sale primero), el mecanismo se dibuja muy bien (curvas de fuerza, marchas, carrera) y se
respalda con un experimento propio, contado como ejemplo y sin exagerar: a alta velocidad la ventaja se achica.
