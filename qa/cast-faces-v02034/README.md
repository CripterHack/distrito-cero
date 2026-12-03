# Los rostros en la calle del Mercado

Trigo y Ébano comparten anatomía, peinado corto, iris Café y ropa urbana. La selección de piel es la única diferencia entre las dos apariencias del jugador. El residente se detiene en el extremo de su recorrido, a 1,12 m del jugador. Las cartas de ambos modelos proceden del renderizador de calle y conservan los píxeles del canvas a tamaño nativo.

| Vista | Escena |
| --- | --- |
| [Día](dia.webp) | Los tres rostros de frente con la luz habitual de la calle. |
| [Luz rasante](rasante.webp) | El sol del ensayo está a 12° sobre el horizonte. El mapa de sombras se vuelve a calcular con su nueva dirección. |
| [Noche](noche.webp) | La entrada de luz diurna baja de 0,83 a 0,055. Persisten el alumbrado y la iluminación ambiente del juego. |
| [Tres cuartos](tres-cuartos.webp) | La cámara diurna gira 35° alrededor de cada rostro en reposo. |
| [Ceja, párpado e iris](ojos.webp) | La cámara sigue a 0,84 m, sube 1,7 cm y cierra el campo de visión de 0,54 a 0,265 radianes. Cada recorte conserva sus 550 × 231 píxeles. |
| [Los dos actores en la acera](calle.webp) | Escala y siluetas desde una cámara común a 3,36 m. El residente está a la izquierda. |

## Qué se ve al acercar la cámara

En Trigo y Ébano las cejas dejan ver pequeñas separaciones en su arranque. El pómulo, el contorno de la boca y el entrecejo recuperan variación del pigmento de la piel. La óptica diurna permite distinguir el iris alrededor de la pupila. Las dos apariencias siguen compartiendo el mismo contorno facial.

En el residente ahora se leen el borde del párpado y parte del iris en la órbita que quedaba más oscura. La gran mancha triangular junto al lagrimal del lado derecho de la imagen se atenúa. En el detalle aún se ven un punto claro pequeño en esa unión y un borde claro en el extremo exterior de la ceja. El residente conserva cuencas más profundas que las del jugador.

La relación de luminancia de la banda ocular con la mejilla del residente cambia así al pasar de v0.20.33 a v0.20.34. La banda izquierda recupera luz en las tres tomas. La derecha pierde parte del exceso de brillo diurno.

| Iluminación | Ojo / mejilla de la izquierda | Ojo / mejilla de la derecha |
| --- | --- | --- |
| Día | 0,056 → 0,129 | 0,264 → 0,106 |
| Rasante | 0,060 → 0,133 | 0,180 → 0,165 |
| Noche | 0,057 → 0,124 | 0,343 → 0,110 |

## Cómo comparar las tomas

Se registran 16 imágenes por versión en Chromium con ANGLE/SwiftShader y WebGL2. El canvas mide 852 × 744 píxeles con la calidad alta del juego, la lluvia y el bloom a cero. El residente es `ped:38`, de la semilla 1337. Se conserva su pose y el reloj de simulación. La cámara se centra en la altura de cada rostro para igualar la distancia de lectura. El plano conjunto conserva la diferencia de estatura.

Al repetir la captura de v0.20.33 en otro contexto de Chromium, los dieciséis PNG volvieron a dar las mismas huellas. La comprobación exige que los dos HTML se capturen con los mismos perfiles, escenario, cámaras, poses y luces. Lee del programa WebGL la dirección de sol, doce luces de calle y la matriz de sombras. Comprueba también la presencia del jugador nativo y el nivel de detalle cercano del residente en el pase de color. En todos los retratos se comparan 48 × 48 píxeles de arquitectura como control de exposición y registro.

Las mediciones de luz proceden de la imagen final. Se convierten los canales de sRGB a lineal y se calcula Y con pesos 0,2126, 0,7152 y 0,0722. Cada franja ocular frontal incluye piel del párpado e iris. Se contrasta con la mejilla del mismo lado. Izquierda y derecha identifican los lados de la imagen. El registro conserva los rectángulos, los promedios, las coordenadas del reparto, la óptica y las huellas SHA-256 de cada PNG. [Mediciones y cámaras](mediciones.json).

## Comprobación del atlas en el HTML de entrega

Se volvieron a renderizar las dieciséis tomas con el HTML definitivo `a7bb0a34aaac6556e9c5264a758a9d1fe0da1265e1da723972a5839abf34be35`, después de aislar el muestreo de la textura de los ojos en las prendas del residente. Los quince recortes de rostro y contorno ocular coinciden píxel a píxel. En el canvas completo cambian 18 píxeles en `calle`. Las posiciones y colores se conservan en el registro. En el plano conjunto, once píxeles corresponden a la cintura del vaquero del residente y siete al borde del puño del lado derecho de la imagen. En la cintura, cuatro píxeles superan un cambio de 8 sobre 255. En el puño, el máximo es 1 sobre 255. Para reproducir el control anterior se puede pasar al capturador el HTML de `d2189ed` y contrastar las huellas de sus PNG. La comprobación del vaquero durante la marcha sigue un recorrido específico del residente. [Huellas y diferencias por fotograma](control-atlas.json) · [Prueba de marcha y de los dos niveles de detalle](../market-resident-eyes-v02034/README.md).

## Reproducción

Desde la revisión que incorporó v0.20.34, con Chromium, Playwright, Pillow y NumPy instalados, se puede repetir la comparación en carpetas nuevas.

```sh
mkdir -p artifacts/rostros
git show 1cedf25:index.html > artifacts/rostros/v02033.html
DC_QA_BROWSER=/usr/bin/chromium python3 tools/qa/capture_face_cast.py --html artifacts/rostros/v02033.html --output artifacts/rostros/antes
DC_QA_BROWSER=/usr/bin/chromium python3 tools/qa/capture_face_cast.py --html index.html --output artifacts/rostros/despues
python3 tools/qa/compare_face_cast.py --before artifacts/rostros/antes --after artifacts/rostros/despues --output artifacts/rostros/cartas
```
