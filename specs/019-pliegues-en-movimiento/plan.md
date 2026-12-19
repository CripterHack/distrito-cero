# Plan de ajuste de las prendas

[019 · Pliegues en movimiento](README.md) · [Tareas](tasks.md)

1. Ampliar el criterio de la cazadora para detectar las intersecciones dentro de cada manga. Incluir brazos libres, giro real del vehículo y ambos topes de los objetivos de muñeca. Mantener los puntos de contacto con las otras prendas.
2. Corregir posición y pesos en la malla canónica antes de preparar el búfer de dibujo. Usar la misma pasada en todos los perfiles del creador y en la exportación. Conservar las normales de sombreado importadas, las UV y la topología. Descartar el ensanchamiento uniforme de las mangas porque alteraría los puños y el contacto con las manos.
3. Aislar el pliegue bajo el bolsillo derecho y la transición de las rodillas. Conservar la silueta en reposo en ambos pantalones. Verificar por separado que el anclaje al pie se mantiene en la base del forro.
4. Comparar los dos cortes en el estudio del motor y examinar los cambios por atributo en los modelos portátiles. Verificar el mismo HTML en las capturas y en el manifiesto de la compilación.

## Coste, alcance y reversión

La preparación de la cazadora usa un mapa temporal de vecinos al cargar la malla. Los pantalones requieren recorridos de sus vértices durante la carga. No hay pasadas nuevas por fotograma, texturas adicionales, cambios en el esqueleto ni ajustes en la simulación. La caída de las prendas depende de los pesos y de las poses del rig. La prueba cubre las zonas y muestras descritas. Quedan por valorar el contacto del muslo con el bajo de punto, la transición de detalle y la revisión artística junto al residente en la calle y en GPU física.

Para volver al corte anterior, revertir la unidad de cambio sobre una rama, reconstruir con `python3 build.py`, repetir las pruebas de publicación y volver a exportar los perfiles. Se conservan los identificadores de aspecto y las partidas.
