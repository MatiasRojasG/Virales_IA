# tec19 · ¿Cómo reconoce Shazam una canción en un bar lleno de ruido?

Reel de stheq.ia (Instagram + YouTube Shorts), 9-dic-2026. Categoría: **día a día**. Motion graphics dibujados por
código (`scenes.py`); el mapa, las estrellas, el deslizamiento y los conteos salen del experimento propio.

## Historia
Bar ruidoso → la música llega mezclada con voces y vasos → comparar onda por onda no funciona → mapa (espectrograma) →
solo los picos más intensos: el ruido tapa muchos, los de la canción sobreviven → estrellas = huella → pares de
estrellas (tono 1, tono 2, tiempo) = código → los códigos de la grabación que calzan caen alineados en un mismo
desfase → experimento → cierre: «no la escucha entera… busca su constelación».

## Fuentes
- Avery Li-Chun Wang (Shazam Entertainment), «An Industrial-Strength Audio Search Algorithm», *Proc. ISMIR 2003*.
  Espectrograma → picos («constellation map», robustos al ruido) → hashes combinatorios de pares de picos
  (f1, f2, Δt) → una coincidencia real = muchos hashes con el mismo desfase temporal. El resumen indica que identifica
  fragmentos cortos grabados con el micrófono de un celular, con voces y ruido encima, en una base de más de un
  millón de canciones.
- **Experimento propio** (`experiment.py`, NumPy + SciPy; resultados en `resultados.json`): 300 canciones sintéticas
  de 30 s (8 kHz); 60 consultas de 5 s mezcladas con «ruido de bar» simulado (6 voces, ruido rosa, golpes de vasos)
  4 veces más potente que la música (SNR −6 dB). Aciertos **60/60**; mediana de códigos de la consulta que coinciden
  con el desfase correcto: **7,3 %** (20 coincidencias alineadas vs. 4 de la mejor canción equivocada). A −9 dB acierta
  88 % y a −12 dB 55 %: el método tiene límites.

## Simplificaciones
- Las canciones y el ruido son sintéticos (no son grabaciones reales); los resultados son del experimento propio, no
  de Shazam. La narración lo dice («canciones simuladas»).
- El código en pantalla (p. ej. «181 · 228 · 23») son los números reales de un par: bin de frecuencia 1, bin 2 y Δt
  en cuadros; Shazam real usa otros parámetros y una base enorme.
- El bar, el celular y los íconos son dibujos.

## Créditos
Voz: Edge TTS `es-CL-CatalinaNeural`. Música y SFX procedurales (`reelforge/audio.py`). Sin fotos.

## Texto para publicar
**Gancho:** Un bar lleno de ruido… y tu celular reconoce la canción en segundos. ¿Cómo? 🎶

Shazam no escucha la canción entera: la convierte en un mapa, guarda solo los puntos más intensos (que sobreviven al
ruido) y los une de a pares en códigos. Los códigos de tu grabación que calzan caen alineados en el tiempo. Lo
probamos con 300 canciones simuladas y 4 veces más ruido que música: calzó solo ~7 % de los códigos… y acertó 60/60.

Publicación: Instagram Reel 9-dic 11:00 y YouTube Short 9-dic 16:00 (America/Santiago).

QC: 1080×1920, 60 fps, H.264 + AAC 48 kHz, 58,4 s; −14,5 LUFS, pico −2,3 dBFS; hoja de cuadros cada 3 s revisada.
