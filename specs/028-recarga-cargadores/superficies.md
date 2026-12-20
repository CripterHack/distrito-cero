# Recarga, dedos y superficies del personaje

[Datos de la comparación](superficies.json) · [Medidor de Blender](superficies.py) · [Exportador de poses](superficies.cjs)

El ensayo principal compara [v0.20.51](https://github.com/CripterHack/distrito-cero/commit/7145163f90f26de5f59bae7380bc52d7a3f846cf) y v0.20.52 con el mismo medidor. Abarca 560 poses por revisión y un control adicional de 220, presentado por separado. Cada combinación de apariencia y equipo aporta 56 muestras al ensayo principal.

- Nómada usa la cazadora urbana con complexión −0,25 y Aurora la chaqueta entallada con complexión −0,10.
- Se evalúan `smg`, `rifle`, `sniper`, `gauss` y `emp`. Los dos últimos comparten el nuevo recorrido por delante de la cintura.
- Se inicia una recarga con el personaje quieto. Las posturas se preparan con el equipo listo, el reloj a 1,25 s y el tiempo restante ajustado al porcentaje de cada muestra. Se fija también el peso de encare en los modelos que lo suavizan por separado.

| Caso | Postura | Peso de apuntado | Inclinación | Muestras por combinación |
|---|---|---:|---:|---:|
| 0 | De pie | 0 | 0 rad | 34 |
| 1 | En cuclillas | 1 | +0,30 rad | 16 |
| 2 | En cuclillas | 0,5 | −0,75 rad | 6 |

Las fases exactas constan en `sampling.cases`. Las 170 muestras del **agarre cerrado** corresponden al intervalo común del 30 al 80 % de la recarga. Así se separan la llegada de los dedos, la sujeción y el inicio de la apertura. De esas muestras, 68 corresponden a `gauss` y `emp`.

## Piel distal contra el cargador

Se mide el mínimo por dedo entre los vértices de piel cuyo hueso dominante es la falange distal y la caja en movimiento. Las tres aristas se reconstruyen de sus triángulos ya transformados. Se verifican ocho esquinas, ortogonalidad y dimensiones de 58 × 180 × 95 mm. El signo negativo indica que un vértice entra en el volumen. La distancia de los vértices es una aproximación al espacio entre superficies. La prueba de intersección por triángulos se realiza aparte e incluye las uñas.

| Dedo izquierdo | v0.20.51, mm | v0.20.52, mm |
|---|---:|---:|
| Índice | 3,1198–3,1203 | 0,7603–0,7607 |
| Medio | 3,2011–3,2014 | 0,7441–0,7445 |
| Anular | 3,1825–3,1829 | 0,7539–0,7543 |
| Meñique | 7,0489–7,0492 | 0,7679–0,7683 |
| Pulgar | 1,3491–1,3496 | 0,7635–0,7640 |

El **meñique izquierdo** pasa de quedar a unos 7 mm a mantenerse a unos 0,77 mm del cargador durante el agarre cerrado. En las 560 poses, el mínimo firmado de toda la mano izquierda, incluidas las uñas, pasa de −22,0835 a +0,5834 mm. El peor valor anterior aparecía en Nómada con `sniper` al 13 % de la recarga, en el caso 2.

## Cruces de triángulos

El cuerpo del equipo agrupa las piezas que no son la empuñadura ni el cargador. Los detalles por dedo son subconjuntos de la mano completa.

| Superficies | Poses antes | Poses ahora | Pares antes | Pares ahora |
|---|---:|---:|---:|---:|
| Izquierda y cargador | 330 | 0 | 25.368 | 0 |
| Falange proximal del meñique y cargador | 50 | 0 | 1.670 | 0 |
| Izquierda y cuerpo del equipo | 120 | 40 | 20.122 | 12.582 |
| Falange distal del meñique y cuerpo del equipo | 50 | 40 | 1.796 | 1.520 |
| Izquierda y torso | 106 | 0 | 33.508 | 0 |
| Izquierda y cintura | 13 | 1 | 783 | 126 |
| Derecha y torso | 182 | 18 | 49.590 | 5.300 |
| Cargador y torso | 141 | 7 | 20.562 | 144 |
| Cargador y cintura | 15 | 3 | 573 | 123 |
| Empuñadura y torso | 108 | 22 | 6.312 | 1.854 |
| Cuerpo del equipo y torso | 419 | 267 | 67.500 | 14.734 |
| Cargador y puños completos | 355 | 229 | 16.195 | 10.044 |
| Cuerpo del equipo y puños completos | 232 | 144 | 8.171 | 2.702 |

En ambas versiones, las manos se mantienen separadas entre sí, de las mangas, del exterior del puño y del rostro en las 560 poses. En v0.20.52 la izquierda aún cruza el cuerpo del equipo en las 40 muestras con el apoyo delantero en reposo, al 0 y al 100 %.

### Control adicional junto a los extremos

Se repitió el ensayo con los casos 0 y 1 al 1, 2, 3, 4, 5, 7, 9, 95, 96, 98 y 99 %. Estas **220 poses adicionales por revisión** se cuentan por separado. El mínimo de la izquierda frente al cargador fue +8,2169 mm en la nueva versión.

| Superficies | Poses antes | Poses ahora | Pares antes | Pares ahora | Poses nuevas con cruce |
|---|---:|---:|---:|---:|---:|
| Izquierda y cargador | 48 | 0 | 2.260 | 0 | 0 |
| Izquierda y cuerpo del equipo | 216 | 96 | 51.186 | 16.326 | 0 |
| Meñique distal izquierdo y cuerpo del equipo | 132 | 88 | 4.456 | 3.872 | 16 |
| Empuñadura y torso | 36 | 40 | 3.556 | 3.614 | 8 |

El siguiente ajuste de dedos debe revisar la recuperación del apoyo delantero. El meñique distal registra **12 poses nuevas con cruce al 98 %** con `smg`, `rifle` y `sniper`, y cuatro al 99 % con `gauss`. En el primer grupo son 65 pares por pose y en el segundo un par por pose. Esos cruces de la falange distal aparecen en poses ya afectadas por otras zonas de la mano. La empuñadura registra ocho poses nuevas contra el torso de Nómada, de pie, al 5, 7, 9 y 95 % con `gauss` y `emp`.

### Límites del ensayo principal

- **Mano derecha.** Las 460 poses de cruce con el cargador se localizan en la falange distal del índice. El mínimo firmado de la derecha es −4,956 mm en ambas versiones. También persisten cruces de la mano derecha con el cuerpo del equipo en las 560 poses.
- **Cintura con `sniper`.** En el caso 2, la izquierda de Nómada cruza la cintura al 52 %. El cargador cruza la cintura de Nómada al 40 y al 52 %, y la de Aurora al 52 %. Estos cruces ya estaban presentes en la referencia.
- **Ropa con `gauss` y `emp`.** En sus 68 muestras de agarre cerrado se registran cero cruces de las manos, el cargador, la empuñadura y el resto del equipo con el torso y la cintura. Al principio y al final del recorrido quedan ocho poses nuevas con cruce empuñadura–torso en Nómada, de pie, al 6, 8, 90 y 94 % de cada recarga. El cuerpo del equipo y la manga siguen cruzándose en diez poses y los pares aumentan de 90 a 98.
- **Rostro.** Persisten las diez poses de cruce entre el cuerpo del equipo y la cara, en cuclillas a +0,30 rad con `smg`, `rifle` o `sniper`.

### El puño de Aurora

Al considerar las 280 poses de Aurora, los cruces de cargador con el puño completo bajan de 247 a 205. Hay **22 poses con un cruce nuevo** en la postura de pie con `gauss` y `emp`. Ocurre al 24, 25, 26, 27, 30, 78, 80, 81, 82, 83 y 84 % en cada equipo. El desvío lateral de la mano ya vale cero en esas muestras. En una prueba aislada con el ajuste de dedos y sin adelantar el conjunto, al 24 y al 82 % se contaron cero pares. Al adelantarlo se midieron 52 pares por pose.

Durante el agarre cerrado, el total de poses afectadas con ambos perfiles se mantiene en 85 de 170, pero cambia su distribución. Nómada pasa de 6 a 0 y Aurora de 79 a 85. Con `gauss` y `emp` en Aurora, el puño completo pasa de 906 a 1.798 pares en ese intervalo, y su cara exterior de 168 a 300. El ajuste del puño izquierdo sigue pendiente. El archivo de datos separa el puño completo por perfil en `magazineCuffByProfile`.

En las 22 poses nuevas, las caras del cargador que se cruzan con el puño izquierdo son las de los lados −X y −Z en coordenadas del objeto. De los 52 pares por pose, 42 corresponden al remate de manga almacenado en `32pants` (ocho de su cara exterior) y diez a la cara interna de `31jacket`. La franja afectada de ambas capas está entre Y 0,879 y 0,8888 m en la postura de referencia.

Para la próxima revisión conviene probar un recogido local de ambas capas hacia el antebrazo, manteniendo el recorrido del equipo y el agarre. Al recortar los triángulos por la caja, la extensión desde la cara −Z llega a 1,72 mm en estas 22 poses y a 2,01 mm durante la extracción al 52 %. Un ensayo de 2–3 mm en esa dirección permitiría revisar el borde, la continuidad entre capas y la separación de la piel. El resultado de ese ajuste sigue pendiente de verificación.

## Postura de ambos brazos

Los máximos siguientes corresponden a las 68 muestras de agarre cerrado de `gauss` y `emp`. Se mide la elevación del brazo desde la vertical descendente, la flexión del codo respecto a la extensión, el ángulo entre el antebrazo y el eje de la mano y la distancia del hombro a la muñeca.

| Indicador | Izquierda anterior | Izquierda actual | Derecha anterior | Derecha actual |
|---|---:|---:|---:|---:|
| Elevación del brazo | 22,809° | 52,976° | 43,584° | 41,821° |
| Flexión del codo | 89,399° | 44,708° | 144,788° | 118,318° |
| Ángulo de muñeca | 92,765° | 51,628° | 92,378° | 81,916° |
| Distancia hombro–muñeca | 544,305 mm | 531,048 mm | 233,707 mm | 318,646 mm |

La mano de apoyo viaja más alta y la derecha se separa del torso. Disminuyen los máximos de flexión del codo y de desviación de la muñeca. La muñeca derecha todavía alcanza 81,916°. El informe guarda la combinación de perfil, equipo, caso y fase de cada máximo. Las mediciones son estáticas y no cuantifican la velocidad entre poses.

## Qué se ha medido

El [auxiliar de la unidad 026](../026-contacto-manos/brazos.cjs) aplica la deformación por cuaterniones duales y el ajuste de las prendas. Las piezas de equipo se colocan con `partPoint`, incluida la rotación del cargador. Blender comprueba con `BVHTree.overlap` 8.596 triángulos por mano en el nivel de máximo detalle frente a la otra mano, la ropa, las 9.672 caras del rostro y las piezas del equipo. Para localizar los cruces con el equipo se usa la mayoría de los huesos dominantes de los tres vértices. La zona de la palma incluye la base de la muñeca.

Se conserva el criterio de [mangas de la unidad 026](../026-contacto-manos/brazos.md). En la postura de referencia, los triángulos de manga tienen un peso de brazo superior a 0,75 en cada vértice y los de ropa del tronco inferior a 0,25. Se excluye la unión de la sisa. El torso empieza a 0,85 m y la cintura cubre el resto hasta 0,67 m. El puño incluye los triángulos de manga con algún vértice por debajo de 0,96 m. Frente a la propia piel se toma su exterior. Frente al equipo se publican tanto el puño completo como el subconjunto exterior.

Cada fila de `crossings` guarda las poses con cruces antes y después, las parejas de triángulos antes y después y las poses con un cruce nuevo para esa comparación. Los grupos `closed`, `heavy` y `heavyClosed` son subconjuntos de `all`. Los sufijos de falange y los de dedo detallan una parte del total. No se deben sumar esos subconjuntos. Cuando no se observa ningún cruce en ninguna revisión, la fila se omite.

Una pareja de triángulos en intersección no determina la profundidad ni la presión del contacto. Una superficie totalmente encerrada en otra puede quedar sin detectar. La prueba no cubre los intervalos entre poses, los cambios de equipo, la cancelación, el pelo, los ojos independientes ni todas las combinaciones del editor. La comodidad y el ritmo del movimiento requieren también la revisión visual en el juego.

## Reproducción

Desde la raíz de v0.20.52 con Node 24.22.3, Blender 4.3.2 y Python 3 en Linux. El medidor usa los módulos del juego de cada revisión. El comando compara el informe completo con el publicado.

```sh
set -eu
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
tmp=$(mktemp -d)
mkdir "$tmp/base"
git archive 7145163f90f26de5f59bae7380bc52d7a3f846cf src tests/helpers tools/qa version.json | tar -xf - -C "$tmp/base"
d=specs/028-recarga-cargadores
blender -b -t 1 --factory-startup --python-exit-code 1 -P "$d/superficies.py" -- "$tmp/base" "$PWD" "$tmp/resultado.json"
cmp "$tmp/resultado.json" "$d/superficies.json"
```

Para repetir el control adicional, en la misma sesión y con el directorio temporal anterior, se cambian sólo las fases y se imprimen las columnas de la tabla de extremos. La última cifra de cada fila cuenta los cruces ausentes en la misma postura de referencia.

```sh
cat > "$tmp/extremos.py" <<'PY'
from pathlib import Path
import sys

directory, base, current = sys.argv[sys.argv.index('--')+1:]
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(directory).resolve()))
from superficies import CONFIG, run

CONFIG['cases'] = CONFIG['cases'][:2]
for case in CONFIG['cases']:
    case['phases'] = [1,2,3,4,5,7,9,95,96,98,99]
a, b = (run(root)[1] for root in (base, current))
assert len(a) == 220 and a.keys() == b.keys()
print('minLeftMm', min(row['left'] for row in b.values()))
for key in ('L-magazine','L-body','L-body/little2L','grip-torso'):
    x, y = ([rows[k]['hits'][key] for k in a] for rows in (a,b))
    new = [k for k in a if b[k]['hits'][key] and not a[k]['hits'][key]]
    print(key, sum(map(bool,x)), sum(map(bool,y)), sum(x), sum(y), len(new))
    print(new)
PY
blender -b -t 1 --factory-startup --python-exit-code 1 -P "$tmp/extremos.py" -- "$d" "$tmp/base" "$PWD"
```
