"""Guion — «¿Por qué tus paneles se apagan en un corte de luz?» (protección anti-isla; metadato, no se muestra)

Fuentes:
- IEEE Std 1547-2018 (interconexión de recursos distribuidos con la red), cláusula 8.1 «Unintentional islanding»:
  el equipo debe detectar la isla y dejar de energizar la red en un máximo de 2 s. Resumen oficial: NREL,
  «IEEE 1547-2018 Unintentional Islanding Requirements» (NREL/TP, 2022, nrel.gov/docs/fy22osti/77782.pdf).
- IEC 62116 (procedimiento de ensayo de prevención de isla para inversores conectados a la red): mismo límite
  de 2 s; es la norma que suelen pedir en Latinoamérica (en Chile, la norma técnica de netbilling exige protección
  anti-isla en el inversor).
- NEC (EE. UU.) artículo 690/705: los inversores interactivos deben desconectarse al perder la tensión de la red y
  seguir desconectados hasta que vuelva.
- Bloomberg, «Californians Learning That Solar Panels Don't Work in Blackouts» (10-oct-2019) y CapRadio (2019):
  la mayoría de los techos solares se apagan en los cortes por seguridad; para tener luz hace falta batería.
Simplificaciones: «va y vuelve 50 veces por segundo» = 50 Hz (Chile y gran parte del mundo; 60 Hz en EE. UU.,
México y otros); «el ritmo se desordena» resume la deriva de frecuencia y tensión que detectan los métodos pasivos
y activos; el interruptor que separa la casa es el «dispositivo de transferencia» o de interconexión de microred.
"""
from reelforge.timeline import Beat, Ph
from reelforge import marca as M

EPISODE = {"num": 12, "slug": "tec12_paneles_apagon", "title": "¿Por qué tus paneles se apagan en un corte de luz?",
           "tag": "", "fecha": "2 DIC 2026"}
VOICE, RATE, PITCH = M.VOICE, M.RATE, M.PITCH
Q = M.Q; WOW = M.WOW; SLOW = M.SLOW

BEATS = [
    Beat("hook", [
        Ph("Se corta la luz en tu barrio.", pause=0.3),
        Ph("Hay *sol*, tienes *paneles*...", pause=0.15),
        Ph("y tu casa queda *a oscuras*.", pause=0.45),
        Ph("¿Por qué se apagan justo cuando más los *necesitas*?", pause=0.55, pitch=Q),
    ]),
    Beat("falla", [
        Ph("No es una falla.", pause=0.25),
        Ph("Lo hacen *a propósito*.", pause=0.5, pitch=WOW),
    ]),
    Beat("cable", [
        Ph("Tus paneles comparten el *cable* con tus vecinos.", pause=0.25),
        Ph("Y en un corte, alguien sale a *repararlo*.", pause=0.4),
    ]),
    Beat("peligro", [
        Ph("Si siguieran enviando energía,", pause=0.15),
        Ph("ese cable tendría *corriente*...", pause=0.45),
        Ph("y podría *electrocutar* al técnico.", pause=0.6, pitch=WOW),
    ]),
    Beat("inversor", [
        Ph("Por eso, el *inversor*, la caja que conecta tus paneles,", pause=0.15),
        Ph("copia el ritmo de la red:", pause=0.2),
        Ph("la corriente va y vuelve *50 veces* por segundo.", pause=0.45, rate=SLOW),
    ]),
    Beat("detecta", [
        Ph("Si la red desaparece, ese ritmo se *desordena*...", pause=0.4),
        Ph("el inversor lo nota, y se *apaga*.", pause=0.6, pitch=WOW),
    ]),
    Beat("dato", [
        Ph("Las normas le dan, como máximo, *dos segundos*.", pause=0.5, rate=SLOW),
    ]),
    Beat("nombre", [
        Ph("Se llama protección *anti-isla*:", pause=0.25),
        Ph("tu casa no puede quedar como una *isla* encendida en pleno apagón.", pause=0.55),
    ]),
    Beat("solucion", [
        Ph("¿Y si quieres luz igual?", pause=0.3, pitch=Q),
        Ph("Hace falta una *batería* y un interruptor que *separe* tu casa de la red.", pause=0.35),
        Ph("Así tu casa es una isla... sin poner a nadie en peligro.", pause=0.6),
    ]),
    Beat("cierre", [
        Ph("¿Por qué se apagan tus paneles?", pause=0.15, pitch=Q),
        Ph("Para que el cable que alguien repara siga *apagado*.", pause=0.5),
    ]),
]
