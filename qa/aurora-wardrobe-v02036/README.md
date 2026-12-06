# Aurora en el editor de vestuario

La prueba importa la [visita original de Aurora al Mercado](../../specs/008-jugador-personalizable/partidas/aurora-entallado.json) en un catálogo vacío y abre **Pausa → Editar personaje**. En el editor se cambia primero la chaqueta Salvia a Borgoña y luego el pantalón Tierra a Piedra. El selector pasa de Entallado a Urbano y regresa a Entallado antes de pulsar **Aplicar cambios**.

![Aurora en el editor con los dos tintes y ambos cortes](vestuario.webp)

Cada recorte procede del canvas del editor, en pose de reposo y con luz de estudio neutra. Las mediciones leen los colores de las instancias que se dibujan para el jugador, incluidas las del rostro y las prendas de cada corte. También comparan entre imágenes los píxeles cuyo cambio máximo supera ocho niveles sobre 255 en algún canal.

Con la cámara del editor fija, al cambiar sólo la chaqueta se modificaron 10.115 píxeles y al cambiar el pantalón, 9.726. Las 148 filas superiores, que incluyen el rostro, conservaron su color exacto. Al volver de Urbano a Entallado se recuperaron los 344.204 píxeles del encuadre teñido.

La prueba compara la revisión del guardado antes y después de aplicar los cambios. Después cierra Chromium, abre de nuevo el mismo perfil en el mismo origen y carga la visita desde **Mis partidas**. El catálogo y el contenido de la partida se cotejan antes y después del reinicio. La revisión de la partida aumentó en uno y el progreso guardado coincidió campo por campo. Aurora reapareció a 3,77 m del residente. El último fotograma comprueba los colores, el corte y los catorce campos de apariencia en el renderizador de la calle. [Mediciones y huellas de las capturas](mediciones.json).

## Reproducción

Desde la raíz del repositorio, con Chromium, Playwright, Pillow y NumPy instalados, ejecutar el comando siguiente. El informe, la lámina y las siete capturas completas quedan en la carpeta de salida. El perfil de navegador se crea en una carpeta temporal y la partida se importa mediante el selector de archivos de la interfaz.

```sh
DC_QA_BROWSER=/usr/bin/chromium python3 tools/qa/check_saved_wardrobe.py \
  --html index.html --out artifacts/guardar-aurora
```
