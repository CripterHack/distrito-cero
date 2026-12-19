# Acople de los puños a la muñeca

[Especificación](README.md) · [Resultados por postura](punos.json) · [Ensayo en el motor](../../tests/check_player_jacket_poses.py) · [Caras de la mano](anatomia.md)

La costura del puño de v0.20.46 cambiaba de altura hasta 32,8 mm en una vuelta de la muñeca izquierda. Al girar la mano, los triángulos casi planos de ese borde formaban una punta. En v0.20.47 se reutilizan los tres bucles del extremo de cada manga. El interior acompaña a la mano, el doblez queda sobre la articulación y el peso de la mano disminuye hasta desaparecer 54 mm por encima de ella. Los cambios de forma alcanzan 141 posiciones de la cazadora. Otras 35 cambian de pesos. Las 322 uniones con la camiseta conservan su posición.

## Cazadora urbana en reposo

La [regresión de las mangas](../../tests/jacket-fit.test.cjs) selecciona las 259 caras con al menos una esquina a una altura de 910 mm o menos en la prenda de origen. Mide el ángulo entre las normales geométricas de los dos triángulos de cada arista compartida. Se comprueban también la orientación de las caras, las normales de sombreado, las UV y la continuidad de los pesos en las costuras.

| Medición | Prenda de origen | Puño ajustado |
|---|---:|---:|
| Área mínima de triángulo | 0,012 mm² | 14,019 mm² |
| Mayor ángulo entre caras en 357 aristas | 127,4° | 60,3° |

## Contacto con la cazadora urbana en movimiento

El navegador lee los búferes de alta resolución de la cazadora, la piel y las uñas. La referencia de CPU aplica los cuaterniones duales del esqueleto y el ajuste de manga del motor. En cada lado, Blender contrasta los 8.596 triángulos de la mano con las caras de la manga que llegan hasta Y = 958 mm o menos en reposo. La vuelta interior se identifica por sus vértices con peso completo de mano. Debe tocar la muñeca en todas las muestras. El doblez y el paño exterior deben quedar libres.

| Lado | Caras exteriores | Caras interiores | Pares de caras en cruce exterior | Pares en contacto interior por muestra |
|---|---:|---:|---:|---:|
| Izquierdo | 126 | 40 | 0 | 115 a 130 |
| Derecho | 202 | 48 | 0 | 118 a 138 |

Las 413 muestras incluyen las 321 de la [serie de cuello y mangas](../022-cuello-y-punos/evidence.md), 40 fases de recarga del fusil en el perfil extremo, 40 con Nómada en cuclillas, nueve combinaciones de volante y complexión y tres del modelo en reposo. Hay posturas repetidas. El ensayo conserva la comprobación de autocruces de los 5.164 triángulos de la cazadora. La selección de caras exteriores incluye ahora el doblez del borde, por lo que los conteos difieren en alcance de la prueba de piel de v0.20.46.

El control cubre el contacto de cada mano con su propio puño urbano en los instantes elegidos. Quedan fuera la otra mano, los objetos y el equipo. El número de pares en cruce depende de la triangulación y no mide una profundidad.

## Corte entallado

En Aurora se veía piel por encima del borde de la manga izquierda al cambiar el cargador del fusil y en la derecha al sujetarlo. En la compilación intermedia, las primeras filas de la manga seguían casi por completo el giro de la palma. Al doblar la muñeca, el antebrazo atravesaba la tela.

La manga y el ribete están en mallas distintas. El ribete comparte material con el pantalón. Al corregir solo la manga, el ribete aún giraba con la palma y la tela se asomaba por el borde con forma de dientes. Se aplica la misma curva a las dos capas. Se seleccionan las esquinas por debajo de 960 mm en reposo cuyos dos huesos son mano y antebrazo del mismo lado. Así quedan dentro 2.027 esquinas de `jacket` y 1.416 de `pants`, y fuera las caderas. El peso de la mano se calcula como `1 − smoothstep(830, 970, y)`, con Y en milímetros. El resto del peso recae en el antebrazo. Se conservan las posiciones y normales de reposo y las UV.

