# 019 · La ropa al girar el volante y al flexionar la rodilla

[DC-005](https://github.com/CripterHack/distrito-cero/issues/5) · [Flexión anterior](../018-holgura-urbana/README.md)

## Qué debe cambiar

En v0.20.42 la manga de Nómada se dobla sobre sí misma al girar el volante. La comprobación anterior distinguía los paneles del torso y de la manga y dejaba fuera el propio codo y las caras mixtas de la sisa. En la cadera derecha del vaquero el pliegue junto al bolsillo se invierte. En Aurora se atraviesan caras del pantalón detrás de la rodilla al correr y agacharse.

- Al girar el volante a ambos topes y mover la complexión, conservar la posición de las manos, el borde de cada puño y el cuello. Comprobar también la entrada al asiento con los brazos libres.
- Al elevar la rodilla, conservar la orientación del panel bajo el bolsillo. Repetir con deformación lineal y con cuaterniones duales.
- Al correr y agacharse con el corte entallado, repartir la flexión a lo largo de la pernera. Conservar la cintura, el calzado y los controles del creador.

## Alcance

Ajustar las prendas al cargar sus mallas. Mantener el esqueleto, las acciones, los materiales, las UV y los puntos compartidos entre prendas. Revisar el resultado en los búferes de WebGL y los modelos portátiles. Los cambios de postura del vehículo y las reglas de simulación quedan fuera. Se reutilizan los recursos del [residente de Higgsfield y Tripo](../../assets/higgsfield-20261125/manifest.json) y los [perfiles del jugador](../../assets/mercado-20261126/jugador-portatil.md).

## Cambios de v0.20.43

### Cazadora urbana

La prueba anterior podía dar cero al comparar manga y costado incluso cuando la manga se atravesaba a sí misma. Al incluir todos los pares sin vértices comunes, la base v0.20.42 mostró 124 cruces acumulados con los brazos libres y 1.303 al volante en seis complexiones y once muestras por gesto. Con complexión 0 y giro −0,5 había 41 pares en un solo fotograma.

En `src/jacket-fit.js`, la flexión del codo se reparte alrededor de Y = 1,135 m. El tramo inferior mide 12 cm y el superior 11,5 cm. Una transición simétrica de 12 cm a cada lado todavía producía dos cruces en el giro negativo a −100 de complexión. Solo se redistribuyen pesos entre brazo y antebrazo en los puntos sujetos a esos dos huesos. Se conservan los puños y el cuello.

Una pasada simultánea acerca los puntos de la sisa a la media de sus vecinos, con menor intensidad en el interior del codo. Cada copia de una costura UV recibe el mismo desplazamiento, limitado a 7,5 mm. Cambian 537 posiciones y los pesos de 340 puntos. La corrección del costado de v0.20.42 sigue activa al sentarse con las manos libres. Al conducir, los codos siguen la pose que resulta de los objetivos de la cabina.

### Vaquero urbano

Cuatro puntos bajo el bolsillo derecho, con sus 27 copias en el búfer de dibujo, distribuyen el tirón entre muslo y pelvis. En la versión anterior el contacto se reproducía también con cuaterniones duales al sentarse con complexiones de +11 a +25. El test compara la orientación de 20 triángulos respecto al lateral derecho y busca intersecciones en esos triángulos y su anillo de vecinos, 55 en total.

| Deformación | Caras que perdían la orientación lateral en v0.20.42 | Cruces en v0.20.42 | Caras giradas / cruces en v0.20.43 |
| --- | ---: | ---: | ---: |
| Cuaterniones duales del juego | 5.171 | 145 | 0 / 0 |
| Mezcla lineal de las matrices del rig | 5.734 | 241 | 0 / 0 |

Son sumas por fotograma y complexión. Se prueban los 201 valores del control en 79 muestras por método, incluidas 48 fases de carrera y 16 de marcha. La mezcla lineal sirve para contrastar la deformación de visores glTF. Cada visor puede usar su propio método de interpolación.

### Pantalón entallado

El cambio de pesos en `src/garment-fit.js` conserva la silueta en reposo. La transición entre muslo y espinilla abarca 32 cm en vez de 16. Se ajusta en 0,7 mm la altura de muestreo del peso en una esquina de la costura derecha para conservar la orientación de una cara diminuta. Se han ajustado los pesos de 2.364 puntos de las rodillas.

La serie de carrera reveló también una marca clara detrás del tobillo elevado. La parte superior del forro estaba anclada al pie mientras la tela de fuera ya acompañaba a la espinilla. Ahora 128 puntos interiores de ambas perneras siguen la misma curva que la tela exterior. Se mantiene fija la fila dentro del calzado. El cambio se aplica al preparar el pantalón del jugador y el detalle cercano de los peatones nativos que usan la misma malla.

## Seguimiento

[Plan y reversión](plan.md) · [Tareas](tasks.md) · [Pruebas y resultados](evidence.md) · [Antes y después en WebGL2](../../qa/steering-fit-v02043/README.md)
