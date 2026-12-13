# La cara del residente al cambiar de distancia

El residente se detiene al final de la acera del Mercado. La comparación usa la misma parada, pose y dirección de mirada en las dos versiones. La primera columna muestra la malla lejana anterior, la segunda la revisada y la tercera la malla cercana que sirve de referencia. [Criterios de la revisión](../../specs/015-rostro-a-distancia/README.md) · [Mediciones](mediciones.json).

![Frente, tres cuartos con luz rasante y detalle de la oreja en WebGL](rostro.webp)

En la malla lejana de v0.20.38 una diagonal atraviesa el pelo de la sien, la mejilla forma una cuña oscura y la oreja presenta un pliegue triangular. En v0.20.39 las dos mallas producen las mismas tres fotografías píxel por píxel a resolución completa. En ambas persiste una línea en el eje de la nariz que ya se veía en el primer plano cercano. El brillo en la ceja y en la nariz también aparece en las dos.

| Recorte | Píxeles distintos entre mallas en v0.20.38 | En v0.20.39 |
| --- | ---: | ---: |
| Frontal | 317.323 | 0 |
| Tres cuartos | 348.795 | 0 |
| Perfil | 359.513 | 0 |

Al reparar la nuca también cambia el contorno que se ve detrás de la oreja y en el cuello de la chaqueta en la malla cercana. Frente al LOD 0 anterior, cambian 912 píxeles de la toma frontal, 17.018 de la oblicua y 15.797 de perfil. En la toma frontal, los cambios empiezan en la fila 700, por debajo del recorte mostrado. Las ventanas de control de la cara conservan todos sus píxeles en los tres ángulos. El informe recoge la posición de esas ventanas y los límites de los cambios en cada fotograma completo.

## Nuca y cuello de la chaqueta

La cámara posterior apunta a 1,63 m sobre la acera. El cuello de la chaqueta oculta parte de la unión con la cabeza. La franja entre las filas 280 y 339 permite medir la nuca expuesta por encima de la prenda. El recorte completo de 692 × 500 píxeles incluye las orejas, el pelo y el cuello de la chaqueta. Para detectar cruces internos, el [control geométrico](../../tests/check_market_ped_knees.py) examina los triángulos durante el movimiento.

![Comparación de la nuca y el cuello de la chaqueta en los dos niveles de detalle](nuca.webp)

En la zona expuesta de la nuca, el cambio de malla pasa de afectar 22.498 píxeles a cero. En el recorte completo la diferencia baja de 230.073 a 23 píxeles, todos en las dos últimas filas de la chaqueta. La mayor diferencia de color allí es de 5 niveles sobre 255.

## Cámara de calle

La cámara se aleja desde 12,6 m hasta 19,4 m y vuelve por las mismas posiciones. El actor y el tiempo de simulación están fijos para que se puedan comparar las imágenes de ida y vuelta. La cámara de prueba utiliza el campo vertical normal del juego (0,36 π radianes). La parte izquierda de cada pareja muestra el tamaño original de la calle. La derecha amplía 12 veces la misma ventana de 15 × 15 píxeles mediante vecino más próximo.

![El residente junto al jugador al alejar y acercar la cámara](calle.webp)

En calidad alta el juego cambia a la malla lejana al superar 19,2 m y recupera la cercana por debajo de 12,8 m. El recorrido confirma las dos transiciones entre 19,1 y 19,4 m al alejarse y entre 12,9 y 12,6 m al volver. En los cinco puntos intermedios se ve la malla próxima a la ida y la lejana a la vuelta. El observador registra en el pase de color la malla elegida por el juego y el número de instancias dibujadas. [Selector de nivel de detalle](../../src/cast-renderer.js) · [Distancia a la cámara](../../src/market-ped-renderer.js).

La ventana ampliada incluye una parte de los hombros. Para medir la cara se proyecta sobre esa misma ventana la franja de 1,63 a 1,85 m sobre la acera. La franja mide diez píxeles de alto a 12,9 m y siete a 19,1 m. Las tablas cuentan los píxeles donde al menos un canal cambia entre ambas mallas. La diferencia absoluta media se calcula sobre todos los canales RGB del recorte, en la escala de 0 a 255.

| Distancia | Píxeles distintos en la franja facial en v0.20.38 | En v0.20.39 | Diferencia máxima en v0.20.39 |
| ---: | ---: | ---: | ---: |
| 12,9 m | 91 | 0 | 0 |
| 14,4 m | 70 | 0 | 0 |
| 16,0 m | 62 | 1 | 2 |
| 17,6 m | 52 | 0 | 0 |
| 19,1 m | 47 | 0 | 0 |

De los 322 píxeles que variaban entre mallas en los cinco pares de capturas, queda uno en la última fila de la franja a 16 m, en la posición (422, 348). Al incluir los hombros todavía cambian entre 34 y 60 píxeles por toma. El recorrido consta de trece fotogramas por versión, reproducidos a intervalos de 300 ms. Se utilizó Chromium con SwiftShader.

## Reproducción

Con las dependencias de QA de este proyecto y Chromium, ejecutar desde la raíz. Usar dos directorios de captura nuevos.

```sh
mkdir -p artifacts/face-webgl
git show 8699027:index.html > artifacts/face-webgl/v38.html
export DC_QA_BROWSER=/usr/bin/chromium
python3 qa/market-face-lod-v02039/captura.py artifacts/face-webgl/v38.html artifacts/face-webgl/antes
python3 qa/market-face-lod-v02039/captura.py index.html artifacts/face-webgl/despues
python3 qa/market-face-lod-v02039/medir.py artifacts/face-webgl/antes artifacts/face-webgl/despues artifacts/face-webgl/comparacion
```

En los retratos se usa la lente de la [revisión de los párpados](../market-resident-blink-v02038/README.md) a 0,84 m, con campo vertical de 0,265 radianes. Se fuerza la segunda malla para fotografiarla en el mismo lugar que la primera. La cámara frontal y la de perfil a 80° usan la luz diurna. La de tres cuartos a −50° utiliza la iluminación rasante a 12°. La lámina presenta los recortes al 60 %. Las mediciones usan los PNG de 852 × 744 píxeles a resolución original, antes de reducirlos. Las coordenadas de cada recorte incluyen el extremo superior izquierdo y excluyen el inferior derecho. El informe conserva la huella de las matrices de la pose, el navegador y el dispositivo WebGL.
