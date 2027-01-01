# CHAR-05/06 · El borde de la camiseta urbana en el Mercado

[Personaje patrón](spec.md) · [#5](https://github.com/CripterHack/distrito-cero/issues/5) · [Resultados y reproducción](../../qa/urban-neck-v02054/README.md)

## Pregunta y alcance

En la calle, Nómada muestra una banda oscura sobre la camiseta y sombras a ambos lados del cuello. ¿Cuánto contribuyen las ocho caras con área 3D y determinante UV cero en la unión del forro y el inserto? Las [85 muestras anteriores](../../tests/benchmarks/neckline-pixels-v02025.json) pertenecen a la chaqueta clásica. El [corte urbano](../../src/cast-renderer.js#L119) usa otros búferes. La superficie interdigital del residente queda fuera de este ensayo.

La unidad entrega una sonda y evidencia para decidir dónde intervenir. Conserva el HTML, el rig de 49 huesos, las mallas, los atlas de origen y el estado de juego. No implica aceptación artística ni modifica la versión.

## Prueba de la hipótesis

1. Leer los búferes de [las prendas urbanas](../../src/player-outfit-renderer.js) ya ajustados, con la V invertida. Si cambia el inventario de colapsos, detener la comparación antes de escribir. Separar la cara posterior sin área geométrica.
2. Con la misma pose, cámara y luz, separar solo las UV repetidas de las ocho caras. Desplazar un componente por cara en un paso de 16 bits dentro del mismo texel de nivel cero. Esto puede cambiar interpolación, derivadas y selección de mipmap. Como segundo control, anular las ocho caras copiando todos los atributos de la primera esquina a las otras dos, incluidos los pesos. Comprobar las escrituras y la restauración exacta en WebGL.
3. Proyectar las ocho caras después de la deformación. Medir cobertura antes y después de comparar con la profundidad de opacos. Exigir un control positivo sobre la ropa. Si la banda procede de esas caras, retirar las ocho debe modificarla en la imagen final. Separar los cambios puntuales de los que se extiendan a lo largo del cuello.
4. Desactivar por separado el relieve de las dos prendas del jugador y la contribución de contacto en pantalla. No cambiar calidad ni pasar al estudio. Conservar el mismo sombreado del residente al neutralizar las normales del jugador. Validar que la repetición del pase final original recupera el PNG inicial.
5. Contrastar las superficies de jugador y residente a igual profundidad en una sola cámara para cada luz. Conservar la posición, escala, identidad y pose entre las tres tomas. Registrar las diferencias de material y los límites de la comparación.

## Límites y reversión

La resolución y las matrices fijan la escala de la prueba. El área proyectada es continua. La cobertura se mide en centros de píxel y puede variar al mover la cámara. Los empates a profundidad idéntica cuentan como posibles contribuciones. El filtro de imagen y la oclusión en pantalla pueden cambiar más píxeles que los cubiertos directamente.

Los controles añaden lecturas de GPU y dibujos de diagnóstico en una página de pruebas independiente. No miden tiempos ni memoria en hardware físico. Para revertir, retirar esta unidad de QA y sus dos encuadres adicionales. No hay migraciones ni que reconstruir el juego.
