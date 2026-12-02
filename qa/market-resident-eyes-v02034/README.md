# Los ojos del residente del Mercado

En el original 4K de Higgsfield/Tripo se distingue el iris marrón, pero el lado izquierdo del retrato ya lleva sombra sobre los párpados y la esclerótica. La versión anterior reducía el ancho de cada abertura a unos 13–16 texeles y la volvía a iluminar en la calle. En v0.20.34 los tres fragmentos UV que atraviesan ojos y cejas recuperan su resolución del donante. La corrección estima la exposición suave a partir de mejilla y frente en la superficie frontal de la cara. Conserva el pigmento de ambos iris y las cejas. [Original de autoría](../../assets/higgsfield-20261125/character-walk.glb).

![Primer plano del residente en las dos versiones](orbitas.webp)

Una captura con la normal geométrica y otra con la pendiente del mapa reducida permitieron aislar el reflejo pálido junto al lagrimal. En la banda orbital se aplica el 43 % de la pendiente y se eleva la rugosidad hasta un mínimo de 0,64, con transición gradual hacia el material original. En la región de 57 × 41 píxeles del lagrimal, la toma diurna pasa de 612 píxeles brillantes poco saturados a uno. Se cuentan los píxeles con Y′ ≥ 110/255 y razón azul/rojo > 0,76. La relación entre la luminancia lineal de la cuenca izquierda de la imagen y la mejilla pasa de 0,056 a 0,129. [Rectángulos, luces y huellas](mediciones.json).

La lámina de detalle comparte la unidad 11 con el atlas del residente. Añade una banda de 512 × 512 al atlas de 512 × 1536. Las mipmaps de esa banda filtran el pigmento premultiplicado hasta el nivel 6. El muestreo de las franjas antiguas se limita a su nivel 2. Ambos modelos de calle conservan el material de los 1.062 triángulos entre los dedos. Cada GLB incorpora 32.355 muestras orbitales de pigmento, conserva íntegra la zona de color corporal de 1024 × 1024 y ajusta la respuesta de superficie de 2.178 texeles. El civil sigue teniendo una mirada fija integrada en la cabeza.

## Reproducción

Los comandos se ejecutan desde la raíz de v0.20.34. Las capturas de las dos versiones deben usar la misma versión del capturador, la semilla 1337, el mismo Chromium y los HTML indicados en las mediciones. Para reconstruir el de referencia se puede extraer `index.html` del merge `1cedf25`.

```sh
mkdir -p artifacts/orbitas
git show 1cedf25:index.html > artifacts/orbitas/v33.html
python3 tests/market_resident_eyes.test.py
export DC_QA_BROWSER=/usr/bin/chromium
python3 tools/qa/capture_face_cast.py --html artifacts/orbitas/v33.html --output artifacts/orbitas/antes
python3 tools/qa/capture_face_cast.py --html index.html --output artifacts/orbitas/despues
python3 tools/qa/compare_resident_orbits.py --before artifacts/orbitas/antes --after artifacts/orbitas/despues --out artifacts/orbitas/lamina
python3 tools/qa/check_resident_orbital_motion.py --html index.html --out artifacts/orbitas/marcha
```
