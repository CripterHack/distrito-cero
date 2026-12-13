# Cómo se ajusta la ropa al flexionar la cadera

Nómada viste el corte urbano, con vaqueros índigo y chaqueta petróleo. Aurora lleva el entallado, con pantalón tierra y chaqueta salvia. En ambos se probaron los dos extremos de complexión del creador. Cada versión aporta 28 planos del jugador en el estudio WebGL.

![La costura central en carrera, el bajo de la chaqueta en cuclillas y las dos cinturillas vistas desde atrás](detalle.webp)

En la primera fila, los pliegues del vaquero se reparten por el muslo que avanza. En v0.20.40 la parte interior refleja tanta luz que parece un retal gris. En v0.20.41 el pliegue se ve en sombra. Al sentarse, la parte delantera de la cinturilla queda más visible sobre el muslo que se ve a la izquierda.

En la segunda fila se ve cómo el pantalón de Aurora tapaba los laterales de la chaqueta al agacharse. En v0.20.41 se puede seguir el bajo verde de un lado a otro de la cintura. Los dos últimos pares muestran el ajuste desde atrás en la postura sentada. En Nómada todavía se distingue una línea clara muy fina entre el bajo y la cinturilla.

[Cuatro posturas de Nómada en −100 y +100](nomada.webp) · [Cuatro posturas de Aurora en −100 y +100](aurora.webp)

## De pie a sentado

![Transición entre las dos posturas en ambos cortes y ambas versiones](sentarse.webp)

El bucle recorre seis valores de `seatBlend`, de 0 a 1 en pasos de 0,2, y vuelve por las mismas muestras. En cada paso el juego calcula la pose con los 49 huesos y dibuja las prendas. La cámara se mantiene fija. Se ha preparado la flexión de la cadera en el estudio para que el vehículo no oculte la cintura. El reloj de la simulación permanece en 1,25 s. Esta secuencia no reproduce la maniobra completa de acceso a un coche ni mide el rendimiento del juego.

La [comprobación geométrica](../../specs/017-ajuste-prendas/README.md) registra contactos que estos planos no permiten juzgar a simple vista, entre ellos los de la manga con el costado de la chaqueta urbana en la postura sentada.

## El reflejo del vaquero

En la toma de carrera de Nómada con complexión +100 se compara la parte interior del vaquero con el frontal del muslo. Se calcula la media de `0,2126 R + 0,7152 G + 0,0722 B` sobre los canales del PNG de 0 a 255. La comparación se detiene si la franja interior en v0.20.41 alcanza o supera el brillo del panel frontal. En esta toma, esa franja debe quedar en sombra.

| Zona de la imagen | v0.20.40 | v0.20.41 |
| --- | ---: | ---: |
| Cara interior en carrera | 78,50 | 13,35 |
| Frontal del muslo en carrera | 21,87 | 20,76 |
| Borde interior al sentarse | 100,04 | 32,48 |

El campo `denimBoxes` recoge los rectángulos usados. El registro incluye también el brillo de una franja de 5 × 3 píxeles en el borde interior al sentarse. Esa medida sirve solo como referencia de este encuadre.

## Cómo se mide el borde de la chaqueta

El mayor salto vertical del borde verde se expresa en píxeles, primero a la izquierda de la imagen y después a la derecha.

| Postura de Aurora | Complexión | v0.20.40 | v0.20.41 |
| --- | ---: | ---: | ---: |
| En cuclillas | +100 | 34 y 36 | 1 y 1 |
| En cuclillas | −100 | 20 y 25 | 1 y 1 |
| Carrera | +100 | 3 y 24 | 1 y 2 |
| Carrera | −100 | 5 y 16 | 1 y 1 |

En los planos de carrera y cuclillas de Aurora se sigue la última fila de color verde de cada columna a ambos lados de la cremallera. Se exige que el canal verde supere al rojo en al menos 5 niveles de 255 y al azul en al menos 2,5. Para obtener `stepPx` se toma la mediana de cinco columnas contiguas y se busca el mayor salto vertical entre posiciones separadas por cuatro columnas. Se mide sobre los PNG de 732 × 624 píxeles. Las ventanas excluyen la cremallera y evitan el brazo. La derecha es más estrecha en −100 para mantenerse sobre la prenda.

Para buscar zonas verdes que asoman por debajo de la cinturilla se considera todo el rectángulo entre los bordes exteriores de esas ventanas, incluida la cremallera. `detachedPx` cuenta los píxeles verdes sin un camino continuo de ese color hasta la fila superior. Solo se permiten pasos horizontales o verticales. En carrera con complexión +100 aparecen 10 píxeles aislados en v0.20.41 frente a 0 en v0.20.40. Las propias sombras y las costuras pueden separar píxeles de la mancha principal.

El [registro de las tomas](mediciones.json) incluye las ventanas y repite la lectura con umbrales de 3 y 10 niveles frente al rojo y la mitad frente al azul. Las coordenadas parten de la esquina superior izquierda y excluyen los límites derecho e inferior. En cada par se lee primero v0.20.40 y después v0.20.41. La forma del borde depende de la luz y del punto de vista. Los [cruces de triángulos](../../tests/check_player_jeans.py) se comprueban por separado en las mallas.

## Reproducción

Desde la raíz del proyecto en v0.20.41, con Python, Playwright, Chromium, Pillow con WebP animado, NumPy y DejaVu Sans disponibles en Linux, preparar una carpeta nueva bajo `artifacts`. El directorio de salida de cada script debe ser nuevo.

```sh
python3 build.py --check
base=artifacts/comparativa-prendas
qa=qa/garment-motion-v02041
mkdir -p "$base"
git show 047583eb7af1960505553e67c3111065dc110711:index.html > "$base/v40.html"
export DC_QA_BROWSER=/usr/bin/chromium
python3 "$qa/captura.py" "$base/v40.html" "$base/antes"
python3 "$qa/captura.py" index.html "$base/despues"
python3 "$qa/comparar.py" "$base/antes" "$base/despues" "$base/galeria"
```

El capturador usa la [escena de SPEC-002](../../tools/qa/character_stage.js), con el encuadre centrado en la cintura y el almacenamiento aislado. Aplica los valores de [caminata, carrera y cuclillas](../../tests/benchmarks/characters.json) al jugador. Verifica un actor en el nivel de detalle cercano, las instancias de ambas prendas, el control de complexión y la ausencia de errores WebGL. La comparación exige el mismo navegador, la misma cámara, luz, apariencia, altura de la raíz y matriz de cada hueso por pareja. También coteja una zona del fondo y la huella SHA-256 de cada PNG.

`pixelsOver8` cuenta una vez cada píxel que cambia más de 8 niveles en al menos un canal RGB al pasar de una versión a otra. Es una medida de cambio de color en toda la imagen. Los recortes de detalle conservan el tamaño original. Las láminas de cuatro posturas y la animación reducen por igual los recortes correspondientes de ambas versiones.
