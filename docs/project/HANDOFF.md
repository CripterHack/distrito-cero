# Continuación · v0.20.54 · El Mercado en movimiento

- Para #5, partir del [análisis del cuello urbano](../../qa/urban-neck-v02054/README.md) en el Mercado. En el frontal, separar las UV o retirar las ocho caras deja intactos los 148 píxeles de la franja central. Desactivar el contacto en el pase final aclara los 148. Conservar las caras y el atlas. El punto de la costura que sí cambia queda fuera de esa franja.
- Siguiente PR independiente de #5 · comprobar la continuidad del sombreado al pasar del frontal a la vista oblicua en movimiento. Fijar perfil, altura, distancia y luz. Comparar la franja con la piel contigua y con una sombra de control en la calle. Mantener abierta la revisión artística. Quedan sin medir los presupuestos de renderizado y física en hardware real.
- Conservar el reposo centrado durante la inspección de la ropa y la transferencia de peso en la calle. Al modificar la postura, comprobar la profundidad de la chaqueta y la piel en los [puntos originales del cuello](../../tests/benchmarks/neckline-pixels-v02025.json).
- Comparar [las escenas del Mercado](../../qa/mercado-v02054/README.md) con una partida en GPU física. Recorrer dos calles, alternar hora y lluvia e inspeccionar el borde de las barandillas y el brillo en suelo mojado al desplazar la cámara. Medir tiempos de fotograma y memoria por calidad. El modo económico conserva profundidad de 24 bits y omite el sombreado de contacto en pantalla.
- Extender la [comparación de piel y ropa a igual escala](../../qa/urban-neck-v02054/README.md#materiales-bajo-la-misma-luz) a otras complexiones y poses. Revisar el contorno oscuro en hombros y cuello y la línea del pelo. En el coche, revisar la transparencia de las ventanillas, la junta de la bisagra y los asientos con la puerta abierta.
- Repetir [el ciclo de carrera](../../specs/030-mercado-audiovisual/movimiento.md) con más combinaciones de talla y ropa. Revisar la salida del asiento y la transición de carrera a equipo pesado. En primeros planos, revisar dedos, mangas y guardamonte según el registro anterior. La prueba de [las piezas nuevas](../../specs/030-mercado-audiovisual/equipo.md) sólo cubre sus propias superficies.
- Comprobar el [mezclador](../../specs/030-mercado-audiovisual/audio.md) con altavoces pequeños y auriculares, también en mono. Priorizar la lectura de la sirena con lluvia y las indicaciones visuales para quien juega sin sonido.
- Para #7, cronometrar un encargo con conducción, pérdida de persecución, pausa y recuperación de una partida real. La portada y las comparaciones son preparación para esa prueba.

[Alcance y reproducción](../../specs/030-mercado-audiovisual/evidence.md) · [Plan de reversión](../../specs/030-mercado-audiovisual/plan.md)

## Registro anterior

# Continuación · v0.20.53 · Índice y pulgar derechos

- En las [pruebas de superficies](../../specs/029-indice-derecho/superficies.md), aislar el meñique derecho contra el cargador de pistola y el índice izquierdo contra el dedo medio derecho al empuñar el revólver. Conservar la separación del índice derecho durante el cambio tras disparar y al repetir la selección.
- Al recargar el revólver, separar el problema de los extremos del gesto del agarre central. Revisar la transición de la palma izquierda bajo el guardamonte y las dos manos contra la ropa en guardia baja. Conservar el apoyo de los dedos sobre el tambor. Al 13 y 52 %, observar de perfil los pliegues rígidos en el codo y la unión con el puño de la chamarra. El perfil también deja ver la separación entre las miras y el cuerpo del revólver.
- Revisar el [pulgar](../../specs/029-indice-derecho/pulgar.md) con más cuerpos, cámaras y distancias de dibujo. Comprobar en perfil y desde arriba si el pulgar puede oponerse al resto de dedos. En los primeros planos actuales queda del lado del índice. Medir también la separación al relieve superior de la empuñadura. El pulgar cambió de apoyo y el margen frente a la caja de las armas largas es pequeño.
- Repetir los [recorridos](../../specs/029-indice-derecho/marcha.md) con GPU física. Siguen pendientes el puño de Aurora contra Gauss y EMP y el apoyo izquierdo del fusil al finalizar la recarga. Mantener el control del cargador y la cintura al agacharse.

## Registro anterior

# Continuación · v0.20.52 · Mano izquierda y cargadores

- Revisar el [cruce con el puño izquierdo de Aurora](../../specs/028-recarga-cargadores/superficies.md). Comprobar los 22 casos nuevos de Gauss y EMP de pie. Conservar el apoyo de la palma y la flexión de los cinco dedos. Revisar el meñique al 98 % y el paso 100 del subfusil en cuclillas. Comprobar también la aproximación al cuerpo del equipo y los apoyos de la mano derecha.
- En las [transiciones en marcha](../../specs/028-recarga-cargadores/marcha.md), empezar por el cambio directo de Gauss o EMP a fusil durante la extracción. Aún carecen de transición visual. Comprobar primero los tiempos, los límites de alcance de los dos brazos y la selección repetida antes de extender el relevo animado.
- Conservar los controles de [pistola](../../specs/026-contacto-manos/evidence.md) y [prismáticos](../../specs/027-movimiento-prismaticos/evidence.md). Revisar todos los gestos a velocidad real en GPU física con más prendas y cuerpos.

## Registro anterior

# Continuación · v0.20.51 · Prismáticos

- En el [barrido de superficies](../../specs/027-movimiento-prismaticos/superficies.md), empezar por los pasos 75 y 76 de pie a +0,75 rad. Revisar los 139,67° de elevación del brazo y los 45,98 mm de recorrido de la muñeca derecha al soltar. En el extremo opuesto, revisar la flexión del codo. Mantener la separación con las cejas.
- Conservar las [diez yemas en movimiento](../../specs/027-movimiento-prismaticos/marcha.md) y la [retirada del pulgar en la recarga](../../specs/026-contacto-manos/cargador.md). Repetir al alternar entre objetos con otros cuerpos y prendas. Ampliar la revisión a los dedos sobre empuñaduras de otras familias.
- Comparar las [mismas cámaras](../../qa/optics-v02051/README.md) y evaluar el gesto a velocidad real en GPU física con ambos perfiles.

## Registro anterior

# Continuación · v0.20.50 · Manos y brazos

- Al ajustar las [yemas sobre el cargador](../../specs/026-contacto-manos/cargador.md), conservar la salida del pulgar al cambiar al revólver. Repetir además el [control entre manos](../../specs/026-contacto-manos/malla.md) al 97 % y en el paso 35 tras elegir el fusil. Comprobar por separado la caja del arma larga durante los pasos 28 a 54.
- Para suavizar los [brazos con prismáticos](../../specs/026-contacto-manos/brazos.md), empezar por el paso 76 del ciclo horizontal y los cinco primeros pasos en cuclillas. Verificar las diez yemas tras cambiar cualquier ángulo. Ajustar los oculares sin introducir de nuevo la pieza en la cara.
- Revisar marcha, cambios encadenados y combinaciones de prendas y complexiones. Conservar los ejemplos de las dos [galerías de referencia](../../specs/026-contacto-manos/evidence.md) para comparar la siguiente intervención.

## Registro anterior

# Continuación · v0.20.49 · Contactos y cambios de estado

- Para revisar el [retorno del cargador](../../qa/return-v02049/README.md), cancelar al 52 % y detenerse 17 pasos después del cambio a fusil. Mantener las pruebas de reselección y de alcance. El siguiente ensayo debe comparar las falanges con el cargador y el guardamanos del fusil durante el paso de un apoyo al otro.
- Para [los prismáticos](../../specs/025-continuidad-equipo/prismaticos.md), cotejar ambos ojos a inclinación neutra y en cuclillas. Persiste una separación lateral con el ocular, además de la diferencia en profundidad al agacharse. En la [comprobación del objetivo](../../specs/025-continuidad-equipo/prismaticos-adicional.md), medir a la vez el espacio entre dedos y tubo y la proyección de las yemas por delante de la lente. Revisar el cierre de cada dedo y el anclaje longitudinal sin volver a plegar la muñeca.
- La traza de la pistola se representa después de dibujar al personaje. El origen de simulación conserva las reglas de impacto. Al preparar nuevos planos de [obstrucción](../../qa/flash-v02049/README.md), medir las instancias después de sumar la altura del suelo. El brazo y la pistola siguen sin replegarse ante los dos paneles.
- La [prueba de Vértice](../../specs/004-vertical-slice/continuidad.md) ya compara el autoguardado y la copia manual después de reiniciar Chromium. Extender la comprobación en navegador al tramo entre la terminal y el muelle. Registrar el tiempo al huir y la alerta al llegar al muelle. La trayectoria aún debe probarse con personas y sin instrucciones de ruta.

[Especificación 025](../../specs/025-continuidad-equipo/README.md) · [Estado del encargo](../../specs/004-vertical-slice/spec.md)

## Registro anterior

# Continuación · v0.20.48 · Recarga de la pistola

Reproducir primero la [postura del 52 %](../../specs/024-recarga-pistola/evidence.md) y mirar de perfil la mano izquierda. Una mano totalmente dentro del pantalón puede pasar inadvertida si solo se buscan triángulos que se corten. Mantener las pruebas de puntos encerrados.

En [weapon-handling.js](../../src/weapon-handling.js), la pistola, sus anclas y el cargador comparten la elevación antes de resolver el alcance de los brazos. El origen de simulación se consulta con `shotOrigin`. Conservarlo al ajustar la presentación. Probar tanto la pistola recién seleccionada como el apuntado hacia abajo con complexión máxima.

En la prueba de guardia baja con la pistola lista y sin apuntar, la boca dibujada queda 146 mm por delante del inicio de la traza. El disparo conserva la comprobación de obstrucción. Revisar el destello y la traza junto a paredes antes de tocar los efectos.

Para continuar [#6](https://github.com/CripterHack/distrito-cero/issues/6), interrumpir la recarga durante la extracción, cambiar de familia y volver a la pistola. Comparar la última pose antes del cambio y la primera después. Revisar también el pulgar y el meñique con el fusil y las muñecas al bajar los prismáticos.

## Registro anterior

# Continuación · v0.20.47 · Manos y muñecas

Para modificar la mano, partir del [recorte HM08](../../assets/anatomy-source/hands.md). El ajuste de volumen de muñeca de v0.20.46 ya no se aplica a la malla. Los controles de contacto tienen que leer la misma piel que se dibuja. En el nivel cercano se comparte la geometría entre el jugador y los peatones genéricos.

En el corte entallado, la pieza de ribete se almacena en `pants`. Al modificar el giro de la muñeca hay que comprobar ambas capas de tela en `tests/fitted-wrist.test.cjs` y las tres tomas de Aurora. El [ensayo con las dos capas](../../specs/023-manos-anatomicas/punos.md) localiza contactos residuales de tela en el borde del ribete con complexiones altas.

El siguiente caso de [DC-005](https://github.com/CripterHack/distrito-cero/issues/5) es el giro extremo al utilizar prismáticos. Comprobar también el [cambio del fusil a la pistola](../../specs/022-cuello-y-punos/cambio.json) y el contacto con las superficies de los objetos. El barrido de cada mano por separado no descarta cruces con la otra.

[Manos y muñecas](../../specs/023-manos-anatomicas/README.md) · [Pruebas](../../specs/023-manos-anatomicas/evidence.md) · [Comparación en el juego](../../qa/hands-v02047/README.md)

## Registro anterior

# Continuación · v0.20.46 · Cuello y puños

El inicio de recarga de Nómada queda incluido en la regresión de la cazadora con la opción `--nomada`. Las 40 fases de pie y las 40 en cuclillas se comprobaron por separado. Mantener los ensayos de cuello, muñeca, sisa, volante y asiento. Las correcciones en reposo se exportan con los modelos. Las de las mangas durante la animación siguen dependiendo del motor.

Para continuar [DC-005](https://github.com/CripterHack/distrito-cero/issues/5), reproducir el [cambio de fusil a pistola](../../specs/022-cuello-y-punos/cambio.json). Comprobar primero la posición de la muñeca derecha respecto al panel delantero en guardia baja. Seguir el codo y el arma al soltar el apuntado y al interrumpir la recarga. Conservar el contacto con la empuñadura y comprobar por separado la palma contra la tela. Revisar además el volante al pasar por el centro, el cambio de detalle en la calle y el rendimiento en hardware de referencia.

[Cuello y puños](../../specs/022-cuello-y-punos/README.md) · [Comparación en el motor](../../qa/collar-v02046/README.md)

## Registro anterior

# Continuación · v0.20.45 · Mangas en movimiento

Para continuar DC-005, localizar primero el [par de caras del cuello de Nómada](../../specs/021-mangas-en-movimiento/nomada.json) que se cruzan al 2 % de la recarga con el perfil de fábrica. Revisar la manga durante el cambio de equipo y la recarga en cuclillas, además del contacto de las manos con el volante al pasar por el centro. Distinguir los cruces internos de la prenda del contacto con el cuerpo y con objetos. El barrido del fusil cubre muestras determinadas de la acción. Faltan la revisión libre en GPU física, el cambio de detalle de los residentes y la aceptación artística del conjunto.

Usar las pruebas de pose y de WebGL2 de esta versión. Conservar las de asiento, volante, cuello, tiro y rodilla. Para editar los GLB tener en cuenta que la corrección posterior a la animación pertenece al motor. Las observaciones sobre mezcla lineal del pantalón de Aurora de v0.20.44 siguen vigentes.

[Mangas en movimiento](../../specs/021-mangas-en-movimiento/README.md) · [Sisa y codo en WebGL2](../../qa/sleeves-v02045/README.md)

## Registro anterior

# Continuación · v0.20.44 · Ajuste de la cazadora

Para continuar DC-005, empezar por la sisa al apuntar y recargar. Reproducir las dos poses con equipo y comparar con el residente bajo la misma iluminación. En el perfil ancho aún se percibe una arista exterior y una sombra marcada bajo el brazo. Comprobar también el giro más amplio con cuello y complexión en sus extremos. No trasladar al juego los resultados de un visor glTF con mezcla lineal.

Conservar el barrido de 22 poses de la cazadora, la prueba en ambos sentidos del giro cervical y la de la fase 38 de 48 de carrera en el corte entallado. La galería incluye vistas de calle y volante. Sigue pendiente la prueba libre en GPU física.

[Caída de los hombros](../../specs/020-caida-hombros/README.md) · [Comparación en WebGL2](../../qa/shoulders-v02044/README.md)

## Registro anterior

# Continuación · v0.20.43 · Pliegues en movimiento

En el corte urbano, conservar el barrido completo de sisa y codo al volante. La holgura del costado al sentarse con manos libres sigue siendo exclusiva del motor. La arista del hombro y los reflejos sobre la sisa aún se marcan en los acercamientos de perfil. Revisar el contorno y las normales bajo luz de calle antes de modificar el material compartido.

En el corte entallado revisar a continuación el pliegue superior entre el muslo elevado y el bajo de la prenda de punto. Comparar carrera y cuclillas de perfil y desde atrás. Distinguir el contacto entre prendas de un cruce dentro del propio pantalón.

Para [DC-005](https://github.com/CripterHack/distrito-cero/issues/5) queda la revisión de las doce poses junto al residente con luz de calle y medir el coste en GPU física. Incluir el cambio de detalle de los peatones nativos que comparten el pantalón entallado.

[Pliegues en movimiento](../../specs/019-pliegues-en-movimiento/README.md) · [Giro y zancada](../../qa/steering-fit-v02043/README.md)

## Registro anterior

# Continuación · v0.20.42 · Pliegues en flexión

En Nómada, la prueba de manga y costado cubre los paneles separados por articulación dominante. Revisar ahora las caras mixtas de la sisa y la parte interior de la manga al girar el volante a ambos topes. Usar la posición del asiento con y sin objetivos de mano. La corrección de holgura se reserva a la segunda postura. Comprobar por separado el contacto que persiste en la cadera derecha del vaquero con deformación lineal en visores glTF. El juego usa cuaterniones duales.

En Aurora siguen pendientes la silueta de la rodilla y el pliegue junto al muslo elevado en carrera y cuclillas con complexión −100 y +100. Conservar la continuidad entre el cierre y el bajo de punto.

[Holgura del corte urbano](../../specs/018-holgura-urbana/README.md) · [Secuencia de asiento](../../qa/urban-fit-v02042/README.md). [DC-005](https://github.com/CripterHack/distrito-cero/issues/5) sigue abierto para la revisión artística y las medidas en GPU física.

## Registro anterior

# Continuación · v0.20.41 · La ropa en movimiento

Repetir primero la flexión con Nómada en complexión +100. En el asiento, el recuento de cruces entre manga y costado baja de 189 a 103. En el lateral izquierdo del vaquero quedan contactos fuera de la costura central, cerca de X = −0,19 m en reposo. En la vista posterior del urbano comprobar también la línea clara bajo la cazadora. Mantener los puños y las costuras compartidas al revisar el apoyo de la axila.

En Aurora repetir carrera y cuclillas a −100 y +100. Revisar la silueta de la rodilla y el pliegue junto al muslo elevado. El bajo entallado y las piezas de la cremallera deben seguir la misma curva. Para cambiar la altura de la banda de punto, cotejar la malla y la función `playerJacket` bajo la misma luz.

[Ajuste de las prendas](../../specs/017-ajuste-prendas/README.md) · [Comparación en movimiento](../../qa/garment-motion-v02041/README.md). [DC-005](https://github.com/CripterHack/distrito-cero/issues/5) continúa con revisión artística y medidas en GPU física.

## Registro anterior

# Continuación · v0.20.40 · Consistencia del reparto

La prioridad es conservar la identidad del jugador en todo el recorrido de los controles. Para repetir las pruebas, partir de [la especificación de la cara y el cuerpo](../../specs/016-coherencia-jugador/README.md). Comparar las vistas [en el juego](../../qa/player-range-v02040/README.md) y [en Blender](../../qa/player-studio-v02040/README.md) antes de ajustar la forma o la respuesta de la piel. Mantener el mismo encuadre, luz, pose y fase de parpadeo.

En la revisión del rostro, comparar primero Ébano en los dos extremos del cuello con la cámara de perfil y luz rasante. La esclerótica destaca y el perfil en sombra pierde detalle. En Nómada y Aurora aún se repiten el dibujo de cejas y los detalles de la piel. Verificar cualquier cambio con los ocho tonos y las mismas fases de parpadeo.

El siguiente caso reproducible del vestuario está en los vaqueros. Con complexión máxima, el urbano aún presenta 10 pares de triángulos en contacto en la muestra de carrera y 26 al sentarse. El entallado presenta 6 al sentarse. Usar `tests/check_player_jeans.py` para aislar la flexión de la cadera y mantener la cinturilla en su sitio. Revisar también la línea de la frente y el lagrimal del residente con luz lateral y la banda de la rodilla de Aurora. [DC-005](https://github.com/CripterHack/distrito-cero/issues/5) continúa abierto para revisión de arte, procedencia y coste en GPU física.

## Registro anterior

# Continuación · v0.20.39 · Rostro a distancia

Para comprobar la identidad del residente, usa las vistas frontal, de tres cuartos y de perfil y el recorrido de cámara entre 12,6 y 19,4 m. Las dos mallas llevan la cabeza cercana con una corrección en la nuca. En la vista posterior, la chaqueta cubre parte de esa unión. La prueba geométrica recorre el cuello y los hombros en reposo y movimiento. [Capturas en WebGL](../../qa/market-face-lod-v02039/README.md) · [Geometría y reproducción](../../specs/015-rostro-a-distancia/README.md).

En la cara queda una línea fina en el eje de la frente y la nariz que también se veía en la malla cercana de v0.20.38. El siguiente control puede comparar la iluminación del rostro con y sin el mapa de normales en la misma pose, junto con el pigmento y la superficie en arcilla. En el ojo sigue pendiente el relieve del lagrimal durante el parpadeo. En Aurora queda la banda de la rodilla flexionada. [Estudio de Blender](../../qa/portable-face-lod-v02039/README.md) · [Luz rasante](../../qa/market-resident-blink-v02038/oblicua/README.md) · [Flexión de la rodilla](../../qa/tailored-folds-v02036/README.md).

El issue #5 sigue abierto para la revisión artística, la procedencia global del reparto y la medición en GPU física. [Seguimiento](https://github.com/CripterHack/distrito-cero/issues/5).

## Registro anterior

# Continuación · v0.20.38 · Párpados del residente

Para repetir el encuentro, importa la visita de Aurora, pasa por delante del residente y observa un ciclo de cierre y apertura. Para examinar el recorrido del borde de las pestañas, usa las posiciones de cámara de la revisión ocular y compara los dos niveles de detalle. [Criterios y referencia](../../specs/014-parpadeo-del-residente/README.md) · [Modelos editables](../../assets/mercado-20261126/residente-de-calle.md).

En el primer plano frontal, el ojo derecho de la imagen conserva un gradiente vertical de pigmento. Al mirar de tres cuartos también se distingue la cresta junto al lagrimal. El cierre desplaza el pigmento sobre la malla, con la silueta y las normales en reposo. Para juzgar cuánto volumen necesita el párpado, comparar el perfil y la vista de tres cuartos con luz rasante en apertura y cierre. [Cierre con luz rasante](../../qa/market-resident-blink-v02038/oblicua/rasante.webp) · [Cámara y secuencia de la calle](../../qa/market-resident-blink-v02038/README.md).

En el retrato de estudio a 85 mm, la malla lejana presenta facetas en la sien y la mejilla, y una arista vertical en el centro de la cara. El recorte de 500 × 275 píxeles con los ojos abiertos coincide con el de v0.20.37 en cada nivel de detalle. Al revisar las normales o la simplificación facial, repetir ese encuadre ampliado y la distancia en la que el juego selecciona normalmente la malla lejana. [Estudio de Blender](../../qa/portable-resident-blink-v02038/README.md) · [Comparación del retrato abierto](../../qa/portable-resident-blink-v02038/retrato-abierto.json).

La rodilla flexionada de Aurora conserva una banda longitudinal que se aprecia en el corte entallado. La secuencia de cinco flexiones ya registra la vista de perfil y el control con la sombra desactivada. Es la referencia para revisar la malla y las normales de la prenda en esa pose. En el issue #5 siguen pendientes la aceptación artística del reparto, la revisión de procedencia y la medición de tiempos de fotograma en una GPU física. [Comparación de la rodilla](../../qa/tailored-folds-v02036/README.md) · [Seguimiento del reparto](https://github.com/CripterHack/distrito-cero/issues/5).

## Registro anterior

# Continuación · v0.20.37 · Encuentro en el Mercado

El residente se orienta hacia la posición del jugador cercano con una excursión horizontal limitada de los iris. Para repetir el encuentro, usa la partida de Aurora y pasa por ambos lados del residente. Los parches frontales, su escala y el pigmento proceden de la misma cara 4K. [Visita y criterios](../../specs/013-mirada-del-residente/README.md) · [Autoría editable](../../assets/mercado-20261126/residente-de-calle.md).

La siguiente revisión facial debe estudiar el párpado superior, el borde de las pestañas y la oclusión del iris durante el parpadeo del residente. Conviene mantener las mismas cámaras para cotejar ambos LOD y comprobar el rostro en reposo. También queda la franja longitudinal en la rodilla flexionada de Aurora. El issue #5 conserva la aceptación artística, la revisión global de procedencia y el coste en GPU física. [Rodilla y controles](../../qa/tailored-folds-v02036/README.md) · [Seguimiento del reparto](https://github.com/CripterHack/distrito-cero/issues/5).

## Registro anterior

# Continuación · v0.20.36 · Vestuario del Mercado

La visita de Aurora sitúa el corte entallado junto al civil que sirvió de referencia. Los pliegues de codos y hombros se distinguen en la cámara frontal y en la lateral. El volumen de la parte superior de la manga se redujo tras comparar la primera propuesta con el perfil de v0.20.35. En las cinco posiciones de agachamiento se puede seguir la pierna y observar la rótula a contraluz. [Cámaras de calle y flexión](../../qa/tailored-folds-v02036/README.md) · [Reabrir el aspecto guardado](../../qa/aurora-wardrobe-v02036/README.md).

En el primer plano extremo sobreviven unas bandas angulosas sobre la rótula flexionada. También aparecen en v0.20.35 al desactivar la sombra proyectada. La misma cámara permite revisar la malla doblada y sus normales. [Comparación y control](../../qa/tailored-folds-v02036/README.md).

La mirada del residente sigue pintada en la textura de la cabeza. Para trabajarla, partir de los dos modelos de calle y comprobar en la misma cámara el iris en reposo y al girar la cabeza. La aceptación artística del reparto y el coste en una GPU física siguen pendientes en el issue #5. [Referencia de los ojos](../../qa/market-resident-eyes-v02034/README.md) · [Issue #5 y registro de integración](https://github.com/CripterHack/distrito-cero/issues/5).

## Registro anterior

# Continuación · v0.20.35 · refs #5

Nómada y Aurora se pueden examinar desde arriba en el estudio y en las capturas de calle. El remolino está cerrado, el pelo sobre la oreja tiene una transición más corta hacia la piel y al contraer el corte lateral se conserva la cobertura de la sien. En el primer plano extremo aún se aprecia algo de punteado sobre la oreja y una implantación frontal densa. [Coronilla y sien](../../specs/011-coronilla-y-mechones/README.md).

En el plano de cuerpo entero, la chaqueta y el pantalón entallados de Aurora se ven más lisos que las prendas del residente. Conviene comparar los pliegues de hombros, codos y rodillas en ese mismo encuadre al revisar el vestuario. [Estudio del reparto](../../qa/cast-crowns-v02035/README.md).

Al alternar los retratos se aprecia la mirada fija del civil de Higgsfield. El iris del civil forma parte de la cabeza y de su textura 4K. Para incorporar movimiento conviene partir de los acercamientos ópticos de las cuencas y conservar los dos niveles de detalle y las seis acciones. Siguen pendientes la revisión artística del reparto y las medidas de rendimiento en GPU física. [Ojos del residente](../../qa/market-resident-eyes-v02034/README.md).

## Registro anterior

# Continuación · v0.20.34 · refs #5

Los dos perfiles jugables y el residente se pueden comparar en la misma acera de día, con luz rasante y de noche. El jugador recupera piel y cejas con variación visible, y el iris queda más descubierto al sol. En el residente se distingue el iris que quedaba en sombra y desaparece el reflejo triangular del lagrimal a distancia de retrato. En el acercamiento óptico queda un punto claro pequeño. [Cámaras y galería](../../qa/cast-faces-v02034/README.md) · [Mediciones del residente](../../qa/market-resident-eyes-v02034/README.md).

La siguiente revisión visual puede trabajar con la escena de estudio a 85 mm. Las cuencas del residente siguen siendo más profundas y su mirada está pintada en la cabeza. En el jugador, algunos mechones de la coronilla se leen como láminas en primer plano. Las cejas y la raíz ya conservan su cobertura al importar los modelos en Blender. En los GLB del jugador la pupila corresponde a la iluminación intermedia del juego. Quedan la revisión artística del reparto y la medición en GPU física. [Comparación en Blender](../../qa/cast-portraits-v02034/README.md) · [Modelos, cámaras y reproducción](../../assets/mercado-20261126/residente-de-calle.md).

## Registro anterior

# Continuación · v0.20.33 · refs #5

La sombra de contacto del párpado del jugador responde al cierre y a la dirección de la mirada. Los controles de color y las capturas muestran qué detalle conserva el iris. En el residente, parte de la oscuridad alrededor de los ojos sigue presente en el pigmento original de Higgsfield. La siguiente revisión de rostro puede comparar ese pigmento bajo luz directa, rasante y difusa antes de retocar la cuenca. En el reparto nativo, repetir el apoyo del pie en bordillos y desniveles cuando se amplíen las superficies de la ciudad. Quedan la revisión artística de los personajes y medir tiempos de fotograma en una GPU física. [Criterios del reparto](../../specs/009-coherencia-personajes/README.md).

Al abrir el reparto en Blender, los rostros de los dos jugadores siguen teniendo menos contraste que el civil del Mercado. La compresión de los tonos más claros en la exportación de Aurora recupera la variación del pigmento de su cara. Para una siguiente revisión de dirección artística, conviene encuadrar mejillas, cejas y párpados a la misma distancia en la calle y en el estudio. [Retratos del juego bajo tres luces](../../qa/cast-lighting-v02033/README.md).

## Registro anterior

# Continuación · v0.20.32 · refs #5

Comparar al jugador con el residente en la marquesina del Mercado. En el creador, alternar el corte, un tinte claro y otro oscuro. Revisar el escote y las muñecas en movimiento, especialmente con cuello ancho y en primer plano. Quedan la aprobación visual de la pareja y el perfilado en una GPU física, incluido el coste de los tres mapas de ropa de 1024 × 1024. [Escenarios de revisión](../../specs/008-jugador-personalizable/README.md).

En el frontal del perfil Ébano se ven dos franjas claras de esclerótica a los lados de cada iris. Bajo la ceja del residente se aprecia una sombra más profunda. La siguiente intervención de rostro debe comparar el párpado superior y el blanco del ojo bajo la misma luz de calle, con la mirada al frente y durante el parpadeo.

## Registro anterior

# Continuación · v0.20.31 · refs #5

Para ver el último paso, seguir al residente entre la marquesina y la esquina del Mercado. Comprobar talón y puntera en ambos sentidos. Si el personaje se calma a menos de 16,53 cm de la esquina, queda por diseñar una transición específica desde carrera. En la siguiente revisión artística del personaje, inspeccionar las separaciones de los dedos en primer plano. La transición de las mallas de personajes y escaparates sigue pendiente de perfilado en una GPU física. [Frenada y evidencia](../../specs/007-mercado-braking/README.md).

## Registro anterior

# Continuación · v0.20.30 · refs #5

Para revisar la media vuelta, seguir al residente de chaqueta entre la marquesina del Mercado y la esquina, en X = 155,5 y Z = 130–149. Observar los apoyos a ambas distancias de juego y tocar el claxon durante un cambio de dirección. Durante el medio segundo de frenado previo, el centro de la suela cercana al suelo todavía avanza hasta 5,6 cm al pasar de marcha a reposo. El siguiente ajuste de animación es hacer coincidir el último paso con la llegada, fijar talón o puntera hasta transferir el peso y medir ambos puntos por separado. También queda la lectura de los dedos en primer plano. Sigue pendiente medir los dos niveles de detalle en una GPU física antes de ampliar el reparto. [Criterios, capturas y reproducción](../../specs/006-mercado-turn/README.md).

## Registro anterior

# Continuación · v0.20.29 · refs #5

Revisar al residente en la acera del Mercado, a pie y desde un vehículo. Para la aprobación artística quedan la lectura de las manos de cerca y el contacto del calzado al girar en el extremo del recorrido. Medir el coste de ambas mallas y su transición en GPU física antes de extender este recurso al reparto. La corrección del apoyo para el jugador reutiliza las superficies del sector. La comparación de la misma pose junto al bordillo pasa de 13,5 cm de penetración a contacto con el plano de 0,150 m. La aproximación entrega el apoyo al marco del coche antes del contacto con la manilla. Revisar con animación continua el reparto de peso entre pies al girar en el extremo de la acera. [Recorrido, pruebas y presupuesto](../../specs/005-mercado-character/README.md).

## Registro anterior

# Continuación · v0.20.28 · Barrio del Mercado

Probar el recorrido entre el marcador del Taller del Mercado y la parada situada al oeste, la entrada al sedán y las vitrinas desde las dos aceras. El rig de 49 huesos del GLB de Higgsfield se puede revisar en Blender antes de integrar vestuario y apariencias en el reparto jugable. Quedan la aceptación artística del conjunto y el perfilado en GPU física. [Reproducción de la entrega](../../specs/mercado-3d/README.md).

## Registro anterior

# Continuación · v0.20.27 · refs #5

La inserción de la chaqueta recupera sus caras fuente en los dos niveles reducidos de personaje. Revisar los pares del [contrato del escote](NECKLINE-DETAIL.md), incluidos los rayos del borde lateral y las vistas a distancia de juego. Para continuar, medir la transición del reparto en movimiento sobre hardware físico y revisar las regiones donde la piel reducida aún difiere de la superficie fuente. Mantener los controles de las caras y de la abertura del escote al modificar peinados o prendas.

## Arquitectura de calle · M4

En las manzanas urbanas con dos frentes viarios hay nuevos escaparates de esquina. El recorrido del inicio (semilla 1337) permite revisar el acceso, el fondo de exposición y el lateral. Consultar la [comparativa sobre el renderer nativo](../../qa/street-corner-architecture/README.md) para reproducirla y medir el coste al cambiar la densidad.

## Registro anterior

# Continuación tras el merge de v0.20.25 · refs #5

`master` incorporó #63, #64 y #65 en `ba9997df`. Consultar la [revisión en la cámara de calle](../../qa/collar-street-v02025/README.md) para reproducir el cambio de LOD con un peatón real y distinguirlo de las vistas forzadas del estudio.

La proyección del subconjunto de 190 pérdidas identifica exposición en primeros planos forzados del borde lateral. El ancla 9216 de la pose neutra es un caso reproducible. Si se retoca ese borde en autoría, comparar las tres geometrías de prenda, la piel LOD2 y el orden de profundidad en las mismas cámaras. Conservar la cobertura que se recuperó en #65. Para evaluar prioridad en partida, repetir en movimiento y en la cámara más próxima en la que se mantenga LOD2.

## Registro previo al merge · v0.20.25 · chaqueta LOD2

La chaqueta LOD2 comparte la malla intermedia existente, con pose/apariencia por
instancia y un solo propietario GPU. [Contrato, evidencia y coste](COLLAR-LOD.md).
No repetir el atlas de #63, la costura de #64 ni los experimentos de conectividad:
los últimos corrigieron dos píxeles pero no la cobertura completa muestreada.

### Trabajo posterior · v0.20.26 · puerta del sedán

La corrección del tirador de la puerta parte del merge `ba9997df`. Para reproducir la fijación y contrastarla con el contacto del actor, utilizar las [mediciones de puerta](../../qa/door-handle-v02026/README.md). Revisar después la trayectoria de la palma durante una entrada completa contra ese anclaje en el panel. Mantener las comprobaciones de cancelación y ocupación de asiento.

La base #64 (`2b72a688`) aprobó sus tres workflows y nueve jobs. Esta unidad
mantiene master como destino y depende de #63/#64; ninguno se ha integrado ni
desplegado. La nueva CI se registra por su commit exacto en el PR.

**Siguiente paso concreto:** distinguir las limitaciones restantes de la piel
LOD2 y la cobertura fuente/LOD1 con los datos guardados. No llamar a las sondas
sin impacto 'sin intersección'. Comparar los pequeños márgenes negativos con
la geometría anterior y las cámaras de juego antes de cambiar la piel, el rig
u otra proporción. Las referencias completas de cuatro perfiles/tres poses,
los IDs de anclas y las mediciones están en la evidencia del contrato.

La [evidencia final](../../qa/collar-lod-v02025/README.md) conserva 42 vistas,
173 guardas y 110 criterios aprobados; comparación 304/304. Los cinco márgenes
negativos son menores de 0,2 mm: cuatro nuevos frente a la prenda anterior y
uno antes desconocido, sin puntos nuevos visibles en las cámaras revisadas.
Las 492 sondas sin impacto siguen desconocidas. No convertir el gate de
cobertura en una afirmación de cero colisiones.
También revisar las 190 combinaciones fuera del core LOD0/1 que pierden
cobertura al reutilizar LOD1, aunque la pérdida total frente a LOD0 baja de
1.365 a 841. Conservar IDs y cámaras; no aprobar sólo por el balance neto.

La política añade 2.181 triángulos por actor LOD2 y elimina 155.712 bytes de VBO,
un buffer de instancias, un VAO y la reducción anterior. Medir el coste real
con reparto en hardware físico; no extrapolar FPS desde SwiftShader. Siguen
pendientes arte global y adaptación de los modelos Higgsfield. #5/#6/#7 abiertos.

### Continuidad de los modelos Higgsfield

La unidad de autoría posterior al merge conserva una versión intermedia del
personaje y separa las ruedas del sedán. Para continuar el personaje, revisar
los puentes entre dedos con poses de flexión antes de transferir pesos del
rig de 49 huesos. Para el sedán, contrastar el habitáculo, los asientos y las
puertas con los puntos de acceso del vehículo nativo. Las fichas identifican
los archivos que se deben abrir y su procedencia. [Modelos y recetas](HIGGSFIELD-ASSETS.md).

El job de lógica de #66 detectó que un checkout limpio carecía de `artifacts/`. La prueba del sedán prepara esa carpeta. La receta admite el destino documentado `artifacts/sedan-review-model`. Su reproducción conserva la huella del GLB entregado.

**Actualización de autoría.** Ya se pueden revisar las manos cerrando cada índice en la [escena editable](../../assets/higgsfield-20261125/hand-authoring.md). El trabajo pendiente es reconstruir las paredes entre dedos y repetir las flexiones. El [proxy de ruedas](../../assets/higgsfield-20261125/sedan-contact-proxy.md) queda listo para autoría. El [corte del habitáculo](../../assets/higgsfield-20261125/sedan-cabin.md) mide los tobillos a unos 8,5 cm por debajo de los bajos en la pose de referencia. Ajustar el espacio para los pies y contrastar la posición de la manilla con la trayectoria de la mano antes de vincular la carrocería al acceso del juego.

**Índices del personaje.** La [retopología bilateral](../../assets/higgsfield-20261125/index-retopology.md) reconstruye las paredes entre índice y medio. Al flexionar 30°, el alargamiento máximo regional baja de 40,52 a 5,05 mm en la izquierda y de 42,30 a 5,49 mm en la derecha. Revisar en `Palma.R` el filete claro y la sombra en la raíz antes de pintar la transición; luego continuar por medio–anular y anular–meñique.

**Movimiento del personaje.** La malla de índices de #71 ya tiene pesos en los 49 huesos y dos ciclos portátiles. La marcha alterna el apoyo de los zapatos, el reposo conserva la respiración y ambas flexiones de índice siguen editables. El siguiente pase de deformación es el pliegue del pantalón detrás de la rodilla derecha. [Escena, límites y pruebas](../../assets/higgsfield-20261125/body-motion.md).

## Registro anterior · v0.20.24

# Continuación vigente · v0.20.24 · continuidad cervical LOD2 · refs #5

La abertura posterior está corregida y verificada en la malla nativa y diez
poses cervicales preparadas. **No repetir ese diagnóstico ni el atlas de #63.**
[Contrato, reproducción, costes y límites](LOD-SEAM-CONTINUITY.md).

**Siguiente paso concreto:** resolver la intersección del cuello con la chaqueta
en LOD2. El diagnóstico separó ambas superficies: existen caras de prenda, pero
la piel queda por delante tras simplificar. En la vista posterior, píxel
(267,547), la chaqueta pasa de estar 28,52 mm delante en LOD0 a quedar 6,07 mm
detrás en LOD2; en perfil (447,548), de 43,85 mm delante a 10,44 mm detrás.
Reproducir en las cámaras fijadas antes de modificar la reducción; no tapar el
problema con color, culling ni caras inventadas. Conservar las pruebas de nuca.

Antes de integrar, revisar la nueva CI y la dependencia #63, cuyo HEAD `a72060b`
aprobó tres workflows/nueve jobs. Esta unidad se propone contra master para
mantener los gates; integrar primero #63 reduce el diff. No se ha desplegado.
La aceptación artística, adaptación de candidatos Higgsfield y evaluación en
hardware físico siguen pendientes. No cerrar los issues globales #5/#6/#7.

## Registro de la unidad anterior · atlas nativo

# Continuación vigente · atlas nativo v0.20.23 · refs #5

## Unidad actual

El atlas facial está integrado en la candidata del PR #63. Se ha adaptado
el shader cervical, la base tangente, la simplificación LOD y la exportación.
[Reproducción y límites](NATIVE-FACE-ATLAS.md). No repetir el diagnóstico ni
copiar los mapas anteriores sobre las nuevas UV.

**Siguiente paso:** revisar la candidata y la CI del HEAD exacto; después,
continuar la revisión artística del rostro, cuello y cabello y medir coste
en dispositivos físicos. Los candidatos Higgsfield aún requieren retopología,
rig/pivotes y adaptación al juego antes de sustituir recursos canónicos.
No cerrar los issues globales #5/#6/#7 por esta unidad técnica.

## Evidencia local de la candidata

Node **695/695**, benchmark **36/36**, primeros planos **32/32** y recuperación
WebGL **25/25**. [Resultados y hashes](NATIVE-FACE-ATLAS.md). La comparación
final confirma corregidos los parches angulares y el punto oscuro detectados
en las primeras candidatas. Persisten huecos LOD2 anteriores y queda revisión
artística. La CI del nuevo commit
se registra separadamente y no se ha desplegado la candidata.

## Ajuste del gate de autoría

El primer CI de `d85a1f8` aprobó el benchmark, pero autoría falló porque dos
aserciones exigían las UV defectuosas v1. [Registro y arreglo](NATIVE-FACE-ATLAS.md).
La integración de tangentes ahora pasa 5/5 para v2 y 5/5 para el export histórico;
conserva tolerancias y exige cero fallback en v2. El HTML mantiene su hash.
Comprobar la nueva CI del commit de corrección, no reutilizar el resultado anterior.

## Registro de etapas anteriores de #63

## Continuación: derivado UV reproyectado

Ya existe una [receta de UV y horneado](UV-REBAKE.md) con cero cartas colapsadas
en el derivado portable. Conserva geometría por esquina, rig y clips. No
rehacer el diagnóstico de 984 triángulos ni confundir el derivado con el
recurso canónico del runtime, que continúa intacto.

**Siguiente paso vigente:** corregir la transición de color del cuello en
materiales y adaptar pigmento/mezcla cervical del shader nativo para el nuevo
atlas, con comparación en las luces y poses del benchmark real. La reproyección
conserva la costura heredada; no la convierte en una superficie aceptada.
Revisar también el coste de tres mapas 2048² y las 29,016 esquinas de face
antes de integrar. La aceptación artística y rendimiento siguen pendientes.

Los comandos, resultados y reversión están en [UV-REBAKE](UV-REBAKE.md) y
su [plan](../../specs/002-character-benchmark/plan-uv-rebake.md).
Las notas siguientes describen la primera unidad de #63.

## Actualización · 25 noviembre 2026

Base master **f9454df7e3325a3cf4d516a0374c2ccb9565090c**, producto 0.20.22.
PR #61 ya integrado: no repetir escopeta/revólver. PR #62 sólo actualiza Pillow.
Los apartados inferiores conservan la entrega anterior como historia.

Trabajo actual: dos [modelos Higgsfield](HIGGSFIELD-ASSETS.md), rechazo de
GLB/manifiesto modificados durante la validación y diagnóstico UV por triángulo.
[Regresión de integridad](../../specs/002-character-benchmark/plan-validation-input-integrity.md),
[auditor UV y evidencia](../../specs/002-character-benchmark/plan-uv-audit.md).
Ver [STATE](STATE.md) para resultados locales. Runtime/build intactos.

**Primera tarea:** preparar receta de reparametrización y horneado del humano
canónico, usando los IDs del auditor: 981 triángulos en V=1 del GLB más tres
faciales, `1852`, `2200`, `5790`. No extender coordenadas a ciegas ni apagar
el normal map para ocultarlo. Comparar costura cervical, color y normales en
las luces/cámaras del benchmark y conservar rig/atributos.

Los nuevos candidatos requieren revisión de términos del proveedor y adaptación:
manos/topología/49 huesos para el personaje, piezas/pivotes para el coche;
ambos necesitan escala/ejes, LODs, proxies y pruebas en el renderer real.
El pipeline de tangentes puede repetirse sin nuevas generaciones de pago.

```sh
python3 tools/export_current_human.py --output artifacts/human-uv-next
node tools/qa/audit_uv.cjs artifacts/human-uv-next/dc-human-0.20.22-neutral.glb > artifacts/human-uv-next/uv-audit.json
node --test tests/glb-validation-contract.test.cjs tests/uv-audit.test.cjs
```

El auditor devuelve exit 1 para la deuda conocida; conservar su JSON.
Retirar las herramientas/tests/docs de esta unidad revierte sus efectos;
los modelos están separados y el HTML conserva su hash. #5/#6/#7 siguen
abiertos. No se requiere migración de partidas.

## Registro anterior a la integración de #61

## Base cerrada

Master **39b7647f1c763ab9e35e8c507723fc4cf5cfc57f**, árbol
**1820cda051434f5596c20c2b3c5fa9de2afc7661**, producto 0.20.21.
[#60](https://github.com/CripterHack/distrito-cero/pull/60) y su push están verificados.
No repetir pistola/escopeta, el shader de #59 ni los temporizadores de #58.

## Unidad presente

[Plan](../../specs/003-weapon-contact/plan-shotgun-revolver-handoff.md), CONTACT-04/05.
Habilita únicamente escopeta ↔ revólver en captureSwitch. Conserva cuerpo/manos,
pieza retornando, selector congelado y caché canónica, con una sustitución de
modelo y rechazo de un tercer modelo mostrado. Arco existente 0.12 m, 0.90 s
cosméticos. Sin otro solver, tracker o reloj. Acciones, munición, partidas,
longitudes, geometría, rig, pies y renderer no cambian.

Los tests comparten los barridos y helpers anteriores. La prueba dirigida sobre
la base dio cuatro fallos por captura/discontinuidad y una salvaguarda aprobada.
La misma selección tras la corrección dio cinco aprobadas. La primera tentativa
del archivo entero fue interrumpida por el límite del ejecutor y no se cuenta
como corrida completa. QA dio tres fallos por catálogo ausente y luego 22/22.

Sight añade cuatro rutas al catálogo existente: **148 checks = 56+44+48**,
28 intercambios de 61 estados más before. Conserva orden previo, resolución,
todas las capturas, cinco guardas, tres productores y límites de 1800 s y 40 min.
Base no aumenta: su PR previo consumió 1554.493 s. Comparar las 24 secuencias
anteriores con #60 y revisar cada secuencia nueva antes de integrar.

## Verificación y publicación

La base restaurada con **historial Git real** aprobó 658/658 Node. Suite completa
de candidata, contratos Python, autoría/build/export, navegador, CI y revisión
se registran con resultados reales en el PR enlazado desde
[#6](https://github.com/CripterHack/distrito-cero/issues/6). No inferir un merge de
esta nota. Revisión propia, no independiente. Verificar el push después del merge
por separado y no confundir HTTP local con aceptación del sitio público.

```sh
python3 build.py --check
node --test --test-concurrency=4 tests/*.test.cjs
python3 tests/qa_selection.test.py
python3 tests/qa_runner.test.py
python3 tests/ci_workflow.test.py
xvfb-run -a python3 -m tools.qa.run --suite sight --headed --timeout 1800
```

## Limpieza completada y pendientes

El usuario renovó la autorización para retirar ramas. Las 16 obsoletas y el
auxiliar de auditoría fueron retirados tras respaldo completo, restauración y
comprobación de SHA/protección/PRs. [Registro y recuperación](BRANCH-CLEANUP.md).
No volver a tratar esa limpieza como bloqueada. Las nuevas ramas de trabajo sólo
permanecen mientras sean activas. Nunca integrar helpers en producto/ascendencia.

#5 conserva UV/materiales/procedencia y arte global. #6 conserva otras parejas,
herramientas/pesados, anatomías/giros, cortes prioritarios y coste por actor/LOD.
#7 conserva recorrido/personas/hardware. No fabricar sus criterios. Revertir
esta unidad con su versión/build no migra ni borra partidas.

## Comprobación local de esta candidata

667/667 Node completos, 148/148 Python vigentes, autoría/build/export e invariancia
aprobados. 96 documentos sin enlaces locales rotos. El primer pase Python detectó
dos fixtures de conteos antiguos, que se corrigieron antes de repetir las quince
suites. El renderer y la CI siguen siendo gates separados.
