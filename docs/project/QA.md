# Mercado · v0.20.54

Reproducir [las cámaras](../../qa/mercado-v02054/README.md), [la escucha estéreo](../../specs/030-mercado-audiovisual/audio.md) y las pruebas de [movimiento](../../specs/030-mercado-audiovisual/movimiento.md) y [equipo](../../specs/030-mercado-audiovisual/equipo.md). Usar también la [receta de comprobación](../../specs/030-mercado-audiovisual/evidence.md) para portada, paleta, arquitectura y sedán.

Inspeccionar la profundidad de la escena en el framebuffer activo. Conserva 24 bits, con textura en alta y equilibrada y renderbuffer en económica. Confirmar la liberación al cambiar calidad y la restauración tras perder el contexto. Distinguir el coste en GPU de la simulación controlada en Chromium.

# Índice derecho · v0.20.53

Ejecutar `node --test tests/primary-index.test.cjs tests/longarm-families.test.cjs tests/finger-contact.test.cjs tests/thumb-contact.test.cjs`. Comprobar también los contactos de los [cargadores largos](../../specs/028-recarga-cargadores/README.md) y la [pistola](../../specs/026-contacto-manos/README.md).

Examinar el primer paso de la pulsación, la esquina del cargador durante el cierre y el retorno al cambiar de equipo. Separar la distancia de la yema al gatillo de la del resto del dedo a los demás sólidos. Comparar la recarga del revólver en guardia baja, a medio apuntar y apuntando por completo. Observar el contacto con el pecho al entrar y salir. Repetir en movimiento y con dos apariencias. [Procedimiento y evidencias](../../specs/029-indice-derecho/evidence.md) · [Galería](../../qa/index-v02053/README.md).

## Registro anterior

# Recarga de cinco equipos · v0.20.52

Ejecutar `node --test tests/long-magazine-*.test.cjs tests/reload-handoff.test.cjs tests/cross-family-handoff.test.cjs`. Seguir las [mediciones y escenas de la unidad 028](../../specs/028-recarga-cargadores/evidence.md). Repetir la aproximación y la retirada a velocidad normal y en cámara lenta. Distinguir la distancia de la yema, el mínimo de toda la mano y los cruces de triángulos con la ropa.

Probar la cancelación cuando el cargador está fuera y justo después de encajarlo. Hacer una segunda selección antes de que cambie el modelo visible. Confirmar que la munición no se transfiere al cancelar. Revisar las [tomas de perfil e inferiores](../../qa/reload-v02052/README.md) para valorar el apoyo del meñique.

## Registro anterior

# Manos y oculares · v0.20.51

Ejecutar `node --test tests/optics-*.test.cjs tests/longarm-families.test.cjs` y repetir los [controles de movimiento y de superficies](../../specs/027-movimiento-prismaticos/evidence.md). Separar el error perpendicular al eje óptico del espacio hacia delante. Distinguir la distancia de las yemas a los cilindros de los cruces de triángulos en Blender.

En la [galería](../../qa/optics-v02051/README.md), seguir el giro en los primeros pasos de la bajada de Nómada y la manga de Aurora al alzar en cuclillas. Comprobar la vista desde arriba además del perfil. Repetir a velocidad normal durante la marcha.

## Registro anterior

# Contacto de las manos · v0.20.50

Seguir las [regresiones, escenas de juego e informes de Blender](../../specs/026-contacto-manos/evidence.md). Comprobar las distancias por dedo, la retirada del pulgar y el cruce entre manos. Repetir las vistas de ambos perfiles al elevar los prismáticos. El primer paso al soltar y el ángulo de muñeca son medidas distintas.

## Registro anterior

# Equipo y continuidad de partida · v0.20.49

Ejecutar las [regresiones de equipo](../../specs/025-continuidad-equipo/evidence.md). Verificar los efectos de la pistola en la calle y con dos posiciones del muro. Durante la cancelación, tomar por separado el desplazamiento de la pieza, el error entre palma y ancla y la posición del personaje. Al bajar los prismáticos hay que controlar el ángulo de la muñeca y el giro del antebrazo.

Ejecutar `node --test tests/terminal-story-continuity.test.cjs` y repetir [la ruta y los guardados](../../specs/004-vertical-slice/continuidad.md) respetando los tiempos indicados. No generalizar la pérdida de la búsqueda a cualquier punto de guardado.

## Registro anterior

# Recarga de pistola · v0.20.48

Ejecutar `node --test tests/pistol-reload-clearance.test.cjs`. Comprobar las dos manos y el cargador en guardia baja, durante la extracción y al volver al agarre. Incluir el disparo y la transferencia de munición con el personaje en movimiento.

Repetir el [barrido de geometría](../../specs/024-recarga-pistola/geometria.md) y la [comparación de movimiento](../../specs/024-recarga-pistola/evidence.md). Revisar en la [galería](../../qa/reload-v02048/README.md) la abertura entre la cintura y la mano a mitad de la acción y el retorno de los dedos al arma. La cámara frontal sola puede ocultar el fallo.

## Registro anterior

# Manos y muñecas · v0.20.47

Volver a generar la mano desde el recorte, revisar geometría y articulación con los dos cargadores y verificar las dos exportaciones. Para distinguir una deformación de un cambio de gesto, comparar las matrices de los dedos y del resto del cuerpo por separado. Los resultados de v0.20.46 que medían los vértices de la antigua muñeca quedan como referencia histórica.

[Manos y muñecas](../../specs/023-manos-anatomicas/README.md) · [Pruebas](../../specs/023-manos-anatomicas/evidence.md) · [Comparación en el juego](../../qa/hands-v02047/README.md)

## Registro anterior

# Cuello y puños · v0.20.46

Ejecutar la [serie de poses y pruebas de geometría](../../specs/022-cuello-y-punos/evidence.md) con el HTML compilado. Revisar el borde posterior izquierdo al 2 % de la recarga y la base del pulgar junto a la boca de la manga. Distinguir los cruces entre caras de una misma prenda, los de la piel con el puño y el contacto con el equipo. Los resultados de la recarga no se extienden a la selección de otra arma. [Comparación en el motor](../../qa/collar-v02046/README.md).

## Registro anterior

# Mangas en movimiento · v0.20.45

La prueba de [Mangas en movimiento](../../specs/021-mangas-en-movimiento/README.md) captura las paletas del juego y usa Blender para medir los cruces de la cazadora. El ensayo de WebGL2 contrasta la posición de los vértices con la referencia de CPU. Revisar además la continuidad en el codo, el interior de la sisa y el costado en las cinco fases de la [galería](../../qa/sleeves-v02045/README.md). El barrido de volante sigue las dos correcciones de la prenda, antes y después del esqueleto.

## Registro anterior

# Hombros y cuello · v0.20.44

