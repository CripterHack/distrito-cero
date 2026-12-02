# Tejidos del corte entallado en glTF

Comparación de Aurora usando el mismo HTML de v0.20.32 para aislar la corrección del exportador. Cada GLB se importó por separado en Blender y se renderizó con Cycles, 24 muestras y la misma cámara, pose, exposición e iluminación. La chaqueta ahora muestra la costura trasera del canesú y los paneles laterales. En el pantalón se distinguen los bolsillos traseros.

![Frente y espalda de Aurora antes y después de hornear sus tejidos](aurora-frente-espalda.jpg)

El exportador lee el material WebGL del juego antes de la iluminación, tanto el pigmento como la rugosidad y el relieve. Las prendas entalladas usan las coordenadas de reposo del juego para evaluar el material y dos atlas independientes de 1024 × 1024 para escribir sus mapas glTF. La chaqueta y el pantalón tenían UV superpuestas en el juego. Las nuevas UV portátiles usan el signo de su base tangente para admitir islas con orientaciones distintas.

| Medición | Chaqueta | Pantalón |
| --- | ---: | ---: |
| Triángulos con área UV | 15.982 | 17.886 |
| Islas conectadas por un borde | 408 | 527 |
| Centros de texel cubiertos | 553.528 | 478.441 |
| Centros de texel con doble cobertura | 0 | 0 |
| Menor distancia entre centros cubiertos de islas diferentes | 9 px | 9 px |
| Rugosidad de 8 bits, mínimo y máximo | 180–226 | 211–235 |

Las posiciones, normales de vértice, índices de huesos y pesos coinciden esquina por esquina en los 14 grupos de Aurora, incluidos los 89.419 triángulos renderizados. También coinciden las UV de los otros 12 grupos, las 49 articulaciones, las matrices de ligadura y las pistas de los 11 clips. El cambio de atlas conserva los triángulos estrechos con área positiva. Los 44 triángulos de chaqueta y 53 de pantalón que ya tienen área cero en la fuente reciben coordenadas UV colapsadas. La extensión del color al texel más próximo rellena los márgenes para el filtrado.

El control de Nómada Urbano conserva su GLB anterior byte por byte. Khronos glTF Validator 2.0.0-dev.3.10 registró cero errores y cero advertencias en ambos modelos. Los hashes del HTML y de los GLB de esta comparación, así como los rangos por canal de los seis mapas, se encuentran en [mediciones.json](mediciones.json). Las orientaciones y mediciones de empaquetado se encuentran en [atlas.json](atlas.json).

## Reproducir la comprobación

Desde la raíz del repositorio, `python3 qa/fitted-cloth-export/audit_uv.py` examina cada centro de texel mediante coordenadas baricéntricas interiores y comprueba la separación entre islas conectadas por bordes. Para comparar visualmente dos versiones, ejecutar el siguiente comando por cada GLB, con un prefijo de salida distinto.

```sh
blender -b -P qa/fitted-cloth-export/render_blender.py -- aurora-entallado.glb /tmp/aurora
```

La exportación habitual usa los atlas versionados de `tools/data/fitted-cloth-uv.npz`. Si cambia la malla fuente, instalar `xatlas==0.0.11` en el entorno de autoría y ejecutar `python3 tools/prepare_fitted_cloth_uv.py`. El archivo incorpora una huella SHA-256 para cada malla. Para esta comparación, la regeneración produjo un NPZ byte por byte idéntico.
