# El índice derecho en movimiento

[Medidor](marcha.cjs) · [Resultados por recorrido](marcha.json) · [Recarga de la mano izquierda](../028-recarga-cargadores/marcha.md)

En las diez recargas de equipos con cargador largo de SPEC 028, el índice derecho entraba en la pieza visible en 830 de 1.424 poses. En v0.20.53 el mínimo frente a esa pieza es de 1,275 mm. Al disparar, la yema se acerca al gatillo mientras la falange pasa por fuera del guardamonte.

## Poses con penetración en v0.20.52 → v0.20.53

Se midieron 4.100 poses en 60 recorridos por revisión. Los cruces con el guardamonte bajan de 4.100 a 0 y con el gatillo de 892 a 0. En las 3.648 poses que incluyen cargador o caja inferior, los cruces con esas piezas bajan de 1.649 a 0. Para cada pieza se cuenta una pose si hay al menos un vértice del índice dentro de su volumen. Una misma pose puede afectar a varias piezas.

| Acción | Poses | Guardamonte | Gatillo | Cargador o caja | Tambor |
|---|---:|---:|---:|---:|---:|
| Disparo | 1.098 | 1.098 → 0 | 598 → 0 | 402 → 0 | 0 → 0 |
| Recarga completa | 1.796 | 1.796 → 0 | 0 → 0 | 830 → 0 | 0 → 0 |
| Cambio al 52 % de la recarga | 336 | 336 → 0 | 0 → 0 | 182 → 0 | — |
| Cambio inverso desde pistola | 110 | 110 → 0 | 0 → 0 | 54 → 0 | — |
| Reselección durante el cambio | 268 | 268 → 0 | 0 → 0 | 82 → 0 | — |
| Cambio con el índice flexionado | 492 | 492 → 0 | 294 → 0 | 99 → 0 | 0 → 0 |

En el JSON, `front` corresponde al cargador móvil en pistola, subfusil, fusil, fusil de precisión, Gauss y EMP. En el lanzador y la escopeta se mide la caja fija inferior. El revólver tiene tambor en lugar de caja. El JSON indica el número de poses aplicables a cada volumen.

- **Contacto al pulsar.** Con `triggerWeight` de al menos 0,99, las 436 muestras anteriores tenían mínimos de piel distal al gatillo entre −2,153 y −2,117 mm. En esta versión se registraron 448 muestras, todas entre 0,725 y 0,736 mm. El cambio en la duración de la presión visual explica la diferencia de recuento. Al quinto paso de pulsación, unos 83 ms, las 18 muestras quedan a 0,869 mm. El desplazamiento máximo por paso de la punta del índice, medido sobre el esqueleto en coordenadas del objeto, pasó de 23,423 a 14,195 mm.
- **Apoyo en reposo.** En las 1.796 poses de recarga completa la piel distal se mantuvo a unos 0,795 mm del guardamonte. La pistola aporta 152 poses y el revólver otras 220.
- **Piezas curvas.** En las 122 poses de disparo del lanzador, la distancia mínima al tubo pasó de 40,419 a 18,484 mm. Tras subir el tambor del revólver, el mínimo en sus 122 poses de disparo es de 6,715 mm. El índice se mantuvo fuera de la caja central del equipo en ambos barridos.
- **Continuidad.** En los 28 cambios y reselecciones con animación, incluidos los diez cambios tras disparar, el salto medido en la punta del índice al seleccionar fue de 0 mm con la precisión registrada. Los cuatro cambios de Gauss y EMP al fusil durante la recarga aún son inmediatos. El salto máximo de la punta en esas muestras fue de 95,802 mm.

## Control del pulgar derecho

Se revisaron además 592 vértices de piel y uñas del pulgar en las mismas poses. Los mínimos corresponden a la distancia de todo el dedo frente a cada superficie.

| Pieza | Poses | Poses con penetración | Mínimo en mm |
|---|---:|---:|---:|
| Caja central | 4.100 | 2.965 → 0 | −21,699 → 0,048 |
| Guardamonte | 4.100 | 0 → 0 | 4,456 → 2,084 |
| Estría superior derecha | 4.100 | 4.100 → 0 | −2,825 → 0,621 |
| Tambor del revólver | 452 | 0 → 0 | 25,223 → 12,381 |
| Tubo del lanzador | 122 | 0 → 0 | 1,300 → 19,067 |

Para el pulgar derecho, el mínimo en cada pose frente a la estría superior queda entre 0,6208 y 0,6213 mm en v0.20.53. El margen de menos de 0,05 mm ante la caja central es pequeño. La [comprobación de deformación del pulgar](pulgar.md) separa la estría y el núcleo ovalado de la empuñadura.

## Pulsaciones breves y mano de apoyo

Dos controles adicionales se guardan en `extra`, separados de las 4.100 poses del ensayo principal. El primero usa el fusil de pie en marcha a 60 Hz. En una secuencia de cinco disparos se mantiene el botón pulsado entre uno y cinco pasos. Se suelta durante el resto de cada tramo de 38 pasos. Se verifica un disparo en cada tramo. La tabla indica las distancias mínimas de la piel distal al gatillo en cada versión y los resultados de v0.20.53 para el paso más cercano, el guardamonte y el cargador. Las dos últimas distancias incluyen todo el índice.