Ejecutar las pruebas de [Caída de los hombros](../../specs/020-caida-hombros/README.md) y cotejar originales y resultados de la [Comparación en WebGL2](../../qa/shoulders-v02044/README.md). El control de WebGL2 lee el búfer de la camisa y la cazadora. Compara posiciones y normales de los hombros con la referencia CPU. Revisar los dos extremos de complexión, la luz lateral, el cuello de frente y la curva exterior al volante. Mantener por separado el resultado del juego y el de la mezcla lineal en editores.

## Registro anterior

# Giro y zancada · v0.20.43

Ejecutar los barridos de [ropa en movimiento](../../specs/019-pliegues-en-movimiento/README.md) desde la raíz. El de la cazadora incluye ahora los cruces dentro de cada panel y las caras mixtas. Para comprobar el vaquero usar tanto `tests/check_player_hip.py` como `tests/check_player_jeans.py`. Contrastar los vértices del motor con `tests/player_shape_range.py` y mirar ambos tobillos durante la carrera en la [galería WebGL2](../../qa/steering-fit-v02043/README.md).

# Corte urbano · v0.20.42

Para repetir la flexión, ejecutar `blender -b -t 1 --python-exit-code 1 -P tests/check_player_jacket.py -- --sweep`. Compara 1.576 triángulos de manga con 3.514 de torso en once pasos de asiento y 201 valores de complexión. La prueba de Node incluye también el volante. `tests/player_shape_range.py` compara la posición de la tela de la cazadora y los vaqueros en GPU y CPU. La prueba de reflejo requiere la serie de PNG de la galería, sin recomprimir.

[Holgura del corte urbano](../../specs/018-holgura-urbana/README.md) · [Secuencia de asiento](../../qa/urban-fit-v02042/README.md).

# Ajuste de las prendas · v0.20.41

La prueba de costura central en Blender incluye las dos posturas que fallaban, 16 fases de carrera y diez pasos hacia el asiento. Pasan las 384 muestras directas de los dos cortes y el barrido de 12.864 casos en los 201 niveles de complexión. En Node se comprueban la posición de la cinturilla, el cierre, las uniones y el cruce de manga con costado en el urbano. En WebGL se leen los cinco búferes modificados y se compara la deformación de cadera con la referencia de CPU. Las capturas representan posturas preparadas con cámara controlada.

[Ajuste de las prendas](../../specs/017-ajuste-prendas/README.md) · [Comparación en movimiento](../../qa/garment-motion-v02041/README.md).

# Coherencia del jugador y el residente · v0.20.40

[Retratos y extremos en WebGL](../../qa/player-range-v02040/README.md) · [Contactos y GLB en Blender](../../qa/player-studio-v02040/README.md) · [Medidas, alcance y comandos](../../specs/016-coherencia-jugador/README.md).

La rama de vestuario del flujo de personajes comprueba la orientación de la cabeza en reposo, los recorridos de los controles en WebGL y la lectura de los perfiles guardados. Los controles de intersección se ejecutan aparte en Blender. En las 209 poses de cabeza ensayadas los casos con cruces pasan de 178 a cero. En los vaqueros quedan intersecciones durante la carrera y al sentarse.

La prueba de cuello de `continuity.test.cjs` antes exigía que el punto superior de 1,55 m coincidiera con el original con el control a cero. Ahora verifica la nueva unión de mandíbula y cuello, con la misma tolerancia. Comprueba también la zona a 1,50 m y que la coronilla, las manos y las suelas se mantengan fijas con el grosor a −100, 0 y +100.

La huella de reposo de las 29.016 esquinas de la cara cambió con los cinco ajustes. La captura actual de cuello exige la nueva huella. La anterior se admite para la lectura de referencias históricas, sujetas a las mismas comprobaciones de entradas y de shader. [La prueba de la franja del cuello](../../tests/collar_lod_qa.test.py) coteja los 611 triángulos con sus tres esquinas, centros, normales y áreas. Se mantienen idénticos.

# Rostro del residente a distancia · v0.20.39

En v0.20.38 había 896 triángulos desde la mandíbula hasta la coronilla en la malla cercana y 749 en la lejana. La prueba de igualdad falló al comparar esas cantidades. En v0.20.39 se comparan los 16 atributos por esquina de 1.002 triángulos en cada malla. El modelo lejano ocupa el 60,5 % de los triángulos del cercano. [Prueba de los búferes](../../tests/market-ped-asset.test.cjs).

Al trasladar la cabeza cercana aparecieron en las dos mallas diez intersecciones entre triángulos de la nuca. La revisión del modelo de partida localizó diez en la malla cercana y dos en la lejana. El original de autoría pasó ese control. Tras recuperar el pliegue, la región del cuello y la cabeza pasó tanto el control en reposo como las 129 fases de cada una de las seis acciones y de la transición entre marcha y carrera. Se comprueban en la misma ejecución las dos rodillas. [Prueba en Blender](../../tests/check_market_ped_knees.py) · [Comandos y referencia](../../specs/015-rostro-a-distancia/README.md).

La prueba WebGL registra los dibujos del residente durante el recorrido de ida y vuelta. El estudio de Blender contrasta las normales importadas, el encuadre de 85 mm, la silueta y la superficie sin texturas. El control del atlas mantiene la geometría cercana anterior y cambia la distribución de las islas de color para distinguir los efectos del empaquetado de los de la nuca. [Vista de calle](../../qa/market-face-lod-v02039/README.md) · [Retratos y mediciones](../../qa/portable-face-lod-v02039/README.md).

## Registro anterior

# Parpadeo del residente · v0.20.38

En v0.20.37 la mirada seguía a Aurora y el borde del párpado permanecía en su sitio. La nueva prueba de autoría falló al buscar el contorno de cierre en el atlas de esa versión. El exportador anterior también rechazó la opción `--blink`. La comprobación de autoría contrasta el trazado de los dos bordes con las aberturas del donante. [Prueba del atlas](../../tests/market_resident_eyes.test.py) · [Criterios para repetir las tomas](../../specs/014-parpadeo-del-residente/README.md).

## En la calle

La cámara óptica está a 0,84 m de la cara y captura 852 × 744 píxeles. En el control de v0.20.37, las tres fijaciones produjeron una diferencia de cero píxeles entre las muestras de apertura y cierre en ambos niveles de detalle.

En la malla cercana de la candidata, cambiar entre fijaciones opuestas con los ojos abiertos modifica 1.949 y 2.271 píxeles en las dos ventanas oculares del retrato frontal. Al cubrirse los iris, las dos fijaciones producen la misma imagen en todo el fotograma. [Comparación frontal en el juego](../../qa/market-resident-blink-v02038/README.md).

Con la cámara a 50° y luz rasante de 12°, cambian 5.173 píxeles entre la apertura y el cierre del ojo. Las tres fijaciones con los párpados cerrados coinciden en todo el fotograma. En la franja de piel que cubre el ojo, la luminancia subió de 1,93 en el primer ensayo a 30,26 sobre 255 bajo la misma luz. [Foto de perfil y mediciones en WebGL](../../qa/market-resident-blink-v02038/oblicua/README.md).

