"""Guion — «¿Por qué un auto eléctrico sale tan rápido?» (metadato, no se muestra)

Fuentes:
- Edmunds, «Do Electric Cars Have Transmissions?»: los eléctricos llegan a su velocidad máxima con una sola marcha
  (reducción fija) porque el motor entrega su torque en un rango de vueltas muy amplio.
- Mazda USA, «How Does EV Instant Torque Work?»: el motor eléctrico entrega su torque máximo desde 0 rpm; el motor a
  combustión necesita subir de vueltas para llegar a su torque máximo.
- Volkswagen UK, «Electric motors explained»: el campo magnético que mueve el rotor aparece apenas pasa la corriente.
- Experimento propio (experiment.py, NumPy): dos autos de 1700 kg y 150 kW, uno eléctrico (una marcha) y uno a
  bencina (6 marchas, 0,35 s por cambio). 0–100 km/h: 6,2 s vs 7,6 s. Modelos simplificados, no autos reales.
Tendencia: autos y movilidad — «Toyota Built a Self-Driving Car for 5-Year-Olds» (20,3 M, YouTube, 30 días).
"""
from reelforge.timeline import Beat, Ph
from reelforge import marca as M

EPISODE = {"num": 22, "slug": "tec22_auto_electrico", "title": "¿Por qué un auto eléctrico sale tan rápido?",
           "tag": "", "fecha": "12 DIC 2026"}
VOICE, RATE, PITCH = M.VOICE, M.RATE, M.PITCH
Q = M.Q; WOW = M.WOW; SLOW = M.SLOW

BEATS = [
    Beat("hook", [
        Ph("Semáforo en verde.", pause=0.2),
        Ph("Un auto *eléctrico*, sin un ruido, sale primero.", pause=0.35),
        Ph("¿Cómo, si ni siquiera ruge?", pause=0.45, pitch=Q),
    ]),
    Beat("bencina", [
        Ph("Un motor a *bencina* empuja con explosiones.", pause=0.25),
        Ph("Detenido, casi no tiene *fuerza*: necesita tomar *vueltas*.", pause=0.35),
    ]),
    Beat("marchas", [
        Ph("Y cuando llega arriba, tiene que *cambiar* de marcha...", pause=0.2),
        Ph("un instante en que *nadie* empuja.", pause=0.45),
    ]),
    Beat("imanes", [
        Ph("El eléctrico empuja con *imanes*.", pause=0.25),
        Ph("Apenas pasa la corriente, aparece la fuerza...", pause=0.3),
        Ph("*toda*, desde cero.", pause=0.6, pitch=WOW),
    ]),
    Beat("curva", [
        Ph("Por eso le basta *una* sola marcha.", pause=0.3),
        Ph("No espera, no cambia: empuja *parejo*.", pause=0.45),
    ]),
    Beat("carrera", [
        Ph("Hicimos la prueba con dos autos de la *misma* potencia y el mismo peso.", pause=0.3, rate=SLOW),
        Ph("De cero a cien, el de bencina tardó *siete coma seis* segundos...", pause=0.35, rate=SLOW),
        Ph("el eléctrico, *seis coma dos*.", pause=0.6, rate=SLOW, pitch=WOW),
    ]),
    Beat("limite", [
        Ph("¿Y en la carretera?", pause=0.3, pitch=Q),
        Ph("A más velocidad, la ventaja se *achica*: ahí manda la potencia.", pause=0.45),
    ]),
    Beat("cierre", [
        Ph("¿Entonces por qué salió primero?", pause=0.3, pitch=Q),
        Ph("No era más fuerte.", pause=0.25),
        Ph("Empujó con *todo* desde el primer instante.", pause=0.6, pitch=WOW),
    ]),
]
