# Propuestas · 18 dic 2026 (viernes)

Tendencias (`tools/tendencias_decalogo.py --dias 30`, mediana top-10 de Shorts): autos y movilidad 5,52 M · robótica 2,78 M · día a día 1,47 M · energía 0,73 M · ciberseguridad 0,70 M · IA aplicada 0,49 M · medicina y salud 0,32 M · espacio 0,22 M.
`tools/tendencias.py --amplio`: «ChatGPT can put shredded documents back together??» 8,6 M (16-dic).
Ayer (tec27): robótica → hoy no se repite. Carrusel: el último fue el 17-dic → hoy no corresponde (día por medio).

## A · IA APLICADA — «¿Se puede volver a armar una hoja triturada?» (comparar bordes) ✅ ELEGIDA (tec28_papel_triturado)
- **Tendencia:** «ChatGPT can put shredded documents back together??» 8,6 M en 2 días; IA aplicada mediana 0,49 M.
- **Gancho (cuadro 0):** una hoja «CONFIDENCIAL» entra a la trituradora y sale en tiras. ¿Se puede volver a armar?
- **Escenas:** las tiras caen desordenadas → con 20 tiras hay más de 2 trillones de órdenes (20!) → la pista: la cuchilla parte cada letra y la mitad queda en la tira vecina → el computador compara cada borde con todos y pone nota → une primero las parejas más seguras → experimento propio (NumPy): 20 tiras mezcladas, 19 de 19 uniones correctas → en 2011 DARPA retó a casi 9.000 equipos; ganó uno que combinó un programa con personas, en 33 días → por eso la trituradora de corte cruzado (papel picado) es más segura → la hoja vuelve a entrar (loop).
- **Fuentes:** DARPA Shredder Challenge 2011 (comunicado de DARPA; TechCrunch, ACM, Route Fifty); norma DIN 66399 (niveles P-2 tiras / P-4 corte cruzado, HSM y Fellowes); experimento propio `episodes/tec28_papel_triturado/experiment.py`.
- **Puntaje:** tracción 9 · gancho 9 · interés general 8 · potencial visual 10 · fuentes 8 = **44**

## B · DÍA A DÍA — «¿Por qué el GPS te pone en la vereda de enfrente?» (rebotes en edificios)
- **Tendencia:** día a día mediana 1,47 M; Google Maps/taxi autónomo en autos (Dubai 7,2 M).
- **Gancho:** el punto azul salta al otro lado de la calle entre edificios.
- **Escenas:** satélites → la señal mide distancia por tiempo → entre edificios la señal rebota y llega tarde → el celular cree que estás más lejos → mapas 3D corrigen.
- **Fuentes:** GPS.gov (precisión de celulares ≈ 4,9 m a cielo abierto); Google, «3D mapping aided GNSS» (Android, 2020).
- **Puntaje:** tracción 7 · gancho 9 · interés 9 · visual 9 · fuentes 9 = **43**

## C · CIBERSEGURIDAD — «¿Cómo clonan tu voz con unos segundos de audio?»
- **Tendencia:** «Nevel creates deepfake ad…» 2,4 M; ciberseguridad mediana 0,70 M.
- **Gancho:** te llama tu mamá pidiendo plata… pero no es ella.
- **Escenas:** la voz como huella → modelo que aprendió de miles de voces → con una muestra corta imita timbre → pregunta secreta familiar como defensa.
- **Fuentes:** Microsoft VALL-E (2023, muestra de 3 s); alertas de la FTC sobre estafas con voz clonada.
- **Puntaje:** tracción 6 · gancho 9 · interés 9 · visual 7 · fuentes 8 = **39**

**Elección automática:** A y B empatan casi (44 vs 43); gana A por puntaje y por tener la tendencia más vista (8,6 M en dos días). El mecanismo (bordes que encajan) se dibuja perfecto con tiras que se deslizan, y se respalda con un experimento real ejecutado en el repo (19/19 uniones correctas) más el concurso de DARPA. Se dice en la voz que es nuestra prueba y que el corte cruzado lo hace mucho más difícil.
