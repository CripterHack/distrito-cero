# Comparación de cuello y puños · v0.20.46

[Objetivo](README.md) · [Tomas del motor](../../qa/collar-v02046/README.md) · [DC-005](https://github.com/CripterHack/distrito-cero/issues/5)

La base es v0.20.45, revisión `40822200c9ab1d00b6337a972173433728516929`. El HTML nuevo tiene SHA-256 `d90688d8fa7062a672632d39c407cc421de7f45a7c3f8d018a22f6ab32ff2748`. Cada serie tiene su propia selección de posturas. Hay instantes comunes y poses que se repiten.

## El pliegue posterior izquierdo

Al iniciar la recarga del fusil, el hombro levantado invierte un triángulo estrecho y el borde atraviesa el forro. En la fase del 2 % con el perfil de fábrica de Nómada, el margen de orientación de ese triángulo era de −0,0088 mm. Se calcula dividiendo el doble del área con signo proyectada sobre el plano horizontal del pecho por la longitud de la arista de referencia en 3D. Se redistribuyen cuatro puntos de la costura en reposo, hasta 2,21 mm en XZ. En tres puntos se incorpora la normal de las caras vecinas al cálculo de la normal de sombreado. Las copias de un mismo punto a ambos lados del corte UV se mueven juntas.

El mínimo de ese margen al 2 % es ahora de **2,2634 mm** en 3.015 combinaciones de 201 valores de complexión, tres de anchura y cinco de longitud del cuello. Este valor mide la orientación y apertura de una cara concreta. La distancia entre capas de tela requiere otra medición.

### Cruces internos de la cazadora

El ensayo de [321 muestras](serie.json) recoge en el navegador las matrices del juego y aplica la referencia de CPU con cuaterniones duales y la corrección de manga posterior. Blender comprueba la intersección de pares de caras sin vértices comunes sobre 2.797 posiciones y 5.164 triángulos. Una arruga puede generar muchos pares. Los grupos conservan sus matrices entre versiones. Los desplazamientos `maxShiftMm` corresponden al ajuste de manga dependiente de la postura.

| Serie | Muestras | Pares en v0.20.45 | Pares en v0.20.46 |
|---|---:|---:|---:|
| Banco de personajes | 48 | 0 | 0 |
| Giros de cabeza con distintas proporciones | 162 | 0 | 0 |
| Fases adicionales, apuntado y giros amplios | 20 | 0 | 0 |
| Apuntado y recarga, 21 complexiones | 42 | 0 | 0 |
| Extremos combinados | 9 | 0 | 0 |
| Recarga de Nómada, del 2 al 99,5 % | 40 | 1 | 0 |

La última fila reproduce la [observación anterior](../021-mangas-en-movimiento/nomada.json). Las 40 muestras tienen 34 paletas distintas. La huella de los números de coma flotante capturados directamente y la de las matrices tras pasar por JSON difieren por 40 ceros con signo. Las 31.360 componentes coinciden numéricamente.

En el [barrido del inicio y el final](extremos.json), Node genera 144 instantes por perfil con Nómada y las cuatro apariencias del banco. Se miden los extremos del 0,1 y el 99,9 %, además del 1 al 8 % y del 92 al 99 % en incrementos de una décima. De las 720 muestras, diez presentaban un cruce en el cuello de Nómada entre el 1,2 y el 2,1 %. Tras el ajuste no se detectan cruces. La [serie de recarga en cuclillas](cambio.json) conserva cero en sus 40 fases.

## Salida de la mano

En [las secciones de la piel](munecas.json) se cortan los triángulos a altura fija y se mide su espesor sobre X. En reposo, a Y = 868 mm, la muñeca izquierda pasa de 23,04 a 31,49 mm y la derecha de 23,00 a 31,45 mm. La referencia en la palma a Y = 836 mm se mantiene en 33,10 mm. Se ensancha el dorso y se recoge la base del pulgar. La corrección de normales aplica la inversa transpuesta de la deformación local. El desplazamiento combinado máximo es de 8,95 mm.

Se conservan los pesos, las coordenadas UV y la posición de los vértices con peso de dedos. Ninguna cara que antes tuviera área invierte su orientación. Se mantienen las 166 caras de área nula que ya contenía la malla de piel. El cambio se aplica al decodificar la piel de alta resolución que comparten el jugador y los peatones genéricos cercanos. La prueba de LOD identifica esta piel por separado y compara las demás piezas con la base. Los niveles reducidos siguen partiendo de la piel original. El residente del Mercado tiene sus propias mallas.

### Piel y tela

El ensayo de [contacto con las mangas](punos.json) revisa 40 fases de recarga de Nómada, otras 40 con la complexión máxima y 162 giros. Mide los triángulos cercanos a la muñeca en ambos lados y ambos cortes. En la cazadora urbana se toma el panel exterior con influencia principal del antebrazo en sus tres esquinas. En el corte entallado se seleccionan las caras de manga que llegan por encima de Y = 905 mm en reposo. Se excluye el empalme interior deliberado con la mano.

- La base del pulgar izquierdo atravesaba el paño urbano. En las 242 posturas se observan cero pares de caras en cruce tras el ajuste. El corte entallado conserva cero en ambos lados.
- En la mano derecha, al recargar persisten de 25 a 36 pares por muestra entre la palma y el puño urbano. Son los mismos pares que en la versión anterior. En los giros se conservan cero.
- La distancia de 806 puntos de la base del pulgar izquierdo a las superficies de apoyo se comprueba aparte, en cuclillas con inclinación 0,3. Con subfusil, fusil y rifle de precisión se conserva el mínimo de +0,50 mm frente al guardamanos y de −0,109 mm frente al cargador en las fases del 32, 52 y 72 %. El segundo contacto queda dentro de la tolerancia de 1 mm.

En el contrapicado del puño izquierdo aún se aprecia una arista junto al remate. En la base de la palma se conserva una línea clara discontinua visible también en v0.20.45. Conviene revisar ambos detalles junto a la iluminación y la continuidad de la superficie.

## Límite conocido al cambiar de arma

La [prueba de transición](cambio.json) pasa del fusil a la pistola de pie y en cuclillas, desde apuntado y al interrumpir la recarga tras 52 de 114 pasos. Se observa el instante de selección y los 60 pasos siguientes a 60 Hz en cada recorrido. En ambas versiones se detectan los mismos 33.462 pares acumulados en 149 de 244 muestras, fuera del cuello. Al mantener la guardia baja, la muñeca derecha queda detrás del panel frontal. Conviene revisar en conjunto el objetivo del brazo, la posición del arma y la holgura del codo.

## Reproducción

Desde la raíz, con Node, Python, Playwright, Chromium y Blender instalados, crear una carpeta de resultados. Para contrastar la versión anterior, pasar su HTML a `--html` en el ensayo de poses. Se espera un fallo en la primera muestra de Nómada con ese HTML.

```sh
mkdir -p artifacts/cuello
python3 build.py --check
DC_COLLAR_SWEEP=1 node --test tests/jacket-collar.test.cjs
node --test tests/player-wrist.test.cjs tests/crowd-garment-lod.test.cjs
python3 tests/check_player_jacket_poses.py --extra --builds --mixed --nomada --out artifacts/cuello/poses.json
python3 tests/player_shape_range.py --out artifacts/cuello/forma.json
blender -b -t 1 --python-exit-code 1 -P tests/check_player_jacket.py -- --sweep
blender -b -t 1 --python-exit-code 1 -P tests/check_player_hip.py
blender -b -t 1 --python-exit-code 1 -P tests/check_player_jeans.py -- --sweep
```

El ensayo de WebGL2 en Chromium 156 comprueba la deformación de las prendas con el sombreador del juego. En las seis muestras de movimiento de la cazadora, la diferencia máxima de posición frente al cálculo de referencia es de 0,000451 mm redondeando hacia arriba. El barrido de volante cubre 22 posturas en cada una de las 201 complexiones. Sus 4.422 muestras pasan la comprobación de la prenda. Las comprobaciones de intersección usan la geometría de referencia de CPU. Quedan fuera una partida completa, la medición de rendimiento en GPU física y la aprobación artística de todo el reparto.
