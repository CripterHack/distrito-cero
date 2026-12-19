# La mano izquierda al recargar la pistola

[Especificación 024](../../specs/024-recarga-pistola/README.md) · [Mediciones WebGL](mediciones.json) · [Ensayo de geometría](../../specs/024-recarga-pistola/geometria.md)

La columna izquierda muestra v0.20.47 y la derecha v0.20.48. En cada lámina, Nómada lleva la chamarra urbana con complexión −25 y Aurora la entallada con complexión −10. Ambas versiones dibujan la pistola, el cargador y las prendas con la misma cámara, iluminación y escala de personaje.

## La cintura al 52 % de la recarga

![Vista frontal del torso y las dos manos de Nómada y Aurora](frente.webp)

![Vista lateral de la separación entre el puño izquierdo, el cargador y la cintura](perfil.webp)

En v0.20.47, al mirar de frente se pierde la mano izquierda bajo el borde de la chamarra. De perfil, la manga termina contra la cadera y también desaparece el cargador. El ensayo de geometría comprueba esta situación lanzando rayos desde la piel y las uñas en ambas direcciones del eje de profundidad del personaje. Así se puede detectar una mano oculta por completo, aunque sus triángulos no crucen la superficie de la prenda.

En v0.20.48 la mano izquierda sostiene el cargador por delante de la cintura de ambos personajes. Con el peso de apuntado en 0,2, la referencia de la palma pasa de 12 a 383 mm por delante de la raíz y de 915 a 1.021 mm sobre ella. El encuadre lateral se centra en la mano y deja fuera parte del cañón.

## Movimiento del brazo de apoyo

![Recarga completa en ocho fotogramas con cámara frontal fija](movimiento.webp)

El bucle muestra el 8, 20, 32, 42, 52, 68, 79 y 91 % de la recarga con peso de apuntado 0,2. Cada pose se mantiene durante 400 ms para inspeccionar el recorrido. La marca de fase sigue el progreso de la acción del juego. El ritmo de reproducción es deliberadamente más lento.

## Otras posturas

![Recarga en cuclillas con apuntado bajo](cuclillas.webp)

![Agarre del cargador al 52 % con apuntado alto](alto.webp)

En cuclillas se conserva el peso de apuntado 0,2. La última lámina usa 1,0 como control. El cargador ya era visible en esa postura en la versión anterior.

## Comprobaciones y límites

Se usa el [escenario de SPEC-002](../../tools/qa/character_stage.js) en la calle, con un jugador, semilla 1337 y reloj fijo en 1,25 s. El [capturador](tomas.py) verifica arma, identidad de recarga, progreso y parámetros de cámara. El [comparador](galeria.py) coteja las dos versiones antes de componer las láminas. Comprueba las prendas, la apariencia, el nivel de detalle cercano, el pigmento de manos, la posición de la raíz y el estado del cargador. Para el 52 % coteja la huella SHA-256 de los 784 valores de las matrices de los 49 huesos con el [registro geométrico](../../specs/024-recarga-pistola/geometria.json).

Las posiciones de referencia de la palma se calculan transformando el punto local de la mano izquierda (−263,7, 827, 6) mm. Se expresan respecto a la raíz del personaje. Son un indicador de trayectoria. La distancia real a la tela requiere evaluar la superficie de la mano y cada prenda.

Las cuentas de píxeles se toman en las capturas PNG originales de 732 × 624. En cada pareja se contrasta una ventana de fondo de 39 × 43 píxeles. `pixelsOver8` cuenta píxeles con diferencia absoluta mayor que 8 sobre 255 en algún canal RGB e incluye cambios de sombras. Las láminas estáticas usan resolución nativa y la animación reduce las capturas al 50 %. Los WebP se comprimen con pérdida para limitar el tamaño de la galería.

Estas son poses preparadas en WebGL 2 con SwiftShader. Para estudiar rendimiento o la respuesta continua a las entradas del jugador hace falta una sesión de juego aparte.

## Reproducción

Desde la raíz de la entrega, con Python, Playwright, Chromium, NumPy, Pillow y las fuentes DejaVu Sans. Usar una carpeta nueva bajo `artifacts`. Los píxeles pueden variar con el navegador y el controlador.

```sh
set -eu
python3 build.py --check
qa=qa/reload-v02048
base=artifacts/recarga-pistola
mkdir -p "$base"
git show d430971d1655026d3b6c53fd070a3eea60961eb8:index.html > "$base/v47.html"
export DC_QA_BROWSER=/usr/bin/chromium
python3 "$qa/tomas.py" "$base/v47.html" "$base/antes"
python3 "$qa/tomas.py" index.html "$base/despues"
python3 "$qa/galeria.py" "$base/antes" "$base/despues" "$base/galeria"
```
