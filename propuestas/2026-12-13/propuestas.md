# Propuestas · 13 dic 2026 (domingo)

Tendencias (`tools/tendencias_decalogo.py --dias 30`, mediana top-10 de Shorts): autos y movilidad 2,77 M · robótica 2,32 M · día a día 0,90 M · energía 0,80 M · ciberseguridad 0,41 M · medicina 0,32 M · espacio 0,22 M · IA aplicada 0,16 M.
Ayer (tec22): autos y movilidad → hoy no se repite esa categoría.

## A · ROBÓTICA — «¿Cómo se levanta solo un robot humanoide después de caerse?» ✅ ELEGIDA (tec23_robot_se_levanta)
- **Tendencia:** robótica, mediana top-10 2,3 M; «Somnia Robotics … humanoid robot rolling from its stomach» 1,48 M; «Why Robots Suck At Hands» 3,1 M (30 días).
- **Gancho (cuadro 0):** un humanoide cayéndose de espaldas. «Nadie lo ayuda. ¿Cómo se levanta solo?»
- **Escenas:** caída → todo el cuerpo toca el suelo (puntos de contacto) → una receta fija falla si cae distinto → prueba y error en simulación con premio → «mano invisible» que lo tira hacia arriba y se va soltando (HoST) → dos pasos: brusco y luego lento y suave (HumanUP) → 78 vs 42 de cada 100 en un robot real → un robot que trabaja se cae y se levanta → cierre: se cayó muchísimas veces donde no duele (loop).
- **Fuentes:** Huang et al., «Learning Humanoid Standing-up Control across Diverse Postures» (HoST), RSS 2025, arXiv 2502.08378; He, Dong, Chen y Gupta (UIUC), «Learning Getting-Up Policies for Real-World Humanoid Robots» (HumanUP), RSS 2025, arXiv 2502.12152; TechXplore (feb 2025): 78,3 % vs 41,7 %.
- **Puntaje:** tracción 9 · gancho 9 · interés general 8 · potencial visual 9 · fuentes 9 = **44**

## B · ENERGÍA — «¿Cómo graba toda la noche una cámara solar sin cables?»
- **Tendencia:** «Câmera Solar EKAZA» 2,57 M; «Câmera Wifi Solar» 2,06 M; «Câmera de Segurança Solar» 1,43 M.
- **Gancho:** una cámara en un poste, sin cables, grabando de noche. ¿De dónde saca la energía?
- **Escenas:** panel de día → batería → de noche la cámara «duerme» → sensor de movimiento por calor (PIR) la despierta → graba solo segundos → balance de energía del día.
- **Fuentes:** fichas técnicas de fabricantes (Reolink, Eufy), principio PIR (fabricantes de sensores).
- **Puntaje:** tracción 8 · gancho 7 · interés 8 · visual 8 · fuentes 7 = **38**

## C · IA APLICADA — «¿Cómo se sabe si una foto la hizo una IA?»
- **Tendencia:** «Real vs AI Image!» 11,4 M; «Ustedes que dicen? Es IA?» 7,7 M.
- **Gancho:** dos fotos casi iguales: una es real. ¿Cuál?
- **Escenas:** detalles que fallan (manos, texto) ya no bastan → marcas de agua invisibles (SynthID) → credenciales de contenido (C2PA) → límites: se pueden borrar.
- **Fuentes:** Google DeepMind (SynthID), Coalición C2PA.
- **Puntaje:** tracción 8 · gancho 8 · interés 9 · visual 7 · fuentes 8 = **40**

**Elección automática:** A (44 puntos). Robótica es la categoría con más vistas fuera de la de ayer, el gancho es una escena física que cualquiera entiende (caerse y levantarse) y el mecanismo (aprender a prueba y error con ayuda que se retira) se puede dibujar paso a paso. Las fuentes son dos papers revisados de RSS 2025 con resultados en un robot real.
