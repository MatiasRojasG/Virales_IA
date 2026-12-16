# Propuestas · 16 dic 2026 (miércoles)

Tendencias (`tools/tendencias_decalogo.py --dias 30`, mediana top-10 de Shorts): autos y movilidad 2,81 M · robótica 2,36 M · día a día 1,32 M · energía 0,71 M · ciberseguridad 0,42 M · IA aplicada 0,29 M · medicina y salud 0,26 M · espacio 0,22 M.
Búsqueda amplia (`tools/tendencias.py --amplio`): dominan los videos de humor con ChatGPT («chatgpt gone wrong series» 22,4 M, «Me treating ChatGPT like my employee» 19,2 M, «Cómo hacer enojar a ChatGPT en 7.36 segundos» 8,5 M).
Ayer (tec25): medicina y salud → hoy no se repite esa categoría. Carrusel: el último fue el 15-dic → hoy no corresponde (día por medio; el próximo, el 17-dic).

## A · AUTOS Y MOVILIDAD — «¿Cómo sabe el sensor de retroceso a cuántos centímetros está la pared?» (ultrasonido y eco) ✅ ELEGIDA (tec26_sensor_retroceso)
- **Tendencia:** autos y movilidad lidera con 2,81 M de mediana («Toyota Built a Self-Driving Car for 5-Year-Olds» 22,1 M; «Dubai's FIRST autonomous taxi» 6,6 M). Propuesta ayer (40 pts) sin producirse.
- **Gancho (cuadro 0):** un auto retrocede hacia una pared y el pitido se acelera. Sin ojos atrás, ¿cómo sabe cuánto falta?
- **Escenas:** los circulitos del parachoques son sensores → cada uno lanza un sonido tan agudo que no lo oímos (más de 40 000 vibraciones por segundo; el oído llega a unas 20 000) → choca con la pared y vuelve: eco → cronometra el eco: el sonido viaja a ≈ 343 m/s; si tarda ≈ 6 milésimas, recorrió 2 m, ida y vuelta → la pared está a 1 m → repite muchas veces por segundo: más cerca, pitido más rápido; continuo a ≈ 30 cm → no ve un poste delgado ni la nieve: hay que mirar igual → de vuelta al auto (loop).
- **Fuentes:** Bosch, ficha de sensores ultrasónicos de 6.ª generación (43–60 kHz, 15 cm a 5,5 m); Texas Instruments, notas de aplicación de ultrasonido (tiempo de vuelo, 343 m/s a 20 °C); manuales de Kia (bandas 120/60/30 cm y limitaciones) y Mazda (≈ 35 cm continuo).
- **Puntaje:** tracción 9 · gancho 8 · interés general 9 · potencial visual 10 · fuentes 8 = **44**

## B · IA APLICADA — «¿Por qué ChatGPT no sabe cuántas "r" tiene "strawberry"?» (tokens)
- **Tendencia:** humor con ChatGPT: 22,4 M, 19,2 M, 13,1 M; «Cómo hacer enojar a ChatGPT» 8,5 M.
- **Gancho:** le preguntas algo que un niño de 7 años responde… y falla.
- **Escenas:** la IA no lee letras sino trozos (tokens) → «strawberry» llega como 2–3 piezas → no ve las letras sueltas → por eso cuenta mal → cuando razona paso a paso o usa código, acierta.
- **Fuentes:** OpenAI, «What are tokens and how to count them» y su tokenizador; artículos sobre conteo de caracteres en LLM.
- **Puntaje:** tracción 9 · gancho 8 · interés 8 · visual 8 · fuentes 7 = **40**

## C · ENERGÍA — «¿Cómo graba toda la noche una cámara solar sin cables?»
- **Tendencia:** «Câmera Solar EKAZA» 2,65 M; «Câmera Wifi Solar» 2,60 M.
- **Gancho:** una cámara en un poste, sin cables, grabando de noche.
- **Escenas:** panel de día → batería → de noche duerme → sensor de calor la despierta → graba segundos → balance del día.
- **Fuentes:** fichas técnicas de fabricantes; principio PIR.
- **Puntaje:** tracción 8 · gancho 7 · interés 8 · visual 8 · fuentes 6 = **37**

**Elección automática:** A (44 puntos). Es la categoría con más vistas del mes, casi todos han oído ese pitido sin saber qué hay detrás, el mecanismo (grito → eco → cronómetro → distancia) se dibuja paso a paso y cada cifra viene de un fabricante (Bosch) o de un manual oficial (Kia, Mazda). Incluye una limitación real (objetos delgados, nieve) sin alarmismo.
