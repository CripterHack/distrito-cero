# El sedán en el Mercado

Al acercarse a un vehículo, la carrocería debe leerse como una estructura continua. Los montantes unen el techo y las ventanillas. Las ópticas separan las luces de posición, freno y marcha atrás. Los espejos se mueven con la puerta. Con lluvia, las escobillas de un coche en uso barren la zona curva del parabrisas.

La referencia es el sedán nativo de v0.20.53. En el frontal se veían dos bloques blancos y en la zaga, dos rojos. El centro del retrovisor era fijo aunque se abriera la puerta. Faltaban la sombra de contacto bajo los neumáticos y los limpiaparabrisas.

## Modelo y materiales

Se conservan el [origen de autoría](../../assets/higgsfield-20261125/manifest.json) y las [cuatro ruedas articuladas](../../qa/sedan-wheel-assembly/README.md). En el arranque, [RealismRenderer](../../src/realism-renderer.js) sustituye los cinco búferes iniciales del casco y los cristales por las recetas de [VisualGeometry](../../src/visual-geometry.js). Por ello, el ajuste y la exportación se comprueban contra las superficies que recibe WebGL.

Con las puertas cerradas, las nueve mallas añadidas en [reactive-renderer.js](../../src/reactive-renderer.js) agrupan los detalles por material y por circuito de luz. El marco de techo, la junta de caucho, los pasos de rueda, la parrilla, los reflectores y los dos escapes se deforman con la carrocería al recibir un impacto. Las piezas articuladas usan el mismo marco de puerta que la manilla y los actores. El material de pintura y el vidrio identifican los paneles con los códigos de detalle 100–104. El 105 corresponde a la banda de rodadura.

| Sedán cercano, parado, sin daños y con las puertas cerradas | v0.20.53 | v0.20.54 |
|---|---:|---:|
| Instancias de geometría en el GLB | 59 | 66 |
| Triángulos de esas instancias | 15.570 | 18.418 |
| Bytes del GLB | 744.800 | 1.042.312 |

Las nueve mallas suman 3.016 triángulos y se reutilizan en todos los coches cercanos. Los recuentos totales incluyen la sustitución de piezas antiguas. Los discos y pinzas de freno conservan el nivel de detalle cercano hasta 16 m en calidad económica y 26 m en equilibrada y alta. A partir de 66 m se usa el modelo lejano. La sombra del chasis y las cuatro huellas de contacto añaden cinco cuadriláteros transparentes por coche cercano. Se sitúan sobre la superficie del barrio y el peso de cada sombra varía con la suspensión. Se atenúan a partir de 54 m. El pase de sombras y el GLB excluyen esos cuadriláteros.

## Animación y estados

El primer montaje dejó una moldura fija que atravesaba el hueco de la puerta abierta. La regresión reproduce esa interferencia en el lateral. Superado el 5 % de apertura, el lado articulado recibe una variante de la junta y del embellecedor, recortada en el borde posterior del vano. El otro lado conserva su marco completo. El montante de la ventanilla, su junta inferior, la chapa hasta el umbral y el vidrio trapezoidal siguen el giro, la inclinación y el desplazamiento del panel. El asidero conserva su posición en la mano.

Las variantes se crean una sola vez. En el coche abierto, los grupos de detalle suman 3.130 triángulos distribuidos en doce instancias. Tres de ellas forman la hoja móvil y sustituyen el cristal lateral de ese lado. La exportación con el coche cerrado conserva sus nueve grupos.

- Cada limpiaparabrisas sigue la curvatura de la malla de producción con tres tramos de goma. En lluvia, con el coche activo, el barrido dura aproximadamente 1,20 s por ciclo. Usa el reloj de la simulación. Se detiene al pausar, queda en reposo en seco o con el sistema eléctrico inhibido y desaparece junto al parabrisas roto.
- Las ópticas de posición, freno y reversa usan geometría propia. Al frenar para retroceder se iluminan los pilotos y la tercera luz. Al acelerar hacia atrás, por debajo de −0,2 m/s, se encienden las luces blancas y se libera el freno salvo si se mantiene pulsado. Un pulso electromagnético corta la emisión. El daño delantero y trasero se evalúa por separado.
- El encendido de las farolas del barrio sigue la misma curva suave que su iluminación indirecta, desde toda la intensidad con luz diurna igual o inferior a 0,18 hasta cero a partir de 0,78. Los postes rotos o desactivados no emiten.

## Comprobaciones

Las [regresiones del sedán](../../tests/sedan-lights.test.cjs) cubren las superficies, el presupuesto, las luces, el retrovisor y el marco móvil en ambos lados, el paso al modelo lejano, las huellas de contacto y 41 fases de las escobillas. Se comparan los segmentos con los triángulos del parabrisas activo. El primer intento usó el plano del vidrio de importación y situó la escobilla hasta 82 mm detrás del vidrio de producción en la primera muestra. Las [pruebas de farolas](../../tests/lamp-daylight.test.cjs) validan ambos colores, la continuidad al anochecer, la avería y la inhibición eléctrica.

Desde la raíz, con Node.js, Python 3, Playwright y Chromium disponibles, ejecutar en una carpeta de salida nueva.

