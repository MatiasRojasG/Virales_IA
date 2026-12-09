"""Guion — «¿Cómo reconoce Shazam una canción en un bar lleno de ruido?» (metadato, no se muestra)

Fuentes:
- Avery Li-Chun Wang (Shazam Entertainment), «An Industrial-Strength Audio Search Algorithm», ISMIR 2003: el audio se
  convierte en espectrograma; se guardan solo los picos más intensos («constellation map»), que resisten el ruido;
  los picos se combinan en pares (ancla + punto de una zona objetivo) y cada par da un código (frecuencia 1,
  frecuencia 2, Δt); una coincidencia real aparece como muchos códigos con el mismo desfase de tiempo. El resumen dice
  que identifica un fragmento corto grabado con el micrófono de un celular, con voces y ruido encima, en una base de
  más de un millón de canciones.
- Experimento propio (experiment.py, NumPy): 300 canciones sintéticas de 30 s; 60 consultas de 5 s con «ruido de
  bar» simulado 4 veces más potente que la música (SNR −6 dB). Aciertos: 60/60. Mediana de códigos de la consulta que
  coinciden con el desfase correcto: 7,3 %.
Tendencia: día a día (mediana top 10: 0,81 M, YouTube, 30 días). Solo se toma el tema.
Simplificaciones: el bar, el celular y los «códigos» son dibujos; el mapa y las estrellas salen del experimento propio.
"""
from reelforge.timeline import Beat, Ph
from reelforge import marca as M

EPISODE = {"num": 19, "slug": "tec19_shazam", "title": "¿Cómo reconoce Shazam una canción en un bar lleno de ruido?",
           "tag": "", "fecha": "9 DIC 2026"}
VOICE, RATE, PITCH = M.VOICE, M.RATE, M.PITCH
Q = M.Q; WOW = M.WOW; SLOW = M.SLOW

BEATS = [
    Beat("hook", [
        Ph("Un bar lleno de *ruido*...", pause=0.25),
        Ph("y tu celular reconoce la canción en segundos.", pause=0.3),
        Ph("¿Cómo lo hace?", pause=0.5, pitch=Q),
    ]),
    Beat("problema", [
        Ph("El micrófono graba la música mezclada con *voces* y vasos.", pause=0.3),
        Ph("Compararla onda por onda con *millones* de canciones... no funcionaría.", pause=0.45),
    ]),
    Beat("mapa", [
        Ph("Por eso, Shazam la convierte en un *mapa*:", pause=0.2),
        Ph("el tiempo hacia el lado, los tonos hacia arriba.", pause=0.35),
    ]),
    Beat("picos", [
        Ph("Y guarda solo los puntos más *intensos*.", pause=0.25),
        Ph("El ruido tapa muchos, pero los de la canción suelen *sobrevivir*.", pause=0.35),
        Ph("Quedan como *estrellas*:", pause=0.2),
        Ph("la *huella* de la canción.", pause=0.5, pitch=WOW),
    ]),
    Beat("pares", [
        Ph("Luego une las estrellas de a *pares*:", pause=0.2),
        Ph("dos tonos, y el tiempo entre ellos.", pause=0.25, rate=SLOW),
        Ph("Cada par es un *código*, fácil de buscar.", pause=0.4),
    ]),
    Beat("match", [
        Ph("Tu grabación arma sus propios códigos.", pause=0.2),
        Ph("¿Muchos se pierden?", pause=0.25, pitch=Q),
        Ph("Sí...", pause=0.25),
        Ph("pero los que calzan caen todos *alineados* en el tiempo.", pause=0.65, pitch=WOW),
    ]),
    Beat("dato", [
        Ph("Lo probamos con *300* canciones simuladas...", pause=0.15, rate=SLOW),
        Ph("y cuatro veces más *ruido* que música.", pause=0.3, rate=SLOW),
        Ph("Calzó solo cerca del *7 %* de los códigos...", pause=0.3, rate=SLOW),
        Ph("y acertó *60* de 60 veces.", pause=0.6, rate=SLOW, pitch=WOW),
    ]),
    Beat("cierre", [
        Ph("¿Cómo encuentra la canción en el ruido?", pause=0.25, pitch=Q),
        Ph("No la escucha entera...", pause=0.2),
        Ph("busca su *constelación*.", pause=0.6, pitch=WOW),
    ]),
]
