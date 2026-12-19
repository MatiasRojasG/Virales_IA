# Propuestas · 19 dic 2026 (sábado)

Tendencias (`tools/tendencias_decalogo.py --dias 30`, mediana top-10 de Shorts): autos y movilidad 6,14 M · robótica 3,43 M · día a día 1,48 M · energía 0,71 M · IA aplicada 0,46 M · ciberseguridad 0,32 M · medicina y salud 0,23 M · espacio 0,06 M.
`tools/tendencias.py --amplio`: dominan los videos de humor con ChatGPT (22,5 M) y «ChatGPT can put shredded documents back together??» 8,8 M (ya usado en tec28).
Ayer (tec28): IA aplicada → hoy no se repite. Carrusel: el último fue el 17-dic → hoy corresponde (día por medio).

## A · AUTOS Y MOVILIDAD — «¿Cómo sabe el auto dónde está tu pista?» (cámara + contraste + corrección suave del volante) ✅ ELEGIDA (tec29_volante_solo)
- **Tendencia:** autos y movilidad, 1.ª categoría del mes (mediana 6,14 M): «Toyota Built a Self-Driving Car for 5-Year-Olds» 22,4 M; «Dubai’s first autonomous taxi» 7,6 M; «Self-Driving Car with My Mum» 5,7 M.
- **Gancho (cuadro 0):** desde arriba, el auto se corre hacia la línea segmentada (roja) y el volante se mueve solo.
- **Escenas:** cámara detrás del espejo → lo que ve son puntitos claros y oscuros → la clave es el contraste: fila por fila busca el salto de brillo → experimento propio (NumPy): los saltos se alinean en dos rectas (error < 1 px) → centro de la pista y «vas 40 cm corrido» → avisa y, si hace falta, gira suave → IIHS: con solo la alerta, −11 % de esos choques y −21 % con heridos → límites: línea borrada o vidrio sucio; manos en el volante → loop.
- **Fuentes:** IIHS (comunicado 23-ago-2017; Cicchino, Journal of Safety Research 2018); Transport Canada; manuales Honda (LKAS), Hyundai (LKA) y Ford (Lane-Keeping System); experimento propio `episodes/tec29_volante_solo/experiment.py`.
- **Puntaje:** tracción 9 · gancho 9 · interés general 9 · potencial visual 9 · fuentes 9 = **45**

## B · ROBÓTICA — «¿Cómo sabe el robot aspiradora que viene una escalera?» (sensores de desnivel infrarrojos)
- **Tendencia:** robótica 3,43 M de mediana («IShowSpeed… humanoid robots» 33 M; «¿Por qué este robot no agarra el lápiz?» 4,3 M).
- **Gancho:** el robot avanza hacia el borde de la escalera… y frena justo a tiempo.
- **Escenas:** debajo lleva emisores de luz infrarroja → si la luz no vuelve, hay vacío → por eso a veces le tiene miedo a una alfombra negra (absorbe la luz).
- **Fuentes:** páginas de soporte de iRobot y Roborock (sensores de desnivel; alfombras oscuras).
- **Puntaje:** tracción 7 · gancho 9 · interés 9 · visual 10 · fuentes 7 = **42**

## C · ENERGÍA — «¿Por qué los paneles solares rinden menos cuando hace más calor?» (coeficiente de temperatura)
- **Tendencia:** energía 0,71 M («Câmera Solar EKAZA» 2,65 M).
- **Gancho:** el día más caluroso del verano… y tus paneles producen menos.
- **Escenas:** la luz suelta electrones → el calor sube la agitación y baja el voltaje → cada grado sobre 25 °C resta una fracción de potencia (fichas técnicas).
- **Fuentes:** NREL; fichas técnicas de fabricantes (coeficiente de temperatura de potencia).
- **Puntaje:** tracción 6 · gancho 8 · interés 7 · visual 8 · fuentes 9 = **38**

**Elección automática:** A (45 puntos). Es la categoría con más vistas del mes, casi todos los autos nuevos traen la función y pocos saben cómo «ve» la línea. El mecanismo (contraste → saltos de brillo → dos rectas → centro) se dibuja paso a paso y se respalda con un experimento real ejecutado en el repo, más un dato del IIHS. Se aclara en la voz que es «un camino dibujado» y que el dato es de autos que solo avisan.
