"""Guion — «¿Por qué ChatGPT hace jugadas ilegales en ajedrez?» (metadato, no se muestra)

Fuentes:
- Toshniwal, Wiseman, Livescu y Gimpel, «Chess as a Testbed for Language Model State Tracking», AAAI-22 (2022;
  preprint «Learning Chess Blindfolded», 2021): un modelo de lenguaje que solo lee la lista de jugadas debe seguir
  el tablero «a ciegas»; puede aprender a seguir las piezas con suficientes datos, darle información del tablero
  mejora el seguimiento y el rendimiento depende de atender a toda la historia de la partida.
- Kuo, Hsueh y Tsai, «Large Language Models on the Chessboard: A Study on ChatGPT's Formal Language Comprehension and
  Complex Reasoning Skills» (arXiv 2308.15118, 2023): evalúan la legalidad y la calidad de las jugadas de ChatGPT.
- «Hallucinations on the Board» (arXiv 2608.04240, 2026): los modelos de frontera evitan la mayoría de los errores
  estáticos, pero sus continuaciones se vuelven inconsistentes después de varias jugadas.
Tendencia: «ChatGPT Called My Checkmate Invalid» (10,4 M), «chat gpt knows better» (8,9 M) y similares (YouTube,
nov 2026). Solo se toma el tema.
Simplificaciones: las piezas se dibujan como discos con su inicial; «nadie le programó las reglas» se refiere a un
chatbot de uso general (sin motor de ajedrez conectado); los modelos más recientes se equivocan menos, por eso la
voz dice «muchas veces» y «suelen».
"""
from reelforge.timeline import Beat, Ph
from reelforge import marca as M

EPISODE = {"num": 16, "slug": "tec16_ajedrez_ciego", "title": "¿Por qué ChatGPT hace jugadas ilegales en ajedrez?",
           "tag": "", "fecha": "6 DIC 2026"}
VOICE, RATE, PITCH = M.VOICE, M.RATE, M.PITCH
Q = M.Q; WOW = M.WOW; SLOW = M.SLOW

BEATS = [
    Beat("hook", [
        Ph("Juegas ajedrez contra ChatGPT...", pause=0.2),
        Ph("y de repente mueve un *alfil* que ya no existe.", pause=0.35),
        Ph("¿Está haciendo trampa?", pause=0.45, pitch=Q),
    ]),
    Beat("reglas", [
        Ph("Las reglas son *clarísimas*, y cualquier programa de ajedrez las cumple.", pause=0.3),
        Ph("¿Por qué una IA tan avanzada no?", pause=0.45, pitch=Q),
    ]),
    Beat("texto", [
        Ph("Porque ChatGPT no ve el *tablero*.", pause=0.35, pitch=WOW),
        Ph("Solo recibe una *lista* de jugadas, en texto.", pause=0.4, rate=SLOW),
    ]),
    Beat("ciegas", [
        Ph("Tiene que *imaginar* el tablero, jugada por jugada, de memoria.", pause=0.3),
        Ph("Es como jugar *a ciegas*.", pause=0.6, pitch=WOW),
    ]),
    Beat("aprende", [
        Ph("Nadie le programó las reglas: aprendió adivinando qué palabra viene *después*.", pause=0.3),
        Ph("Las primeras jugadas se repiten en miles de partidas: ahí acierta.", pause=0.25),
        Ph("Pero cada jugada crea una posición *nueva*...", pause=0.25),
        Ph("y ya no hay de dónde copiar.", pause=0.45),
    ]),
    Beat("error", [
        Ph("Basta un descuido: olvidar que su alfil fue *capturado*.", pause=0.3),
        Ph("El error se arrastra, jugada tras jugada...", pause=0.3),
        Ph("hasta que mueve una pieza *fantasma*.", pause=0.6, pitch=WOW),
    ]),
    Beat("solucion", [
        Ph("Recordar cómo quedó todo tras cada cambio se llama *seguimiento del estado*.", pause=0.35),
        Ph("Por eso suele jugar mejor si le muestras el *tablero*...", pause=0.2),
        Ph("o si un programa revisa cada jugada.", pause=0.45),
    ]),
    Beat("cierre", [
        Ph("Entonces, ¿hace trampa?", pause=0.3, pitch=Q),
        Ph("No: juega *a ciegas*...", pause=0.2),
        Ph("y se le olvida dónde dejó sus *piezas*.", pause=0.6, pitch=WOW),
    ]),
]
