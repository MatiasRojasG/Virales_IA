# tec11 · ¿Por qué una foto tuya no desbloquea tu iPhone?

Reel de stheq.ia (motion graphics dibujados por código), 55,2 s, publicado el 1-dic-2026 (re-render con la fecha del día), 1080×1920, 60 fps. Categoría: día a día.

## Fuentes
- Apple Support, «About Face ID advanced technology» — https://support.apple.com/102381 · proyecta y analiza miles de puntos invisibles para crear un mapa de profundidad de la cara y capta una imagen infrarroja; «Face ID always requires depth information, which isn't found in print or 2D digital photographs»; funciona en interiores, exteriores e incluso a oscuras total; «attention-aware», reconoce si los ojos están abiertos; probabilidad de que una persona al azar lo desbloquee: menos de 1 en 1 000 000 (con una apariencia registrada); más alta con gemelos y hermanos parecidos y con menores de 13 años.
- Apple Platform Security Guide, «Biometric security» — https://support.apple.com/guide/security/sec067eb0c9e · «projects and reads thousands of infrared dots to form a depth map of the face along with a 2D infrared image»; verifica que los ojos estén abiertos y la atención dirigida al dispositivo.
- «Luz estructurada»: nombre genérico de proyectar un patrón conocido y medir su deformación (Apple no usa el término en esas páginas).

## Escenas
1. Gancho: una foto de la cara frente al celular → candado rojo; entra la cara real → abre; «?».
2. Foto y cara lado a lado («≈»); sus perfiles: la foto es una línea, la cara tiene relieve.
3. Luz infrarroja desde arriba de la pantalla: grilla de puntos que crece sobre la cara.
4. Zoom a la nariz: cada punto se corre respecto de su lugar de referencia; la cámara infrarroja lo lee; los puntos toman brillo según la distancia (cerca/lejos).
5. Queda solo la nube de puntos y gira: «3D»; el candado abre.
6. La nube de la foto: al girar, es un plano → «profundidad: 0», ✗.
7. A oscuras los puntos siguen; ojos cerrados → no abre; abiertos → abre.
8. «menos de 1 en 1 000 000» (grilla de puntos con uno rojo); gemelos → «más probable».
9. «luz estructurada». Cierre: «relieve», la nube gira y la foto vuelve delante (empalme con el cuadro 0).

## Simplificaciones
- La cara es genérica y su relieve es un modelo propio (elipsoide + nariz, cuencas, labios, mentón) calculado con NumPy.
- Los puntos se dibujan en grilla regular (el patrón real es pseudoaleatorio) y el corrimiento se exagera para que se vea.
- La revisión de atención se puede desactivar en Ajustes; la narración dice «revisa que tengas los ojos abiertos» porque es el comportamiento por defecto.

## Control de calidad
- ffprobe: h264 1080×1920 60 fps, AAC 48 kHz, 55,18 s. Loudness −14,4 LUFS, pico −2,5 dBFS.
- Hoja de cuadros cada 3 s revisada: sin solapamientos ni pantallas vacías; contenido dentro de 480–1300; último cuadro empalma con el primero.
- Voz: es-CL-CatalinaNeural (+15 %, −10 Hz). No se puede escuchar: verificado por métricas (duración por bloque y pausas).

## Texto para publicar
¿Por qué una foto tuya no desbloquea tu iPhone? 📱

Porque Face ID no mira cómo te ves: mide tu forma. Una luz infrarroja invisible lanza miles de puntos sobre tu cara, una cámara infrarroja mide cuánto se corre cada uno y arma un mapa en 3D. Una foto es plana: profundidad cero. Por eso también funciona a oscuras y revisa que tengas los ojos abiertos. Según Apple, que un desconocido lo desbloquee es menos probable que 1 en 1 000 000 (con gemelos o hermanos parecidos, es más probable).

¿Lo usas o prefieres la clave? 👇
Guárdalo para no olvidarlo.

Fuentes: Apple Support, «About Face ID advanced technology»; Apple Platform Security Guide, «Biometric security».
Animación: stheq.ia (sin fotos de terceros).

#stheqia #faceid #iphone #tecnologia #ciberseguridad #ciencia #apple
