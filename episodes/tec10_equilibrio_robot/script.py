"""Guion — «¿Por qué un robot de dos piernas no se cae?» (equilibrio de un humanoide; metadato, no se muestra)

Fuentes:
- M. Hirose y T. Takenaka (Honda R&D), «Development of the Humanoid Robot ASIMO», Honda R&D Technical Review
  vol. 13 n.º 1 (abr-2001): https://global.honda/en/technical-review/PDF/013-1/013-1_1e.pdf
  · sensores: «Gyroscope & acceleration sensor» y «6-Axis foot area sensor»; usa el sensor de fuerza de 6 ejes de
    cada tobillo para detectar el centro de la fuerza de reacción del suelo.
  · «the central point of the actual ground reaction force cannot go beyond the area where the soles of the feet are
    touching the ground»; si se inclina demasiado, se cae.
  · tres controles: control de la reacción del suelo (ajusta la postura del pie, «a kind of active suspension»);
    control del ZMP deseado (cuando se inclina mucho, acelera el torso para devolverlo al equilibrio); control de la
    posición de aterrizaje del pie (corrige el largo del paso).
- TU Delft OCW, «5.4.2 The ASIMO robot» (Project MARCH): giroscopio montado en el cuerpo; el robot mueve el torso en
  sentido contrario a la caída inminente; ajusta el largo del paso.
- Punto de momento cero (ZMP): M. Vukobratović y D. Juričić, «Contribution to the Synthesis of Biped Gait» (1968);
  M. Vukobratović y B. Borovac, «Zero-Moment Point — Thirty Five Years of its Life», Int. J. Humanoid Robotics (2004).
- Contexto de actualidad (solo en el texto de la publicación): Reuters, 28/29-nov-2026, Samsung prepara su primer
  humanoide para la CES de enero (fuentes anónimas; Samsung no comentó).
Simplificaciones: el «punto donde el peso empuja el suelo» se dibuja como la proyección del centro de masa (caso casi
quieto); los robots actuales combinan estas ideas con otras técnicas. La comparación con el oído interno es una
analogía.
"""
from reelforge.timeline import Beat, Ph
from reelforge import marca as M

EPISODE = {"num": 10, "slug": "tec10_equilibrio_robot", "title": "¿Por qué un robot de dos piernas no se cae?",
           "tag": "", "fecha": "29 NOV 2026"}
VOICE, RATE, PITCH = M.VOICE, M.RATE, M.PITCH
Q = M.Q; WOW = M.WOW; SLOW = M.SLOW

BEATS = [
    Beat("hook", [
        Ph("Le das un *empujón* a un robot de dos piernas...", pause=0.15),
        Ph("y no se *cae*.", pause=0.25, pitch=WOW),
        Ph("¿Cómo lo *hace*?", pause=0.45, pitch=Q),
    ]),
    Beat("problema", [
        Ph("Pararse en dos pies es *difícil*:", pause=0.15),
        Ph("casi todo el *peso* va arriba,", pause=0.12),
        Ph("y se apoya en una superficie muy *chica*.", pause=0.35),
    ]),
    Beat("regla", [
        Ph("La regla es simple:", pause=0.2),
        Ph("el *punto* donde el peso empuja el suelo", pause=0.1),
        Ph("tiene que quedar *dentro* de sus pies.", pause=0.3),
        Ph("Si se sale... se *cae*.", pause=0.5, pitch=WOW),
    ]),
    Beat("sentir", [
        Ph("Para saber si se está inclinando,", pause=0.1),
        Ph("lleva en el cuerpo un *giroscopio* y un acelerómetro,", pause=0.12),
        Ph("como tu oído interno.", pause=0.2),
        Ph("Y en los tobillos, sensores que miden la *fuerza* del suelo.", pause=0.4),
    ]),
    Beat("tobillo", [
        Ph("Con eso, corrige.", pause=0.2),
        Ph("Primero, los *tobillos*:", pause=0.1),
        Ph("inclinan el pie y devuelven ese punto al centro.", pause=0.35),
    ]),
    Beat("torso", [
        Ph("Si se inclina más, mueve el *torso* hacia el otro lado.", pause=0.35),
    ]),
    Beat("paso", [
        Ph("Y si no alcanza...", pause=0.45),
        Ph("*da un paso*, justo donde iba a caer.", pause=0.6, pitch=WOW),
    ]),
    Beat("nombre", [
        Ph("Así lo hacía *ASIMO*, el robot de Honda.", pause=0.15),
        Ph("Ese punto se llama *punto de momento cero*,", pause=0.12, rate=SLOW),
        Ph("una idea de *1968*.", pause=0.45, rate=SLOW),
    ]),
    Beat("cierre", [
        Ph("¿Cómo no se cae?", pause=0.15, pitch=Q),
        Ph("Siente, *corrige*...", pause=0.15),
        Ph("y si hace falta, *da un paso*.", pause=0.6),
    ]),
]
