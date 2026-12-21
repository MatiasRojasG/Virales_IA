# Propuestas · 21 dic 2026 (lunes)

Tendencias (`tools/tendencias_decalogo.py --dias 30`, mediana top-10 de Shorts): autos y movilidad 5,81 M · robótica 4,16 M · día a día 1,09 M · energía 0,74 M · IA aplicada 0,61 M · ciberseguridad 0,51 M · medicina y salud 0,24 M · espacio 0,11 M.
`tools/tendencias.py --amplio`: siguen dominando los videos de humor con ChatGPT (22,5 M «chatgpt gone wrong series»).
Ayer (tec30): robótica → hoy no se repite. Autos y movilidad ya tiene muchos episodios recientes (tec07, tec09, tec13, tec15, tec18, tec22, tec26, tec29). Carrusel: el último fue el 19-dic → hoy corresponde (`carruseles/2026-12-21_noticias/`, 10:00).

## A · DÍA A DÍA — «¿Por qué el GPS te pone en la vereda de enfrente?» (señales rebotadas en edificios) ✅ ELEGIDA (tec31_gps_vereda)
- **Tendencia:** día a día, mediana 1,09 M («Já imaginou chamar um carro que dirige sozinho?» 2,4 M; «Encontrei um iPhone dobrável no lixo!» 2,6 M); apps de transporte y autos sin chofer en el top de autos («Dubai's FIRST autonomous taxi» 8,8 M).
- **Gancho (cuadro 0):** pides un auto y el mapa te dibuja en la vereda de enfrente; el auto se detiene al otro lado.
- **Escenas:** satélites a 20.200 km mandan su hora → tiempo = distancia → círculos que se cruzan → a cielo abierto ≈ 5 m → en la ciudad los edificios tapan y la señal rebota → el rebote llega tarde = «más lejos» → simulación propia (NumPy): 3 rebotes de +21–25 m cruzan el cálculo ≈ 20 m → sin rebotes vuelve → Android usa modelos 3D (−75 % de casos de vereda equivocada) → loop.
- **Fuentes:** GPS.gov «GPS Accuracy» (≈ 4,9 m a cielo abierto; peor cerca de edificios; multitrayecto); Android Developers Blog, F. van Diggelen, «Improving urban GPS accuracy for your app» (7-dic-2020): vereda equivocada, 3D mapping aided corrections, −75 % aprox.; experimento propio `episodes/tec31_gps_vereda/experiment.py`.
- **Puntaje:** tracción 7 · gancho 10 · interés general 10 · potencial visual 9 · fuentes 9 = **45**

## B · CIBERSEGURIDAD — «¿Cómo clonan tu voz con unos segundos de audio?» (y la palabra clave familiar)
- **Tendencia:** ciberseguridad 0,51 M (máx. 5,1 M); IA que imita personas en el top de IA.
- **Gancho:** te llama tu mamá pidiendo plata… pero no es ella.
- **Fuentes:** FBI IC3, aviso público de dic-2024 (voz clonada; acordar una palabra secreta); FTC (estafas con voz clonada).
- **Puntaje:** tracción 7 · gancho 9 · interés 9 · visual 6 · fuentes 9 = **40**

## C · ENERGÍA — «¿Por qué los paneles solares rinden menos cuando hace más calor?» (coeficiente de temperatura)
- **Tendencia:** energía 0,74 M («Amazing Solar Invention…» 2,5 M).
- **Gancho:** el día más caluroso del verano… y tus paneles producen menos.
- **Fuentes:** NREL; fichas técnicas de fabricantes (≈ −0,3 a −0,4 % por °C sobre 25 °C).
- **Puntaje:** tracción 6 · gancho 8 · interés 7 · visual 8 · fuentes 9 = **38**

**Elección automática:** A (45 puntos). Le pasa a casi todos (apps de transporte, delivery, mapas), el gancho es inmediato y el mecanismo —tiempo de viaje → distancia → rebote = llega tarde = parece más lejos— se dibuja paso a paso y se demuestra con una simulación real ejecutada en el repo. Las fuentes son primarias (GPS.gov y el equipo de Android de Google).
