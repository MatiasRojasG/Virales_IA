# Propuestas · 17 dic 2026 (jueves)

Tendencias (`tools/tendencias_decalogo.py --dias 30`, mediana top-10 de Shorts): autos y movilidad 5,43 M · robótica 2,74 M · día a día 1,51 M · energía 0,85 M · ciberseguridad 0,69 M · IA aplicada 0,31 M · medicina y salud 0,25 M · espacio 0,22 M.
Ayer (tec26): autos y movilidad → hoy no se repite esa categoría. Carrusel: el último fue el 15-dic → hoy corresponde (día por medio).

## A · ROBÓTICA — «¿Cómo te copia un robot en tiempo real?» (puntos clave, ángulos y un controlador de equilibrio entrenado en simulación) ✅ ELEGIDA (tec27_robot_te_copia)
- **Tendencia:** robótica, 2.ª categoría del mes (mediana 2,74 M): «This Mocap Actress Can Control 6 Robots at Once» 3,4 M; «This Robot Copied EVERY Move Speed Made» 2,0 M; «IShowSpeed KICKS a Chinese Robot» 17,5 M.
- **Gancho (cuadro 0):** una persona levanta el brazo y el robot de al lado lo levanta con ella. ¿Cómo sabe qué hacer?
- **Escenas:** una cámara mira → una IA marca hombros, codos y rodillas y arma el esqueleto (25 veces por segundo en HumanPlus) → el robot tiene brazos más cortos: si apunta al punto exacto de la mano, no llega → copia ángulos, no posiciones (codo a 90° → codo a 90°) → las piernas: si copia sin pensar, se cae → cerebro de equilibrio entrenado en simulación con ≈ 40 h de movimiento humano → mientras imita, aprende: con hasta 40 ejemplos dobla un polerón solo (investigación) → vuelta al inicio (loop).
- **Fuentes:** Fu et al. (Stanford), HumanPlus, CoRL 2024 (arXiv 2406.10454); He et al. (Carnegie Mellon), H2O (IROS 2024) y OmniH2O (CoRL 2024).
- **Puntaje:** tracción 9 · gancho 8 · interés general 8 · potencial visual 10 · fuentes 9 = **44**

## B · DÍA A DÍA — «¿Cómo se dobla una pantalla sin romperse?» (vidrio ultradelgado y bisagra)
- **Tendencia:** «Encontrei um iPhone dobrável no lixo!» 2,44 M; día a día mediana 1,51 M.
- **Gancho:** doblas el celular por la mitad… y la pantalla no se raja.
- **Escenas:** el vidrio normal se quiebra al curvarse → mientras más delgado, más se dobla → vidrio de décimas de milímetro + plástico protector → la bisagra deja un radio mínimo (gota) → por eso se nota el pliegue.
- **Fuentes:** Samsung Display (UTG), Corning; reseñas técnicas.
- **Puntaje:** tracción 7 · gancho 8 · interés 8 · visual 8 · fuentes 6 = **37**

## C · ENERGÍA — «¿Cómo graba toda la noche una cámara solar sin cables?»
- **Tendencia:** «Câmera Wifi Solar» 2,66 M; «Câmera Solar EKAZA» 2,65 M.
- **Gancho:** una cámara en un poste, sin cables, grabando de noche.
- **Escenas:** panel de día → batería → de noche duerme → sensor de calor (PIR) la despierta → graba segundos → balance del día.
- **Fuentes:** fichas técnicas de fabricantes; principio PIR.
- **Puntaje:** tracción 8 · gancho 7 · interés 8 · visual 8 · fuentes 6 = **37**

**Elección automática:** A (44 puntos). Robótica es la categoría con más vistas que no se usó ayer; los videos de robots que imitan a personas son de lo más visto del mes, el mecanismo (puntos → ángulos → equilibrio) se dibuja paso a paso y las cifras vienen de artículos revisados por pares (Stanford, CMU). Se aclara en la voz que aún es investigación.
