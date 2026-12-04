"""Guion — «Robots con láser que les quitan los piojos a los salmones» (metadato, no se muestra)

Fuentes:
- Stingray Marine Solutions (Oslo): unidades submarinas con cámaras, iluminación y reconocimiento de imágenes que
  detectan piojos de mar en los salmones que pasan y disparan un pulso de láser (verde, 532 nm). El programa dispara
  solo si dos cuadros seguidos confirman el piojo. El piojo absorbe la luz y las escamas, brillantes, la reflejan.
  (Oficina Europea de Patentes, finalistas Premio Inventor Europeo 2019, Esben Beck; Laser Focus World; IEEE Spectrum.)
- Instituto Veterinario de Noruega, «Norwegian Fish Health Report 2024» (2025): en la encuesta a veterinarios e
  inspectores, las lesiones tras el despiojado son la principal causa de mortalidad de salmones en el mar.
- Instituto Veterinario de Noruega, programa de vigilancia de resistencia del piojo del salmón a los antiparasitarios.
- Worm, Bulla, Pettersen y Frenzl, *Aquaculture* 610 (2025) 742910: datos públicos de 845 centros noruegos en 2023;
  los centros con despiojado óptico tuvieron una probabilidad semanal de tratamiento ≈ 50 % menor. Autores ligados
  a Stingray (en colaboración con la Universidad de Bergen).
- Bui et al., «Salmon lice survive the straight shooter: A commercial scale sea cage trial of laser delousing»,
  *Preventive Veterinary Medicine* 181 (2020): en 54 días, sin diferencia en la densidad de piojos móviles entre
  jaulas con y sin láser (un solo centro, jaulas tipo «snorkel»; la empresa lo objeta).
- Caligus rogercresseyi: principal parásito de la salmonicultura chilena (Frontiers in Veterinary Science, 2020/2021).
Simplificaciones: «piojo de mar» = copépodo parásito (Lepeophtheirus salmonis en Noruega); «del tamaño de una uña
chica» ≈ 1 cm la hembra adulta; «lavarlos con agua tibia o a presión» = despiojado térmico y mecánico; la mitad de
tratamientos es una probabilidad semanal relativa; la luz del láser es verde, en el video se dibuja en rojo (acento).
"""
from reelforge.timeline import Beat, Ph
from reelforge import marca as M

EPISODE = {"num": 14, "slug": "tec14_laser_salmon", "title": "Robots con láser que les quitan los piojos a los salmones",
           "tag": "", "fecha": "4 DIC 2026"}
VOICE, RATE, PITCH = M.VOICE, M.RATE, M.PITCH
Q = M.Q; WOW = M.WOW; SLOW = M.SLOW

BEATS = [
    Beat("hook", [
        Ph("Bajo el mar, un robot le dispara un *láser* a un salmón...", pause=0.35),
        Ph("y el salmón sigue nadando.", pause=0.3),
        Ph("¿Por qué?", pause=0.45, pitch=Q),
    ]),
    Beat("piojo", [
        Ph("El blanco no es el pez.", pause=0.25),
        Ph("Es esto: un *piojo de mar*.", pause=0.3, pitch=WOW),
        Ph("Se pega a su piel... y se la come.", pause=0.4),
    ]),
    Beat("jaula", [
        Ph("En una jaula con miles de salmones, los piojos se *multiplican*.", pause=0.3),
        Ph("¿Cómo se los sacan?", pause=0.35, pitch=Q),
    ]),
    Beat("hoy", [
        Ph("Con químicos... pero los piojos se vuelven *resistentes*.", pause=0.3),
        Ph("O sacándolos para lavarlos con agua tibia o a presión.", pause=0.25),
        Ph("Y en Noruega, según sus veterinarios, las *heridas* de ese manejo son la principal causa de muerte.", pause=0.55, rate=SLOW),
    ]),
    Beat("robot", [
        Ph("¿Y si se pudieran sacar *sin tocar* al pez?", pause=0.35, pitch=Q),
        Ph("El robot mira con *cámaras* y reconoce los piojos.", pause=0.2),
        Ph("Dispara solo si *dos fotos* seguidas lo confirman.", pause=0.45, rate=SLOW),
    ]),
    Beat("laser", [
        Ph("La clave es la luz:", pause=0.2),
        Ph("el piojo, oscuro, la *absorbe*...", pause=0.2),
        Ph("las escamas, brillantes, la *reflejan*. Como un espejo.", pause=0.6, pitch=WOW),
    ]),
    Beat("funciona", [
        Ph("¿Funciona?", pause=0.3, pitch=Q),
        Ph("Un estudio ligado a la empresa vio *la mitad* de tratamientos.", pause=0.25, rate=SLOW),
        Ph("Otro, independiente, no vio diferencia en *54* días.", pause=0.3, rate=SLOW),
        Ph("Todavía se discute.", pause=0.45),
    ]),
    Beat("cierre", [
        Ph("Ese láser no apunta al salmón...", pause=0.2),
        Ph("apunta a lo que se lo *come*.", pause=0.45),
    ]),
]
