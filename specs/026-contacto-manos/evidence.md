# Contacto y movimiento en v0.20.50

Se compara [v0.20.49](https://github.com/CripterHack/distrito-cero/commit/c049a58be816dfc4bd6b38ede11de6aae2e10b7d) con el HTML de 13.908.476 bytes y SHA-256 `691dc02922014399593509386b57837c6e29082fc04aa3e169bc0ef67a122ba0`. Las animaciones se calculan en el [montaje de equipo](../../src/weapon-handling.js). Los modelos, los pesos de la piel y las partidas mantienen sus contratos.

## Qué mirar en el juego

- [Pistola y cargador](../../qa/reload-v02050/README.md). Seguir el meñique izquierdo durante la extracción y el índice al recuperar la guardia al 97 %. Al cambiar al fusil, comparar la palma con el anular derecho en los pasos 34 y 35.
- [Prismáticos](../../qa/optics-v02050/README.md). Mirar el borde del objetivo de tres cuartos y la muñeca de perfil. Al soltar, seguir el primer paso de la mano y el descenso de los codos. Se usan cámaras preparadas, tiempo controlado y WebGL 2 con SwiftShader.

## Qué mide cada ensayo

| Ensayo y reproducción | Cambio observado |
|---|---|
| [Piel y uñas frente al cargador](cargador.md) | En una recarga de 76 muestras, las que presentan penetración bajan de 11 a 0. Con la pieza en movimiento, la mayor separación distal pasa de 10,62 a 0,79 mm. |
| [Pieza inferior del arma larga](cargador.md) | Al pasar al fusil, subfusil o escopeta, las muestras con puntos de la izquierda dentro de esa pieza pasan de 22 a 0 de 27 por destino. |
| [Intersecciones de manos en Blender](malla.md) | De 372 posturas de Nómada, 14 presentaban cruces entre manos y ahora ninguna. Se comprueban por separado las 744 manos. |
| [Distancia a los tubos](prismaticos.md) | En seis ciclos, 9.000 de 9.000 mediciones distales quedan en el intervalo de 0 a menos de 2 mm. Antes lo cumplían 36. |
| [Brazos, puños y rostro](brazos.md) | En 72 posturas entre Nómada y Aurora se pasa de 52 cruces del instrumento con los puños y 18 con la cara a cero posturas con esos cruces. El ángulo máximo de muñeca baja de 79,10° a 77,78° en seis ciclos. |

Los conjuntos se solapan y no se suman. Una pequeña holgura respecto al cilindro de referencia puede ser mayor frente a la cara plana del tubo. Una prueba de vértices puede omitir el cruce entre dos aristas. Por eso se contrasta la distancia con el examen de los triángulos y las cámaras de juego.

## La cintura durante la recarga

Esta comprobación usa los [criterios de la unidad 024](../024-recarga-pistola/geometria.md) con las manos de v0.20.50. Se examinan el pantalón, la parte central de la chaqueta y, en el conjunto urbano, la camiseta. Además de detectar cruces de triángulos se busca si hay puntos ocultos entre las caras delantera y trasera de la ropa. Una mano completamente dentro del pantalón puede pasar inadvertida si sólo se buscan cruces.

| Serie de 42 fases por combinación | Muestras | Con cruce o puntos entre paños en cualquiera de las manos o el cargador |
|---|---:|---:|
| [Nómada y Aurora, complexiones de referencia y extremos, vista horizontal](cintura-nivel.json) | 1.512 | 0 |
| [Ambos perfiles con complexión +1 y mirada a −0,75 rad](cintura-abajo.json) | 504 | 0 |

Cada serie combina tres pesos de apuntado con dos posturas, de pie y en cuclillas. Los controles de cintura cubren una recarga completa con la pistola equipada. El paso a otra arma tiene un ensayo separado de la [trayectoria frente al cargador entrante](cargador.md).

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
salida=$(mktemp -d)
prueba=specs/024-recarga-pistola/verificar.py
blender -b -t 1 --python-exit-code 1 -P "$prueba" -- --sweep --out "$salida/cintura-nivel.json"
blender -b -t 1 --python-exit-code 1 -P "$prueba" -- --sweep --down --out "$salida/cintura-abajo.json"
```

## Regresiones

```sh
python3 build.py --check
node --test tests/pistol-magazine-fingers.test.cjs tests/pistol-magazine-return.test.cjs tests/pistol-reload-clearance.test.cjs
node --test tests/optics-contact.test.cjs tests/optics-wrist-motion.test.cjs tests/shoulder-motion.test.cjs
node --test --test-concurrency=3 tests/*.test.cjs
python3 tools/export_contact.py
python3 tests/contact_exports.test.py
python3 tests/release_build.test.py
```

Las pruebas específicas reproducen la separación de los dedos en la versión anterior. Al corregirla se detectaron tres problemas adicionales. La muñeca se flexionaba en exceso al inclinar la vista, el pulgar izquierdo rozaba el cargador al pasar al revólver y la mano atravesaba la caja inferior del arma larga. Los tres tienen regresiones independientes. Los informes enlazados incluyen los medidores, los resultados por versión y las instrucciones de reproducción.

## Qué queda por evaluar

El gesto eleva más los brazos y concentra hasta 16,28° de giro de mano en el primer paso al soltar el apuntado horizontal. El desplazamiento máximo del codo alcanza 44,83 mm en un paso a 60 Hz. La extensión local de las aristas junto al pulgar con prismáticos sube de 1,029 a 2,812 mm. Revisar estos cambios al ajustar la velocidad, los oculares y las poses en marcha. Las capturas no acreditan rendimiento en GPU física ni aceptación artística del reparto completo. [Tareas pendientes](tasks.md)
