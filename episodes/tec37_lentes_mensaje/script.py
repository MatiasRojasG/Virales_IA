"""Guion — «¿Cómo flota un mensaje en unos lentes?» (metadato, no se muestra)

Fuentes:
- iFixit, desarme de los Meta Ray-Ban Display (2025), vía Android Authority y Hackaday: proyector en la patilla y guía de luz
  reflectiva con espejos parcialmente reflectantes dentro del lente derecho.
- Lumus («What are geometric waveguides», «How it works») y SCHOTT: la luz viaja por reflexión interna total y sale hacia el ojo
  por espejos semitransparentes; el proyector entrega luz colimada (rayos paralelos).
- UploadVR (reseña): 2 % de luz hacia afuera, dato que los medios atribuyen a Meta; con brillo muy alto algo se nota.
- experiment.py: ángulo crítico del vidrio (≈ 42°), borrón de una letra a 2 cm del ojo y reparto de luz entre espejos.
Tendencia: «Text hands-free with intelligent eyewear and Gemini», 11,8 M de vistas en 6 días.
"""
from reelforge.timeline import Beat, Ph
from reelforge import marca as M

EPISODE = {"num": 37, "slug": "tec37_lentes_mensaje",
           "title": "¿Cómo flota un mensaje en unos lentes?", "tag": "", "fecha": "27 DIC 2026"}
VOICE, RATE, PITCH = M.VOICE, M.RATE, M.PITCH
Q = M.Q; WOW = M.WOW; SLOW = M.SLOW

BEATS = [
    Beat("hook", [
        Ph("Hay lentes que te muestran un mensaje *flotando* en el aire.", pause=0.3),
        Ph("Y la persona que tienes al frente… casi no nota *nada*.", pause=0.35),
        Ph("¿Cómo lo hacen?", pause=0.35, pitch=Q),
    ]),
    Beat("cerca", [
        Ph("Escribir sobre el vidrio no sirve.", pause=0.25),
        Ph("Está tan cerca de tu ojo, que lo verías *borroso*.", pause=0.35),
    ]),
    Beat("patilla", [
        Ph("El truco empieza en la *patilla*.", pause=0.25),
        Ph("Ahí se esconde un proyector *diminuto*, que lanza la imagen hacia adentro del vidrio.", pause=0.4),
    ]),
    Beat("rebota", [
        Ph("¿Y por qué la luz no se *escapa*?", pause=0.35, pitch=Q),
        Ph("Si choca de frente contra el borde, sale.", pause=0.35),
        Ph("Pero si llega bien *inclinada*… rebota, como en un *espejo*.", pause=0.5, pitch=WOW),
    ]),
    Beat("viaja", [
        Ph("Así avanza, rebotando, hasta quedar frente a tu *ojo*.", pause=0.4),
    ]),
    Beat("espejos", [
        Ph("Ahí la esperan unos espejos casi *transparentes*, dentro del vidrio.", pause=0.3),
        Ph("Cada uno desvía un poco de luz hacia ti… y deja pasar el *resto*.", pause=0.45),
    ]),
    Beat("lejos", [
        Ph("Y esos rayos te llegan *paralelos*, como si vinieran de lejos.", pause=0.35),
        Ph("Por eso tu ojo los enfoca, y el mensaje parece *flotar* más allá del lente.", pause=0.6, pitch=WOW),
    ]),
    Beat("frente", [
        Ph("¿Y el que está al frente?", pause=0.3, pitch=Q),
        Ph("Los espejos apuntan hacia ti.", pause=0.3),
        Ph("Hacia afuera, según Meta, se va apenas el *2%|dos_por_ciento* de la luz de sus lentes.", pause=0.45, rate=SLOW),
    ]),
    Beat("cierre", [
        Ph("El mensaje nunca estuvo en el *aire*.", pause=0.4),
        Ph("Venía *rebotando*… dentro del vidrio.", pause=0.45, pitch=WOW),
    ]),
]
