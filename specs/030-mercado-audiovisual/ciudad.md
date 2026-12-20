# Calles del Mercado · Arquitectura

## Problema y alcance

En v0.20.53, el frente comercial genérico siempre mira a +Z. Una persona que camina por la calle norte o este de una manzana puede encontrar un muro plano a ambos lados. El rectángulo de vidrio está detrás de un zócalo macizo y carece de puerta. Las franjas entre plantas se cortan con las ventanas.

La intervención se centra en las manzanas urbanas. Cada edificio debe mostrar una planta baja orientada a sus dos calles, con perfiles metálicos, portal, toldo y ritmo de vanos reconocible desde la calzada. A pie deben distinguirse los tiradores, la profundidad de un balcón y la sombra del toldo. Al anochecer deben verse negocios y viviendas con distinta ocupación lumínica. Los comercios son fachadas cerradas. Se conservan los dos escaparates con vitrinas de esquina, los edificios de autoría, las rutas y las colisiones.

## Criterios

- Verificar cuatro orientaciones, planta de los balcones y hueco bajo el toldo. Dejar menos de 20 cm en relieve por debajo de 2,50 m.
- Conservar el presupuesto de lotes del sector y el camino de materiales sencillos. Los detalles finos sólo se entregan cerca de la cámara y desaparecen al expulsar el sector.
- Comparar el perfil de la calle de día y noche en el renderer WebGL del juego. Medir las instancias y los vértices enviados. Repetir los controles de escaparates, taller y marquesinas.

## Intervención

Cada edificio urbano ordinario usa el signo de su desplazamiento respecto al centro de la manzana para elegir dos caras exteriores. La estructura conserva la huella del edificio. Cuando existe una vitrina de esquina, se reservan los 9,60 m y 5,20 m de su frente y retorno. Los nuevos paños opacos, los toldos inclinados, el zócalo bajo y la cornisa se empaquetan en las cajas estáticas del sector. Las franjas de la lona, la sombra de los huecos, el cristal, las cortinas y las siluetas de las baldas son efectos de material. La retícula de siete o nueve vanos avanza por plantas de 3,05 m. Las ventanas superiores sólo se abren visualmente donde cabe el dintel. La luz interior se atenúa con la luz diurna.

Las barandillas tienen montantes, pasamanos y retornos laterales. Algunas fachadas reciben jardineras y las de oficinas disponen de aletas verticales. Las luminarias, los tiradores y sus soportes tienen geometría propia. Las dos bandas de detalle se preparan la primera vez que se acerca la cámara y su caché está asociada al sector gráfico. La visibilidad depende de la distancia al centro de la fachada y del lado que ocupa la cámara.

Las vías de 20 m adyacentes a una manzana urbana identifican ambas mitades del asfalto con el mismo eje. El shader pinta los pasos de peatones sobre la calzada. Los extremos de la línea discontinua central se retiran de esos cruces.

## Coste medido

Con semilla 1337 y foco en (5, 8), 25 sectores reúnen 444 edificios urbanos, incluido el taller, y 886 frentes comerciales. La geometría estática de los sectores pasa de 22.992 a 23.523 instancias, un aumento de 531 registros de 64 bytes (33.984 bytes), con los mismos 67 lotes. El cambio neto incluye las marcas de calzada retiradas. El límite de regresión para esta muestra es +8 % de instancias estáticas.

Las cifras siguientes aíslan las cajas de detalle añadidas por `renderStreetDetails` antes de los pases gráficos. Cada caja tiene doce triángulos y ocupa 64 bytes de datos de instancia en la subida dinámica. No incluyen el coste de la caché en memoria JS, los materiales ni el resto de la escena.

| Cámara (X, Y, Z) en metros | Económica | Equilibrada | Alta |
|---|---:|---:|---:|
| Esquina (3, 2, 2) | 168 | 453 | 739 |
| Escaparates (7,40, 1,70, 22,70) | 114 | 265 | 420 |
| Avenida (10,35, 1,76, 7,90) | 157 | 423 | 656 |
| Taller (168, 1,80, 96) | 88 | 281 | 451 |
| Vista aérea (0, 180, 0) | 0 | 0 | 0 |
| Alcance de la banda intermedia en m | 32 | 46 | 61 |
| Alcance de los remates próximos en m | 19 | 32 | 39 |

El presupuesto se comprueba sobre las estructuras de datos del juego. Queda medir el tiempo de fotograma en hardware físico y comprobar al conducir la aparición de barandillas, toldos y remates. Los comercios nuevos simulan la profundidad del cristal mediante sombreado. No añaden interiores transitables ni luces dinámicas a la lista de farolas. El alumbrado de las vitrinas de esquina conserva su cálculo propio.

## Verificación

Las primeras pruebas reprodujeron la falta de orientación y detalle, y la ausencia de señalización compartida entre mitades de calzada. Dos pruebas adicionales detectaron luz separada del toldo y un cartel que invadía el balcón. Tras fijar las luminarias bajo la lona, sujetar los tiradores al paño y mover el cartel al borde exterior, las 35 pruebas de los seis archivos pasaron.

```sh
node --test --test-concurrency=2 tests/mercado-frontages.test.cjs tests/street-corner-architecture.test.cjs tests/basic-material-program.test.cjs tests/mercado-landmarks.test.cjs tests/player-surface.test.cjs tests/market-shop-export.test.cjs
```

Para comparar el [resultado en el juego](../../qa/mercado-v02054/README.md), usar la esquina de día y las vitrinas de noche con las mismas posiciones de cámara y condiciones en ambas versiones. Las tomas incluyen la revisión general de materiales e iluminación.
