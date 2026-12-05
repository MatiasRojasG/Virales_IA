"""Guion — «¿Cómo sabe Google Maps que hay taco?» (metadato, no se muestra)

Fuentes:
- Simon Weckert, «Google Maps Hacks» (Berlín, febrero de 2020): caminó tirando un carrito con 99 teléfonos Android
  de segunda mano con la ubicación activada y Google Maps mostró en rojo calles casi vacías (CNN, The Guardian,
  Vice, Irish Times, Android Authority, 3–4 feb 2020). Google respondió que agradece los usos creativos de Maps.
- Google, «Google Maps 101: How AI helps predict traffic and determine routes» (blog oficial, 3 sep 2020):
  los datos de ubicación agregados de quienes usan Maps permiten conocer el tráfico; además analiza los patrones
  históricos de cada calle y los combina con las condiciones en vivo mediante aprendizaje automático (con DeepMind);
  sus predicciones han sido consistentemente precisas en más del 97 % de los viajes.
- DeepMind, «Traffic prediction with advanced Graph Neural Networks» (3 sep 2020) y Derrow-Pinion et al., CIKM 2021:
  redes neuronales de grafos que redujeron los errores de los tiempos estimados que quedaban (hasta ~50 % en algunas
  ciudades).
Simplificaciones: «blanco = despejado / rojo = taco» (en la app hay verde, naranjo y rojo; la marca usa blanco y
rojo); Maps también usa otros datos (reportes de usuarios, datos de autoridades locales, cierres); «un viernes a las
seis» es un ejemplo de patrón histórico; los datos son agregados (no se identifica a cada persona).
"""
from reelforge.timeline import Beat, Ph
from reelforge import marca as M

EPISODE = {"num": 15, "slug": "tec15_taco_maps", "title": "¿Cómo sabe Google Maps que hay taco?",
           "tag": "", "fecha": "5 DIC 2026"}
VOICE, RATE, PITCH = M.VOICE, M.RATE, M.PITCH
Q = M.Q; WOW = M.WOW; SLOW = M.SLOW

BEATS = [
    Beat("hook", [
        Ph("Esta calle está *vacía*...", pause=0.3),
        Ph("pero Google Maps la marca en *rojo*.", pause=0.3),
        Ph("¿Por qué?", pause=0.45, pitch=Q),
    ]),
    Beat("carrito", [
        Ph("En 2020, un artista en Berlín caminó tirando un carrito...", pause=0.2, rate=SLOW),
        Ph("con *99 celulares*.", pause=0.35, rate=SLOW),
        Ph("Y el mapa dibujó un *taco*.", pause=0.5, pitch=WOW),
    ]),
    Beat("pregunta", [
        Ph("La clave: Google *no ve* las calles en vivo.", pause=0.3),
        Ph("¿Cómo sabe, entonces, dónde hay taco?", pause=0.45, pitch=Q),
    ]),
    Beat("puntos", [
        Ph("Por los *celulares* que van dentro de los autos.", pause=0.25),
        Ph("Con la ubicación activada, comparten dónde están... y a qué *velocidad* avanzan.", pause=0.35),
        Ph("Puntos rápidos: calle *despejada*.", pause=0.2),
        Ph("Puntos lentos: *taco*.", pause=0.5),
    ]),
    Beat("revela", [
        Ph("Ahora mira el carrito:", pause=0.2),
        Ph("99 celulares, a paso de persona...", pause=0.25, rate=SLOW),
        Ph("para el mapa, son *99 autos* casi detenidos.", pause=0.7, pitch=WOW),
    ]),
    Beat("futuro", [
        Ph("Pero el taco de ahora no basta:", pause=0.2),
        Ph("tú quieres saber cómo estará *cuando llegues*.", pause=0.3),
        Ph("Por eso Maps recuerda cómo se mueve cada calle... por ejemplo, un viernes a las seis.", pause=0.25),
        Ph("Y una *IA* mezcla ese pasado con lo que pasa ahora.", pause=0.3),
        Ph("Según Google, acierta en más del *97%* de los viajes.", pause=0.55, rate=SLOW),
    ]),
    Beat("cierre", [
        Ph("Por eso esa calle vacía se veía roja:", pause=0.2),
        Ph("el mapa no ve autos...", pause=0.2),
        Ph("ve *celulares*.", pause=0.5, pitch=WOW),
    ]),
]
