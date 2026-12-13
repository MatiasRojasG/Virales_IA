"""Guion — «¿Cómo se levanta solo un robot?» (metadato, no se muestra)

Fuentes:
- Huang, Ren, Wang et al. (Shanghai AI Lab / HKU y otros), «Learning Humanoid Standing-up Control across Diverse
  Postures» (HoST), RSS 2025, arXiv 2502.08378: aprendizaje por refuerzo en simulación, desplegado en un Unitree G1;
  en el entrenamiento se aplica una fuerza vertical hacia arriba («mano invisible») que se reduce a medida que el robot
  logra sostenerse; se retira al desplegarlo.
- He, Dong, Chen y Gupta (UIUC / Simon Fraser), «Learning Getting-Up Policies for Real-World Humanoid Robots»
  (HumanUP), RSS 2025, arXiv 2502.12152: etapa I descubre una forma de pararse (rápida, brusca); etapa II la imita más
  lenta y suave. En el G1 real: 78,3 % de éxito vs 41,7 % del controlador del fabricante (TechXplore, feb 2025).
Tendencia: robótica — «Somnia Robotics … humanoid robot rolling from its stomach» (1,48 M) y robótica con mediana
top-10 de 2,3 M (YouTube, 30 días).
"""
from reelforge.timeline import Beat, Ph
from reelforge import marca as M

EPISODE = {"num": 23, "slug": "tec23_robot_se_levanta", "title": "¿Cómo se levanta solo un robot?",
           "tag": "", "fecha": "13 DIC 2026"}
VOICE, RATE, PITCH = M.VOICE, M.RATE, M.PITCH
Q = M.Q; WOW = M.WOW; SLOW = M.SLOW

BEATS = [
    Beat("hook", [
        Ph("Un robot humanoide se cae de espaldas.", pause=0.3),
        Ph("Nadie lo ayuda.", pause=0.25),
        Ph("¿Cómo se levanta *solo*?", pause=0.5, pitch=Q),
    ]),
    Beat("cuerpo", [
        Ph("Espalda, codos, manos: todo *toca* el suelo…", pause=0.2),
        Ph("y cada roce empuja hacia otro lado.", pause=0.4),
    ]),
    Beat("receta", [
        Ph("Una *receta* fija, paso a paso…", pause=0.2),
        Ph("*falla* apenas cae un poco distinto.", pause=0.5),
    ]),
    Beat("simula", [
        Ph("Por eso aprende a prueba y error, en una *simulación*:", pause=0.2),
        Ph("se cae, lo intenta… y cada avance se *premia*.", pause=0.45),
    ]),
    Beat("mano", [
        Ph("Al principio, casi nunca lo logra.", pause=0.25),
        Ph("Un equipo le dio una *mano invisible* que lo tira hacia arriba…", pause=0.25),
        Ph("y lo va *soltando* a medida que aprende.", pause=0.5),
    ]),
    Beat("etapas", [
        Ph("Otro equipo, en dos pasos.", pause=0.2),
        Ph("Primero, *cualquier* forma de pararse, aunque sea brusca.", pause=0.3),
        Ph("Después, repetirla más *lento* y suave.", pause=0.45),
    ]),
    Beat("dato", [
        Ph("Con un robot real, se levantó en *78* de cada 100 intentos.", pause=0.35, rate=SLOW),
        Ph("El control de fábrica, en *42*.", pause=0.6, rate=SLOW, pitch=WOW),
    ]),
    Beat("importa", [
        Ph("¿Por qué importa?", pause=0.25, pitch=Q),
        Ph("Un robot que trabaje con nosotros, tarde o temprano, se va a caer.", pause=0.25),
        Ph("Lo clave es que no se quede en el *suelo*.", pause=0.45),
    ]),
    Beat("cierre", [
        Ph("¿Cómo se levanta solo?", pause=0.3, pitch=Q),
        Ph("Porque antes se cayó muchísimas veces…", pause=0.25),
        Ph("donde no duele: en una *simulación*.", pause=0.8, pitch=WOW),
    ]),
]
