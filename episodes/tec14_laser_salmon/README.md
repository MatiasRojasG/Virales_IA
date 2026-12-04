# tec14 · Robots con láser que les quitan los piojos a los salmones

Reel de stheq.ia (motion graphics, 59,9 s, 1080×1920, 60 fps). Categoría: **robótica**.
Elegido automáticamente el 4-dic-2026 (puntaje 45/50, ver `propuestas/2026-12-04/propuestas.md`).

## Fuentes
- Stingray Marine Solutions (Oslo): unidades submarinas con cámaras y reconocimiento de imágenes que detectan piojos de
  mar y disparan un pulso de láser (verde, 532 nm); disparan solo si dos cuadros seguidos confirman el piojo; el piojo
  absorbe la luz y las escamas la reflejan. Oficina Europea de Patentes (finalistas Premio Inventor Europeo 2019, Esben
  Beck); Laser Focus World; IEEE Spectrum.
- Instituto Veterinario de Noruega, *Norwegian Fish Health Report 2024* (2025): en la encuesta a veterinarios e
  inspectores, las lesiones tras el despiojado son la principal causa de mortalidad en el mar.
- Instituto Veterinario de Noruega: vigilancia de resistencia del piojo del salmón a los antiparasitarios.
- Worm, Bulla, Pettersen y Frenzl, *Aquaculture* 610 (2025) 742910: 845 centros noruegos (2023); con láser, la
  probabilidad semanal de tratamiento fue ≈ 50 % menor. Autores ligados a Stingray.
- Bui et al., *Preventive Veterinary Medicine* 181 (2020), «Salmon lice survive the straight shooter»: sin diferencia
  en la densidad de piojos móviles en 54 días (un solo centro; la empresa objeta el diseño).

## Simplificaciones
- «La mitad de tratamientos» = probabilidad semanal de tratamiento ≈ 50 % menor (estudio observacional).
- «Lavarlos con agua tibia o a presión» = despiojado térmico y mecánico. «≈ 1 cm» = hembra adulta.
- La luz real es verde; se dibuja en rojo por la paleta de la marca (la voz no nombra el color).
- Los sacos de huevos y el escudo del piojo están estilizados.

## Producción
- Voz: Edge TTS es-CL-CatalinaNeural (+15 %, −10 Hz). Música procedural; SFX (láser, burbujas) sintetizados en `scenes.py`.
- QC: 59,9 s, h264 + aac 48 kHz, −14,4 LUFS, pico −2,9 dBFS, máx. diferencia entre cuadros 3,96/255 (sin saltos).
- `python episodes/tec14_laser_salmon/build.py --stills` y `python episodes/tec14_laser_salmon/build.py`.

## Texto para publicar
Bajo el mar, un robot le dispara un láser a un salmón… y el salmón sigue nadando 🐟🔴

No apunta al pez: apunta al piojo de mar que se le pega a la piel. En Noruega, estos robots miran con cámaras,
reconocen al piojo y disparan un pulso de luz: el piojo, oscuro, la absorbe; las escamas, brillantes, la reflejan.
¿Funciona? Un estudio ligado a la empresa vio la mitad de tratamientos; otro independiente no vio diferencia en 54
días. Todavía se discute.

¿Te comerías un salmón despiojado con láser? 👇

Guárdalo para no olvidarlo.

Fuentes: Stingray Marine Solutions / Oficina Europea de Patentes (2019) · Instituto Veterinario de Noruega, Fish Health
Report 2024 · Worm et al., Aquaculture (2025) · Bui et al., Preventive Veterinary Medicine (2020)

#stheqia #robotica #tecnologia #salmon #acuicultura #inteligenciaartificial #laser
