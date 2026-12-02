# Ojos y piel del jugador personalizable

En la cabeza anatómica del jugador, el centro del iris original estaba a 3,79 mm del centro de la abertura entre los párpados. La prueba proyecta las caras de la cabeza sobre una cuadrícula de 1 mm y mide esa abertura independientemente en cada lado. La distancia con las córneas ajustadas queda en 0,12 y 0,13 mm. La superficie de cada iris se curva sobre el globo, con la pupila y el limbo a profundidades distintas. Los tres elementos giran alrededor del mismo centro al cambiar la mirada.

Al parpadear, los márgenes de piel se deslizan hacia su línea de contacto por delante de la córnea. El borde superior del párpado recorre más distancia que el inferior. El color de ojos seleccionado modula el pigmento bajo la superficie húmeda. La piel conserva el atlas de Aksel Skin y el tinte del creador. Las zonas de pómulo y nariz reciben variación de pigmento y los labios tienen una rugosidad propia.

La comparación corresponde al renderer WebGL de calle con cámaras, semilla y luz fijas. Las columnas muestran los cuatro presets del creador. La secuencia inferior sigue los ojos de Nómada durante 170 ms. [Ver comparativa y parpadeo](ojos-y-parpadeo.jpg).

## Reproducción

La comprobación geométrica lee los vértices reales antes de subirlos a la GPU. La prueba del navegador suprime las tres superficies oculares en un segundo dibujo de cada fase y cuenta los píxeles cuyo canal de mayor diferencia supera 5/255. También mide cada superficie por separado con el ojo abierto. El frente de Nómada pasó de 62 a 326 píxeles de contribución del iris al omitir exclusivamente ese material (umbral de luminancia de la diferencia 5/255). Durante el cierre, la superficie ocular visible pasó de 800 píxeles a 359 en 48 ms y a cero en 85 ms. En la reapertura llegó a 322 en 120 ms y a 814 en 170 ms. [Mediciones de los dos renders](mediciones.json).

La receta registra las tomas originales, los parámetros de cámara y la huella del HTML que se probó. Requiere Python con Playwright, NumPy y Pillow, y un navegador Chromium con WebGL2.

```sh
node --test tests/player-eyes.test.cjs
python3 build.py
DC_QA_BROWSER=/usr/bin/chromium python3 tools/qa/capture_player_eyes.py --html index.html --output artifacts/player-eyes
```

El jugador utiliza LOD0. Las mallas reducidas de los transeúntes conservan las posiciones originales de los ojos. En la geometría lejana la agrupación puede eliminar iris y pupila. El residente de Higgsfield lleva un rostro y una textura propios. En las tres vistas de referencia (frontal, 35° y perfil a 85°), su imagen se conservó idéntica al comparar esta intervención con `137c913`.