La [regresión de Aurora](../../tests/fitted-wrist.test.cjs) reproduce en Node tres posturas del fusil y contrasta la piel con la manga. Conserva las caras de piel que alcanzan Y = 830 mm y las caras de manga que llegan a Y = 960 mm. Excluye la vuelta interna por debajo de 884 mm. Cuenta los pares de triángulos en los que una arista atraviesa la otra superficie. También comprueba el reparto de pesos en el ribete.

| Postura | Mano | Pares de piel y manga antes del ajuste | Pares después |
|---|---|---:|---:|
| Recarga al 32 % | Izquierda | 28 | 0 |
| Recarga al 52 % | Derecha | 31 | 0 |
| Apuntado | Derecha | 31 | 0 |

### Comprobación adicional en Blender

Se ensayaron por separado las dos capas con 82 posturas del perfil de fábrica de Aurora. Se usaron las 40 fases de [recarga](anatomia.md) y el apuntado completo de cada arma, fusil y pistola. La referencia de CPU aplica los cuaterniones duales a las posiciones de cada capa tras ajustar la complexión. Se compara la mano completa con las 316 caras exteriores de la manga izquierda y las 297 de la derecha. En cada ribete se comprueban las 192 caras de la pared entre Y = 879 y 918 mm. Las dos tapas transversales de 22 caras por extremo tocan el antebrazo en reposo y se excluyen del recuento exterior.

En esas 82 posturas, Blender no detectó cruces de la mano con las superficies exteriores, autocruces en cada capa ni cruces entre ambas paredes. Por ejemplo, al 32 % de la recarga del fusil en la izquierda, la versión que ajustaba solo la manga daba 49 pares de caras en cruce entre las dos paredes. Al actualizar también el ribete, el recuento bajó a cero. En la derecha al apuntar y al 52 % pasó de 36 a cero en ambas posturas.

En un ensayo auxiliar de 448 muestras que incluye las 82 de Aurora, se aplicaron además paletas de otras complexiones, giros, recargas, volante y reposo al mismo corte. Se mantuvieron a cero los autocruces y los cruces de piel con la superficie exterior. **Queda pendiente la unión de las dos capas al apuntar o recargar con complexión alta.** Hubo contacto entre las paredes exteriores en 42 muestras a la izquierda con complexión de 99 a 100 y en 58 a la derecha de 70 a 100. Las intersecciones se concentraron en el último tramo del ribete, a menos de 0,40 mm del borde superior izquierdo y 1,11 mm del derecho medidos sobre Y en reposo. Estas distancias localizan la costura y no indican profundidad de penetración.

Estas comprobaciones auxiliares de entallado son independientes de las 413 muestras urbanas registradas en `punos.json`.

## Reproducción

La serie urbana se capturó en la compilación `dd1663c913a7e70c0a33aaec20d5474adb0d5b1a2f8c9d9675dd838cdd67b49c`, antes de cambiar los pesos de la manga del corte entallado. El ajuste posterior de `src/garment-fit.js` no se aplica a la cazadora urbana. La segunda compilación, `f89f56156bbc4e2d2d715ac3ea3f0d3415b95e5c8ea6dd53c05d533d20ffaf7c`, ajustaba solo la manga entallada. La compilación con ambas capas ajustadas es `804fb452b5db40f2c168d838d5308cba7c4d033fdffce4d2517bbfa11771b150`. Para cotejar la prenda urbana con esa compilación, repetir el ensayo y comparar los conteos y las huellas de las paletas de cada serie.

Desde la raíz, con Node, Python, Playwright, Chromium y Blender.

```sh
node --test tests/jacket-fit.test.cjs tests/fitted-wrist.test.cjs
python3 build.py --check
mkdir -p artifacts/manos
python3 tests/check_player_jacket_poses.py --extra --builds --mixed --nomada --hands --out artifacts/manos/punos.json
```
