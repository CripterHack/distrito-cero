# Cuello urbano en el Mercado · v0.20.54

[Pregunta y método](../../specs/002-character-benchmark/plan-urban-neck.md) · [Mediciones](mediciones.json) · [#5](https://github.com/CripterHack/distrito-cero/issues/5)

**El sombreado de contacto en pantalla explica la banda oscura central en los dos primeros planos.** Las ocho caras con UV degeneradas apenas afectan a la costura. En el frontal, al separar las UV cambian cuatro píxeles fuera de la banda. Al retirar las caras cambian diez, también fuera. Al repetir la composición sin sombreado de contacto se aclaran los 148 píxeles de la banda. El brillo medio pasa de 83,04 a 112,85, cerca de los 113,96 de la piel contigua.

| Original | Sin sombreado de contacto en pantalla |
|---|---|
| [![Cuello de Nómada en la calle](frontal-base.webp)](frontal-base.webp) | [![Misma escena con el contacto a cero](frontal-noContact.webp)](frontal-noContact.webp) |

## Qué cambia en el frontal

Las dos franjas parten de la esquina superior izquierda del PNG de 1080 × 624. La muestra oscura ocupa las columnas 508–581 en las filas 318–319. La piel de referencia utiliza las mismas columnas en las filas 308–309. Se eligieron en el original y se conservaron en todas las variantes. El brillo es la media de `0,2126 R + 0,7152 G + 0,0722 B` sobre los códigos RGB de la imagen, en escala 0–255. No mide luminancia física.

| Intervención aislada | Píxeles RGB distintos en la imagen | Mayor diferencia en un canal | Píxeles distintos en la banda | Brillo de la banda |
|---|---:|---:|---:|---:|
| [Original](frontal-base.webp) | 0 | 0 | 0 | 83,04 |
| [Separar las UV de ocho caras](frontal-uv.webp) | 4 | 3 | 0 | 83,04 |
| [Retirar las ocho caras](frontal-omit.webp) | 10 | 131 | 0 | 83,04 |
| [Normal plana en ambas prendas](frontal-normal.webp) | 130.081 | 164 | 0 | 83,04 |
| [Desactivar el contacto en pantalla](frontal-noContact.webp) | 155.492 | 55 | 148 | 112,85 |
| Restaurar el original | 0 | 0 | 0 | 83,04 |

En la [vista oblicua](oblicua-base.webp) a 35°, la muestra se desplaza a las columnas 491–533 y conserva las mismas filas. Los controles de UV, caras retiradas y normales tampoco cambian ningún píxel de esa franja. [Sin contacto](oblicua-noContact.webp) se aclaran los 86 píxeles y la media pasa de 85,28 a 114,51. La muestra de piel contigua se mantiene en 116,49. Ambos primeros planos usan la misma distancia horizontal de 0,93 m y el mismo campo vertical de 0,54 rad.

En el frontal, el cambio UV se concentra en las columnas 587–588 y filas 320–322. Al retirar los triángulos, el salto mayor se produce en (588, 321). La franja y el punto de la costura merecen pruebas distintas. **No eliminar las caras como arreglo.** Anularlas altera la superficie y también el pase de sombras. Desactivar el contacto global cambia gran parte de la calle. La segunda imagen sirve para aislar su contribución.

## De la malla a la imagen

Estas ocho caras corresponden al atuendo urbano. Las [85 muestras de la chaqueta clásica](../../tests/benchmarks/neckline-pixels-v02025.json) quedan fuera de este ensayo.

El [inventario](../../tools/qa/urban_neck_uv.js) lee los búferes WebGL después del ajuste y la inversión de V. Los índices empiezan en cero en cada prenda. La cazadora aporta 4089, 4243, 4245, 4578 y 5132. La camiseta aporta 419, 450 y 801. Suman unos 5,8981 mm² antes de la deformación del shader. La cara posterior 1961 de la cazadora carece también de área geométrica y permanece intacta.

El [ensayo de cobertura](../../tools/qa/urban_neck_coverage.js) obtiene posiciones del shader de vértices con transform feedback y proyecta las esquinas con la matriz de la toma. Vuelve a dibujar cada cara en un destino auxiliar sin escribir profundidad. Primero cuenta píxeles sin prueba de profundidad y luego con `EQUAL` frente a los opacos. Un empate puede incluir una cara coplanar. Los pases posteriores pueden afectar a píxeles vecinos. En el frontal solo la cara 801 alcanza un centro de píxel y pasa esa comparación. Como control, los dibujos completos de la cazadora y la camiseta pasan en 6.860 y 7.756 píxeles de la ventana de la costura.

En oblicuo el único empate corresponde a la cara 4245 de la cazadora. Las dos últimas columnas cuentan diferencias de píxeles en toda la imagen respecto al original de cada toma. La raya indica que esa variante no se ejecutó.

| Toma | Suma de áreas proyectadas en px² | Píxeles rasterizados | Coinciden en profundidad | Cambios UV | Cambios al retirar |
|---|---:|---:|---:|---:|---:|
| Frontal | 0,996 | 1 | 1 | 4 | 10 |
| Oblicua | 1,152 | 1 | 1 | 0 | 6 |
| Pareja de día | 0,152 | 1 | 0 | 0 | 0 |
| Pareja con luz rasante | 0,152 | 1 | 0 | 0 | — |
| Pareja de noche | 0,152 | 1 | 0 | 0 | — |

El [control UV](../../tests/urban-neck-uv.test.cjs) mueve solo una coordenada de una esquina repetida por triángulo en 1/65.535 dentro del texel de nivel cero. Eso puede alterar el filtrado de color, normales y rugosidad. El [shader](../../src/renderer.js#L629-L643) puede volver a la normal geométrica si la base tangente es inestable. El ensayo no atribuye las diferencias UV a una única operación del shader.

Los [controles de material](../../tools/qa/urban_neck_frame.js) mantienen la calidad alta. La textura neutra de normales se enlaza solo al dibujar las dos prendas del jugador en el pase de color. El residente comparte el atlas y conserva el original. Para separar el [sombreado de contacto](../../src/renderer.js#L1251-L1261) se repite únicamente el pase final con `uContactScale` a cero, reutilizando el mismo color y la misma profundidad. Al devolver la escala original, la imagen debe coincidir byte a byte.

## Materiales bajo la misma luz

![Residente y Nómada de día](dia-base.webp)

[Ver luz rasante](rasante-base.webp) · [Ver de noche](noche-base.webp) · [Primer plano oblicuo](oblicua-base.webp)

El residente LOD0 está a la izquierda y Nómada Urbano, complexión +1, a la derecha. Ambos miran al frente y comparten suelo, profundidad y luz en una misma toma a 1,99 m del punto medio, separados 1,12 m. El encuadre mantiene la escala de la calle y las alturas propias de los dos personajes. Entre tomas solo cambia la luz de la calle. Las sombras locales, los pigmentos y la orientación de las superficies pueden diferir entre actores.

Cada celda da el brillo medio de **residente / Nómada**. Los rectángulos de la frente, el hombro y el centro de la camiseta se mantienen en los mismos píxeles entre luces. Sus coordenadas están en `patches` y la luz real del shader en `frame.light`. El valor entre paréntesis es `uDaylight`.

| Luz de la calle | Frente | Cazadora | Camiseta |
|---|---:|---:|---:|
| Día (0,830) | 116,33 / 115,50 | 19,68 / 74,31 | 77,36 / 77,93 |
| Rasante (0,390) | 86,75 / 94,55 | 9,25 / 29,79 | 53,51 / 46,95 |
| Noche (0,055) | 45,25 / 57,63 | 4,20 / 14,66 | 29,65 / 24,08 |

De día, la diferencia entre frentes es de 0,83 niveles y la de las camisetas es de 0,57. A luz rasante se distinguen los pliegues y las dos cremalleras por sus reflejos cálidos. De noche, la frente de Nómada queda 12,38 niveles por encima de la del residente y se pierde detalle en el hombro negro. La cazadora turquesa conserva más brillo en las tres luces. Conviene revisar el hombro y la línea del pelo en movimiento antes de ajustar materiales. Esta comparación de píxeles incluye las sombras locales y no permite deducir por sí sola un valor de rugosidad.

Los [mapas compartidos](../../assets/mercado-20261126/residente-de-calle.md) proceden del [civil articulado de Higgsfield/Tripo](../../assets/higgsfield-20261125/character-walk.glb) con SHA-256 `d4eb91068346abf0406584ed826756864fe2ac8f63dc1c05f30ef6658f7c9c0d`. El juego [tiñe la cazadora urbana y trata por separado la piel del residente](../../src/renderer.js#L802-L844). La frente de Nómada usa el [material de piel del jugador](../../src/renderer.js#L1019-L1061). Se conservan las [condiciones de procedencia](../../docs/project/HIGGSFIELD-ASSETS.md). No se añaden recursos externos.

## Reproducción y límites

Base de [master](https://github.com/CripterHack/distrito-cero/commit/f8b8b4a22d32eb23df325f7c0eef3150b07b18b9) `f8b8b4a22d32eb23df325f7c0eef3150b07b18b9`. HTML `85686f332fe2cc9bf5c8e7c63193f5ddc373a60895148e059c64afa51701cc5f`. CI de la base con 13 trabajos correctos en [Verify](https://github.com/CripterHack/distrito-cero/actions/runs/50684938136), [Character reference](https://github.com/CripterHack/distrito-cero/actions/runs/50684938179) y [Human export](https://github.com/CripterHack/distrito-cero/actions/runs/50684938119). La CI del cambio se registra en su PR.

Desde la raíz, con [dependencias de desarrollo](../../requirements-dev.txt), Node 24, Python 3.12 y un directorio de salida nuevo, ejecutar los comandos siguientes.

```sh
python3 build.py --check
node --test tests/urban-neck-uv.test.cjs tests/player-outfit-geometry.test.cjs tests/market-ped-material.test.cjs
DC_QA_BROWSER=/usr/bin/chromium python3 -B tools/qa/capture_urban_neck.py artifacts/urban-neck-v02054
```

Pasaron las diez pruebas específicas de geometría, material y aislamiento de las UV. La captura WebGL se ejecuta por separado.

El [guion](../../tools/qa/capture_urban_neck.py) comprueba identidad, geometría dibujada, reloj, pose, luz y matrices entre variantes. Usa la [escena de comparación](../../tools/qa/player_comparison_stage.js) y el perfil de la [prueba conjunta de mangas](../sleeves-v02045/reparto.py). En `report.json`, las coordenadas de `bounds` incluyen el extremo inicial y excluyen el final. Las huellas pertenecen a los PNG completos. Las imágenes WebP de esta página conservan los píxeles de sus PNG.

Chromium 156.0.8078.79, WebGL 2 y SwiftShader. Escena preparada con semilla 1337 y reloj detenido. Los resultados dependen de pose, escala y cámara. El presupuesto de fotograma y memoria en hardware físico sigue sin medir. Quedan pendientes otras tallas y poses, movimiento continuo y aceptación artística de #5. Como siguiente prueba, medir cómo varía el contacto entre piel y escote al mover la cámara, conservando una referencia de sombras en el resto de la escena.
