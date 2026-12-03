# Nómada, Aurora y el residente en la calle

Las tomas proceden del WebGL2 del juego en el Mercado. Nómada conserva el corto clásico castaño y el corte urbano. Aurora conserva el cabello cobrizo peinado hacia atrás y el corte entallado. Sus catorce campos de aspecto provienen de las dos partidas de visita. El residente se detiene en su recorrido a 1,12 m del jugador. [Partidas originales](../../specs/008-jugador-personalizable/partidas).

![Coronilla de ambos jugadores en las dos versiones](coronilla.webp)

| Toma | Qué comparar |
| --- | --- |
| [Remolino](remolino.webp) | La unión de las raíces en la parte alta de la cabeza. |
| [Luz rasante](rasante.webp) | Las franjas de brillo y el borde de los mechones con el sol a 12° sobre el horizonte. |
| [Plano de calle](calle.webp) | La silueta de ambos jugadores junto al residente desde una cámara común a 3,36 m. |
| [Reparto actual](reparto.webp) | Los tres personajes a igual escala de cámara bajo la luz diurna. |

## Lo que cambia en la calle

En Nómada, la silueta de la coronilla pierde varios escalones y se distinguen líneas de pelo donde antes había franjas anchas. En Aurora, las mechas convergen hacia atrás y desaparece la ranura clara del centro. En la sien la piel se ve entre los pelos y la densidad aumenta hacia arriba. En el acercamiento aún se puede distinguir el punteado de algunos pelos cortos.

| Perfil | Cabello visible a tres cuartos (píxeles) | Brillo interior medio (0–255) | Cabello en el plano de calle (píxeles) | Cuero cabelludo visible en el centro del remolino (píxeles) |
| --- | ---: | ---: | ---: | ---: |
| Nómada | 78.567 → 71.882 | 14,38 → 14,30 | 1.072 → 1.003 | 2 → 0 |
| Aurora | 92.161 → 83.890 | 26,93 → 27,33 | 1.376 → 1.337 | 23 → 0 |

La primera cifra corresponde a v0.20.34 y la segunda a v0.20.35. El retrato completo del residente que sirve de referencia conserva sus 633.888 píxeles RGB. Los mapas de sus ojos y su pigmento proceden de la misma fuente de Higgsfield utilizada en v0.20.34. Las dieciséis capturas del jugador y sus controles se repitieron en v0.20.34 con idénticas huellas PNG.

La transición en la sien se midió en 58 columnas contiguas, desde X = 462 hasta 519. Se tomaron tres bandas de cuatro píxeles, situadas a 9, 19 y 39 píxeles por encima del último pelo visible del corte anterior. En v0.20.34 cada banda tenía un 100 % de píxeles que diferían más de 22 niveles RGB de la piel sin pelo. En v0.20.35 esos porcentajes son 37,5 %, 77,2 %, 97,8 % para Nómada y 27,6 %, 51,7 %, 92,7 % para Aurora. Cada control utiliza la piel sin pelo de su propia versión.

## Método

Se registran 17 fotogramas por versión en Chromium, con ANGLE/SwiftShader, WebGL2 en calidad alta y canvas de 852 × 744. El primer plano mira desde 0,68 m en horizontal y 0,27 m por encima del punto de encuadre. Para la vista de la coronilla desde atrás, la cámara sube a 0,63 m sobre ese punto y la distancia en horizontal baja a 0,25 m. Las láminas guardan cada recorte a tamaño nativo en WebP sin pérdida.

Para ocho tomas se dibuja también un control con las dos mallas de cabello del jugador ocultas únicamente durante el pase de color. La cobertura cuenta píxeles donde al menos un canal RGB cambia más de 5 niveles en 255. La prueba de la abertura cuenta la coincidencia con el cuero cabelludo en un rectángulo de 120 × 126 píxeles en el interior de la coronilla. Las coordenadas, la cámara, la dirección solar, las doce luces de calle y la transformación de sombras se comprueban entre las versiones. Un cuadro de 48 × 48 píxeles de fondo sirve como control de exposición. El registro también incluye el brillo y las diferencias medias tras un desenfoque de dos y ocho píxeles en la misma región interior de cada peinado. [Mediciones, huellas y encuadres](mediciones.json).

## Reproducción

Desde la revisión de entrega, con Chromium, Playwright, NumPy y Pillow disponibles, ejecutar en directorios de salida nuevos.

```sh
mkdir -p artifacts/coronilla
git show 973fb3e:index.html > artifacts/coronilla/v34.html
export DC_QA_BROWSER=/usr/bin/chromium
python3 tools/qa/capture_street_hair.py --html artifacts/coronilla/v34.html --output artifacts/coronilla/antes
python3 tools/qa/capture_street_hair.py --html index.html --output artifacts/coronilla/despues
python3 tools/qa/compare_street_hair.py --before artifacts/coronilla/antes \
  --after artifacts/coronilla/despues --output artifacts/coronilla/cartas
```
