# Volumen del corte asimétrico

Nómada lleva el corte Undercut asimétrico y el tinte Negro. Con el mando de volumen al mínimo, la versión anterior hundía la base de la sien derecha en el cráneo y dejaba una franja continua de piel al descubierto. El lado conserva su longitud corta al mover el control.

![Tres posiciones del control de volumen en el Mercado](volumen.webp)

Las nueve imágenes son recortes de capturas del juego en la misma acera y con la misma cámara. Las filas muestran v0.20.34, la primera integración de la nueva geometría y material y la corrección de volumen. La columna izquierda permite comparar el defecto directamente.

| Piel visible en el parche de 19.051 píxeles | Mínimo | Medio | Máximo |
| --- | ---: | ---: | ---: |
| v0.20.34 | 8.937 | 0 | 0 |
| v0.20.35 con el cambio de material y geometría | 11.076 | 0 | 0 |
| v0.20.35 con el ajuste de volumen | 0 | 0 | 0 |

## Medición

Una segunda página colorea la piel de la zona alta de la sien derecha después del sombreado. Reutiliza los vértices del personaje, las transformaciones, los recortes y la prueba de profundidad de WebGL. El parche anatómico de la cabeza se selecciona en posición de reposo con X > 35 mm, Y > 1,729 m y −80 mm < Z < 64 mm. Se cuentan los píxeles del marcador con los canales rojo y azul por encima de 170/255 y el verde por debajo de 45/255. La toma de control oculta las dos mallas de cabello del jugador sólo en la pasada de color. [Lecturas, coordenadas de cámara y huellas de las capturas](mediciones.json).

## Reproducción

Ejecutar el capturador desde el checkout de v0.20.35 con Chromium, Playwright, NumPy y Pillow. El HTML intermedio se obtiene compilando la revisión `cef3996`. El control final usa el HTML distribuido del juego.

```sh
mkdir -p artifacts/volumen
git show 973fb3e:index.html > artifacts/volumen/v34.html
git worktree add --detach artifacts/volumen/fuente-intermedia cef3996
python3 artifacts/volumen/fuente-intermedia/build.py
export DC_QA_BROWSER=/usr/bin/chromium
python3 tools/qa/capture_groom_volume.py --html artifacts/volumen/v34.html --out artifacts/volumen/v34
python3 tools/qa/capture_groom_volume.py --html artifacts/volumen/fuente-intermedia/index.html --out artifacts/volumen/intermedia
python3 tools/qa/capture_groom_volume.py --html index.html --out artifacts/volumen/entrega
python3 tools/qa/compare_groom_volume.py --old artifacts/volumen/v34 --intermediate artifacts/volumen/intermedia --current artifacts/volumen/entrega --out artifacts/volumen/ficha
```
