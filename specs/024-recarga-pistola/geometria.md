# Manos y cargador frente al tronco durante la recarga

[Especificación](README.md) · [Mediciones a nivel](geometria.json) · [Mirada hacia abajo](inclinacion.json)

En v0.20.47 la mano izquierda podía desaparecer por completo dentro del pantalón. En ese instante ni siquiera cortaba la superficie. Por eso la prueba comprueba también si queda rodeada de tela.

## Resultado de la corrección

Cada celda cuenta las muestras con algún cruce de caras o algún punto entre paños. Una pose puede afectar a varias piezas a la vez. La última columna cuenta cada pose afectada una sola vez.

| Serie | Mano izquierda | Mano derecha | Cargador | Alguna pieza |
|---|---:|---:|---:|---:|
| v0.20.47, horizontal | 936/1512 | 914/1512 | 885/1512 | 944/1512 |
| v0.20.48, horizontal | 0/1512 | 0/1512 | 0/1512 | 0/1512 |
| v0.20.48, mirada hacia abajo | 0/504 | 0/504 | 0/504 | 0/504 |

En la postura del fallo original, al 52 % de la recarga, de pie, con apuntado 0,2, tanto en Nómada urbano como en Aurora entallada, los **4.211 puntos de piel y los 215 de uñas** de la mano izquierda quedan entre paños del pantalón en v0.20.47. Lo mismo sucede con las 36 esquinas de los 12 triángulos del cargador. Ninguna de las dos piezas corta el pantalón en esa postura. En v0.20.48 no queda ningún punto de la mano o del cargador entre esos paños en la misma postura.

## Qué se ha medido

- Serie principal de 1.512 muestras por versión. Nómada con corte urbano y Aurora con corte entallado usan sus complexiones de referencia (−0,25 y −0,10), además de los extremos −1 y +1. Con cada perfil se ensayan ambas posturas (de pie y en cuclillas), tres pesos de apuntado (0, 0,2 y 1) y 42 fases. La inclinación de la cámara es 0.
- Serie adicional de 504 muestras en v0.20.48. Se baja la mirada a −0,75 radianes, con los dos cortes a complexión +1 y pesos de apuntado 1, 0,5 y 0,2. Esta combinación acerca la base del cargador a la camiseta al entrar y salir de la recarga.
- Las 42 fases son los extremos 0 y 100 %, más las 40 muestras del [estudio de manos](../023-manos-anatomicas/anatomia.md), desde 2 hasta 99,5 % en pasos de 2,5 puntos. Las poses se preparan por separado a 1,25 s de escena, sin desplazamiento ni retroceso, con la pistola lista y `aiming` desactivado. En la última fase se ha retirado el estado de recarga. Varias fases pueden compartir postura.

## Geometría y límites

1. [cintura.cjs](cintura.cjs) usa `WeaponHandling.present`, el seguimiento de movimiento del personaje y el esqueleto de 49 huesos. Las manos de primer plano conservan 8.596 triángulos por lado, incluidas las uñas y la región de antebrazo que entra en el puño. Los puntos de cada material se agrupan por posición de reposo, huesos y pesos. Se transforma también la malla del cargador con `partPoint` y se expresa en el espacio local del cuerpo.
2. En el pantalón y la chamarra de ambos cortes y en la camiseta urbana se incluyen los triángulos cuyas tres esquinas cumplen `abs(x) < 0.166` e `y > 0.67` en metros antes de posar la prenda. El corte separa el tronco de las bocamangas, incluido el ribete entallado almacenado en la malla del pantalón. La referencia de CPU aplica las correcciones de prenda, la complexión y la deformación por cuaterniones duales.
3. [verificar.py](verificar.py) descarta primero las parejas de piezas con cajas disjuntas. Con las demás busca pares de triángulos en intersección mediante las jerarquías de volúmenes de Blender. Para cada punto dentro de la caja de una prenda lanza rayos hacia delante y atrás por el eje Z local. Si encuentra tela de la misma malla en ambos sentidos, registra ese punto una vez. Un solo par en cruce o un solo punto entre paños en la entrega evaluada hace fallar el ensayo.
4. En el JSON, `topology` indica puntos y triángulos por malla. `byPart` y `affected` recogen los recuentos por pieza y las fases afectadas. Si hay defectos en la fase del 52 %, `at52` detalla por pareja los pares en cruce y los puntos entre paños, en ese orden. `at52PaletteSha256` identifica los bytes de las 49 matrices de esa pose. Se reutilizan resultados cuando coinciden la paleta y las posiciones del cargador en el mismo perfil.

La prueba cubre los paneles indicados y las fases muestreadas. Los rayos en un solo eje no equivalen a una prueba general de volumen cerrado. Quedan fuera los contactos entre manos, los puños, el resto del arma, las transiciones a otros objetos y la evaluación de una partida continua.

## Reproducir

Se usaron Node.js 24.22.3 y Blender 4.3.2 con su NumPy incluido. Desde la raíz del proyecto se puede ejecutar la prueba breve de 252 muestras con el primer comando de Blender. El barrido con comparación usa un directorio temporal para el código publicado en v0.20.47.

```sh
set -eu
python3 build.py --check
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
prueba=specs/024-recarga-pistola/verificar.py
blender -b -t 1 --python-exit-code 1 -P "$prueba"
destino="$(mktemp -d)"
mkdir "$destino/v47"
git archive d430971d1655026d3b6c53fd070a3eea60961eb8 src tests/helpers tools/qa index.html |
  tar -x -C "$destino/v47"
blender -b -t 1 --python-exit-code 1 -P "$prueba" -- --sweep \
  --baseline "$destino/v47" --out "$destino/geometria.json"
blender -b -t 1 --python-exit-code 1 -P "$prueba" -- --down --sweep \
  --out "$destino/inclinacion.json"
```
