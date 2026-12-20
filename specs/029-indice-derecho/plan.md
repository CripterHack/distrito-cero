# Plan de contacto

1. Reproducir el defecto en el sistema local del objeto con la piel deformada por cuaterniones duales y registrar un fallo de regresión. Separar la proximidad de la yema y el mínimo de todo el dedo.
2. Calibrar las tres flexiones y la separación lateral como función del peso de la pulsación. Una mezcla recta entre dos poses válidas vuelve a atravesar la esquina del cargador. Conservar el parámetro de esa curva al capturar la mano para los relevos.
3. Verificar el volumen ocupado por el tambor del revólver. Si invade la trayectoria común, ajustar sólo su posición visual y exigir que el resto de la geometría coincida con la versión anterior. Regenerar el kit desde la misma fuente.
4. Contrastar con las cámaras de WebGL, inspeccionar intersecciones de triángulos y repetir con movimiento real de la simulación. Comprobar el paquete, las partidas y los contratos de la entrega.

La reversión recupera el montaje, la geometría y la versión de v0.20.52 mediante la reversión del PR completo. Regenerar el kit con `python3 tools/export_contact.py` y el juego con `python3 build.py`. No hay migración de partidas.

## Ajustes tras reproducir el movimiento

El cierre dirigido sólo por el botón se interrumpía en los toques breves. Se aprovecha la caída del retroceso visual para completar el movimiento sin añadir un temporizador. El peso se reinicia al equipar y su objetivo se libera al recargar.

Subir el tambor deja la mano de apoyo por debajo durante la recarga. Se ajusta el punto de apoyo, la elevación del índice izquierdo y el paso de la palma por debajo del guardamonte. El origen de las trazas conserva la referencia anterior. Al cambiar con el dedo elevado, se mezcla la elevación capturada.

En guardia baja, el retroceso del revólver al recargar acercaba las manos al pecho. Se adelanta el montaje durante la recarga en proporción inversa al peso de apuntado. Comprobar el recorrido al 13 % y el agarre central tanto en las palmas del rig como en las superficies de la ropa.

La primera variante de pulgar extendido mejoró la silueta de perfil, pero invadió la base del índice en las últimas fases del cierre. La calibración final evalúa ambos dedos juntos. Se conservan las comprobaciones anteriores de proximidad al núcleo de la empuñadura y se añaden medidas de las superficies vecinas y de la deformación de la piel.
