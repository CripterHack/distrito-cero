# Peso de la marcha y atención del residente

Al caminar a 1,4 m/s en v0.20.53 la pelvis permanece centrada en el eje lateral del personaje y cada codo conserva una flexión fija de 0,23 radianes. Al correr a 6,2 m/s mantiene 1,26 radianes. En reposo las clavículas se mueven menos de 2 mm y el torso no gira. El residente del Mercado sigue al jugador cercano con las pupilas sin acompañar la mirada con la cabeza.

## Criterios de observación

- Al avanzar sin equipo, el centro de la pelvis debe acercarse al pie de apoyo y el pecho girar en sentido contrario a la cadera. La mirada compensa parte del giro. Al ganar velocidad se acorta el desplazamiento lateral y aumentan la flexión del codo y el recorrido de las manos.
- Al detenerse, recuperar el equilibrio con una oscilación más lenta que la marcha. Respiración, brazos y postura en reposo deben variar sin mover la suela. Mantener las trayectorias de apoyo del pie, los gestos con destino explícito, la postura sentada y las familias de equipo.
- Cuando el jugador se acerque por un lado visible del residente del Mercado, primero miran los ojos y luego se orientan el pecho, el cuello y la cabeza. Ambos niveles de detalle conservan los seis clips originales y el contacto de los pies. En pausa la pose se repite y al salir del campo de visión el residente vuelve a su movimiento base.

Se utiliza la fase de locomoción existente y la memoria visual de cada actor. No se modifica la simulación, la cámara, el esqueleto, la personalización ni el formato de partidas. La orientación del residente se aplica sobre la paleta antes de dibujar.

## Cómo se mueve el cuerpo

El [esqueleto del reparto](../../src/skin-rig.js) calcula la transferencia de peso a partir de la mitad del intervalo de apoyo de cada pie. En carrera, el impulso termina antes y la pelvis sigue rotando al despegar la pierna. Una primera versión que invertía el giro junto con los brazos plegaba el pantalón entallado en el paso 14 de 48 con complexión mínima. La curva final da más tiempo a la cadera para girar y conserva las pruebas de [entrepierna](../../tests/player-garment-fit.test.cjs) y [costura lateral](../../tests/player-jeans-side.test.cjs).

La compensación de hombros se reparte entre columna y pecho. Al avanzar la mano, el codo se cierra con un desfase respecto al hombro. La flexión de muñeca y el giro del antebrazo siguen el impulso. Al soltar el movimiento, los hombros acompañan la respiración y la carga pasa lentamente de un pie al otro. No se aplica esta capa libre al sostener un objeto o tirar de una puerta. Los pies conservan sus destinos y el juego sigue calculando los impactos y la cámara por separado.

En el [residente](../../src/market-ped-renderer.js), el seguimiento usa la posición del jugador respecto a la orientación real del cráneo. Los ojos adquieren el objetivo antes de que empiece a girar el tronco y responden más rápido que la cabeza. El giro adicional, de hasta 0,36 radianes, se reparte entre pecho (18 %), cuello (36 %) y cabeza (46 %). Las pupilas cubren el ángulo restante. Cuando el jugador se aleja a ocho metros, queda detrás del residente o comienza la frenada o el giro de esquina, el peso de seguimiento baja de forma gradual. Los [clips de origen](../../src/market-ped-pose.js) permanecen intactos.

## Mediciones del esqueleto

Se tomaron 120 muestras por estado, repartidas en un ciclo de locomoción o en diez segundos de reposo. La tabla indica el desplazamiento respecto al eje local del actor. El recorrido de muñeca es la diferencia entre los extremos en el eje de avance. El ángulo del codo izquierdo se obtiene de los segmentos del esqueleto, con 0° para un brazo recto. El comando de flexión inicial difiere del ángulo geométrico por la posición de reposo de las articulaciones.

| Estado | Pelvis lateral en v0.20.54 | Muñeca en v0.20.53 → v0.20.54 | Codo en v0.20.53 → v0.20.54 |
|---|---:|---:|---:|
| Reposo | −6,9 a +9,6 mm | 11,2 → 46,0 mm | 10,8° → 9,6–12,0° |
| Marcha a 1,4 m/s | ±26,0 mm | 238,6 → 441,8 mm | 14,3° → 13,1–24,3° |
| Trote a 3,3 m/s | ±19,2 mm | 382,0 → 594,1 mm | 42,1° → 33,8–51,9° |
| Carrera a 6,2 m/s | ±12,0 mm | 442,9 → 654,0 mm | 72,1° → 56,2–81,1° |
| En cuclillas a 1,4 m/s | ±17,7 mm | 236,5 → 307,4 mm | 14,3° → 12,3–19,8° |

En las 600 muestras, los objetivos de ambos tobillos quedaron al alcance de la pierna. El [ensayo del reparto](../../tests/weight-shift.test.cjs) cubre además la continuidad de la mirada del residente, la pausa, las dos distancias de dibujo y la longitud de cada segmento. Las muestras son poses controladas en suelo plano. Queda por revisar la entrada y salida de acciones, los giros muy cerrados y otras combinaciones de ropa y complexión.

## Superficies en movimiento

