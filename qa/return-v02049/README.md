# Devolver el cargador antes de cambiar al fusil

[Especificación 025](../../specs/025-continuidad-equipo/README.md) · [Barrido de cancelaciones](../../specs/025-continuidad-equipo/cargador.md) · [Mediciones del juego](mediciones.json)

![Nómada al pasar de la pistola al fusil, 17 pasos después de cancelar](contacto.webp)

La izquierda muestra v0.20.48 y la derecha v0.20.49. En el cuadro 17 de la referencia, antes quedaban unos 57 mm para asentar el cargador. Los dedos ya estaban abiertos y la palma se alejaba de la pieza. En la nueva trayectoria, la izquierda guía el cargador y conserva el agarre hasta que se asienta.

![Seis etapas del retorno del cargador en la misma cámara](retorno.webp)

## Procedimiento

Nómada de pie, corte urbano, peso de apuntado 0,2 e inclinación neutra. Se prepara una recarga de pistola al 52 % y se solicita el fusil en la escena de [SPEC-002](../../tools/qa/character_stage.js). La selección lógica pasa al fusil. El renderer sigue mostrando la pistola durante el primer tramo. Para cada imagen se repite el punto de partida y se ejecutan 0, 7, 12, 17, 20 o 24 pasos de equipo a 60 Hz con el reloj activo. La secuencia ralentizada mantiene los fotogramas a la vista para facilitar la inspección.

La distancia indicada en la lámina se calcula entre el punto de contacto de palma del montaje visible y el ancla del cargador. El desplazamiento de la pieza es la magnitud del vector de traslación respecto de su asiento. El [ensayo de Node](../../tests/pistol-magazine-return.test.cjs) mide aparte la palma resuelta por el esqueleto. Estas magnitudes no delimitan el espacio entre cada falange y la superficie del objeto.

## Reproducción

Desde la raíz de v0.20.49 con Python 3.11 o posterior, Playwright, Chromium, Pillow y DejaVu Sans. La carpeta de salida debe estar vacía. Las imágenes de referencia utilizan WebGL 2 con SwiftShader. Los píxeles pueden variar con otros controladores.

```sh
set -eu
export DC_QA_BROWSER=/usr/bin/chromium
destino="$(mktemp -d)"
script=qa/return-v02049/retorno.py
git show 6f08a7992ddab95cea35c5e1b356e3d02c60b732:index.html > "$destino/v48.html"
python3 -B "$script" "$destino/v48.html" "$destino/antes"
python3 -B "$script" index.html "$destino/despues"
python3 -B "$script" "$destino/antes" "$destino/despues" --gallery "$destino/galeria"
```
