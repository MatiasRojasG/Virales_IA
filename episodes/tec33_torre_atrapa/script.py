"""Guion — «¿Cómo atrapa una torre a un cohete sin aplastarlo?» (metadato, no se muestra)

Fuentes (detalle en README.md):
- Spaceflight Now, Space.com, CNBC, Scientific American (22-dic-2026): vuelo 16 de Starship; propulsor atrapado el
  21-dic y nave el 22-dic; primera recuperación de ambas partes en una misma misión.
- Institution of Mechanical Engineers (imeche.org, 2024): 13 motores se encienden a ≈ 1 km de altura y a más de
  1000 km/h; luego diez se apagan y quedan los tres del centro.
- Wikipedia «SpaceX Super Heavy»: Block 3 mide 72,3 m (≈ 24 pisos de 3 m).
- SlashGear / ScienceABC / IFLScience: sin patas para ahorrar masa; el cohete cuelga de puntos de apoyo, los brazos no aprietan.
- Space.com, SpaceQ (nov-2026): vuelo 15, el propulsor no volvió a la torre y terminó en el golfo.
"""
from reelforge.timeline import Beat, Ph
from reelforge import marca as M

EPISODE = {"num": 33, "slug": "tec33_torre_atrapa",
           "title": "¿Cómo atrapa una torre a un cohete sin aplastarlo?", "tag": "", "fecha": "23 DIC 2026"}
VOICE, RATE, PITCH = M.VOICE, M.RATE, M.PITCH
Q = M.Q; WOW = M.WOW; SLOW = M.SLOW

BEATS = [
    Beat("hook", [
        Ph("Un cohete de más de *veinte* pisos… viene cayendo.", pause=0.3, rate=SLOW),
        Ph("¿Cómo lo atrapa una torre… sin *aplastarlo*?", pause=0.45, pitch=Q),
    ]),
    Beat("patas", [
        Ph("¿Y por qué no aterriza con patas?", pause=0.25, pitch=Q),
        Ph("Porque *pesan*, y habría que cargarlas en cada vuelo.", pause=0.3),
        Ph("SpaceX prefirió dejar esa parte… en *tierra*.", pause=0.45, pitch=WOW),
    ]),
    Beat("frenar", [
        Ph("Primero, hay que frenar.", pause=0.25),
        Ph("A un kilómetro del suelo, todavía cae a más de *mil* kilómetros por hora.", pause=0.3, rate=SLOW),
        Ph("Enciende *trece* motores… y para el final, deja solo *tres*.", pause=0.45, rate=SLOW),
    ]),
    Beat("guiar", [
        Ph("¿Y cómo apunta?", pause=0.2, pitch=Q),
        Ph("Arriba, unas *rejillas* giran contra el aire. Abajo, los motores se *inclinan*.", pause=0.45),
    ]),
    Beat("brazos", [
        Ph("Así llega, casi flotando, entre los dos brazos.", pause=0.4),
        Ph("Pero los brazos… no lo *aprietan*.", pause=0.35, pitch=WOW),
        Ph("Es un tubo de acero delgado: lo abollarían.", pause=0.35),
        Ph("Se cierran alrededor, el cohete baja un poco… y queda *colgado* de unos apoyos.", pause=0.6),
    ]),
    Beat("planb", [
        Ph("¿Y si algo falla?", pause=0.2, pitch=Q),
        Ph("Se desvía al *mar*… como pasó en noviembre.", pause=0.45),
    ]),
    Beat("hito", [
        Ph("Pero esta semana, la torre atrapó *las* *dos* *partes* del cohete en una misma misión.", pause=0.3),
        Ph("Por *primera* vez.", pause=0.6, pitch=WOW),
    ]),
    Beat("cierre", [
        Ph("¿Cómo se atrapa un cohete sin aplastarlo?", pause=0.3, pitch=Q),
        Ph("No se agarra… se deja *colgar*.", pause=0.45, pitch=WOW),
    ]),
]
