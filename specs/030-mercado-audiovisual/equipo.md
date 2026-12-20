# Silueta y apoyo de las piezas del equipo

La silueta del revólver Nexo de v0.20.53 mostraba tres franjas de fondo entre el cuerpo y las piezas superiores y delanteras. En la pistola Vector había además placas colocadas a la anchura del fusil. Los [modelos de juego](../../src/equipment-geometry.js) ahora usan una cubierta continua con sección biselada. Vector tiene un perfil compacto. Nexo tiene un puente más alto alrededor del tambor. Las otras cuatro cubiertas enlazan con el guardamanos o la óptica. El acabado de metal cepillado se calcula en el espacio local de la malla y se desplaza con el cargador.

Se conservan los anclajes, los puntos superiores de las miras, la empuñadura ovalada, el tambor y los cargadores móviles. La geometría y el acero cepillado pertenecen a la presentación. No se alteran el control, los impactos ni la cadencia. El [GLB de autoría](../../assets/dc019-equipment.glb) conserva los materiales base. El relieve óptico del acabado se ve en el juego.

En el selector y la ficha de detalle se proyectan los contornos de la carcasa. La escala ahora considera el alto y el largo. La base de la empuñadura de Vector antes llegaba a 78,7 en una vista de 64 unidades de alto. Las doce siluetas generadas quedan centradas y mantienen al menos cuatro unidades de margen vertical. Se conserva el dibujo específico de los binoculares y de las manos libres.

## Geometría

Las [regresiones](../../tests/equipment-shells.test.cjs) atraviesan los triángulos dibujados con sondas locales. Cada entrada y salida orientada actualiza el número de sólidos que cubren el rayo. El ensayo suma el espacio sin cubrir en el tramo observado. La sonda central entre las piezas de los dos modelos cortos pasa de 15 mm sin cubrir a cero. La sonda bajo cada una de sus dos miras pasa de 13,5 mm a cero. Bajo la mira delantera del subfusil, el fusil y la escopeta pasa de 12,5 mm a cero. Al inspeccionar la primera revisión de Faro se detectaron 11 y 6 mm libres bajo las bases de los aros. Una sonda vertical en cada base reproduce esas separaciones y confirma que ambas cierran tras prolongar los apoyos. El muestreo verifica esas secciones. El equipo se sigue componiendo de varios sólidos.

| Objeto | Triángulos en v0.20.53 | Triángulos en v0.20.54 | Caras nuevas o reubicadas del cuerpo |
|---|---:|---:|---:|
| Vector | 624 | 908 | 308 |
| Nexo | 676 | 1.048 | 396 |
| Kestrel | 756 | 1.036 | 376 |
| Horizonte | 756 | 1.596 | 936 |
| Umbral | 724 | 1.236 | 512 |
| Faro | 1.000 | 2.120 | 1.216 |

El kit completo conserva 13 objetos y 78 mallas. Pasa de 10.400 a 13.808 triángulos. Los otros siete objetos quedan idénticos. Cada modelo sigue por debajo del presupuesto de 4.000 triángulos. La comprobación de Khronos glTF Validator 2.0.0-dev.3.10 registró cero errores, cero advertencias y 78 avisos informativos. La [prueba de huellas](../../tests/longarm-families.test.cjs) incorpora también Kestrel, Faro y Umbral, además de actualizar las tres huellas modificadas que ya se controlaban.

## Contactos y reproducción

El [ensayo en Blender](equipo.py) toma las posiciones locales de los triángulos del cuerpo del objeto y separa las caras diferentes entre ambas exportaciones. Las localiza en las poses de juego mediante el exportador de la [unidad 029](../029-indice-derecho/superficies.cjs). Compara esas caras con piel y uñas de ambas manos, cara y zonas de ropa de la [unidad 028](../028-recarga-cargadores/superficies.md) en máximo detalle. Las 804 muestras corresponden a dos perfiles (Nómada y Aurora), seis objetos y 67 posturas por combinación. Son 56 fases de recarga repartidas en tres condiciones de inclinación, altura y apuntado, y 11 pesos de pulsación. En el [resultado de Blender 4.3.2](equipo.json) se contabilizan 3.744 caras nuevas o reubicadas y cero cruces con las superficies inspeccionadas. El resumen reúne 670 muestras de los cinco objetos que mantuvieron sus huellas y las 134 repetidas con los apoyos definitivos de Faro. El comando siguiente reproduce las seis series en una sola ejecución. Quedan sin evaluar los volúmenes completamente contenidos y los movimientos entre muestras. Quedan fuera los [contactos previos de las piezas conservadas](../029-indice-derecho/evidence.md).

Desde la raíz con Node.js, Python 3, Git y Blender 4.3.2.

```sh
set -eu
tmp=$(mktemp -d)
git show f79f745e87260b9a13535c8b29515faa274fd0af:assets/dc019-equipment.glb > "$tmp/base.glb"
python3 tools/export_contact.py
python3 tests/contact_exports.test.py
node --test tests/equipment-shells.test.cjs tests/equipment.test.cjs tests/longarm-families.test.cjs tests/longarm-contact.test.cjs tests/sidearm-sight.test.cjs tests/primary-index.test.cjs tests/pistol-flash.test.cjs
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
blender -b --factory-startup -t 1 --python-exit-code 1 -P specs/030-mercado-audiovisual/equipo.py -- "$tmp/base.glb" "$tmp/equipo.json"
diff -u specs/030-mercado-audiovisual/equipo.json "$tmp/equipo.json"
```
