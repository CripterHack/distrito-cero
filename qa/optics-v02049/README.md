# Al bajar los prismáticos

[CONTACT-06](../../specs/003-weapon-contact/spec.md) · [Prueba de muñecas](../../tests/optics-wrist-motion.test.cjs) · [Mediciones en WebGL](mediciones.json) · [Movimiento y límites](../../specs/025-continuidad-equipo/prismaticos.md)

La columna izquierda muestra v0.20.48 y la derecha v0.20.49. En las vistas de perfil, Nómada lleva la chamarra urbana con complexión −25 y Aurora la entallada con complexión −10. Ambas versiones mantienen el mismo personaje, reloj, cámara y luz. El porcentaje indica el peso de apuntado. Disminuye al bajar el instrumento.

## Primeros instantes de pie

![Perfil del rostro, el antebrazo y los prismáticos al soltar el apuntado](perfil.webp)

El puño de la chamarra tapaba parte del dorso de la mano izquierda y el ocular se superponía a la mejilla. Con el nuevo gesto se ve la mano sobre el tubo y el codo queda más bajo. La flexión estimada de la muñeca izquierda pasa de 128,6° a 65,3°. Las yemas aún sobresalen por delante del aro del objetivo. El encuadre da prioridad a la mano y recorta parte del codo.

## Movimiento

![Nómada al bajar los prismáticos hasta la altura del pecho](movimiento.webp)

Seis poses preparadas con pesos de 1, 0,904, 0,75, 0,5, 0,25 y 0. Se mantiene cada fotograma durante 450 ms para revisar cómo se orienta la muñeca y dónde cae el codo. La reproducción vuelve al inicio tras la última pose. La cadencia del juego se comprueba por separado con el controlador a 60 Hz.

## En cuclillas

![Postura de descenso a nivel, de perfil con un leve giro hacia la cámara](cuclillas.webp)

![Postura de descenso con la mirada inclinada hacia el suelo](abajo.webp)

![Reposo con los prismáticos a la altura del pecho](bajo.webp)

La primera y la segunda lámina usan el mismo encuadre y peso de apuntado 0,75. La elevación pasa de 0 a −0,75 radianes. Al mirar hacia abajo, la manga ocultaba casi toda la cara. Ahora se ve la mano y el ángulo de la muñeca izquierda baja de 159,6° a 35,9°. En ese encuadre el ocular todavía se proyecta sobre la ceja. La imagen por sí sola no mide el contacto con la cara. La última lámina muestra el agarre de transporte, con los codos más bajos.

## Medición y alcance

Se usa la [escena de referencia](../../tools/qa/character_stage.js) en la calle, con semilla 1337, luz neutra y reloj fijo de 1,25 s. La cámara externa permite inspeccionar al jugador con el zoom ya desactivado y el instrumento aún en descenso. El [capturador](tomas.py) fija `ready=1` y `aiming=false`, comprueba el peso y la inclinación y guarda las matrices del mismo fotograma de WebGL 2. Verifica que la partida activa y el almacenamiento siguen intactos.

El [comparador](comparar.py) aplica las matrices de los 49 huesos al esqueleto de reposo. Mide el ángulo entre los vectores codo–muñeca y muñeca–centro de la palma para los dos brazos. El centro se define en el hueso de la mano en (±0,2637, 0,827, 0,006) metros. Con el brazo alineado el ángulo es cero. Se aproxima el cambio de dirección del gesto, sin estimar por separado la torsión axial. La lámina redondea a grados enteros la medida de la izquierda. La distancia al punto de agarre utiliza en cambio el ancla palmar de juego.

Las 28 capturas se cotejan con las [poses de la prueba de Node](../../specs/025-continuidad-equipo/prismaticos.json) mediante la huella SHA-256 de las 49 matrices. Se revisan los dos perfiles, el nivel de detalle cercano, las prendas, el pigmento, la posición de la raíz y la cámara de cada par. También se comprueba que la cabeza, el cuello y las piernas conservan sus matrices, que la pose del segundo paso coincide con la del perfil de Nómada y que una zona fija de fondo no cambia. Las vistas estáticas conservan la escala original. El bucle se reduce al 75 %. Los WebP se comprimen con pérdida.

## Qué se ve sobre la lente

La [prueba de proyección](proyeccion.cjs) compara dos vistas de las seis poses del bucle. Con las matrices de cada captura se deforman 4.426 puntos de piel y uñas por mano. Se consideran los que rebasan el plano frontal del objetivo de su lado. Se cuentan los que se proyectan dentro del disco de 43 mm de radio, primero en paralelo al eje del tubo (`axial`) y después desde la posición de la cámara de tres cuartos (`camera`). El [informe](mediciones.json) guarda ambos recuentos en `lensProjection`.

La vista axial queda despejada en ambas versiones, en consonancia con las [medidas de los objetivos](../../specs/025-continuidad-equipo/prismaticos-adicional.md). Desde la cámara oblicua, la izquierda pasa de cero puntos en las seis poses a 228 con peso 0,904, cinco con peso 0,5 y 733 al terminar el descenso en v0.20.49. La derecha mantiene cero en toda la serie. El recuento depende de la densidad de la malla y no estima el porcentaje de imagen oculto.

En el último fotograma los dedos quedan bastante rectos y se superponen al objetivo izquierdo. Quedan pendientes el ajuste del agarre alrededor de los tubos, la [alineación lateral de los oculares](../../specs/025-continuidad-equipo/prismaticos.md) y las medidas de rendimiento en hardware físico.

## Reproducir desde la raíz del repositorio

Se necesitan Node.js, Python 3, Playwright, Chromium, NumPy, Pillow y las fuentes DejaVu Sans. Usar una carpeta de salida nueva. La variación del navegador o del controlador puede cambiar los píxeles.

```sh
set -eu
python3 build.py --check
node --test tests/optics-wrist-motion.test.cjs
qa=qa/optics-v02049
base=artifacts/prismaticos-v02049
mkdir -p "$base"
git show 6f08a7992ddab95cea35c5e1b356e3d02c60b732:index.html > "$base/v48.html"
export DC_QA_BROWSER=/usr/bin/chromium
python3 -B "$qa/tomas.py" "$base/v48.html" "$base/antes"
python3 -B "$qa/tomas.py" index.html "$base/despues"
python3 -B "$qa/comparar.py" "$base/antes" "$base/despues" "$base/galeria"
```
