# Mercado · El cuello urbano en movimiento de cámara

[Plan de prueba](../../specs/002-character-benchmark/plan-neck-orbit.md) · [Mediciones](mediciones.json) · [#5](https://github.com/CripterHack/distrito-cero/issues/5)

**La banda oscura se mantiene durante el giro y vuelve al mismo aspecto al regresar.** Las 16 parejas de ida y vuelta coinciden byte a byte en los PNG originales, en el control sin contacto y en la lectura de profundidad con máscara. Entre tomas consecutivas, el mayor cambio de contraste medio es de 0,215 niveles sobre 255, entre 19,66° y 21,84°. No se observó un salto amplio de la banda en este recorrido.

Los dos extremos de la ida reproducen los PNG de la prueba estática con y sin contacto. En el plano oblicuo varía la zona medida respecto de aquella prueba. Aquí se siguen los mismos puntos de piel del frontal, en vez de delimitar una segunda franja a mano.

[![Giro del cuello en el Mercado, con el sombreado original arriba y el control sin contacto abajo](giro.webp)](giro.webp)

Arriba se ve el resultado del juego. Abajo se repite solo la composición final, con el contacto en pantalla desactivado. Ambos recortes conservan los mismos 400 × 144 píxeles, a partir de (334, 246) en un lienzo de 1080 × 624. La animación recorre las tomas a ocho muestras por segundo para facilitar la inspección.

## Qué sigue la medición

En la toma frontal, las columnas 508–581 de las filas 318–319 cubren la franja oscura de piel junto a la camiseta. Diez filas más arriba, 308–309, hay una franja de referencia. Los intervalos incluyen ambos extremos y se cuentan desde la esquina superior izquierda. Las [fotos de #100](https://github.com/CripterHack/distrito-cero/pull/100) motivaron la selección. El barrido parte de su propia toma frontal y conserva las UV originales.

[La sonda WebGL](orbita.js) lee la textura de profundidad de los opacos, codifica cada valor muestreado en 24 bits RGB y comprueba la piel contra esa misma profundidad. Para ello vuelve a dibujar la instancia de jugador de `hero_face` en un destino auxiliar con `EQUAL`, sin escribir profundidad. El alfa identifica los posibles empates de la cara con la superficie visible. Una coincidencia de profundidad no distingue caras coplanares ni descarta transparencias posteriores.

[El análisis](medir.py) transforma los centros de los píxeles frontales en puntos 3D mediante la inversa de la matriz de vista y proyección. Cada cámara vuelve a proyectar esos puntos. Se comprueba que el píxel de destino siga en la cara y que la diferencia de profundidad no exceda dos veces la anchura de un píxel a esa distancia. Se conservan las posiciones relativas válidas en ambas franjas y en todas las tomas. El error se mide en profundidad axial y no identifica el triángulo. Dos puntos pueden acabar en un mismo píxel al inclinar la cámara. Ambos conservan su peso en la media. La tabla distingue los píxeles únicos de los puntos seguidos. La columna `changedAnchors` del JSON cuenta los puntos que cambian de color y `changedPixels` cuenta destinos distintos.

El brillo se calcula como `0,2126 R + 0,7152 G + 0,0722 B` sobre los valores del PNG, en escala 0–255. El **contraste** resta el brillo del borde al de la piel contigua. El **efecto del contacto** resta el brillo original del borde al de la misma muestra sin contacto. Son medidas de la imagen. El filtrado y el redondeo de píxeles también influyen en las variaciones.

| Toma | Giro | Píxeles únicos del borde | Borde original | Borde sin contacto | Piel original | Contraste | Contraste sin contacto |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 0,00° | 148 | 83,04 | 112,85 | 113,96 | 30,92 | 1,11 |
| 4 | 8,74° | 144 | 83,38 | 113,29 | 114,53 | 31,14 | 1,23 |
| 8 | 17,48° | 138 | 84,14 | 113,91 | 115,11 | 30,97 | 1,21 |
| 9 | 19,66° | 136 | 84,21 | 114,01 | 115,28 | 31,06 | 1,27 |
| 10 | 21,84° | 133 | 84,47 | 114,21 | 115,32 | 30,85 | 1,11 |
| 12 | 26,21° | 130 | 84,75 | 114,40 | 115,57 | 30,83 | 1,17 |
| 16 | 34,95° | 118 | 85,39 | 114,75 | 116,15 | 30,76 | 1,40 |
| 20 | 26,21° | 130 | 84,75 | 114,40 | 115,57 | 30,83 | 1,17 |
| 24 | 17,48° | 138 | 84,14 | 113,91 | 115,11 | 30,97 | 1,21 |
| 28 | 8,74° | 144 | 83,38 | 113,29 | 114,53 | 31,14 | 1,23 |
| 32 | 0,00° | 148 | 83,04 | 112,85 | 113,96 | 30,92 | 1,11 |

Los 148 puntos de cada franja siguieron visibles en las 33 tomas. La diferencia axial máxima fue de 0,585 mm en el borde y 0,821 mm en la referencia. Sin contacto, el borde recuperó entre **29,36 y 29,94 niveles** de brillo. En la piel de referencia solo cambiaron dos píxeles a 28,40°, en las tomas 13 y 19. La media subió 0,035 niveles.

El cambio máximo entre dos tomas en el efecto del contacto de un solo punto fue de 2,213 niveles. Ese punto pasó de (498, 318) a (496, 317) entre las tomas 13 y 14. El percentil 95 fue de 1,00 nivel. El salto de un punto puede incluir la selección de un píxel vecino al reproyectar. La igualdad al regresar no permite excluir cambios entre ángulos sin muestrear.

## Sombras de la calle

El [renderizador](../../src/renderer.js#L1635-L1652) actualiza su mapa de sombras de 1024 × 1024 en el primer fotograma y después cada tres. La captura preserva esa cadencia. Comprueba la luz, el programa que dibuja a ambos actores, las lámparas, la matriz de sombras y la pose. Tras el dibujo nativo conserva el color y la profundidad, pone `uContactScale` a cero para repetir el [pase final](../../src/renderer.js#L1251-L1274) y exige que al restaurar la escala se recupere el PNG original byte a byte.

Se registraron 11 actualizaciones y dos mapas distintos. En la toma 3 cambiaron 42 de los 1.048.576 texeles respecto al primer mapa. En las diez actualizaciones posteriores a la inicial, los 2.304 texeles de una ventana fija de 48 × 48 alrededor del cuello permanecieron idénticos a la referencia. También coincidieron los nueve texeles de las columnas 516–518 y filas 506–508 que resultan de proyectar los centros medidos al [filtro solar de 3 × 3](../../src/renderer.js#L454-L459).

Esta ventana pertenece al mapa de profundidad visto desde la luz. No segmenta la calzada ni mide directamente el brillo de una sombra proyectada sobre ella. La prueba conserva las sombras solares y la geometría de contacto. El mapa completo difiere entre los pares 0/32, 1/31 y 2/30, sin diferencias RGB en las imágenes de esos pares.

La primera ejecución conservó una huella SHA-256 de cada mapa y el mapa inicial. Se repitió el pase de sombras a los ángulos de actualización para conservar también los demás mapas. Cada lectura usada en el análisis se cotejó con la huella de la toma continua correspondiente. El [guion publicado](captura.py) conserva cada actualización directamente. El análisis exige que las huellas intermedias coincidan con la última actualización.

## Reproducción

Base [`f8b8b4a22d32eb23df325f7c0eef3150b07b18b9`](https://github.com/CripterHack/distrito-cero/commit/f8b8b4a22d32eb23df325f7c0eef3150b07b18b9) de master, v0.20.54. HTML SHA-256 `85686f332fe2cc9bf5c8e7c63193f5ddc373a60895148e059c64afa51701cc5f`. Los 13 trabajos de la base pasaron en [Verify](https://github.com/CripterHack/distrito-cero/actions/runs/50684938136), [Character](https://github.com/CripterHack/distrito-cero/actions/runs/50684938179) y [Human export](https://github.com/CripterHack/distrito-cero/actions/runs/50684938119). La CI del cambio figura en su PR.

Desde la raíz, con Python 3.12, [dependencias de desarrollo](../../requirements-dev.txt), Chromium y un directorio de captura nuevo, ejecutar lo siguiente.

```sh
python3 build.py --check
qa=qa/neck-orbit-v02054
salida=artifacts/neck-orbit-v02054
python3 -B "$qa/test_orbita.py"
DC_QA_BROWSER=/usr/bin/chromium python3 -B "$qa/captura.py" "$salida"
python3 -B "$qa/medir.py" "$salida"
```

Las huellas de imágenes son de PNG completos. Las de profundidad y sombras corresponden a los bytes RGBA leídos por la sonda antes de invertir el eje vertical para el archivo NPZ. Las cajas `bounds` del informe excluyen el extremo superior de cada intervalo numérico. Se puede reconstruir la animación con FFmpeg.

```sh
ffmpeg -framerate 8 -i "$salida/%02d-png.png" -framerate 8 -i "$salida/%02d-off.png" \
  -filter_complex '[0:v]crop=400:144:334:246[on];[1:v]crop=400:144:334:246[off];[on][off]vstack=inputs=2,format=bgra[v]' \
  -map '[v]' -frames:v 33 -c:v libwebp_anim -lossless 1 -compression_level 4 -loop 0 "$salida/giro.webp"
```

## Alcance

Chromium 156.0.8078.79 con WebGL 2 y SwiftShader. Una sola simulación preparada en el Mercado, semilla 1337, Nómada Urbano con complexión +1 junto al residente LOD0, calidad alta y luz diurna. [La preparación de calle](../sleeves-v02045/reparto.py) mantiene el reloj fijo. Se mueve la cámara y se conserva la postura. Solo se comprueban los ángulos muestreados, separados por unos 2,18°. Otros equipos, perfiles, movimientos del cuerpo y condiciones de luz requieren mediciones propias. Quedan pendientes el presupuesto de renderizado y física en hardware real y la aceptación artística de #5.
