# 025 · Continuidad al soltar y cambiar de equipo

[Anatomía y materiales · #5](https://github.com/CripterHack/distrito-cero/issues/5) · [Contactos y recargas · #6](https://github.com/CripterHack/distrito-cero/issues/6) · [SPEC-003](../003-weapon-contact/spec.md)

El objetivo es que la postura del jugador, el objeto que lleva y el efecto de su acción concuerden al cambiar de estado. La referencia es [v0.20.48](https://github.com/CripterHack/distrito-cero/commit/6f08a7992ddab95cea35c5e1b356e3d02c60b732). Se mantienen el esqueleto, la personalización, la simulación de impactos y el contrato de partidas.

## Criterios de aceptación

- Al soltar el apuntado de los prismáticos, las dos manos deben acompañar el instrumento sin doblarse hacia atrás. Mantener el apoyo ocular y comprobar la postura agachada.
- Al elegir un arma compatible durante la extracción de la pistola, conservar la pose de partida y el contacto con el cargador mientras retorna. Una reselección debe partir de la pose visible. La cancelación no transfiere munición.
- Al disparar la pistola en guardia baja, la traza visible debe nacer en el destello. El origen lógico y el impacto permanecen intactos. Si un muro se interpone antes de la boca visible, conservar el impacto y evitar efectos que aparenten salir al otro lado de la pared.
- Conservar las transiciones y los límites de alcance ya comprobados. Verificar tanto el montaje como el resultado del motor bajo la misma cámara antes y después.

[Plan](plan.md) · [Tareas](tasks.md) · [Resultados y límites](evidence.md)
