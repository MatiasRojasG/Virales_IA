"""Guion — «¿Cómo se sabe si una foto la hizo una IA?» (metadato, no se muestra)

Fuentes:
- Microsoft AI for Good Lab, «How good are humans at detecting AI-generated images? Learnings from an experiment»
  (jul 2025, arXiv 2507.18640): datos del juego «Real or Not Quiz», más de 12.500 participantes y unas 287.000
  imágenes evaluadas; tasa de acierto global del 62 % (63 % solo con imágenes de IA).
- Google DeepMind, SynthID (ago 2023 y SynthID-Image, arXiv 2510.09263, oct 2025): marca de agua invisible incrustada
  en los píxeles, detectable por software, diseñada para seguir detectable tras filtros, cambios de color y compresión
  con pérdida; DeepMind advierte que no es infalible ante manipulaciones extremas.
- C2PA / Content Authenticity Initiative (FAQ): las credenciales de contenido son metadatos firmados
  criptográficamente; una alteración invalida la firma, pero no impiden una captura de pantalla y las plataformas a
  menudo borran los metadatos.
Tendencia: «Ustedes que dicen? Es IA?» (8,5 M), «Todo es IA» (8,5 M), «QUE NO SE NOTE LA IA» (5,4 M) — YouTube, 30 días.
"""
from reelforge.timeline import Beat, Ph
from reelforge import marca as M

EPISODE = {"num": 24, "slug": "tec24_foto_ia", "title": "¿Cómo se sabe si una foto la hizo una IA?",
           "tag": "", "fecha": "14 DIC 2026"}
VOICE, RATE, PITCH = M.VOICE, M.RATE, M.PITCH
Q = M.Q; WOW = M.WOW; SLOW = M.SLOW

BEATS = [
    Beat("hook", [
        Ph("Una de estas dos fotos la hizo una *IA*.", pause=0.3),
        Ph("¿Cuál?", pause=0.5, pitch=Q),
    ]),
    Beat("ojo", [
        Ph("Antes, la IA se delataba:", pause=0.2),
        Ph("manos con *seis* dedos, letras sin sentido.", pause=0.35),
        Ph("Hoy, esos errores son cada vez más *raros*.", pause=0.45),
    ]),
    Beat("dato", [
        Ph("Microsoft puso a más de *doce mil* personas a adivinar.", pause=0.3, rate=SLOW),
        Ph("Acertaron *62* de cada 100 veces.", pause=0.35, rate=SLOW),
        Ph("Con una moneda, aciertas *50*.", pause=0.7, rate=SLOW, pitch=WOW),
    ]),
    Beat("giro", [
        Ph("Si los ojos no alcanzan… ¿dónde buscar?", pause=0.35, pitch=Q),
        Ph("En la propia *foto*.", pause=0.5, pitch=WOW),
    ]),
    Beat("marca", [
        Ph("Algunos generadores esconden una *marca de agua* invisible:", pause=0.2),
        Ph("cambios mínimos en los píxeles, que tú no ves…", pause=0.2),
        Ph("pero un programa sí *lee*.", pause=0.35),
        Ph("La de Google, *SynthID*, está pensada para resistir filtros.", pause=0.45),
    ]),
    Beat("sello", [
        Ph("Otra pista va dentro del archivo: un *sello* firmado,", pause=0.2),
        Ph("que anota con qué se hizo la imagen.", pause=0.25),
        Ph("Si alguien la altera, el sello deja de *calzar*.", pause=0.45),
    ]),
    Beat("limite", [
        Ph("Pero ojo: una *captura* de pantalla borra el sello,", pause=0.2),
        Ph("y no todas las IA dejan marca.", pause=0.3),
        Ph("Que no encuentres nada no prueba que sea *real*.", pause=0.5),
    ]),
    Beat("cierre", [
        Ph("¿Cuál la hizo la IA?", pause=0.3, pitch=Q),
        Ph("Muchas veces, tus ojos no lo saben…", pause=0.25),
        Ph("pero la foto puede llevar la *respuesta* escondida.", pause=0.6, pitch=WOW),
    ]),
]