En la visita jugada de Aurora a 968 × 634, el cierre parcial del 46,32 % afectó a 13 píxeles de los ojos y el cierre completo a 18. En esos dos fotogramas, las zonas ajenas a los ojos coincidieron con la referencia de v0.20.37. La animación se comprueba a escala óptica en la secuencia frontal. [Recorrido jugable y lectura de la pausa](../../qa/market-blink-visit-v02038/README.md).

Al repetir la visita desde Pages apareció una diferencia de 39 píxeles sobre el asfalto y los coches del fondo. A los 6,500 segundos, volver a dibujar la misma escena hasta que se actualizara el mapa de sombras reprodujo esos 39 píxeles, con un cambio máximo de 4 sobre 255 por canal. Para comparar dos ejecuciones del mismo HTML, la prueba toma cada imagen con la sombra actualizada y el reloj de la simulación detenido en el instante de la muestra. [Reproducción y controles de los fotogramas](../../qa/market-blink-visit-v02038/README.md).

## En los modelos editables

En el primer ensayo de Blender, la sombra de la pestaña se extendía sobre el párpado superior al cerrarlo. La franja oscura del ojo izquierdo de la imagen pasó de 14 a 36 píxeles entre apertura y cierre. En los dos ojos, la zona desplegada dio luminancias de 12,0 y 23,6 sobre 255. Con las muestras de piel próximas a cada ojo, subieron a 77,1 y 81,2 en el mismo encuadre. [Primer ensayo en Blender](../../qa/portable-resident-blink-v02038/control-inicial.webp) · [Lecturas por ojo](../../qa/portable-resident-blink-v02038/control-inicial.json).

En la segunda exportación, el filtrado de la textura dejó ver una diagonal fina sobre el párpado derecho cerrado. Con tres texeles de relleno en el borde libre de la isla UV, la mayor caída de luminancia en la costura bajó de 45,23 a 1,79 sobre 255 en Blender. Ninguna de las 49 columnas de control de los dos modelos superó los 10 niveles. Al alternar el lado de la mirada con el ojo cerrado, el pigmento de ambas ventanas oculares produjo la misma imagen. [Comprobación del GLB y cámaras](../../qa/portable-resident-blink-v02038/README.md) · [Prueba de los texeles en el límite UV](../../tests/market_resident_blink.py).

En las tres direcciones de mirada con los ojos abiertos, los 148 segmentos binarios de cada GLB coincidieron con los de su equivalente de v0.20.37 en ambos niveles de detalle. La información de autoría añade la pose y el contorno del parpadeo. [Receta de exportación](../../assets/mercado-20261126/residente-de-calle.md).

## Recuperación de la textura

En Chromium se compararon los siete niveles del atlas WebGL con los de la entrega anterior. Cambió la zona que contiene las muestras de los párpados. El cuerpo y las dos regiones orbitales de control conservaron sus huellas en todos los niveles. Al perder y recuperar el contexto gráfico, se reconstruyeron las cuatro zonas de la textura con las huellas de la candidata. [Lecturas directas del atlas](../../specs/014-parpadeo-del-residente/atlas-webgl.json).

## Registro anterior

# La mirada del residente · v0.20.37

Se comparan el HTML publicado de v0.20.36 (`1058b164`) y el de v0.20.37, SHA-256 `e87299cfc5bf0effeeb7638abb680c325726017f9b3f04f2a26aed43356df547`. La primera candidata desplazaba pigmento sobre la sien del modelo lejano. El control de posición del jugador y la misma cámara permitieron distinguir el fallo en la malla de un cambio en la iluminación. [Primer control](../../qa/market-resident-gaze-v02037/control-inicial.webp) · [Comparación final en la calle](../../qa/market-resident-gaze-v02037/README.md).

La prueba de la primera malla falló al faltar 127 triángulos de las aberturas en el nivel cercano y 129 en el lejano. La geometría recupera los mismos 129 triángulos y sus UV originales en los dos ojos de ambos niveles de detalle. En la versión anterior quedaban dos de esos triángulos en el cercano y ninguno en el lejano. La receta conserva la topología del cuerpo. En el modelo lejano persiste un contacto entre dos caras detrás de la cabeza que ya existía en la malla anterior. [Mediciones de geometría](../../specs/013-mirada-del-residente/topologia.json) · [Pruebas de malla](../../tests/market-ped-asset.test.cjs).

La prueba de recuperación de contexto WebGL reconstruyó la textura del residente. Las huellas coincidieron en sus siete niveles tras volver al juego. [Lecturas de la GPU](../../specs/013-mirada-del-residente/atlas-webgl.json).

La exportación de GitHub Actions regenera la malla, valida los GLB neutros y los cuatro GLB con las miradas laterales horneadas. El cotejo contrasta el pigmento ocular y comprueba que las demás vistas de cada par de archivos son idénticas. La comparación en Blender utiliza el mismo encuadre y el pigmento de la fuente como referencia. [Modelos y comparación](../../qa/portable-resident-gaze-v02037/README.md) · [Visita con la partida de Aurora](../../qa/market-gaze-visit-v02037/README.md).

## Registro anterior

# Pliegues del vestuario · v0.20.36

El HTML de 13.537.085 bytes tiene SHA-256 `a6481a7358482ce4a3374e95aee6bc36a8d1b30cd6f469fa5b23f0dbf087e88b`. En el control WebGL se activa y desactiva el relieve para leer las posiciones en reposo de las mismas dos prendas. El percentil 90 de la rodilla alcanza 6,91 mm a la izquierda y 6,31 mm a la derecha. La prueba recorre también los anclajes, las normales y la orientación de todos los triángulos. [Mediciones por zona y procedimiento](../../specs/012-pliegues-del-vestuario/README.md).

Con la cámara frontal, en la muestra de codos el contraste de los pliegues pasa de 0,130 a 0,195. De lado pasa de 0,387 a 0,329 al romperse la banda horizontal. El control del centro de la chaqueta conserva sus 7.812 píxeles RGB y el encuadre separado del residente conserva sus 633.888. La luz y la pose son iguales para cada comparación. [Galería y método](../../qa/tailored-folds-v02036/README.md) · [Tintes, cortes y visita guardada](../../qa/aurora-wardrobe-v02036/README.md).

Otra prueba perdió y restauró el contexto WebGL de la sesión. Los búferes de la chaqueta (192.312 bytes) y del pantalón (215.268 bytes) recuperaron sus huellas y el botón de reanudación devolvió el control al juego. [Registro de ambos búferes](../../qa/tailored-folds-v02036/restauracion-webgl.json).

