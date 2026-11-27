# El jugador y el residente del Mercado

El jugador aparece junto al residente en la misma calle. En la v0.20.31 la chaqueta del avatar parece ajustada al torso y las piernas dibujan tubos lisos. El ceño pierde definición incluso en el creador. El objetivo es que los dos personajes pertenezcan a la misma dirección de arte y que el jugador siga teniendo identidad propia al cambiar materiales, complexión o peinado. [Benchmark de anatomía y materiales](../002-character-benchmark/spec.md).

| Situación | Comprobación |
| --- | --- |
| Un personaje entra en la calle con corte urbano | La chaqueta, camiseta, vaqueros y zapatos siguen los 49 huesos del jugador al caminar, sentarse y mover los brazos. La cabeza, las manos, los ojos y el cabello corresponden a su identidad. |
| El jugador cambia el corte o el tinte en el creador | Ambos cortes mantienen los controles de piel, complexión, cuello, pelo y vestuario. Las paletas de chaqueta y pantalón son independientes. Guardar, cargar y cancelar conservan la identidad prevista. |
| Se carga una partida de la versión anterior | Los rasgos y los colores guardados se conservan. El corte urbano es el valor por defecto cuando falta ese campo. |
| La cámara se acerca | Comparar al jugador y al residente en el mismo renderer y bajo la misma luz. Comprobar cejas y párpados, pliegues de tela, muñecas, escote y siluetas desde ambos lados. |
| Se restaura WebGL | Las prendas recuperan los buffers y mapas en el nuevo contexto. El juego portátil funciona sin solicitudes externas. |

La referencia es el [civil de Higgsfield/Tripo](../../assets/higgsfield-20261125/manifest.json) ya integrado. La unidad prolonga el merge `137c913` del PR #75. Para volver a la v0.20.31, se puede reconstruir ese commit en otra rama. El sistema de partidas sigue usando apariencias de versión 1.
