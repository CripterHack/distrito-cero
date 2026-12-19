# Pistola en guardia baja · Inicio del destello y de la traza

[Contacto y animación](../../specs/003-weapon-contact/spec.md) · [Regresión en Node](../../tests/pistol-flash.test.cjs) · [Mediciones en WebGL](mediciones.json)

![Comparación de perfil al disparar en la calle y junto a dos paneles de prueba](comparacion.webp)

## Qué se observa

La primera fila muestra la pistola en la calle. En v0.20.48 la línea empieza 146 mm detrás y 42 mm por encima del centro del destello. La separación total es de 151,9 mm. La diferencia vertical aparece porque [el motor aplica la altura de apoyo](../../src/renderer.js) al arma y al destello y dibuja la traza después, fuera de ese sistema de coordenadas. En v0.20.49 ambos efectos parten del mismo punto. Se mantienen las coordenadas de la traza de simulación.

Las dos filas siguientes muestran cómo el destello aparecía al otro lado de un obstáculo cercano. En v0.20.49 se conserva la marca del impacto y se omiten tanto la línea como el destello.

La prueba sitúa a Nómada de pie en la [escena de personajes](../../tools/qa/character_stage.js) con apuntado cero, pistola lista, luz neutra y reloj a 1,25 s. Se llama a `fireWeapon` una vez por caso, antes de dibujar. Las dos últimas filas añaden un panel de prueba visible, incluido en la consulta de edificios del mundo. Su cara frontal queda a 58 o 35 cm de la raíz del personaje, a cada lado del origen de simulación de la pistola.

El [capturador](capturar.py) registra la boca del montaje visible y la posición de la esfera después de aplicar el apoyo en la calle. También coteja el centro de cada segmento de traza con el centro real de su instancia. El [comparador](comparar.py) exige la misma postura de 49 huesos, cámara, escena, munición, origen de simulación, extremo e impacto entre versiones. Verifica que el dibujo deja intactos el equipo, las marcas y los efectos de la simulación. La esfera del destello se identifica por sus parámetros de emisión y color. Si cambian, revisar también ese filtro.

Las capturas corresponden al primer instante de tres disparos preparados. No prueban todas las distancias al muro ni el rendimiento de una GPU física. Las pruebas de obstrucción interponen deliberadamente el panel en la postura de disparo. La malla sigue atravesando el panel y en el caso de 35 cm también lo hace la mano. Aquí se comprueban los efectos. Sigue pendiente el repliegue del arma y del brazo frente a obstáculos.

## Reproducción

Desde la raíz de la revisión v0.20.49, con Python 3, Playwright, Chromium, Pillow y Open Sans en `/usr/share/fonts/truetype/open-sans`. Se usa WebGL 2 con SwiftShader y sin red. Los píxeles pueden variar con la versión del navegador y el controlador.

```sh
set -eu
python3 build.py --check
destino="$(mktemp -d)"
qa=qa/flash-v02049
git show 6f08a7992ddab95cea35c5e1b356e3d02c60b732:index.html > "$destino/v48.html"
export DC_QA_BROWSER=/usr/bin/chromium
python3 "$qa/capturar.py" "$destino/v48.html" "$destino/antes"
python3 "$qa/capturar.py" index.html "$destino/despues"
python3 "$qa/comparar.py" "$destino/antes" "$destino/despues" "$destino/galeria"
```