El [exportador](movimiento-ropa.cjs) evalúa las prendas y las manos del jugador en el máximo nivel de detalle. La [comprobación de Blender](movimiento-ropa.py) busca intersecciones entre triángulos de las manos y la cara, las mangas, el exterior del puño, el torso o la cintura. Compara además mangas y puños con torso y cintura. Usa las [regiones de la prueba de recarga](../028-recarga-cargadores/superficies.py), con pesos del brazo por encima de 0,75 para la manga y por debajo de 0,25 para el tronco. La altura de corte del puño es 0,96 m. La cintura abarca de 0,67 a 0,85 m en la pose de referencia.

Se evaluaron Nómada con el conjunto Urbano y Aurora con el Entallado, con sus respectivas complexiones de origen. Se tomaron 16 instantes por cada uno de los cinco estados de la tabla. Tanto en v0.20.53 como en la versión final se registraron **0 de 160 poses con cruces en esas regiones**. Durante el desarrollo, la nueva respiración produjo 36 pares de triángulos solapados en una pose de Nómada en reposo. Separar ligeramente los brazos del costado corrigió ese caso. La muestra excluye la unión de las mangas al torso y el interior del puño en contacto con la mano. Las autointersecciones del pantalón se revisan por separado.

## Reproducción

Usar la raíz del repositorio, Node.js 24 y Blender 4.3.2. Se intercambia únicamente el módulo de postura para aislar el cambio de esqueleto. Los dos módulos de referencia se leen desde el repositorio de confianza. El [medidor de postura](movimiento.cjs) informa en metros y radianes.

```sh
set -eu
dir=specs/030-mercado-audiovisual
destino="$(mktemp -d)"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
git show f79f745e87260b9a13535c8b29515faa274fd0af:src/skin-rig.js > "$destino/v53.js"
node --test tests/weight-shift.test.cjs tests/organic-motion.test.cjs tests/market-ped-pose.test.cjs tests/market-ped-renderer.test.cjs
node --test tests/player-garment-fit.test.cjs tests/jacket-fit.test.cjs tests/player-jeans-side.test.cjs
node "$dir/movimiento.cjs" "$destino/v53.js" > "$destino/articulaciones-53.json"
node "$dir/movimiento.cjs" > "$destino/articulaciones-54.json"
blender -b -t 1 --factory-startup --python-exit-code 1 -P "$dir/movimiento-ropa.py" -- "$destino/v53.js" "$destino/ropa-53.json"
blender -b -t 1 --factory-startup --python-exit-code 1 -P "$dir/movimiento-ropa.py" -- src/skin-rig.js "$destino/ropa-54.json"
```

## Estabilidad al inspeccionar el ajuste

En la [primera comparación de cuello del PR](https://github.com/CripterHack/distrito-cero/actions/runs/50678596374) pasaron las comprobaciones generales de geometría. En el examen más fino de la unión entre chaqueta y piel pasaron 144 de 222. Con los pies quietos, el nuevo traslado lateral del peso desplazaba el cuello respecto al encuadre de ajuste. Los puntos de la referencia dejaban de cubrir las mismas superficies.

El creador usa la postura de inspección en el sitio que ya emplea el seguimiento de pies. En reposo mantiene centrado el torso, conserva la respiración y permite los giros voluntarios del cuello. Al empezar a andar, el desplazamiento de los brazos entra con la amplitud de la zancada. La cámara de manos usa la misma postura. El seguimiento distingue ahora los cambios entre estudio y calle aunque el reloj esté detenido.

La [regresión de postura](../../tests/weight-shift.test.cjs) reproduce el desvío y comprueba ambos modos. Como control adicional, se compararon las matrices de los 49 huesos para diez instantes, tres longitudes de cuello, tres direcciones de la mirada y tres variantes. Los 270 reposos del estudio coinciden con v0.20.53 y los 270 de calle conservan la animación de la [revisión previa al ajuste](https://github.com/CripterHack/distrito-cero/commit/8d2a6301f38e7e5937ed0ba5b1a331cd354146f7). Se mantienen los 85 píxeles de referencia y las 222 comprobaciones de cobertura y profundidad.

## Primera fijación de la mirada

Al comenzar a observar al jugador, el primer cálculo aplicaba el giro completo del pecho, cuello y cabeza aunque aún no hubiera transcurrido tiempo. La [prueba de párpados](../../qa/market-resident-blink-v02038/captura.py) lo detectó al cambiar de lado al visitante con el reloj detenido. El [informe de ese intento](https://github.com/CripterHack/distrito-cero/actions/runs/50679983584) también confirma las 222 comprobaciones de la chaqueta y el cuello.

La nueva fijación parte de la postura de la animación. La mirada local responde a la posición del visitante. Al avanzar el reloj, cuello y pecho siguen al jugador con la curva de respuesta existente. Volver hacia atrás en el tiempo reinicia la postura y repetir el mismo instante la deja quieta. Se comprueban posiciones a izquierda y derecha a dos distancias de cámara. La [regresión de seguimiento](../../tests/weight-shift.test.cjs) compara además el giro una vez transcurrido un segundo.

Para revisar las dos pupilas con los párpados abiertos y cerrados en la calle, ejecutar desde la raíz del proyecto.

```sh
salida="$(mktemp -d)"
DC_QA_BROWSER=/usr/bin/chromium python3 qa/market-resident-blink-v02038/captura.py --html index.html --out "$salida/parpadeo" --smoke
```
