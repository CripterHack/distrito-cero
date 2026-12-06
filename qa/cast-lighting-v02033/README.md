# Jugador y residente bajo tres luces

La misma acera del Mercado en v0.20.32 y v0.20.33. La prueba sigue al jugador personalizable con el perfil Ébano de iris gris y al residente `ped:38` de su ruta habitual. El jugador viste el corte urbano borgoña, con complexión amplia y cuello ancho. Se conservan la semilla 1337, la posición de los actores y el instante de reposo.

| HTML | SHA-256 |
| --- | --- |
| v0.20.32 | `2e2ed5da2a862438c97a866afe8c97da3b73a308c83aa11b3cda78479682a221` |
| v0.20.33 | `ae3886c4f679b57aca5b7aafe5770b2d075b4dd2c1d595073a3bb7e5554ee2b2` |

| Captura | Qué permite revisar |
| --- | --- |
| [Rostros](rostros.webp) | Párpados, brillo de los ojos y sombra bajo la ceja de los dos actores |
| [Escote y costura](escote.webp) | Borde del cuello, textura de la camiseta y apertura de la chaqueta |
| [Acera](calle.webp) | Silueta, sombras y relación de escala en el mismo plano |
| [Marcha](marcha.mp4) | Diecinueve cuadros comparables mientras los dos actores avanzan por la acera |
| [Datos](captura.json) | Hashes de los HTML y archivos, coordenadas, uniformes WebGL y diferencias por región |

## Qué se ve en v0.20.33

La franja superior de los ojos del jugador queda más en sombra con las tres luces. En el residente, el lado iluminado deja ver mejor el contorno del ojo y el volumen de la nariz. La órbita opuesta permanece muy oscura y el puente nasal conserva un reflejo concentrado. La solapa borgoña se distingue del ribete gris de la camiseta. La luz rasante deja ver el grosor del ribete. Más abajo permanece una diagonal de sombreado en el pecho. En ese recorte central de 136 × 202 píxeles, los RGB coinciden exactamente entre versiones para cada condición.

| Luz | Luminancia media en la banda ocular del jugador, v32 → v33 | Luminancia media en la banda ocular del residente, v32 → v33 | Píxeles del escote que cambian más de 8/255 |
| --- | ---: | ---: | ---: |
| Día | 0,02264 → 0,01854 | 0,04839 → 0,06507 | 7.425 de 25.410 |
| Rasante | 0,04364 → 0,03854 | 0,09886 → 0,11786 | 7.416 de 25.410 |
| Noche | 0,01488 → 0,01181 | 0,03603 → 0,04911 | 7.544 de 25.410 |

En el plano conjunto de día cambian 249 de los 35.294 píxeles de la silueta del jugador y 1.252 de los 34.541 del residente, con el umbral de 8/255. Los cambios en los ojos y el cuello resultan más fáciles de distinguir en los primeros planos.

## Puesta en escena

El plano general muestra al residente a la izquierda y al jugador a la derecha. Al caminar en sentido contrario invierten su posición en pantalla. El jugador se coloca junto al residente después de salir del coche. Las caras se encuadran según su estatura natural. Entre versiones coinciden las posiciones, el ángulo de cámara, la distancia, el campo de visión, el reloj, la fase de animación y el perfil. El vídeo muestrea a 15 fps la simulación de marcha a 60 Hz bajo la luz de día. Entre su primer y último cuadro transcurren 1,20 s. El jugador avanza 1,618 m y el residente 1,620 m.

| Condición | Regulador de día | Fuente direccional |
| --- | ---: | --- |
| Día | 0,83 | Dirección habitual de la calle |
| Rasante | 0,83 | Fuente de ensayo a 12° sobre el horizonte desde el lado opuesto |
| Noche | 0,055 | Dirección habitual con el regulador nocturno del juego |

La rasante usa la luz direccional y el mapa de sombras del renderer de producción. El ensayo cambia el vector de entrada en la instancia de prueba. Para día y noche se conserva la dirección fija que el juego asigna al renderizar la calle. El registro contiene el vector efectivo, la matriz de sombra y los doce registros de luces locales devueltos por el programa WebGL que dibuja a los personajes. Chromium renderiza con ANGLE/SwiftShader, calidad equilibrada y un canvas de 774 × 528 píxeles. Las cartas aplican recortes y reducciones iguales a ambas versiones.

## Medición

En cada iluminación se vuelve a dibujar el plano conjunto ocultando por separado las mallas de cada actor únicamente durante el pase de color. Se conservan las sombras proyectadas y las de contacto durante los controles. Cada píxel visible de la figura incluye la iluminación y las sombras que recibe en la escena. Una máscara contiene los píxeles que cambian en más de 6/255 en algún canal. En la unión de las dos máscaras se cuentan los cambios mayores que 8/255 entre versiones. La luminancia relativa se calcula a partir de los RGB del PNG, después del tonemapeo, con la función de transferencia sRGB y coeficientes 0,2126, 0,7152 y 0,0722. En el plano general se promedia sobre la intersección de las siluetas. Los rectángulos oculares incluyen piel, borde de párpado e iris. El rectángulo del cuello incluye piel, camiseta y chaqueta. El del centro del pecho queda dentro de la camiseta. Sus límites están en el registro en coordenadas de píxel del canvas nativo.

## Reproducción

Con Python, NumPy, Pillow, Playwright, Chromium y FFmpeg instalados, ejecutar desde la raíz del repositorio.

```sh
DC_QA_BROWSER=/usr/bin/chromium python3 tools/qa/capture_cast_lighting.py \
  --html /ruta/v0.20.32.html --output artifacts/cast-light/baseline
DC_QA_BROWSER=/usr/bin/chromium python3 tools/qa/capture_cast_lighting.py \
  --html index.html --output artifacts/cast-light/final
python3 tools/qa/compose_cast_lighting.py \
  --before artifacts/cast-light/baseline --after artifacts/cast-light/final \
  --output qa/cast-lighting-v02033
```

Para repetir sólo los primeros planos de la ropa se puede añadir `--neck-only` al comando de captura.
