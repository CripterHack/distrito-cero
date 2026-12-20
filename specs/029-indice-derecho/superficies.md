# Superficies del índice y del pulgar derechos

[Datos](superficies.json) · [Recarga del revólver](superficies-revolver.md) · [Comprobación aislada del pulgar](pulgar.md) · [Medidor de Blender](superficies.py) · [Exportador de poses](superficies.cjs) · [Pruebas de regresión](../../tests/primary-index.test.cjs)

## Poses comparadas

Se evaluó a Nómada con cazadora urbana y complexión −0,25 y a Aurora con chaqueta entallada y complexión −0,10. Cada versión aporta 978 poses de máximo detalle. El reloj del juego está a 1,25 s y el personaje quieto, con el equipo listo y sin retroceso.

| Grupo | Poses | Condiciones |
|---|---:|---|
| Recarga | 560 | Las [tres posturas de la unidad 028](../028-recarga-cargadores/superficies.md) con subfusil, fusil, fusil de precisión, Gauss y EMP |
| Extremos de la recarga | 220 | De pie y en cuclillas a +0,30 rad, al 1, 2, 3, 4, 5, 7, 9, 95, 96, 98 y 99 % |
| Pulsación | 198 | Los cinco equipos anteriores más escopeta, lanzador, pistola y revólver. De pie, apuntado completo, inclinación nula, once pesos de pulsación de 0 a 1 en incrementos de 0,1 |

Son instantáneas del gesto. La serie de pulsación fija `triggerWeight` directamente. Los pesos no representan intervalos regulares de tiempo ni disparos consecutivos.

## El índice y las piezas del equipo

Las dos primeras filas de la siguiente tabla corresponden a la recarga principal. Los cruces del índice con el cargador se concentran en la falange distal. Antes del cambio, la cara derecha del guardamonte cortaba las falanges media y distal al recargar.

| Grupo y pieza frente al índice derecho | Poses antes | Poses ahora | Pares antes | Pares ahora |
|---|---:|---:|---:|---:|
| Recarga, guardamonte | 560 | 0 | 47.040 | 0 |
| Recarga, cargador largo | 460 | 0 | 25.230 | 0 |
| Extremos, guardamonte | 220 | 0 | 18.480 | 0 |
| Extremos, cargador largo | 220 | 0 | 12.320 | 0 |
| Pulsación, guardamonte | 198 | 0 | 23.562 | 0 |
| Pulsación, gatillo | 126 | 0 | 6.804 | 0 |
| Pulsación, cargador | 50 | 0 | 2.150 | 0 |
| Pulsación, caja fija de la escopeta y el lanzador | 20 | 0 | 860 | 0 |

En las **780 muestras de recarga** el mínimo de la mano derecha frente al cargador pasa de −4,956 a +1,275 mm. El índice descansa a unos 0,795 mm del guardamonte y a 18,066 mm del gatillo. La izquierda sigue sin cruzar el cargador en las dos series.

Durante la pulsación el índice se aparta del guardamonte y se acerca de nuevo al encajar la yema en el gatillo. La esquina del cargador queda más cerca a medio recorrido. Para cada pieza se muestra el mínimo en milímetros entre los equipos que la incluyen. La serie completa está en `pressureMinMm`.

| Peso | Guardamonte | Cargador | Gatillo | Caja principal | Tambor del revólver |
|---:|---:|---:|---:|---:|---:|
| 0 | 0,795 | 1,275 | 18,066 | 12,845 | 21,580 |
| 0,4 | 5,163 | 1,826 | 17,084 | 3,919 | 13,438 |
| 0,5 | 4,997 | 1,227 | 14,527 | 2,866 | 11,308 |
| 0,7 | 2,842 | 3,618 | 7,880 | 2,418 | 8,005 |
| 0,9 | 0,970 | 5,051 | 1,783 | 2,591 | 6,874 |
| 1 | 0,681 | 5,261 | 0,726 | 2,661 | 6,715 |

El índice derecho no cruza la superficie ovalada de la empuñadura, la mano izquierda ni los otros dedos derechos en el barrido. El tambor y el índice tampoco se cortan en las dos versiones completas. Estas dos versiones combinan una geometría y una curva diferentes. El barrido por sí solo no aísla el efecto de elevar el tambor.

## El pulgar junto a la caja

La yema se apoya junto a la estría derecha superior (`high`, a −75 mm de altura). En las 978 poses su falange distal queda entre **0,6205 y 0,6218 mm** de la estría. El mínimo del pulgar con la caja principal es **+0,0478 mm**. Este margen es pequeño. Al cambiar la malla, la precisión o la postura hay que revisar en primer lugar esa zona.

En v0.20.52 la piel del pulgar penetraba hasta 21,6994 mm en la caja y 2,8246 mm en la estría. En las tres series de v0.20.53 no se detectaron cruces de triángulos del pulgar con el equipo ni con los otros dedos.

| Grupo y pieza frente al pulgar derecho | Poses antes | Poses ahora | Pares antes | Pares ahora |
|---|---:|---:|---:|---:|
| Recarga, caja | 560 | 0 | 50.400 | 0 |
| Recarga, estría superior | 560 | 0 | 43.120 | 0 |
| Extremos, caja | 220 | 0 | 19.800 | 0 |
| Extremos, estría superior | 220 | 0 | 16.940 | 0 |
| Pulsación, caja | 154 | 0 | 14.124 | 0 |
| Pulsación, estría superior | 198 | 0 | 15.246 | 0 |

