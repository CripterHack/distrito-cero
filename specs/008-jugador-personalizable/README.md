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

## Visita jugable al Mercado

Abre el HTML y entra en **Mis partidas → Importar JSON**. Selecciona una de las dos partidas de demostración y pulsa **Jugar** en su tarjeta. Aparecerás a pie a 3,77 m del residente. En **Pausa → Editar personaje** puedes cambiar el corte o uno de los tintes y volver a la misma calle para ver el resultado.

- [Nómada · Urbano](partidas/nomada-urbano.json) lleva chaqueta petróleo, vaqueros índigo y pelo corto.
- [Aurora · Entallado](partidas/aurora-entallado.json) lleva chaqueta salvia, pantalón tierra y pelo cobrizo peinado hacia atrás.

## Coste de la versión jugable

El HTML pasa de 11.606.306 a 13.232.946 bytes (+1.626.640, un 14,0 %). El corte urbano representa 7.526 triángulos en cuatro lotes. Sustituye a los cinco lotes de ropa del corte entallado en la instancia del jugador. Cabeza, manos y peinado siguen la selección del creador. Las tres texturas de 1024 × 1024 se comparten entre todos los tintes. Sus niveles mip completos en RGBA8 ocupan 16 MiB en total antes de cualquier sobrecoste del controlador.

## Reproducción

Desde la raíz del repositorio, los siguientes comandos regeneran la geometría del vestuario en un archivo temporal, comprueban sus mapas y recorren el creador y el catálogo con Chromium. Para las tareas de autoría se requieren Node y las dependencias de desarrollo del proyecto. La ejecución del juego usa los recursos integrados en el HTML.

```sh
python3 build.py --check
mkdir -p artifacts/player-check
python3 tools/prepare_player_outfit.py artifacts/player-check/outfit.js
cmp artifacts/player-check/outfit.js src/player-outfit-data.js
python3 tools/prepare_player_outfit_maps.py --check
python3 tests/player_identity_browser.py --out artifacts/player-check/identity
```

La regresión geométrica comprueba escote, puños y uniones en seis poses. En el extremo de la cadera trasera una arista de 13,6 cm llega a 23,3 cm al sentarse. El escote urbano también merece revisión a muy corta distancia. La paridad artística y el coste por fotograma se evalúan en la escena de calle y sobre una GPU física. [Secuencia de párpados y mediciones](../../qa/player-eye-fit/README.md).


## Comparación en el juego

La galería reúne las vistas del rostro y el vestuario, una cámara compartida en la acera y una marcha de 25 fotogramas de cada versión. Los dos recorridos duran 1,60 s y conservan el mismo encuadre y fase. El jugador avanza 2,158 m y el residente 2,160 m. [Galería de calle y secuencia animada](../../qa/player-fidelity/README.md) · [Modelos editables y materiales de Blender](../../assets/mercado-20261126/jugador-portatil.md).
