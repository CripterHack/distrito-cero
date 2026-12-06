# Aurora pasa delante del residente del Mercado

La visita guardada sitúa a Aurora a 3,77 m de la espalda del residente. Se importa el archivo original desde **Mis partidas** en un catálogo vacío de Chromium. Aurora corre junto a él, se detiene a un lado y cruza frente a su cara. El arrastre de ratón gira la cámara para mantener al residente en el encuadre. Se usan las teclas de movimiento y el desplazamiento de ambos actores procede de la simulación. [Partida de Aurora](../../specs/008-jugador-personalizable/partidas/aurora-entallado.json).

![Aurora frente a la marquesina, con el residente en la misma acera](calle.webp)

| Momento | Distancia entre actores | Ángulo de Aurora respecto a la cabeza del residente | Desplazamiento en v0.20.36 | Desplazamiento en v0.20.37 |
| --- | ---: | ---: | ---: | ---: |
| Llegada | 3,77 m | −178,1° | 0 mm | 0 mm |
| Primer lado | 3,96 m | +18,7° | 0 mm | +1,14 mm |
| Pausa con la tecla D pulsada | 3,96 m | +18,7° | 0 mm | +1,14 mm |
| Segundo lado | 3,37 m | −26,7° | 0 mm | −1,63 mm |
| De vuelta detrás del residente | 2,61 m | −142,5° | 0 mm | 0 mm |

El ángulo se calcula con la dirección del hueso de la cabeza en la pose dibujada. El desplazamiento se lee del búfer WebGL de la instancia de `ped:38` en el nivel de detalle cercano. El signo positivo corresponde al eje X local de la cara. Al pausar con Esc y mantener D durante 1,2 segundos del reloj de la prueba permanecieron iguales el tiempo de simulación, las posiciones, la orientación y el valor enviado a los ojos. Al reanudar, Aurora cruzó delante del residente y cambió el signo de la mirada. Cuando regresó por detrás el valor volvió a cero. [Lecturas anteriores](antes.json) · [Lecturas actuales](despues.json).

La simulación avanza en pasos de 1/60 s. Cada fila corresponde a una imagen del renderizador de producción. La cámara, la luz de la calle, la semilla 1337 y el perfil de calidad equilibrado son comunes a las dos ejecuciones. La captura de 968 × 634 muestra la escala de cámara de juego. Los catorce campos de apariencia de Aurora coincidieron con el guardado, y se verificaron los colores y prendas efectivos en la calle. El coste de GPU física sigue pendiente. [Primeros planos de los ojos](../market-resident-gaze-v02037/README.md).

## Reproducción

Desde la raíz del repositorio, con Chromium y las dependencias de QA, ejecutar en directorios de salida nuevos.

```sh
mkdir -p artifacts/visita-mirada
git show 1058b164:index.html > artifacts/visita-mirada/v36.html
export DC_QA_BROWSER=/usr/bin/chromium
python3 qa/market-gaze-visit-v02037/comprobar.py --html artifacts/visita-mirada/v36.html \
  --reference --out artifacts/visita-mirada/anterior
python3 qa/market-gaze-visit-v02037/comprobar.py --html index.html \
  --compare artifacts/visita-mirada/anterior/visita.json --out artifacts/visita-mirada/candidata
```
