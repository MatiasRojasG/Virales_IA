"""Guion — «¿Cómo sabe el sensor de retroceso a cuánto está la pared?» (metadato, no se muestra)

Fuentes:
- Bosch, ficha de los sensores ultrasónicos de 6.ª generación (Bosch Mobility Aftermarket, 2023): técnica de eco con
  frecuencia ultrasónica variable entre 43 y 60 kHz; alcance mínimo 15 cm y máximo 2,5 / 4,5 / 5,5 m según la variante.
- Texas Instruments, notas de aplicación de ultrasonido (SLAA907, SLAA911): el mismo transductor emite y escucha;
  tiempo de vuelo de ida y vuelta; distancia = velocidad del sonido × tiempo / 2; ≈ 343 m/s en aire a 20 °C; la
  temperatura cambia la velocidad del sonido y se compensa.
- Kia, manuales del propietario («Reverse Parking Distance Warning»): 120–60 cm pitido intermitente, 60–30 cm más
  frecuente, < 30 cm continuo; objetos delgados (cuerdas, cadenas, postes pequeños), materiales que absorben el sonido
  (nieve, ropa) o sensores cubiertos de nieve o hielo pueden no detectarse; es un apoyo y hay que mirar.
- Mazda, manual del MX-5: el pitido se acelera al acercarse; continuo a ≈ 35 cm (sensor trasero).
- Oído humano: hasta ≈ 20 000 Hz (referencia general de audiología).
Cálculo propio: 1 m de distancia = 2 m de ida y vuelta; 2 / 343 = 0,0058 s ≈ 6 milésimas.
Tendencia: autos y movilidad, mediana top-10 de Shorts 2,81 M en 30 días.
"""
from reelforge.timeline import Beat, Ph
from reelforge import marca as M

EPISODE = {"num": 26, "slug": "tec26_sensor_retroceso",
           "title": "¿Cómo sabe el sensor de retroceso a cuánto está la pared?", "tag": "", "fecha": "16 DIC 2026"}
VOICE, RATE, PITCH = M.VOICE, M.RATE, M.PITCH
Q = M.Q; WOW = M.WOW; SLOW = M.SLOW

BEATS = [
    Beat("hook", [
        Ph("Retrocedes… y el pitido se *acelera*.", pause=0.3),
        Ph("¿Cómo sabe el auto cuánto falta para la pared… si atrás no tiene ojos?", pause=0.45, pitch=Q),
    ]),
    Beat("sensores", [
        Ph("Mira el parachoques: esos circulitos son *sensores*.", pause=0.4),
    ]),
    Beat("grito", [
        Ph("Cada uno lanza un sonido… tan agudo que no lo oyes.", pause=0.25),
        Ph("Tu oído llega a unas *veinte* mil vibraciones por segundo; el sensor, a más de *cuarenta* mil.", pause=0.3, rate=SLOW),
        Ph("Es *ultrasonido*.", pause=0.4, pitch=WOW),
    ]),
    Beat("eco", [
        Ph("El sonido choca con la pared… y vuelve al sensor: un *eco*.", pause=0.4),
    ]),
    Beat("tiempo", [
        Ph("¿Y cómo saca los centímetros?", pause=0.3, pitch=Q),
        Ph("Con un *cronómetro*.", pause=0.4, pitch=WOW),
        Ph("El sonido viaja a unos *343|trescientos_cuarenta_y_tres* metros por segundo.", pause=0.3, rate=SLOW),
        Ph("Si el eco tarda unas seis milésimas, recorrió dos metros: uno de ida… y uno de vuelta.", pause=0.55, rate=SLOW),
        Ph("La pared está a *un* *metro*.", pause=0.6, pitch=WOW),
    ]),
    Beat("pitido", [
        Ph("Y mide así muchas veces por segundo: más cerca, el eco vuelve antes… y el pitido se acelera.", pause=0.25),
        Ph("En muchos autos, a unos *treinta* centímetros, es *continuo*.", pause=0.4, rate=SLOW),
    ]),
    Beat("limite", [
        Ph("Ojo: un poste delgado o la nieve pueden devolver muy poco eco.", pause=0.25),
        Ph("Por eso igual hay que *mirar*.", pause=0.5),
    ]),
    Beat("cierre", [
        Ph("¿Cómo sabe a cuánto está la pared?", pause=0.25, pitch=Q),
        Ph("Lanza un sonido, escucha el eco… y *cronometra* la vuelta.", pause=0.4, pitch=WOW),
    ]),
]
