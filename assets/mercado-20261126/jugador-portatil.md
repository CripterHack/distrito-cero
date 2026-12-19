# Modelos editables del jugador

Desde v0.20.47, los dos perfiles exportan las nuevas superficies de piel y uñas y el mapa de pigmento de la mano. El tono de cada perfil se incorpora al PNG. Ambos perfiles incluyen los pesos revisados de la manga. En Aurora, el ribete está en la malla `pants` y comparte el giro con la tela de `jacket`. Nómada también incorpora el nuevo borde del puño. Los clips del GLB son los de la biblioteca de autoría. Los cambios de gesto que calcula el juego en vivo se revisan en la [galería en WebGL](../../qa/hands-v02047/README.md). [Fuentes y reproducción](../anatomy-source/hands.md).

En v0.20.46 la malla de piel de ambos perfiles incluye el volumen corregido de la muñeca. La cazadora de Nómada incorpora el ajuste del borde posterior del cuello. Ambos cambios se aplican en reposo. Se conservan el esqueleto, los pesos, los UV y las acciones. Las correcciones de tela que dependen de la postura siguen requiriendo el paso de deformación del motor. [Cuello y puños](../../specs/022-cuello-y-punos/README.md).

En v0.20.45 el ajuste de sisa y codo se calcula con la postura del jugador después de la deformación por cuaterniones duales. Los GLB conservan las mallas de reposo y los pesos de v0.20.44. Al abrirlos en un editor glTF se necesita reproducir ese paso adicional para obtener la holgura que muestra el juego. [Mangas en movimiento](../../specs/021-mangas-en-movimiento/README.md).

En v0.20.44 Nómada incorpora las nuevas posiciones, normales y pesos de la cazadora y el ajuste de una puntada compartida con la camisa. En Aurora cambian los pesos del tiro. Para comparar con el juego hay que usar la misma pose y la deformación por cuaterniones duales. Algunos visores glTF usan mezcla lineal y todavía muestran cruces al sentarse o correr. [Caída de los hombros](../../specs/020-caida-hombros/README.md).

En v0.20.43 el GLB de Nómada lleva la sisa suavizada, la nueva transición del codo y los pesos del panel derecho del vaquero. El de Aurora incluye los pesos de rodilla y forro. Los visores glTF pueden usar deformación lineal. El juego usa cuaterniones duales y conserva la corrección para sentarse con los brazos libres. El giro con objetivos de mano se comprueba en el motor. [Pliegues en movimiento](../../specs/019-pliegues-en-movimiento/README.md) · [Giro y zancada](../../qa/steering-fit-v02043/README.md).

En v0.20.42 cambian los pesos de dos puntos del vaquero de Nómada y sus copias de UV. Para revisar la caída de la manga con los brazos libres, usar la [secuencia de WebGL](../../qa/urban-fit-v02042/README.md). El GLB contiene la malla en reposo y las acciones del rig. El ajuste según la flexión y la respuesta de la tela al reflejo del cielo son propios del motor. [Holgura del corte urbano](../../specs/018-holgura-urbana/README.md).

Desde v0.20.41 los dos GLB llevan los pesos corregidos de los muslos y la pelvis. En Nómada se modifica la cara interior de las mangas y el costado. En Aurora cambian el bajo, la cinta y los dientes de la cremallera. Las correcciones ya están aplicadas al exportar. Para revisar los contactos, comparar la misma acción en el visor y en el juego. [Ajuste de las prendas](../../specs/017-ajuste-prendas/README.md) · [Comparación en movimiento](../../qa/garment-motion-v02041/README.md).

**Nómada · Urbano** lleva la cazadora, camiseta, vaqueros y zapatos del conjunto urbano. **Aurora · Entallado** lleva la chaqueta y el pantalón del patrón entallado, con su calzado y herrajes. Cada GLB conserva la cara, las manos, la forma corporal, el iris, el peinado y los tintes que usa ese perfil en el creador.

La receta abre el HTML autónomo en Chromium/WebGL2, identifica las mallas dibujadas para cada perfil y lee sus buffers. El vertex shader de producción aplica los ajustes de volumen y los pliegues sobre la paleta de reposo. La receta hornea el pigmento facial, los iris y los tintes urbanos antes de la iluminación. Los mapas se integran como PNG dentro del GLB. Los conjuntos urbanos comparten sus mapas de normales y rugosidad-metal. Los tintes de chaqueta y vaqueros tienen imágenes de color independientes.

El rig tiene 49 articulaciones y conserva las once acciones procedurales del exportador humano. Para probarlo en Blender, importar cada GLB en una escena nueva, seleccionar su armadura y elegir una acción en el *Action Editor*. El juego usa cuaterniones duales y Blender importa deformación lineal de glTF. El parpadeo animado y la mirada se resuelven en el juego. El GLB conserva una pose ocular abierta y aproximaciones PBR editables de sus materiales.

En la piel clara de Aurora el pigmento de la frente y las mejillas puede superar el máximo representable en la textura editable. En ese caso el exportador comprime las altas luces preservando la proporción entre rojo, verde y azul. [Comparación con el pigmento nativo y reproducción](../../qa/player-face-gamut-v02033/README.md).

