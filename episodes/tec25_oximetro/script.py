"""Guion — «¿Cómo sabe el oxímetro tu oxígeno sin pincharte?» (metadato, no se muestra)

Fuentes:
- Jubran A., «Pulse oximetry», Critical Care 19:272 (2015) y su versión de 1999 (Crit Care 3:R11): dos longitudes de
  onda, 660 nm (roja) y 940 nm (infrarroja); en el rojo la oxihemoglobina absorbe menos que la hemoglobina reducida y
  en el infrarrojo ocurre lo contrario; se usa la parte pulsátil (arterial) de la señal y la razón rojo/infrarrojo se
  convierte en saturación con una curva calibrada.
- Cleveland Clinic, «Pulse oximetry»: nivel normal 95–100 %.
- FDA, comunicación de seguridad (2021) y página «Pulse Oximeters»: circulación, pigmentación y temperatura de la piel,
  esmalte de uñas, etc. pueden afectar la exactitud; borrador de guía (ene 2025) con pruebas en más tonos de piel.
- Sjoding M. W. et al., «Racial Bias in Pulse Oximetry Measurement», NEJM 383:2477 (dic 2020): la hipoxemia oculta
  (saturación arterial < 88 % con oxímetro de 92–96 %) fue unas tres veces más frecuente en pacientes negros que blancos.
Tendencia: medicina y salud, mediana top-10 de Shorts 0,74 M en 30 días; «Robotic heart surgery in India» 9,3 M.
"""
from reelforge.timeline import Beat, Ph
from reelforge import marca as M

EPISODE = {"num": 25, "slug": "tec25_oximetro", "title": "¿Cómo sabe el oxímetro tu oxígeno sin pincharte?",
           "tag": "", "fecha": "15 DIC 2026"}
VOICE, RATE, PITCH = M.VOICE, M.RATE, M.PITCH
Q = M.Q; WOW = M.WOW; SLOW = M.SLOW

BEATS = [
    Beat("hook", [
        Ph("Pones el dedo en esta pinza… y en segundos sabe cuánto *oxígeno* llevas en la sangre.", pause=0.3),
        Ph("Sin sacarte una gota. ¿Cómo?", pause=0.5, pitch=Q),
    ]),
    Beat("piel", [
        Ph("Tu sangre va escondida bajo piel, uña y hueso…", pause=0.2),
        Ph("desde afuera, no se ve.", pause=0.4),
    ]),
    Beat("luz", [
        Ph("El truco es la *luz*.", pause=0.25, pitch=WOW),
        Ph("La pinza enciende una luz *roja*, y otra infrarroja, que no ves.", pause=0.2),
        Ph("Abajo, un *sensor* mide cuánta luz cruza.", pause=0.4),
    ]),
    Beat("color", [
        Ph("La sangre sin oxígeno se traga más luz *roja*.", pause=0.2),
        Ph("La sangre con oxígeno, más *infrarroja*.", pause=0.45),
    ]),
    Beat("pulso", [
        Ph("Pero la luz también cruza piel y hueso… ¿cómo aislar la sangre?", pause=0.3, pitch=Q),
        Ph("Con tu *pulso*.", pause=0.3, pitch=WOW),
        Ph("En cada latido, la arteria se llena… y pasa menos luz.", pause=0.2),
        Ph("Ese *vaivén* es sangre que llega del corazón.", pause=0.45),
    ]),
    Beat("calculo", [
        Ph("Comparando el vaivén en las dos luces, calcula cuánta sangre lleva oxígeno.", pause=0.25),
        Ph("En una persona sana, suele marcar entre *95* y *100*.", pause=0.4, rate=SLOW),
    ]),
    Beat("limite", [
        Ph("No es infalible: el frío, las uñas pintadas o una piel más oscura pueden *confundirlo*.", pause=0.25),
        Ph("Un estudio vio que, en pacientes negros, se le escapaba el oxígeno bajo unas *tres* veces más.", pause=0.6, rate=SLOW),
    ]),
    Beat("cierre", [
        Ph("¿Cómo sabe tu oxígeno sin pincharte?", pause=0.25, pitch=Q),
        Ph("Mirando cómo *late* la luz que cruza tu dedo.", pause=0.6, pitch=WOW),
    ]),
]
