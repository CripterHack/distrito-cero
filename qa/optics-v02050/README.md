# Cómo se sujetan los prismáticos

[CONTACT-02 y CONTACT-06](../../specs/003-weapon-contact/spec.md) · [Ajuste de las manos](../../specs/026-contacto-manos/README.md) · [Datos de las 32 capturas](mediciones.json)

A la izquierda está [v0.20.49](https://github.com/CripterHack/distrito-cero/commit/c049a58be816dfc4bd6b38ede11de6aae2e10b7d). A la derecha, v0.20.50. Nómada lleva la chamarra urbana y Aurora la entallada. La cámara externa del [escenario de referencia](../../tools/qa/character_stage.js) permite observar el gesto desde fuera, incluso con el instrumento levantado.

## La mano sobre el tubo

![Las dos manos de Nómada y Aurora a tres cuartos con la distancia de cada yema izquierda al tubo de los prismáticos](agarre.webp)

En v0.20.49 los dedos de la mano izquierda sobresalen del tubo en la vista de tres cuartos. El anular queda a 31,575 mm de la superficie de referencia. En v0.20.50 se curva sobre el tubo y queda a 0,817 mm. De las 4.426 muestras de piel y uñas de esa mano, 450 se proyectaban sobre el disco frontal desde esta cámara. Ahora la cuenta es cero. En la vista axial ambas versiones dejan libre el disco.

## La muñeca al mirar hacia abajo

![Vista de perfil de ambos personajes en cuclillas con la mirada inclinada hacia abajo](perfil.webp)

En la mano izquierda, la muestra más profunda alcanzaba 8,051 mm dentro del tubo al mirar hacia abajo. En la nueva postura, la muestra más cercana queda 0,860 mm por fuera. La falange distal del dedo medio pasa de 40,952 a 0,935 mm de la superficie.
El ángulo entre el antebrazo y la palma izquierda aumenta de 35,93° a 59,32°. El campo `bendDegrees` mide el cambio de dirección entre los segmentos codo–muñeca y muñeca–centro de la palma. La torsión alrededor del antebrazo queda fuera de esa medida.

El ocular se aleja de la ceja en este encuadre. Al abrirse el codo hacia la cámara, la manga ocupa más espacio en primer plano y oculta parte de la muñeca y de la zona inferior del tubo. La toma de perfil no acredita la alineación del ocular con el ojo.

## Desde los ojos hasta el pecho

![Nómada de pie. Doce momentos del mismo descenso en las dos versiones](descenso.webp)

Al empezar el descenso los codos de v0.20.50 quedan más altos y abiertos. Luego bajan hasta los costados a medida que los prismáticos se acercan al pecho. En los doce instantes capturados, las distancias mínimas de cada una de las diez falanges distales quedan entre 0,746 y 0,943 mm. Ninguna muestra de mano rebasa el plano delantero del cristal. En v0.20.49 el avance llegaba a 54,626 mm.

Las cuatro vistas fijas repiten las posturas de la [galería anterior](../optics-v02049/README.md) con un nuevo encuadre. La toma de tres cuartos usa el peso de apuntado 0,904. La de perfil usa 0,75 con el personaje en cuclillas y una inclinación solicitada de −0,75 radianes. El reloj marca 1,25 s en ambas.

Conviene mirar el primer paso. El hueso de cada mano gira 16,174° en ese instante frente a 7,088° en la versión previa. El valor se obtiene del ángulo de rotación entre las dos matrices del mismo hueso y se registra en `firstStepHandDegrees`. Queda por suavizar el inicio del descenso. El [ensayo de brazos](../../specs/026-contacto-manos/brazos.md) también evalúa el gesto después de levantar el instrumento con el controlador.

La secuencia animada sigue el controlador de equipo. Con Nómada de pie, apuntado completo y el instrumento horizontal, se suelta la entrada de apuntado. Para cada imagen se vuelve al estado inicial y se avanza el reloj y `equipmentStep` a 60 Hz hasta el paso previsto. Se muestran los pasos 0, 1, 2, 3, 4, 5, 7, 9, 12, 16, 22 y 30. El peso tras el primer paso es 0,90484, cercano al de la vista fija. La película ralentiza el primer medio segundo por un factor de seis y hace pausas en ambos extremos. El muestreo aísla la animación del equipo, con la cámara y los pies fijos. La velocidad de la película no mide el rendimiento del juego.

## Qué mide cada imagen

El [capturador](capturar.py) registra el marco que recibe el dibujado de los prismáticos, la paleta de 49 huesos y la posición de la instancia del jugador. El [comparador](galeria.py) comprueba la escena, el reloj, las cámaras, las apariencias, la postura del cuerpo, el color de una zona fija del fondo y las huellas de los PNG. Además coteja las matrices de las cuatro vistas fijas iniciales con las registradas para v0.20.49.

El [medidor](contacto.cjs) compensa la altura de la calle. La [prueba de contacto](../../tests/helpers/optics-contact.cjs) aplica la paleta al modelo de manos mediante cuaterniones duales. Toma 4.426 muestras de piel y uñas por mano. Para cada dedo considera las muestras con mayor peso en su última falange. En las láminas se indica el mínimo de sus distancias con signo a los cuatro cilindros que aproximan el tubo de ese lado, el aro, la lente y el ocular. Una cifra negativa indica que al menos una muestra cae dentro de ese volumen. Cada cifra se redondea a una décima de milímetro. Una distancia corta por sí sola no demuestra apoyo de toda la yema. No se comprueban aquí las aristas de cada triángulo ni los puentes entre los tubos.

En `mediciones.json`, `contact` conserva la mano izquierda (`L`) y la derecha (`R`) de cada versión en el orden anterior–actual. `minMm` representa el mínimo de toda la mano frente al volumen de ese lado y `maxOverhangMm` el avance máximo por delante del plano del cristal. `axial` cuenta las muestras que rebasan ese plano dentro del disco proyectado sobre el eje del tubo. `camera` hace la proyección desde la cámara de la imagen si queda delante de la lente. El solapamiento en pantalla depende de la perspectiva y no acredita un cruce con el cristal.

## Reproducción

Desde la raíz de la revisión de v0.20.50, con Node.js, Python 3, NumPy, Pillow, DejaVu Sans, Playwright y Chromium. Los WebP usan compresión con pérdida. Las tomas se hacen sin red en WebGL 2 con SwiftShader. Una combinación distinta de navegador y controlador puede cambiar los píxeles.

```sh
set -eu
python3 build.py --check
node --test tests/optics-wrist-motion.test.cjs tests/optics-contact.test.cjs
qa=qa/optics-v02050
mkdir -p artifacts
base=$(mktemp -d artifacts/prismaticos-v02050-XXXXXX)
git show c049a58be816dfc4bd6b38ede11de6aae2e10b7d:index.html > "$base/v49.html"
export DC_QA_BROWSER=/usr/bin/chromium
python3 -B "$qa/capturar.py" "$base/v49.html" "$base/antes"
python3 -B "$qa/capturar.py" index.html "$base/despues"
python3 -B "$qa/galeria.py" "$base/antes" "$base/despues" "$base/galeria"
```
