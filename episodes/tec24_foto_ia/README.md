# tec24 · ¿Cómo se sabe si una foto la hizo una IA? (stheq.ia)

Reel de 59,9 s, 1080×1920, 60 fps, hecho con motion graphics dibujados por código (`reelforge/`). La voz es es-CL-CatalinaNeural.

## Historia
Dos fotos casi iguales: una la hizo una IA. ¿Cuál? Antes la IA se delataba con manos de seis dedos o letreros sin sentido, pero esos errores son cada vez más raros. En un experimento de Microsoft, más de 12.500 personas acertaron 62 de cada 100 veces, y con una moneda se acierta 50.

Si los ojos no alcanzan, la respuesta se busca en la propia foto:
- **Marca de agua invisible:** cambios mínimos en los píxeles que un programa sí lee. La de Google, SynthID, está pensada para resistir filtros y compresión.
- **Sello firmado** (credenciales de contenido, estándar C2PA): va dentro del archivo, anota con qué se hizo la imagen y deja de calzar si alguien la altera.

Límites: una captura de pantalla borra el sello, no todas las IA dejan marca y no encontrar nada no prueba que la foto sea real. El cierre vuelve a las dos fotos y el escáner revela el patrón escondido en una. El último cuadro empalma con el primero (loop).

## Fuentes
- Microsoft AI for Good Lab, «How good are humans at detecting AI-generated images? Learnings from an experiment» (jul 2025, arXiv 2507.18640). Usa datos del juego «Real or Not Quiz»: más de 12.500 participantes y unas 287.000 imágenes evaluadas, con 62 % de aciertos en total (63 % con solo imágenes de IA).
- Google DeepMind, SynthID (anuncio de agosto de 2023) y el informe técnico SynthID-Image (arXiv 2510.09263, 2025).
  - La marca de agua se incrusta en los píxeles, es imperceptible para las personas y la detecta un software.
  - Está diseñada para seguir siendo detectable tras filtros, cambios de color y compresión con pérdida.
  - DeepMind advierte que no es infalible ante manipulaciones extremas.
- C2PA / Content Authenticity Initiative (FAQ de opensource.contentauthenticity.org):
  - Las credenciales de contenido son metadatos firmados criptográficamente, y una alteración invalida la firma.
  - No impiden una captura de pantalla, y muchas plataformas borran los metadatos al subir la imagen.
- Tendencia (YouTube, 30 días): «Ustedes que dicen? Es IA?» (8,5 M), «Todo es IA» (8,5 M), «QUE NO SE NOTE LA IA» (5,4 M). Solo se tomó el tema; no se copió nada.

## Simplificaciones (honestidad)
- Las dos fotos son paisajes dibujados, no fotos reales ni generadas. El patrón rojo final ilustra la idea de una marca que solo ve un programa.
- La cuadrícula de 8×8 píxeles con cambios de «+1» es un esquema. SynthID no publica su patrón: lo incrusta y lo detecta una red neuronal entrenada.
- Los 100 puntos (62 blancos y 38 rojos) representan la tasa global del estudio, no los resultados de 100 personas concretas.
- «Más de doce mil personas» corresponde a los más de 12.500 participantes del estudio.
- «Si alguien la altera, el sello deja de calzar» se refiere a cambios hechos fuera de un programa compatible. Un editor compatible con C2PA puede registrar la edición y volver a firmar.

## Control de calidad
- ffprobe: h264 1080×1920 a 60 fps, AAC a 48 kHz, 59,9 s.
- Sonoridad: −14,4 LUFS integrados, pico −3,0 dBFS.
- Hoja de cuadros cada 3 s revisada (`output/hoja_qc.png`). El salto mayor entre cuadros es el destello buscado de la captura de pantalla (46,4 s).
- No puedo escuchar el audio, así que el ritmo se verificó con métricas: 164 palabras en 59,9 s (≈ 3,3 palabras/s al hablar), con pausas de 0,2–0,7 s.

## Texto para publicar
Una de estas dos fotos la hizo una IA. ¿Cuál? 🤔

A simple vista, cada vez cuesta más. En un experimento de Microsoft con más de 12.500 personas, acertaron 62 de cada 100 veces, y con una moneda se acierta 50. La pista está en la propia foto: algunas IA esconden en los píxeles una marca de agua invisible que un programa sí lee (SynthID, de Google), y otras imágenes traen un sello firmado dentro del archivo (C2PA). Ojo: una captura de pantalla borra el sello, y no encontrar marca no prueba que sea real.

¿Tú aciertas más que una moneda? 👇
Guárdalo para no olvidarlo.

Fuentes: Microsoft AI for Good Lab, «How good are humans at detecting AI-generated images?» (2025); Google DeepMind, SynthID; C2PA / Content Authenticity Initiative.
Animación original de stheq.ia.

#stheqia #inteligenciaartificial #IA #deepfake #tecnologia #fotografia #ciberseguridad

## Publicación (Metricool, stheticIA)
- Instagram Reel: 14-dic-2026 10:00 (America/Santiago), id 467545216, con portada.
- YouTube Short: 14-dic-2026 16:00 (America/Santiago), id 467545332, título «¿Cómo se sabe si una foto la hizo una IA? #shorts».
- Media: commit e63a09ea7e524890eedd008bda30c18110d9a26e.