```sh
node --test tests/sedan-lights.test.cjs tests/lamp-daylight.test.cjs tests/sedan-wheel-assembly.test.cjs tests/vehicle-door-handle.test.cjs tests/boarding-handle.test.cjs
python3 build.py --check
out=$(mktemp -d)
DC_QA_BROWSER=/usr/bin/chromium python3 tools/export_native_sedan.py --output "$out/sedan.glb"
python3 tests/sedan_export.test.py
```

La exportación de v0.20.54 tiene SHA-256 `9824d7d7fa8b335c9eaf0a9e7dbd704d77afb9b51367d54e562b875ce59ddb2b`. El validador glTF de Khronos comunicó cero errores y cero advertencias. Los vértices transformados del modelo de reposo abarcan 4,544 m de largo, 2,350 m de ancho con retrovisores y 1,582 m de alto. Las [tres pruebas del GLB](../../tests/sedan_export.test.py) comprueban la estructura de las ruedas, su continuidad con el modelo lejano, las mallas de las ópticas y los circuitos que emiten luz en reposo.

El [GLB del sedán](../../assets/dc-native-sedan.glb) representa la pose de reposo. Los materiales PBR aproximan el acabado nativo. El movimiento, los cambios de emisión y los reflejos dependen del motor. La forma de los retrovisores y su acabado metálico son visibles. No se simula una cámara en cada espejo ni la retirada de gotas al pasar la escobilla.

### Prueba de la puerta del conductor

![Dos revisiones de v0.20.54 con la puerta a 58,40 grados. A la izquierda una moldura cruza el acceso. A la derecha la ventanilla y el marco acompañan la chapa y el acceso queda libre.](puerta.webp)

Las dos tomas corresponden a **v0.20.54**. A la izquierda está la primera revisión con la moldura fija, cuyo HTML tiene SHA-256 `2b9014515bcb155853dafebe481e1340a6fe4155d3c725c1eec1cc2e9658761b`. A la derecha está la corrección, con SHA-256 `a2fd4b546e5e8ebd4f36fdc9bfe7e3cba419ef7a03526b8e7ad4b58edf8da929`.

El giro de la puerta es de **58,40°** respecto al coche, calculado con `doorOpen × 1.12` radianes y `doorOpen=.91`. La cámara se encuentra a 48,94° a la izquierda del frente y a 12,60° de elevación respecto al objetivo. La simulación está detenida en 1,25 s. La lámina WebP de 1.584 × 475 píxeles conserva el tamaño de ambos lienzos y usa calidad 90.

La prueba automática detectó triángulos de las molduras fijas en el hueco antes de la corrección. Con el cambio comprueba que sus centros quedan fuera del paso y que el perfil, la chapa y el vidrio comparten la posición y la orientación del panel. Cubre ambos lados con inclinación de la suspensión y aperturas del 6, 35, 90 y 100 %. El acceso jugable de [occupancy.js](../../src/occupancy.js) usa la puerta izquierda. En el estudio se revisó ese lado al 0, 30, 60 y 91 %. Quedan visibles la junta junto a la bisagra y el acabado sencillo del habitáculo.

### Comparación visual en el estudio

Para repetir los encuadres se puede usar la escena `SETUP` de [capture_vehicle_door.py](../../tools/qa/capture_vehicle_door.py) con un lienzo lógico de 900 × 540 y la calidad equilibrada. La escena usa semilla 1337, luz diurna de 0,65, campo de visión de 0,54 radianes y resplandor desactivado. Tras leer los búferes con `CAPTURE` a 2 m, el jugador queda en (2, 0). El coche está en el origen, sin conductor, con `parked=false` y sin daños. Cada toma usa el mismo encuadre en ambas versiones. La comparación muestra también los cambios de iluminación del motor.

| Toma | Cámara en metros | Objetivo en metros | Estado |
|---|---|---|---|
| Frontal | `[-4.25,2.04,4.8]` | `[0,.86,.05]` | Reposo |
| Perfil | `[5.9,1.16,.39]` | `[0,.79,.03]` | Reposo |
| Freno | `[-3.3,1.68,-4.95]` | `[0,.85,-.31]` | `brake=1` |
| Reversa | `[.71,1.10,-4.25]` | `[0,.63,-1.67]` | `speed=-1.2`, `brake=0` |
| Puerta | `[-4.42,2.1,3.85]` | `[0,.79,0]` | `doorOpen=.91`, lado izquierdo |
| Lluvia | `[-.28,1.8,4.14]` | `[0,1.14,.33]` | `rain=.85`, tiempo de 1,20 s |

La primera revisión usó Chromium 156 con SwiftShader y un búfer de 792 × 475 en ambas versiones. Las tres posiciones de las escobillas se observan a 1,20, 1,50 y 1,80 s. Las capturas permiten comprobar materiales y gestos, sin medir rendimiento en una GPU física.

| Captura o exportación | SHA-256 del HTML |
|---|---|
| Base v0.20.53 | `add98ee0de632fe976ea3001a6c90ad6a6576ac84ebd7b015b7d227a9052b7b8` |
| v0.20.54 inicial, con la moldura fija | `2b9014515bcb155853dafebe481e1340a6fe4155d3c725c1eec1cc2e9658761b` |
| v0.20.54 con la puerta articulada | `a2fd4b546e5e8ebd4f36fdc9bfe7e3cba419ef7a03526b8e7ad4b58edf8da929` |

Tras corregir la puerta, se repitió la extracción de los búferes WebGL. El GLB con las puertas cerradas y los registros nativos de instancias coinciden byte por byte en las dos compilaciones de v0.20.54.
