# El pelo durante la marcha y al cambiar de distancia

La secuencia sigue la partida guardada de Nómada en la acera del Mercado. El jugador avanza con la entrada de movimiento del juego. Se muestran ocho poses consecutivas separadas por una décima de segundo. Al final se detiene el reloj y la cámara gira otras seis veces alrededor de la cabeza en incrementos de 0,69 grados. Las dos versiones usan el mismo tinte castaño, la misma calle y la misma iluminación de día. La animación conserva los píxeles nativos de ambos recortes. En el giro se aprecia la nueva línea de la sien y el contorno más continuo de la coronilla. En la zona más oscura todavía se leen grupos de fibras.

![Marcha de Nómada y giro de cámara en las dos versiones](movimiento.webp)

## Qué comprueba la toma

En cada fotograma se lee el color de la calle dos veces. En la segunda lectura se apartan del pase de color la base del pelo y los mechones del personaje observado. Se conservan las sombras del actor y las demás instancias de esos mismos materiales. Un píxel visible de pelo tiene una diferencia superior a seis niveles sobre 255 en al menos un canal entre ambas lecturas.

La captura comprueba que las dos mallas llegan al pase de color y lee del búfer WebGL los pesos de todos sus vértices para los tres niveles de detalle. Nómada usa la malla próxima en todas las poses. Se registra la matriz del hueso de la cabeza y se mantiene idéntica entre cada fotograma y su lectura de control. La última pose de marcha y la primera del giro de cámara vuelven a dibujarse con el mismo encuadre y producen el mismo PNG.

Al avanzar, la cámara conserva la escala de la cabeza y deja ver la línea frontal y la coronilla de Nómada. En los ocho encuadres de v0.20.35 la superficie del peinado ocupa entre 10.763 y 11.070 píxeles. Las 38 imágenes de v0.20.34, incluidas sus lecturas de control, se repitieron en una segunda ejecución y dieron las mismas huellas SHA-256.

En el giro de cámara se pudo seguir la luminosidad en 9.604 píxeles interiores compartidos por todas las tomas de ambas versiones. Se excluyen dos píxeles de margen. Entre encuadres consecutivos, la proporción de muestras que cambia más de ocho niveles de luminancia sobre 255 pasa de 0,807 % a 0,647 %. La medición incluye el desplazamiento de la textura bajo la cámara y la respuesta del brillo al ángulo de observación. Se usa luma sobre los canales sRGB de la imagen final. [Huellas, pesos y mediciones](mediciones.json).

## Cambio de malla en la calle

En el reparto estándar se eligió un peatón de pelo corto de la semilla 1337. La toma lo coloca en el mismo tramo de acera, mantiene fija su pose y desplaza al jugador 4 cm alrededor del primer umbral de detalle y 6 cm alrededor del segundo. La cámara mantiene su posición en cada par de tomas. Los cambios de malla se deciden por la distancia al jugador con la histéresis normal de calidad alta.

En el salto de LOD0 a LOD1, a 19,2 m, el pelo ocupa 22 y 22 píxeles en el canvas de 504 × 408. Cambian de cobertura 2 píxeles. Entre LOD1 y LOD2, a 49,45 m, ocupa 8 y 8 píxeles, con 0 cambios de cobertura. La evaluación corresponde a estas distancias y a la cámara calibrada de Chromium con SwiftShader.

## Reproducción

Se necesitan Chromium con WebGL 2, Playwright, Pillow y NumPy. Desde la raíz de la candidata se pueden reconstruir ambas capturas y el montaje en carpetas nuevas.

```sh
mkdir -p artifacts/marcha-pelo
git show 973fb3e:index.html > artifacts/marcha-pelo/v34.html
export DC_QA_BROWSER=/usr/bin/chromium
python3 tools/qa/capture_groom_motion.py --html artifacts/marcha-pelo/v34.html --output artifacts/marcha-pelo/antes
python3 tools/qa/capture_groom_motion.py --html index.html --output artifacts/marcha-pelo/despues
python3 tools/qa/compare_groom_motion.py --before artifacts/marcha-pelo/antes --after artifacts/marcha-pelo/despues --output artifacts/marcha-pelo/lamina
```
