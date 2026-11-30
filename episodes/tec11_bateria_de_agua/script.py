"""Guion — «¿Cómo se guarda el sol para la noche?» (centrales de bombeo; metadato, no se muestra)

Fuentes:
- U.S. Department of Energy (Water Power Technologies Office), «Pumped Storage Hydropower» y «10 Reasons to Love
  Water Batteries» (energy.gov): cuando el sol o el viento producen más de lo que se necesita, esa energía sube agua
  a un embalse superior («carga» la batería de agua); al soltarla, el agua baja por turbinas y genera electricidad;
  «a good 80%» de lo que sube vuelve.
- U.S. Energy Information Administration, «Utility-scale batteries and pumped storage return about 80% of the
  electricity they store» (Today in Energy, 12-feb-2021): eficiencia de ida y vuelta mensual promedio de 79 % en las
  centrales de bombeo de EE. UU. (datos de 2019).
- International Hydropower Association (IHA), «The world's water battery: Pumped hydropower storage and the clean
  energy transition» (working paper, 2018/2019): el bombeo representa más del 94 % de la capacidad instalada de
  almacenamiento de energía del mundo. Cifra coherente con estudios recientes (> 90 %, Energy & Environmental
  Science, 2026). Se dice «más del 90 %» porque las baterías crecen rápido.
Simplificaciones: en muchas centrales la misma máquina hace de bomba y de turbina (se dibujan como una sola rueda
que gira en un sentido o en el otro); las centrales también se usan con energía del viento o de la red, no solo
solar; «de cada 10 vuelven unas 8» redondea el 79 % de la EIA.
"""
from reelforge.timeline import Beat, Ph
from reelforge import marca as M

EPISODE = {"num": 11, "slug": "tec11_bateria_de_agua", "title": "¿Cómo se guarda el sol para la noche?",
           "tag": "", "fecha": "30 NOV 2026"}
VOICE, RATE, PITCH = M.VOICE, M.RATE, M.PITCH
Q = M.Q; WOW = M.WOW; SLOW = M.SLOW

BEATS = [
    Beat("hook", [
        Ph("A mediodía, los paneles solares dan *más* electricidad de la que usamos.", pause=0.25),
        Ph("Y en la noche...", pause=0.35),
        Ph("*nada*.", pause=0.4, pitch=WOW),
        Ph("¿Cómo se guarda el *sol* para la noche?", pause=0.5, pitch=Q),
    ]),
    Beat("problema", [
        Ph("Una batería sirve para tu casa.", pause=0.2),
        Ph("Pero para una *ciudad* entera, durante horas,", pause=0.12),
        Ph("haría falta una batería *gigante*.", pause=0.55),
    ]),
    Beat("idea", [
        Ph("Una de las mejores respuestas...", pause=0.45),
        Ph("es un *cerro* con dos lagos.", pause=0.6, pitch=WOW),
    ]),
    Beat("cargar", [
        Ph("Cuando sobra energía,", pause=0.12),
        Ph("una *bomba* sube el agua al lago de *arriba*.", pause=0.4),
    ]),
    Beat("guardar", [
        Ph("Ahí queda, *quieta*, esperando.", pause=0.25),
        Ph("Es energía guardada en la *altura*.", pause=0.6),
    ]),
    Beat("bajar", [
        Ph("En la noche, se abre el paso.", pause=0.2),
        Ph("El agua *baja*, mueve una *turbina*...", pause=0.2),
        Ph("y vuelve a ser *electricidad*.", pause=0.7, pitch=WOW),
    ]),
    Beat("dato", [
        Ph("No es perfecta:", pause=0.2),
        Ph("de cada *10* que guardas, vuelven unas *8*.", pause=0.5, rate=SLOW),
    ]),
    Beat("nombre", [
        Ph("Se llama *central de bombeo*,", pause=0.15),
        Ph("y reúne más del *90%* de la capacidad del mundo para guardar electricidad.", pause=0.6, rate=SLOW),
    ]),
    Beat("cierre", [
        Ph("¿Cómo se guarda el sol?", pause=0.15, pitch=Q),
        Ph("Subes agua de *día*...", pause=0.15),
        Ph("y la dejas *caer* de noche.", pause=0.7),
    ]),
]
