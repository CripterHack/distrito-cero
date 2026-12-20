# v0.20.51 · Cómo cambia el gesto con prismáticos

[Antes y después en WebGL 2](../../qa/optics-v02051/README.md) · [Ciclos y ojos](gesto.json) · [Marcha y yemas](marcha.md) · [Superficies en Blender](superficies.md)

## Qué se corrigió

En [v0.20.50](https://github.com/CripterHack/distrito-cero/commit/81dbc2343d072bb715d81a94c8851a30e48fff27) se podía sujetar bien el instrumento mientras los oculares quedaban a los lados de los ojos. Al soltarlo, casi todo el giro se concentraba en los primeros instantes. El fallo aparecía con el equipo listo y también al levantarlo desde el selector.

- Los centros de los oculares pasan de estar separados 128 mm a 67,30 mm. El centro de cada pupila del jugador se obtiene del modelo ajustado, con una separación de 67,24 mm. La nueva [geometría](../../src/equipment-geometry.js) conserva el cuerpo donde se apoyan las manos y añade bordes huecos y cristales hundidos.
- La [postura](../../src/weapon-handling.js) toma el punto medio de las pupilas en coordenadas de la cabeza, aplica el ajuste del cuello y lo transforma con la pose. La distancia hacia delante depende de la inclinación para dejar sitio a las cejas. El arco desde el pecho sigue la orientación del personaje.
- El giro y el ajuste de los dedos se reparten sobre el 42 % final del recorrido de apuntado. La aproximación combina la curva de apuntado con una interpolación suave y sólo aplica una vez el progreso de equipamiento. Los codos se abren durante la subida. Se conservan duración, zoom, inventario, longitud de huesos y opciones de personalización.

## Resultados sin desplazamiento

| Medida | v0.20.50 | v0.20.51 |
|---|---:|---:|
| Mayor distancia perpendicular del centro de una pupila al eje de su ocular, 60 ojos | 133,68 mm | 0,67 mm |
| Distancia a lo largo del eje, de la pupila al borde del ocular | −44,08 a 42,55 mm | 34,16 a 45,69 mm |
| Mayor flexión de muñeca en las 30 poses fijas | 79,58° | 76,99° |
| Mayor giro tridimensional de la mano por paso, seis ciclos | 16,28° | 6,13° |
| Mayor desplazamiento del codo por paso, seis ciclos | 44,83 mm | 43,72 mm |
| Mayor flexión de muñeca durante los ciclos | 77,78° | 76,28° |

El [lector](../../tests/helpers/optics-motion.cjs) reconstruye los centros a partir de los vértices de cada pupila y del último borde de cada ocular. Proyecta la diferencia en el eje longitudinal del equipo y mide la norma del resto. El primer valor axial negativo indicaba un borde por detrás del plano de la pupila y desplazado lateralmente. Alinear el eje permite dejar un espacio visible entre la frente y el instrumento. La referencia es la pupila ajustada en la pose del esqueleto. El sombreador añade pequeños movimientos de la mirada. La medición no determina la desviación en cada píxel, la calidad óptica ni el contacto con la piel.

El control fijo combina tres longitudes de cuello, dos alturas y cinco inclinaciones, con giro y traslación del personaje. Los seis ciclos parten del pecho a 60 Hz, mantienen el apuntado 75 pasos y lo sueltan otros 75. El giro incluye la torsión de la mano y se calcula a partir de las dos matrices consecutivas. El desplazamiento del codo se mide respecto a la raíz. La [regresión](../../tests/optics-travel.test.cjs) exige menos de 10° de giro y 45 mm de desplazamiento por paso, flexión de muñeca inferior a 80°, error de alineación menor de 5 mm y distancia axial entre 10 y 60 mm en las poses fijas. También prueba la salida del selector, la estabilidad del inventario y una interrupción a 30, 60 y 120 Hz.

## Agarre y límites

En [seis recorridos](marcha.md) con giro y frenada, el máximo por paso bajó de 16,29° a 6,14° en la mano y de 53,17 a 42,38 mm en el codo. Las 10.800 medidas de las yemas quedaron de 0,734 a 0,980 mm de los cilindros de referencia. Las caras planas de los tubos de 16 lados pueden añadir hasta 0,96 mm respecto al cilindro. La comprobación independiente de las mallas en Blender conservó cero cruces en 15 grupos de superficies de las [212 poses revisadas por versión](superficies.md).

El ajuste tiene costes. Al mirar arriba de pie la elevación del brazo aumenta de 122,66° a 139,67° y la muñeca llega a recorrer 45,98 mm al soltar. En la inclinación opuesta la flexión máxima del codo alcanza 133,21°. En marcha la flexión máxima de la muñeca pasa de 72,24° a 74,07°. Revisar primero esos extremos al seguir puliendo el gesto. Las muestras cubren dos perfiles en Blender y una selección de cuerpos y movimientos en simulación. Falta evaluar más prendas, otras familias de objetos, cambios encadenados y la naturalidad del movimiento en GPU física.

## Repetir la comparación

Desde la raíz de esta entrega, con el commit de referencia disponible localmente, usar el mismo lector en ambos árboles. El archivo [gesto.json](gesto.json) guarda las dos salidas redondeadas a seis decimales.

```sh
set -eu
temp=$(mktemp -d)
reader="$PWD/specs/027-movimiento-prismaticos/gesto.cjs"
git archive 81dbc2343d072bb715d81a94c8851a30e48fff27 src tests tools version.json | tar -x -C "$temp"
(cd "$temp" && node "$reader") > "$temp/antes.json"
node "$reader" > "$temp/despues.json"
node - "$temp" <<'JS'
const assert = require('node:assert/strict');
const report = require('./specs/027-movimiento-prismaticos/gesto.json');
for (const k of ['antes', 'despues']) assert.deepEqual(require(process.argv[2]+'/'+k+'.json'), report[k]);
JS
node --test tests/optics-*.test.cjs
python3 tools/export_contact.py
python3 tests/contact_exports.test.py
python3 build.py --check
```

Los informes de [marcha](marcha.md), [superficies](superficies.md) y [escenas](../../qa/optics-v02051/README.md) incluyen sus propios comandos. La exportación del [kit](../../assets/dc019-equipment.glb) sube de 9.888 a 10.400 triángulos en 78 mallas. Al comparar los resultados serializados de `EquipmentGeometry.build` para los 13 objetos sólo cambia `binoculars`. Khronos glTF Validator 2.0.0-dev.3.10 registró cero errores y cero advertencias. El HTML autónomo crece 1.164 bytes.