La ropa urbana deriva del residente generado con Higgsfield/Tripo. Las dos exportaciones usan la base craneal HM08 de MakeHuman y la piel Aksel de Mindfront, ambas CC0. El peinado, los ojos y las acciones proceden del jugador de Distrito Cero. [Origen del residente](../higgsfield-20261125/body-motion.md) · [Créditos de anatomía y piel](../ATTRIBUTION-v09.md)

Las cejas comparten con el juego la distribución de pelos y su cobertura filtrada. La implantación y las mechas reciben pigmento y rugosidad del material nativo. El GLB se exporta con una pupila de exposición intermedia. [Mechas y línea de nacimiento en Blender](../../qa/portable-groom-v02034/README.md) · [Pupila bajo tres luces en el juego](../../qa/player-pupil-v02034/README.md).

En v0.20.35 la raíz y las mechas conservan los valores intermedios de cobertura que calcula el juego en el nacimiento del pelo y en las puntas. Los mapas de la raíz se hornean a 1024 × 1024 y los de las mechas a 512 × 512. En glTF el eje U va de raíz a punta. Las imágenes y sus modos de repetición giran con las coordenadas para que el pigmento, la máscara y la rugosidad sigan cubriendo los mismos puntos del peinado. Los materiales incluyen tangentes MikkTSpace y la extensión opcional `KHR_materials_anisotropy` para el reflejo transversal a la fibra. Este modelo aproxima las dos contribuciones de brillo del shader del juego. Un visor con los materiales básicos de glTF conserva el color de pelo, la rugosidad y el recorte.

En el corte lateral 8 a volumen mínimo, la exportación se coteja con el conjunto de atributos que el juego enlaza a la malla. Las 9.720 esquinas de la raíz y las 33.480 del pelo coinciden con las del juego bajo la misma pose. Al desconectar el atributo de volumen, el control mide un desplazamiento de hasta 9,70 mm en la raíz y 11,13 mm en las mechas. [Medición sobre la compilación de entrega](../../qa/portable-groom-v02035/volumen.json).

En v0.20.36 el corte entallado usa una muestra del relieve de las mangas de la chaqueta y las perneras del vaquero del residente. El exportador lee el desplazamiento y la normal de cada vértice al extraer la malla de Aurora. Los colores siguen el tinte que el jugador guarda para cada prenda. La tabla de autoría se puede cotejar con su fuente mediante `python3 tools/prepare_fitted_relief.py --check`. [Criterios del vestuario y procedencia](../../specs/012-pliegues-del-vestuario/README.md).

En v0.20.40 el contorno y las normales de la cabeza se calculan por zonas, con anclajes estables en el párpado y la raíz del pelo. Los GLB incorporan la forma ya elegida para cada perfil, el pigmento de la cara ajustado a su tono y la transición central de los vaqueros. El editor del juego conserva los controles continuos. La iluminación de estudio y la de la calle se evalúan por separado. [Retratos y arcilla en Blender](../../qa/player-studio-v02040/README.md) · [Controles en WebGL](../../qa/player-range-v02040/README.md).

## Reproducción

Para el corte entallado, el exportador toma el color, la rugosidad y el relieve que calcula el juego sobre la chaqueta y el pantalón. Los guarda en tres mapas de 1024 × 1024 por prenda. Cada prenda utiliza su propia distribución UV para que el tejido de la espalda o una costura de la manga ocupe su lugar en el modelo importado. El fichero `tools/data/fitted-cloth-uv.npz` guarda esas coordenadas y las huellas de las prendas de origen. Si se modifica la malla fuente, se pueden regenerar con `python3 tools/prepare_fitted_cloth_uv.py` en un entorno de autoría con `xatlas==0.0.11`. [Frente y espalda en Blender, distancias entre islas UV y reproducción](../../qa/fitted-cloth-export/README.md).

Se necesitan Python con NumPy, SciPy, Pillow y Playwright, Node.js y Chromium con WebGL2. El proyecto usa MikkTSpace 1.1.1 para construir las tangentes. Desde la raíz de la revisión correspondiente se puede ejecutar la siguiente receta.

```sh
npm install --prefix artifacts/gltf-tools --ignore-scripts --no-audit --no-fund --no-package-lock --save-exact mikktspace@1.1.1 gltf-validator@2.0.0-dev.3.10
python3 build.py --check
DC_QA_BROWSER=/usr/bin/chromium python3 tools/export_player_profiles.py --output artifacts/perfiles-jugador
node tools/qa/validate_player_profiles.cjs artifacts/perfiles-jugador artifacts/gltf-tools/node_modules/gltf-validator index.html
python3 tests/player_profile_export.test.py
DC_QA_BROWSER=/usr/bin/chromium python3 tools/qa/check_export_groom_volume.py --html index.html --out artifacts/perfiles-jugador/volumen.json
```

El directorio de destino recibe los dos GLB y un manifiesto por perfil con la huella SHA-256 del HTML y del modelo, las opciones de apariencia y los lotes de geometría de origen. Para reutilizar un rig neutral ya generado por `tools/export_current_human.py`, pasar su archivo mediante `--neutral`.