| Pasos con el botón pulsado | Yema al gatillo en mm | Paso más cercano | Guardamonte en mm | Cargador en mm |
|---:|---:|---:|---:|---:|
| 1 | −2,897 → 0,869 | 5 | 0,795 | 1,275 |
| 2 | −2,897 → 0,869 | 5 | 0,795 | 1,275 |
| 3 | −2,935 → 0,869 | 5 | 0,795 | 1,275 |
| 4 | −3,109 → 0,869 | 5 | 0,795 | 1,275 |
| 5 | −2,999 → 0,869 | 5 | 0,795 | 1,275 |

El segundo control fija nueve fases de recarga del revólver (0, 13, 24, 40, 52, 72, 84, 94 y 100 %) tras 30 pasos de marcha en cada postura. Se miden 4.310 vértices de piel y uñas de la mano izquierda completa en cada fase. Al 52 %, el mínimo frente al tambor pasa de −1,479 a 0,741 mm tanto de pie como en cuclillas. En las 18 poses, la izquierda entraba en el tambor en 14 ocasiones, hasta 14,211 mm al 13 %. Ningún vértice queda dentro en la nueva versión. El número de poses con cruce del guardamonte baja de 14 a 4 y el de la caja central se mantiene en 4.

Al 52 % en las dos posturas se midieron 0,741 mm entre pulgar y tambor (hueso dominante `thumb1L`), 0,812–0,813 mm entre falange distal del índice y tambor y 0,782 mm entre falange distal del anular y guardamonte. Queda pendiente el agarre inicial y final. Al 0 y 100 % de la recarga en cada postura hay penetraciones de la izquierda en el guardamonte (hasta 2,907 mm en la falange media del índice) y en la caja central (hasta 2,159 mm). En las otras siete fases medidas por postura la izquierda se mantiene fuera de esos dos volúmenes y del tambor. La [prueba de Blender](superficies-revolver.md) cubre también la salida y el regreso de las manos al 1 y 99 %.

## Cómo se midió

Se aplica `Simulation.step` a 60 Hz en el escenario preparado de [SPEC 028](../028-recarga-cargadores/marcha.md). Cada recorrido empieza tras 30 pasos de marcha y conserva el mismo `MotionTracker` para el jugador y la postura con el objeto. La velocidad mínima observada fue de 0,707 m/s. Se estudia el objeto visible (`displayItem`) y se transforma el cargador según su presentación en cada paso.

1. **18 pulsaciones.** Nueve equipos de pie a nivel y en cuclillas a −0,3 rad. Se mide la pose inicial, 30 pasos con el botón pulsado y 30 tras soltar. Cada recorrido registra al menos un disparo y verifica el consumo de munición. El peso de la animación puede seguir alto al soltar por el retroceso.
2. **14 recargas.** Las diez originales y ambas posturas con pistola y revólver. Se empieza con una unidad menos y se mide hasta que se repone.
3. **12 cancelaciones y dos cambios inversos.** Se cambia de equipo en el primer paso que alcanza el 52 % de la recarga. El paso 0 es la captura tras seleccionar. Se mide hasta el fin del relevo. El ensayo inverso pasa de pistola a subfusil o a fusil.
4. **Cuatro reselecciones.** Mismas parejas de pistola y armas largas en las dos direcciones, con vuelta al equipo inicial en el paso 12.
5. **Diez cambios tras disparar.** Tras 14 pasos con el botón pulsado se selecciona otro equipo. Se prueban ambas direcciones de pistola con subfusil, fusil y revólver, y del fusil con subfusil y revólver. El intercambio de fusil y subfusil se realiza en cuclillas. Cada selección y reselección compara la posición de la punta inmediatamente antes y después, sin avanzar el reloj. Al cambiar se verifica que la munición queda intacta.

Se deforman 676 vértices únicos de piel y uñas con hueso dominante del índice derecho mediante los cuaterniones duales del juego. Para la yema se usa sólo la piel de la falange distal. El criterio de cercanía va de 0 a menos de 1,5 mm. Cada caja se reconstruye a partir de sus ocho esquinas. En el tambor y el tubo se comprueban los anillos de 16 lados de las dos tapas y se calcula la distancia al prisma poligonal, incluido el hueco del tubo. Las distancias negativas indican penetración. El ensayo no mide intersecciones entre triángulos, las otras estrías decorativas, el resto de la mano ni el intervalo entre dos pasos. Esas limitaciones impiden generalizar los resultados a toda la superficie o a cualquier secuencia jugable.

## Reproducción

Desde la raíz del repositorio con Node 24 y Git. Se ejecuta el mismo medidor contra las dos revisiones. El informe incluye las huellas de `src/weapon-handling.js` y `src/equipment-geometry.js`.

```sh
set -eu
salida=$(mktemp -d)
medidor="$PWD/specs/029-indice-derecho/marcha.cjs"
git archive 903de5d31487c96e47e087b979884c3216193769 src tests/helpers tools/qa version.json | tar -xf - -C "$salida"
(cd "$salida" && node "$medidor") > "$salida/antes.json"
node "$medidor" > "$salida/despues.json"
(cd "$salida" && node "$medidor" --tap) > "$salida/tap-antes.json"
node "$medidor" --tap > "$salida/tap-despues.json"
node - "$salida" <<'JS'
const fs=require('node:fs'),assert=require('node:assert/strict');
const informe=JSON.parse(fs.readFileSync('specs/029-indice-derecho/marcha.json'));
for(const etapa of ['antes','despues']){
 const datos=JSON.parse(fs.readFileSync(process.argv[2]+'/'+etapa+'.json'));
 datos.extra=JSON.parse(fs.readFileSync(process.argv[2]+'/tap-'+etapa+'.json'));
 assert.deepEqual(datos,informe[etapa]);
}
JS
```
