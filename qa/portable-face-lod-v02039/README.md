# El rostro del residente en Blender

En el retrato lejano de v0.20.38, el pelo forma una diagonal sobre la sien izquierda de la imagen. Una cuña oscura cruza la mejilla hasta la nariz. Ambas se distinguen en el pase de arcilla, incluso sin el pigmento ni el mapa de normales. En v0.20.39 la sien, las orejas y el perfil de la nariz recuperan el contorno de la malla cercana.

![Comparación del modelo cercano y los dos lejanos con el material original y en arcilla](comparacion.webp)

La referencia es el rostro cercano de v0.20.38. La cámara de 85 mm y las tres luces del [estudio del reparto](../../tools/qa/assemble_cast_studio.py) permanecen fijas en el fotograma 6 de Reposo. La imagen de cada modelo usa el mismo recorte de 500 × 275 píxeles. Se amplía la malla lejana para inspeccionarla. El [ensayo de calle](../market-face-lod-v02039/README.md) muestra el tamaño del rostro durante el cambio de malla.

| Medida del modelo lejano | v0.20.38 | v0.20.39 |
| --- | ---: | ---: |
| Diferencia media absoluta RGB en el recorte, sobre 255 | 8,303 | 0,035 |
| En las sienes | 10,146 | 0,010 |
| En las mejillas | 14,900 | 0,096 |
| Píxeles que difieren en la silueta | 4.619 | 0 |
| Salto de luminancia en el centro de la nariz, sobre 255 | 17,903 | 3,947 |

Para la silueta se compara la cobertura de arcilla al 50 % de alfa. En el puente de la nariz se promedian ocho grupos de cinco filas y se toma la mediana del mayor salto entre columnas contiguas de cada grupo. El valor de referencia es 3,947. Las dos tomas históricas reprodujeron las huellas de v0.20.38. [Referencia](../portable-resident-blink-v02038/retrato-abierto.json) · [Ventanas, huellas y resultados](mediciones.json).

## Control de la malla cercana

El importador glTF de Blender 4.3.2 conserva las normales personalizadas del GLB. La prueba las contrasta esquina a esquina en reposo tras convertir los ejes y comprueba que la malla animada conserve el atributo. El percentil 95 de la distancia entre vectores fue inferior a 0,00008 en ambas mallas de las dos versiones.

La primera comparación de los retratos cercanos falló por 12 píxeles distintos de 137.500. Al acortar los triángulos que tocan las islas de los ojos en la malla lejana, el [exportador](../../tools/export_market_resident.py) redujo el atlas compartido de 1.472 × 1.088 a 1.392 × 1.056 texeles. Las coordenadas de color se normalizan con las dimensiones nuevas y se redondean a precisión simple.

Repetimos la toma con la superficie cercana de v0.20.38 y el atlas nuevo. Coincidió toda la imagen en arcilla. Se verificaron los texeles de los 8.891 rectángulos que cubren los triángulos del primer material, incluidos los vecinos del filtrado bilineal. La traslación de las coordenadas de cada triángulo se apartó como máximo 0,00008297 texeles de un desplazamiento entero. Con estos controles se admite un nivel de diferencia en el color del retrato al cambiar de atlas. Los mismos 12 píxeles se apartaron un nivel. [Generar el modelo de control](control.py).

La corrección de la nuca afectó a otros 87 píxeles. En el recorte completo de las dos versiones cercanas cambiaron 99. Los 39 con diferencias superiores a un nivel están junto al cuello, entre las filas 398 y 404, con un máximo de 19 sobre 255. En las ventanas de las sienes, nariz y mejillas, el cambio de la nuca conserva los dos pases píxel a píxel. El GLB cercano pasó de 3.724.820 a 3.666.136 bytes y el lejano de 3.358.852 a 3.327.352.

## Reproducción

Usar Blender 4.3.2, Cycles en CPU con 48 muestras, DejaVu Sans y las [dependencias de exportación](../../assets/mercado-20261126/jugador-portatil.md). Desde la raíz de la revisión de v0.20.39, generar los modelos neutrales en directorios nuevos.

```sh
mkdir -p artifacts/rostro-blender/base
git archive 8699027 tools src assets/higgsfield-20261125/character-walk.glb version.json | tar -x -C artifacts/rostro-blender/base
python3 artifacts/rostro-blender/base/tools/export_market_resident.py --output artifacts/rostro-blender/v038
python3 tools/export_market_resident.py --output artifacts/rostro-blender/v039
python3 qa/portable-face-lod-v02039/control.py artifacts/rostro-blender/base artifacts/rostro-blender/control
blender -b -t 2 --python-exit-code 1 -P qa/portable-face-lod-v02039/renderizar.py -- \
  artifacts/rostro-blender/v038 artifacts/rostro-blender/antes
blender -b -t 2 --python-exit-code 1 -P qa/portable-face-lod-v02039/renderizar.py -- \
  --solo-cercana artifacts/rostro-blender/control artifacts/rostro-blender/atlas
blender -b -t 2 --python-exit-code 1 -P qa/portable-face-lod-v02039/renderizar.py -- \
  artifacts/rostro-blender/v039 artifacts/rostro-blender/despues
python3 qa/portable-face-lod-v02039/comparar.py artifacts/rostro-blender/v038 \
  artifacts/rostro-blender/control artifacts/rostro-blender/v039 \
  artifacts/rostro-blender artifacts/rostro-blender/resultados
```
