# Manos y puños del jugador

[Reconstrucción anatómica](../../specs/023-manos-anatomicas/README.md) · [Mediciones de las 26 parejas](mediciones.json)

En todas las láminas la izquierda muestra v0.20.46 y la derecha v0.20.47. Nómada usa el conjunto urbano con complexión −25. Aurora lleva la chaqueta entallada con complexión −10. Los lados siguen los nombres de los huesos del juego. Cada pareja usa la misma luz y cámara. Abre la imagen para examinar los recortes a resolución original.

## En reposo

![Los dos personajes de frente con las manos a los lados, sin equipar un arma](conjunto.webp)

![Dorso de la mano izquierda y de la derecha junto al muslo con ambas prendas](manos.webp)

En cada columna, la mano izquierda aparece primero. El saliente triangular que cortaba la transición del puño al dorso de Nómada desaparece. Los dedos descansan ligeramente curvados hacia el muslo, sobre todo el meñique y el anular.

## Al apuntar

![La mano izquierda bajo el fusil y el índice derecho junto al guardamonte](apuntado.webp)

Las dos primeras filas miran hacia arriba desde debajo del arma. Las dos últimas usan luz lateral para revisar la separación entre el pulgar y el índice derechos. Al ampliar las tomas se distingue una raya azul muy fina sobre el pulgar derecho de ambos personajes y un punto oscuro junto al meñique de apoyo de Nómada. Queda por identificar la causa y revisar el contacto de esos dedos con el fusil.

## Al recargar

![La mano izquierda todavía sostiene el fusil al 2 %. Al 52 %, la derecha sujeta la empuñadura y la izquierda el cargador](punos.webp)

Al 2 % la manga urbana rodea la muñeca con un borde redondeado. Al 52 % se aprecia de nuevo la línea azul sobre el pulgar derecho de ambos personajes. En las dos últimas filas se ve cómo los dedos de la otra mano rodean el cargador.

![Cinco posiciones de la mano izquierda al mover el cargador, con ambas prendas](cargador.webp)

La cámara sigue a la mano izquierda sin cambiar de orientación. El bucle muestra el 32 %, 42 %, 52 %, 67 % y 72 % de la recarga. Mantiene cada imagen durante 400 ms para inspeccionar el borde de la manga y la base del pulgar.

En Aurora, el ribete oscuro y la manga entallada giran juntos. Para comprobarlo, observa el puño izquierdo al 32 % de la recarga y el derecho al apuntar y al 52 %. En esas tres tomas de v0.20.47 la unión sigue una curva continua y la piel queda dentro de la manga. El [ensayo del corte entallado](../../tests/fitted-wrist.test.cjs) reproduce esas posturas.

## Qué se comprueba

El [banco de personajes](../../tests/benchmarks/characters.json) coloca a un único jugador en el estudio para el reposo y en la escena de juego para el fusil. Cada captura usa el nivel de detalle alto del personaje y el reloj fijado en 1,25 s. El registro de v0.20.47 comprueba que WebGL tenga la textura de pigmentación de las manos cargada. El [comparador](galeria.py) coteja el equipo, los parámetros de aspecto y las matrices de los 49 huesos entre versiones. En reposo permite cambios exclusivamente en los dedos. Las otras 20 parejas mantienen las 49 matrices idénticas. También contrasta la pose del 2 % con la [entrega anterior](../collar-v02046/mediciones.json).

Para estas láminas se recuperaron las matrices de v0.20.46 con el esqueleto de esa versión en Node. Se cotejaron los 784 valores de cada pose mediante la huella SHA-256 registrada al tomar el PNG en WebGL. El guion de reproducción guarda tanto las matrices como la huella al capturar cada versión.

En cada pareja, una ventana de control sobre el fondo, la cara, la ropa o el equipo coincide píxel a píxel. El campo `crop.pixelsOver8` cuenta píxeles del recorte cuya diferencia absoluta supera 8 de 255 en algún canal RGB. El recuento incluye cambios de iluminación y silueta. El [barrido geométrico](../../specs/023-manos-anatomicas/anatomia.md) comprueba los cruces internos de cada mano durante la recarga. Los contactos con el arma y la ropa requieren una evaluación aparte.

## Reproducción

Ejecutar desde la raíz de v0.20.47 con una carpeta nueva bajo `artifacts`. Se usaron Playwright 1.62.0, Chromium 156.0.8078.79, WebGL 2 con SwiftShader, NumPy 2.3.5, Pillow 13.0.0 y DejaVu Sans. Las capturas miden 732 × 624 píxeles. Las láminas WebP conservan los píxeles de los recortes sin reescalado y se verifican tras la compresión sin pérdida. Las huellas de los archivos pueden variar entre navegadores y controladores gráficos.

```sh
python3 build.py --check
qa=qa/hands-v02047
base=artifacts/estudio-manos
mkdir -p "$base"
git show c34ed88b958317a0ea5b5e9deece34bf3d92c30c:index.html > "$base/v46.html"
export DC_QA_BROWSER=/usr/bin/chromium
python3 "$qa/tomas.py" "$base/v46.html" "$base/antes"
python3 "$qa/tomas.py" index.html "$base/despues"
python3 "$qa/galeria.py" "$base/antes" "$base/despues" "$base/galeria"
```
