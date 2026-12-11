"""Guion — «¿Quién pegó ese QR?» (metadato, no se muestra)

Fuentes:
- FBI, Internet Crime Complaint Center, PSA I-011822-PSA «Cybercriminals Tampering with QR Codes to Steal Victim
  Funds» (18 ene 2022): los delincuentes reemplazan códigos legítimos (digitales y físicos) por códigos maliciosos que
  llevan a sitios falsos que piden datos de acceso y financieros.
- Ciudad de Austin (Texas), aviso de ene 2022; Fox 7 Austin, KVUE y Austin Monitor (ene 2022): stickers con QR
  fraudulentos en 29 parquímetros públicos (de unos 900 revisados), sobre todo en el centro; antes había pasado en
  San Antonio. La ciudad pidió pagar solo con la app oficial, monedas o tarjeta en el parquímetro.
- FTC, Consumer Alert «Scammers hide harmful links in QR codes to steal your information» (A. Puig, 6 dic 2023):
  códigos pegados sobre los de parquímetros; revisar la dirección antes de abrir; preferir la app oficial o escribir
  la dirección.
- Funcionamiento del QR: Denso Wave (inventor, 1994) e ISO/IEC 18004: tres patrones de posición en las esquinas y
  datos codificados en módulos; normalmente el contenido es texto, muchas veces una URL.
- Experimento propio (experiment.py): los dos códigos que se dibujan son QR reales y válidos (uno dice «stheq.ia» y
  el falso, un aviso inofensivo). La «multa» del inicio es una situación imaginada («Imagina»).
Tendencia: ciberseguridad — «I bought every product from AI scam ads» (18,2 M, YouTube, 30 días). Solo se toma el
tema (estafas), nunca el video.
"""
from reelforge.timeline import Beat, Ph
from reelforge import marca as M

EPISODE = {"num": 21, "slug": "tec21_qr_falso", "title": "¿Quién pegó ese QR?",
           "tag": "", "fecha": "11 DIC 2026"}
VOICE, RATE, PITCH = M.VOICE, M.RATE, M.PITCH
Q = M.Q; WOW = M.WOW; SLOW = M.SLOW

BEATS = [
    Beat("hook", [
        Ph("Imagina: escaneas el QR del *parquímetro*, pagas...", pause=0.25),
        Ph("y aun así te llega la *multa*.", pause=0.4),
        Ph("¿Qué pasó?", pause=0.42, pitch=Q),
    ]),
    Beat("sticker", [
        Ph("Alguien pegó un *sticker* encima del código original.", pause=0.3),
        Ph("Y tu celular ni lo notó.", pause=0.3),
        Ph("¿Por qué?", pause=0.45, pitch=Q),
    ]),
    Beat("lectura", [
        Ph("Un QR es solo un *texto* escrito en cuadritos: casi siempre, una dirección web.", pause=0.35),
        Ph("Las tres *esquinas* le dicen a la cámara dónde mirar; el resto se lee como una *palabra*.", pause=0.4),
    ]),
    Beat("trampa", [
        Ph("Tu celular lee lo que tiene *delante*; no sabe quién lo puso.", pause=0.35),
        Ph("El sticker es un código *perfecto*...", pause=0.3),
        Ph("con otra *dirección*.", pause=0.6, pitch=WOW),
    ]),
    Beat("pagina", [
        Ph("Te lleva a una página que *copia* a la verdadera...", pause=0.2),
        Ph("y te pide los datos de tu *tarjeta*.", pause=0.45),
    ]),
    Beat("real", [
        Ph("Y pasó de verdad: en 2022, en *Texas*,", pause=0.2, rate=SLOW),
        Ph("la ciudad de Austin encontró stickers falsos en *veintinueve* parquímetros.", pause=0.35, rate=SLOW),
        Ph("El *FBI* también advirtió sobre esta trampa.", pause=0.45),
    ]),
    Beat("defensa", [
        Ph("¿Cómo te cuidas?", pause=0.35, pitch=Q),
        Ph("Antes de abrir, tu celular te muestra la *dirección*.", pause=0.25),
        Ph("Léela.", pause=0.3),
        Ph("Si es rara, o el código está pegado encima, usa la *app* oficial.", pause=0.4),
    ]),
    Beat("cierre", [
        Ph("¿Entonces qué pasó con tu pago?", pause=0.3, pitch=Q),
        Ph("El QR no mintió: leyó lo que tenía delante.", pause=0.3),
        Ph("La pregunta es quién lo *pegó*.", pause=0.5, pitch=WOW),
    ]),
]
