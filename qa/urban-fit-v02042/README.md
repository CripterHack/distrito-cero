# Nómada al sentarse · Manga, costado y cintura

El estudio WebGL del juego reproduce diez tomas para cada uno de los tres valores de complexión elegidos (+100, 0 y −100). Las 30 parejas conservan el perfil Nómada, el corte urbano, los tintes, la iluminación y la pose. La columna izquierda corresponde a v0.20.41 y la derecha a v0.20.42.

![Chaqueta por delante y de lado. Bajo de la espalda y costura izquierda del vaquero en complexión +100.](detalle.webp)

En la vista frontal de v0.20.42 se distinguen dos franjas estrechas de fondo entre las mangas y el torso, a la altura del pecho. En v0.20.41 la tela las ocultaba. La segunda fila permite seguir el brazo que aparece a la derecha, desde la axila hasta el codo. En la vista de costado, el bolsillo sirve de referencia para localizar el borde interior de la manga. Las dos filas inferiores muestran la unión entre la chaqueta y el vaquero desde atrás y desde la cadera izquierda del modelo (X negativa).

La tela oculta parte de la sisa en estos ángulos. En la misma postura a +100, la [prueba geométrica](../../specs/018-holgura-urbana/README.md) registra 103 pares de triángulos que se cruzan en v0.20.41 y ninguno en v0.20.42. Cuenta los cruces entre manga y torso y excluye las caras mixtas. La [prueba del lateral del vaquero](../../tests/player-jeans-side.test.cjs) comprueba por separado la orientación de siete caras de la cadera.

## Flexión del brazo

![Seis poses en complexión +100, de pie a sentado y regreso](sentarse.webp)

El bucle recorre seis valores de `seatBlend`, de 0 a 1 en pasos de 0,2, y vuelve por las cuatro muestras intermedias. El motor dibuja cada pose con los 49 huesos. El reloj queda en 1,25 s y la cámara permanece fija. En v0.20.42 se verifica que el octavo valor de apariencia del jugador coincida con la flexión solicitada en precisión de 32 bits. El ensayo aísla el movimiento en el estudio, sin el vehículo que ocultaría el costado. Quedan fuera la entrada completa al coche, el apoyo en el volante y la medición de FPS.

[Frente y costado en +100, 0 y −100 con ambas versiones](complexion.webp)

## La línea clara sobre la cinturilla

El [control del bajo](../../tests/check_player_hem.py) examina el plano posterior con complexión +100. Se conserva la cámara de [v0.20.41](../garment-motion-v02041/README.md) para repetir la observación.

| Banda vista desde atrás | v0.20.41 | v0.20.42 |
| --- | ---: | ---: |
| Izquierda | 67,710 | 4,937 |
| Derecha | 68,767 | 11,550 |

Se mide la luma de pantalla `0,2126 R + 0,7152 G + 0,0722 B` de 0 a 255. Para cada píxel se calcula cuánto supera al más claro de sus dos vecinos situados cuatro filas por encima y por debajo. En cada columna se conserva el mayor exceso positivo. La tabla muestra el percentil 90 de las columnas de cada banda. El límite en v0.20.42 es de 20 niveles por banda. Esta medida detecta una franja estrecha de brillo en el encuadre elegido. El ajuste del reflejo afecta al tejido de toda la chaqueta urbana, por lo que también cambian píxeles en reposo.

## Reproducción

Desde la raíz de la entrega v0.20.42, con Python, Playwright, Chromium, NumPy, Pillow con soporte para WebP animado y DejaVu Sans. Los tres directorios de salida deben ser nuevos.

```sh
python3 build.py --check
base=artifacts/estudio-urbano
qa=qa/urban-fit-v02042
mkdir -p "$base"
git show 6ae1c0644c6ae7259a51469b6ad881def21826d2:index.html > "$base/v41.html"
export DC_QA_BROWSER=/usr/bin/chromium
python3 "$qa/planos.py" "$base/v41.html" "$base/antes"
python3 "$qa/planos.py" index.html "$base/despues"
python3 tests/check_player_hem.py "$base/despues"
python3 "$qa/galeria.py" "$base/antes" "$base/despues" "$base/galeria"
```

[Planos](planos.py) reutiliza el [capturador de v0.20.41](../garment-motion-v02041/captura.py) y la [escena de SPEC-002](../../tools/qa/character_stage.js). El capturador verifica un único actor en detalle cercano, las instancias de ambas prendas y el aislamiento del almacenamiento y la simulación. [La comparación](galeria.py) coteja las huellas SHA-256 de los dos HTML y de cada PNG, el navegador, la cámara, una muestra del fondo, la posición vertical de la raíz y la paleta de huesos de cada par.

El [registro de mediciones](mediciones.json) identifica primero v0.20.41 y después v0.20.42. Las coordenadas están en píxeles del búfer original de 732 × 624, desde la esquina superior izquierda y sin incluir los extremos derecho e inferior. `pixelsOver8` cuenta los píxeles en que cambia más de ocho niveles algún canal RGB. `detail` repite el cálculo para el recorte de cada fila de la primera lámina. Esa lámina conserva los píxeles originales. La animación y la lámina de complexiones se reducen en la misma proporción para las dos versiones.
