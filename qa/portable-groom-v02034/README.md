# Pelo de Nómada y Aurora en los modelos editables

En v0.20.33 la base del cabello era una superficie de un solo color y se cerraba de forma uniforme contra la frente. Los mechones conservaban su recorte lateral, pero todo el mechón compartía el mismo pigmento y rugosidad. La exportación actual dibuja los materiales 46 y 47 del juego en sus propias coordenadas UV. Guarda el pigmento en sRGB, la rugosidad en luz lineal y la cobertura del borde en el canal alfa. La dispersión especular direccional del shader sigue dependiendo del renderizador del juego.

En los dos tonos se distingue una transición más fina entre frente y cabello. En el recorte fijo cambian más de tres niveles de RGB en 8.892 de 67.550 píxeles de Nómada y en 16.266 de Aurora. El retrato del residente conserva todos sus píxeles. La forma ancha de las cintas de la coronilla sigue visible. [Comparación en Blender](mechas.webp) · [Encuadre y huellas de los PNG](retratos.json).

La raíz contiene 4.030 muestras transparentes para Nómada y 3.956 para Aurora, todas en los 20 píxeles junto al nacimiento del pelo de una textura de 512 × 512. La rugosidad oscila entre 171 y 206 sobre 255 para la raíz y entre 131 y 164 para las mechas. La carta documenta el control de autoría obtenido al dibujar las cintas originales con sus UV compartidas. En el exportador el mismo pigmento y el borde de la mecha se evalúan una sola vez en un triángulo UV para evitar dibujar cada cinta superpuesta. Al comparar las 262.144 muestras de Nómada, la cobertura coincidió en todas y la diferencia máxima por canal de pigmento o rugosidad fue 1 sobre 255. El cuero cabelludo conserva el dibujo de su malla real porque la cobertura depende de la posición. [Medidas por textura y perfil](mapas.json).

## Reproducción

La prueba aislada usa el mismo `index.html` de v0.20.33 en las dos exportaciones. En Blender se importan los GLB en reposo, se registran las cámaras a la altura de los ojos y se utiliza la misma configuración de luz neutra en los tres retratos. El residente actúa como control. [Abrir los tres modelos en Blender](../../assets/mercado-20261126/residente-de-calle.md).

```sh
python3 tools/export_player_profiles.py --html ruta/al/index-v033.html --output artifacts/perfiles
node tools/qa/validate_player_profiles.cjs artifacts/perfiles artifacts/gltf-tools/node_modules/gltf-validator ruta/al/index-v033.html
python3 qa/portable-groom-v02034/inspect_maps.py artifacts/perfiles
blender -b --python-exit-code 1 -P tools/qa/assemble_cast_studio.py -- \
  artifacts/perfiles/nomada-urbano.glb ruta/al/residente-mercado-lod0.glb artifacts/perfiles/aurora-entallado.glb \
  artifacts/reparto.blend --portraits artifacts/primeros-planos
python3 qa/portable-groom-v02034/compare_hair.py artifacts/primeros-planos-v033 artifacts/primeros-planos artifacts/mechas.webp
```
