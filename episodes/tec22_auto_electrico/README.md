# tec22 · ¿Por qué un auto eléctrico sale tan rápido?

Reel de stheq.ia (Instagram + YouTube Shorts), ≈52 s, motion graphics dibujados por código (`reelforge/`).
Categoría: **autos y movilidad**. Tendencia: «Toyota Built a Self-Driving Car for 5-Year-Olds» (20,3 M de vistas,
YouTube, 30 días); autos y movilidad es la categoría con más vistas (mediana top 10: 2,59 M). Solo se tomó el tema.
Elección automática: ver `propuestas/2026-12-12/propuestas.md` (45 puntos).

## Historia
Semáforo en verde: un auto eléctrico, sin ruido, sale primero. ¿Cómo, si ni siquiera ruge? → el motor a bencina
empuja con explosiones; detenido casi no tiene fuerza y necesita tomar vueltas → al llegar arriba cambia de marcha: un
instante sin empuje → el eléctrico empuja con imanes: apenas pasa la corriente aparece toda la fuerza, desde cero →
por eso le basta una marcha y empuja parejo → la prueba: dos autos de la misma potencia y peso, 0–100 km/h en 7,6 s
(bencina) y 6,2 s (eléctrico) → a más velocidad la ventaja se achica: manda la potencia → cierre: no era más fuerte;
empujó con todo desde el primer instante (vuelve el semáforo).

## Fuentes
- Mazda USA, «How Does EV Instant Torque Work?»: el motor eléctrico entrega su torque máximo desde 0 rpm; el de
  combustión debe subir de vueltas. https://www.mazdausa.com/resource-center/instant-torque
- Edmunds, «Do Electric Cars Have Transmissions?»: la mayoría usa una sola marcha (reducción fija) y llega así a su
  velocidad máxima. https://www.edmunds.com/electric-car/articles/do-electric-cars-have-transmissions.html
- Volkswagen UK, «Electric motors explained»: el campo magnético del estator mueve el rotor con imanes.
  https://www.volkswagen.co.uk/en/electric-and-hybrid/benefits-and-costs/discover-electric/electric-motors-explained.html
- **Experimento propio** (`experiment.py`, NumPy → `sim.json`): dos autos de 1700 kg y 150 kW. Eléctrico: fuerza
  máxima constante hasta la velocidad base y luego potencia constante, una marcha. Bencina: curva de torque típica
  (máximo ≈4500 rpm), 6 marchas, 0,35 s sin tracción por cambio, 0,4 s para subir de vueltas al partir. Ambos con
  límite de adherencia, aire y rodadura. Resultado 0–100 km/h: **6,16 s** (eléctrico) y **7,60 s** (bencina).

## Simplificaciones
- Los autos del experimento son modelos simplificados, no marcas ni autos reales; en la narración se presenta como
  «hicimos la prueba». Con otros parámetros (turbo, doble embrague, más adherencia) la diferencia cambia.
- En la escena de la carrera el tiempo está acelerado para calzar con la voz; los números son los del experimento.
- «Una sola marcha»: la mayoría de los eléctricos; algunos de alto rendimiento usan dos.
- El motor eléctrico dibujado (6 bobinas, un imán N/S) es un esquema.

## Créditos
Voz: Edge TTS es-CL-CatalinaNeural. Música y SFX procedurales (`reelforge/audio.py`). Sin fotos de terceros.

## Texto para publicar
Semáforo en verde… y el auto eléctrico, sin un ruido, sale primero. ¿Cómo? ⚡🚗

Un motor a bencina necesita tomar vueltas para tener fuerza y, además, se detiene un instante en cada cambio de
marcha. Un motor eléctrico empuja con imanes: entrega su fuerza máxima desde cero vueltas y le basta una sola marcha
(Mazda, Edmunds). En nuestra simulación, con la misma potencia y el mismo peso: 0 a 100 en 6,2 s el eléctrico y 7,6 s
el de bencina. A alta velocidad, la ventaja se achica.

¿Te ha pasado en un semáforo? 👇

Guárdalo para no olvidarlo.

Fuentes: Mazda USA, «How Does EV Instant Torque Work?» · Edmunds, «Do Electric Cars Have Transmissions?» ·
Volkswagen UK, «Electric motors explained» · simulación propia de stheq.ia.
Animación propia de stheq.ia.

#stheqia #autoselectricos #electromovilidad #autos #tecnologia #motor #ciencia

## Control de calidad
1080×1920, 60 fps, H.264 + AAC 48 kHz, 52,05 s; −14,5 LUFS, pico −2,4 dBTP; subtítulos alineados por palabra desde
la misma línea de tiempo de la voz. Hoja cada 3 s: `build/qc/hoja_3s.png`. Cifras en pantalla = `sim.json`.

## Publicación (Metricool, marca stheticIA)
- Commit del video: `16c7727fc0c5eb444428eb5ccbfb1f943f8a8621`.
- Instagram Reel: sábado 12-dic-2026, 10:00 (America/Santiago), post 465106175.
- YouTube Short: sábado 12-dic-2026, 16:00 (America/Santiago), post 465106230. Título: «¿Por qué un auto eléctrico sale tan rápido del semáforo? ⚡ #shorts».
- Sin carrusel de noticias hoy (el último es del 11-dic; día por medio).
