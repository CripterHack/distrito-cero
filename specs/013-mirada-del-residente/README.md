# La mirada del residente del Mercado

Al cruzarse con Aurora en v0.20.36, el residente conservaba ambos iris pintados en la misma posición. El retrato de cerca hacía especialmente visible la diferencia entre los dos personajes. Esta revisión parte de la misma cara y del pigmento del modelo de Higgsfield. [Orbitales de referencia](../../qa/market-resident-eyes-v02034/README.md) · [Procedencia del residente](../../assets/higgsfield-20261125/manifest.json) · [Issue #5](https://github.com/CripterHack/distrito-cero/issues/5).

## Criterios de revisión

| Escena | Resultado observable |
| --- | --- |
| El jugador cambia de lado delante del residente | Los dos iris se orientan hacia el mismo lado, con un recorrido acotado dentro de los párpados. Se compara la misma pose con idéntica cámara y luz. |
| El jugador se aleja o pasa por detrás | La mirada vuelve al frente. Al pausar se conserva el estado de la escena. |
| Marcha y segundo nivel de detalle | El detalle permanece en la cara aunque cambien la pose y la malla del residente. Se inspeccionan los ojos, las cejas y muestras de control fuera del rostro. |
| Visita guardada de Aurora | Importar la partida del Mercado, jugar y comprobar la identidad y las prendas de Aurora junto al residente. |
| Modelo editable | Verificar los párpados en la malla corregida, el pigmento en pose neutral, los pesos y las seis acciones en los dos GLB. Identificar cómo se puede editar o reproducir la mirada y qué reproduce un visor glTF convencional. |
| Coste | Medir tamaño del HTML, textura y trabajo de dibujo que añade el cambio. El rendimiento en una GPU física requiere hardware de referencia. |

El cambio pertenece a la presentación del residente. La reversión de esta unidad recupera las fuentes del atlas y del renderizador de v0.20.36, su exportación, los metadatos de versión y los dos archivos generados por el empaquetador.

## Autoría y comportamiento

El punto de partida es el [GLB de calle con rig](../../assets/higgsfield-20261125/character-walk.glb), SHA-256 `d4eb91068346abf0406584ed826756864fe2ac8f63dc1c05f30ef6658f7c9c0d`. El [preparador ocular](../../tools/prepare_market_eyes.py) proyecta cada ojo por separado desde sus islas UV a un parche frontal. El desplazamiento es mayor en el centro del iris y disminuye suavemente hasta cero en las comisuras y en el borde de cada párpado. El material aplica el cambio de pigmento dentro de ese contorno sobre la cara animada.

El [renderizador de calle](../../src/market-ped-renderer.js) obtiene la orientación de la cabeza en la pose actual. Un jugador que cruza por delante atrae la mirada. La respuesta se atenúa al salir del campo frontal y entre cinco y ocho metros de distancia. El desplazamiento horizontal máximo del pigmento es de 2,5 mm. El tiempo de simulación gobierna la transición de cada residente. Las dos miradas laterales se pueden exportar también como poses estáticas para un visor glTF. [Modelos editables y reproducción](../../assets/mercado-20261126/residente-de-calle.md).

## Reproducir las comprobaciones

Desde la raíz, usar las dependencias del proyecto y un Chromium compatible con WebGL 2. El último comando lee las cuatro zonas del atlas de GPU en sus siete niveles, pierde el contexto, reconstruye el renderizador y vuelve a leerlo.

```sh
python3 build.py --check
python3 tools/prepare_market_eyes.py --check
python3 tests/market_resident_eyes.test.py
node --test tests/market-ped-renderer.test.cjs tests/market-ped-material.test.cjs tests/market-ped-asset.test.cjs
mkdir -p artifacts/mirada
git show 1058b164:index.html > artifacts/mirada/antes.html
DC_QA_BROWSER=/usr/bin/chromium python3 specs/013-mirada-del-residente/atlas_webgl.py artifacts/mirada/antes.html index.html artifacts/mirada/atlas.json
```

## Corrección de la malla facial

El primer ensayo con el material animado reveló una diagonal sobre el ojo del modelo lejano. La misma diagonal ya aparecía con el iris centrado en v0.20.36, tanto en la calle como al importar el GLB en Blender. La simplificación había conservado los vértices con sus UV, pero había unido puntos alejados de los párpados con triángulos nuevos. Al mover el iris también cambiaba el pigmento sobre la sien. [Control del primer ensayo](../../qa/market-resident-gaze-v02037/control-inicial.webp).

La receta conserva los triángulos y UV originales de ambas aberturas. Sustituye únicamente la región que los rodea, hasta alcanzar un contorno compartido con la malla anterior. Se mantienen los seis clips, las asignaciones a los huesos y los niveles de detalle de la ropa. [Preparador de los modelos de calle](../../tools/prepare_market_ped.cjs) · [Control de las aberturas y de la conectividad](../../tests/market-ped-asset.test.cjs).

| Malla | Triángulos v0.20.36 | Triángulos v0.20.37 | Caras anteriores sustituidas | Caras incorporadas |
| --- | ---: | ---: | ---: | ---: |
| Residente cercano | 9.773 | 9.953 | 55 | 235 |
| Residente lejano | 5.331 | 5.683 | 23 | 375 |

Las dos mallas recuperan los mismos 129 triángulos del donante bajo las aberturas de ambos ojos, con sus coordenadas de textura originales. En v0.20.36 el primer nivel conservaba dos de esos triángulos y el segundo los había simplificado todos. La ropa urbana editable del jugador se vuelve a generar con el mismo contenido al utilizar la malla cercana corregida. [Mediciones de la malla](topologia.json).

## Tamaño de la distribución

El HTML pasa de 13.537.085 a 13.580.760 bytes, una diferencia de 43.675 bytes. El PNG del atlas ocular pasa de 61.974 a 85.042 bytes. Los dos parches frontales caben en la cuarta casilla de la textura ya usada por el residente. La mirada aprovecha el pase de color, el dato de instancia y el mismo conjunto de mapas que la cara. La medición de rendimiento en una GPU física continúa abierta en el issue #5.

En Chromium se leyeron directamente los siete niveles del atlas de WebGL. Los texeles originales del cuerpo y de las tres islas orbitales conservaron sus huellas en todos los niveles. Tras perder y recuperar el contexto gráfico, los cuatro sectores volvieron a producir exactamente las mismas lecturas que antes de la pérdida. [Huellas de la textura de GPU](atlas-webgl.json).

En el plano abierto de 24 m el juego selecciona el nivel lejano. El desplazamiento ocular queda por debajo de un nivel RGB en esa toma. La medición del movimiento de cada iris se hace con una cámara óptica registrada en los dos modelos. [Capturas nativas y controles de imagen](../../qa/market-resident-gaze-v02037/README.md) · [Las mismas poses en Blender](../../qa/portable-resident-gaze-v02037/README.md).
