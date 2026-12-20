# Apoyo del pulgar derecho y separación del índice

[Datos por presión](pulgar.json) · [Exportador de la mano](pulgar.cjs) · [Medidor de Blender](pulgar.py) · [Incidencia #6](https://github.com/CripterHack/distrito-cero/issues/6)

El pulgar se plegaba sobre sí mismo y atravesaba la caja del fusil. La comprobación anterior de proximidad al núcleo ovalado de la empuñadura daba un resultado aceptable incluso en esa posición. Faltaba contrastar la piel con las estrías laterales, la caja y el guardamonte.

Se ajustaron la oposición y la flexión del pulgar de la mano dominante en [weapon-handling.js](../../src/weapon-handling.js). Al extenderlo, la punta queda junto a la caja del fusil y a la estría superior. La prueba permite comprobar el espacio que queda al cerrar el índice.

## Comparación aislada

Se usa la mano derecha del juego en el nivel de máximo detalle. En ambas series se conserva el recorrido del índice de v0.20.53. La referencia sustituye únicamente los seis ángulos del pulgar por los de [v0.20.52](https://github.com/CripterHack/distrito-cero/blob/903de5d31487c96e47e087b979884c3216193769/src/weapon-handling.js). Así se aísla el efecto de ese cambio.

Con el fusil listo y el personaje quieto se fija el reloj a 1,25 s y se evalúa el peso de presión de 0 a 1 en intervalos de 0,1. Son **once posturas por perfil de pulgar**. En el espacio local del equipo se contrasta la misma mano con las cajas de fusil, Gauss y pistola por separado. El guardamonte, las seis estrías y el núcleo ovalado se extraen del fusil. Este ensayo sólo utiliza esas piezas.

Las siguientes cifras se repiten en cada postura. Un valor negativo en el mínimo firmado indica que al menos un vértice entra en el volumen.

| Superficie | Vértices interiores antes → ahora | Pares de triángulos con cruce antes → ahora | Mínimo firmado antes → ahora, mm |
|---|---:|---:|---:|
| Caja del fusil | 114 → 0 | 96 → 0 | −12,3201 → +0,0480 |
| Caja de Gauss | 139 → 0 | 81 → 0 | −21,6993 → +0,0480 |
| Caja de la pistola | 0 → 0 | 0 → 0 | +10,7737 → +23,0591 |
| Estrías de la empuñadura | 29 → 0 | 77 → 0 | −2,8243 → +0,6210 |
| Guardamonte | 0 → 0 | 0 → 0 | +4,4568 → +2,0843 |

La menor distancia entre los vértices del pulgar y los triángulos del **núcleo ovalado** aumenta de 1,3741 a 6,3266 mm. Si sólo se considera la falange distal, pasa de 1,3741 a 11,4679 mm. Esta falange queda a **0,0480 mm de la caja del fusil y a 0,6210 mm de la estría**. El punto de apoyo visible se desplaza hacia esas superficies. En el núcleo ovalado no se detectaron cruces de triángulos con ninguno de los dos perfiles.

## Deformación y alcance

- Se decodifican la piel y las uñas con los pesos de la malla del juego. La distancia firmada a las cajas se calcula en 592 vértices cuyo hueso de mayor peso pertenece al pulgar. De éstos, 292 corresponden a la falange distal. Para contar cruces con el equipo se usan las 1.182 caras con al menos dos vértices de ese conjunto de 592.
- La comprobación de deformación incluye la membrana entre el pulgar y la palma. Se examinan las 1.902 caras con algún peso del pulgar, incluso cuando predomina otro hueso. Respecto a la postura de referencia de la malla, el área mínima de un triángulo pasa del 32,75 al 33,89 % y el máximo observado del 193,57 al 153,79 %. El mayor aumento de longitud de una arista baja de 5,2566 a 3,2628 mm.
- Blender compara esas caras con las 8.596 de la mano derecha y excluye pares que comparten un vértice. Hubo cero pares de autocruce que involucrasen al pulgar en las dos series.
- **El margen de 0,048 mm es muy estrecho.** Las medidas de proximidad parten de vértices. No demuestran presión física ni garantizan la separación entre muestras, con otras combinaciones de postura o con el redondeo del sombreador. La comprobación de la caja de la pistola tampoco supone contacto del pulgar con esa caja. Siguen pendientes la revisión visual con una GPU física y la evaluación del apoyo en todas las familias.

## Reproducción

Desde la raíz de v0.20.53, con Node y Blender 4.3.2. El directorio temporal contiene las posiciones de cada muestra.

```sh
d=specs/029-indice-derecho
out=$(mktemp -d)
node "$d/pulgar.cjs" "$out/mano.json"
blender -b -t 1 --factory-startup --python-exit-code 1 -P "$d/pulgar.py" -- "$out/mano.json" "$out/pulgar.json"
cmp "$d/pulgar.json" "$out/pulgar.json"
```
