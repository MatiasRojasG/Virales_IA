# juego05 · Píxel a píxel: ¿qué dibujo es?

Quinta muestra del formato 8 bits interactivo (1-ene-2027). **No publicada: espera aprobación del usuario.**

Un dibujo se destapa píxel a píxel y el espectador elige entre cuatro alternativas antes de que la IA avise que ya lo sabe. Son tres rondas: pez (3), globo (2) y búho (4). El espectador comenta cuántas veces le ganó.

## Honestidad
- La IA es real (`entrena.py`, `resultados.json`): una red neuronal (256 → 128 → 64 → 12) en NumPy, con pesos al azar al partir. Ve los mismos píxeles que el espectador y elige entre las mismas cuatro alternativas.
- Practicó con los mismos 12 dibujos del juego, corridos hasta 2 casillas, con 3 % de píxeles cambiados y una parte tapada. No reconoce dibujos que nunca vio. Tiene ventaja sobre el espectador, que los ve por primera vez.
- La IA avisa cuando lleva 3 píxeles seguidos con 95 % o más de seguridad en el mismo dibujo. Lo hizo con 39, 33 y 37 de los 256 píxeles. En pantalla no se dice cuál eligió hasta el final; en las tres acertó.
- En 1.000 rondas nuevas por grupo acierta cerca del 99 % de las veces que avisa. La mediana del aviso es de 48, 37 y 41 píxeles.
- Aciertos viendo 1 de cada 10 píxeles, entre 4 alternativas y en 20.000 casos: sin práctica 25,6 % (azar), 1.000 dibujos → 29,7 %, 10.000 → 50,4 %, 100.000 → 65,0 %, 1.000.000 → 75,6 %. En pantalla van redondeados.
- Las rondas (semillas 12, 9 y 0) se eligieron a propósito: avisos algo antes de la mediana y respuestas distintas.
- La velocidad a la que se destapan los píxeles la fija el video, y de ella depende cuánto tiempo tiene el espectador: la IA avisa unos 2 s después de que empiezan a aparecer.

## Texto para publicar
🟩 Un dibujo aparece píxel a píxel. ¿Lo reconoces antes que la IA?

Son 3 rondas. Elige 1, 2, 3 o 4 ANTES de que ella avise 👇 y comenta cuántas veces le ganaste: 0, 1, 2 o 3.

La IA es de verdad: partió sin saber nada y practicó con un millón de dibujos a medio tapar.

¿Le ganaste alguna? Mándaselo a alguien que diga que tiene ojo de águila.

#stheqia #8bits #pixelart #juegos #inteligenciaartificial #retro #reto #ia

Tipografía: Press Start 2P (OFL). Música, dibujos y gráficos propios.
