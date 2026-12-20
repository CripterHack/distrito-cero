# v0.20.54 · Luz, movimiento y sonido del Mercado

La portada se dibuja en la misma calle que la partida. El cielo, la ropa, los escaparates, la calzada y el sedán comparten luz y clima. Se revisaron la carrera, la atención del residente, seis modelos de equipo y la mezcla de ambiente, conducción y efectos. El [registro de pruebas](../../specs/030-mercado-audiovisual/evidence.md) distingue las capturas controladas, los modelos exportables y el sonido sintetizado.

Siguen abiertos [#5](https://github.com/CripterHack/distrito-cero/issues/5) para la revisión del reparto y las prendas, [#6](https://github.com/CripterHack/distrito-cero/issues/6) para la oposición del pulgar, los contactos residuales y los relevos y [#7](https://github.com/CripterHack/distrito-cero/issues/7) para el recorrido jugable completo. Falta medir la fluidez en equipos físicos.

## Registro anterior

# v0.20.53 · Índice y pulgar de la mano derecha

Las nueve empuñaduras comparten el [recorrido del índice](../../specs/029-indice-derecho/evidence.md). La yema se mantiene fuera del guardamonte en reposo, rodea el borde del cargador y se acerca al gatillo al pulsar. Al cambiar de equipo se conserva el avance del gesto. El pulgar se apoya junto al relieve superior. El tambor del revólver queda más alto. La izquierda sigue el tambor y el conjunto se adelanta al recargar en guardia baja.

Quedan abiertos [#6](https://github.com/CripterHack/distrito-cero/issues/6) por los contactos residuales en los otros dedos y los relevos inmediatos de equipos pesados, y [#5](https://github.com/CripterHack/distrito-cero/issues/5) por la continuidad con la ropa y la evaluación visual del reparto. [Primeros planos](../../qa/index-v02053/README.md) · [Controles](QA.md).

## Registro anterior

# v0.20.52 · Recarga de cinco equipos

Se ajustaron las cinco yemas izquierdas y la ruta de la palma durante la recarga. Los cambios con transición del subfusil y los fusiles conservan el apoyo en el cargador hasta que se asienta. Se adelantan Gauss y EMP para dejar libre la cintura en la fase de agarre. [Pruebas y límites](../../specs/028-recarga-cargadores/evidence.md) · [Comparativa en el juego](../../qa/reload-v02052/README.md)

Siguen abiertos [#6](https://github.com/CripterHack/distrito-cero/issues/6) para las transiciones inmediatas de los equipos pesados y los contactos restantes y [#5](https://github.com/CripterHack/distrito-cero/issues/5) para las prendas y la revisión visual del reparto. Comprobar en particular el puño izquierdo de Aurora al sostener la pieza.

## Registro anterior

# v0.20.51 · Manos y mirada con prismáticos

Los dos oculares siguen la cabeza. El giro de las manos al subir y bajar se reparte en un tramo más largo. En [seis recorridos](../../specs/027-movimiento-prismaticos/marcha.md) se mantiene el apoyo de las diez yemas y en [212 poses de ambos perfiles](../../specs/027-movimiento-prismaticos/superficies.md) se conservan las separaciones entre superficies.

Quedan por revisar la elevación del brazo al mirar hacia arriba, los cambios entre objetos en movimiento y el contacto en otras familias de equipo ([#6](https://github.com/CripterHack/distrito-cero/issues/6)). El parecido y la naturalidad de todo el reparto siguen pendientes de evaluación visual ([#5](https://github.com/CripterHack/distrito-cero/issues/5)).

## Registro anterior

# v0.20.50 · Manos al manipular el equipo

Los dedos se ajustan al cargador de pistola y a ambos tubos de los prismáticos. Los [controles de malla](../../specs/026-contacto-manos/evidence.md) cubren la retirada de la mano izquierda, los cruces entre manos y la separación de los puños y la cara respecto al instrumento. La personalización y la simulación permanecen intactas.

Siguen abiertas la [evaluación visual del reparto](https://github.com/CripterHack/distrito-cero/issues/5) y las [transiciones y agarres restantes](https://github.com/CripterHack/distrito-cero/issues/6). Faltan en particular la alineación ocular, la velocidad al soltar y la revisión en locomoción. La campaña conserva el alcance anterior.

## Registro anterior

# v0.20.49 · Continuidad al cambiar de equipo

La mano de apoyo guía el cargador de la pistola al cancelar la extracción y cambiar al fusil, subfusil, revólver o escopeta. Los prismáticos describen un arco al bajar y se corrige el giro de ambos antebrazos. El destello tiene en cuenta la elevación de la calle. [Recorridos y vistas en el motor](../../specs/025-continuidad-equipo/evidence.md).

El [ensayo de Vértice al muelle](../../specs/004-vertical-slice/continuidad.md) recorre dos capítulos existentes, con un punto de partida importable y guardados separados. La aceptación de [#7](https://github.com/CripterHack/distrito-cero/issues/7) requiere todavía el encargo de 10–15 minutos, evaluación humana y un equipo de referencia.

[Anatomía y materiales](https://github.com/CripterHack/distrito-cero/issues/5) y [contactos de equipo](https://github.com/CripterHack/distrito-cero/issues/6) siguen abiertos. Quedan por revisar los oculares respecto a los ojos, las superficies de los dedos y el paso a las familias sin transición animada.

## Registro anterior

# v0.20.48 · Recarga de la pistola

Nómada y Aurora adelantan las manos en guardia baja y levantan la pistola antes de extraer el cargador. El movimiento utiliza el esqueleto de 49 huesos de v0.20.47 y conserva los controles del creador. La [comparación lateral](../../qa/reload-v02048/README.md) permite ver el hueco entre la cintura y la mano de apoyo.

De 1.512 posturas horizontales, 944 presentaban algún cruce o pieza dentro de la ropa. La [serie corregida](../../specs/024-recarga-pistola/geometria.md) queda en cero, también en 504 muestras adicionales con la vista baja. El ensayo se limita al tronco y a las fases descritas.

[DC-009 y DC-010](https://github.com/CripterHack/distrito-cero/issues/6) siguen en curso. Falta revisar la cancelación y el cambio de familia de arma. [DC-005](https://github.com/CripterHack/distrito-cero/issues/5) conserva los pendientes de muñeca, dedos y contacto con otros objetos.

## Registro anterior

# v0.20.47 · Manos y muñecas del jugador

Nómada y Aurora comparten manos nuevas en primer plano. Cada dedo tiene su propia superficie hasta la comisura y la uña comparte el borde y la deformación con la piel. Los dos cortes reparten el giro de la muñeca entre mano y antebrazo. En el urbano también se rehace el borde de la manga. Cambian el cierre de los dedos en reposo y la oposición del pulgar al tomar el cargador de la pistola. Se mantienen los controles del creador, las partidas y el esqueleto de 49 huesos.

[DC-005](https://github.com/CripterHack/distrito-cero/issues/5) sigue abierto. Faltan la flexión extrema de las muñecas, contactos entre manos y objetos, y el cambio de arma. Los modelos de distancia y el residente del Mercado conservan sus recursos anteriores.

[Manos y muñecas](../../specs/023-manos-anatomicas/README.md) · [Pruebas](../../specs/023-manos-anatomicas/evidence.md) · [Comparación en el juego](../../qa/hands-v02047/README.md)

## Registro anterior

# v0.20.46 · Cuello de la cazadora y salida de las manos

Los dos cortes comparten la nueva transición de la muñeca a la palma. La cazadora urbana mantiene separado el borde posterior izquierdo del cuello al iniciar la recarga de Nómada. Se ajustan los vértices durante la preparación de las mallas de alta resolución del jugador y la piel compartida con los peatones genéricos cercanos, con los mismos controles, esqueleto y animaciones. El residente del Mercado se conserva como referencia.

[DC-005](https://github.com/CripterHack/distrito-cero/issues/5) sigue abierto. En las muestras de cambio del fusil a la pistola persisten cruces de la manga con el torso. Queda también contacto de la palma derecha con el puño al sujetar el arma.

[Cuello y puños](../../specs/022-cuello-y-punos/README.md) · [Comparación en el motor](../../qa/collar-v02046/README.md)

## Registro anterior

# v0.20.45 · Mangas al apuntar, recargar y girar

El corte urbano del jugador adapta por separado cada manga al acercar los brazos al pecho. El ajuste sigue la orientación del tronco y la posición de los codos y las muñecas. La malla de reposo, las paletas de animación, el residente y los controles del creador se mantienen. La corrección se aplica en WebGL2 después de la deformación del esqueleto.

[DC-005](https://github.com/CripterHack/distrito-cero/issues/5) sigue abierto. Hay un cruce previo en la unión de cuello y hombro de Nómada al 2 % de la recarga. Hay que revisar el contacto con la piel y el equipo, otras animaciones y la transición de detalle durante el juego libre.

[Mangas en movimiento](../../specs/021-mangas-en-movimiento/README.md) · [Sisa y codo en WebGL2](../../qa/sleeves-v02045/README.md)

## Registro anterior

# v0.20.44 · Hombros y cuello de la cazadora

El corte urbano de Nómada reparte el movimiento de la manga entre el pecho, la clavícula y el brazo. Se ha rebajado el borde alto del cuello y se ha igualado la costura delantera con la camisa. En Aurora se ha corregido un cruce dentro del tiro del pantalón durante la carrera. Continúan disponibles todos los controles de personalización. El residente del Mercado conserva sus dos niveles de detalle.

[DC-005](https://github.com/CripterHack/distrito-cero/issues/5) sigue abierto. Apuntar y recargar aún producen pliegues que se atraviesan. Quedan pruebas de movimiento en equipo físico y comparaciones del reparto.

[Caída de los hombros](../../specs/020-caida-hombros/README.md) · [Comparación en WebGL2](../../qa/shoulders-v02044/README.md)

## Registro anterior

# v0.20.43 · Ropa al conducir y correr

En Nómada se ha ampliado la comprobación del volante a las caras mixtas de la sisa y los pliegues de la propia manga. El panel derecho del vaquero fallaba también en el juego con algunas complexiones intermedias. En Aurora la rodilla flexiona en una franja más amplia y el forro acompaña al tobillo. Se mantienen los controles de aspecto, las partidas y los dos niveles del residente importado. [DC-005](https://github.com/CripterHack/distrito-cero/issues/5) sigue abierto.

[Pliegues en movimiento](../../specs/019-pliegues-en-movimiento/README.md) · [Giro y zancada](../../qa/steering-fit-v02043/README.md)

## Registro anterior

# v0.20.42 · Cazadora y vaquero urbanos

La manga y el costado de Nómada se separan durante la entrada al asiento. El vaquero conserva la orientación del panel izquierdo y el bajo de la cazadora pierde la línea de reflejo. Se mantienen el corte entallado, el residente, los controles de aspecto y las partidas. [DC-005](https://github.com/CripterHack/distrito-cero/issues/5) continúa en revisión.

[Holgura del corte urbano](../../specs/018-holgura-urbana/README.md) · [Secuencia de asiento](../../qa/urban-fit-v02042/README.md)

## Registro anterior

# v0.20.41 · Ajuste del vestuario del jugador

En las pruebas de carrera y asiento, la costura central de ambos pantalones sigue el giro de la cadera sin cruzarse. La chaqueta entallada se apoya sobre la cinturilla y la cazadora urbana deja más espacio a los brazos. Al sentarse todavía se solapan la manga y el costado en algunas complexiones. [DC-005](https://github.com/CripterHack/distrito-cero/issues/5) sigue abierto. Se mantiene la personalización de las partidas.

[Ajuste de las prendas](../../specs/017-ajuste-prendas/README.md) · [Comparación en movimiento](../../qa/garment-motion-v02041/README.md)

## Registro anterior

# v0.20.40 · El jugador y el residente del Mercado

La prioridad de [DC-005](https://github.com/CripterHack/distrito-cero/issues/5) es que las proporciones, el pelo, el vestuario y la luz se mantengan coherentes al combinar los controles. El rostro del jugador se ajusta por zonas y conserva los puntos de apoyo del pelo y los ojos. La piel de ambos personajes usa el mismo cálculo de luz directa. Las identidades, prendas y tonos siguen disponibles en las partidas existentes.

[Controles y límites de la prueba](../../specs/016-coherencia-jugador/README.md) · [En la calle](../../qa/player-range-v02040/README.md) · [Estudio en Blender](../../qa/player-studio-v02040/README.md)

## Registro anterior

# v0.20.39 · Rostro del residente a distancia

El juego y los GLB editables comparten la cabeza del residente del Mercado en los dos niveles de detalle. Al cambiar de malla, el contorno del pelo, las mejillas y las orejas siguen la misma pose. Se conserva la diferencia de detalle en el cuerpo. [Comprobación en la calle](../../qa/market-face-lod-v02039/README.md) · [Modelos en Blender](../../qa/portable-face-lod-v02039/README.md).

## Registro anterior

# v0.20.38 · Parpadeo del residente del Mercado

Los párpados del civil se cierran durante su recorrido por la acera. En la visita de Aurora se comprobó el gesto al cruzarse ambos en la acera. En primer plano se distingue el recorrido de la pestaña y, con los párpados cerrados, el iris queda oculto aunque cambie la dirección de la mirada. [Visita en el juego](../../qa/market-blink-visit-v02038/README.md) · [Criterios y referencia del modelo](../../specs/014-parpadeo-del-residente/README.md).

## Registro anterior

# v0.20.37 · Mirada del residente del Mercado

La revisión sigue al civil de Higgsfield cuando Aurora se acerca por un lado y por el otro. Se comprueban en el juego los dos niveles de detalle del rostro y la continuidad de la partida. En la cámara frontal, las dos mallas presentan los mismos píxeles en los dos ojos en las tres fijaciones. Al pasar por detrás, el residente vuelve a mirar al frente. [Escenas y criterios de revisión](../../specs/013-mirada-del-residente/README.md).

## Registro anterior

# v0.20.36 · Vestuario entallado del jugador

Las mangas y perneras del corte entallado se revisan frente al residente de Higgsfield en la acera del Mercado. La partida de Aurora conserva el aspecto del creador y permite repetir la comparación con ambos personajes en la misma luz. [Especificación del vestuario](../../specs/012-pliegues-del-vestuario/README.md).

## Registro anterior

# Candidata v0.20.35 · Cabello del reparto

La revisión compara la coronilla y los laterales de los dos perfiles jugables con el civil del Mercado en la acera y en Blender. Se conserva la personalización en las visitas antiguas. [Especificación](../../specs/011-coronilla-y-mechones/README.md).

## Registro anterior

# Candidata v0.20.34 · Rostros del Mercado

Se revisan el jugador personalizable y el residente con tres iluminaciones de calle y cámaras de retrato en Blender. El aspecto de los ojos depende de la luz de la escena y de los materiales que conserva cada modelo. [Comparaciones y reproducción](../../specs/010-rostros-del-mercado/README.md).

## Registro anterior

# Candidata v0.20.33 · Jugador y residentes en la calle

La revisión compara al jugador con el civil del Mercado y a los peatones del reparto con la superficie de las aceras. Los dos modelos de calle del civil conservan 9.773 y 5.331 triángulos, comparten los mapas de mayor resolución que usa el jugador urbano y se pueden revisar individualmente en glTF. [Criterios y comparación](../../specs/009-coherencia-personajes/README.md).

## Registro anterior

# Candidata v0.20.32 · Jugador personalizable

El creador y la partida comparten dos cortes. Urbano usa las prendas del residente ajustadas al rig nativo de 49 huesos. Entallado sigue la silueta original y añade volumen en mangas y rodillas. El rostro incorpora iris curvos y párpados articulados. El guardado de apariencia sigue en versión 1. La candidata parte de la integración de #75 en `137c913`. [Criterios de aceptación](../../specs/008-jugador-personalizable/README.md) · [Mediciones de ojos y parpadeo](../../qa/player-eye-fit/README.md).

## Registro anterior

# Candidata v0.20.31 · Frenada del residente

El residente de Higgsfield usa una de dos nuevas acciones según el pie que sostiene el cuerpo en su último paso. La frenada recorre los últimos 16,53 cm de la acera en unos 0,49 s. De noche, las baldas y los productos de los comercios de esquina reciben luz de la tira superior del escaparate. El sedán distante conserva los ejes, pivotes y medidas de neumático del coche cercano. [Especificación del paso final](../../specs/007-mercado-braking/README.md).

## Registro anterior

# Candidata v0.20.30 · Media vuelta en la acera

El residente del Mercado recoloca los pies en cinco pasos cuando llega a cualquiera de los dos extremos de su ruta. La simulación mantiene su posición durante el giro. Si un claxon lo sorprende antes de acabar, completa los pasos a mayor velocidad y corre por el tramo disponible. La animación se reproduce en los dos niveles de detalle a partir del mismo GLB de 49 huesos. [Recorrido y comprobaciones](../../specs/006-mercado-turn/README.md).

## Registro anterior

# Candidata v0.20.29 · El residente del Mercado

El civil de Higgsfield aparece en la acera de la marquesina del Mercado. Usa el puesto existente `ped:38`, un recorrido de ida y vuelta de 19 m, dos niveles de detalle y tres animaciones. La simulación regula el paso y el renderizador mezcla reposo, marcha y carrera. Las dos marquesinas tienen un difusor que ilumina al residente y el banco durante la noche. El avatar del jugador, sus objetos y su sombra siguen las superficies de acera y calzada durante el recorrido. [Especificación, reproducción y evidencia](../../specs/005-mercado-character/README.md).

## Registro anterior

# Candidata v0.20.28 · Barrio del Mercado

La calle incorpora dos mallas generadas con Higgsfield: el taller de la misión y dos paradas que comparten una marquesina. El sedán recibe ruedas detalladas y una trayectoria de entrada medida contra el tirador. Los comercios de esquina añaden vitrinas visibles desde dos calles. El GLB de personaje de autoría conserva sus mapas 4K, los índices articulados y dos ciclos corporales. [Especificación y reproducción](../../specs/mercado-3d/README.md).

## Registro anterior

# Estado de la candidata v0.20.27 · inserción cervical de la chaqueta

La malla compartida de chaqueta conserva los vértices de la abertura cervical y su unión con el torso en LOD1/2. La causa, los límites y el presupuesto están en el [contrato del escote](NECKLINE-DETAIL.md). Esta candidata incluye el arreglo del tirador de v0.20.26 y el diagnóstico de cámara del PR #67. La aceptación artística y la evaluación en hardware físico siguen pendientes.

En la candidata pasaron 712 pruebas Node, 36 comprobaciones del benchmark de personajes y 25 de recuperación WebGL. La costura de nuca pasó 16 vistas y 33 criterios geométricos. El escote pasó 361 comparaciones con v0.20.25, incluidas las 42 vistas y los 85 rayos que dejaban ver piel en el borde antes del cambio. En una cámara de calle eco a 24,25 m (LOD1) cambiaron 28 píxeles. Las dos capturas con LOD2 a distancia de juego coincidieron con la versión anterior. La [galería](../../qa/neckline-detail-v02027/README.md) registra la franja central y los márgenes negativos que quedan frente a la piel reducida.

## Registro anterior

# Estado · v0.20.25 integrada en master

El merge `ba9997df` incorpora los PR #63, #64 y #65. Los nueve trabajos de CI del PR #65 aprobaron el commit `079c8ad3`. La comprobación posterior del cuello en cámara de calle está documentada en la [revisión visual](../../qa/collar-street-v02025/README.md).

## Registro previo al merge · candidata v0.20.25

La chaqueta LOD2 reutiliza la malla y el recurso GPU de LOD1; las demás partes
conservan su reducción. El cambio evita la simplificación más agresiva del
escote y torso. [Contrato, coste y evidencia](COLLAR-LOD.md).

### Trabajo posterior · candidata v0.20.26

El tirador conserva su fijación al panel durante la apertura y el cierre de la puerta detallada, incluida la inclinación de suspensión y el desplazamiento por daño lateral. La simulación de acceso mantiene otro objetivo para la mano. [Mediciones y reproducción](../../qa/door-handle-v02026/README.md).

Verificación local: **707/707 Node**, benchmark **36/36**, recuperación
**25/25**, collar **42 vistas/173 guardas/110 criterios geométricos** y
comparación **304/304**. [Galería](../../qa/collar-lod-v02025/README.md).
Persisten cinco márgenes negativos menores de 0,2 mm y 492 sondas desconocidas;
la inspección de esas cámaras no observó puntos nuevos de piel visibles.
Frente al conjunto completo de cobertura LOD0, pérdidas 1.365 → 841; incluye
190 combinaciones que pierden cobertura fuera del subconjunto común LOD0/1.

Depende del PR #64 (`2b72a688`), cuya CI aprobó tres workflows y nueve jobs;
#63/#64 siguen sin integrar. La CI de esta unidad se registra separadamente.
No se ha desplegado. No se presenta como reparación de todas las intersecciones
de fuente/LOD1 ni aprobación artística. Los modelos Higgsfield siguen como
candidatos de autoría. #5/#6/#7 permanecen abiertos.

## Registro anterior · v0.20.24

# Estado vigente · candidata v0.20.24 · continuidad cervical

La candidata corrige la abertura de nuca que introducía la simplificación LOD2:
**22 → 0 bordes abiertos**, con las mismas 3.645 caras. LOD0/1 conservan sus
buffers y capturas. La unión sólo considera vértices con los catorce atributos
geométricos y de rig idénticos; conserva cada isla UV. [Contrato y evidencia](LOD-SEAM-CONTINUITY.md).

Depende del PR #63 (`a72060b`), verificado en tres workflows y nueve jobs.
La nueva unidad tiene su propia CI y no se ha integrado ni desplegado.
Persisten el cruce de cuello/chaqueta, la revisión artística y el coste en
hardware físico. Los modelos Higgsfield siguen como candidatos de autoría;
#5/#6/#7 permanecen abiertos. [Siguiente paso](HANDOFF.md).

## Registro anterior · atlas nativo

# Estado real del proyecto · candidata v0.20.23 · 25 noviembre 2026

## Continuación vigente de #63: integración del atlas

La candidata **v0.20.23** integra el [atlas facial](NATIVE-FACE-ATLAS.md) en
el renderer nativo, conserva geometría y LOD y utiliza los mapas canónicos
al exportar GLB. El canon ya no mantiene las 984 degeneraciones UV originales.
Las notas siguientes describen las etapas anteriores del mismo PR; sus
indicaciones de runtime intacto no describen esta candidata.

## Evidencia local de la candidata

Node **695/695**, benchmark **36/36**, primeros planos **32/32** y recuperación
WebGL **25/25**. [Resultados y hashes](NATIVE-FACE-ATLAS.md). La comparación
final confirma corregidos los parches angulares y el punto oscuro detectados
en las primeras candidatas. Persisten huecos LOD2 anteriores y queda revisión
artística. La CI del nuevo commit
se registra separadamente y no se ha desplegado la candidata.

## Continuación de #63: UV reproyectadas en autoría

El [derivado portable](UV-REBAKE.md) pasa de 984 a cero triángulos UV
degenerados, con mapas reproyectados y tangentes regeneradas. La validación
glTF completa tiene cero errores/advertencias. Se verificaron los atributos
por esquina, 49 huesos, once clips y las trece mallas no afectadas.
Las comparaciones portátiles conservan la costura de color heredada del cuello;
el remuestreo introduce pequeñas diferencias, sin aprobación artística.

El canon del runtime mantiene sus UV originales. No se cambian shader, HTML,
versión, partidas ni fuentes anatómicas. Integrar exige adaptar la mezcla
cervical del renderer y revisar el coste de los nuevos mapas/cartas.
Los siguientes apartados registran la unidad anterior y sus resultados.

## Actualización vigente · refs #5

Base master inspeccionada: **f9454df7e3325a3cf4d516a0374c2ccb9565090c**,
[PR #62](https://github.com/CripterHack/distrito-cero/pull/62), Pillow 13.0.0.
El [PR #61](https://github.com/CripterHack/distrito-cero/pull/61) ya está integrado
en **d53568618fbeb552f0d0fbabe7222b82cb2b5366**, producto **0.20.22**.
Escopeta/revólver ya no es pendiente. Las notas inferiores se conservan como
registro de la candidata anterior, no como instrucciones de trabajo vigente.

Esta unidad produce dos [modelos Higgsfield de autoría](HIGGSFIELD-ASSETS.md),
corrige la aceptación de un GLB/manifiesto cambiado durante la validación y
añade un [auditor UV](../../specs/002-character-benchmark/plan-uv-audit.md).
Los modelos no se integran aún en el runtime. El humano canónico conserva
984 triángulos UV degenerados: ahora se identifican por índice y región.
No cambia versión, HTML, rig, simulación ni partidas.

Verificación local: Node existente **667/667**; después, validador **6/6** y
UV+tangentes **19/19**, ejecutados separadamente. Build intacto, release
**12/12**, exportación equipos **1/1**, exportación humana **14/14**.
Python 3.12.14 y Node 24.22.3. No sumar estas cifras como una única ejecución.
Ambos derivados nuevos tienen cero errores/advertencias glTF; los renders
Blender no prueban integración DQ, animación ni FPS físicos.

#5/#6/#7 permanecen abiertos. Ver [HANDOFF](HANDOFF.md) para el siguiente paso.
No se ha desplegado esta unidad ni se atribuye nueva CI a estas pruebas locales.

## Registro anterior a la integración de #61

## Base integrada: v0.20.21 · Coherencia · prototype

[PR #60](https://github.com/CripterHack/distrito-cero/pull/60), master
**39b7647f1c763ab9e35e8c507723fc4cf5cfc57f**, árbol
**1820cda051434f5596c20c2b3c5fa9de2afc7661**. Pistola/escopeta libre y desde
recarga está resuelto en el alcance del PR. Su push Verify 36663085382,
benchmark 36663085782, exportación 36663085359 y Pages 36663084925 están
comprobados. No repetir temporizadores #58 ni shader estático #59.

## Unidad del árbol: candidata v0.20.22

[Plan](../../specs/003-weapon-contact/plan-shotgun-revolver-handoff.md).
Escopeta ↔ revólver usa la captura y retorno existentes, libre y desde recarga,
con selector congelado, caché canónica y reselección. Acciones lógicas inmediatas,
partidas, munición, rig de 49 huesos, geometría y renderer se conservan.

Regresión dirigida: cuatro fallos y una salvaguarda ya aprobada sobre la base,
después cinco aprobadas. QA: tres fallos sobre 22 tests, después 22/22. La suite
completa y el renderer/CI son comprobaciones separadas que no se anticipan aquí.
Sight mantiene las 130 comprobaciones anteriores y añade dieciocho: **148**,
**28 intercambios**, 61 estados más before, 820×680 y cinco guardas por partición.
Base conserva su coste/catálogo. Las nuevas rutas se distribuyen en las otras dos
particiones. Tres productores, 1800 s/productor, 40 minutos/job, sin nuevos runners.
[HANDOFF](HANDOFF.md), [QA](QA.md), [issue #6](https://github.com/CripterHack/distrito-cero/issues/6).

## Ramas y recuperación

La autorización renovada permitió retirar las **16 ramas antiguas** y el auxiliar
creado para auditarlas. Sólo master quedó en remoto antes de abrir esta nueva
unidad. El historial completo se respaldó, clonó y validó con fsck antes de las
bajas atómicas por SHA exacto. [Registro](BRANCH-CLEANUP.md). Las fuentes locales
actuales tienen historia Git real recuperada del bundle, no padres sintéticos.

## Backlog global

| Issue | Pendiente real |
| :--- | :--- |
| #5 | Aceptación artística, fuentes/procedencia, materiales/UV y hardware |
| #6 | Integración de esta unidad, otras parejas/herramientas, giros, cortes y coste por actor/LOD |
| #7 | Recorrido íntegro, playtests humanos y hardware de referencia |

No cerrar estos requisitos globales por contar pruebas. No inventar aceptación
artística, participantes, GPU física o FPS. Los assets y manifiestos históricos
conservan sus versiones. La CI e integración final se registran en el PR de #6,
no se deducen de estas notas de implementación anteriores a la CI.

## Comprobación local de esta candidata

667/667 Node completos, 148/148 Python vigentes, autoría/build/export e invariancia
aprobados. 96 documentos sin enlaces locales rotos. El primer pase Python detectó
dos fixtures de conteos antiguos, que se corrigieron antes de repetir las quince
suites. El renderer y la CI siguen siendo gates separados.