Se comprueban los dos criterios de las [pruebas de contacto](../../tests/primary-index.test.cjs). El índice requiere más de 0,3 mm de separación. Para el pulgar se exige separación positiva y menos de 1,5 mm hasta la estría. En ambos casos se revisan también los cruces de triángulos. El primer ensayo del medidor aplicó el margen del índice al pulgar y detectó que éste no lo alcanza. Se separaron los criterios por dedo de acuerdo con la prueba de regresión. Al valorar si el margen basta en movimiento, conviene considerar la precisión de la representación en cada GPU.

## La unión del índice y el medio

La segunda estría lateral de la empuñadura (`mid`, a −108 mm de altura en el objeto) conserva **un par de triángulos** en cada pose de recarga. En la pulsación pasa de 198 a 162 poses con un par, con pesos de 0 a 0,8. Se trata de la misma zona de piel entre dedos. Dos vértices del triángulo pertenecen al índice proximal y quedan fuera. El tercero pertenece al medio proximal y entra hasta 0,102 mm en las recargas o 0,138 mm durante la pulsación. El vértice más cercano dominado por el índice dista al menos 3,732 mm de esa estría.

En el resto de esa pieza aún entran la palma y el medio hasta 2,575 y 2,929 mm, respectivamente. Para comprobar su visibilidad en el fusil de Nómada de pie al 0 % de recarga se lanzaron rayos desde 20 cm hacia 1.651 puntos interiores de la cara exterior de la estría. En ambas revisiones la mano tapó todos los puntos en cinco direcciones horizontales del objeto, a 0°, ±45° y ±75° respecto a +X. Este control se limita a esa cara y esa pose.

## Límites y controles

Al excluir las matrices de las seis falanges del índice y el pulgar derechos, las otras 43 matrices del esqueleto dan la misma huella conjunta antes y después en las 978 poses. No aparecen poses nuevas de cruce de manos entre sí ni con torso, cintura o mangas. Quedan los siguientes casos.

- En las 560 poses principales de recarga persisten los 18 cruces de la mano derecha con el torso y uno de la izquierda con la cintura. Los cruces del cargador con los puños siguen en 229. En los extremos la derecha aún cruza el torso en 34 poses, con 10.394 pares antes y 9.656 ahora.
- La derecha sigue cruzando otras superficies del cuerpo del equipo en las 560 poses principales. Los pares de triángulos bajan de 269.360 a 113.680. El total `R-body` incluye las estrías.
- En las 22 pulsaciones de la pistola sigue habiendo 63 pares por pose entre su cargador y el meñique derecho, 43 de la falange media y 20 de la distal. El mínimo de la mano frente a ese cargador es −4,339 mm. El índice queda a más de 39 mm.
- En las 22 pulsaciones del revólver permanecen 40 pares por pose entre las falanges distales del índice izquierdo y el medio derecho.

Queda por evaluar el gesto con más cuerpos y prendas, en otros niveles de detalle y entre las muestras. El contacto durante una pulsación de un solo paso se comprueba por separado en la simulación.

## Método

Se usan las mallas del juego con deformación por cuaterniones duales. El [auxiliar de la unidad 026](../026-contacto-manos/brazos.cjs) aplica además la forma y el ajuste de cada prenda. Las regiones de ropa y la identificación de falanges de [la unidad 028](../028-recarga-cargadores/superficies.py) se mantienen. En cada vértice de la piel o de la uña se considera el hueso de mayor peso. Al clasificar una cara gana el hueso más frecuente de sus tres vértices, o el primero si hay empate.

Se contrastan los 8.596 triángulos de cada mano mediante `BVHTree.overlap`. Al comprobar si el índice y el pulgar cruzan otros dedos de su mano se excluyen las caras que comparten vértices. El equipo se transforma con `partPoint`. Las cajas se localizan por el centro de sus ocho esquinas, independientemente del orden de los materiales. Se reconstruyen sus tres ejes a partir de los triángulos transformados. Se evalúa por separado el tambor de 16 lados, con las tapas y el contorno del polígono. Así se puede detectar también un vértice interior aunque no haya cruce entre superficies.

En los datos, las columnas de `crossings` cuentan poses antes y después, pares de triángulos antes y después y poses con un cruce nuevo. Los subtotales de dedos y piezas no se suman al total de la mano. Los rangos en milímetros reúnen el menor y el mayor de los mínimos por pose. El signo negativo indica un vértice interior. Salvo las claves con prefijo de otra zona, las distancias se refieren a los vértices dominantes del índice derecho, incluidas las uñas. La distancia entre vértices y superficies no es la separación mínima exacta entre dos mallas. Las intersecciones no cuantifican la presión sobre la piel.

## Reproducción

Desde la raíz de la revisión actual con Node y Blender 4.3.2. El exportador toma la lógica y la geometría de cada árbol por separado.

```sh
set -eu
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
tmp=$(mktemp -d)
mkdir "$tmp/base"
git archive 903de5d31487c96e47e087b979884c3216193769 src tests/helpers tools/qa version.json | tar -xf - -C "$tmp/base"
d=specs/029-indice-derecho
blender -b -t 1 --factory-startup --python-exit-code 1 -P "$d/superficies.py" -- "$tmp/base" "$PWD" "$tmp/resultado.json"
cmp "$tmp/resultado.json" "$d/superficies.json"
```
