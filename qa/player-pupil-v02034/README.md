# Respuesta de la pupila a la luz ambiente

En la calle del Mercado, la pupila del jugador tenía un diámetro de 4,4 mm tanto al sol como al anochecer. El disco pupilar se ajusta ahora sobre la misma superficie curva que ya seguía la mirada. El diámetro pasa de 2,9 mm con luz intensa a 5,9 mm con luz baja. En el punto medio del regulador conserva los 4,4 mm. Las dos pupilas responden a la luz ambiente que utiliza el juego para iluminar la calle. La prueba mide la respuesta al regulador y mantiene las luminarias locales en su posición. [Comparación en tres tonos de iris](pupilas.webp).

| Luz de la calle | Pupila anterior, izquierda y derecha de la imagen | Pupila revisada, izquierda y derecha |
| --- | ---: | ---: |
| Sol, 0,90 | 247 y 244 px | 108 y 107 px |
| Intermedia, 0,50 | 247 y 244 px | 247 y 244 px |
| Noche, 0,06 | 247 y 244 px | 442 y 442 px |

Son **áreas visibles en píxeles**, medidas en el plano frontal de la misma persona a la misma distancia. Cada píxel que deja de cubrir la pupila lo ocupa el iris. El contorno externo del iris, el limbo y el blanco del ojo permanecen estables al cambiar la luz. A los 85 ms del parpadeo se ocultan las cuatro superficies. Con la cámara a 35°, las pupilas ocupan 18 y 24 píxeles al sol, y 72 y 89 de noche. En nueve pares de imágenes de color, todos los píxeles que varían más de 4/255 caen en los dos ojos, incluyendo dos píxeles de margen de filtrado. [Máscaras medidas, condiciones de cámara y huellas de las imágenes](mediciones.json).

El iris ya tenía una transición pigmentada hacia su periferia. En la malla, la banda opaca adicional entre ese pigmento y la esclerótica pasó de 0,515 a 0,223 mm de anchura radial máxima. En la toma frontal cubre 61 y 60 píxeles, frente a 130 y 131 en v0.20.33. La malla editable de glTF conserva esa banda más fina y la pupila en el estado intermedio. La respuesta dinámica se reproduce en el juego.

## Reproducción

Se usan las dos páginas del retrato de calle de Mercado. Una captura el framebuffer de la aplicación. En la otra se identifica cada superficie por color al final del shader, conservando animación, descartes y profundidad. Las caras del mismo lote oscuro se separan por la distancia a su centro, con un umbral de 3,8 mm entre la pupila y la banda visible del limbo. El espacio de piel entre los ojos permite medirlos por separado. La carta muestra el mismo recorte del framebuffer, ampliado dos veces, en cada perfil e iluminación.

Desde un checkout que contenga las herramientas de esta revisión, se puede reconstruir el cambio de ojo aislado sobre la base fusionada del PR #77. El directorio de trabajo temporal debe ser nuevo.

```sh
mkdir -p artifacts/pupila
work=$(mktemp -d)
git archive 1cedf25 | tar -x -C "$work"
cp "$work/index.html" artifacts/pupila/antes.html
gzip -dc qa/player-pupil-v02034/cambio-ocular.patch.gz | (cd "$work" && git apply -)
(cd "$work" && python3 build.py)
export DC_QA_BROWSER=/usr/bin/chromium
python3 tools/qa/check_pupil_light.py --html artifacts/pupila/antes.html --output artifacts/pupila/antes --baseline
python3 tools/qa/check_pupil_light.py --html "$work/index.html" --output artifacts/pupila/revisada
python3 tools/qa/compare_pupil_light.py --before artifacts/pupila/antes --after artifacts/pupila/revisada --output artifacts/pupila/carta
node --test tests/player-eyes.test.cjs
```
