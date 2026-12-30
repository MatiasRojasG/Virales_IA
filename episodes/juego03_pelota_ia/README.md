# juego03 · La pelota escondida: ¿dónde sale?

Tercera muestra del formato 8 bits interactivo (30-dic-2026). **No publicada: espera aprobación del usuario.**

Una pelota entra a una cortina, rebota escondida y sale por una de cinco puertas. El espectador elige antes del cero, la IA da su respuesta y se abre la cortina. Son tres rondas, con 1, 2 y 3 rebotes escondidos (salen 4, 1 y 3). La IA acierta las tres; el espectador comenta cuántas acertó.

## Honestidad
- La IA es real (`entrena.py`, `resultados.json`): una red neuronal pequeña (2 → 64 → 64 → 5) en NumPy. Recibe por dónde entra la pelota y con qué inclinación, y aprende viendo por dónde sale. Nadie le da la regla del rebote.
- Acierto en 20.000 tiros nuevos, según tiros vistos: 0 → 19,5 % (azar), 100 → 21,4 %, 1.000 → 23,1 %, 10.000 → 36,2 %, 50.000 → 86,6 %, 200.000 → 95,6 %. En pantalla van redondeados.
- Los tres tiros se eligieron a propósito: salen por el centro de una puerta, para que no haya dudas, y por puertas distintas. Con tiros así la IA no falló ninguno de los 1.425 probados; sus fallas ocurren cuando la pelota sale cerca del borde entre dos puertas.
- En la tercera ronda la red estaba menos segura (66 % para la puerta 3).
- La cancha es ideal: rebote perfecto, sin roce ni gravedad. La pelota va más lenta cuando se abre la cortina, para poder seguirla.

## Texto para publicar
🔴 La pelota rebota detrás de la cortina. ¿Por qué puerta sale?

Son 3 rondas y cada una es más difícil. Elige ANTES de que llegue a cero 👇 y comenta cuántas acertaste: 0, 1, 2 o 3.

La IA es de verdad: partió adivinando al azar y aprendió mirando 200.000 tiros. Nadie le explicó cómo rebota una pelota.

¿Le empataste? Mándaselo a alguien que diga que tiene buen ojo.

#stheqia #8bits #juegos #inteligenciaartificial #retro #reto #adivina #ia

Tipografía: Press Start 2P (OFL). Música y gráficos propios.
