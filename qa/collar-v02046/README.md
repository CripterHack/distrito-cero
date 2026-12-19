# Nómada · Del cuello al puño

![Vista posterior del hombro izquierdo y contrapicado de la mano de apoyo en cinco fases de la recarga](recarga.webp)

Nómada lleva la cazadora urbana y conserva su complexión de fábrica (−25). La primera fila sigue la costura posterior del cuello al levantar el hombro izquierdo. La segunda mira desde debajo del fusil hacia la mano que lo sostiene. Cada fila mantiene fija la cámara. Las cinco poses corresponden al 2 %, 4,5 %, 7 %, 9,5 % y 12 % de la recarga. Para poder examinar la tela, la animación mantiene cada pose durante 400 ms.

La diferencia en el hombro es sutil. Al seguir la diagonal desde la base del cuello, se aprecia un cambio de luz en la parte alta del pliegue. Al 2 %, la muñeca gana volumen y la tela ya cubre el saliente de piel que asomaba por encima de la manga. Todavía se aprecia un pico junto al borde azul del puño y una línea clara discontinua en la base de la palma.

## Dos cortes y cuatro perfiles

![Cuello visto de espaldas, muñeca vista de frente y comparación de la mano de apoyo en tres perfiles adicionales](detalle.webp)

Las dos primeras filas muestran a Nómada al 2 % de la recarga desde dos ángulos más abiertos. El fusil oculta parte de la mano en la vista frontal. Las tres filas restantes muestran la muñeca desde abajo en los perfiles ligero y extremo del [banco de personajes](../../tests/benchmarks/characters.json) y en Aurora con la chaqueta entallada.

En los perfiles ligero y extremo, la muñeca se ensancha junto al borde azul. En el entallado de Aurora, el cambio se ve sobre todo debajo del puño marrón. En los tres recortes, de 512 × 222 píxeles, el cambio supera el umbral de comparación en 3.865, 3.094 y 1.039 píxeles, respectivamente.

## En la acera del Mercado

![Residente del Mercado y Nómada en el juego, con el detalle de las dos mangas en reposo](reparto.webp)

El residente de [Higgsfield y Tripo](../../assets/higgsfield-20261125/manifest.json) y el jugador están a la misma distancia de la cámara. La [prueba del Mercado](../sleeves-v02045/reparto.py) espera a que el peatón se detenga y sitúa a Nómada en la acera a 1,12 m de él. En ese mismo fotograma se comprueban el programa de sombreado, la iluminación y el dibujo de ambos personajes. Aquí se usa la complexión +100 con el rostro y el cuello neutros. La imagen muestra el giro de cabeza de Nómada. La prueba también registra una toma con la mirada al frente.

En la manga izquierda de la imagen, la punta de piel que sobresalía en v0.20.45 queda cubierta. Se ven cambios menores en el otro puño y en el cuello de la cazadora. Fuera de esas tres ventanas ambas versiones coinciden píxel a píxel, incluido el residente.

| Mirada | Cuello de la cazadora | Puño izquierdo de la imagen | Puño derecho de la imagen |
| --- | ---: | ---: | ---: |
| Al frente | 11 | 156 | 31 |
| Hacia el residente | 5 | 128 | 88 |

La tabla cuenta los píxeles que superan el umbral de comparación. La ventana del rostro utilizada en [v0.20.45](../sleeves-v02045/README.md) llegaba hasta la fila 245 e incluía parte del cuello de la chaqueta. El registro conserva esa medición en `legacyFace`. El control `face` termina en la fila 229. Las primeras diferencias aparecen en la fila 239 en la toma frontal y en la 238 con la cabeza girada.

## Cómo se comprueba

Las [tomas individuales](tomas.py) usan la escena de juego del [estudio WebGL2](../../tools/qa/character_stage.js), con el actor en X = 4 y Z = 36 m, el reloj a 1,25 s y la intensidad de día a 0,5. En los 20 pares de tomas individuales se comprueban el aspecto, la cámara, la altura de la raíz, las matrices de los 49 huesos, los apoyos de las palmas y el cargador. La paleta cambia de una fase a la siguiente y se conserva entre las distintas cámaras de la misma fase. En las cinco poses iniciales el cargador sigue en el arma.

El [registro](mediciones.json) contiene las huellas SHA-256 de cada HTML, las imágenes PNG y las paletas de las tomas individuales. Los recortes conservan la resolución original. Tras guardar cada WebP se decodifican sus cuadros y se cotejan con las láminas originales píxel a píxel. Las coordenadas de las ventanas se miden desde la esquina superior izquierda y excluyen el borde derecho y el inferior. El [comparador](comparar_tomas.py) cuenta en `pixelsOver8` los píxeles donde al menos un canal RGB cambia más de ocho niveles sobre 255. El recuento incluye cambios de silueta, luz y sombra. Para localizar y medir cruces entre caras se utiliza la [prueba geométrica](../../specs/022-cuello-y-punos/README.md).

En la animación, el recorte de la costura mide 512 × 216 píxeles y el de la muñeca 512 × 324. Las dos columnas cuentan píxeles que superan el umbral en el recorte correspondiente.

| Recarga completada | Cuello y hombro | Muñeca |
| --- | ---: | ---: |
| 2 % | 623 | 3.763 |
| 4,5 % | 645 | 3.708 |
| 7 % | 716 | 3.514 |
| 9,5 % | 762 | 3.224 |
| 12 % | 717 | 2.702 |

En la vista frontal de Nómada al 2 % hay 1.278 píxeles por encima del umbral dentro del recorte y dos más en el margen izquierdo de la captura completa. Las ventanas de control situadas sobre la cabeza o el arma coinciden píxel a píxel en los 20 pares individuales.

## Reproducción

Ejecutar desde la raíz de v0.20.46 con una carpeta de salida nueva bajo `artifacts`. Se usaron Playwright 1.62.0, Chromium 156.0.8078.79, SwiftShader, NumPy 2.3.5, Pillow 13.0.0 y DejaVu Sans. Las tomas individuales usan un búfer de 732 × 624 y las del Mercado uno de 1.080 × 624. Los controladores y las bibliotecas de imagen pueden cambiar las huellas de los archivos. El comparador exige que las dos capturas del Mercado de v0.20.45 coincidan con las [publicadas para esa versión](../sleeves-v02045/mediciones.json).

```sh
python3 build.py --check
qa=qa/collar-v02046
base=artifacts/estudio-cuello
mkdir -p "$base"
git show 40822200c9ab1d00b6337a972173433728516929:index.html > "$base/v45.html"
export DC_QA_BROWSER=/usr/bin/chromium
python3 "$qa/tomas.py" "$base/v45.html" "$base/antes"
python3 "$qa/tomas.py" index.html "$base/despues"
python3 "$qa/tomas.py" --entallado "$base/v45.html" "$base/aurora45"
python3 "$qa/tomas.py" --entallado index.html "$base/aurora46"
python3 qa/sleeves-v02045/reparto.py "$base/v45.html" "$base/cast45"
python3 qa/sleeves-v02045/reparto.py index.html "$base/cast46"
python3 "$qa/comparar_tomas.py" "$base/antes" "$base/despues" "$base/aurora45" "$base/aurora46" "$base/cast45" "$base/cast46" "$base/galeria"
```
