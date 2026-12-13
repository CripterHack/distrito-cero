# 018 · Holgura del corte urbano al sentarse

[DC-005](https://github.com/CripterHack/distrito-cero/issues/5) · [Comparación en WebGL](../../qa/urban-fit-v02042/README.md) · [Perfiles editables](../../assets/mercado-20261126/jugador-portatil.md)

## Problema

En [v0.20.41](https://github.com/CripterHack/distrito-cero/tree/6ae1c0644c6ae7259a51469b6ad881def21826d2) el brazo de Nómada atraviesa la cazadora al subir a un coche. El panel izquierdo del vaquero se vuelve hacia dentro y desde atrás se ve una línea clara bajo la chaqueta. Para separar los tres efectos, repetir el gesto sin carrocería con cámara, animación e iluminación fijas. Preservar los puños, el hombro, las costuras compartidas y las manos al volante.

## Ajuste de las prendas

[El renderer del reparto](../../src/cast-renderer.js) escribe la fracción de asiento del jugador en la última componente libre de su fila de aspecto. Con objetivos de mano el ajuste vale cero. El control del volante ya separa los codos. El resto de actores conserva el valor cero.

En la [etapa de vértices](../../src/renderer.js) de la cazadora urbana se reparte el espacio entre ambas piezas después de adaptar la complexión y antes de aplicar los cuaterniones duales. El peso de brazo, antebrazo y mano indica cuánto pertenece cada punto a la manga. La cara interior cede hasta 15 mm hacia fuera y el costado hasta 7 mm hacia dentro. El ajuste entra gradualmente a partir del 28 % de la flexión y crece con la complexión. Se desvanece hacia el hombro y el codo. Las normales siguen la inversa transpuesta del desplazamiento local. [JacketFit.flex](../../src/jacket-fit.js) reproduce las posiciones en CPU para contrastarlas con WebGL.

En el [vaquero](../../src/garment-fit.js), dos puntos del panel izquierdo y sus copias de UV reciben hasta 0,15 de influencia adicional del muslo procedente de la pelvis. El reparto cambia dentro de un radio de 21 mm. La posición en reposo, las UV y la costura central se conservan. El GLB de Nómada incorpora este reparto de pesos. El ajuste dinámico de la manga y la iluminación de WebGL pertenecen al juego.

La línea del bajo coincide con el reflejo del cielo en caras de tela casi paralelas a la vista. Se aplica al material 54 el mismo tratamiento de rugosidad a incidencia rasante que al tejido de los pantalones. La respuesta de piezas metálicas se mantiene. Se conservan los mapas y la malla original del [residente de Higgsfield y Tripo](../../assets/higgsfield-20261125/manifest.json).

## Pruebas y límites

Al exigir cero cruces, la prueba anterior falló con ocho pares de triángulos a complexión media. El barrido comprueba once pasos de asiento por cada uno de los 201 valores enteros de complexión. Usa posiciones calculadas en cada paso y la paleta del rig a 1,25 s. Un triángulo pertenece al panel de manga cuando el hueso dominante de sus tres vértices es del brazo, antebrazo o mano. Un triángulo de torso excluye esos huesos en las tres esquinas.

| Flexión con complexión +100 | Pares que se cruzan en v0.20.41 | Pares en v0.20.42 |
| --- | ---: | ---: |
| 70 % | 10 | 0 |
| 80 % | 51 | 0 |
| 90 % | 77 | 0 |
| 100 % | 103 | 0 |

- Blender comprueba 1.576 caras de manga frente a 3.514 de torso. Las 2.211 combinaciones pasan. Se excluyen 74 caras mixtas y un triángulo degenerado. La prueba tampoco cuenta pliegues de una pieza contra sí misma.
- En Node se comprueban los anclajes, el reposo, la marcha, la carrera, las cuclillas y el giro del volante en ambos sentidos. La prueba lateral del pantalón fallaba a complexión −100 y 40 % de asiento. Las siete caras conservan la orientación en seis complexiones y 28 poses con deformación lineal y cuaterniones duales.
- El estudio WebGL compara las posiciones de la cazadora y ambos pantalones frente a la referencia de CPU. La mayor diferencia observada en flexión fue 0,00032 mm, bajo el límite de 0,005 mm. La captura posterior mide el contraste del reflejo contra las filas vecinas en dos bandas. El percentil 90 baja de 67,710 y 68,767 a 4,937 y 11,550 en una escala de 255. El máximo admisible en cada banda es 20.

Quedan por revisar las caras mixtas de la sisa, los pliegues internos al conducir y un contacto en la cadera derecha con deformación lineal en el visor glTF. Estas pruebas describen posturas controladas. El material sigue el esqueleto sin simulación física de tejidos. Falta medir el coste en GPU física y revisar el conjunto en la calle.

## Reproducción

Desde la raíz del proyecto, con las dependencias de desarrollo, Chromium y Blender 4.3, ejecutar

```sh
python3 build.py --check
node --test tests/jacket-fit.test.cjs tests/player-jeans-side.test.cjs tests/player-jeans-fit.test.cjs tests/player-garment-fit.test.cjs
blender -b -t 1 --python-exit-code 1 -P tests/check_player_jacket.py -- --sweep
blender -b -t 1 --python-exit-code 1 -P tests/check_player_jeans.py -- --sweep
python3 tests/player_shape_range.py --out artifacts/holgura/forma.json
python3 tests/player_cloth_export.test.py
```

Para repetir la prueba del bajo, generar primero los PNG siguiendo los pasos de la [galería](../../qa/urban-fit-v02042/README.md) y ejecutar `python3 tests/check_player_hem.py` con la carpeta de capturas nuevas como argumento.

## Reversión

Revertir el cambio de v0.20.42 como unidad, incluida la escritura de la fila de aspecto y su lectura en el shader. Reconstruir el HTML y repetir las comprobaciones de versión y de contacto de v0.20.41. No hay migración de partidas.
