# Manos durante la recarga de Nómada

[Especificación](README.md) · [Resultados por fase](anatomia.json) · [Comprobación](verificar.py) · [Poses](poses.cjs)

Se midieron las dos manos por separado en 40 instantes de la recarga del fusil y otros 40 de la pistola. El perfil de fábrica de Nómada está de pie, con un peso de apuntado de 0,2. Cada muestra se reconstruye desde la misma escena a 1,25 s. El intervalo va del 2 al 99,5 % de la acción en pasos de 2,5 puntos. Algunas fases comparten postura.

| Arma | Mano | Fases con cruces internos en v0.20.46 | En v0.20.47 | Crecimiento máximo de arista en v0.20.46 | En v0.20.47 |
|---|---|---:|---:|---:|---:|
| Fusil | Izquierda | 40/40 | 0/40 | 54,823 mm | 5,840 mm |
| Fusil | Derecha | 40/40 | 0/40 | 29,314 mm | 5,257 mm |
| Pistola | Izquierda | 40/40 | 0/40 | 64,505 mm | 2,961 mm |
| Pistola | Derecha | 40/40 | 0/40 | 29,314 mm | 5,257 mm |

## Qué se mide

Node decodifica los vértices de alta resolución y aplica la referencia de CPU de cuaterniones duales de cada versión. La superficie incluye el tramo del antebrazo cubierto por la manga. En v0.20.46 se mide la piel, con su corrección de muñeca y sin las uñas superpuestas. Se excluyen 95 triángulos degenerados de la mano izquierda y 71 de la derecha. En v0.20.47 piel y uñas forman una superficie de 8.596 triángulos por mano, todos con área. La comparación incluye el cambio de postura del pulgar izquierdo al tomar el cargador de la pistola.

En el JSON, las filas de cada mano siguen el orden de `phasesPercent`. Los valores se leen de izquierda a derecha.

1. `intersectionPairs` cuenta los pares de triángulos que se cruzan según `BVHTree.overlap` de Blender. Se descartan los pares que comparten una posición en reposo, incluso si cambia la UV o el material. Un pliegue puede producir varios pares.
2. `normalFlips` cuenta las caras cuya normal geométrica acaba mirando en sentido contrario a la media normalizada de las normales rotadas de sus vértices. Solo se consideran caras con producto escalar mayor que 0,3 en reposo. Es un indicio de pliegue independiente de la medición de cruces.
3. `maxWebGrowthMm` recoge el mayor aumento de longitud respecto al reposo de una arista junto a la unión entre pulgar e índice. Basta que un extremo tenga Y entre 790 y 865 mm y Z superior a 5 mm en reposo.

La comprobación exige cero pares y cero inversiones en la versión actual, con un aumento inferior a 15 mm. No evalúa los cruces entre manos, con la ropa o el equipo, ni la piel de los niveles de detalle reducidos. Quedan fuera el cambio de arma, las demás posturas y los instantes intermedios. La aceptación visual requiere revisar la animación en el juego.

## Reproducción

Desde la raíz, con Node y Blender en el PATH. El informe se obtuvo con Node 24.22.3 y Blender 4.3.2. La comprobación corta usa el 2, 17, 52 y 94,5 % por arma.

```sh
spec=specs/023-manos-anatomicas
blender -b -t 1 --python-exit-code 1 -P "$spec/verificar.py"
```

Para incluir la referencia v0.20.46 en el barrido completo, extraer las fuentes del commit de partida a una carpeta temporal. Sin `--baseline` solo se comprueba el árbol actual. Las huellas SHA-256 corresponden a los datos decodificados y a las paletas de cuaterniones duales en coma flotante de 32 bits.

```sh
spec=specs/023-manos-anatomicas
base=$(mktemp -d)
git archive c34ed88b958317a0ea5b5e9deece34bf3d92c30c src tests/helpers tools/qa version.json | tar -x -C "$base"
blender -b -t 1 --python-exit-code 1 -P "$spec/verificar.py" -- \
  --sweep --baseline "$base" --out artifacts/manos/anatomia.json
```
