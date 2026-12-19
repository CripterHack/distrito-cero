# Recarga, continuidad y contacto

[Especificación](README.md) · [Barrido de prendas](geometria.md) · [Movimiento por postura](movimiento.json) · [Capturas y movimiento en WebGL](../../qa/reload-v02048/README.md)

## La postura del 52 %

Con Nómada de pie, elevación neutra y peso de apuntado 0,2, la referencia central de la palma izquierda pasa de 11,7 a 382,5 mm por delante del origen del personaje. Es una coordenada respecto al personaje. La [prueba de geometría](geometria.md) mide aparte la relación con la ropa. Allí se comprueban también la mano derecha, las uñas y el cargador.

La flexión estimada pasa de 74,2° a 41,6°. Se mide el ángulo entre el vector codo–muñeca y el vector muñeca–centro de la mano. La referencia de palma es `[-0.2637, 0.827, 0.006]` en metros antes de animar la malla. Esta medida expresa el cambio de dirección del gesto, sin estimar la torsión axial de la muñeca.

## Trayectoria

Comparación con [v0.20.47](https://github.com/CripterHack/distrito-cero/commit/d430971d1655026d3b6c53fd070a3eea60961eb8). La referencia de tiempo de escena es 1,25 s. Se cambia solo el avance de la acción en 75 intervalos de 1/60 s. En cada postura se resuelven seguimiento, montaje, brazos y dedos. Para los pesos de apuntado 0 y 0,2 se mira al frente. A 1 se prueban cinco elevaciones desde −0,75 hasta +0,75 radianes. Las dos posturas dan 14 recorridos de 76 instantes por versión.

| Medida | v0.20.47 | v0.20.48 |
|---|---:|---:|
| Mayor paso entre dos instantes de las palmas o del cargador, todos los recorridos | 38,037 mm | 27,594 mm |
| Mayor paso de la palma izquierda en el caso original | 24,659 mm | 21,768 mm |
| Mayor paso de la palma derecha en ese caso | 20,842 mm | 2,872 mm |

La separación entre el ancla de la pieza y la palma durante el agarre redondea a 0,000 mm. Se conservan las posiciones de origen de la simulación para las 756 combinaciones de equipo, apuntado, preparación, inclinación y postura de la serie. La huella de esa secuencia coincide en ambas revisiones. La regresión de Node comprueba también un disparo y una recarga en movimiento con el reloj de simulación activo.

El [control de anatomía de la versión anterior](../023-manos-anatomicas/anatomia.md) se repitió con la nueva trayectoria. No detectó autocruces ni inversión de normales en 40 fases por mano y arma (pistola y fusil).

## Reproducción

Ejecutar en la raíz de la revisión que se va a comprobar. La misma versión de Node debe usarse en ambas carpetas para comparar huellas numéricas. Se usó Node 24.22.3 y Blender 4.3.2.

```sh
set -eu
python3 build.py --check
node --test tests/pistol-reload-clearance.test.cjs
destino="$(mktemp -d)"
mkdir "$destino/v47"
git archive d430971d1655026d3b6c53fd070a3eea60961eb8 src tests/helpers tools/qa index.html |
  tar -x -C "$destino/v47"
prueba="$PWD/specs/024-recarga-pistola/movimiento.cjs"
(cd "$destino/v47" && node "$prueba") > "$destino/antes.json"
node "$prueba" > "$destino/despues.json"
python3 - "$destino" <<'PY'
from pathlib import Path
import json, sys
folder = Path(sys.argv[1])
saved = json.loads(Path('specs/024-recarga-pistola/movimiento.json').read_text())
for group, file in [('baseline', 'antes.json'), ('current', 'despues.json')]:
    assert saved[group] == json.loads((folder / file).read_text())
assert saved['baseline']['traceSha256'] == saved['current']['traceSha256']
PY
blender -b -t 1 --python-exit-code 1 -P specs/023-manos-anatomicas/verificar.py -- --sweep
```

## Límites

El barrido cubre poses preparadas y la zona central de las prendas. No certifica el contacto de cada dedo con el otro, el recorrido continuo entre muestras, la transición entre armas ni el rendimiento de una GPU física. Siguen pendientes los contactos del fusil con el pulgar y el meñique, el giro al bajar los prismáticos y la revisión de los brazos al cambiar de equipo.

Con la pistola lista y apuntado cero, en la escena del primer disparo de la prueba de Node, el destello en la boca del arma aparece 146 mm por delante del inicio de la traza, medidos sobre el eje de avance. La [prueba de obstrucción](../../tests/equipment.test.cjs) comprueba que el muro detiene el disparo. Queda por revisar el efecto visual de cerca junto a paredes.
