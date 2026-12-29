# juego02 · Gato contra la IA: ¿dónde juegas?

Segunda muestra del formato 8 bits interactivo (29-dic-2026). **No publicada: espera aprobación del usuario.**

La partida ya empezó y le toca al espectador (la O). Hay seis casillas libres y solo una lo salva. Elige, y luego se ven las seis partidas a la vez contra la IA. Se salva la 1 (empate). El centro, la jugada instintiva, pierde: la IA tapa la diagonal y, con esa misma ficha, amenaza dos líneas a la vez.

## Honestidad
- La IA es real (`entrena.py`, `resultados.json`): una tabla de valores que parte en cero y aprende jugando 50.000 partidas solo contra sí misma. Conoce las reglas; nadie le enseña estrategia.
- Comprobación exhaustiva, con todas las jugadas posibles del rival, partiendo y respondiendo. Partidas distintas que pierde según práctica: 0 → 487, 100 → 465, 1.000 → 282, 5.000 → 40, 20.000 → 9, 50.000 → 0.
- Las respuestas de la X son las de la IA entrenada, sin arreglos. Después de la elección, la O se defiende lo mejor posible (juego perfecto).
- Que solo la 1 se salva se comprobó aparte con búsqueda completa: con cualquiera de las otras cinco, la X puede ganar siempre.
- La posición y la semilla de entrenamiento se eligieron a propósito: la posición, porque el centro engaña; el entrenamiento, para que la IA terminara sin derrotas.

## Texto para publicar
❌⭕ Te toca. Hay 6 casillas y solo UNA te salva. ¿Cuál juegas?

Comenta tu número ANTES de que llegue a cero 👇 No vale cambiarlo.

La X es una IA de verdad: aprendió sola, jugando 50.000 partidas contra sí misma.

¿Caíste en el centro? Mándaselo a alguien que diga que nunca pierde al gato.

#stheqia #8bits #gato #juegos #inteligenciaartificial #retro #reto #ia

Tipografía: Press Start 2P (OFL). Música y gráficos propios.
