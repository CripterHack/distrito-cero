# v0.20.52 · Contacto de la mano izquierda al recargar

[Galería del juego](../../qa/reload-v02052/README.md) · [Recargas y cancelaciones en marcha](marcha.md) · [Mallas y prendas](superficies.md) · [Movimiento de los brazos](movimiento.json)

## De dónde venía la separación

En [v0.20.51](https://github.com/CripterHack/distrito-cero/commit/9c7e207659ffcafd6396ecf6eab6e273d3c8b021) la distancia mínima de todo el dedo podía dar un buen resultado con el nudillo cerca de la caja y la punta en el aire. En el subfusil, al 32 % de la recarga, la superficie distal del meñique quedaba a 7,05 mm. Al 11 % la propia palma entraba 13,86 mm en la pieza todavía asentada. El mismo sistema se usa en el fusil, el fusil de precisión, Gauss y EMP.

La [regresión de contacto](../../tests/long-magazine-fingers.test.cjs) separa las muestras de cada falange distal de las del resto de la mano. Se deforman la piel y las uñas con las matrices de la pose y los pesos de los vértices. Para cada vértice se calcula la distancia con signo a las caras del cargador en su propio sistema de coordenadas. El mínimo positivo indica separación, el negativo indica penetración. Se exige un mínimo de cada falange distal de 0 a menos de 1,5 mm durante el agarre y que toda la mano izquierda quede fuera de la caja en las muestras ensayadas.

## Cambios de postura

- Se corrigió la flexión de cada dedo de la mano izquierda. El meñique abre un poco la articulación de la base antes de doblar la intermedia. La palma se aparta 0,6 mm de la cara lateral. Estos ajustes se aplican al agarre de la caja larga en el [montaje de equipo](../../src/weapon-handling.js).
- La mano desciende al dejar el apoyo delantero y lo recupera desde abajo. Durante el giro, la palma pasa por el exterior de la arista. Las yemas ya están cerradas cuando empieza la extracción.
- Con Gauss y EMP se eleva y adelanta el conjunto. El movimiento tiene en cuenta las cuclillas y el alcance de los brazos.
- Al cancelar una recarga con una transición compatible, la mano mantiene el agarre hasta el último instante visible del cargador saliente. La animación devuelve la pieza aunque la simulación ya haya cancelado la recarga. La prueba cubre también una selección al 24, 26, 81 y 84 % y otra selección justo antes de cambiar el modelo visible.

Se conservan las reglas de disparo y munición, la duración de las recargas, los formatos de guardado, las prendas, las mallas de los personajes y del equipo y las opciones de personalización. El cambio de postura se calcula en el juego. El HTML autónomo crece 1.598 bytes.

## En marcha

En [diez recargas y doce cancelaciones a 60 Hz](marcha.md), las poses con algún vértice de la mano izquierda dentro del cargador visible pasan de 1.006 a 0 sobre 1.760. Se incluyen por separado los 1.424 pasos de las recargas completas, 164 con el equipo saliente y 172 con el entrante. La mayor profundidad en una recarga pasa de 24,44 mm a cero.

En los 746 pasos con la pieza desplazada las 3.730 mediciones de falanges distales quedaron entre 0,744 y 0,769 mm. Las 820 mediciones mientras se veía el equipo saliente también cumplieron el margen. La distancia corresponde al punto más próximo de cada superficie distal. El área de contacto y la presión de la yema quedan fuera del ensayo.

## Recargas sin desplazamiento

El [medidor de ambos brazos](movimiento.cjs) ejecuta cinco equipos en tres posturas a 60 Hz. De pie se mira al frente. En cuclillas se empieza a −0,30 o +0,30 rad. La entidad está trasladada y girada. Cada ciclo parte del equipo listo con una plaza de munición vacía y usa el reloj de `equipmentStep` hasta que el cargador vuelve a estar lleno. Se obtienen 2.121 pasos por versión. La rotación de la mano incluye la torsión de la muñeca.

| Máximo por paso en los 15 ciclos | v0.20.51 | v0.20.52 |
|---|---:|---:|
| Rotación de mano | 12,86° | 12,86° |
| Desplazamiento de la palma | 20,34 mm | 28,08 mm |
| Desplazamiento de la muñeca | 19,77 mm | 25,98 mm |
| Desplazamiento del codo | 22,35 mm | 36,10 mm |

El recorrido adicional para evitar la arista aumenta los desplazamientos máximos. Los tres máximos lineales de v0.20.52 se producen a la izquierda en el paso 100 del subfusil, al recuperar el apoyo en cuclillas con inclinación inicial de −0,30 rad. El error entre la palma y su objetivo quedó por debajo de 0,001 mm en estos ciclos. Conviene revisar ese paso a velocidad normal antes de seguir ajustando la curva.

## Cruces de superficies y límites

En las 560 poses del barrido principal de Blender, los cruces de la mano izquierda con el cargador pasan de 330 a 0, con el torso de 106 a 0 y con la cintura de 13 a 1. Las manos se mantienen separadas entre sí en las dos versiones. La izquierda aún cruza el cuerpo del equipo en 40 muestras.

Los cruces del cargador con los puños de las prendas bajan de 355 a 229. En Aurora aparecen 22 casos nuevos con Gauss y EMP al adelantar el conjunto. Durante el agarre cerrado, en Aurora aumentan de 79 a 85 y en Nómada bajan de 6 a 0. La mejora del recorrido respecto a la cintura deja pendiente revisar la tela del puño. En 220 poses adicionales junto a los extremos de la recarga, los cruces de la mano izquierda con el cargador bajan de 48 a 0. Con el cuerpo del equipo bajan de 216 a 96. El meñique aún requiere atención al 98 y 99 % de la animación. El total de poses donde la falange distal cruza el cuerpo baja de 132 a 88 y 16 de esos 88 casos son nuevos. El mismo barrido encuentra ocho casos nuevos de empuñadura con torso y el total aumenta de 36 a 40. Las tablas de superficies localizan cada cambio.

## Siguientes comprobaciones

El [barrido de Blender](superficies.md) evalúa por separado las superficies de los dos personajes. La comprobación de la mano izquierda frente al cargador no cubre la mano derecha, el puño de la prenda ni las demás piezas. Revisar el índice derecho y la manga izquierda de Aurora, además de la postura de Nómada con el fusil de precisión en cuclillas y la mirada muy baja. Gauss y EMP todavía pasan al fusil sin transición. Siguen pendientes otras combinaciones de prendas, más instantes de cancelación y la evaluación visual en GPU física.

## Repetir los ensayos

Ejecutar desde la raíz de v0.20.52. Las páginas de [marcha](marcha.md), [superficies](superficies.md) y [galería](../../qa/reload-v02052/README.md) tienen sus propios comandos. Para la comparación sin desplazamiento usar el mismo lector en ambos árboles.

```sh
set -eu
node --test tests/long-magazine-*.test.cjs tests/reload-handoff.test.cjs tests/cross-family-handoff.test.cjs
directorio=$(mktemp -d)
lector="$PWD/specs/028-recarga-cargadores/movimiento.cjs"
git archive 9c7e207659ffcafd6396ecf6eab6e273d3c8b021 src tests tools version.json | tar -xf - -C "$directorio"
(cd "$directorio" && node "$lector") > "$directorio/antes.json"
node "$lector" > "$directorio/despues.json"
node - "$directorio" <<'JS'
const assert=require('node:assert/strict');
const report=require('./specs/028-recarga-cargadores/movimiento.json');
for(const key of ['antes','despues'])assert.deepEqual(require(process.argv[2]+'/'+key+'.json'),report[key]);
JS
python3 tools/export_contact.py
python3 tests/contact_exports.test.py
python3 build.py --check
```
