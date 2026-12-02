# Material del residente del Mercado

La fila superior muestra la v0.20.32 y la inferior el cambio de material aislado. Las dos primeras columnas encuadran a `ped:38` en la misma calle y pose. A la luz del día se distingue mejor el borde del párpado y el puente de la nariz. Una luz cálida lateral revela cuánto relieve aporta el mapa a la cara y a los pliegues de la manga. También sigue siendo visible el sombreado oscuro pintado alrededor de ambos ojos. [Lámina a resolución de captura](material-residente.webp)

El escenario carga el HTML autónomo en Chromium con WebGL2 y semilla 1337. El jugador viste el corte Entallado. La primera iluminación usa el día a 0,83. La lateral usa día a 0,23 y una luz cálida a 3,2 m a la izquierda, 2,35 m sobre el suelo y 1,2 m delante del residente. Ambas filas usan el mismo fotograma, cámara, actores, geometrías y navegador. Las capturas de control del jugador y del residente con los mapas compartidos desactivados coinciden byte por byte entre versiones. El manifiesto identifica los HTML y los PNG originales por SHA-256 y guarda las cámaras y los recortes. [Manifiesto de captura](captura.json)

## Fidelidad al GLB de Higgsfield

Muestreamos en el centro UV de cada triángulo de cuatro regiones del LOD cercano. La referencia es una lectura bilineal de las imágenes 4K incrustadas en el GLB. La tabla recoge el error absoluto medio por canal de color **lineal** y el ángulo medio entre normales tangentes unitarias. El fichero de medidas también incluye la rugosidad y el metal del mapa, antes de aplicar el modelo de luz. [Medidas completas](mapas.json)

| Región | Triángulos | Error de color con atlas | Error de color con 1K | Error de normal con atlas | Error de normal con 1K |
| --- | ---: | ---: | ---: | ---: | ---: |
| Cara frontal | 165 | 0,0208 | 0,0065 | 7,87° | 2,10° |
| Chaqueta | 832 | 0,0069 | 0,0023 | 1,51° | 0,31° |
| Vaquero | 827 | 0,0058 | 0,0026 | 0,91° | 0,17° |
| Calzado | 1.012 | 0,0064 | 0,0022 | 2,96° | 0,45° |

## Reproducir la comparación aislada

Las capturas proceden de la base `2aeee8e` y de esa base con el cambio de material. El parche archivado permite reconstruir el HTML exacto de la lámina incluso después de integrar otras mejoras de jugador en el mismo shader. La prueba de igualdad del jugador necesita ese par aislado. Instala Pillow, NumPy y Playwright para Python y selecciona un Chromium compatible. Desde la raíz de este repositorio se puede regenerar el HTML de material en un checkout temporal y capturar las dos versiones.

```sh
mkdir -p artifacts/residente
git show 2aeee8e:index.html > artifacts/residente/antes.html
git worktree add --detach artifacts/residente/fuente 2aeee8e
gzip -dc qa/market-resident-material-v02033/material-aislado.patch.gz | git -C artifacts/residente/fuente apply -
(cd artifacts/residente/fuente && python3 -c 'from pathlib import Path; import build; Path("../material.html").write_bytes(build.render()["index.html"])')
export DC_QA_BROWSER=/usr/bin/chromium
python3 tools/qa/capture_resident_material.py capture --html artifacts/residente/antes.html --output artifacts/residente/antes
python3 tools/qa/capture_resident_material.py capture --html artifacts/residente/material.html --output artifacts/residente/despues
python3 tools/qa/capture_resident_material.py compare --before artifacts/residente/antes --after artifacts/residente/despues --output artifacts/residente/revision
python3 tools/qa/check_resident_material_maps.py --output artifacts/residente/revision/mapas.json
node --test tests/market-ped*.test.cjs tests/basic-material-program.test.cjs
```

La regresión coteja las UV de ambos niveles de detalle con el GLB original, distingue los 1.062 triángulos de pared interdigital en cada nivel y comprueba la selección de mapas compartidos o atlas al cargar texturas. La verificación de imágenes usa el mismo encuadre y postura en cada par, conserva idénticos los dos controles y exige que cambien las cinco vistas del material.
