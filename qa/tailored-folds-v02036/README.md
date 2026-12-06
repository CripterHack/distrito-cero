# La chaqueta y el pantalón entallados de Aurora

La comparación reúne a Aurora y al residente de Higgsfield en la acera del Mercado. Se aplica a Aurora el aspecto de su visita guardada y se conserva el tinte verde de la chaqueta y el marrón del pantalón. Las tres tomas frontales usan la misma distancia y altura de cámara respecto al suelo. El residente lleva sus prendas habituales. [Chaquetas a resolución nativa](reparto.webp) · [Plano de la calle](calle.webp).

## Hombros, codos y rodillas

[Detalles en luz diurna](pliegues.webp) · [La manga y el pantalón bajo luz rasante](rasante.webp) · [Cinco poses al agacharse](flexion.webp).

En la toma frontal, las arrugas de la manga cambian de dirección alrededor del codo. El hombro sigue la costura inclinada y la pechera verde conserva sus 7.812 píxeles de control en ambos renders. En la vista lateral queda menos marcada la banda horizontal del codo. La rodilla cobra relieve en el costado y bajo la rótula al doblarse. En las prendas de Aurora los pliegues siguen siendo más anchos y suaves que en la chaqueta del residente. Su fotograma completo conserva los mismos 633.888 píxeles en las dos versiones.

| Región de tela visible | Píxeles interiores comunes | Contraste a 2–9 px en v0.20.35 | Contraste a 2–9 px en v0.20.36 |
| --- | ---: | ---: | ---: |
| Ambos hombros de frente | 36.721 | 0,093 | 0,115 |
| Ambos codos de frente | 20.660 | 0,130 | 0,195 |
| Codo de costado | 22.972 | 0,387 | 0,329 |
| Rodillas en reposo | 48.137 | 0,282 | 0,320 |
| Rodillas flexionadas | 88.021 | 0,594 | 0,809 |

En la rodilla de v0.20.35 ya se apreciaba una franja longitudinal. Para revisar el origen se repitió su fotograma desactivando la sombra proyectada en el programa de color. Bajo luz rasante, los 47.288 píxeles de tela visible de la región estudiada conservan exactamente su RGB. Con luz diurna cambian 14.072 de 47.316 y la franja sigue visible. Su origen entre geometría, normales y material requiere trabajo aparte. [Comparación con y sin sombra](control-sombra.webp) · [Región de muestreo, estado y huellas](control-sombra.json).

## Cómo se obtuvo la comparación

La semilla de la calle es 1337 y el residente es `ped:38`. El renderer de producción dibuja ambos personajes con WebGL 2, en calidad alta a 852 × 744. La iluminación diurna procede de la escena de calle. El segundo juego de tomas usa la luz solar de prueba rasante a 12° en el mismo pase del juego. El movimiento se obtiene manteniendo el control de agacharse durante 45 pasos de simulación a 60 Hz. La animación de la lámina reproduce las cinco poses más despacio para poder observar la tela.

Para cada detalle se dibuja una segunda imagen desplazando de la cámara principal sólo las dos instancias de `hero_jacket` y `hero_pants` de Aurora. Los dos lotes siguen proyectando sombras. Se identifica una muestra visible de tela cuando el color de alguno de sus canales difiere en más de seis niveles sobre 255 de la lectura sin tela. Las cámaras, la paleta ósea del jugador, la luz y las posiciones de los dos personajes coinciden tanto entre cada imagen y su control como entre versiones. Los 25 paneles de las cinco láminas del vestuario conservan los 6.526.580 píxeles RGB de sus regiones de origen. Las 18 imágenes diurnas de la referencia se repitieron en una segunda ejecución de Chromium y coincidieron byte por byte.

Las mediciones de contraste utilizan los rectángulos fijados en v0.20.35, la intersección de ambas máscaras de prenda y un margen interior de ocho píxeles. Se calcula la luminancia lineal de los canales sRGB. El contraste es la raíz media cuadrática de la diferencia entre dos desenfoques gaussianos de 2 y 9 píxeles, dividida por la luminancia media de la muestra. Cada filtro se normaliza sobre la prenda visible para que la piel o el fondo no contribuyan. Los valores corresponden a estas cámaras y esta iluminación. [Controles, coordenadas y resultados](mediciones.json).

## Reproducción

Desde la raíz de la versión actual, con las dependencias de `requirements-dev.txt` y Chromium disponibles, ejecutar en carpetas nuevas.

```sh
mkdir -p artifacts/tela
git show 8e043d9:index.html > artifacts/tela/v35.html
export DC_QA_BROWSER=/usr/bin/chromium
python3 tools/qa/capture_tailored_folds.py --html artifacts/tela/v35.html --output artifacts/tela/antes
python3 tools/qa/capture_tailored_folds.py --html index.html --output artifacts/tela/despues
python3 tools/qa/compare_tailored_folds.py --before artifacts/tela/antes --after artifacts/tela/despues --output artifacts/tela/cartas
python3 tools/qa/check_tailored_knee_shadows.py --html artifacts/tela/v35.html --reference artifacts/tela/antes --output artifacts/tela/control-sombra
```
