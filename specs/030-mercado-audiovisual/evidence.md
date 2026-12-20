# El Mercado en movimiento · v0.20.54

[Comparación de escenas](../../qa/mercado-v02054/README.md) · [Guía de juego](../../docs/v020/GUIA.md) · [Especificación](README.md)

La referencia es [v0.20.53](https://github.com/CripterHack/distrito-cero/commit/f79f745e87260b9a13535c8b29515faa274fd0af). El [HTML de juego](../../build-info.json) ocupa 13.961.663 bytes y su SHA-256 es `85686f332fe2cc9bf5c8e7c63193f5ddc373a60895148e059c64afa51701cc5f`. Conserva el juego autónomo y los identificadores de las partidas.

Las 17 cámaras y la mezcla se registraron en la [primera compilación de v0.20.54](https://github.com/CripterHack/distrito-cero/commit/4e0655a025720b5e02ee54b6f0d2bf95e67c9a2f), HTML `c7704b014e36e0533fc260ca2da80c6224dacf6ea667343e48f53599e05a3cc1`. La revisión siguiente conserva la mezcla y añade el movimiento de la ventanilla al abrir la puerta, la renovación de sombras al cambiar de calidad y el botón de inicio al recuperar una partida. Las tomas emparejadas tienen las puertas cerradas y mantienen fija la calidad. La [portada](../../qa/mercado-v02054/portada.json) corresponde a [esa segunda revisión](https://github.com/CripterHack/distrito-cero/commit/8d2a6301f38e7e5937ed0ba5b1a331cd354146f7). Los ajustes posteriores de la postura en el creador y el primer instante de la mirada del residente se explican en [movimiento](movimiento.md). Al repetir la imagen de control `barrio` se obtuvo el mismo PNG byte a byte. Al repetir la mezcla en Chromium se mantuvieron los picos, los eventos y los valores eficaces publicados. La diferencia máxima entre ambas tomas fue de una unidad de cuantización sobre PCM de 16 bits.

## En qué fijarse

| Prueba | Cambio que se puede observar | Cómo se comprobó |
|---|---|---|
| [Apertura](../../qa/mercado-v02054/portada.webp) | La portada encuadra al jugador y al primer coche desde la calle. El logotipo y la flecha son trazados SVG. El ajuste de movimiento reducido detiene la cámara. | [Menú de juego](../../qa/mercado-v02054/portada.py) y proyección de la cámara. Con y sin partida, se comprueba que el centro de cada control recibe el toque en 12 tamaños de pantalla. |
| [Esquina](ciudad.md) | Las plantas bajas miran a ambas calles. Toldos, marcos y balcones tienen relieve. Hay pasos de peatones sobre las vías municipales. | 886 frentes en los 25 sectores de salida, 531 instancias estáticas más y los mismos 67 lotes estáticos. El recuento de detalle cercano se registra aparte. |
| [Sedán](vehiculos.md) | Los montantes alcanzan el techo, los retrovisores acompañan a las puertas, las ópticas responden a la frenada y las escobillas barren el parabrisas. | 66 instancias y 18.418 triángulos en el [modelo de cerca](../../assets/dc-native-sedan.glb) en reposo. Giro de la puerta, barrido y cambio de distancia se comprueban en el juego. |
| [Carrera y mirada](movimiento.md) | La cadera carga el peso, los hombros compensan y el brazo cambia de flexión. El residente responde a un visitante próximo. | 600 muestras de postura por versión. En la carrera el codo izquierdo pasa de 72,1° fijos a 56,2–81,1°. Blender comprueba 160 poses por versión de Nómada Urbano y Aurora Entallado. |
| [Equipo](equipo.md) | Las piezas del revólver y los apoyos de las miras se unen a la carcasa. El selector muestra los nuevos perfiles. | Seis objetos revisados entre los trece del [kit](../../assets/dc019-equipment.glb). Se comprobaron las caras modificadas en 804 combinaciones de modelo, perfil y postura. |
| [Escucha estéreo](audio.md) | El paso responde al contacto con el suelo, la sirena cambia de lado y las recargas siguen el gesto. | Mezcla de 27 s a 48 kHz. Se detectaron 17 apoyos y hasta 14 voces transitorias. Pausa y silencio dieron cero en ambos canales en las ventanas medidas. |

## Luz y materiales

En la versión anterior la luz principal conservaba la misma dirección al bajar el sol. El [renderizador](../../src/renderer.js) calcula por fotograma la dirección solar, la luz directa y los colores de cenit y horizonte. Los reciben el cielo, los modelos estáticos, la piel, el tejido y los reflejos. Noche, atardecer y mediodía tienen paletas distintas. La lluvia atenúa la luz directa y cambia las nubes sin desplazar las sombras. En el estudio se mantiene la luz principal de inspección. Los focos locales y el mapeo de tonos sí comparten los cambios de color de la calle.

La película de agua y las ondas se calculan sobre la calle. En alta y equilibrada, la composición consulta la profundidad de los píxeles vecinos para oscurecer juntas y apoyos. Usa la profundidad de 24 bits de la escena. En económica y en el objetivo de reflexión se conserva el búfer de profundidad sin lectura. La [prueba de portada](../../qa/mercado-v02054/portada.py) consulta los bits del punto de conexión de profundidad activo tras cada cambio de calidad. La [regresión de sombras](../../tests/mercado-menu.test.cjs) cubre incluso el caso en que coinciden las dimensiones de los dos búferes y el juego está en pausa.

El panel de inicio y sus botones se miden por separado del coste de dibujar la calle. La prueba de distribución usa el HTML y el CSS del juego, sin renderizar una partida por tamaño. La captura de portada sí incluye el juego, la interfaz y la cámara reales.

## Reproducción

Desde la raíz, con Node, Python, Playwright y Chromium instalados, ejecutar lo siguiente. Las notas de la tabla contienen las recetas específicas de Blender, audio y exportación.

```sh
python3 build.py --check
node --test tests/mercado-menu.test.cjs tests/mercado-lighting.test.cjs tests/mercado-frontages.test.cjs tests/lamp-daylight.test.cjs
node --test tests/sedan-lights.test.cjs tests/weight-shift.test.cjs tests/equipment-shells.test.cjs tests/audio.test.cjs
python3 tools/export_contact.py
python3 tests/contact_exports.test.py
python3 tests/sedan_export.test.py
salida="$(mktemp -d)"
DC_QA_BROWSER=/usr/bin/chromium python3 qa/mercado-v02054/portada.py "$salida" > "$salida/portada.json"
```

## Comprobaciones locales

El grupo de ocho archivos de Node de los dos comandos anteriores pasó sus 52 pruebas. Pasaron 128 pruebas de Python en 13 grupos, entre ellos compilación, integridad de las copias locales, informes y exportación. Ocho comprobaciones del ejecutor de QA agotaron su límite en la primera ejecución a prioridad reducida. Las 28 pasaron al repetir el grupo a prioridad normal con Python 3.13 y los límites originales. Los validadores de glTF no registraron errores ni advertencias en el sedán ni en el equipo. Las suites completas sobre el cambio se publican por revisión en [GitHub Actions](https://github.com/CripterHack/distrito-cero/actions).

## Límites

- En el primer plano de Nexo se ven las proporciones estilizadas del equipo. La diferencia de detalle entre ambos rostros y el contorno oscuro alrededor del cuello necesitan otra revisión.
- Las vistas de comparación usan cámaras y tiempos controlados en Chromium con SwiftShader. Quedan por medir la fluidez en GPU física, las aristas finas en movimiento, las escalas de pantalla y la latencia con periféricos reales.
- El GLB del sedán conserva la pose de reposo. Los cambios de luz, el seguimiento de la mirada y la síntesis de sonido dependen del motor. Los nuevos apoyos del equipo conservan la escala estilizada del modelo.
- Los sondeos de manos y ropa comprueban regiones y posturas específicas. Los contactos residuales del meñique, la oposición del pulgar y los cambios de equipo pesado siguen en [#6](https://github.com/CripterHack/distrito-cero/issues/6). La revisión del reparto en [#5](https://github.com/CripterHack/distrito-cero/issues/5) y la partida de 10–15 minutos en [#7](https://github.com/CripterHack/distrito-cero/issues/7) siguen abiertas.
