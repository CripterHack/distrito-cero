# Coronilla y mechones del reparto

La referencia es v0.20.34, revisión `973fb3e` del PR #78. En los primeros planos de Nómada y Aurora se distinguen cintas anchas en la coronilla y huecos entre grupos de pelo. El civil del Mercado de Higgsfield permite comparar la escala y la dirección del cabello con la misma luz. Esta revisión contribuye al [issue #5](https://github.com/CripterHack/distrito-cero/issues/5). [Estudio anterior](../../qa/cast-portraits-v02034/README.md).

| Punto de revisión | Cómo comprobarlo |
| --- | --- |
| Remolino y silueta | Examinar la dirección de crecimiento, la unión en lo alto del cráneo y el borde de pelo sobre la sien en las visitas guardadas de Nómada y Aurora. |
| Material | Comprobar el estrechamiento de las puntas, el cambio de brillo según la dirección del mechón y la distancia a la que se dejan de distinguir fibras. |
| Movimiento y distancia | Observar el cabello del jugador en marcha y comprobar cómo cambia el pelo de un peatón entre las mallas de cerca, media distancia y lejos. |
| Personalización | Conservar los once identificadores de corte, sus tintes, la raíz y el ajuste de volumen. Abrir las visitas guardadas del Mercado. |
| Entrega editable | Exportar los perfiles desde el HTML definitivo. Comparar en Blender los tres modelos con la misma cámara elevada y revisar los informes de Khronos. |

El cambio se puede revertir como una unidad sobre v0.20.34. Los modelos del civil y las partidas de visita conservan su procedencia. La aceptación artística y las medidas de rendimiento en GPU física siguen abiertas.

## Perfil y ajuste sobre el cráneo

En el nivel cercano de los peinados corto y hacia atrás se trazan 360 guías en lugar de 240. La anchura mediana, medida entre los lados de una guía en su sección más ancha, pasa de 5,12 a 2,22 mm en Nómada y de 5,21 a 2,44 mm en Aurora. Ambas mallas siguen usando un lote para la base y otro para los mechones. El peinado utiliza 11.880 triángulos en la malla cercana, 3.984 en la intermedia y 936 en la lejana.

En el corte lateral, el ajuste de volumen anterior podía introducir la raíz hasta unos 10 mm en el cráneo. En la nueva malla cada vértice guarda en cuatro bytes el desplazamiento radial disponible y su gradiente para corregir la normal. El ajuste sigue la superficie craneal al contraer el corte y preserva la implantación. Los atributos de la apariencia y los pesos del esqueleto se conservan. [Regresión sobre los tres niveles](../../tests/groom-volume-fit.test.cjs).

## Capturas de la entrega

La vista cenital y el primer plano oblicuo registran las diferencias con v0.20.34. El control oculta las mallas de pelo del jugador en una segunda toma, bajo la misma cámara, para identificar qué porción de la piel queda visible. En la prueba del corte lateral, de los 19.051 píxeles de la sien estudiada se veían 8.937 con el volumen al mínimo y ahora todos quedan cubiertos. [Galería de calle](../../qa/cast-hair-v02035/README.md) · [Tres posiciones del volumen](../../qa/groom-volume-v02035/README.md) · [Estudio de Blender](../../qa/cast-crowns-v02035/README.md).

La marcha del jugador, la rotación de la cámara y la transición de las mallas de un peatón se observan por separado. El jugador conserva su geometría de cerca en todo el intervalo. El peatón cambia de malla según la distancia al jugador y sigue usando las poses del esqueleto del reparto. [Movimiento y distancia](../../qa/groom-motion-v02035/README.md).
