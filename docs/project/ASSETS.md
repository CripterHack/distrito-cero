# Inventario y política de recursos

## Modelos y sonido del Mercado · v0.20.54

- El [sedán cercano](../../assets/dc-native-sedan.glb) deriva del vehículo ya incorporado al proyecto y de las piezas originales en [reactive-renderer.js](../../src/reactive-renderer.js). Contiene 66 instancias y 18.418 triángulos. [Alcance de la exportación y medidas](../../specs/030-mercado-audiovisual/vehiculos.md).
- El [kit](../../assets/dc019-equipment.glb) contiene 13 objetos, 78 mallas y 13.808 triángulos. Se reconstruye con `python3 tools/export_contact.py`. [Piezas, medidas y contactos](../../specs/030-mercado-audiovisual/equipo.md).
- Las fachadas se instancian por sectores. El logotipo y los controles se dibujan con SVG en el propio documento. El cielo, los reflejos, las luces y las gotas se generan en WebGL. El mezclador sintetiza los sonidos con [Web Audio](../../src/audio.js). Las grabaciones de QA sirven para escuchar una secuencia reproducible.
- Se conservan [el material de partida de los vehículos](../../assets/higgsfield-20261125/manifest.json) y [la procedencia del residente](../../assets/mercado-20261126/generacion.json). Esta revisión no añade archivos de procedencia externa. El seguimiento visual del residente requiere la posición del jugador durante la partida.

## Tambor del revólver · v0.20.53

