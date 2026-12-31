# juego04 · Cuatro serpientes: ¿cuál es la IA?

Cuarta muestra del formato 8 bits interactivo (31-dic-2026). **No publicada: espera aprobación del usuario.**

Cuatro serpientes juegan a la vez, cada una en su cancha. Una aprendió sola; las otras tres siguen una regla fija. El espectador elige antes del cero, el juego se acelera y al final se revela cuál era. La IA es la 2 (42 comidas, sigue viva). La 1, que va directo a la comida, iba ganando a ratos pero se encierra (35). La 3 recorre la cancha en zigzag: nunca choca, pero es lenta (8). La 4 dobla al azar (6).

## Honestidad
- La IA es real (`entrena.py`, `resultados.json`): Q-learning con una tabla que parte en cero y 20.000 partidas de práctica. Gana 1 punto al comer y pierde 1 al chocar.
- Qué ve la IA: si cada salida (izquierda, frente, derecha) está tapada, lleva a un encierro o está abierta, y hacia qué lado queda la comida. El cálculo del encierro se lo da el programa; qué hacer con ese dato lo aprende sola. Las otras no reciben ese dato, así que no es una comparación en igualdad de condiciones.
- Comidas por partida en 300 partidas nuevas, según práctica: 0 → 0,2; 100 → 18,5; 500 → 23,3; 2.000 → 25,1; 20.000 → 34,6. En pantalla van redondeadas.
- La partida se eligió por entretenida (semilla 232): la 1 llega más lejos que de costumbre. Promedio en 300 partidas de hasta 400 pasos: IA 33,8; directo 17,7; zigzag 8,2; azar 2,8. En otro grupo de 300, la IA comió más que las otras tres en el 95 %.
- La IA también choca: solo el 32 % de las veces llega viva a los 400 pasos.
- Primeros 6,6 s a 8 pasos por segundo; después sube a 32.

## Texto para publicar
🐍 4 serpientes, pero solo UNA es una IA. ¿Cuál: 1, 2, 3 o 4?

Comenta tu número ANTES de que llegue a cero 👇 No vale cambiarlo.

La IA es de verdad: partió sin saber nada y aprendió jugando 20.000 partidas. Las otras tres siguen una regla fija.

¿La pillaste? Mándaselo a alguien que se crea experto en la serpiente.

#stheqia #8bits #serpiente #juegos #inteligenciaartificial #retro #adivina #ia

Tipografía: Press Start 2P (OFL). Música y gráficos propios.
