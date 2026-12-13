# La cara y la complexión del jugador · DC-005

La [comparación de v0.20.39](https://github.com/CripterHack/distrito-cero/issues/5#issuecomment-7666764939) mostró que 7.435 de los 8.021 vértices de la cabeza de Nómada y Aurora diferían menos de un milímetro. Los extremos del control de cara también desplazaban el borde del párpado sobre un ojo que conservaba su tamaño. Con complexión máxima, en las dos prendas se cruzaban triángulos entre las piernas. La referencia de luz, escala y articulación es el residente del Mercado. Se mantienen las distintas identidades del reparto.

## Criterios de aceptación

- Al mover el control de cara, comparar el contorno mandibular, el mentón, la nariz y los pómulos desde la misma cámara. Los ojos y el nacimiento del pelo deben seguir en su sitio. Medir también los extremos de complexión, grosor y longitud del cuello.
- Al variar complexión en ambos cortes, las perneras deben encontrarse sin cruzar la costura central en reposo. Revisar aparte el movimiento.
- Al cambiar la piel o el vestuario y volver a cargar la partida, respetar los valores elegidos. Comprobar Nómada y Aurora en WebGL y en los modelos de autoría. Separar iluminación y geometría mediante una vista en arcilla.
- Mantener la malla, UV, paleta, rig de 49 huesos, animación del ojo, campos de guardado y controles. Conservar el número de dibujos y el carácter autónomo del HTML. Registrar los límites de la revisión artística y de las muestras.

## Plan

Reproducir las discontinuidades con la cabeza y las dos prendas de producción. Ajustar la superficie y sus normales antes de aplicar los huesos. Verificar el cálculo contra la GPU y comparar los retratos y el encuentro en la calle con la [referencia de personajes](../002-character-benchmark/spec.md). Para revertir, restaurar las fuentes y la versión de `efb3b62` y reconstruir el HTML, sin convertir partidas.

## Resultado en v0.20.40

[Retratos, extremos y recorrido del control en WebGL](../../qa/player-range-v02040/README.md) · [Perfiles en Blender y prueba de contactos](../../qa/player-studio-v02040/README.md) · [Mediciones de los controles](controles.json).

El civil del Mercado, generado con Higgsfield/Tripo, da la referencia de luz y vestuario. El jugador conserva su base HM08 con piel Aksel y su propio esqueleto de 49 huesos. Para que cada identidad conserve su expresión, el control de cara actúa en ocho regiones superpuestas y simétricas. La transición del cuello, los ángulos mandibulares, el mentón, los pómulos, la boca y la nariz comparten una tabla en milímetros en [appearance.js](../../src/appearance.js). El [shader](../../src/renderer.js) usa esa tabla para desplazar la superficie y ajustar las normales con las derivadas del desplazamiento. El recorrido es monótono y suaviza los extremos. La forma neutra incluye la transición entre la mandíbula y el cuello. Una primera versión añadía anchura en la mandíbula aun con el control a cero. En una pose con la longitud de cuello al máximo rebasó en 0,123 mm el límite de contacto de 2 mm. Se retiró ese desplazamiento inicial sin recortar el recorrido del control ni cambiar el umbral de la prueba.

Se movieron cinco puntos entre 0,1 y 0,6 mm en la malla de alta resolución. Las 30 copias de las esquinas afectadas conservan UV, índices de hueso y pesos. Se mantiene el activo original. Las guías cortas de Degradado alto y Undercut asimétrico terminan dentro del nacimiento del pelo en los tres niveles de detalle. El flequillo largo tiene su propio recorrido.

La piel expuesta comparte un reflejo especular más bajo y luz difusa más cálida en los cambios de luz a sombra. En el jugador, el ajuste del pigmento distingue la cara del cuello y conserva detalle en los tonos más oscuros. En el residente se atenúa el relieve en la máscara de piel y se recupera luz del cielo bajo las cejas. La chaqueta y los ojos conservan sus materiales. El shader sigue evaluando la luz de la calle. Las exportaciones incorporan la geometría ajustada y el pigmento anterior a esa iluminación.

### Qué miden los controles

| Medida en la cabeza cercana | v0.20.39 | v0.20.40 |
| --- | ---: | ---: |
| Mayor desplazamiento del borde del párpado al cambiar sólo la cara | 0,856 mm | 0 mm |
| Mayor desplazamiento de la coronilla con ese mismo cambio | 0,104 mm | 0 mm |
| Anchura de la banda mandibular de −100 a +100 | 107,51 a 124,89 mm | 103,80 a 127,00 mm |
| Coordenada Z de la punta de la nariz en ese recorrido | 134,10 a 136,98 mm | 131,60 a 139,45 mm |
| Poses de cabeza con algún cruce entre triángulos no adyacentes | 178 de 209 | 0 de 209 |

Las anchuras se toman entre los puntos laterales de la banda Y de 1,57 a 1,60 m, con Z mayor de 35 mm. La punta es el máximo Z de la zona central de la nariz. Ambas medidas se toman con el resto de controles en neutro. El párpado recorre 8,18 mm durante el parpadeo. Para separar el movimiento intencional se comparan las mismas fases y el mismo ajuste de cuello.

- **En WebGL**, 1.043 evaluaciones de la cara incluyen 625 combinaciones de cuatro parámetros a cinco niveles, 16 casos extra para completar las 32 esquinas de los cinco controles, 201 pasos de cara y 201 cruces que recorren todos los valores de cada deslizador. Hay configuraciones repetidas. Se comprueban además el parpadeo, los ojos, ambos pantalones y los once peinados. Nueve admiten volumen. Rapado y Sin cabello se mantienen fijos.
- **En el creador**, 121 perfiles recorren los 813 pares posibles de valores entre ocho opciones discretas. Se cotejan los datos guardados y los búferes enviados a WebGL. Las pruebas de imagen se hacen por separado.
- **En Blender**, la prueba de intersecciones recorre 625 combinaciones en reposo. Para el movimiento se calculan las posiciones con los cuaterniones duales del juego en CPU, con 19 perfiles y 11 poses de cabeza. [Muestras y puntos corregidos](../../qa/player-studio-v02040/extremos.json).

### Entre dos posiciones de los controles

[El comprobador de orientación](../../tests/check_player_face_domain.cjs) acota el área de los 9.672 triángulos de la cabeza en reposo respecto a la normal geométrica de cada triángulo neutro. Usa la implementación de CPU en doble precisión. La complexión y el grosor del cuello intervienen a través de una escala común. Antes de ajustar cada rasgo, la posición depende linealmente de esa escala. El contorno entra por un cúbico creciente cuyo recorrido sigue siendo de −1 a +1.

Para cada región se usa el peso `max(0, 1 − |q|²)²` en coordenadas normalizadas. La norma de su segunda derivada está acotada por 8 dentro del soporte y la pendiente llega a cero en el borde. La interpolación de cada coordenada incluye el error de curvatura, proporcional al cuadrado de la longitud del intervalo. El acortamiento cervical conserva el orden en Y. Para una cara y una escala fijas, el área orientada depende linealmente del descenso, de modo que basta comprobar los dos extremos de longitud de cuello.

Se subdividen los intervalos hasta obtener una cota inferior positiva o fallar por profundidad. En esta versión se revisaron 349.098 cajas con profundidad máxima 15. El alcance es la orientación de la cabeza estática en CPU. La precisión del shader, los contactos entre triángulos no contiguos, la animación y el aspecto humano requieren pruebas independientes.

### Costura de los vaqueros

La separación entre los ejes de las piernas ahora crece de forma suave durante los primeros 4 cm a cada lado de la costura. En los 201 valores de complexión las esquinas comprobadas conservan su lado y la orientación de los triángulos. Los recuentos siguientes son pares de triángulos no adyacentes que se cruzan en la zona central, con la complexión al máximo.

| Pose | Entallado antes → ahora | Urbano antes → ahora |
| --- | ---: | ---: |
| Enlace | 29 → 0 | 30 → 0 |
| De pie | 31 → 0 | 30 → 0 |
| Marcha | 50 → 0 | 30 → 0 |
| Agachado | 0 → 0 | 26 → 0 |
| Carrera | 29 → 0 | 27 → 10 |
| Sentado | 36 → 6 | 50 → 26 |

El recuento cubre 2.572 triángulos del entallado y 232 del urbano por encima del relieve de la rodilla. También hay contactos al correr o sentarse con complexión neutra. Sigue pendiente corregir la flexión de cadera sin levantar la cinturilla.

## Reproducción

Desde la raíz del repositorio, con las dependencias de desarrollo, Chromium de Playwright y Blender con NumPy, ejecutar lo siguiente. Para repetir la regresión se puede pasar el HTML de `efb3b62` a `player_shape_range.py --html`. El informe se escribe antes de la aserción que falla.

```sh
python3 build.py --check
node --test tests/continuity.test.cjs tests/player-face-fit.test.cjs tests/player-groom.test.cjs tests/groom-volume-fit.test.cjs tests/player-jeans-fit.test.cjs
node tests/check_player_face_domain.cjs
python3 tests/player_shape_range.py --out artifacts/controles.json
python3 tests/player_look_palette.py
blender -b --python-exit-code 1 -P tests/check_player_jeans.py
```

La revisión del conjunto continúa en [DC-005](https://github.com/CripterHack/distrito-cero/issues/5). Faltan la aceptación artística, el coste en GPU física y la revisión global de materiales y procedencia. Cubrir cada nivel y cada par deja combinaciones conjuntas sin fotografiar.
