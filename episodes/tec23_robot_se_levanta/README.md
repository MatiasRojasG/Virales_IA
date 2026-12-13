# tec23 · ¿Cómo se levanta solo un robot? (stheq.ia)

Reel de 59,6 s, 1080×1920, 60 fps, hecho con motion graphics dibujados por código (`reelforge/`). La voz es es-CL-CatalinaNeural.

## Historia
Un humanoide se cae de espaldas y nadie lo ayuda. Para levantarse, todo su cuerpo toca el suelo, y una receta fija falla apenas cae un poco distinto. Por eso aprende a prueba y error en una simulación, donde cada avance se premia.

Dos equipos lo resolvieron de forma distinta:
- **HoST:** una «mano invisible» lo tira hacia arriba y lo va soltando a medida que aprende.
- **HumanUP:** primero encuentra cualquier forma de pararse, aunque sea brusca, y después la repite más lento y suave.

Con un robot real, HumanUP se levantó en 78 de cada 100 intentos y el control de fábrica en 42. El cierre responde al gancho: se cayó muchísimas veces donde no duele, en una simulación. El último cuadro vuelve a la pose del primero, así que el video empalma en loop.

## Fuentes
- Tao Huang, Junli Ren, Huayi Wang et al., «Learning Humanoid Standing-up Control across Diverse Postures» (HoST), RSS 2025 (finalista a mejor paper de sistemas), arXiv 2502.08378, y su repositorio oficial (OpenRobotLab/HoST).
  - Aprende por refuerzo en simulación y se despliega en un Unitree G1.
  - En el entrenamiento se aplica una fuerza vertical hacia arriba que disminuye a medida que el robot logra sostener la altura (el repositorio sugiere ≈ 60 % de su peso).
  - La fuerza se retira al desplegarlo en el robot real.
- Xialin He, Runpei Dong, Zixuan Chen y Saurabh Gupta (UIUC / Simon Fraser), «Learning Getting-Up Policies for Real-World Humanoid Robots» (HumanUP), RSS 2025, arXiv 2502.12152.
  - Tiene dos etapas: la I descubre una trayectoria para pararse (rápida y brusca) y la II imita una versión más lenta de esa trayectoria, con más regularización.
  - En el G1 real logró un 78,3 % de éxito, contra un 41,7 % del controlador del fabricante (TechXplore, feb 2025; página del proyecto humanoid-getup.github.io).
- Tendencia: robótica, mediana top-10 de 2,3 M de vistas en Shorts de 30 días. Inspiración temática: «Somnia Robotics … humanoid robot rolling from its stomach» (1,48 M). No se copió nada.

## Simplificaciones (honestidad)
- El robot es un dibujo 2D de perfil, no un modelo del G1. Las poses para levantarse son ilustrativas.
- En la narración, «78 de cada 100» y «42» redondean 78,3 % y 41,7 %.
- La cuadrícula de 9 robots representa la simulación. Las simulaciones reales usan muchos más robots en paralelo, pero no se da una cifra.
- La «mano invisible» (HoST) y los dos pasos (HumanUP) vienen de dos estudios distintos, y así lo dice la voz («un equipo… otro equipo»). La cifra del robot real corresponde a HumanUP.

## Control de calidad
- ffprobe: h264 1080×1920 a 60 fps, AAC a 48 kHz, 59,6 s.
- Sonoridad: −14,4 LUFS integrados, pico −2,3 dBFS.
- Hoja de cuadros cada 3 s revisada.
- No puedo escuchar el audio, así que el ritmo se verificó con métricas: ≈ 160 palabras en 59,6 s, con pausas de 0,2–0,8 s.

## Texto para publicar
Un robot humanoide se cae de espaldas. Nadie lo ayuda. ¿Cómo se levanta solo? 🤖

Aprende a prueba y error en una simulación. Un equipo le puso una «mano invisible» que lo tira hacia arriba y lo va soltando. Otro le enseñó primero cualquier forma de pararse y después a hacerlo lento y suave. En un robot real, ese método lo levantó en 78 de cada 100 intentos; el control de fábrica, en 42 (HumanUP, UIUC, RSS 2025).

¿Le confiarías tu casa a un robot que se puede caer? 👇
Guárdalo para no olvidarlo.

Fuentes: He et al., «Learning Getting-Up Policies for Real-World Humanoid Robots» (RSS 2025); Huang et al., «Learning Humanoid Standing-up Control across Diverse Postures» (RSS 2025).
Animación original de stheq.ia.

#stheqia #robotica #robots #humanoides #inteligenciaartificial #tecnologia #ciencia
