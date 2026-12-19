# El vestuario al conducir y al correr

El estudio WebGL de Distrito Cero reproduce 58 pares de tomas con la misma cámara, iluminación, apariencia y pose en ambas versiones. A la izquierda se ve v0.20.42 y a la derecha v0.20.43. Los valores junto a cada fila corresponden al control **Complexión** del creador.

![Mangas, sisa y cadera derecha del urbano, rodillas y bajos del entallado](detalle.webp)

## Nómada al volante

![Giro de las manos entre ambos extremos con complexión −100](volante.webp)

El estudio coloca el asiento en el origen y calcula las dos muñecas con `DC.VehicleCabin.hands`, igual que al conducir. La carrocería y el volante quedan fuera de la toma para que se vean los pliegues interiores. Cada captura con las manos al volante comprueba la posición de las muñecas en la paleta de 49 huesos frente a los objetivos del habitáculo. La desviación máxima es de 0,00005832 mm en ambas versiones, dentro del límite de 0,005 mm por muñeca.

La secuencia frontal recorre siete valores de `steerAngle` y vuelve por los cinco intermedios. Los valores −0,42 y +0,42 corresponden al giro máximo solicitado por el control de conducción. Las muestras adicionales −0,50 y +0,50 fuerzan los límites de giro de las manos en el habitáculo (±0,58 radianes). Los dos acercamientos laterales usan esos límites. Izquierda y derecha se refieren al cuerpo del personaje. En cada uno de los 21 pares frontales coincide píxel a píxel una ventana de 118 × 185 sobre la cara y el cuello (`portraitBox`).

[Los dos extremos del giro con complexión +100, 0 y −100](complexion.webp)

En las dos primeras filas de la lámina conviene seguir el borde inferior de la manga desde el puño hasta el codo. En el brazo izquierdo, el tramo que antes quedaba casi horizontal desciende al doblar el codo. En el derecho, el pliegue asciende hacia el antebrazo. Aún se distinguen aristas y reflejos en la tela.

En la fila «Sin volante» se ve al personaje sentado con los brazos libres. El pliegue oscuro en el hombro de la izquierda de la imagen se estrecha en v0.20.43. En el brazo opuesto se conserva el reflejo del tejido sobre el codo. El frente y la sisa de v0.20.42 coinciden píxel a píxel con las [capturas anteriores](../urban-fit-v02042/README.md).

La cámara de la cadera derecha mira la costura del bolsillo desde el lado X positivo. Además de los tres valores de complexión habituales, se repite el plano a +20 y +30. En la lámina a +20, la esquina inferior del bolsillo baja al acompañar al muslo. El estudio usa la deformación por cuaterniones duales del juego. La [comprobación geométrica](../../specs/019-pliegues-en-movimiento/README.md) examina también la deformación lineal.

## Aurora en carrera y cuclillas

![Ocho fases de la zancada de Aurora con complexión +100](zancada.webp)

Las vistas de tres cuartos desde atrás muestran la carrera y las cuclillas de referencia. En ambas versiones se eligió el tinte **Piedra** del creador para distinguir mejor los pliegues en sombra. La secuencia posterior recorre un ciclo de carrera a 6,1 m/s en ocho muestras. La fase empieza en π/8 radianes y avanza π/4 por cuadro, con el reloj del estudio fijo en 1,25 s. Se repiten las diez vistas a +100 y −100.

En la fila «Carrera», el muslo y la pantorrilla de la pierna flexionada se superponen en la imagen de v0.20.42. En v0.20.43 se distingue una franja de fondo entre ambas partes y se puede seguir el pliegue desde la costura lateral hasta la corva. En cuclillas se suaviza el pliegue que atravesaba las dos rodillas.

Durante la zancada se veía una marca clara sobre el talón elevado. Las dos últimas filas de la lámina muestran el bajo derecho en la fase 2 y el izquierdo en la fase 6. En las cuatro muestras el salto máximo de luma entre filas baja de más de 34 niveles a menos de 2.

| Tobillo | Complexión | v0.20.42 | v0.20.43 |
| --- | ---: | ---: | ---: |
| Derecho | +100 | 54,720 | 0,671 |
| Izquierdo | +100 | 34,247 | 1,312 |
| Derecho | −100 | 38,335 | 0,881 |
| Izquierdo | −100 | 35,394 | 1,914 |

Las animaciones enlazan las poses muestreadas a un ritmo que facilita la inspección. Para medir intersecciones entre triángulos se usan las pruebas de la especificación. Las capturas por sí solas sólo muestran las superficies visibles desde estas cámaras. Quedan fuera la conducción en calle, una partida completa y las medidas de rendimiento en hardware de referencia.

## Cómo reproducirlo

Desde la raíz de v0.20.43, con Python, Chromium y las fuentes DejaVu Sans. Elegir una carpeta de salida nueva. La captura publicada usa Playwright 1.62.0, Chromium 156.0.8078.79 con SwiftShader, NumPy 2.3.5 y Pillow 13.0.0 con WebP animado. Otra versión del navegador o del controlador gráfico puede cambiar los píxeles y las huellas de las seis vistas históricas.

```sh
python3 build.py --check
qa=qa/steering-fit-v02043
base=artifacts/estudio-volante
mkdir -p "$base"
git show 9e03b4aac11671c44553926d22a5e34c56f8ed3d:index.html > "$base/v42.html"
export DC_QA_BROWSER=/usr/bin/chromium
python3 "$qa/planos.py" "$base/v42.html" "$base/antes"
python3 "$qa/planos.py" index.html "$base/despues"
python3 "$qa/galeria.py" "$base/antes" "$base/despues" "$base/galeria"
```

[Planos](planos.py) reutiliza el [capturador de v0.20.41](../garment-motion-v02041/captura.py) y la [escena de SPEC-002](../../tools/qa/character_stage.js). Verifica el único personaje en detalle cercano, las instancias de las prendas y el aislamiento del almacenamiento y la simulación. [La galería](galeria.py) coteja los dos HTML y sus PNG, el navegador y, en cada par, la cámara, la raíz, la paleta de huesos, el fondo y los objetivos de las manos cuando se usan.

El [registro de mediciones](mediciones.json) enumera las versiones en orden cronológico. Las cajas delimitan píxeles de la captura original de 732 × 624 desde la esquina superior izquierda, excluyendo los extremos derecho e inferior. `pixelsOver8` cuenta los píxeles en los que algún canal RGB difiere más de ocho niveles. `detail` mide el mismo cambio en los recortes de la primera lámina a tamaño original. Para mostrar los tobillos se amplía cada píxel a un bloque de 3 × 3. Las animaciones y la lámina de complexiones reducen las dos versiones en la misma proporción.

En cada tobillo, `ankleRowJump` mide el mayor salto absoluto de luma media entre dos filas contiguas de una ventana de 28 × 28 píxeles (`ankleBoxes`). Se calcula en la captura original sobre los canales de pantalla de 0 a 255 con pesos RGB de 0,2126, 0,7152 y 0,0722. La medida describe el contraste de la marca horizontal visible solo desde este ángulo y en estas fases.
