# Cómo se apoyan los diez dedos en los prismáticos

[Medidor](prismaticos.cjs) · [Seis ciclos por versión](prismaticos.json) · [Puños, cara y movimiento de los brazos](brazos.md) · [Capturas WebGL](../../qa/optics-v02050/README.md)

En v0.20.49 la palma se colocaba cerca del objetivo. Al bajar el instrumento, la mano rebasaba la lente y algunos dedos quedaban abiertos aunque la base de la mano se hundía en el tubo. En v0.20.50 el punto de apoyo retrocede 78 mm hasta el cuerpo del tubo. La base del pulgar sube al mirar hacia abajo. Al acercar el equipo al rostro se abren los codos y se adelanta el montaje según la flexión del torso. Así se conserva el largo del antebrazo y se evita forzar la muñeca para alcanzar la nueva posición.

El [montaje](../../src/weapon-handling.js) interpola nueve posturas de la mano, de 0,445 a 1,085 radianes, a intervalos de 0,08. Se ajustó por separado la flexión de cada dedo en la piel deformada para dejar aproximadamente 0,85 mm junto a la superficie. Ambas manos usan la misma tabla en espejo. El juego sólo interpola las dos filas vecinas. Para recalibrar tras cambiar la malla, comprobar cada dedo con el medidor y repetir el barrido entre filas, incluida la bajada del instrumento.

## Medición

El [muestreador](../../tests/helpers/optics-contact.cjs) descodifica piel y uñas, agrupa los vértices que coinciden en posición, huesos y pesos, aplica cuaterniones duales y mide en coordenadas del instrumento. Hay una medición por mano, dedo y paso. Para cada dedo se conserva la menor distancia firmada entre los puntos dominados por la última falange y el tubo de ese lado. Un valor negativo indica penetración. Para la mano completa también se incluyen la palma y las demás falanges.

Se usa la unión de cuatro cilindros cerrados por lado, con ejes en X ±64 mm, Y 0. El cuerpo tiene radio 50 mm y Z de −25 a 125 mm, el aro 52 mm de 108 a 126, el cristal 43 mm de 126 a 130 y el ocular 27 mm de −82 a −22. Estas superficies circunscriben las caras planas del objeto. El pequeño margen medido puede ser mayor frente a una cara del polígono. La prueba de proximidad exige una distancia desde cero hasta menos de 2 mm. Tampoco equivale a una medida de presión o de contacto táctil.

Cada versión incluye seis ciclos a 60 Hz. Combinan dos posturas (de pie y en cuclillas) y tres inclinaciones (−0,75, 0 y +0,75 rad). Cada ciclo mantiene el apuntado 75 pasos y lo suelta otros 75. Son 900 pasos, 1.800 observaciones de manos y 9.000 de falanges distales por versión.

| Medición | v0.20.49 | v0.20.50 |
|---|---:|---:|
| Manos con algún punto interior | 1.800 | 0 |
| Manos por delante del cristal (Z > 130 mm) | 1.800 | 0 |
| Falanges distales dentro del tubo | 200 | 0 |
| Falanges distales entre 0 y menos de 2 mm | 36 | 9.000 |
| Falanges distales a 2 mm o más | 8.764 | 0 |
| Mayor separación distal | 46,57 mm | 0,98 mm |
| Punto más adelantado de la mano (Z) | 199,71 mm | 106,82 mm |

El intervalo de las diez falanges es de 0,736 a 0,976 mm en los ciclos actuales. La alineación de cada ojo con el centro del ocular sigue pendiente. Hay que preservar la separación respecto a cejas y mangas al abordarla.

## Reproducción

Desde la raíz de v0.20.50, con Node y la revisión anterior disponible en Git, ejecutar el mismo medidor sobre ambas versiones y cotejar el resultado completo.

```sh
set -eu
destino=$(mktemp -d)
medidor="$PWD/specs/026-contacto-manos/prismaticos.cjs"
git archive c049a58be816dfc4bd6b38ede11de6aae2e10b7d src tests tools version.json | tar -xf - -C "$destino"
(cd "$destino" && node "$medidor") > "$destino/antes.json"
node "$medidor" > "$destino/despues.json"
node - "$destino" <<'JS'
const fs=require('node:fs'),assert=require('node:assert/strict');
const report=JSON.parse(fs.readFileSync('specs/026-contacto-manos/prismaticos.json'));
for(const key of ['antes','despues']){
 const row=JSON.parse(fs.readFileSync(process.argv[2]+'/'+key+'.json'));
 assert.deepEqual(row,report[key]);
}
JS
node --test tests/optics-contact.test.cjs tests/optics-wrist-motion.test.cjs tests/shoulder-motion.test.cjs
```
