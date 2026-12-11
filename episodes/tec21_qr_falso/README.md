# tec21 · ¿Quién pegó ese QR?

Reel de stheq.ia (Instagram + YouTube Shorts), 60,0 s, motion graphics dibujados por código (`reelforge/`).
Categoría: **ciberseguridad**. Tendencia: «I bought every product from AI scam ads» (18,2 M de vistas, YouTube, 30 días).
Solo se tomó el tema (estafas). Elección automática: ver `propuestas/2026-12-11/propuestas.md` (45 puntos).

## Historia
Imagina: escaneas el QR del parquímetro, pagas… y aun así llega la multa → alguien pegó un sticker encima del código
original y el celular ni lo notó → un QR es texto en cuadritos (casi siempre una dirección web); las tres esquinas
guían a la cámara y el resto se lee como una palabra → el celular lee lo que tiene delante, no quién lo puso: el
sticker es un código perfecto con otra dirección → una página copia pide la tarjeta → pasó de verdad: Austin (Texas),
2022, 29 parquímetros; el FBI advirtió → cómo cuidarse: leer la dirección, desconfiar de un código pegado encima, usar
la app oficial → cierre: el QR no mintió; la pregunta es quién lo pegó (vuelve el parquímetro del inicio).

## Fuentes
- FBI, Internet Crime Complaint Center. PSA I-011822-PSA, «Cybercriminals Tampering with QR Codes to Steal Victim
  Funds», 18 ene 2022. https://www.ic3.gov/PSA/2022/PSA220118
- Ciudad de Austin (aviso de ene 2022) y cobertura de Fox 7 Austin («Fraudulent QR code stickers found on 29 Austin
  public parking meters»), KVUE y Austin Monitor (ene 2022): stickers en 29 de unos 900 parquímetros revisados,
  sobre todo en el centro; antes, en San Antonio. La ciudad pidió pagar con la app oficial, monedas o tarjeta.
- FTC, Consumer Alert «Scammers hide harmful links in QR codes to steal your information» (A. Puig, 6 dic 2023):
  códigos pegados sobre los de parquímetros; revisar la dirección antes de abrir.
- Estructura del QR: Denso Wave (1994) e ISO/IEC 18004 (patrones de posición en tres esquinas; datos en módulos).
- **Experimento propio** (`experiment.py`): los dos códigos dibujados son QR reales y válidos (librería `qrcode`).
  El original dice «stheq.ia»; el «falso» contiene solo un aviso inofensivo (no lleva a ningún sitio).

## Simplificaciones
- La multa del inicio es una situación imaginada («Imagina»). El parquímetro, el celular y las páginas son dibujos.
- La dirección «parqu1metro-pago.xyz» es inventada para la animación (no es la del caso de Austin).
- La retícula de 900 puntos representa los parquímetros revisados; la ubicación de los 29 rojos es ilustrativa.

## Créditos
Voz: Edge TTS es-CL-CatalinaNeural. Música y SFX procedurales (`reelforge/audio.py`). Sin fotos de terceros.

## Control de calidad
1080×1920, 60 fps, H.264 + AAC 48 kHz, 59,98 s; −14,5 LUFS, pico −2,7 dBTP; subtítulos alineados por palabra desde
la misma línea de tiempo de la voz (2,9 palabras/s con pausas). Hoja cada 3 s: `build/qc/hoja_3s.png`.

## Texto para publicar
Escaneas el QR del parquímetro, pagas… y aun así te llega la multa. ¿Qué pasó? 📱🅿️

Alguien pegó un sticker con otro QR encima del original. Tu celular lee lo que tiene delante, no quién lo puso: el
sticker es un código perfecto que te lleva a una página copia que pide tu tarjeta. Pasó de verdad: en 2022, la ciudad
de Austin (Texas) encontró stickers falsos en 29 parquímetros, y el FBI advirtió sobre esta trampa.

Antes de abrir un QR, lee la dirección que te muestra el celular. Si es rara o el código está pegado encima, usa la
app oficial.

¿Alguna vez desconfiaste de un QR? 👇

Guárdalo para no olvidarlo.

Fuentes: FBI IC3, PSA I-011822-PSA (18 ene 2022) · Ciudad de Austin, vía Fox 7 Austin y KVUE (ene 2022) · FTC,
«Scammers hide harmful links in QR codes» (6 dic 2023).
Animación propia de stheq.ia.

#stheqia #ciberseguridad #codigoqr #estafas #tecnologia #seguridaddigital #qr

## Publicación (Metricool, marca stheticIA)
- Commit del video: `ff8850e7d93abfc91f4eaec53187c92ffbddf1b3`.
- Instagram Reel: viernes 11-dic-2026, 10:00 (America/Santiago), post 463813938.
- YouTube Short: viernes 11-dic-2026, 16:00 (America/Santiago), post 463814043. Título: «¿Quién pegó ese QR? La estafa del parquímetro 📱 #shorts».
- Carrusel de noticias del día: 11:00, post 463833231 (`carruseles/2026-12-11_noticias/`).
- Aviso: desde el 9-dic Metricool rechaza las publicaciones con «You have reached your Metricool account limit».
