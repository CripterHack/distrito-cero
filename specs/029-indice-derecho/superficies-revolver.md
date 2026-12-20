# El revólver durante la recarga

[Datos de Blender](superficies-revolver.json) · [Método y límites de las mediciones](superficies.md) · [Medidor](superficies.py) · [Exportador de poses](superficies.cjs)

## Qué cambia

Al subir el tambor, la mano izquierda necesita rodear el guardamonte y alcanzar otra altura. La palma se desplaza hacia fuera y abajo durante la aproximación y la retirada. En la guardia baja el revólver retrocedía hacia el torso. Ahora el juego lo adelanta hasta 200 mm durante la recarga. La corrección se reduce a medida que aumenta el apuntado y se anula al apuntar por completo.

Se contrastaron **156 poses por versión**. El ensayo es independiente de las 978 muestras del índice y el pulgar. Para cada perfil se repiten las 56 fases y posturas de la [recarga de la unidad 028](../028-recarga-cargadores/superficies.md) y las 22 de los extremos. Hay 45 muestras de pie sin apuntar, 27 en cuclillas a +0,30 rad con apuntado completo y seis en cuclillas a −0,75 rad con peso de apuntado de 0,5. El reloj del juego se fija en 1,25 s. Se evalúa el nivel de máximo detalle.

| Superficies | Poses en v0.20.52 | Poses en v0.20.53 | Pares antes | Pares ahora |
|---|---:|---:|---:|---:|
| Mano izquierda y tambor | 110 | 0 | 7.796 | 0 |
| Mano izquierda y guardamonte | 122 | 16 | 8.508 | 1.200 |
| Mano izquierda y caja principal | 34 | 12 | 1.456 | 464 |
| Mano izquierda y cuerpo del equipo | 156 | 16 | 17.760 | 1.664 |
| Mano izquierda y exterior del puño | 2 | 0 | 55 | 0 |
| Mano izquierda y derecha | 24 | 16 | 960 | 704 |
| Mano izquierda y torso | 90 | 22 | 13.947 | 2.377 |
| Mano derecha y torso | 92 | 20 | 26.171 | 4.064 |
| Cuerpo del equipo y torso | 82 | 15 | 17.438 | 369 |
| Empuñadura y torso | 69 | 12 | 7.548 | 696 |
| Cuerpo del equipo y puños | 27 | 0 | 572 | 0 |

El cuerpo del equipo incluye tambor, guardamonte, caja y detalles. No se suman los subtotales. No se registraron poses con un cruce nuevo en las comparaciones de triángulos. Las manos tampoco cortan la cintura en las 156 poses. El mínimo firmado de la izquierda frente al tambor pasa de −14,211 a +0,741 mm en esta serie.

## Agarre y zonas pendientes

En las **34 poses del 30 al 80 %**, la izquierda deja de cortar tanto el guardamonte como el tambor. Su distancia mínima al tambor queda entre 0,7409 y 0,7410 mm y la del guardamonte entre 0,7817 y 0,7818 mm. Ambas manos y el equipo quedan libres de cruces con el torso y la cintura en esas muestras. Al 52 % las seis poses cumplen estos controles. El tambor se evalúa como el sólido de 16 lados extraído del juego, con sus tapas.

Los cruces pendientes se concentran al salir de la postura de apoyo y al recuperarla.

- El guardamonte corta la izquierda al 0, 1, 99 y 100 %. La caja principal lo hace al 0, 1 y 100 %. Las profundidades máximas observadas en vértices son 2,907 y 2,159 mm, respectivamente.
- El índice izquierdo y el medio derecho se cortan en sus falanges distales al 0, 1, 2 y 100 % con ambos perfiles. Las estrías siguen cruzando zonas de la palma derecha.
- Los cruces con el torso quedan en la guardia baja sin apuntar. En Nómada, la izquierda cruza al inicio hasta el 8 % y al regreso desde el 95 %. En Aurora ocurre hasta el 3 % y desde el 98 %. La derecha cruza en Nómada hasta el 10 % y desde el 88 %. Los porcentajes delimitan las muestras afectadas, sin interpolar las fases ausentes.

El ensayo evalúa poses preparadas. Conviene comprobar la velocidad al recuperar la guardia, los cambios de equipo y otras combinaciones de prendas e inclinación.

## Reproducción

Desde la raíz de v0.20.53 con Node 24 y Blender 4.3.2. El modo `--revolver` compara los brazos en posiciones distintas al cambiar el recorrido de apoyo. En este ensayo se registran las huellas del esqueleto de cada versión por separado.

```sh
set -eu
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
tmp=$(mktemp -d)
mkdir "$tmp/base"
git archive 903de5d31487c96e47e087b979884c3216193769 src tests/helpers tools/qa version.json | tar -xf - -C "$tmp/base"
d=specs/029-indice-derecho
blender -b -t 1 --factory-startup --python-exit-code 1 -P "$d/superficies.py" -- "$tmp/base" "$PWD" "$tmp/revolver.json" --revolver
cmp "$tmp/revolver.json" "$d/superficies-revolver.json"
```
