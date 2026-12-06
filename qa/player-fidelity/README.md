# Jugador y residente del Mercado

Comparación del jugador personalizable y del residente de la acera del Mercado en el renderer de calle. Las cartas enfrentan el HTML publicado de v0.20.31 con el HTML jugable de v0.20.32.

| Versión | SHA-256 del HTML |
| --- | --- |
| v0.20.31 | `ed3324c77cf501ba91bad3079a0f787068dd2e6f655191cb0c2106a0fae5b268` |
| v0.20.32 | `2e2ed5da2a862438c97a866afe8c97da3b73a308c83aa11b3cda78479682a221` |

| Vista | Contenido |
| --- | --- |
| [Frente](rostro-frente.webp) | Tres perfiles del jugador y el rostro del residente |
| [Tres cuartos](rostro-tres-cuartos.webp) | Misma distancia y giro de cámara de 35° |
| [Vestuario](vestuario.webp) | Original, urbano y entallado sobre cada identidad, al lado del residente |
| [Calle](calle.webp) | Ambos personajes comparten un plano nativo por versión |
| [Cortes en la acera](cortes-calle.webp) | Urbano y entallado de frente y de espaldas |
| [Marcha](marcha.mp4) | Secuencia de 25 fotogramas a 15 fps durante la vuelta del residente |
| [Cortes en movimiento](marcha-cortes.webp) | Cinco instantes del mismo jugador con ambos cortes |
| [Registro](captura.json) | HTML, programas WebGL, cámaras, poses, perfiles y controles por versión |

## Lectura de las imágenes

En la acera, el corte urbano abre la chaqueta sobre una camiseta gris y separa puños, cintura, pliegues del vaquero y botas. En los primeros planos se distinguen las cejas y el borde de los párpados. El entallado conserva la silueta más estrecha y los zapatos bajos. En el acercamiento frontal del urbano se ven facetas radiales en el cuello gris. El residente mantiene una costura tonal visible en el centro del rostro.

| Actor en el encuadre conjunto | Píxeles visibles v0.20.31 | Píxeles visibles v0.20.32 | Píxeles modificados dentro de la unión |
| --- | ---: | ---: | ---: |
| Jugador | 29.473 | 34.149 | 25.786 de 34.439 |
| Residente | 35.729 | 35.729 | 0 de 35.729 |

Las caras de referencia de frente y a tres cuartos son idénticas píxel a píxel entre versiones. En el plano de ropa centrado sobre el residente se modifica una franja de cuatro píxeles del borde derecho por donde asoma el jugador, fuera del recorte de la carta.

## Condiciones de captura

La simulación independiente usa la semilla 1337, las calles y la población del juego. La prueba usa Chromium con ANGLE/SwiftShader, WebGL 2 y calidad equilibrada, luz de día 0,83, lluvia 0 y bloom 0. El residente ocupa su lugar habitual en la ruta y se detiene de forma natural. Tras salir del vehículo se coloca al jugador en la misma acera, a 1,12 m de distancia lateral. Esta colocación y el encuadre son de prueba. El suelo bajo sus pies difiere en 5 mm. Las cámaras de rostro tienen la misma distancia y campo visual. El centro de cada encuadre sigue la altura de la cara de su actor y se conserva entre versiones.

El perfil Trigo usa los controles predeterminados. Ébano lleva media melena, chaqueta borgoña, pantalón piedra y complexión amplia. Marfil lleva undercut asimétrico, pelo cobrizo, chaqueta salvia, pantalón tierra y complexión delgada. Los encuadres mantienen tono, pelo, complexión, cara y cuello. En la fila nueva de las cartas de rostro se ve el corte urbano predeterminado. La carta de ropa incluye también el entallado. El residente conserva su identidad fija.

La marcha usa la entrada analógica del jugador, el recorrido de vuelta del residente y pasos de simulación de 1/60 s. Entre el primer y el último cuadro transcurren 1,60 s. El jugador avanza 2,158 m y el residente 2,160 m. La cámara sigue el punto medio del grupo. En la foto estática el jugador aparece a la derecha y en el vídeo a la izquierda porque ambos dan la vuelta. La compresión WebP y H.264 se aplica al montar las láminas y el vídeo. Cada fotograma registra posición X/Z en metros, rumbo en radianes, fase y velocidad en m/s, en ese orden, para los dos actores. Los hashes de fotograma corresponden a los PNG nativos y los de la sección `files` a las láminas y al vídeo finales.

## Identidad de los píxeles

En cada toma se registra la llamada de dibujo de cada actor y el programa WebGL enlazado en el framebuffer principal. El jugador envía su cabeza y manos nativas. El corte urbano añade cuatro mallas de prendas y el entallado usa las prendas del rig original. El residente envía su LOD cercano `marketPed0`. La prueba vuelve a dibujar el plano general ocultando por separado cada actor. La máscara incluye los píxeles cuyo mayor cambio de canal supera 6 sobre 255. Para comparar las versiones se toma la unión de ambas máscaras y se cuentan los cambios mayores que 8 sobre 255.

## Reproducción

Estos comandos usan Python, Playwright, Pillow, Chromium y FFmpeg desde la raíz del repositorio.

```sh
DC_QA_BROWSER=/usr/bin/chromium python3 tools/qa/capture_player_comparison.py \
  --html /ruta/v0.20.31.html --output artifacts/player-comparison/before
DC_QA_BROWSER=/usr/bin/chromium python3 tools/qa/capture_player_comparison.py \
  --html index.html --output artifacts/player-comparison/after
python3 tools/qa/compose_player_comparison.py \
  --before artifacts/player-comparison/before --after artifacts/player-comparison/after \
  --output qa/player-fidelity
```
