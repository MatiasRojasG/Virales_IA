# tec29 · ¿Cómo sabe el auto dónde está tu pista?

Reel de stheq.ia (motion graphics, 59,9 s, 1080×1920, 60 fps). Categoría: autos y movilidad.

## Historia
Te distraes y el volante se corrige solo → detrás del espejo hay una cámara → solo ve puntitos claros y oscuros →
la clave es el contraste: fila por fila busca dónde el brillo salta → nuestra prueba: los saltos se alinean en dos
rectas → centro de la pista y «vas 40 cm corrido» → avisa y, si hace falta, gira suave → dato del IIHS → límites →
respuesta al gancho (loop).

## Fuentes
- IIHS, «Lane departure warning, blind spot detection help drivers avoid trouble» (23-ago-2017) y J. Cicchino,
  *Journal of Safety Research* (2018): con alerta de salida de pista, 11 % menos choques de un solo vehículo,
  roces laterales y frontales, y 21 % menos de esos choques con heridos (25 estados, 2009–2015, seis marcas).
- Transport Canada, «Lane keeping assistance»: cámara frontal que detecta las marcas; límites con marcas borradas,
  mal tiempo o cámara obstruida.
- Honda, manual (LKAS): cámara entre el parabrisas y el espejo; leve torque en el volante; suciedad, barro, nieve o
  marcas desgastadas afectan la detección. Ford, «Lane-Keeping System»: alerta por vibración y ayuda con torque.
  Hyundai, manual (LKA): cámara frontal; no corrige con el intermitente puesto.

## Experimento propio (`experiment.py` → `experiment.json`)
Imagen de camino **sintética** (dibujada por nosotros), 180×240 px, con ruido, manchas, sombra y un parche claro.
Método clásico simplificado (no es el de un fabricante): derivada horizontal del brillo por fila → pares subida/bajada
→ ajuste de una recta por lado descartando puntos lejanos (15 descartados). Error en el pie de la imagen < 0,5 px por
línea. Corrimiento calculado 0,40 m (verdadero 0,39 m), suponiendo una pista de 3,5 m. En la voz se dice «un camino
dibujado» y «en este ejemplo».

## Simplificaciones
- Los sistemas reales son más sofisticados (y muchos usan redes neuronales); la idea mostrada es la base: contraste.
- El dato del IIHS es de la *alerta* (sin mover el volante); se dice «autos que solo avisan».
- Velocidades mínimas y modos varían según la marca; no se mencionan.

## Control de calidad
ffprobe: h264 1080×1920 60 fps, AAC 48 kHz, 59,88 s. Loudness −14,4 LUFS, pico −2,3 dBFS. Hoja `output/hoja_qc.png`.
Voz: es-CL-CatalinaNeural +15 %, ≈ 3,0 palabras/s con pausas (178 palabras). No puedo escuchar el audio: verificado
por métricas.

## Texto para publicar
¿Cómo sabe el auto dónde está tu pista? 🚗
Detrás del espejo hay una cámara que busca un solo detalle: dónde la pintura blanca brilla más que el asfalto. Fila por fila encuentra esos saltos de brillo, arma las dos líneas y calcula si te estás corriendo. Según el IIHS (EE. UU.), los autos con alerta de salida de pista tuvieron 11 % menos de esos choques y 21 % menos con heridos.
¿Tu auto lo tiene activado o lo apagas? 👇
Guárdalo para no olvidarlo.
Fuentes: IIHS (2017) y Journal of Safety Research (2018); Transport Canada; manuales de Honda, Hyundai y Ford. Animación y experimento propios.
#stheqia #autos #seguridadvial #tecnologia #asistenciaalconductor #ciencia #automovil

## Publicación (Metricool, stheticIA)
- Commit de los medios: `0dc898cb8d18a0f22ed512f6e840ce1ce979d8d6`.
- Instagram Reel: 19-dic-2026 10:00 (America/Santiago), id 475788280.
- YouTube Short: 19-dic-2026 16:00 (America/Santiago), id 475788343. Título: «¿Cómo sabe el auto dónde está tu pista? #shorts».
- Carrusel de noticias del día: 11:00, id 475788470.
