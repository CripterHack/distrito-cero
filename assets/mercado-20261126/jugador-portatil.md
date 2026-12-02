# Modelos editables del jugador

**Nómada · Urbano** lleva la cazadora, camiseta, vaqueros y zapatos del conjunto urbano. **Aurora · Entallado** lleva la chaqueta y el pantalón del patrón entallado, con su calzado y herrajes. Cada GLB conserva la cara, las manos, la forma corporal, el iris, el peinado y los tintes que usa ese perfil en el creador.

La receta abre el HTML autónomo en Chromium/WebGL2, identifica las mallas dibujadas para cada perfil y lee sus buffers. El vertex shader de producción aplica los ajustes de volumen y los pliegues sobre la paleta de reposo. La receta hornea el pigmento facial, los iris y los tintes urbanos antes de la iluminación. Los mapas se integran como PNG dentro del GLB. Los conjuntos urbanos comparten sus mapas de normales y rugosidad-metal. Los tintes de chaqueta y vaqueros tienen imágenes de color independientes.

El rig tiene 49 articulaciones y conserva las once acciones procedurales del exportador humano. Para probarlo en Blender, importar cada GLB en una escena nueva, seleccionar su armadura y elegir una acción en el *Action Editor*. El juego usa cuaterniones duales y Blender importa deformación lineal de glTF. El parpadeo animado, la mirada, los reflejos direccionales del pelo y la iluminación se resuelven en el juego. El GLB conserva una pose ocular abierta y aproximaciones PBR editables de sus materiales.

En la piel clara de Aurora el pigmento de la frente y las mejillas puede superar el máximo representable en la textura editable. En ese caso el exportador comprime las altas luces preservando la proporción entre rojo, verde y azul. [Comparación con el pigmento nativo y reproducción](../../qa/player-face-gamut-v02033/README.md).

La ropa urbana deriva del residente generado con Higgsfield/Tripo. Las dos exportaciones usan la base craneal HM08 de MakeHuman y la piel Aksel de Mindfront, ambas CC0. El peinado, los ojos y las acciones proceden del jugador de Distrito Cero. [Origen del residente](../higgsfield-20261125/body-motion.md) · [Créditos de anatomía y piel](../ATTRIBUTION-v09.md)

Las cejas comparten con el juego la distribución de pelos y su cobertura filtrada. La implantación y las mechas reciben pigmento y rugosidad del material nativo. El GLB se exporta con una pupila de exposición intermedia. [Mechas y línea de nacimiento en Blender](../../qa/portable-groom-v02034/README.md) · [Pupila bajo tres luces en el juego](../../qa/player-pupil-v02034/README.md).

## Reproducción

Para el corte entallado, el exportador toma el color, la rugosidad y el relieve que calcula el juego sobre la chaqueta y el pantalón. Los guarda en tres mapas de 1024 × 1024 por prenda. Cada prenda utiliza su propia distribución UV para que el tejido de la espalda o una costura de la manga ocupe su lugar en el modelo importado. El fichero `tools/data/fitted-cloth-uv.npz` guarda esas coordenadas y las huellas de las prendas de origen. Si se modifica la malla fuente, se pueden regenerar con `python3 tools/prepare_fitted_cloth_uv.py` en un entorno de autoría con `xatlas==0.0.11`. [Frente y espalda en Blender, distancias entre islas UV y reproducción](../../qa/fitted-cloth-export/README.md).

Se necesitan Python con NumPy, SciPy, Pillow y Playwright, Node.js y Chromium con WebGL2. El proyecto usa MikkTSpace 1.1.1 para construir las tangentes. Desde la raíz de la revisión correspondiente se puede ejecutar la siguiente receta.

```sh
npm install --prefix artifacts/gltf-tools --ignore-scripts --no-audit --no-fund --no-package-lock --save-exact mikktspace@1.1.1 gltf-validator@2.0.0-dev.3.10
python3 build.py --check
DC_QA_BROWSER=/usr/bin/chromium python3 tools/export_player_profiles.py --output artifacts/perfiles-jugador
node tools/qa/validate_player_profiles.cjs artifacts/perfiles-jugador artifacts/gltf-tools/node_modules/gltf-validator index.html
python3 tests/player_profile_export.test.py
```

El directorio de destino recibe los dos GLB y un manifiesto por perfil con la huella SHA-256 del HTML y del modelo, las opciones de apariencia y los lotes de geometría de origen. Para reutilizar un rig neutral ya generado por `tools/export_current_human.py`, pasar su archivo mediante `--neutral`.
