# Propuestas · 15 dic 2026 (martes)

Tendencias (`tools/tendencias_decalogo.py --dias 30`, mediana top-10 de Shorts): autos y movilidad 2,98 M · robótica 2,19 M · día a día 1,05 M · medicina y salud 0,74 M · energía 0,71 M · ciberseguridad 0,42 M · IA aplicada 0,33 M · espacio 0,22 M.
Búsqueda amplia (`tools/tendencias.py --amplio`): dominan los videos de humor con ChatGPT (22,4 M, 18,7 M, 13,1 M) y «¿es IA?» (8,7 M).
Ayer (tec24): IA aplicada → hoy no se repite esa categoría. Carrusel: el último fue el 13-dic → hoy corresponde (día por medio).
Autos y movilidad y robótica tienen más vistas, pero sus temas fuertes del mes (auto autónomo, lidar, humanoides que se levantan, taxis sin chofer) ya están en tec07, tec09, tec18, tec22 y tec23.

## A · MEDICINA Y SALUD — «¿Cómo sabe el oxímetro tu oxígeno sin pincharte?» ✅ ELEGIDA (tec25_oximetro)
- **Tendencia:** medicina y salud sube a 0,74 M de mediana (top: «Robotic heart surgery in India», 9,3 M). Propuesta tres veces (10, 14-dic) sin producirse.
- **Gancho (cuadro 0):** un dedo en la pinza y una pantalla en «--». Sin una gota de sangre: ¿cómo sabe tu oxígeno?
- **Escenas:** la sangre está bajo piel, uña y hueso → luz roja e infrarroja cruzan el dedo hasta un sensor → la sangre sin oxígeno se traga más roja; con oxígeno, más infrarroja → piel y hueso dan una señal fija; el pulso, un vaivén que es solo sangre → se comparan los dos vaivenes → 95–100 en una persona sana → límites: frío, esmalte, tono de piel (≈ 3 veces más oxígeno bajo no detectado en pacientes negros) → de vuelta al dedo, la luz late (loop).
- **Fuentes:** Jubran, Critical Care 2015 (y 1999); Cleveland Clinic; FDA (comunicación 2021, panel 2022, borrador de guía 2025); Sjoding et al., NEJM 2020.
- **Puntaje:** tracción 7 · gancho 8 · interés general 9 · potencial visual 9 · fuentes 10 = **43**

## B · AUTOS Y MOVILIDAD — «¿Cómo sabe el sensor de retroceso a cuántos centímetros está la pared?» (ultrasonido)
- **Tendencia:** autos y movilidad 2,98 M de mediana («Toyota Built a Self-Driving Car for 5-Year-Olds» 21,8 M).
- **Gancho:** el pitido que se acelera al retroceder. ¿Cómo sabe la distancia?
- **Escenas:** pulso de sonido que no oímos → eco → tiempo de ida y vuelta × velocidad del sonido → varios sensores triangulan → límites (lluvia, objetos delgados).
- **Fuentes:** fichas técnicas de Bosch/Valeo; física del sonido (343 m/s a 20 °C).
- **Puntaje:** tracción 9 · gancho 7 · interés 8 · visual 9 · fuentes 7 = **40**

## C · ENERGÍA — «¿Cómo graba toda la noche una cámara solar sin cables?»
- **Tendencia:** «Câmera Solar EKAZA» 2,63 M; «Câmera Wifi Solar» 2,40 M.
- **Gancho:** una cámara en un poste, sin cables, grabando de noche.
- **Escenas:** panel de día → batería → de noche duerme → sensor de calor la despierta → graba segundos → balance del día.
- **Fuentes:** fichas técnicas de fabricantes; principio PIR.
- **Puntaje:** tracción 8 · gancho 7 · interés 8 · visual 8 · fuentes 6 = **37**

**Elección automática:** A (43 puntos). Es un aparato que casi todos han usado (hospital, pandemia, relojes), el mecanismo se dibuja paso a paso (dos luces, dos sangres, el pulso que separa la sangre del resto) y las fuentes son de primer nivel (revisión en Critical Care, FDA, NEJM). Además incluye una limitación real e importante que se explica sin alarmismo.
