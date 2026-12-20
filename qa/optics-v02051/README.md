# Manos y codos al mover los prismáticos

[Movimiento y contacto](../../specs/027-movimiento-prismaticos/README.md) · [Resultados de las capturas](mediciones.json) · [Galería de la entrega anterior](../optics-v02050/README.md)

Las dos columnas comparan [v0.20.50](https://github.com/CripterHack/distrito-cero/commit/81dbc2343d072bb715d81a94c8851a30e48fff27) a la izquierda y v0.20.51 a la derecha. En cada par coinciden el personaje, su ropa, la luz, el tiempo de simulación y la cámara. Se preparan las posturas en el motor del juego con WebGL 2 y SwiftShader. La cámara de diagnóstico se mantiene fuera de la vista de observación para poder ver los brazos en el ascenso.

## Nómada baja los prismáticos

![Ocho instantes al soltar el apuntado con Nómada de pie](bajar.webp)

En v0.20.50, la mano izquierda de Nómada giraba 16,174° al soltar el apuntado y 6,458° en el paso siguiente. A partir del tercero apenas variaba su dirección. En v0.20.51 se reparte el giro a lo largo de la bajada. Los cinco primeros desplazamientos angulares son 6,026°, 6,138°, 5,102°, 3,498° y 1,693°. La mano sigue abrazando el tubo mientras desciende el codo.

Este ensayo parte directamente del peso 1. En los [ciclos completos](../../specs/027-movimiento-prismaticos/README.md) el personaje llega al momento de soltar después de mantener el botón de apuntar y el peso de partida queda ligeramente por debajo de 1. Se pueden observar diferencias pequeñas entre ambos ensayos.

## Aurora levanta los prismáticos en cuclillas

![Ocho instantes al activar el apuntado con Aurora agachada y mirando hacia abajo](subir.webp)

Con la mirada inclinada a −0,75 radianes el antebrazo de Aurora arranca en una posición más alta. En el tercer paso, el desplazamiento del codo izquierdo baja de 44,679 a 34,217 mm. El primer paso es algo mayor, de 39,063 a 40,439 mm. En el derecho, el máximo de los cinco primeros pasos baja de 44,968 a 40,562 mm. El cambio de dirección de la mano izquierda se mantiene entre 1,37° y 2,97° en estos cinco pasos de ambas versiones.

En los dos gestos se guardan los pasos 0, 1, 2, 3, 4, 5, 9 y 18. Los cinco primeros intervalos son consecutivos. Después se muestra la distancia directa entre los extremos de cuatro y nueve pasos. Una distancia puede aumentar por la longitud del intervalo. Para juzgar la rapidez inicial conviene comparar el mismo paso de ambos lados. Cada paso de 1/60 s dura 125 ms en la animación y hay una pausa al comienzo y al final.

## Encuentro de ojos y oculares

![Vista lateral de los dos perfiles al mirar al frente](perfil.webp)

![Vista alta del mismo gesto para comprobar la separación lateral de los oculares](alto.webp)

En la toma alta, los aros quedan más cerca del centro del rostro y se distinguen los dos apoyos exteriores de las manos. El desvío izquierdo baja de 27,731 a 0,039 mm y el derecho de 33,062 a 0,044 mm. La cámara lateral deja ver que se conserva una separación longitudinal de 35,841 y 34,160 mm, respectivamente. Parte del anular izquierdo se sale del encuadre de perfil en la nueva versión. La vista desde arriba permite revisar el agarre completo.

Las dos perspectivas usan exactamente el mismo gesto de observación, de pie y con inclinación horizontal. El desvío es la distancia perpendicular desde el centro de referencia de la pupila al eje del ocular de ese lado. La profundidad mide la separación entre la pupila y el centro de la abertura posterior del ocular a lo largo del eje, positiva cuando ese borde está por delante del ojo. La proyección de la manga puede ocultar parte del ojo. Estas mediciones localizan las dos superficies de referencia y no evalúan el campo visual ni las propiedades de una lente.

## Control de la comparación

- El [capturador](movimiento.py) usa el [escenario anterior](../optics-v02050/capturar.py) y los mismos perfiles. Al reconstruir cada instante parte de la postura inicial, avanza el controlador de equipo a 60 Hz hasta el paso indicado y luego dibuja el personaje. Se conserva el cambio gradual del peso de apuntado del juego. El escenario mantiene al personaje quieto y reinicia el seguimiento antes de cada toma.
- El [comparador](medicion.py) verifica las huellas de las imágenes, las 49 matrices por personaje, el reloj, la apariencia, los contactos de palma y una muestra de control del fondo. Los siete instantes del descenso compartidos con la [galería de v0.20.50](../optics-v02050/mediciones.json) conservan la misma paleta de huesos y el mismo reloj en la nueva captura de referencia, pese al cambio de encuadre. En `frames`, las listas de cada medición siguen el orden anterior y actual. `fromPrevious` separa las manos izquierda (`L`) y derecha (`R`). `handStepDeg` es el ángulo que barre la dirección muñeca–centro de palma entre las dos tomas. Excluye la torsión sobre esa dirección. `handRotationDeg` mide el giro completo del hueso de la mano. `elbowStepMm` y `wristStepMm` son distancias en el espacio del personaje.
- Se mide [cada ocular](oculares.cjs) desde la geometría del juego de su propia versión, con el [centro de la pupila ajustada](../../tests/helpers/optics-motion.cjs), el ajuste de longitud del cuello y la matriz de la cabeza. `ocular.L` y `ocular.R` incluyen las medidas por lado y por versión. `xyzMm` contiene las componentes del vector pupila–ocular en los ejes del instrumento.
- El [control de contacto](../optics-v02050/contacto.cjs) aplica la paleta a la piel y las uñas mediante cuaterniones duales. Comprueba 4.426 puntos por mano contra los [cilindros de referencia](../../tests/helpers/optics-contact.cjs) de la versión correspondiente. No se detectan puntos interiores en ninguna de las dos series. En las 200 mediciones de falanges distales por versión, el intervalo de distancias mínimas al tubo pasa de 0,746–0,951 a 0,739–0,978 mm. La medición incluye las partes fuera de cuadro. Los cilindros aproximan la superficie y dejan fuera los puentes centrales.
- Las [láminas](laminas.py) y animaciones se componen a partir de las capturas y se comprueban después de comprimirlas en WebP. El muestreo no cubre todos los instantes o apariencias, y no mide la cadencia del juego en una GPU física.

## Reproducción

Desde la raíz de v0.20.51 se necesitan Git, Python 3, NumPy, Pillow, DejaVu Sans, Node.js, Playwright y Chromium. El navegador y el controlador pueden cambiar los píxeles. Las comparaciones requieren el mismo entorno de captura para los dos HTML.

```sh
set -eu
python3 build.py --check
qa=qa/optics-v02051
base=$(mktemp -d)
mkdir "$base/v50"
git archive 81dbc2343d072bb715d81a94c8851a30e48fff27 src tests tools version.json index.html | tar -xf - -C "$base/v50"
export DC_QA_BROWSER=/usr/bin/chromium
python3 -B "$qa/movimiento.py" "$base/v50/index.html" "$base/antes"
python3 -B "$qa/movimiento.py" index.html "$base/despues"
python3 -B "$qa/laminas.py" "$base/v50" "$base/antes" "$base/despues" "$base/galeria"
```
