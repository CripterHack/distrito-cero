# Nómada · La manga al levantar el brazo

En la primera columna se ve la unión de la manga izquierda con el pecho. En la segunda se ve la parte interna del codo derecho. La tercera muestra las dos mangas cuando la mano de apoyo baja con el cargador. Las tres tomas usan el perfil extremo y el corte urbano del creador.

![Nómada al apuntar visto desde los dos lados y al recargar en la calle](calle.webp)

Al apuntar, el borde inferior de la manga que sostiene el rifle queda más cerca del hombro. El codo del otro brazo se proyecta más allá del bolsillo de la cazadora. Se mantiene una línea clara en el pliegue interior del codo, especialmente en el perfil ligero.

## Cinco instantes de la recarga

![Las dos versiones en las mismas cinco fases de la acción](recarga.webp)

Cada cuadro indica la fracción completada de la recarga. Las cinco muestras usan la misma cámara, una paleta de huesos diferente en cada instante y el reloj de escena fijo a 1,25 s. El cargador acompaña a la mano al 32 %, 52 % y 72 % de la acción. La reproducción reserva 350 ms a cada cuadro para inspeccionar los pliegues.

## Costuras a escala de captura

![Recortes en píxeles nativos de la sisa, el codo y los dos costados de Nómada](detalle.webp)

Las primeras cinco filas usan los perfiles del [banco de personajes](../../tests/benchmarks/characters.json). Las dos filas de recarga muestran el mismo recorte al 52 % de la acción. Cuando la mano izquierda baja con el cargador, la manga del perfil extremo deja ver la esquina del bolsillo lateral. Se aprecia justo encima del pliegue del codo.

En las dos últimas filas, Nómada tiene complexión +100 y el resto de controles del perfil neutro. Se gira la cabeza a −0,80 y +0,80 radianes, con inclinación de 0,14 y alabeo de −0,03 y +0,03, respectivamente. En estas dos tomas de estudio cambia la manga que queda más lejos de la cámara. Se aprecia en el pliegue que asoma tras el borde abierto de la cazadora, a la derecha de la penúltima fila y a la izquierda de la última.

## Comparación en el Mercado

![Residente del Mercado a la izquierda y Nómada a la derecha en un solo fotograma del juego](reparto.webp)

El residente de [Higgsfield y Tripo](../../assets/higgsfield-20261125/manifest.json) y Nómada comparten una toma de calle, en detalle cercano, a la misma distancia de la cámara y a 1,12 m de separación lateral. El jugador gira la cabeza hacia el residente. La captura conserva la diferencia de estatura y proporciones entre los dos personajes. El control adicional los muestra mirando al frente.

Entre las dos versiones, el fotograma frontal coincide por completo. En el giro cambian 6.210 píxeles por encima del umbral de comparación, en la manga de la derecha de la imagen. Las ventanas del residente y del rostro del jugador se conservan píxel a píxel. En el otro brazo de Nómada, una pequeña punta de piel asoma en el borde del puño en las dos versiones. Queda pendiente comprobar el contacto de esa muñeca con la tela.

La [escena de calle](reparto.py) usa la visita al Taller del Mercado y espera a que el residente generado con la semilla 1337 se detenga. Se coloca al jugador en la misma acera. El [instrumento de iluminación](../../tools/qa/capture_cast_lighting.py) comprueba el programa de escena, la luz solar, el valor de día de 0,83, las luces locales y la matriz de sombras enviados a WebGL2. Se verifican la llamada de dibujo de la malla `marketPed0` y las piezas de Nómada en el mismo fotograma.

## Cómo se comprueba

Las [capturas individuales](capturas.py) usan el [estudio WebGL2 de personajes](../../tools/qa/character_stage.js). La fase de la acción se comprueba contra la que comunica el renderer. Se ensayan el apuntado en dos ángulos y la recarga al 52 % con los perfiles extremo (+100), neutro (0) y ligero (−65). Hay cuatro instantes adicionales de la recarga en el extremo y dos giros amplios con cuello medio. En la calle, el jugador se sitúa en X = 4 y Z = 36 m. Los giros de estudio se preparan en el origen. La intensidad de día es 0,5 con tres focos en toda la serie individual. La simulación de la prueba es independiente y se controla que la partida activa y el almacenamiento aislado sigan intactos.

El [registro](mediciones.json) conserva las huellas SHA-256 de los dos HTML, las imágenes y las matrices de los 49 huesos. Los 15 pares individuales coinciden en aspecto, cámara, raíz y paleta. En los 13 pares con equipo coinciden además los puntos de las palmas y la transformación del cargador. En todos los pares individuales se conservan píxel a píxel las ventanas del fondo y del rostro. El seguimiento del movimiento varía entre la calle y el estudio, por lo que se comparan las paletas dentro de cada entorno.

Las coordenadas se miden en píxeles desde la esquina superior izquierda, sin incluir los bordes derecho e inferior. `pixelsOver8` cuenta los píxeles donde algún canal RGB cambia más de ocho niveles sobre 255. Cada recorte de la lámina de detalle tiene 99.008 píxeles.

| Zona | Perfil o giro | Píxeles que superan el umbral |
| --- | --- | ---: |
| Sisa | Extremo | 52.388 |
| Codo | Extremo | 63.128 |
| Recarga | Extremo | 37.157 |
| Recarga | Neutro | 34.142 |
| Codo | Ligero | 50.059 |
| Costado | −0,80 rad | 7.154 |
| Costado | +0,80 rad | 6.574 |

Estas diferencias incluyen cambios de silueta, iluminación y sombra. Para interpretar los cruces entre caras se utiliza la [prueba geométrica](../../specs/021-mangas-en-movimiento/README.md).

## Reproducción

Ejecutar desde la raíz de v0.20.45 con una carpeta de salida nueva bajo `artifacts`. Entorno comprobado con Playwright 1.62.0, Chromium 156.0.8078.79, SwiftShader, NumPy 2.3.5, Pillow 13.0.0 y las fuentes DejaVu Sans. Las vistas individuales usan un búfer de 732 × 624. El reparto usa 1.080 × 624. Los controladores y las bibliotecas de imagen pueden afectar al color y a las huellas de los archivos.

```sh
python3 build.py --check
qa=qa/sleeves-v02045
base=artifacts/estudio-mangas
mkdir -p "$base"
git show a393ba514835e97c3780588bfd4a7f06cb43800e:index.html > "$base/v44.html"
export DC_QA_BROWSER=/usr/bin/chromium
python3 "$qa/capturas.py" "$base/v44.html" "$base/antes"
python3 "$qa/capturas.py" index.html "$base/despues"
python3 "$qa/reparto.py" "$base/v44.html" "$base/cast44"
python3 "$qa/reparto.py" index.html "$base/cast45"
python3 "$qa/galeria.py" "$base/antes" "$base/despues" "$base/cast44" "$base/cast45" "$base/galeria"
```