El [kit de equipo de v0.20.53](https://github.com/CripterHack/distrito-cero/blob/f79f745e87260b9a13535c8b29515faa274fd0af/assets/dc019-equipment.glb) procede de [equipment-geometry.js](../../src/equipment-geometry.js), geometría original del proyecto. La posición vertical del tambor sube 25 mm para que el índice no lo atraviese al flexionarse. Se conservan el radio, la longitud, los materiales y los otros doce objetos. La coordenada vertical de textura acompaña la posición como en las demás piezas. El ajuste de los dedos se calcula en el juego.

Se reproduce en esa revisión con `python3 tools/export_contact.py`. El archivo ocupa 1.052.764 bytes y contiene 13 objetos, 78 mallas y 10.400 triángulos. SHA-256 `210fc80d26019f4df30dbff4f92a35f1e5c21043096de25d96357b3999a034b9`. [Comprobaciones de geometría y contacto](../../specs/029-indice-derecho/evidence.md).

## Oculares de los prismáticos · v0.20.51

Se reconstruye [dc019-equipment.glb de v0.20.51](https://github.com/CripterHack/distrito-cero/blob/9c7e207659ffcafd6396ecf6eab6e273d3c8b021/assets/dc019-equipment.glb) con `python3 tools/export_contact.py` desde la [geometría original del juego](../../src/equipment-geometry.js). Tiene 1.052.764 bytes y SHA-256 `f792b9d6397b53cfe807ba7238cc52837de66d8c1e1c1f55deac27e2883a5ea9`. El instrumento pasa de 588 a 1.100 triángulos por los bordes huecos, el anillo y el cristal. El kit completo suma 10.400 triángulos en 78 mallas. Se mantienen los materiales, los otros doce objetos, las mallas humanas y las licencias. La [prueba de geometría](../../tests/longarm-families.test.cjs) registra la nueva huella de los prismáticos. [Validación y comparaciones](../../specs/027-movimiento-prismaticos/evidence.md).

## Manos del jugador · v0.20.47

La [fuente anatómica y el pigmento](../../assets/anatomy-source/hands.md) provienen de HM08 y Aksel Skin. La silueta y los pesos se reconstruyen sin red. Al crear los búferes de primer plano, `PlayerHands` sustituye a `skin` y `nails`. Los datos de `HeroAsset` siguen alimentando los niveles lejanos. El residente del Mercado conserva su malla y animación Higgsfield. [Manos y muñecas](../../specs/023-manos-anatomicas/README.md).

## Unión de las prendas con las manos y el cuello · v0.20.46

El decodificador de piel que comparten el jugador y los peatones genéricos cercanos ensancha el dorso y recoge el lado del pulgar. La preparación de la cazadora separa el pliegue posterior del cuello de su forro. Las coordenadas fuente se conservan para reproducir los cambios. Las mallas del residente del Mercado, las texturas, el catálogo y los materiales se mantienen. [Cuello y puños](../../specs/022-cuello-y-punos/README.md) · [Comparación en el motor](../../qa/collar-v02046/README.md)

## Movimiento del corte urbano · v0.20.45

El ajuste de la cazadora de Nómada lee las rotaciones y traslaciones del esqueleto existente. Solo actúa en el material 54 del jugador. Se conservan las mallas, los UV, las texturas y las acciones de los perfiles editables de v0.20.44. La galería muestra también el residente del Mercado a su lado, con iluminación compartida. [Mangas en movimiento](../../specs/021-mangas-en-movimiento/README.md) · [Sisa y codo en WebGL2](../../qa/sleeves-v02045/README.md)

## Hombros y cuello · v0.20.44

La forma de la cazadora y los pesos de las dos prendas urbanas se ajustan al cargar las mallas. La complexión se aplica después, con la misma transición en CPU y en el sombreador del material 54. El pantalón entallado cambia en la parte delantera del tiro. Se conservan los mapas, los UV, el esqueleto de 49 huesos y las fuentes originales de los tres personajes. [Caída de los hombros](../../specs/020-caida-hombros/README.md) · [Comparación en WebGL2](../../qa/shoulders-v02044/README.md)

## Sisa, cadera y pernera · v0.20.43

Las mallas del jugador se preparan con el mismo código al cargar el juego y al exportar. El cambio del entallado alcanza también al detalle cercano de los peatones nativos que usan esa prenda. Se mantienen intactos los originales del residente de Higgsfield y Tripo. [Perfiles editables](../../assets/mercado-20261126/jugador-portatil.md) · [Pliegues en movimiento](../../specs/019-pliegues-en-movimiento/README.md).

## Costado y sisa · v0.20.42

La cazadora reutiliza el material 54 del conjunto derivado del residente de Higgsfield y Tripo. La flexión se calcula en WebGL a partir de los pesos existentes, de la postura y de la complexión. Sólo cambian los pesos del vaquero en el modelo exportado. [Perfiles editables](../../assets/mercado-20261126/jugador-portatil.md) · [Holgura del corte urbano](../../specs/018-holgura-urbana/README.md).

## Prendas en movimiento · v0.20.41

`src/garment-fit.js` aplica el reparto del giro de cadera y ajusta el bajo del entallado. `src/jacket-fit.js` ajusta la cazadora derivada del residente de Higgsfield/Tripo. Se reutilizan los originales, los mapas y el esqueleto. Los GLB del jugador se exportan desde los búferes resultantes. [Procedencia y reproducción](../../assets/mercado-20261126/jugador-portatil.md) · [Comparación en movimiento](../../qa/garment-motion-v02041/README.md).

## Jugador y residente · v0.20.40

El contorno del jugador se calcula en la malla HM08 de MakeHuman, con la piel Aksel de Mindfront. Los dos GLB del jugador se generan a partir de los mismos búferes que usa el creador. La referencia de escala, ropa urbana y luz es el residente de Higgsfield/Tripo. La luz que recibe en la calle se calcula en WebGL. Se conservan los originales, los mapas, las UV y las 49 articulaciones. [Procedencia y reproducción](../../assets/mercado-20261126/jugador-portatil.md) · [Vistas de estudio](../../qa/player-studio-v02040/README.md).

## Cabeza del residente · v0.20.39

Las dos mallas derivan del civil de Higgsfield/Tripo de 49 huesos. El conversor comparte la cabeza y recupera los pliegues de la nuca del original. Las texturas de los GLB se empaquetan al exportar según las islas UV que utilizan las dos mallas. [Original y procedencia](../../assets/higgsfield-20261125/manifest.json) · [Conversión](../../tools/prepare_market_ped.cjs) · [Modelos editables](../../assets/mercado-20261126/residente-de-calle.md).

## Párpados del residente · v0.20.38

El punto de partida es el GLB con rig del civil de Higgsfield/Tripo que se usa en el Mercado. Cada ojo se reconstruye con la textura de su propio lado de la cara, incluidas las pestañas y la piel que cubre el iris. [GLB original](../../assets/higgsfield-20261125/character-walk.glb) · [Receta del atlas](../../tools/prepare_market_eyes.py) · [Criterios del parpadeo](../../specs/014-parpadeo-del-residente/README.md).

## Ojos del residente · v0.20.37

Las referencias de ambos iris proceden de la cara 4K del mismo civil de Higgsfield que se dibuja en el Mercado. El pigmento y las aberturas se reconstruyen a partir de los tres fragmentos UV revisados en v0.20.34. [Original y procedencia](../../assets/higgsfield-20261125/manifest.json) · [Autoría del residente](../../assets/mercado-20261126/residente-de-calle.md).

## Cabello del jugador · v0.20.35

Las guías, la superficie de la raíz y las puntas se crean a partir de la malla craneal del proyecto y se comparten con los peatones nativos. El corte corto de Nómada y el peinado de Aurora se revisan junto al civil original de Higgsfield/Tripo. [Procedencia y referencia visual](../../specs/011-coronilla-y-mechones/README.md).

## Rostros del Mercado · v0.20.34

El jugador emplea la piel Aksel CC0 de Mindfront sobre la cabeza HM08 de MakeHuman. El civil y la ropa urbana proceden del residente de Distrito Cero generado con Higgsfield/Tripo. La nueva revisión recupera detalles de estas fuentes en los modelos que se dibujan en la calle. [Procedencia, comprobaciones y autoría](../../specs/010-rostros-del-mercado/README.md).

## Atlas facial canónico · v0.20.23

El [atlas nativo](NATIVE-FACE-ATLAS.md) sustituye las UV y mapas de face con
procedencia reproducible. Conserva geometría, rig y grupos LOD originales;
el exportador vigente lee los mismos mapas embebidos. Las fuentes anatómicas
y derivados anteriores quedan como historia, sin sobrescrituras.

## Derivado de autoría con UV reproyectadas

La receta produjo nuevas cartas UV y mapas para la cara, con huellas de las fuentes y conservación del rig. En ese derivado se verificaron cero triángulos con UV degeneradas. El atlas que el juego incorporó posteriormente está documentado en [Atlas facial canónico](NATIVE-FACE-ATLAS.md). [Receta y límites del derivado](UV-REBAKE.md) · [Auditor de cartas colapsadas](../../specs/002-character-benchmark/plan-uv-audit.md).

## Procedencia de los modelos de Higgsfield

El 25 de noviembre de 2026 se generaron un civil y un sedán para su evaluación. Se conservan los identificadores de los trabajos, sus parámetros, las huellas de los originales y los resultados de inspección. [Manifiesto de generación](../../assets/higgsfield-20261125/manifest.json) · [Registro de autoría](HIGGSFIELD-ASSETS.md).

El civil que aparece en el Mercado deriva de un GLB de autoría con esqueleto y animaciones. El juego incorpora dos mallas del residente y seis acciones. El corte urbano del jugador reutiliza la chaqueta, camiseta, vaqueros y zapatos adaptados al esqueleto del avatar. [GLB de autoría](../../assets/higgsfield-20261125/character-walk.glb) · [Exportar las mallas del residente](../../assets/mercado-20261126/residente-de-calle.md) · [Exportar al jugador con el vestuario de su partida](../../assets/mercado-20261126/jugador-portatil.md).

## Categorías

**Canónico del runtime:** `src/hero-asset.js`, `src/human-materials.js`, `src/hair-geometry.js`, `src/vehicle-asset.js` y las recetas de `visual-geometry.js` / `equipment-geometry.js`. En el reparto también se incorporan los datos de `src/market-ped-data.js` y `src/player-outfit-data.js`. El build incluye estas mallas dentro del HTML.

**Insumos conservados:** `assets/anatomy-source/`, `assets/hero-v010-baseline.js`, `hero-v012-baseline.js`, `hero-v013-baseline.js`, `hero-v014-baseline.js`. No borrar por considerarlos duplicados sin reconstruir las recetas que los consumen.

**Intercambio/exportación:** los GLB `dc09-*` a `dc019-*` son exportaciones de versiones concretas. `assets/dc019-equipment.glb` corresponde al equipamiento actual. `assets/dc016-human-traits.glb` conserva el humano neutral exportado en v0.16, no las poses de manejo añadidas después. No existe una exportación universal de todo el creador.

**Comparación:** `assets/baseline-v018.html` es sólo referencia de QA, no dependencia de la partida. `qa/v*/` conserva capturas, clips, informes y fallos documentados.

## Procedencia

Cabeza y mapas anteriores remiten a MakeHuman HM08 y Aksel Skin, con atribuciones y huellas en `assets/ATTRIBUTION-v09.md`. El resto de la anatomía y las recetas procedurales tienen el historial descrito por versión. No se añaden permisos nuevos durante esta publicación. Un asset artístico es dato, no una librería de runtime.

## Pipeline requerido para nuevos recursos

Referencia autorizada → modelo de autoría → topología y UV → materiales → rig/weights → poses correctivas → LOD → proxies y anclas → GLB validado → conversión controlada → integración real → medición → evidencia comparable.

Cada asset debe tener ID estable, autor, procedencia, licencia, modificación, huella de origen, unidades/ejes, presupuesto por LOD, versión del rig, mapas y reglas de colisión. Registrar qué función está sólo en runtime y qué viaja en la exportación.

La convención actual es Y-up, metros y +Z adelante. En Blender revisar conversión desde Z-up, transforms aplicadas, inverse binds, nombres y pivotes. Validar PNG/WebP y la interpretación de albedo frente a mapas lineales. No utilizar mapas de color como mapas de normales por apariencia.

## Presupuestos de trabajo

La base tiene 49 huesos y humano/peinado de detalle alto por debajo de 100,000 triángulos según la entrega de Rasgos. El kit de v0.20.51 tiene 10.400 triángulos en trece equipos. Son referencias de coste, no reglas universales ni garantía de rendimiento. La decisión sobre resolución y geometría se toma por tamaño en pantalla, número simultáneo y frame time, no por perseguir una cifra de polígonos.

No añadir decodificadores de compresión externos al HTML sin una decisión aprobada. La optimización de autoría puede producir buffers nativos listos para usar. Medir overdraw de pelo, slots de material, draw calls, texturas compartidas y coste del skinning.

## Almacenamiento del repositorio

La primera importación se conserva íntegra, con sus recursos históricos. Los modelos de autoría incorporados después se identifican por su procedencia y su huella. No se activó Git LFS ni se contrataron servicios. Para crecimiento posterior, proponer LFS o releases para binarios pesados con una decisión de cuota, coste y reproducibilidad. No versionar secuencias de frames sin comprimir ni nuevas copias del juego completo en cada PR.

Referencias técnicas: [glTF 2.0](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html), [validador Khronos](https://github.com/KhronosGroup/glTF-Validator), [archivos grandes en GitHub](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github).

## Correctivo canónico de la almohadilla de la mano

`tools/refine_thenar.py` y `assets/thenar-contour-source.json` producen un correctivo local de posición/normal del recurso humano. No alteran sus pesos ni su rig. Ejecutar `--check` junto al rebinding de prendas para verificar autoría. Ver [THENAR-SURFACE.md](THENAR-SURFACE.md). Las exportaciones humanas antiguas permanecen históricas y no reciben silenciosamente esta modificación.
