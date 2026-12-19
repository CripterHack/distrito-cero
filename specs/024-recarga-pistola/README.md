# 024 · La mano de apoyo durante la recarga de pistola

[DC-009 y DC-010](https://github.com/CripterHack/distrito-cero/issues/6) · [Contacto y animaciones de equipo](../003-weapon-contact/spec.md) · [Anatomía de las manos](../023-manos-anatomicas/README.md)

## Escenario

Al recargar con la pistola baja, la mano izquierda y el cargador deben permanecer delante de la cintura. En v0.20.47, en el 52 % de la acción de Nómada y Aurora con peso de apuntado 0,2, ambos desaparecían dentro del pantalón. La mano derecha también cortaba la ropa. El problema afectaba a la entrada en guardia y a la recuperación final.

## Criterios

- Mantener las manos y el cargador fuera del volumen central del vestuario en los dos cortes, con las complexiones de referencia y sus extremos. Comprobar de pie y en cuclillas.
- Conservar el agarre de la pieza, los 49 huesos, la duración de 1,25 s y la postura inicial al final de la acción. En los recorridos controlados a 60 Hz, mantener por debajo de 30 mm el paso de cada palma y del centro del cargador. Durante el agarre, el error de contacto con su ancla debe permanecer por debajo de 12 mm.
- Conservar puntería, disparos, munición, guardados y selección de equipo. Comprobar también la recarga inmediata tras seleccionar la pistola, con desplazamiento del jugador.
- Revisar la silueta en el motor con el arma completa. Incluir una vista lateral que permita distinguir una mano delante de la cintura de otra escondida en la ropa.

[Diseño](plan.md) · [Tareas](tasks.md) · [Geometría](geometria.md) · [Movimiento y límites](evidence.md) · [Comparación en el juego](../../qa/reload-v02048/README.md)
