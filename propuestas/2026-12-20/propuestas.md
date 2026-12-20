# Propuestas · 20 dic 2026 (domingo)

Tendencias (`tools/tendencias_decalogo.py --dias 30`, mediana top-10 de Shorts): autos y movilidad 5,72 M · robótica 3,43 M · día a día 1,16 M · energía 0,75 M · IA aplicada 0,50 M · ciberseguridad 0,40 M · medicina y salud 0,21 M · espacio 0,06 M.
`tools/tendencias.py --amplio`: dominan los videos de humor con ChatGPT (22,5 M «chatgpt gone wrong series»).
Ayer (tec29): autos y movilidad → hoy no se repite. Carrusel: el último fue el 19-dic → hoy no corresponde (día por medio; el próximo, el 21).

## A · ROBÓTICA — «¿Cómo sabe el robot aspiradora que viene una escalera?» (sensores de desnivel infrarrojos) ✅ ELEGIDA (tec30_robot_escalera)
- **Tendencia:** robótica, 2.ª categoría del mes (mediana 3,43 M): «¿Acaban de engañar al robot» 4,6 M; «¿Por qué este robot no agarra el lápiz?» 4,5 M; «IShowSpeed Gets SHOCKED by INSANE HUMANOID ROBOTS» 33,3 M.
- **Gancho (cuadro 0):** de lado, el robot avanza directo al borde de la escalera… y frena justo a tiempo.
- **Escenas:** debajo lleva sensores que miran al suelo → lanzan luz infrarroja que no vemos → si hay piso, rebota y vuelve; si hay vacío, casi no vuelve → regla: poca luz = vacío, retrocede → simulación propia (NumPy): al cruzar el borde la señal se desploma → giro: ¿y una alfombra negra? → lo negro se traga la luz: la señal cae bajo el umbral y el robot la esquiva sin limpiarla (lo reconocen Roborock y eufy) → límite: sensores sucios → loop.
- **Fuentes:** soporte de Roborock («Why does robot cleaner refuse to clean the dark carpet?»: las alfombras oscuras activan los sensores de desnivel); eufy (Anker), «Why Is RoboVac Not Suitable for Black Flooring or Carpet?» y «Do Robot Vacuums Fall Down Stairs?»; IEEE Spectrum, reseña del Roomba 980 (un ingeniero de iRobot explica que la alfombra negra absorbe el infrarrojo de los sensores de desnivel); ECOVACS, «Will Robot Vacuums Fall Down Stairs?»; experimento propio `episodes/tec30_robot_escalera/experiment.py`.
- **Puntaje:** tracción 8 · gancho 10 · interés general 9 · potencial visual 10 · fuentes 8 = **45**

## B · DÍA A DÍA — «¿Por qué el GPS te pone en la vereda de enfrente?» (rebotes de la señal en edificios)
- **Tendencia:** día a día 1,16 M de mediana («¿Los zapatos que ningún ladrón podría superar?» 5,1 M).
- **Gancho:** pides un auto y el mapa te dibuja al otro lado de la calle.
- **Escenas:** el teléfono mide cuánto tarda la señal de cada satélite → entre edificios la señal rebota y llega tarde → el cálculo te corre unos metros.
- **Fuentes:** GPS.gov (precisión de teléfonos ≈ 4,9 m a cielo abierto; peor cerca de edificios).
- **Puntaje:** tracción 7 · gancho 9 · interés 9 · visual 8 · fuentes 9 = **42**

## C · ENERGÍA — «¿Por qué los paneles solares rinden menos cuando hace más calor?» (coeficiente de temperatura)
- **Tendencia:** energía 0,75 M («Câmera Wifi Solar» 2,8 M).
- **Gancho:** el día más caluroso del verano… y tus paneles producen menos.
- **Escenas:** la luz suelta electrones → el calor baja el voltaje → cada grado sobre 25 °C resta una fracción de potencia (fichas técnicas).
- **Fuentes:** NREL; fichas técnicas de fabricantes.
- **Puntaje:** tracción 6 · gancho 8 · interés 7 · visual 8 · fuentes 9 = **38**

**Elección automática:** A (45 puntos). Es la categoría con más vistas del mes después de autos (que fue ayer), casi todos conocen los robots aspiradora y el gancho es visual e inmediato (el robot al borde de la escalera). El mecanismo (luz que sale → rebota o no vuelve → umbral) se dibuja de lado, paso a paso, con una simulación real ejecutada en el repo, y trae una sorpresa útil y confirmada por los fabricantes: la alfombra negra «parece» un precipicio.
