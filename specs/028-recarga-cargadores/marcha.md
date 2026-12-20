# La mano de apoyo durante la recarga en marcha

[Contacto con objetos · #6](https://github.com/CripterHack/distrito-cero/issues/6) · [Medidor](marcha.cjs) · [Resultados por recorrido](marcha.json) · [Regresión](../../tests/long-magazine-walk.test.cjs)

En v0.20.51 la palma seguía el cargador extraído con un error inferior a 0,001 mm. Aun así, el meñique quedaba a unos 7 mm de la pieza. Al cancelar la recarga para equipar la pistola, el índice izquierdo llegaba a penetrar 28,87 mm en el cargador saliente. El ensayo mide por separado el ajuste de la palma, el contacto de cada yema y las penetraciones de la mano.

## Recorridos

Cada marcha comienza en (4, 0, 36) m, a los 1,25 s, en un mundo con semilla 1337. Se aparta el tráfico y se excluyen las interacciones con peatones y objetos dinámicos. Se avanza con entrada 0,8 y se gira 0,006 rad por paso hasta un máximo de 60°. El personaje mantiene el apuntado hasta el cambio de equipo. La velocidad mínima observada es de 0,707 m/s.

Se usa `Simulation.step` a 60 Hz con el mismo `MotionTracker` durante todo el recorrido. El montaje recibe el movimiento del jugador y se vuelve a consultar el seguimiento al evaluar la postura con los objetivos de las manos, como en los renderers de [equipo](../../src/equipment-renderer.js) y [personajes](../../src/cast-renderer.js).

- **Diez recargas completas.** Se prueban `smg`, `rifle`, `sniper`, `gauss` y `emp`, de pie a nivel y en cuclillas con inclinación de −0,3 rad. Después de 30 pasos se descuenta una unidad y se llama a `reloadWeapon`. Se mide desde esa pose hasta el fin de la recarga y se comprueba que el cargador gana una unidad y la reserva pierde una.
- **Doce cancelaciones independientes.** Se repiten las diez condiciones y se llama a `equipWeapon` en el primer paso que alcanza el 52 % de la recarga. Se entrega la presentación visible en ese instante, se suelta el apuntado y se sigue andando. El destino es rifle salvo para rifle, que pasa a subfusil. Se añaden dos cambios a pistola, desde subfusil y rifle, de pie. La recarga termina sin modificar la munición. El paso cero de cada cambio corresponde al mismo instante de la captura.

## Contacto y penetración

En v0.20.52 la mano de apoyo baja al soltar la empuñadura delantera y al volver a ella. El barrido incluye la aproximación al cargador y la retirada.

Para cada pose se deforman mediante cuaterniones duales 4.310 muestras de piel y uñas de la mano izquierda y se evalúan 1.038 muestras de piel distal. Se incluyen en cada yema los puntos cuyo peso del dedo es al menos 0,75 y cuyo hueso dominante es la falange distal. Se transforma cada muestra al espacio de la pieza visible mediante `partPoint`, incluidos el desplazamiento y la rotación del cargador. Se comprueban los seis extremos de la caja de medición contra la geometría generada.

Cada yema cuenta una vez por pose mediante su distancia mínima. El intervalo de contacto es de 0 a menos de 1,5 mm. Una distancia negativa indica penetración. El recuento de poses con penetración abarca toda la piel y las uñas de esa mano.

| Medición | v0.20.51 | v0.20.52 |
|---|---:|---:|
| Yemas en contacto con la pieza desplazada durante las recargas | 722 / 3.730 | 3.730 / 3.730 |
| Poses con penetración durante la recarga completa | 780 / 1.424 | 0 / 1.424 |
| Distancia mínima de la mano al cargador en una recarga completa (mm) | −24,444 | 0,622 |
| Yemas en contacto mientras se ve el equipo saliente | 48 / 820 | 820 / 820 |
| Poses con penetración en el cargador saliente | 94 / 164 | 0 / 164 |
| Poses con penetración en el cargador entrante | 132 / 172 | 0 / 172 |
| Distancia máxima de la palma al anclaje de la pieza en retorno (mm) | 203,29 | 0,00007 |

| Distancia de la yema a la pieza desplazada en recargas completas (mm) | v0.20.51 | v0.20.52 |
|---|---:|---:|
| Pulgar | 1,3492 a 3,7900 | 0,7636 a 0,7639 |
| Índice | 3,1198 a 8,4845 | 0,7603 a 0,7608 |
| Medio | 3,2011 a 9,6047 | 0,7440 a 0,7445 |
| Anular | 3,1825 a 8,4771 | 0,7539 a 0,7543 |
| Meñique | 7,0489 a 7,1493 | 0,7679 a 0,7684 |

En el JSON, `moving` incluye todos los pasos con la pieza desplazada más de 0,000001 mm, incluso los primeros pasos de la extracción. En cada cancelación `returning` es la parte de `outgoing` en que la pieza sigue desplazada. En v0.20.52 se mide el retorno durante 152 de los 164 pasos salientes. La pieza permanece asentada en los otros 12. El campo `tick` de las mediciones de penetración localiza el mínimo de distancia en el reloj de cada recorrido.

## Límites

Los cuatro cambios desde `gauss` y `emp` a rifle son inmediatos en ambas versiones. El salto de la palma en ese instante pasa de 402,10–540,96 mm en v0.20.51 a 230,10–236,20 mm en v0.20.52. Estos cambios aportan un paso entrante cada uno y ninguno saliente. No acreditan continuidad de la animación.

Este ensayo mide la mano izquierda respecto al cargador en las rutas indicadas y al cancelar al 52 %. Quedan fuera otros instantes de cancelación, la mano derecha, las demás piezas, las intersecciones entre triángulos y la evaluación visual. La prueba automatizada selecciona nueve pasos del cambio de rifle a pistola y la captura anterior para limitar el coste del conjunto de pruebas.

## Reproducción

Desde la raíz de v0.20.52, con Node y el historial de Git disponible, ejecutar el mismo medidor sobre ambas revisiones. El JSON incorpora la versión y la huella SHA-256 de `src/weapon-handling.js` en cada caso.

```sh
set -eu
salida=$(mktemp -d)
medidor="$PWD/specs/028-recarga-cargadores/marcha.cjs"
git archive 7145163f90f26de5f59bae7380bc52d7a3f846cf src tests tools version.json | tar -xf - -C "$salida"
(cd "$salida" && node "$medidor") > "$salida/antes.json"
node "$medidor" > "$salida/despues.json"
node - "$salida" <<'JS'
const fs=require('node:fs'),assert=require('node:assert/strict');
const report=JSON.parse(fs.readFileSync('specs/028-recarga-cargadores/marcha.json'));
for(const key of ['antes','despues']){
 const row=JSON.parse(fs.readFileSync(process.argv[2]+'/'+key+'.json'));
 assert.deepEqual(row,report[key]);
}
JS
node --test tests/long-magazine-walk.test.cjs
```