La prueba de autoría coteja las 48.078 esquinas de la chaqueta y las 53.817 del pantalón con los búferes que dibuja el juego. El GLB conserva los 33.965 triángulos de ambas prendas, sus pesos y sus UV. Las 33.868 caras que tenían área mantienen su orientación. Las otras 97 ya tenían área cero en v0.20.35 (44 en la chaqueta y 53 en el pantalón). En Aurora cambian los dos mapas de normales de la ropa. Los cuatro modelos editables pasan el validador de Khronos con cero errores y cero avisos. [Modelos editables y comprobación en Blender](../../qa/portable-tailoring-v02036/README.md) · [Control del exportador](../../tests/player_cloth_export.test.py) · [Integración del Mercado](https://github.com/CripterHack/distrito-cero/pull/78) · [Pruebas y revisión de v0.20.36](https://github.com/CripterHack/distrito-cero/pull/80).

### Tiempo de las pruebas de navegador

En la primera ejecución del PR #80, dos productores de pruebas de juego alcanzaron su límite de 1.800 s. `sight-base` registró 48 de 56 comprobaciones y `sight-revolver-reload` registró 38 de 48. Todas las comprobaciones registradas pasaron. El proceso se detuvo a mitad del siguiente caso en ambas máquinas. [Ejecución original](https://github.com/CripterHack/distrito-cero/actions/runs/47636308181).

La duración de este trabajo incluye el render, las capturas y la interacción con el navegador. En v0.20.35 el mismo grupo base terminó en 1.698 s en Azure y en 1.235 s en AWS. En los primeros 516 dibujos de dos trabajos de la misma región de Azure, el render acumuló 1.222 s en v0.20.35 y 1.448 s en v0.20.36. Se utilizaron máquinas distintas. [PR anterior](https://github.com/CripterHack/distrito-cero/actions/runs/47633668301) · [Push anterior](https://github.com/CripterHack/distrito-cero/actions/runs/47636272204).

## Registro anterior

# Cabello del reparto · v0.20.35

El HTML de 13.513.814 bytes tiene SHA-256 `63435dad94d36f9d26e546bd30638c9dde45ab66651a9e00546e554a25943246`. Los controles comparan el mismo perfil, la misma luz y la misma pose con y sin pelo en la acera del Mercado. En el estudio se importan los GLB y se comprueba la escena editable después de volver a abrirla. [Fotos de calle](../../qa/cast-hair-v02035/README.md) · [Volumen del corte lateral](../../qa/groom-volume-v02035/README.md) · [Movimiento y transiciones](../../qa/groom-motion-v02035/README.md) · [Coronillas en el estudio](../../qa/cast-crowns-v02035/README.md).

El bloque de lógica de CI completó 805 pruebas. La referencia de personaje completó 222 comprobaciones y ejercitó cuatro perfiles en quince fotogramas de WebGL. También se importaron las dos visitas originales del Mercado en un navegador local, se cerró el proceso y cada visita volvió a abrirse junto al residente con sus catorce campos de aspecto. Los cuatro GLB pasaron el validador de Khronos con cero errores y cero avisos. [Partidas del Mercado](../../specs/008-jugador-personalizable/README.md).

[Pruebas del juego y recuperación WebGL](https://github.com/CripterHack/distrito-cero/actions/runs/47082591964) · [Referencias del personaje y partidas guardadas](https://github.com/CripterHack/distrito-cero/actions/runs/47082591831) · [Exportación](https://github.com/CripterHack/distrito-cero/actions/runs/47082593013).

## Registro anterior

# Rostros de la calle y del estudio · v0.20.34

La galería sitúa al residente y al jugador en la misma acera con la cámara y las luces registradas para cada toma. Una segunda inspección usa los GLB en Blender. Se miden por separado la cobertura de la pupila y la fidelidad de la piel al original. [Fotos y criterios de comparación](../../specs/010-rostros-del-mercado/README.md) · [Pupilas en el renderizador](../../qa/player-pupil-v02034/README.md) · [Piel y normales](../../qa/player-skin-source/README.md).

El HTML de entrega tiene 13.505.320 bytes y SHA-256 `a7bb0a34aaac6556e9c5264a758a9d1fe0da1265e1da723972a5839abf34be35`. Pasaron 798 pruebas de Node, 222 comprobaciones de referencia de personaje y la importación y exportación de cuatro perfiles en quince fotogramas de WebGL. Se verificaron los cuatro GLB con Khronos. [Pruebas del juego](https://github.com/CripterHack/distrito-cero/actions/runs/46933508373) · [Referencia de personaje y partidas](https://github.com/CripterHack/distrito-cero/actions/runs/46933508687) · [Exportación](https://github.com/CripterHack/distrito-cero/actions/runs/46933508649).

Durante cinco poses de marcha a dos distancias se activó y desactivó el material de las cuencas. A 3,37 m se distinguen entre 202 y 229 píxeles de detalle por toma y a 24,35 m, entre 7 y 12. El cambio máximo fuera del rectángulo de la cabeza fue cero en todos los fotogramas. [Controles de la cabeza durante la marcha](../../qa/market-resident-eyes-v02034/marcha.json).

## Registro anterior

# Consistencia del reparto · v0.20.33

La revisión compara el mismo rostro en dos cámaras y dos luces, separando la contribución de iris y esclerótica mediante un segundo render de control. El residente se compara con sus mapas originales de 4K y el peatón nativo con el plano real de la acera durante quince muestras de marcha. [Párpado y mirada](../../qa/player-eye-contact/README.md) · [Materiales del residente](../../qa/market-resident-material-v02033/README.md) · [Apoyo del reparto](../../qa/native-crowd-ground/README.md).

# Jugador personalizable · v0.20.32

La prueba `tests/player_identity_browser.py` recorre el creador, la edición, la cancelación, el catálogo, la exportación y la reimportación mediante los controles de la versión jugable. La regresión verifica también una apariencia de versión 1 sin el campo de corte. `tests/player_tailoring.test.py` compara la respuesta de los tintes y el relieve de las prendas entalladas desde una cámara fija. El benchmark cervical mantiene el corte entallado para comparar la misma prenda entre versiones.

La geometría de iris, pupilas, párpados y cejas tiene regresiones independientes. Las mediciones del parpadeo separan el material ocular de la piel para determinar en qué fotograma se oculta la córnea. [Galería del parpadeo](../../qa/player-eye-fit/README.md) · [Criterios jugables](../../specs/008-jugador-personalizable/README.md).

El HTML de v0.20.32 se comparó con v0.20.31 usando 40 vistas comunes dentro de 91 capturas. En el plano frontal compartido permanecieron idénticos los píxeles del residente en su máscara. En primer plano, el escote de la camiseta del jugador todavía muestra facetas radiales. [Cartas de rostro, calle y marcha](../../qa/player-fidelity/README.md).

# Frenada del residente · v0.20.31

Los apoyos se comparan en el renderer de producción siguiendo por separado un vértice de talón y otro de puntera en las dos mallas de calle. La maniobra comprende los últimos centímetros de marcha, la llegada y la preparación de la media vuelta. [Especificación y evidencia](../../specs/007-mercado-braking/README.md).

# Media vuelta del Mercado · v0.20.30

La [especificación del giro](../../specs/006-mercado-turn/README.md) identifica los dos extremos de la acera, las fases de apoyo y la reacción al claxon. La comparación usa el calzado deformado en coordenadas de mundo.

# Personaje y parada del Mercado · v0.20.29

La [ficha del modelo de calle](../../assets/higgsfield-20261125/peaton-mercado.md) reproduce ambas mallas y las compara con el GLB. La [revisión de rodillas](../../qa/higgsfield-knee/README.md) evalúa las superficies al reproducir los ciclos. La [especificación de calle](../../specs/005-mercado-character/README.md) describe la ruta y los criterios en WebGL2.

# Escote de la chaqueta en LOD1 y LOD2 · v0.20.27

La ejecución de CI reutiliza las 42 capturas de `render_collar_lod.py` y añade `verify_neckline_detail.py`. La referencia externa v0.20.25 exige integridad de las 42 geometrías de cara y las doce imágenes y chaquetas LOD0. En los dos niveles reducidos se verifica la geometría compartida de la prenda y se cotejan todas las anclas contra su cobertura en la fuente. Las regresiones de buffers conservan los hashes de las demás partes en los tres niveles. Consultar los resultados, los límites y los comandos de reproducción en la [galería del escote](../../qa/neckline-detail-v02027/README.md) y la [comparación a distancia de juego](NECKLINE-DETAIL.md).

# Cobertura de chaqueta en LOD2 · v0.20.25

[Contrato y presupuesto](COLLAR-LOD.md). El productor
`tools/qa/render_collar_lod.py` usa el renderer y shader nativos: 42 capturas,
cuatro perfiles por tres poses en LOD0/1/2 y seis vistas de cuello/cuerpo con
luces neutra y lateral. Conserva una cohorte de 611 centroides de piel fuente
por IDs y coordenadas baricéntricas. Para cada condición fija la cobertura
LOD0/1 antes de evaluar LOD2 y registra también la pérdida respecto a LOD0.
No interpreta esas sondas como volumen de intersección o área visible exacta.

Con referencia externa exige además igualdad de la piel GPU en las 42 vistas,
LOD0/1 completos intactos y hashes verificables antes/después del análisis.
Sin referencia, CI declara LOD0/1 del mismo build y mantiene las regresiones
Node con hashes anteriores para las partes no modificadas. La recuperación
WebGL y la costura de nuca conservan sus productores separados.

El job de personajes añade el gate al final, sin nuevos runners, permisos ni
mayor timeout. Rechaza referencias vacías/inválidas, cohortes vacías y archivos
modificados durante el análisis. Las salidas existentes nunca se sobrescriben.

Resultado local: contrato **18/18**, 42 capturas con **173 guardas/110 criterios
geométricos** y comparación **304/304**. [Galería y hashes](../../qa/collar-lod-v02025/README.md).
Las 24 imágenes LOD0/1 y la piel de las 42 vistas coinciden con la referencia.
Se registran por separado 492 sondas desconocidas y cinco márgenes negativos
menores de 0,2 mm; la cobertura aprobada no declara cero intersecciones.

## Registro anterior

# Continuidad cervical LOD · v0.20.24

[Contrato y evidencia](LOD-SEAM-CONTINUITY.md). La regresión Node conserva la
salida histórica sin opción, comprueba controles negativos y prueba cuatro
perfiles con cinco poses DQ. El nuevo productor `tools/qa/render_lod_seam.py`
lee el VBO real y las posiciones GPU del vertex shader de producción: seis
vistas neutras LOD0/1/2 y diez poses cervicales preparadas. Reutiliza matriz,
stage y capturador de primeros planos, sin un segundo reductor.

CI añade el contrato Python y estas capturas al job de personajes existente,
sin nuevos runners ni mayor timeout. La aceptación exige cero bordes abiertos
posteriores, coincidencia de vértices deformados y un rayo exterior dentro de
la envolvente LOD0. `--reference` permite fijar esa envolvente a la baseline y
comparar los cuatro renders LOD0/1. Sin referencia, CI usa el LOD0 de su propio
build y lo declara. No cubre intersección de prenda, movimiento continuo ni FPS.

## Registro de QA anterior

# QA reproducible desde el repositorio

## Atlas facial nativo · 0.20.23

[Contrato y reproducción](NATIVE-FACE-ATLAS.md). El gate de autoría comprueba
el replay compacto y la exportación de mapas canónicos. La suite Node verifica
que LOD0/1/2 conserve posiciones, normales, articulaciones y pesos originales.
`tests/native_tangent_frame.test.py` ejecuta 14 cartas analíticas con la función
real del shader en WebGL2, con navegador configurable por `DC_QA_BROWSER`.

`tools/qa/render_native_neck.py` produce primeros planos controlados antes y
después. Incluye muestras con LOD1/2 forzado, explícitamente distintas de una
prueba de selección por distancia. Se conservan matriz, stage, cámaras,
guardas y hashes. Ninguna de estas capturas demuestra FPS de hardware físico.

## Escopeta / revólver · 0.20.22

El catálogo único conserva sus 24 secuencias previas y agrega las dos direcciones,
libres y desde recarga .46. **148 comprobaciones = 56+44+48**, 28 intercambios,
61 estados, 252 capturas de intercambio. Los productores y guardas no se duplican.
La partición base queda igual, las dos restantes reciben dos casos cada una.
Los tests de captura, selector congelado, retorno, caché, restore y prioridad usan
los helpers actuales. [Plan](../../specs/003-weapon-contact/plan-shotgun-revolver-handoff.md).
No confundir las pruebas dirigidas ni una sonda comparativa con la aceptación de
las particiones completas. Mantener todos los umbrales y límites existentes.


## Pistola ↔ escopeta · 0.20.21

[Plan](../../specs/003-weapon-contact/plan-pistol-shotgun-handoff.md).
El mismo productor mide la culata real de escopeta y su cargador visible, no la
etiqueta del arma lógica nueva. Se conservan los veinte casos anteriores y
se añaden cuatro: dos direcciones libres y dos desde recarga. Sin otro renderer,
resolución distinta, nuevas tolerancias, runners ni timeouts mayores.


## Variante de materiales básicos · 0.20.20

`node --test tests/basic-material-program.test.cjs` verifica los lotes estáticos,
la ruta general para datos mixtos/desconocidos/dinámicos/deformados, asignación
correcta de uniforms por programa, reflexión, orden y lifecycle del recurso
adicional. El shader especializado no autoriza omitir frames o geometría.
Las pruebas de navegador habituales siguen usando el renderer de producción.
[Diagnóstico y medición](SIGHT-CAPACITY.md). No cambiar comparaciones o umbrales
para que pase una variante. El CI y sus artefactos siguen siendo gates completos.

## Aceptación estricta de informes sight

El runner rechaza `comparisonOnly: true` aun cuando el productor retorna exit 0.
Cada partición sight exige `comparisonOnly: false`, su identidad exacta,
checks aprobados con nombres no vacíos y únicos, y las cinco guardas canónicas.
Base conserva esas guardas dentro de sus 48 checks y exige `guards: []`.
Las demás particiones exigen cinco guardas separadas aprobadas, sin ausencias,
duplicados, sustituciones o valores como 1/"true". No cuentan como checks nuevos.
`tools/qa/sight_contract.py` comparte sus nombres con el productor y el validador.

Regresión: `python3 tests/qa_runner.test.py`. Son procesos sintéticos que
escriben informes frescos para probar el gate, no capturas ni partidas del juego.
La suite crece de 15 a 26 métodos. Diez métodos nuevos detectaron 30 fallos de
aserción en la base. Tras el arreglo aprobaron 26/26. Un primer intento fue
interrumpido por el límite del contenedor; se conserva separado de las corridas
completas. No se elevó el timeout del productor o de los fixtures para ocultarlo.

Los tres informes originales del push #55, run 36451732544, pasan el contrato
reforzado: 94 checks y guardas completas. La repetición de su validación no es
una nueva ejecución de navegador. La CI del PR actual vuelve a ejecutar el
productor con sus parámetros intactos. [Plan](../../specs/001-reliability/plan-sight-evidence-gates.md).
Este control de esquema no protege contra un productor arbitrario que falsifique
resultados. Tampoco acredita hardware, arte o cobertura no medida.

## Caché canónica y cruces medidos actuales

`node --test tests/finger-cache-order.test.cjs` cubre 24 tests: seis parejas,
libres y desde recarga, dos configuraciones y procesos separados para caché
fría/inicializada. Exige perfiles y muestras idénticos, cuatro entradas de caché,
sin precalentar QA ni añadir una API pública de reset.

`tests/cross-family-handoff.test.cjs` barre 384 selecciones dirigidas en doce
sentidos con cuatro configuraciones y ocho estados. Mantiene congelación,
retorno/reselección, movimiento, prioridades, longitudes y partidas. La cohorte
de culata se conserva para cada ruta, no equivale a toda la malla ni CCD.
[Plan actual](../../specs/003-weapon-contact/plan-shotgun-revolver-handoff.md).

## Los tres productores locales de sight conservan 148 comprobaciones

| Selección | Checks | Contenido |
| :--- | ---: | :--- |
| `sight-base` | 56 | Sin cambios respecto a #60 |
| `sight-cross-family` | 44 | Los 36 anteriores y dos cambios libres escopeta/revólver |
| `sight-revolver-reload` | 48 | Los 38 anteriores y dos salidas de recarga escopeta/revólver |
| `sight` | 148 | Alias de las tres particiones, sin duplicarlas |

El catálogo único `tools/qa/sight_contract.py` contiene 28 intercambios ejecutados
por `tests/sidearm_sight_browser.py`. Conserva los 24 casos/130 checks anteriores,
su orden relativo dentro de cada partición, 61 estados/caso y resolución 820×680,
todas las imágenes, teclas y umbrales. `all` conserva el orden original y agrega
los cuatro casos nuevos. La distribución usa la capacidad observada, sin cambiar
las escenas ni asignarles una preparación más favorable.

GitHub Actions ejecuta cada una de las tres particiones de `sight` en dos trabajos. Los sufijos `-first` y `-second` seleccionan mitades consecutivas de la lista que recorre la suite pública. Cada intercambio conserva su orden, resolución de 820 × 680, 60 pasos a 60 Hz, capturas y límites de aceptación. El plazo por productor sigue siendo de 1.800 s.

| Suite pública | Intercambios por mitad | Comprobaciones por mitad |
| --- | --- | --- |
| `sight-base` | 4 + 4 | 40 + 16 |
| `sight-cross-family` | 5 + 5 | 22 + 22 |
| `sight-revolver-reload` | 5 + 5 | 23 + 25 |

`sight-base-first` incluye las acciones iniciales y las ocho poses de la suite base. Cada trabajo valida las cinco guardas del renderer, la interfaz, las entradas, el almacenamiento y los errores. La primera mitad de base cuenta las guardas dentro de sus 40 comprobaciones. Las demás las registran aparte. Cada productor verifica la interfaz después de su último intercambio. El ejecutor comprueba que el informe corresponde a las poses e intercambios de la mitad solicitada. Las tres suites completas, sus nombres y su selección con `--suite sight` siguen disponibles para trabajar en un solo equipo.

```sh
python3 tests/qa_runner.test.py
python3 tests/qa_selection.test.py
python3 tests/ci_workflow.test.py
xvfb-run -a python3 -m tools.qa.run --suite sight --headed --timeout 1800
```

1800 s/productor, 40 min/job y cinco jobs WebGL más core/HTTP, sin nuevo runner
ni permiso. El coste completo se consulta en la CI del HEAD. Los conteos no
anticipan una ejecución aprobada, FPS, aceptación artística o ahorro de cómputo.

## Historia y separación de evidencia

El timeout posterior a #49, run `36304175245`, queda fallido a 1800.008 s,
exit 124 y sólo 44 mensajes PASS. #50 lo resolvió repartiendo sus 58 checks,
y #52 añadió ocho. #52 está integrado y verificado en d25baff, pero sus
artefactos no son resultados de 0.20.18. Se necesitan los tres productores
actuales aprobados en el HEAD exacto. CI del PR y push se registran por
separado en el cierre vinculado desde [issue #6](https://github.com/CripterHack/distrito-cero/issues/6).

## Runner vigente (DC-001 / issue #2)

```sh
python3 -m tools.qa.run --suite handling
# Chromium instalado en una ruta explícita, con Xvfb en Linux:
xvfb-run -a python3 -m tools.qa.run --suite handling --browser /usr/bin/chromium --headed
# Las cinco suites de navegador heredadas, con sus aserciones conservadas:
xvfb-run -a python3 -m tools.qa.run --suite all --headed --timeout 600
python3 tests/qa_runner.test.py
```

Omitir `--browser` selecciona el Chromium instalado por Playwright. `--headed` utiliza un display existente o el proporcionado por `xvfb-run`; `--display` permite configurarlo explícitamente. No se instala ni se sustituye el navegador del sistema. Python 3.12, Node 22 y Playwright 1.57.0 son las versiones de referencia de CI, no dependencias para jugar.

El runner acepta `--root`, `--output`, `--browser`, `--origin`, `--headed`, `--display` y `--timeout`. La salida debe ser un directorio NUEVO bajo `<root>/artifacts/`. Rechaza rutas que escaparan mediante symlink, destinos existentes y suites de un modo de origen distinto. Cada ejecución genera un `runId` y usa una copia aislada sin los informes históricos. No modifica el checkout, sus partidas o `qa/v019/`.

`run.json` registra commit, hash del HTML, configuración, códigos de salida, duración y resultado por suite. Los logs se conservan incluso al fallar. El gate exige proceso satisfactorio, informe nuevo, número exacto de aserciones, cero fallos/errores/peticiones externas y el mismo HTML antes/después. Un timeout termina el grupo de procesos, incluido el navegador. Un JSON antiguo aprobado nunca sustituye una ejecución.

## Registro explícito de suites

| Suite | Comando original | Aserciones actuales |
| :--- | :--- | ---: |
| handling | contact_browser.py | 51 |
| arsenal | contact_arsenal.py | 78 |
| library | contact_library.py | 64 |
| campaign | contact_legacy.py | 52 |
| continuous | contact_continuous.py | 26 |

Estos casos usan `--origin fixture`: HTML inyectado y almacenamiento en memoria. La continua conserva RAF, renderer, cámara y simulación, pero también prepara posiciones iniciales. Las otras controlan keyframes para separar lógica y coste gráfico. **No son persistencia nativa ni un benchmark físico.** Las aserciones se conservaron al extraer la configuración de lanzamiento a `tests/qa_support.py`.

## Pruebas básicas

```sh
python3 build.py
node --test tests/*.test.cjs
python3 tools/export_contact.py
python3 tests/contact_exports.test.py
git diff --exit-code -- index.html assets/dc019-equipment.glb
```

En una feature con cambios de runtime, regenerar y versionar la salida revisada. La CI comprueba que el commit incluye el HTML correcto. No sumar recuentos de versiones viejas como resultados nuevos.

## Evidencia original y ejecución actual

`qa/v019/` y `SOURCE-MANIFEST.json` se mantienen como evidencia de la importación. Los auditores históricos que deducen la base del primer commit de Git no son gates universales de este repositorio. No ejecutar toda la colección de tests geométricos históricos con criterios contradictorios entre versiones.

La CI usa el mismo runner del desarrollador y publica sólo su directorio de artefactos. El número de tests no certifica anatomía, realismo, diversión, FPS ni cobertura completa del mundo abierto.

## Próximas puertas

Persistencia nativa HTTP con cierre/reapertura, dos pestañas, lifecycle WebGL, recursos bajo recorridos largos y dispositivos físicos. Cada una debe tener su propio informe y modo explícito. Un bloqueo de navegación del laboratorio se registra como bloqueo, no se elude ni se reemplaza con un fixture anunciado como nativo.

Referencias: documentación oficial de Playwright sobre BrowserType y persistent contexts, y MDN WebGL context lost/restored. Las pruebas de navegador pueden requerir herramientas de desarrollo instaladas; el juego no las requiere.

## Regresión de falanges

`python3 -m tools.qa.run --suite fingers` ejecuta 15 comprobaciones del renderer y produce 12 imágenes. El helper `tools/qa/finger_surfaces.js` no se incorpora al HTML. El modo fixture no demuestra persistencia nativa ni aprobación artística. Véase [alcance y límites](FINGER-CONTACTS.md).

## Regresión de oposición del pulgar

`--suite thumbs` produce quince checks y capturas en su directorio aislado. Utiliza proxies de arte y piel DQ del renderizador, con tiempo/cámara preparados y almacenamiento fixture. `tests/thumb-contact.test.cjs` añade once pruebas de contacto, envolvente digital, longitud, fases y no mutación. La CI ejecuta esta unidad junto a las falanges de PR #15, óptica y recuperación. No sustituye la suite `native --origin http`.

## Contacto entre manos

La suite `sidearms` añade veinte comprobaciones del renderer con seis poses de pistola/revólver, fases de recarga, selector y óptica. `tests/sidearm-support.test.cjs` contiene nueve pruebas. El helper usa piel real y envolventes segmentadas de la mano opuesta; no representa autocolisión completa. Al capturar comparaciones locales se mantiene un `report.json` por directorio, y sólo el harness escribe el informe canónico aislado.

## Superficie completa de la banda palma/pulgar

La suite `thenar` añade 15 comprobaciones gráficas y 11 capturas. `tests/thenar-surface.test.cjs` aporta nueve tests Node y `tests/thenar_contour.test.py` ocho de autoría. La cohorte permanece fija (806/803 puntos), independiente de los pesos. Regenerar con `tools/refine_thenar.py`, luego `build.py`; exigir `--check` en CI. Es una prueba gráfica con almacenamiento fixture, no persistencia nativa. Ver [alcance y límites](THENAR-SURFACE.md).

## Publicación vigente v0.20

`python3 build.py --check` verifica HTML y `build-info.json` sin escribir. `python3 tests/release_build.test.py` prueba identidad, build reproducible, cambios de fuentes, metadatos, plantillas inválidas y comprobación no mutante.

`python3 -m tools.qa.run --suite release --origin http` ejecuta 14 comprobaciones de versión visible/inmutable, huella, importación del JSON sintético v0.19, exportación y reapertura real. Usa almacenamiento nativo. `--suite all --origin http` incluye release, native y reload. La evidencia nueva de versión se escribe en `qa/v020/` de una copia aislada. Las suites anteriores conservan sus rutas dentro de copias efímeras con hash actual.

`thenar` aporta 15 comprobaciones gráficas/11 capturas, nueve tests Node y ocho Python de autoría. No elimina requisitos de palmas, falanges, oposición, ambas manos o recuperación. La procedencia del JSON antiguo está en `tests/fixtures/v019-slot-provenance.json`. No contiene datos personales.

## Parche 0.20.1: referencia ocular

La suite `sight` añade 24 comprobaciones de renderer, referencias oculares, alcance y transiciones, con almacenamiento fixture. `--suite all` en modo fixture incluye catorce suites; modo HTTP conserva `release`, `native` y `reload` sin mezclarlas. Las cifras de resultados deben leerse del run, no de esta lista. Ver [SIDEARM-SIGHT](SIDEARM-SIGHT.md).

Revisión PR #22: `tests/sidearm-draw-onset.test.cjs` incluye el fotograma inicial; `sight` suma 26 comprobaciones por los dos casos nuevos de inicio/fin de preparación visual. Los informes anteriores de 24 siguen siendo históricos.


## Recargas, pausa e inputs de navegador · #25

`xvfb-run -a python3 -m tools.qa.run --suite reload --origin http --headed --timeout 1800` ejecuta el [plan nativo](../../specs/003-weapon-contact/plan-native-reload.md). El contrato exige 31 checks: hash y Storage nativo, 21 checkpoints de rifle/revólver/escopeta, tres recargas por teclado con entrada retenida/nueva, dos cambios de equipo, cancelación Gauss, catálogo intacto y ausencia de errores/peticiones. Esta cifra describe cobertura requerida, no un resultado anticipado.

Se preparan mundo y temporizadores estando en pausa. Durante la observación se mantienen el RAF, el contador de frames, la simulación, los handlers UI, el renderer y Web Storage de producción. Los observadores de piezas y eventos sólo registran y delegan. La congelación debe coexistir con frames vivos y la reanudación debe transferir munición exactamente una vez. Los snapshots incluyen munición de todos los equipos y multiplicidad de piezas dibujadas.

`python3 tests/reload_contract.test.py` comprueba el validador con doce tests y controles negativos de reloj detenido, tiempo adelantado, inputs reactivados, piezas duplicadas, finalización repetida y munición incorrecta. `tests/qa_selection.test.py` impide ejecutar `reload` como fixture. La CI no retira las suites previas ni cambia permisos.

El informe nuevo es `reload.json`, con capturas y datos en `evidence/v020/reload/` del directorio de artefactos. No certifica persistencia tras reinicio (esa función sigue en `native`/`release`), Pointer Lock, inputs físicos, recorrido completo, autocolisión, calidad artística o GPU física. La ejecución HTTP local de esta unidad fue bloqueada con `ERR_BLOCKED_BY_ADMINISTRATOR`, sin sustituirla por HTML inyectado. Exigir el resultado y artefacto de GitHub Actions del HEAD exacto antes de integrar.


## Primer run HTTP de #26: presupuesto insuficiente

La CI [35425812835](https://github.com/CripterHack/distrito-cero/actions/runs/35425812835), HEAD `7bf024e`, aprobó `release` (14) y `native` (35). `reload` completó 27 de sus 31 checks sin una aserción fallida, pero el runner terminó el productor a los 900 s (`exitCode=124`). Las 25 capturas conservadas muestran avance secuencial de casos entre 06:11 y 06:24 UTC. No se declara aprobada esa ejecución ni se elimina su [artefacto fallido](https://github.com/CripterHack/distrito-cero/actions/runs/35425812835/artifacts/10579311131).

Se amplía el presupuesto de la suite a 1,800 s y el trabajo HTTP a 35 minutos. No cambian los 31 checks, temporizadores del juego, reglas, tolerancias, renderer, RAF, inputs o almacenamiento. El ajuste responde al tiempo observado de estos escenarios preparados, no es una corrección de gameplay ni una medición de GPU física.

Cada check guarda además `reload.progress.json` de forma atómica con snapshots y fecha de observación. Es un diario **in_progress**, nunca el informe final `reload.json` que exige el runner. Cuatro tests adicionales rechazan sobrescribir el informe canónico, borrar fallos, duplicar observaciones o modificar sus datos. `tests/reload_contract.test.py` suma 16 pruebas: doce del contrato y cuatro del diario. La aceptación exige una ejecución nueva completa del HEAD revisado.


## Auditor cooperativo de armas largas · #27

```sh
node --test tests/longarm-contact.test.cjs
python3 tests/longarm_gallery.test.py
xvfb-run -a python3 -m tools.qa.run --suite longarms --headed --timeout 600
```

`longarms` utiliza exclusivamente `--origin fixture`. Sus **24 checks** validan la medición y la captura, no la postura del juego. Produce 48 imágenes: cuatro poses, vista frontal y siete muestras del ciclo por cada familia. Registra además 72 poses numéricas de cuello/agachado/elevación y 60 pasos de simulación por familia. Sólo uno de cada diez pasos del ciclo se dibuja para la galería. No afirmar continuidad visual de cada fotograma.

`tools/qa/longarm_contact.js` consume la paleta dibujada, valida el ojo derivado de la malla, las miras de cada familia y la cara posterior de la culata. Los extremos de cada segmento del brazo se obtienen de matrices distintas. Trece pruebas Node incluyen controles negativos de paleta incompleta/no finita, geometría ausente o de otra familia, estiramiento, falsa alineación ocular, contactos no finitos y no mutación. Cuatro pruebas Python protegen etiquetas, rutas de imágenes y la separación entre una ejecución válida y la aceptación artística.

El informe canónico es `longarm-contact.json`. Galería, parámetros e imágenes se conservan bajo `evidence/v020/longarms/`, con `report.html` como entrada. El campo `screening.status` puede indicar `needs-coordination` aunque el proceso y los 24 checks aprueben. Es intencional: se ha medido válidamente un defecto pendiente. `artisticAcceptance` siempre es `false`. No usar este job para cerrar #6 ni presentar el contrafactual de traslación como una pose corregida.

El primer intento local sin ventana no pudo crear WebGL2 y terminó fallido sin checks. Se conservó su informe y se utilizó el modo headed/Xvfb ya existente en CI, sin variar umbrales o runtime. La primera ejecución headed aprobó los 24 checks en 116.661 s. Las repeticiones tienen su propio manifiesto y resultado. Esto no es persistencia nativa, rendimiento físico ni aceptación de la superficie del hombro. [Contrato, hallazgos y siguiente paso](LONGARM-CONTACT.md).

## Cambio entre armas cortas de 0.20.11

La suite `sight` pasa de 26 a 32 checks, conservando todos los anteriores y
agregando dos cambios por teclas reales de pistola ↔ revólver. Las secuencias
registran el inicio y 60 pasos, con nueve PNG por caso. Se comprueban palmas,
convergencia, selección y munición. [Contrato y límites](SIDEARM-HANDOFF.md).
El conteo esperado no equivale a ejecución aprobada: consultar el PR y sus
manifiestos propios. Las suites HTTP y los demás shards no se sustituyen.

## Salida de recarga de armas cortas · candidata 0.20.12

[SIDEARM-RELOAD-HANDOFF](SIDEARM-RELOAD-HANDOFF.md) conserva el contrato. Sight
pasa de 32 a 40 checks con dos cambios desde recarga, sin retirar los anteriores.
`reloadSwitchCases` incluye pieza, multiplicidad de modelo, targets y munición.
CI usa shards handoff/sight/graphics sin duplicados, fail-fast desactivado y
artefactos distintos. Presupuestos por suite: 1200/1800/900 s; cada job conserva
40 minutos. HTTP y permisos de lectura permanecen iguales. Los contratos
`ci_workflow.test.py` ejecutan la selección Bash normal/completa. Estas cifras
describen requisitos, no aprobación anticipada del nuevo HEAD.

## v0.20.13: primer cruce rifle ↔ pistola

[Contrato y evidencia dirigida](CROSS-FAMILY-HANDOFF.md).
`node --test tests/cross-family-handoff.test.cjs` agrega siete regresiones;
no reemplaza la suite Node completa. `sight` conserva 40 checks y suma 18:
cuatro secuencias con tecla real, antes/frame cero/60 pasos y nueve capturas
por secuencia. Campo `crossFamilyCases`, hashes de PNG y del HTML canónico.
Usa el mismo renderer y observador de culata, evaluando sólo el rifle visible.
Palmas/pieza <30 mm por paso; contactos <12 mm; matrices iniciales <1e-5;
superficies seleccionadas ≥−2 mm. Sin ampliar umbrales o presupuestos de CI.
Toda ejecución debe conservar su estado y SHA: timeout no es aprobación, CI
anterior no es evidencia nueva y software GPU no es rendimiento físico.
