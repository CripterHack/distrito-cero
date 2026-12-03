# Rostros del Mercado bajo la misma luz

La base de comparación es el merge `1cedf25` del PR #77, con el juego v0.20.33. En la acera, el jugador tiene cejas de bordes muy regulares y conserva el mismo diámetro de pupila a pleno día y de noche. El residente tiene una sombra lateral visible alrededor de los ojos incluso al iluminar ese lado. En Blender, los dos perfiles del jugador pierden parte de la lectura de los rasgos frente al civil. Esta revisión contribuye al issue #5.

| Rasgo | Criterio de revisión |
| --- | --- |
| Piel del jugador | Contrastar los rasgos con la fuente anatómica original y revisar su integración en Trigo y Ébano a idéntica pose y luz. Mantener la identidad, el cuello y las opciones de aspecto. |
| Cejas | Distinguir el nacimiento de los pelos, el cambio de dirección hacia la sien y el estrechamiento de la cola. Comprobar el ajuste contra la frente, el tinte y la lectura bajo luz diurna y rasante. |
| Ojo | Comprobar el diámetro de la pupila con luz diurna y nocturna, el color del iris, su borde, las fijaciones y el parpadeo. |
| Residente | Separar la sombra pintada en el pigmento del sombreado que corresponde a la luz de la calle. Mantener reconocibles las cejas, los párpados y el iris en ambas mallas de calle. |
| Modelos editables | Importar los dos perfiles y los dos niveles de detalle del residente en glTF. Comparar tres retratos en Blender con idéntica escala y luz. |

Se conservan las partidas de visita de v0.20.32 y el HTML se reconstruye desde las fuentes. El contraste se evalúa con tomas reales de calle y de estudio. La aceptación artística y el rendimiento en GPU física se registran por separado. La revisión anterior se puede reproducir desde la rama del merge indicado. [Pruebas de v0.20.33](../009-coherencia-personajes/README.md).

## Qué observar

- En el detalle del jugador, las fibras del nacimiento de la ceja crecen hacia arriba y las siguientes se inclinan hacia la sien. La malla conserva 96 triángulos sobre la frente. La cobertura de las fibras se mezcla con la piel que queda a la vista entre ellas. El mapa compartido con glTF tiene 512 × 80 muestras de cobertura y reflectancia. La sombra conserva su propio recorte.
- A igual cámara, el par de pupilas del jugador ocupa 108 y 107 píxeles de día, frente a 442 y 442 píxeles por la noche. En la revisión anterior ocupaba 247 y 244 píxeles con ambas luces. [Pupila, limbo y parpadeo](../../qa/player-pupil-v02034/README.md).
- La raíz y las mechas de Nómada y Aurora usan en glTF el pigmento, la rugosidad y el borde que tienen en el juego. La diferencia se aprecia donde el cabello se junta con la frente. [Comparación aislada de ambos perfiles en Blender](../../qa/portable-groom-v02034/README.md).
- En la cara del jugador, el error medio por canal de color del ala nasal frente al original baja de 7,65 a 0,64 sobre 255, y en el labio de 2,90 a 0,63. Los perfiles conservan sus tintes. [Piel de Trigo, Ébano y Marfil bajo luz diurna y rasante](../../qa/player-skin-source/README.md).

- En el residente, el brillo triangular junto al lagrimal pasa de 612 píxeles a uno en un rectángulo de 57 × 41. El cociente de luminancia del ojo más oscuro frente a la mejilla pasa de 0,056 a 0,129 de día. [Detalle con umbrales y recortes](../../qa/market-resident-eyes-v02034/README.md).

Las fotos conjuntas fijan el encuadre, la orientación y los parámetros de luz antes de cada comparación. Hay vistas de frente y de tres cuartos y un acercamiento óptico a ambas cuencas. [Galería del juego](../../qa/cast-faces-v02034/README.md) · [Retratos en Blender](../../qa/cast-portraits-v02034/README.md) · [Receta para importar los cuatro modelos y preparar las cámaras de Blender](../../assets/mercado-20261126/residente-de-calle.md).
