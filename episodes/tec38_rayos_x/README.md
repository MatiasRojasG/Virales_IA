# tec38 · ¿Cómo se fotografía un hueso sin abrir la mano?

Reel de stheq.ia (motion graphics dibujados por código, 1080×1920, 60 fps, H.264 + AAC 48 kHz, 59,7 s). Categoría: **medicina y salud**. Elección automática del 28-dic-2026 (`propuestas/2026-12-28/propuestas.md`, 44 puntos).

## Historia
Un marco recorre una mano y muestra sus huesos → en 1895 un físico alemán presentó unos rayos que no entendía y los llamó X → la luz de una linterna rebota y el hueso se pierde → los rayos X tienen miles de veces más energía y muchos cruzan → el calcio atrapa más → pasa casi la mitad por la carne y uno de cada veinte si hay hueso → el detector: oscuro donde llegan, blanco donde no → es una sombra → menos de tres horas de radiación natural → loop.

## Fuentes
- Wilhelm Röntgen entregó su comunicación el 28-dic-1895 a la Sociedad Físico-Médica de Würzburg: catálogo de la Universidad de Würzburg, Google Arts & Culture, APS News (https://www.aps.org/apsnews/2001/11/1895-roentgens-discovery-xrays).
- NIBIB (NIH): https://www.nibib.nih.gov/science-education/science-topics/x-rays (calcio, contraste y detector).
- RadiologyInfo (https://www.radiologyinfo.org/en/info/safety-xray) y ACR Dose Reference Card: radiografía de extremidad < 0,001 mSv, menos de 3 h de radiación natural.

Las páginas no se pudieron abrir desde el entorno (red restringida): se verificaron por los resúmenes del buscador.

## Experimento propio (`experiment.py`)
Ley de Beer-Lambert a 30 keV, con composición ICRU-44 y coeficientes de xraylib (carne 0,379 y hueso 1,331 cm²/g). Por 2 cm de carne pasa el 44,8 %; por 1 cm de carne + 1 cm de hueso compacto, el 5,2 %. La radiografía del video es una mano geométrica con esos coeficientes y ruido de conteo de fotones: no es de una persona.

## Simplificaciones
- Un tubo real emite muchas energías y el haz se abre; aquí es una sola energía y el haz es casi paralelo, sin dispersión.
- «Miles de veces más energía»: 30 keV frente a ≈ 2 eV de la luz visible.
- El hueso real es compacto por fuera y esponjoso por dentro; el cálculo usa hueso compacto.
- La equivalencia de tres horas usa la radiación natural promedio de EE. UU. (≈ 3 mSv al año) y vale para una radiografía de mano, no para otros exámenes.
- Ondas, átomos y rayos sin escala. Los rayos X no se ven: el rojo es diseño.
- Audio verificado con métricas, no de oído.

## Texto para publicar
¿Cómo le sacas una foto a un hueso sin abrir la mano? 🦴

El 28 de diciembre de 1895, Wilhelm Röntgen presentó unos rayos que no entendía. Por eso los llamó X. Atraviesan la carne, pero el calcio del hueso los atrapa. En nuestro cálculo, por 2 cm de carne pasa casi la mitad; si uno de esos centímetros es hueso, pasa 1 de cada 20. Lo que ves en la radiografía es la sombra que queda.

¿Qué hueso te han fotografiado a ti? 👇
Guárdalo para no olvidarlo.

Fuentes: NIBIB (NIH); RadiologyInfo (RSNA y ACR); Universidad de Würzburg; cálculo propio.
Animación original de stheq.ia.

#stheqia #rayosx #radiografia #ciencia #salud #tecnologia #comofunciona #datoscuriosos

## Publicación (Metricool, stheticIA)
- Commit del media: `3cb8556086b81b5ada42cd0d90fe1f8168c119d2`.
- Instagram Reel: 28-dic-2026 10:00 (America/Santiago), post 489832129.
- YouTube Short: 28-dic-2026 16:00 (America/Santiago), post 489832281.
- Aviso: Metricool rechaza las publicaciones por límite de la cuenta desde el 9-dic; si sigue igual, estas quedarán en ERROR.
