# tec12 · ¿Por qué tus paneles se apagan en un corte de luz? (protección anti-isla)

**Categoría:** energía · **Duración:** 59,9 s · 1080×1920, 60 fps, H.264 + AAC 48 kHz · −14,5 LUFS, pico −2,5 dBTP.

Animación dibujada por código (`reelforge/`), sin fotos de terceros. Voz: Edge TTS `es-CL-CatalinaNeural`.

## Historia
Se corta la luz en el barrio: hay sol, hay paneles… y la casa queda a oscuras → ¿por qué se apagan justo cuando más
se necesitan? → no es una falla, es a propósito → los paneles comparten el cable con los vecinos y en un corte alguien
sale a repararlo → si siguieran enviando energía, ese cable tendría corriente y podría electrocutar al técnico →
el inversor copia el ritmo de la red (50 veces por segundo) → si la red desaparece, el ritmo se desordena, lo nota y
se apaga → las normas le dan como máximo 2 s → protección anti-isla → con batería e interruptor que separa la casa,
sí puede ser una isla sin peligro → cierre: «para que el cable que alguien repara siga apagado» (loop al cuadro 0).

## Fuentes
- IEEE Std 1547-2018, cláusula 8.1 (isla no intencional): detectar la isla y dejar de energizar la red en ≤ 2 s.
  Resumen: NREL, «IEEE 1547-2018 Unintentional Islanding Requirements» (nrel.gov/docs/fy22osti/77782.pdf).
- IEC 62116 (ensayo anti-isla de inversores conectados a la red): mismo límite de 2 s; la piden las normas técnicas de
  generación distribuida en Chile y otros países.
- NEC (EE. UU.), art. 690/705: el inversor interactivo debe desconectarse al perder la tensión de la red y seguir
  desconectado hasta que vuelva.
- Bloomberg, «Californians Learning That Solar Panels Don't Work in Blackouts» (10-oct-2019); CapRadio (2019): la
  mayoría de los techos solares se apagan en los cortes por seguridad y para tener luz hace falta batería.

## Simplificaciones
- «La corriente va y vuelve 50 veces por segundo» = 50 Hz (Chile y gran parte del mundo; 60 Hz en EE. UU. y México).
- «El ritmo se desordena» resume la deriva de frecuencia y tensión que detectan los métodos pasivos y activos.
- El «interruptor que separa tu casa» es el dispositivo de transferencia / de interconexión de microred del sistema
  de respaldo. Algunos inversores ofrecen una toma de emergencia limitada sin batería; no se menciona.
- Las ondas del recuadro son esquemáticas (no a escala de tiempo).

## Tendencia (solo el tema)
`tools/tendencias_decalogo.py` (30 días): energía 0,49 M de mediana top 10; «Si se va la luz, tus paneles solares
también se apagan, aunque haya sol» 4,2 M vistas.

## Publicación
Instagram Reel 10:00 y YouTube Short 16:00 (2-dic-2026, America/Santiago; mejores horas de Metricool).

## Texto para publicar
Se corta la luz, hay sol, tienes paneles… y tu casa queda a oscuras. ¿Por qué? ☀️🔌

No es una falla: es a propósito. Tus paneles comparten el cable con tus vecinos, y en un corte alguien sale a
repararlo. Si siguieran enviando energía, ese cable tendría corriente. Por eso el inversor vigila el ritmo de la red
y, si desaparece, se apaga: las normas (IEEE 1547, IEC 62116) le dan como máximo 2 segundos. Se llama protección
anti-isla. Para tener luz igual hace falta una batería y un interruptor que separe tu casa de la red.

¿Tienes paneles en tu casa? 👇
Guárdalo para no olvidarlo.

Fuentes: IEEE Std 1547-2018 (resumen de NREL, 2022); IEC 62116; Bloomberg (2019).
Animación: stheq.ia (sin fotos de terceros).

#stheqia #energiasolar #panelessolares #energia #tecnologia #ciencia #electricidad
