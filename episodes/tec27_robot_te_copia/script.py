"""Guion — «¿Cómo te copia un robot en tiempo real?» (metadato, no se muestra)

Fuentes:
- Fu, Zhao, Wu, Wetzstein y Finn (Stanford), «HumanPlus: Humanoid Shadowing and Imitation from Humans», CoRL 2024
  (arXiv 2406.10454; PMLR 270): una sola cámara RGB; estimación de pose del cuerpo (WHAM) y de las manos (HaMeR);
  pose del cuerpo + retargeting a 25 fps en una GPU RTX 4090; política de bajo nivel (Humanoid Shadowing
  Transformer) entrenada en simulación con aprendizaje por refuerzo sobre AMASS (≈ 40 h de movimiento humano) y
  llevada al robot real sin reentrenar (zero-shot); humanoide de 33 grados de libertad y 180 cm; con hasta 40
  demostraciones aprende tareas como ponerse un zapato y caminar, doblar un polerón, descargar objetos de
  estanterías o escribir, con 60–100 % de éxito.
- He, Luo y otros (Carnegie Mellon), «Learning Human-to-Humanoid Real-Time Whole-Body Teleoperation» (H2O,
  IROS 2024) y «OmniH2O» (CoRL 2024): teleoperación de cuerpo completo en tiempo real con una cámara RGB; imitador
  entrenado en simulación y transferido sin reentrenar; retargeting de movimientos humanos a la forma del robot.
Simplificaciones: el «cerebro de equilibrio» es la política de control de bajo nivel; el retargeting real ajusta
proporciones y límites de cada articulación (no es solo copiar el ángulo).
Tendencia: robótica, mediana top-10 de Shorts 2,74 M en 30 días («This Mocap Actress Can Control 6 Robots at Once»
3,4 M; «This Robot Copied EVERY Move Speed Made» 2,0 M).
"""
from reelforge.timeline import Beat, Ph
from reelforge import marca as M

EPISODE = {"num": 27, "slug": "tec27_robot_te_copia",
           "title": "¿Cómo te copia un robot en tiempo real?", "tag": "", "fecha": "17 DIC 2026"}
VOICE, RATE, PITCH = M.VOICE, M.RATE, M.PITCH
Q = M.Q; WOW = M.WOW; SLOW = M.SLOW

BEATS = [
    Beat("hook", [
        Ph("Levantas el brazo… y el robot lo levanta *contigo*.", pause=0.3),
        Ph("¿Cómo sabe qué hacer… si nadie se lo programó?", pause=0.45, pitch=Q),
    ]),
    Beat("puntos", [
        Ph("Primero, una cámara te mira.", pause=0.2),
        Ph("Una IA busca tus *puntos* clave: hombros, codos, rodillas… y arma tu *esqueleto*.", pause=0.3),
        Ph("En Stanford, *25|veinticinco* veces por segundo.", pause=0.45, rate=SLOW),
    ]),
    Beat("problema", [
        Ph("Pero el robot *no* tiene tu cuerpo.", pause=0.25),
        Ph("Sus brazos son más cortos: si apunta adonde está tu mano… no llega.", pause=0.45),
    ]),
    Beat("angulos", [
        Ph("Así que no copia dónde está tu mano: copia tus *ángulos*.", pause=0.3, pitch=WOW),
        Ph("Si tu codo se dobla noventa grados, el suyo también: *traduce* tu movimiento a su cuerpo.", pause=0.45, rate=SLOW),
    ]),
    Beat("piernas", [
        Ph("¿Y las piernas?", pause=0.25, pitch=Q),
        Ph("Ahí está lo difícil: si copia sin pensar… se *cae*.", pause=0.5),
    ]),
    Beat("cerebro", [
        Ph("Por eso tiene un *cerebro* de equilibrio, entrenado en simulación.", pause=0.25),
        Ph("Robots virtuales practicaron con unas *40|cuarenta* horas de movimientos humanos…", pause=0.25, rate=SLOW),
        Ph("hasta seguir tus poses sin *caerse*.", pause=0.5, pitch=WOW),
    ]),
    Beat("sirve", [
        Ph("Y mientras te imita, aprende: con hasta *cuarenta* ejemplos, dobló un polerón *solo*.", pause=0.3, rate=SLOW),
        Ph("Aún es investigación… pero así aprende de nosotros.", pause=0.45),
    ]),
    Beat("cierre", [
        Ph("¿Cómo te copia?", pause=0.2, pitch=Q),
        Ph("Ve tus puntos, traduce tus ángulos… y un cerebro entrenado lo mantiene de *pie*.", pause=0.4, pitch=WOW),
    ]),
]
