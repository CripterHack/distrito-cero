# Recursos de Distrito Cero

La mano de primer plano de v0.20.47 se reconstruye con [un recorte anatómico y pigmento de licencia CC0](anatomy-source/hands.md). Los datos anteriores siguen sirviendo a los niveles de detalle de distancia.

Este directorio conserva insumos de autoría, bases geométricas, exportaciones GLB y referencias de QA de varias versiones. La versión de juego que usa estos recursos es **v0.20.54**.

El [sedán](dc-native-sedan.glb) y el [equipo](dc019-equipment.glb) se reconstruyen desde las mallas del juego. Las [notas de autoría](../docs/project/ASSETS.md) separan la geometría exportada de la iluminación, el movimiento y la síntesis de sonido que se ejecutan al jugar.

El tambor del revólver sube 25 mm en el modelo del juego y en el kit de equipo. El [gesto del índice derecho](../specs/029-indice-derecho/README.md) se calcula al animar el personaje. Las mallas de Nómada, Aurora y los residentes conservan sus pesos y esqueleto.

El [ajuste de recarga de v0.20.52](../specs/028-recarga-cargadores/evidence.md) modifica la postura en el motor. Conserva las mallas del equipo, los dos jugadores, los residentes y la ropa.

La [exportación de equipo](dc019-equipment.glb) reúne 13 objetos y 13.808 triángulos. Los prismáticos incorporan dos oculares huecos con el cristal retranqueado. Las posiciones de los tubos delanteros se conservan. [Fuente, verificación y coste](../docs/project/ASSETS.md).

Se ajustan la cazadora y el vaquero de Nómada y el pantalón entallado de Aurora al preparar las mallas. Se conservan los originales, las texturas y las acciones de los perfiles. [Detalle de los pliegues](../specs/019-pliegues-en-movimiento/README.md).

En Nómada, el GLB incluye los pesos del panel lateral izquierdo. El ajuste al sentarse y el reflejo de la cazadora se calculan durante el dibujo en WebGL. [Alcance de la exportación](mercado-20261126/jugador-portatil.md).

Los pesos de la cadera, la forma de la cintura y el apoyo de las mangas se ajustan al preparar la ropa del jugador para WebGL y la exportación. [Ajuste de las prendas](../specs/017-ajuste-prendas/README.md).

Los [perfiles de jugador](mercado-20261126/jugador-portatil.md) incorporan los cambios de contorno de la cara, tono de piel y caída de los vaqueros del creador. [Comparación con el residente bajo las mismas luces](../qa/player-studio-v02040/README.md).

El Taller del Mercado y la marquesina tienen originales 4K, procedencia y métricas en [mercado-20261126](mercado-20261126/).

El [escaparate modular «La Esquina»](mercado-20261126/escaparate-esquina.glb) incluye las dos vitrinas de la fachada, estanterías, productos y el rótulo que se ve desde la acera. [Ficha y dimensiones del modelo](mercado-20261126/escaparate-esquina.md) · [Iluminación nocturna dentro del juego](../qa/mercado-vitrinas-noche/README.md).

El [civil del Mercado](higgsfield-20261125/character-walk.glb) tiene un rig de 49 huesos y seis animaciones. Las dos frenadas permiten examinar el último paso con el apoyo izquierdo o derecho antes de la media vuelta. Sus dos mallas de juego, los materiales y las poses se reconstruyen desde ese GLB. Las dos distancias comparten la geometría de la cabeza. [Comparación de los modelos](../qa/portable-face-lod-v02039/README.md) · [Modelo, recorrido y validación](../specs/007-mercado-braking/README.md).

El pigmento de los iris, la piel de los párpados y el borde de las pestañas proceden de la cara del mismo civil. Se pueden comparar en el personaje de calle al cambiar la dirección de su mirada y al parpadear. [Mirada](../specs/013-mirada-del-residente/README.md) · [Parpadeo](../specs/014-parpadeo-del-residente/README.md).

El corte urbano del jugador deriva de las prendas del mismo civil. El juego usa cuatro mallas ajustadas al esqueleto nativo y tres mapas de 1024 × 1024 para color, normales y propiedades del material. El rostro, las manos y el cabello vienen del creador. [Receta de los mapas](../tools/prepare_player_outfit_maps.py) · [Identidad y vestuario](../specs/008-jugador-personalizable/README.md).

El corte entallado toma como referencia el relieve de las prendas urbanas en los hombros, los codos y las rodillas. [Referencia y criterios](../specs/012-pliegues-del-vestuario/README.md).

El pelo se genera a partir de la anatomía del jugador. [Geometría, materiales y revisión de la coronilla](../specs/011-coronilla-y-mechones/README.md).

Los modelos editables de Nómada (Urbano) y Aurora (Entallado) incorporan las mallas del perfil, materiales PBR, 49 huesos y once acciones. La receta parte del HTML jugable y genera un GLB por apariencia. [Exportación de los perfiles del jugador](mercado-20261126/jugador-portatil.md).

Los dos niveles del [residente editable de calle](mercado-20261126/residente-de-calle.md) se exportan con los mapas de su ropa y rostro y las seis animaciones de su esqueleto. Se pueden comparar con Nómada y Aurora a la misma escala en Blender.

El [sedán distante con ejes articulados](dc-native-sedan-far.glb) corresponde a la malla que se activa a 66 m en el juego. [Mediciones y receta](../qa/sedan-axles-v02031/README.md).

El índice rector está en [docs/project/ASSETS.md](../docs/project/ASSETS.md). La geometría humana del runtime está embebida en `src/hero-asset.js`, junto a materiales y generación de peinados en sus módulos. `dc019-equipment.glb` es el kit de equipamiento de esta base. Los GLB humanos anteriores son referencias/exportaciones históricas, no un exportador de todas las funciones del creador actual.

Para construir el juego: `python3 build.py`. Para reconstruir el kit actual: `python3 tools/export_contact.py`. No ejecutar una receta de otra versión sobre las fuentes actuales sin verificar su contrato y su insumo.

Preservar `anatomy-source/`, los baselines y las atribuciones hasta demostrar que una migración puede reproducir los assets sin ellos. El HTML no solicita esos archivos por red. No se distribuyen fuentes tipográficas. La política de licencia global pendiente está en [LICENSING](../docs/project/LICENSING.md).

La nueva superficie palma/pulgar está en el recurso canónico y su receta `tools/refine_thenar.py`. Los GLB humanos anteriores no se presentan como una exportación de v0.20. El kit `dc019-equipment.glb` se regeneró en v0.20.2 por la culata del rifle y se actualiza en v0.20.3 por las culatas de SMG, escopeta y sniper. El rifle y las demás familias conservan su geometría, al igual que el modelo humano.

## Extensión 0.20.3

El kit de esa entrega conservaba 13 equipos y 9,888 triángulos. Se revisan sólo las culatas cosméticas de SMG, escopeta y sniper. Rifle y demás familias conservan sus geometrías. [Contrato de autoría](../docs/adr/0004-longarm-family-docks.md). Las exportaciones anteriores mantienen su carácter histórico.
