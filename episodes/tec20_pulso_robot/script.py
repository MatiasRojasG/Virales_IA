"""Guion — «¿Por qué no tiembla la mano de un robot cirujano?» (metadato, no se muestra)

Fuentes:
- Temblor fisiológico de la mano: típicamente 8–12 Hz; en microcirugía, del orden de 50–200 µm RMS (revisiones en
  PMC; Riviere y Khosla, CMU; Coulson et al. 2016). Se dice «unas diez veces por segundo» y «cerca de una décima de
  milímetro».
- Cirugía robótica teleoperada (da Vinci): el cirujano mueve controles en una consola; el sistema filtra el temblor y
  escala el movimiento (Camarillo, Krummel y Salisbury, Am J Surg 2004; Lanfranco et al., Ann Surg 2004, PMC1356187).
- Prasad SM, Prasad SM, Maniar HS, Chu C, Schuessler RB, Damiano RJ. «Surgical robotics: impact of motion scaling on
  task performance». J Am Coll Surg 2004;199(6):863–868. 15 personas sin experiencia quirúrgica; aguja 29G sobre
  blancos microscópicos. Solo filtro (1:1) ≈ instrumentos laparoscópicos; escala 2,5:1 y 7:1 mejoraron la precisión.
- Experimento propio (experiment.py): temblor 10 Hz ≈141 µm RMS → filtro pasa-bajos 4 Hz ≈22 µm → + escala 7:1
  ≈3 µm (≈44 veces menos). Modelo simple, no es el algoritmo de ningún robot comercial.
Tendencia: medicina y salud — «Robotic heart surgery in India» (7,3 M, YouTube, 30 días). Solo se toma el tema.
"""
from reelforge.timeline import Beat, Ph
from reelforge import marca as M

EPISODE = {"num": 20, "slug": "tec20_pulso_robot", "title": "¿Por qué no tiembla la mano de un robot cirujano?",
           "tag": "", "fecha": "10 DIC 2026"}
VOICE, RATE, PITCH = M.VOICE, M.RATE, M.PITCH
Q = M.Q; WOW = M.WOW; SLOW = M.SLOW

BEATS = [
    Beat("hook", [
        Ph("Tu mano está *temblando* ahora mismo, aunque no lo notes.", pause=0.35),
        Ph("Entonces, ¿cómo opera un robot cirujano sin *temblar*?", pause=0.5, pitch=Q),
    ]),
    Beat("problema", [
        Ph("Tiembla unas *diez* veces por segundo...", pause=0.2, rate=SLOW),
        Ph("cerca de una *décima* de milímetro.", pause=0.35, rate=SLOW),
        Ph("En un vaso del corazón de pocos milímetros, eso *importa*.", pause=0.45),
    ]),
    Beat("consola", [
        Ph("Con un robot, el cirujano opera desde una *consola*...", pause=0.2),
        Ph("y los brazos copian cada movimiento.", pause=0.25),
        Ph("¿Incluso el temblor?", pause=0.5, pitch=Q),
    ]),
    Beat("filtro", [
        Ph("La clave es la *velocidad*.", pause=0.25),
        Ph("Lo que el cirujano quiere es *lento*; el temblor, un vaivén *rápido*.", pause=0.3),
        Ph("Un *filtro* deja pasar lo lento...", pause=0.2),
        Ph("y borra lo rápido.", pause=0.55, pitch=WOW),
    ]),
    Beat("escala", [
        Ph("El segundo truco es la *escala*.", pause=0.3),
        Ph("Con siete a uno, la mano avanza *siete* centímetros...", pause=0.2, rate=SLOW),
        Ph("y la pinza, solo *uno*.", pause=0.3, rate=SLOW),
        Ph("El temblor que queda también se *achica*.", pause=0.5),
    ]),
    Beat("dato", [
        Ph("Un estudio de 2004 lo probó con una aguja y blancos *diminutos*.", pause=0.3, rate=SLOW),
        Ph("Solo el filtro no superó a las pinzas comunes.", pause=0.35),
        Ph("Con la escala...", pause=0.3),
        Ph("sí.", pause=0.6, pitch=WOW),
    ]),
    Beat("cierre", [
        Ph("En nuestra simulación, el temblor quedó *cuarenta* veces más chico.", pause=0.6, rate=SLOW),
        Ph("¿Por qué no tiembla el robot?", pause=0.25, pitch=Q),
        Ph("Porque borra lo que *vibra*...", pause=0.2),
        Ph("y achica todo lo demás.", pause=0.6, pitch=WOW),
    ]),
]
