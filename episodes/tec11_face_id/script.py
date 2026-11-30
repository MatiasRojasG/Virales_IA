"""Guion — «¿Por qué una foto tuya no desbloquea tu iPhone?» (Face ID; metadato, no se muestra)

Fuentes:
- Apple Support, «About Face ID advanced technology» (support.apple.com/102381, act. 18-sep-2026):
  · «projecting and analyzing thousands of invisible dots to create a depth map of your face and also captures an
    infrared image of your face»
  · «Face ID always requires depth information, which isn't found in print or 2D digital photographs»
  · «designed to work indoors, outdoors, and even in total darkness»
  · «attention-aware… recognizes if your eyes are open»
  · probabilidad de que una persona al azar lo desbloquee: «less than 1 in 1,000,000 with a single enrolled
    appearance»; «higher for twins and siblings that look like you, and among children under the age of 13».
- Apple Platform Security Guide, «Biometric security» (support.apple.com/guide/security/sec067eb0c9e):
  «projects and reads thousands of infrared dots to form a depth map of the face along with a 2D infrared image»;
  «detecting that the user's eyes are open and their attention is directed at their device».
- «Luz estructurada»: nombre genérico de la técnica de proyectar un patrón conocido y medir su deformación
  (Apple no usa el término en sus páginas; ver p. ej. Wikipedia «Face ID» / «Structured-light 3D scanner»).
Simplificaciones: los puntos se dibujan como una grilla regular (el patrón real es pseudoaleatorio); el corrimiento
de cada punto se exagera para que se vea; la cara es genérica.
"""
from reelforge.timeline import Beat, Ph
from reelforge import marca as M

EPISODE = {"num": 11, "slug": "tec11_face_id", "title": "¿Por qué una foto tuya no desbloquea tu iPhone?",
           "tag": "", "fecha": "30 NOV 2026"}
VOICE, RATE, PITCH = M.VOICE, M.RATE, M.PITCH
Q = M.Q; WOW = M.WOW; SLOW = M.SLOW

BEATS = [
    Beat("hook", [
        Ph("Le muestras a tu iPhone una *foto* de tu cara...", pause=0.2),
        Ph("y no se desbloquea.", pause=0.25, pitch=WOW),
        Ph("Pero a ti te reconoce al *tiro*.", pause=0.2),
        Ph("¿Qué tienes tú que la foto no?", pause=0.45, pitch=Q),
    ]),
    Beat("problema", [
        Ph("Para una cámara normal, se ven casi *iguales*.", pause=0.3),
        Ph("La diferencia no está en cómo te ves...", pause=0.4),
        Ph("está en tu *forma*.", pause=0.45, pitch=WOW),
    ]),
    Beat("puntos", [
        Ph("Arriba de la pantalla, una luz *infrarroja*, invisible,", pause=0.12),
        Ph("lanza *miles* de puntos sobre tu cara.", pause=0.35, rate=SLOW),
    ]),
    Beat("corre", [
        Ph("Donde la cara sale hacia adelante, como la *nariz*,", pause=0.1),
        Ph("el punto se *corre*.", pause=0.3),
        Ph("Una cámara infrarroja mide cuánto,", pause=0.1),
        Ph("y así sabe a qué *distancia* está.", pause=0.35),
    ]),
    Beat("mapa", [
        Ph("Punto por punto, arma un *mapa* de tu cara...", pause=0.2),
        Ph("en *3D*.", pause=0.6, pitch=WOW),
    ]),
    Beat("foto", [
        Ph("¿Y la foto?", pause=0.25, pitch=Q),
        Ph("Todos los puntos caen en un plano.", pause=0.15),
        Ph("Profundidad: *cero*.", pause=0.2, rate=SLOW),
        Ph("No se desbloquea.", pause=0.4),
    ]),
    Beat("extra", [
        Ph("Funciona hasta a *oscuras*,", pause=0.2),
        Ph("y revisa que tengas los *ojos abiertos*.", pause=0.35),
    ]),
    Beat("cifra", [
        Ph("Según Apple, que un desconocido lo desbloquee", pause=0.1, rate=SLOW),
        Ph("es menos probable que *uno en un millón*.", pause=0.25, rate=SLOW),
        Ph("Con *gemelos* o hermanos parecidos, es más probable.", pause=0.4),
    ]),
    Beat("nombre", [
        Ph("La técnica se llama *luz estructurada*.", pause=0.4),
    ]),
    Beat("cierre", [
        Ph("¿Qué tienes tú que la foto no?", pause=0.15, pitch=Q),
        Ph("*Relieve*.", pause=0.6, pitch=WOW),
    ]),
]
