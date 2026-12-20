# Las manos al recuperar el apoyo

[Resultados por postura](malla.json) · [Generador de poses](malla.cjs) · [Verificación en Blender](malla.py) · [Método de la superficie](../023-manos-anatomicas/anatomia.md)

## Dónde se cruzaban los dedos

Al terminar de recargar la pistola, el índice izquierdo atravesaba el dedo medio derecho al recuperar su apoyo. Al cancelar la recarga para elegir el fusil, la palma izquierda cruzaba la yema del anular derecho. La geometría de cada mano por separado pasaba la comprobación anterior. Para detectar ambos defectos se añadió la comparación directa entre las dos superficies.

| Serie de Nómada | Posturas probadas | Con cruces entre manos en v0.20.49 | En v0.20.50 |
|---|---:|---:|---:|
| Prismáticos | 84 | 0 | 0 |
| Recarga de la pistola | 136 | 12 | 0 |
| Interrupción para pasar al fusil | 110 | 2 | 0 |
| Interrupción para pasar al revólver | 42 | 0 | 0 |
| **Total** | **372** | **14** | **0** |

Los cruces de la recarga se observaron al 95,5 %, 96 %, 96,5 %, 97 %, 97,5 % y 98 % de la acción en ambas posturas. En la referencia de pie al 97 % se detectaron 59 pares de triángulos cruzados. La mayoría correspondía a las dos falanges distales. En el paso 35 tras elegir el fusil se detectaron 30 pares entre la palma izquierda y el anular derecho. Al imprimir los cruces, el verificador identifica cada cara con el hueso dominante más frecuente de sus vértices. La etiqueta ayuda a localizar el contacto. El recuento usa los triángulos deformados completos.

Al medir cada mano por separado, en ambas revisiones se registraron cero cruces internos y cero inversiones de normales en las 744 comprobaciones por versión. El aumento máximo de longitud de las aristas junto al pulgar al usar prismáticos pasó de 1,029 a 2,812 mm. Es un incremento local que sigue por debajo del límite de 15 mm. En las dos versiones se midieron hasta 5,257 mm durante la recarga y el cambio a revólver y hasta 5,840 mm durante el cambio a fusil.

La [medición del cargador](cargador.md) registra por separado el contacto de las yemas con la pieza.

## Qué representa cada muestra

Se usa el perfil de fábrica de Nómada, semilla 1337, reloj inicial de 1,25 s y postura sin locomoción. Se comparan las mismas dos mallas de 8.596 triángulos cada una, incluida la porción del antebrazo oculta por el puño. El generador descodifica piel y uñas y transforma posiciones y normales con las paletas de cuaterniones duales del juego. La comprobación utiliza el [verificador de una mano](../023-manos-anatomicas/verificar.py) y dos árboles de triángulos de Blender para los cruces entre manos.

- **Prismáticos.** Los 14 pesos de apuntado de la [prueba previa](../025-continuidad-equipo/prismaticos-adicional.md), en tres inclinaciones (−0,75, 0 y +0,75 rad), de pie y en cuclillas.
- **Recarga.** Con apuntado 0,2 se combinan 40 fases espaciadas 2,5 puntos a partir del 2 %, el 0 % y dos barridos de medio punto desde 19 hasta 29 % y desde 94 hasta 100 %. Tras eliminar duplicados resultan 68 fases. Se repiten de pie a nivel y en cuclillas con −0,75 rad.
- **Cancelación.** Para las mismas dos posturas se cambia de arma con la recarga de la pistola al 52 %. Se avanza a 60 Hz sin nuevas entradas desde la selección. Se registran los pasos 0 a 54 al elegir el fusil y 19 a 39 al elegir el revólver, incluidos los extremos.

Los valores de `samples` están agrupados según `series`. Cada fila contiene, por mano, los pares no vecinos que se intersectan, las normales invertidas y el crecimiento máximo en milímetros de aristas junto al pulgar. La última columna indica los pares de triángulos que se cruzan entre ambas manos. Un cruce físico puede afectar a varios pares. El control de la versión actual exige cero cruces e inversiones y un crecimiento inferior a 15 mm, siguiendo el criterio de la unidad 023.

El barrido se limita a las muestras indicadas y comprueba las manos entre sí y contra su propia superficie. El contacto con el cargador, los tubos, el cuerpo y la ropa requiere pruebas distintas.

## Repetición

Desde la raíz de v0.20.50 con Node.js y Blender en la ruta de ejecutables. Se usaron Node.js 24.22.3 y Blender 4.3.2. Los datos se calcularon por series. Tras ajustar la salida lateral de la palma para rodear el cargador del fusil, se repitieron las 110 muestras del cambio a fusil y las 42 del cambio a revólver. Se confirmó la misma huella de la geometría y de las paletas de las otras 220 posturas. Los comandos siguientes repiten el conjunto completo sin reutilizar resultados.

El primer comando de Blender registra la referencia incluso si contiene defectos. El segundo coteja las series y la geometría y comprueba el resultado de la revisión actual. El informe incluye la versión de Blender, las fases, la huella de las mallas y la de las paletas.

```sh
set -eu
destino="$(mktemp -d)"
mkdir "$destino/v49"
git archive c049a58be816dfc4bd6b38ede11de6aae2e10b7d src version.json tests/helpers tools/qa |
  tar -x -C "$destino/v49"
spec=specs/026-contacto-manos
blender -b -t 1 --python-exit-code 1 -P "$spec/malla.py" -- "$destino/v49" "$destino/v49.json"
blender -b -t 1 --python-exit-code 1 -P "$spec/malla.py" -- "$PWD" "$destino/actual.json" "$destino/v49.json"
cmp "$destino/actual.json" "$spec/malla.json"
```
