# Comparación de equipo entre v0.20.48 y v0.20.49

[Especificación](README.md) · [Plan](plan.md) · [Tareas](tasks.md)

Las pruebas parten de la [revisión anterior](https://github.com/CripterHack/distrito-cero/commit/6f08a7992ddab95cea35c5e1b356e3d02c60b732). La compilación examinada de v0.20.49 contiene 13.906.470 bytes. Su SHA-256 es `c8394d3739dd7d80b5b1bc5b0984b825b4c7f6f9ef7e40b7fea7c3fd67247bfb`.

| Escenario y medida | Antes | Ahora | Evidencia |
|---|---:|---:|---|
| Al cancelar la recarga de pistola para elegir el fusil, separación de la palma respecto al ancla en el paso 17 | 93,53 mm | <0,01 mm | [192 recorridos](cargador.md) · [Secuencia WebGL](../../qa/return-v02049/README.md) |
| Bajada de prismáticos en cuclillas, ángulo del antebrazo y la mano izquierda con peso de apuntado 0,904 | 148,4° | 64,8° | [Cotas de muñeca y ocular](prismaticos.md) · [Perfiles de Nómada y Aurora](../../qa/optics-v02049/README.md) |
| Disparo de pistola en guardia baja, distancia tridimensional entre el destello y el inicio de la traza | 151,92 mm | <0,01 mm | [Calle y dos posiciones de muro](../../qa/flash-v02049/README.md) |

## Qué se conserva

La selección y la cancelación son inmediatas para la simulación. Al cambiar el arma visible, el cargador antiguo ya volvió a su asiento. Las pruebas incluyen regreso durante la inserción y verifican la munición. El barrido mide el agarre durante la parte en que el cargador está fuera. Su duración cambia entre versiones.

La posición de salida de la simulación sigue calculándose con `shotOrigin`. Solo se identifican temporalmente las trazas de pistola mediante el número de disparo y una marca de obstrucción. El renderer asocia la posición al efecto concreto y sigue la boca mientras dura el destello. Al disiparse la luz, la traza permanece fija aunque el jugador gire o cambie de arma. En la calle, la separación original se componía de 146 mm en el eje de avance y 42 mm de altura. Al aplicar la elevación del suelo una sola vez por efecto, la traza también coincide en vertical. Si el impacto queda detrás de la boca visible o un muro bloquea su recorrido, se omiten la línea y la luz. Se conservan el gasto de munición y la marca del impacto.

Al corregir la muñeca, una primera versión del gesto dejó las puntas de los dedos delante del objetivo. Con el instrumento horizontal levantado, el punto adelantado más cercano al eje quedó a 20,80 mm del centro de un disco de 43 mm de radio. La versión final ajusta la flexión por dedo y por orientación. La [prueba de regresión](../../tests/optics-wrist-motion.test.cjs) deforma la piel y las uñas y comprueba ambos discos en 36 posturas. La [medición complementaria](prismaticos-adicional.md) separa la proyección axial de la penetración en el cuerpo del tubo. La perspectiva de una cámara lateral puede producir solapamientos aparentes.

## Regresión

```sh
python3 build.py --check
node --test tests/pistol-magazine-return.test.cjs tests/optics-wrist-motion.test.cjs tests/pistol-flash.test.cjs tests/pistol-reload-clearance.test.cjs
node --test tests/terminal-story-continuity.test.cjs
python3 tools/export_contact.py
python3 tests/contact_exports.test.py
```

## Límites

El [ensayo de continuidad de Vértice](../004-vertical-slice/continuidad.md) utiliza capítulos existentes y no acredita el nuevo encargo. Las comparaciones visuales son escenas preparadas en WebGL 2. Falta medir el rendimiento en hardware de referencia. Quedan fuera la aprobación artística, el contacto por falange, la coincidencia de ambos oculares con los ojos y los cambios a equipos sin transición compatible. El arma sigue usando la geometría del prototipo. Los paneles a 35 y 58 cm comprueban el bloqueo de los efectos. El brazo y la pistola todavía no se repliegan ante ellos.
