# Propuestas stheq.ia · 2026-12-05 (sábado)

**Tendencias** (`tools/tendencias_decalogo.py --dias 30`, la API de YouTube respondió): mediana top 10 — autos y
movilidad 2,23 M; robótica 1,44 M; día a día 0,81 M; ciberseguridad 0,67 M; energía 0,49 M; IA aplicada 0,44 M;
medicina 0,20 M (máx. 20,1 M); espacio 0,19 M. `tools/tendencias.py --amplio`: «I bought every product from AI scam
ads» (17,3 M), «Are These People Real or AI?» (53 M). Ayer fue **robótica** (láser contra piojos): hoy no se repite.
Carrusel: el último es del 3-dic → hoy toca (día por medio, CLAUDE.md). Solo se toma el tema; nunca se copia nada.

## A · AUTOS Y MOVILIDAD — «¿Cómo sabe Google Maps que hay taco?» ✅ ELEGIDA (tec15_taco_maps)
- Tendencia: autos y movilidad es la categoría con más vistas (2,23 M de mediana; máx. 16,8 M «How China controls
  the AI cars with gestures»; «Dubai's first autonomous taxi» 2,7 M). Todos usamos Maps o Waze a diario.
- Gancho: una calle vacía… y el mapa la marca en rojo.
- Escenas: calle vacía en rojo · Berlín 2020: un artista tira un carrito con 99 celulares y el mapa dibuja un taco ·
  Google no ve las calles en vivo · los celulares de los autos comparten ubicación y velocidad: rápidos = despejado,
  lentos = taco · los 99 celulares a paso de persona = 99 autos casi detenidos · historial de cada calle + datos en
  vivo + IA → cómo estará cuando llegues (>97 % de los viajes, según Google) · cierre: el mapa no ve autos, ve celulares.
- Fuentes: Simon Weckert, «Google Maps Hacks» (feb 2020; CNN, Vice, Irish Times, Android Authority); Google,
  «Google Maps 101: How AI helps predict traffic and determine routes» (3 sep 2020); DeepMind, «Traffic prediction
  with advanced Graph Neural Networks» (3 sep 2020); Derrow-Pinion et al., CIKM 2021.
- Puntuación: tracción 9 · gancho 10 · interés 10 · visual 10 · fuentes 9 = **48**

## B · CIBERSEGURIDAD — «¿Cómo sabe tu banco que esa compra no la hiciste tú?»
- Tendencia: ciberseguridad 0,67 M de mediana; «I bought every product from AI scam ads» 17,3 M.
- Gancho: a las 3 de la mañana te llega un mensaje: «¿Reconoces esta compra?». Y no, no fuiste tú.
- Escenas: tus compras como puntos (lugar, hora, monto) · una compra fuera de patrón · el modelo puntúa el riesgo en
  milisegundos antes de aprobar · falsos positivos (la tarjeta bloqueada en vacaciones) · por qué avisar al banco.
- Fuentes: Visa, Visa Advanced Authorization (puntaje de riesgo en tiempo real, comunicados 2024; cifras por
  verificar antes de producir); Mastercard Decision Intelligence (comunicado 2024).
- Puntuación: tracción 8 · gancho 9 · interés 9 · visual 7 · fuentes 6 = **39**

## C · MEDICINA Y SALUD — «¿Cómo mide el oxímetro tu oxígeno sin pincharte?»
- Tendencia: medicina 0,20 M de mediana, pero con el máximo de 20,1 M («Your AI Surgeon Agrees With Everything You Say»).
- Gancho: una pinza en el dedo, una luz roja… y sabe cuánto oxígeno llevas en la sangre. ¿Cómo?
- Escenas: sangre con y sin oxígeno absorbe distinto la luz roja e infrarroja · el pulso separa la sangre de las
  arterias · la razón entre las dos luces → % · límites: en piel oscura puede sobreestimar (Sjoding et al., NEJM
  2020) · la FDA propuso nuevas pruebas (borrador de guía, enero 2025).
- Fuentes: Sjoding et al., «Racial Bias in Pulse Oximetry Measurement», NEJM 383 (2020); FDA, borrador de guía sobre
  oxímetros de pulso (ene 2025).
- Puntuación: tracción 6 · gancho 8 · interés 8 · visual 9 · fuentes 9 = **40**

**Elección:** A (48): la categoría con más vistas, un gancho visual que cualquiera entiende (una calle vacía en rojo),
una historia real y comprobable (los 99 celulares de Berlín) y un mecanismo fácil de dibujar (puntos rápidos y
lentos). La cifra del 97 % se atribuye a Google en la narración. C queda como reserva.
