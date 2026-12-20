# Índice y pulgar derechos · Resultados de v0.20.53

[Referencia v0.20.52](https://github.com/CripterHack/distrito-cero/commit/903de5d31487c96e47e087b979884c3216193769) · [Comparación en el juego](../../qa/index-v02053/README.md) · [Prueba de regresión](../../tests/primary-index.test.cjs)

## Qué se corrigió

En el fusil en reposo, la piel del índice derecho se introducía 4,956 mm en el cargador y 6,029 mm en el guardamonte. Al apretar por completo, la penetración en el guardamonte llegaba a 9,493 mm. La referencia movía los tres ángulos en línea recta. Dos posturas extremas despejadas todavía podían atravesar el borde a mitad del gesto. El montaje ahora separa primero el nudillo y termina de flexionar las dos articulaciones siguientes dentro del espacio libre. Cuando se interrumpe el movimiento, la transición conserva el avance sobre la curva. No se busca una solución por fotograma.

Las primeras cuatro regresiones fallaron en v0.20.52. El primer ajuste pasaba esas cuatro, pero con el botón pulsado durante cinco pasos de 60 Hz la yema quedaba a 2,081 mm. Suavizar los extremos del recorrido la acerca a 0,869 mm. Al probar un toque de un solo paso, el índice volvía antes de tiempo y se quedaba a 6,596 mm en el ensayo a 30 Hz. El montaje completa la flexión durante los primeros 75 ms aproximados del retroceso, hasta que éste baja de 0,35. El contacto ocurre después del inicio de la animación. El disparo se registra inmediatamente y no espera al dedo.

El [pulgar extendido](pulgar.md) deja de hundirse en la carcasa. Pasa a apoyarse junto a la estría superior. En la prueba aislada, el mínimo a la superficie redondeada de la empuñadura aumenta de 1,37 a 6,33 mm. El máximo crecimiento de una arista de piel baja de 5,26 a 3,26 mm. En la caja de Gauss, el mínimo firmado cambia de −21,699 a +0,048 mm. El margen es pequeño y requiere revisar otros niveles de detalle y la precisión gráfica. El pulgar aún queda en el mismo lateral que el índice. La oposición alrededor de la empuñadura necesita revisión anatómica.

## Revólver

El tambor anterior ocupaba parte del recorrido del índice. La [geometría del equipo](../../src/equipment-geometry.js) lo centra 25 mm más arriba, sin modificar su radio ni su longitud. Los otros doce objetos se conservan. El kit exportado mantiene 78 mallas y 10.400 triángulos. La validación glTF 2.0 del kit con Khronos 2.0.0-dev.3.10 dio cero errores y cero advertencias. [Huella y procedencia](../../docs/project/ASSETS.md).

Al subir sólo el tambor, el índice izquierdo quedaba a 24,968 mm y el pulgar a 16,866 mm al 52 % de la recarga. El pulgar además entraba 3,226 mm en el guardamonte. En la nueva postura la palma acompaña el tambor y el índice se eleva al acercarse. En el centro del gesto la punta del índice queda a 0,813 mm de la superficie y el pulgar a 0,741 mm. En el pulgar el punto más cercano pertenece a la segunda falange del rig, no a la yema. Al cambiar de equipo se mantiene la elevación del índice izquierdo durante la transición.

En guardia baja, al 13 % de la recarga, el centro de la palma izquierda quedaba a 86,5 mm por delante del eje del personaje y el derecho a 57,4 mm. El arma se adelantó hasta 200 mm respecto al montaje anterior durante la recarga. Esa corrección se desvanece al apuntar y es nula al apuntar por completo. Las palmas quedan a más de 230 mm del eje en las fases 13, 32, 52 y 80 % de la prueba, de pie y en cuclillas, en guardia baja y a medio apuntar. Las distancias de los centros por sí solas no determinan si la piel atraviesa la ropa.

## Comparación de superficies

Blender comprueba 1.134 poses por versión en Nómada y Aurora. Las primeras 978 incluyen 780 poses de recarga con cargador largo y 198 de pulsación. Las otras 156 cubren la [recarga del revólver](superficies-revolver.md). La tabla cuenta poses con intersección de triángulos. Varias filas pueden referirse a la misma pose.

| Zona | Muestras | v0.20.52 | v0.20.53 |
|---|---:|---:|---:|
| Índice derecho y guardamonte | 978 | 978 | 0 |
| Mano derecha y cargador largo al recargar | 780 | 680 | 0 |
| Índice derecho y gatillo al pulsar | 198 | 126 | 0 |
| Pulgar derecho y caja | 978 | 934 | 0 |
| Mano izquierda y tambor al recargar | 156 | 110 | 0 |
| Mano izquierda y torso al recargar el revólver | 156 | 90 | 22 |
| Mano derecha y torso al recargar el revólver | 156 | 92 | 20 |

En las 34 muestras de agarre del revólver entre el 30 y el 80 %, ambas manos y el equipo despejan el torso y la cintura. La izquierda deja libres el tambor y el guardamonte. Los cruces con el torso se concentran en guardia baja al empezar y al terminar la recarga.

## Movimiento y contactos

En [60 recorridos a 60 Hz](marcha.md), los vértices muestreados del índice derecho dejaron de entrar en el guardamonte (4.100 de 4.100 pasos en v0.20.52), el gatillo (892 de 4.100) y el cargador o caja inferior (1.649 de 3.648). Son distancias a sólidos en movimiento. No se suman a los recuentos de triángulos de Blender.

En los 18 disparos medidos, al quinto paso la yema queda a 0,869 mm del gatillo. Con una presión de al menos el 99 %, se mantiene entre 0,725 y 0,736 mm en las 448 muestras. El pulgar conserva un margen mínimo de 0,048 mm ante la carcasa. Los relevos animados conservan la postura al comenzar. Los cambios inmediatos desde Gauss y EMP aún desplazan la punta del índice hasta 95,802 mm de golpe.

## Lectura de los controles

- [Superficies de Nómada y Aurora](superficies.md). Blender compara las mallas ya deformadas y cuenta pares de triángulos. Cada fila indica las poses afectadas, no la cantidad de píxeles visibles ni una profundidad de penetración.
- [Recorridos de simulación](marcha.md). La distancia firmada se calcula desde los vértices de piel y uñas a los sólidos visibles. El informe distingue tiro, recarga, cancelación y selección consecutiva.
- [Control de deformación](pulgar.md). Mantiene la curva nueva del índice en ambos grupos para aislar el cambio de pulgar. Examina también la membrana de la mano.
- [WebGL 2](../../qa/index-v02053/README.md). Las vistas se toman en el juego, con encuadre y reloj controlados. SwiftShader no acredita el rendimiento ni la aceptación artística en una GPU física.

## Alcance y límites

El ajuste modifica la presentación en [weapon-handling.js](../../src/weapon-handling.js) y la posición del tambor visual. Se mantienen el esqueleto de 49 huesos, las longitudes de los dedos, las opciones de personalización, las reglas de disparo, el formato de partidas y la resolución de impactos.

Continúan abiertos [#6](https://github.com/CripterHack/distrito-cero/issues/6) y [#5](https://github.com/CripterHack/distrito-cero/issues/5). Revisar la unión del índice con el medio junto al nervio central, el meñique derecho contra el cargador de pistola y el contacto entre manos con el revólver. También quedan cruces de la mano izquierda en los extremos de la recarga del revólver. La postura de reposo ya presenta cruces. Siguen pendientes la [manga de Aurora, la cintura en cuclillas y el retorno al apoyo delantero](../028-recarga-cargadores/superficies.md), y los cambios inmediatos de Gauss y EMP.

## Reproducción

Usar Python 3 y Node desde la raíz. Los informes enlazados especifican las dependencias y comandos de Blender, Chromium y los ensayos de movimiento. La prueba de geometría registra la nueva huella del revólver y conserva las demás referencias.

```sh
python3 tools/export_contact.py
python3 build.py --check
node --test tests/primary-index.test.cjs tests/thumb-contact.test.cjs
node --test --test-concurrency=3 tests/*.test.cjs
python3 tests/contact_exports.test.py
python3 tests/release_build.test.py
python3 tests/release_checkout.test.py
python3 tests/reload_contract.test.py
python3 tools/rebind_garment.py --check
python3 tests/garment_binding.test.py
python3 tests/qa_runner.test.py
python3 tests/ci_workflow.test.py
```

La ejecución local completó 907 pruebas de Node.js sin fallos ni omisiones y 72 pruebas de Python con los comandos anteriores. El HTML tiene 13.912.903 bytes y SHA-256 `add98ee0de632fe976ea3001a6c90ad6a6576ac84ebd7b015b7d227a9052b7b8`. Las 20 comprobaciones dirigidas de índice y pulgar incluyen resistencia a los cambios de selección, contacto al pulsar un solo paso y conservación de la munición salvo la unidad disparada.
