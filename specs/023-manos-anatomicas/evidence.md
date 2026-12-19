# Qué cambia en las manos de v0.20.47

[Especificación](README.md) · [Recargas](anatomia.md) · [Bocamangas](punos.md) · [Galería del motor](../../qa/hands-v02047/README.md) · [Fuentes](../../assets/anatomy-source/hands.md)

Base de comparación [v0.20.46](https://github.com/CripterHack/distrito-cero/commit/c34ed88b958317a0ea5b5e9deece34bf3d92c30c). El HTML autónomo de v0.20.47 tiene la huella SHA-256 `804fb452b5db40f2c168d838d5308cba7c4d033fdffce4d2517bbfa11771b150`.

## Por qué rehacer la mano

En la versión anterior, una sección por debajo de Y = 774 mm daba dos grupos para los cuatro dedos largos. Había caras que unían dedos distintos y seguían huesos diferentes. Al oponer el pulgar se estiraba la superficie de la comisura. Engrosar la muñeca con el corrector de v0.20.46 dejaba esas uniones intactas. En la manga había caras casi sin área que formaban picos al girar el brazo.

Se sustituyeron la piel de ambas manos, las uñas y su distribución de pesos. Se retiró el corrector de muñeca. La referencia de los nudillos, la escala, la cadena de brazo y los controles del creador ya permitían mover cinco dedos. Conservarlos permite comprobar la misma acción y evita cambiar las proporciones del personaje, las partidas o los contactos del resto del cuerpo.

| Medida de la geometría cercana | v0.20.46 | v0.20.47 |
|---|---:|---:|
| Triángulos de piel y uñas, ambas manos | 18.370 | 17.192 |
| Triángulos de piel de área nula al decodificar | 166 | 0 |
| Grupos independientes en la sección de dedos largos por mano | 2 | 4 |
| Máximo alargamiento de arista junto al pulgar izquierdo durante la recarga de fusil | 54,823 mm | 5,840 mm |
| Máximo alargamiento en la misma zona de la derecha | 29,314 mm | 5,257 mm |
| Área mínima de cara en la bocamanga urbana en reposo | 0,012 mm² | 14,019 mm² |
| Ángulo máximo entre normales vecinas del puño | 127,4° | 60,3° |

El borde de cada uña comparte posiciones, pesos y normales con la piel. Tras soldar por posición, cada mano tiene una sola abertura, bajo la manga. Se conservan las UV por esquina. En la muñeca se comparan cortes completos con el grosor de la **zona central** de la palma a Z = 0. Así el pulgar, ahora independiente, no se cuenta como espesor de palma. Se mantiene el margen del 90 al 115 % y se limita el salto entre secciones a 2 mm.

## Movimiento y contacto

Se reparte la rotación entre la muñeca y el antebrazo. En reposo aumenta la flexión natural, sobre todo en anular y meñique. La mano izquierda se cierra en otra dirección al tomar el cargador de la pistola. Las paletas de recarga del fusil permiten comparar la geometría bajo la misma animación. En las 40 muestras por arma, las dos manos pasan de presentar cruces internos en cada muestra a cero cruces e inversiones de normal detectados.

La región de prueba de la base del pulgar conserva sus límites espaciales. Con la topología nueva contiene 353 posiciones únicas por lado. La selección es independiente de los pesos. Los datos históricos de la corrección anterior solo sirven para comprobar la fuente de los niveles de distancia. En WebGL se cotejan los búferes de piel y uñas con los datos decodificados antes de medir los controles del creador. En el HTML de esta revisión coincidieron las 49.752 esquinas de piel y las 1.824 de uña. El barrido al volante pasó las 4.422 combinaciones de 201 complexiones y 22 posturas de la cazadora.

Los peatones genéricos cercanos también usan esta geometría. El cambio no remodela al residente del Mercado ni los dos niveles de distancia genéricos. La textura relativa conserva el color del perfil en la muñeca y atenúa las manchas del dorso. En la exportación se incluye un PNG por perfil con ese tono aplicado. La animación procedural en el juego y los clips de biblioteca del GLB son verificaciones distintas.

## Segunda revisión del corte entallado

Al revisar las tomas de Aurora se detectaron zonas de piel visibles en la tela. Se corrigió el reparto de pesos entre mano y antebrazo en la parte baja de las dos mangas. El ajuste conserva posiciones de reposo, normales y UV. La [regresión del corte entallado](../../tests/fitted-wrist.test.cjs) comprueba intersecciones de triángulos con la superficie exterior. Los pares pasan de 28 a 0 al 32 % de la recarga en la izquierda, de 31 a 0 al 52 % en la derecha y de 31 a 0 al apuntar con la derecha. La referencia de esas tres cifras es la primera compilación de v0.20.47 con manos nuevas y pesos anteriores, no la entrega v0.20.46.

El ribete entallado pertenece al material del pantalón. Si se ajusta solo la manga, la piel deja de asomar pero las dos piezas de tela giran a ritmos distintos y el borde parece dentado. La versión final comparte la curva de rotación en 2.027 esquinas de manga y 1.416 de ribete. La prueba identifica cada pieza por sus influencias de mano y antebrazo y comprueba que se conservan los demás pesos, incluidos los de cadera y pierna.

## Repetir la comprobación

Usar las versiones de autoría de `requirements-dev.txt`, Chromium, Node y Blender. Ejecutar desde la raíz. La comparación con la base anterior se explica en [anatomia.md](anatomia.md).

```sh
python3 tools/author_player_hands.py --check
python3 build.py --check
node --test --test-concurrency=2 tests/*.test.cjs
python3 tests/player_profile_export.test.py
python3 tests/player_cloth_export.test.py
python3 tests/player_shape_range.py --out artifacts/forma47.json
blender -b -t 1 --python-exit-code 1 -P specs/023-manos-anatomicas/verificar.py -- --sweep
blender -b -t 1 --python-exit-code 1 -P tests/check_player_jacket.py -- --sweep
python3 tests/check_player_jacket_poses.py --extra --builds --mixed --nomada --hands --out artifacts/punos47.json
```

## Qué sigue abierto

- Al bajar los prismáticos el codo queda por delante de la muñeca y los dedos siguen el eje de los tubos. Revisar en conjunto la posición del codo, el giro del antebrazo y la dirección exigida por `tests/handling.test.cjs`. El primer instante visible tras soltar el botón se reproduce a 60 Hz con un peso de apuntado de aproximadamente 0,904.
- El gesto de cierre del creador usa 0,82. En el ensayo forzado de cierre manual casi completo (0,97 a 1) se observaron contactos internos del pulgar y el meñique. Revisar la oposición y el reparto de la flexión antes de exponer ese extremo.
- En las ampliaciones de Nómada se distingue una línea azul sobre el pulgar derecho y un punto oscuro junto al meñique de apoyo. Revisar el contacto entre ambas manos y con cada objeto, los cambios de nivel de detalle y el [cambio de arma documentado en v0.20.46](../022-cuello-y-punos/cambio.json). Las pruebas de una mano consigo misma y de la manga con la piel cubren pares diferentes. Las medidas de contacto con objetos se hacen sobre muestras y volúmenes de referencia.
- Los barridos son finitos. Las capturas de Chromium con rasterización por software no miden rendimiento en una GPU física.
