# Agarre de los prismáticos al andar y detenerse

[Contacto de equipo · #6](https://github.com/CripterHack/distrito-cero/issues/6) · [Medidor](marcha.cjs) · [Resultados por recorrido](marcha.json) · [Regresión](../../tests/optics-locomotion.test.cjs)

En v0.20.50, durante el segundo paso al subir los prismáticos con la mirada baja, el codo derecho se desplazaba 53,17 mm con respecto a la raíz del personaje. Al soltar el apuntado a nivel, la dirección de la mano cambiaba 16,29° en el primer paso. Ambos máximos se registraron de pie durante la marcha. Para detectar el problema hace falta medir también el trayecto entre las dos poses.

## Recorrido reproducible

La simulación parte de (4, 0, 36) m a los 1,25 s, con semilla 1337 y el instrumento listo en posición baja. Se aparta el tráfico y se excluyen las interacciones con peatones y objetos dinámicos. Se aplican 180 entradas a `Simulation.step` a 60 Hz en cada recorrido.

| Pasos | Acción |
|---|---|
| 1–30 | Se avanza. El giro empieza después del paso 15. |
| 31–105 | Se mantiene pulsado el apuntado mientras el personaje sigue avanzando. |
| 106–125 | Se suelta el apuntado y se completa un giro de 60°. |
| 126–180 | Se deja de avanzar y se espera a que termine la frenada. |

Se usa una sola instancia de `MotionTracker` por marcha para conservar el apoyo de los pies. En cada paso el montaje recibe el movimiento del jugador. Se vuelve a consultar el mismo seguimiento al evaluar la postura con los objetivos de las manos, como en el [renderer de equipo](../../src/equipment-renderer.js) y el [renderer del reparto](../../src/cast-renderer.js). Los trayectos miden 5,27 m de pie y 2,37 m en cuclillas. Se varía la longitud del cuello en las seis combinaciones registradas en el JSON.

## Qué cambia

| Medición en los seis recorridos | v0.20.50 | v0.20.51 |
|---|---:|---:|
| Desplazamiento máximo del codo en un paso (mm) | 53,17 | 42,38 |
| Rotación máxima de la mano en un paso (°) | 16,29 | 6,14 |
| Cambio máximo de la dirección de la mano en un paso (°) | 16,29 | 6,14 |
| Flexión máxima de muñeca (°) | 72,24 | 74,07 |
| Separación máxima de la palma y su ancla (mm) | 0,00012 | 0,00012 |
| Error máximo en el largo del brazo o antebrazo (mm) | 0,00015 | 0,00014 |
| Mayor distancia del centro de la pupila al eje óptico en el paso 105 (mm) | 159,17 | 0,96 |
| Distancia axial de la pupila al ocular en el paso 105 (mm) | −114,13 a 55,40 | 34,37 a 45,97 |
| Distancia de las yemas a los tubos (mm) | 0,735 a 0,976 | 0,734 a 0,980 |

En v0.20.51, el mayor movimiento del codo ocurre en el paso 31, en cuclillas y con la vista elevada. El mayor giro de mano se desplaza al paso 107, de pie y con vista horizontal. La flexión máxima de muñeca aumenta 1,84° y se concentra en el paso 91, de pie y con la mirada baja. En los tres casos el máximo se da en el lado derecho.

En ambas revisiones, las 10.800 observaciones de yemas por versión quedaron dentro del intervalo exigido. Las 2.160 observaciones de mano completa por versión tampoco mostraron puntos dentro de los volúmenes de referencia. Las medidas de palma y segmentos incluyen el redondeo de las matrices del esqueleto.

El desplazamiento del codo se calcula respecto a la raíz del cuerpo. El giro de mano compara las matrices de orientación completas, incluida la torsión. El cambio de dirección compara el eje muñeca–centro de la mano. La flexión es el ángulo entre ese eje y el del antebrazo. La [medición ocular](../../tests/helpers/optics-motion.cjs) usa las pupilas ajustadas y los centros de los oculares del objeto de cada revisión. Sólo se compara su alineación al final de la subida, con peso de apuntado superior a 0,99. Una profundidad axial negativa sitúa el plano del ocular detrás de la pupila en la dirección del instrumento. Por sí sola no demuestra que la cara y el ocular se crucen, especialmente con un desfase lateral alto.

La [prueba de regresión](../../tests/optics-locomotion.test.cjs) controla ambas manos y brazos y la posición de cada ocular. Por paso, exige menos de 45 mm de desplazamiento de codo, menos de 10° de giro de mano y menos de 80° de flexión de muñeca. Al terminar de alzar el instrumento, el desfase de cada pupila debe ser inferior a 5 mm con una profundidad entre 10 y 60 mm.

La prueba rápida revisa la piel y las uñas en siete instantes por recorrido. La medición del informe incluye los 180 pasos de cada uno. Para cada falange distal se conserva la distancia mínima de piel o uña deformada mediante cuaterniones duales al [tubo de referencia](../../tests/helpers/optics-contact.cjs). Un valor negativo indica penetración y uno igual o superior a 2 mm queda fuera del margen de apoyo.

Son posturas calculadas con el reloj de simulación. Incluyen el apuntado completo aunque la vista óptica pueda ocultar al personaje. No se miden cruces de triángulos de prendas ni la frecuencia de dibujo, y quedan fuera otras velocidades de cámara y cambios imprevistos de dirección.

## Reproducción

Desde la raíz de v0.20.51, con Node y el historial de Git disponible, ejecutar el mismo medidor sobre las dos revisiones.

```sh
set -eu
salida=$(mktemp -d)
medidor="$PWD/specs/027-movimiento-prismaticos/marcha.cjs"
git archive 81dbc2343d072bb715d81a94c8851a30e48fff27 src tests tools version.json | tar -xf - -C "$salida"
(cd "$salida" && node "$medidor") > "$salida/antes.json"
node "$medidor" > "$salida/despues.json"
node - "$salida" <<'JS'
const fs=require('node:fs'),assert=require('node:assert/strict');
const report=JSON.parse(fs.readFileSync('specs/027-movimiento-prismaticos/marcha.json'));
for(const key of ['antes','despues']){
 const row=JSON.parse(fs.readFileSync(process.argv[2]+'/'+key+'.json'));
 assert.deepEqual(row,report[key]);
}
JS
node --test tests/optics-locomotion.test.cjs
```
