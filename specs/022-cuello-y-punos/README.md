# 022 · Unión del cuello y salida de los puños

[DC-005](https://github.com/CripterHack/distrito-cero/issues/5) · [Referencia de recarga](../021-mangas-en-movimiento/nomada.json)

En v0.20.45 el hombro izquierdo atraviesa el borde posterior del cuello al inicio de la recarga. Al salir de las mangas, la muñeca del jugador se estrecha bruscamente antes de unirse a la palma. La referencia de las proporciones y los materiales sigue siendo el residente del Mercado.

## Criterios

- Con el perfil de fábrica de Nómada, al revisar las 40 muestras de la recarga, la unión del hombro y el cuello debe conservar su continuidad sin cruces entre caras no adyacentes de la cazadora. Conservar las pruebas de otras complexiones, giros y asiento.
- Con los dos cortes de ropa, al pasar del antebrazo a la mano, la piel debe formar una transición gradual sin alterar la posición de los dedos ni el apoyo de la mano. Inspeccionar el resultado en el motor.
- Conservar los parámetros del creador, los UV, la topología, los 49 huesos, la lógica del equipo, las partidas y las mallas del residente del Mercado. Evitar trabajo adicional por fotograma, texturas o llamadas de dibujo.
- Registrar las combinaciones observadas, la comparación con v0.20.45 y los límites. No se incluye una simulación dinámica de colisiones de tela.

[Plan](plan.md) · [Tareas](tasks.md) · [Mediciones](evidence.md) · [Imágenes en el juego](../../qa/collar-v02046/README.md)
