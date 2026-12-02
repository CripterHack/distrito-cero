# Escote y vaquero del corte Urbano

El borde gris de la camiseta sigue el cuello. Las dos solapas conservan el tinte de la chaqueta cuando se levantan a los lados. Las seis imágenes comparan al mismo jugador con complexión amplia en la acera del Mercado. Se mantuvieron la pose, la cámara y las luces de cada columna. En el centro del pecho aún se distingue el límite de la sombra direccional bajo la luz diurna.

![Escote del jugador en v0.20.32 y v0.20.33 bajo luz diurna, rasante y nocturna](escote.webp)

En la segunda carta sólo cambia el tinte de chaqueta. Los rectángulos medidos cubren 108 píxeles en la solapa izquierda, 84 en la derecha y 240 en el centro de la camiseta. Del petróleo al borgoña, la mediana de la mayor diferencia por canal es de 13 niveles a la izquierda y 27 a la derecha, sobre 255. En la camiseta es cero. Las coordenadas pertenecen al PNG nativo de 774 × 528, antes de recortar la carta. [Huellas de HTML y PNG, regiones y valores RGB](mediciones.json)

![Misma identidad, cámara y luz diurna con la chaqueta petróleo, borgoña y salvia](tintes.webp)

## Deformación al sentarse

Se siguieron los mismos dos vértices del vaquero. En reposo de malla la arista mide 135,75 mm en ambas versiones. Las poses usan el esqueleto y el skinning dual quaternion del juego.

| Medida | v0.20.32 | v0.20.33 |
|---|---:|---:|
| Arista de cadera en el asiento | 232,68 mm | 199,68 mm |
| Arista de cadera al agacharse | 203,25 mm | 178,08 mm |
| Máximo de esa arista en 12 fases de marcha | 194,5 mm | 172,2 mm |
| Mayor alargamiento entre 2.728 aristas del vaquero al sentarse | 96,94 mm | 71,81 mm |
| Percentil 99 del cociente longitud sentada / longitud en reposo | 1,835 | 1,657 |

La arista aún se alarga 63,94 mm en el asiento. El conjunto vestido pasa de 7.526 a 8.682 triángulos. Se añadieron 1.080 al forro de chaqueta y 76 netos a la camiseta. Los vaqueros y los zapatos conservan sus 1.782 y 865 triángulos. El coste adicional del flujo de vértices expandido es de 216,75 KiB, con los cuatro grupos de dibujo y los tres mapas de ropa existentes. Estas medidas corresponden a geometría y poses preparadas.

## Reproducir

Desde la raíz del repositorio, con Node, las dependencias de `requirements-dev.txt` y Chromium con WebGL2. En Linux se puede señalar el navegador mediante `DC_QA_BROWSER=/usr/bin/chromium`. Los comandos toman el HTML publicado de v0.20.32 y el HTML integrado de v0.20.33, y escriben las salidas en un directorio nuevo.

```sh
Q=qa/urban-garment-v02033
D=artifacts/revision-urbano
mkdir -p "$D"
git show 2aeee8e:index.html > "$D/v032.html"
git show 2aeee8e:src/player-outfit-data.js > "$D/prendas032.js"
git show d461112:index.html > "$D/v033.html"
git show d461112:src/player-outfit-data.js > "$D/prendas033.js"
python3 tools/qa/capture_cast_lighting.py --neck-only --html "$D/v032.html" --output "$D/luces032"
python3 tools/qa/capture_cast_lighting.py --neck-only --html "$D/v033.html" --output "$D/luces033"
python3 "$Q/capturar_tintes.py" "$D/v033.html" "$D/tintes"
node "$Q/medir_vaquero.cjs" "$D/prendas032.js" > "$D/vaquero032.json"
node "$Q/medir_vaquero.cjs" "$D/prendas033.js" > "$D/vaquero033.json"
python3 "$Q/cartas.py" "$D/luces032" "$D/luces033" "$D/tintes" "$D/vaquero032.json" "$D/vaquero033.json" "$D/cartas"
node --test tests/player-outfit-geometry.test.cjs tests/player-outfit.test.cjs
```

La regresión comprueba la orientación del inserto, la continuidad de las dos telas y los dos contornos de la abertura, junto con los datos originales de cremallera, puños y calzado. El medidor de vaquero registra el percentil y el alargamiento de las aristas de al menos 2 mm. [Prueba geométrica](../../tests/player-outfit-geometry.test.cjs) · [Receta de la malla](../../tools/prepare_player_outfit.py)
