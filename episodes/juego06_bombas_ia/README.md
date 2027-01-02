# juego06 · Bombas escondidas: ¿cuál es segura?

Sexta muestra del formato 8 bits interactivo (2-ene-2027). **No publicada: espera aprobación del usuario.**

Un tablero con cuatro casillas tapadas, A, B, C y D: tres tienen bomba y una no. Cada número dice cuántas bombas toca. El espectador elige antes del cero, la IA abre la suya y se destapa todo. Son tres rondas (B, C y A). La IA acierta dos y explota en la tercera, así que se le puede ganar.

## Honestidad
- La IA es real (`entrena.py`, `resultados.json`): una red neuronal (250 → 256 → 128 → 25) en NumPy, con pesos al azar al partir. Ve lo mismo que el espectador. Practicó con tableros al azar, comparando su respuesta con las bombas reales; nadie le da la regla de los números.
- Aciertos en 5.000 retos nuevos de cuatro alternativas, según tableros practicados: 0 → 24,8 % (azar), 1.000 → 28,2 %, 10.000 → 60,4 %, 100.000 → 88,7 %, 1.000.000 → 96,8 %. En pantalla van redondeados.
- Las rondas (semillas 500, 3508 y 357) se eligieron a propósito: de fácil a difícil y con la tercera entre las que la IA falla. No es su rendimiento habitual: en retos al azar falla cerca del 3 %.
- El error de la tercera ronda es suyo, sin arreglos: le dio 84 % de riesgo a la B (bomba) y 89 % a la A (segura).
- Comprobado aparte probando todas las combinaciones: cada tablero tiene una sola solución, y se puede deducir sin adivinar.
- Las casillas grises también están tapadas y tienen bomba, pero no son alternativas.
- Las alternativas van con letras y no con números, para no confundirlas con las pistas.

## Texto para publicar
💣 4 casillas, 3 bombas. ¿Cuál abres?

Son 3 rondas. Elige ANTES de que llegue a cero 👇 y comenta cuántas acertaste: 0, 1, 2 o 3.

La pista: cada número dice cuántas bombas toca, también en diagonal.

La IA es de verdad: partió adivinando al azar y practicó con un millón de tableros. Y aun así, en una explota.

¿Le ganaste? Mándaselo a alguien que no aguante la presión.

#stheqia #8bits #juegos #inteligenciaartificial #retro #reto #logica #ia

Tipografía: Press Start 2P (OFL). Música y gráficos propios.
