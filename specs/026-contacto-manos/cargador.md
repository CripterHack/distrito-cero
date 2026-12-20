# Contacto de los dedos con el cargador de la pistola

[Incidencia #6](https://github.com/CripterHack/distrito-cero/issues/6) · [Medidor de la malla](cargador.cjs) · [Resultados de ambas versiones](cargador.json) · [Pruebas de regresión](../../tests/pistol-magazine-fingers.test.cjs)

La [entrega anterior](../025-continuidad-equipo/cargador.md) había unido la palma con el ancla del cargador durante el retorno. La mano aún podía atravesarlo al volver a sostener la pistola. En el apoyo inicial de la v0.20.49 había 56 puntos dentro de la pieza. El meñique entraba hasta 5,47 mm. Durante la extracción, la cara interna de la última falange de ese mismo dedo quedaba a más de un centímetro de la pieza.

## Qué cambia en la animación

- En guardia, el [montaje](../../src/weapon-handling.js) abre el meñique izquierdo en la base para rodear el cargador asentado. Se conserva el apoyo del revólver.
- La mano acaba de cerrar al 27 % de la recarga, cuando empieza el desplazamiento del cargador. El ajuste inicial de las cápsulas mide la distancia del dedo completo. El meñique ya estaba cerca de la esquina por su segunda falange, mientras la última seguía lejos. Se corrige la flexión de la articulación intermedia de los cuatro dedos largos al preparar el perfil de contacto de la pistola. La corrección se calcula una vez y conserva el pulgar opuesto.
- Al recuperar el apoyo, el índice izquierdo espera hasta el 91,5 % para terminar de rodear la otra mano. Retrasar todos los dedos concentraba demasiado movimiento en la última articulación del medio. Se mantiene la cadencia anterior de los demás dedos.
- Al cancelar con el cargador extraído para seleccionar el fusil, el subfusil, la escopeta o el revólver, la palma inicia un desvío de 15 mm hacia la izquierda del montaje local **después** de asentar la pieza. El desvío aumenta entre el 36 y el 49 % del cambio de arma, se mantiene hasta el 64 % y vuelve a cero al 90 %. En las tres armas largas hay un segundo arco que deja libre el cargador entrante. El ancla inicial, el punto final y las longitudes de los brazos se conservan.

## Medición de la superficie

La referencia es [v0.20.49](https://github.com/CripterHack/distrito-cero/commit/c049a58be816dfc4bd6b38ede11de6aae2e10b7d). Ambas ejecuciones usan la misma escena de prueba de pie, inclinación neutra, peso inicial de apuntado 0,2 y semilla 1337. En cada postura se deforman 4.310 puntos distintos de la malla izquierda de piel y uñas mediante cuaterniones duales. Se agrupan esquinas con idéntica posición, huesos y pesos. El medidor extrae los límites de la caja del cargador de la geometría visible y transforma los puntos al sistema local de la pieza, incluido su giro.

Cada distancia corresponde al punto de piel o uña más próximo cuyo hueso dominante es la última falange de ese dedo. El signo negativo indica que el punto está dentro de la caja. En la toma al 52 % la pieza ha avanzado 213,94 mm respecto al asiento.

| Dedo izquierdo al 52 % | Distancia anterior (mm) | Distancia actual (mm) |
|---|---:|---:|
| Índice | 2,96 | 0,60 |
| Medio | 3,21 | 0,70 |
| Anular | 3,05 | 0,65 |
| Meñique | 10,10 | 0,79 |
| Pulgar | 0,75 | 0,75 |

La recarga completa a 60 Hz cubre 76 muestras, incluida la inicial. Los instantes con algún punto dentro del cargador pasaron de **11 a 0**. En las 39 muestras con la pieza desplazada, la mayor separación entre las cinco falanges distales y el cargador pasó de **10,62 a 0,79 mm**. Al cancelar al 52 % hacia cada uno de los cuatro destinos, se midieron otros 20 instantes con desplazamiento por destino. La separación máxima bajó de 10,10 a 0,79 mm y la munición no cambió.

### Al soltar el cargador tras cancelar

Desde el paso 19 a 60 Hz, se toma la distancia mínima de **toda la mano** al cargador ya asentado mientras se ve la pistola. La columna `release.closest` del JSON recoge ese valor y `release.thumb` registra la falange distal del pulgar en ese mismo instante.

| Destino | Mínimo anterior (mm) | Paso anterior | Mínimo actual (mm) | Paso actual |
|---|---:|---:|---:|---:|
| Fusil y subfusil | −2,44 | 27 | +0,42 | 20 |
| Escopeta | −2,20 | 27 | +0,42 | 20 |
| Revólver | −5,81 | 26 | +0,21 | 23 |

El pulgar seguía rozando el interior de la pieza al acelerar el cambio al revólver. Se adelantó el desvío de la palma. Una prueba adicional recorre los cuatro cambios a 240 Hz y comprueba el pulgar completo desde el paso 76 hasta el último fotograma visible de la pistola, incluido el paso 108 en estas cuatro rutas. Se exige observar el objeto de destino y una holgura positiva en el último paso con pistola.

### Cuando aparece el arma larga

En el paso 35, la mano podía haber dejado atrás el cargador de la pistola y atravesar el del fusil por completo. Separar el pulgar de la pieza de salida era insuficiente. Ahora, al cancelar con el cargador extraído, se suma un segundo desplazamiento hacia fuera de hasta 102 mm. Aumenta suavemente entre el 38 y el 70 % del cambio de arma, se mantiene hasta el 79 % y se anula al alcanzar el guardamanos. La posición final y el tiempo de la animación se mantienen.

El medidor transforma los puntos de toda la mano izquierda al espacio del arma que entra. Usa la [caja de referencia](../../tools/qa/finger_surfaces.js) de 58 × 180 × 95 mm centrada en (0, −135, 120) mm, que corresponde al [cargador visible](../../src/equipment-geometry.js) en el fusil y el subfusil. En la escopeta la misma caja forma parte fija del cuerpo. El JSON conserva este ensayo en `incoming`, separado de la medición de la pistola. Se comparan los pasos 28 a 54 a 60 Hz.

| Arma al cancelar al 52 % | Muestras con penetración antes | Ahora | Mínimo anterior | Mínimo actual |
|---|---:|---:|---:|---:|
| Fusil | 22/27 | 0/27 | −29,00 mm | +6,57 mm |
| Subfusil | 22/27 | 0/27 | −29,00 mm | +6,57 mm |
| Escopeta | 22/27 | 0/27 | −28,99 mm | +3,90 mm |

Las [regresiones de cambio de familia](../../tests/cross-family-handoff.test.cjs) recorren 32 casos por destino. En las tres salidas desde la pistola, la mayor distancia por paso de cualquiera de las palmas fue de 21,08 mm, por debajo del límite de 30 mm. El ensayo de la caja no cubre el resto de las superficies del arma.

## Separación entre las manos

Al 97 % de recarga se comparó la piel de los dedos con las [cápsulas de la mano contraria](../../tools/qa/hand_support_surfaces.js). El mínimo entre los dos controles del índice izquierdo y del medio derecho pasó de −3,12 a +1,19 mm. Esta aproximación conserva pequeños solapamientos en guardia. Para contrastarla con los triángulos se dispone del [análisis de superficies en Blender](malla.md).

Al cambiar de arma se midió la distancia mínima de los puntos dominados por el hueso de la palma izquierda al **eje** de la falange distal del anular derecho entre los pasos 31 y 39. El radio de referencia del anular es 8,1 mm. El valor de la tabla incluye ese radio.

| Tras cancelar al 52 % | Paso más cercano | Antes (mm) | Ahora (mm) |
|---|---:|---:|---:|
| Fusil | 35 | 5,49 | 84,27 |
| Subfusil | 35 | 5,49 | 84,27 |
| Escopeta | 36 | 22,62 | 93,05 |
| Revólver | 39 | 77,82 | 83,22 |

El ensayo no mide presión de contacto ni demuestra ausencia de cruces en cada punto de la superficie, en todas las personalizaciones o entre instantes muestreados. El número de puntos dentro de una pieza depende de la densidad de la malla.

## Reproducción

Ejecutar desde la raíz de la revisión v0.20.50. El medidor se carga desde esta revisión para poder aplicar el mismo procedimiento a las dos versiones del juego.

```sh
set -eu
destino=$(mktemp -d)
medidor="$PWD/specs/026-contacto-manos/cargador.cjs"
git archive c049a58be816dfc4bd6b38ede11de6aae2e10b7d src tests tools version.json | tar -xf - -C "$destino"
(cd "$destino" && node "$medidor") > "$destino/antes.json"
node "$medidor" > "$destino/despues.json"
node - "$destino" <<'JS'
const fs=require('node:fs'),assert=require('node:assert/strict');
const report=JSON.parse(fs.readFileSync('specs/026-contacto-manos/cargador.json'));
for(const key of ['antes','despues']){
 const row=JSON.parse(fs.readFileSync(process.argv[2]+'/'+key+'.json'));
 assert.deepEqual(row,report[key]);
}
JS
node --test tests/pistol-magazine-fingers.test.cjs tests/pistol-magazine-return.test.cjs tests/finger-contact.test.cjs tests/sidearm-support.test.cjs tests/thumb-contact.test.cjs tests/cross-family-handoff.test.cjs
```
