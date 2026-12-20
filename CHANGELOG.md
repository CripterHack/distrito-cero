# v0.20.54 · Barrio del Mercado · 2026-12-20

- La portada muestra al jugador y el sedán en la calle, con controles que se adaptan a la pantalla.
- Cielo, luz sobre la piel y el tejido, escaparates y reflejos del asfalto cambian con el tiempo y la lluvia. Las esquinas tienen fachadas a ambas calles.
- El sedán incorpora retrovisores que acompañan a la puerta, ópticas, ruedas y limpiaparabrisas móviles. Se revisan seis modelos de equipo y sus siluetas de selección.
- El movimiento reparte el peso entre los pies y coordina pelvis, hombros, codos y muñecas. El residente sigue al jugador con los ojos, la cabeza y el torso.
- Los pasos distinguen superficies. El tráfico y las sirenas se sitúan respecto a la cámara. Frenada, lluvia, disparos y recargas comparten el control de volumen, pausa y silencio.

[Comparación y pruebas](specs/030-mercado-audiovisual/evidence.md)

# v0.20.53 · Barrio del Mercado · 2026-12-20

- En nueve equipos, el índice derecho descansa junto al guardamonte y se flexiona alrededor del borde del cargador hasta apoyar la yema junto al gatillo.
- Con un toque breve el dedo completa la flexión aunque ya se haya soltado el botón.
- Las transiciones animadas conservan el avance del gesto al seleccionar otro equipo o volver al anterior.
- Se extiende el pulgar derecho junto al relieve superior de la empuñadura para despejar la carcasa.
- Se eleva el tambor visual del revólver para dejar sitio al índice. La izquierda acompaña el tambor y las manos se adelantan al recargar en guardia baja para dejar espacio al pecho. Se mantienen la cámara, la trayectoria del disparo y las reglas de recarga.

[Primeros planos](qa/index-v02053/README.md) · [Mediciones y límites](specs/029-indice-derecho/evidence.md)

# v0.20.52 · Barrio del Mercado · 2026-12-20

- La mano izquierda cierra los cinco dedos sobre el cargador del subfusil, el fusil, el fusil de precisión, Gauss y EMP. La palma rodea la esquina durante la aproximación y la retirada.
- Al cambiar de equipo durante la extracción, el subfusil y los dos fusiles mantienen la pieza en la mano hasta que vuelve a encajar en los cambios animados. Se preserva el agarre si se vuelve a seleccionar un arma justo después de encajar la pieza.
- Gauss y EMP se elevan y se separan de la cintura al recargar.

[Comparación visual](qa/reload-v02052/README.md) · [Mediciones y límites](specs/028-recarga-cargadores/evidence.md)

# v0.20.51 · Barrio del Mercado · 2026-12-20

- Nómada y Aurora acercan los prismáticos siguiendo la altura y la inclinación de la cabeza. Ambos oculares se alinean con las pupilas y dejan espacio para las cejas.
- Al levantar y bajar el instrumento, las manos giran de forma gradual y los dedos se mantienen sobre los tubos, también al caminar y girar.

[Comparativa visual](qa/optics-v02051/README.md) · [Pruebas, costes y límites](specs/027-movimiento-prismaticos/evidence.md)

# v0.20.50 · Barrio del Mercado · 2026-12-20

- La mano izquierda cierra los cinco dedos sobre el cargador de la pistola y retira el pulgar al cancelar la recarga. El índice y la palma dejan espacio a la mano derecha al recuperar el apoyo. La izquierda rodea la parte inferior del fusil, subfusil o escopeta al cambiar de arma durante la extracción.
- Los dedos rodean el cuerpo de los prismáticos y dejan libres los objetivos. Al acercarlos a la cara se abren los codos y se separa el instrumento de las mangas y las cejas.

[Secuencias y mediciones](specs/026-contacto-manos/evidence.md)

# v0.20.49 · Barrio del Mercado · 2026-12-19

- Al cancelar la recarga de pistola para elegir el fusil, el subfusil, la escopeta o el revólver, la mano izquierda acompaña al cargador hasta que vuelve a entrar.
- Los codos bajan y las muñecas se doblan menos al apartar los prismáticos de la cara, también en cuclillas. Los dedos se abren según la inclinación para dejar libres los objetivos.
- El destello de la pistola y el inicio de la traza coinciden sobre la calle. Si el impacto queda antes de la boca visible, se conserva el impacto y se ocultan los dos efectos.
- Se incluye una [partida de prueba](specs/004-vertical-slice/continuidad.md) para comprobar la transmisión de Vértice, el recorrido al muelle y sus dos desenlaces.

[Pruebas y límites de los cambios de equipo](specs/025-continuidad-equipo/evidence.md)

# v0.20.48 · Barrio del Mercado · 2026-12-19

- La mano izquierda y el cargador dejan de hundirse en la cintura al recargar la pistola. Se adelanta la guardia baja y se levanta el arma antes de extraer la pieza.
- La mano derecha acompaña el movimiento y la izquierda dobla menos la muñeca. Se conservan la duración, la munición y el origen de los disparos.
- Se incluyen [vistas comparables de Nómada y Aurora](qa/reload-v02048/README.md) y [pruebas de contacto con la ropa](specs/024-recarga-pistola/geometria.md).

# v0.20.47 · Barrio del Mercado · 2026-12-19

- Se reconstruyen las manos de primer plano del jugador. La nueva malla separa los dedos, une las uñas a las puntas y conserva el tono elegido en el creador.
- Se corrige cómo giran los puños de los dos cortes de ropa al mover la muñeca. Se corrigen el pliegue de la base del pulgar al recargar, el gesto al sujetar el cargador de la pistola y la rigidez de los dedos en reposo.
- Se incluyen [capturas comparables](qa/hands-v02047/README.md) y [pruebas de articulación](specs/023-manos-anatomicas/evidence.md).

# v0.20.46 · Barrio del Mercado · 2026-12-19

- Se corrige el cruce de la costura trasera del cuello de Nómada al iniciar la recarga del fusil.
- Se suaviza la transición entre palma y antebrazo en los dos cortes de ropa. La base del pulgar izquierdo queda bajo el puño urbano en las poses revisadas. Se mantienen los controles del creador, el agarre de los dedos y las partidas.
- Se amplían las pruebas de recarga y se registra el problema pendiente al cambiar del fusil a la pistola. [Galería](qa/collar-v02046/README.md) · [Mediciones](specs/022-cuello-y-punos/evidence.md).

# v0.20.45 · Barrio del Mercado · 2026-12-19

- Las mangas de la cazadora urbana se separan del costado y conservan el borde de los puños en su sitio al apuntar y recargar. Con la complexión alta, el antebrazo deja paso al torso en los giros amplios.
- Se amplían las pruebas de movimiento, con comparación del jugador y el residente bajo la misma luz. [Galería](qa/sleeves-v02045/README.md) · [Mediciones](specs/021-mangas-en-movimiento/evidence.md).

# v0.20.44 · Barrio del Mercado · 2026-12-19

- Cazadora urbana con menos volumen en la parte alta de la manga al subir la complexión. El cuello queda más bajo y la solapa acompaña a la camisa en los giros de cabeza.
- El pantalón entallado evita un cruce de la costura central durante la zancada de los personajes más delgados.
- Se amplían las comprobaciones del contorno y la iluminación de los hombros. [Galería del juego](qa/shoulders-v02044/README.md) · [Pruebas y límites](specs/020-caida-hombros/README.md).

# v0.20.43 · Barrio del Mercado · 2026-12-19

La cazadora urbana forma una curva más continua en el hombro y el codo al conducir. El panel derecho del vaquero conserva su orientación al elevar el muslo. En el pantalón entallado se ha suavizado el pliegue de la rodilla y corregido la marca del forro que asomaba por encima del calzado al dar una zancada. [Antes y después](qa/steering-fit-v02043/README.md) · [Detalles técnicos](specs/019-pliegues-en-movimiento/README.md).

# v0.20.42 · Barrio del Mercado · 2026-12-13

La cazadora urbana cede al adelantar los brazos para sentarse. La holgura se adapta a la complexión del jugador. Se corrigieron un pliegue invertido junto al bolsillo izquierdo del vaquero y el reflejo que dibujaba una raya clara bajo la chaqueta. [Secuencia del cambio](qa/urban-fit-v02042/README.md) · [Detalles técnicos](specs/018-holgura-urbana/README.md).

# v0.20.41 · Barrio del Mercado · 2026-12-13

Los dos pantalones reparten mejor el giro de la cadera en carrera y al sentarse. Se ajustó el bajo de la chaqueta entallada junto con el cierre y se dio más espacio a las mangas de la cazadora urbana. El vaquero ya no muestra un reflejo gris intenso en la cara interna del muslo al levantar la pierna. Se conservan las opciones del creador y las partidas. [Antes y después](qa/garment-motion-v02041/README.md) · [Pruebas y límites](specs/017-ajuste-prendas/README.md).

# v0.20.40 · Barrio del Mercado · 2026-12-13

El control **Contorno del rostro** modifica los pómulos, la nariz y la mandíbula sin arrastrar los párpados ni el pelo. El jugador y el residente comparten la respuesta de la piel a la luz. Los cortes Degradado alto y Undercut asimétrico respetan mejor la frente. En complexiones anchas se corrigió el cruce central de los vaqueros al caminar. Se mantienen las opciones y las partidas. [Pruebas y límites](specs/016-coherencia-jugador/README.md).

# v0.20.39 · Barrio del Mercado · 2026-12-13

El residente de la marquesina conserva el perfil de la sien, la nariz, las mejillas y las orejas cuando se aleja la cámara. Se corrigieron también los cruces entre las dos capas de la nuca en los modelos de calle y sus exportaciones. [Rostro a distancia](specs/015-rostro-a-distancia/README.md).

# v0.20.38 · Barrio del Mercado · 2026-12-10

El residente del Mercado parpadea al caminar y al detenerse. El borde del párpado cubre el iris y vuelve a dejar visible la dirección de la mirada. [Parpadeo en la calle](specs/014-parpadeo-del-residente/README.md).

# v0.20.37 · Barrio del Mercado · 2026-12-06

El residente orienta los iris hacia el jugador cercano. El movimiento usa el pigmento del modelo de Higgsfield y se revisa con Aurora en la acera del Mercado. [Especificación](specs/013-mirada-del-residente/README.md).

# v0.20.36 · Barrio del Mercado · 2026-12-06

- El corte entallado del jugador incorpora el relieve de mangas y perneras del residente en los hombros, codos y rodillas. Se puede examinar al caminar y al agacharse en la visita de Aurora al Mercado.

# v0.20.35 · Barrio del Mercado · 2026-12-03

- Nómada y Aurora ganan mechones más finos y una coronilla cerrada. El material descompone las puntas y suaviza el reflejo según la dirección del pelo.
- El control de volumen mide el pelo que hay sobre el cráneo para que los laterales cortos conserven su implantación al comprimir el corte.

# v0.20.34 · Barrio del Mercado · 2026-12-02

- El jugador recupera detalle de la piel Aksel en párpados, mejillas, nariz y labios. Las cejas siguen el relieve de la frente y dejan piel visible entre los pelos.
- La pupila se contrae de día y se abre de noche. Un limbo más fino deja ver mejor el color elegido para el iris.
- El residente del Mercado recupera el detalle de ambas cuencas y de los iris del original de Higgsfield en sus dos mallas de calle.
- En los GLB del jugador, la línea de nacimiento del pelo y las cejas conservan su cobertura. La raíz y las mechas tienen rugosidad propia. El estudio de Blender incorpora primeros planos a la misma escala para Nómada, el residente y Aurora.

# v0.20.33 · Barrio del Mercado · 2026-12-02

- La luz sobre los ojos del jugador sigue el borde del párpado superior al mirar y parpadear.
- El residente usa los mapas de 1024 × 1024 del mismo civil de Higgsfield que viste al jugador urbano. Se pueden exportar sus dos mallas de calle con las seis animaciones.
- En el corte urbano, el ribete de la camiseta pasa por debajo de las solapas de la chaqueta y mantiene su propio color al teñirla. El vaquero se estira menos en la cadera al sentarse.
- La exportación editable del corte entallado lleva el color, la rugosidad y el relieve del tejido que se ve en el juego. Blender puede iluminar por separado los paneles, las costuras y los pliegues de Aurora.
- El GLB de Aurora conserva los matices cálidos en las partes más claras del rostro. El exportador comprueba el pigmento del perfil antes de convertirlo a la textura de color.
- El calzado y la sombra de los peatones nativos toman la altura de la acera al caminar.

# v0.20.32 · Barrio del Mercado · 2026-12-02

- Dos cortes en el creador y en la edición durante la partida. Urbano adapta la chaqueta, la camiseta, los vaqueros y los zapatos del residente a la complexión del jugador. Entallado añade costuras, paneles y pliegues a las prendas originales.
- Los iris siguen la curvatura del ojo, los párpados se encuentran al parpadear y las cejas siguen el relieve de la frente. Los once peinados comparten el tratamiento de raíz y puntas.
- Cada partida guarda el corte y los dos tintes. Al importar una apariencia anterior se aplica Urbano con los colores, rasgos y peinado guardados.

# v0.20.31 · Barrio del Mercado · 2026-11-26

- El residente desacelera en el último paso y coloca los dos pies para la media vuelta. El GLB y ambas mallas del juego incluyen las frenadas con apoyo izquierdo y derecho.
- El sedán conserva la posición y la orientación de sus cuatro ejes al pasar a la malla lejana. La dirección, la rodadura y la inclinación de la carrocería siguen siendo visibles a partir de 66 m.
- La luz de las vitrinas de esquina alcanza las baldas y la mercancía al anochecer.

# v0.20.30 · Barrio del Mercado · 2026-11-26

- El residente da media vuelta en cinco pasos al llegar a la marquesina y a la esquina. El claxon puede acelerar la maniobra en curso.
- El modelo de Higgsfield incorpora la acción `Giro` en el GLB y en las dos mallas del juego. Dura 1,4 s al paso normal.

# v0.20.29 · Barrio del Mercado · 2026-11-26

- Un residente recorre los 19 m de acera entre la parada del Mercado y la esquina. Espera en ambos extremos y corre al oír un claxon cercano.
- El personaje 3D de Higgsfield tiene dos mallas de juego y tres animaciones con transiciones. El GLB de autoría incluye la corrección del pantalón en las rodillas.
- Las marquesinas tienen un difusor bajo la cubierta. Su luz aumenta al anochecer y cae con la distancia hasta los cuatro metros.
- Los zapatos y la sombra del jugador siguen la altura de la acera y del bordillo. El equipo en mano se eleva con el cuerpo.

# v0.20.28 · Barrio del Mercado · 2026-11-26

- Taller del Mercado y marquesinas con malla Higgsfield, mapas de material integrados y dos niveles de detalle.
- Vitrinas de esquina con producto y profundidad interior, visibles desde dos aceras.
- Ruedas del sedán con radios bifurcados, disco y pinza. La palma sigue el tirador al entrar.
- Dos animaciones corporales en el GLB de autoría del personaje Higgsfield.

# v0.20.27 · Coherencia · 2026-11-26

La chaqueta conserva los vértices fuente del escote y de su unión con el torso en los niveles de detalle intermedio y lejano. Ambos niveles comparten una sola malla de 3.965 triángulos.

# v0.20.26 · Coherencia · 2026-11-26

El tirador se mantiene unido al panel de la puerta al abrirse o cerrarse, incluso con daño lateral o con la suspensión inclinada.

# v0.20.25 · Coherencia · 2026-11-25

La chaqueta en LOD2 comparte la malla intermedia existente para conservar su
cobertura cervical. El resto del personaje mantiene sus LOD y la selección por
distancia. Se elimina el buffer de chaqueta LOD2 anterior; aumenta el número de
triángulos dibujados por instancia lejana, con presupuesto explícito.

[Contrato y límites](docs/project/COLLAR-LOD.md). Las intersecciones anteriores
de fuente/LOD1, pequeños márgenes negativos medidos, la aceptación artística y
el rendimiento físico siguen pendientes.

# v0.20.24 · Coherencia · 2026-11-25

Corrige la abertura posterior de la nuca en LOD2 uniendo los grupos de vértices
separados sólo por UV, con normales e influencias idénticas. Conserva las islas
de textura, LOD0/1 y el número de triángulos. Añade regresiones geométricas y
capturas de diez poses cervicales al gate de personajes existente.

[Contrato y límites](docs/project/LOD-SEAM-CONTINUITY.md). La intersección entre
cuello y chaqueta queda pendiente; no implica aceptación artística ni AAA.

# v0.20.23 · Coherencia · 2026-11-25

Atlas facial reparado integrado en el renderer nativo, color cervical horneado y
base tangente ortonormal. Las nuevas UV conservan geometría, rig y simplificación
LOD. Los mapas embebidos y la exportación GLB actual comparten procedencia y
fuerza de normales; las fuentes históricas y partidas se conservan.

[Contrato, reproducción y límites](docs/project/NATIVE-FACE-ATLAS.md).
La aceptación artística y el rendimiento físico siguen pendientes. Los dos
modelos Higgsfield son candidatos de autoría separados del personaje canónico.

# v0.20.22 · Coherencia · 2026-10-01

Escopeta ↔ revólver conserva pose y pieza durante cambio libre y cancelación de
recarga, incluido selector congelado y reselección durante retorno. Reutiliza el
sistema existente, sin cambiar munición, partidas, geometría, rig ni el renderer.
No retrasa disparo, selección o nueva recarga. La cobertura del productor existente
incorpora cuatro secuencias, sin aumentar timeouts ni añadir runners.

[Plan y límites](specs/003-weapon-contact/plan-shotgun-revolver-handoff.md).
Se retiraron las ramas históricas auditadas con autorización renovada del usuario
y respaldo completo restaurado. [Recuperación](docs/project/BRANCH-CLEANUP.md).
La integración y la evidencia final se consultan en el PR vinculado desde #6.

# v0.20.21 · Coherencia · 2026-09-30

Pistola ↔ escopeta conserva pose y pieza mostradas en cambio libre y desde
recarga, incluida vista congelada y reselección. Reutiliza la transición existente
sin retrasar acciones, modificar munición, partidas, geometría o rig.
No altera la optimización gráfica de #59.

Regresiones de ocho estados y cuatro configuraciones, caché fría/inicializada y
cuatro secuencias adicionales en el renderer existente. Conserva los veinte casos
anteriores y sus guardas. [Plan](specs/003-weapon-contact/plan-pistol-shotgun-handoff.md).
CI e integración se registran en el PR correspondiente, no se anticipan aquí.

# v0.20.20 · Coherencia · 2026-09-29

Variante del fragment shader para lotes estáticos con materiales básicos comprobados.
Conserva la ruta general para personajes, datos dinámicos, mixtos o desconocidos.
Elimina trabajo de materiales detallados imposible en esos lotes, sin quitar
geometría, reducir resolución o cambiar iluminación, sombras o capturas.
No cambia controles, campaña, munición, assets, rig ni partidas.

Trece regresiones nuevas cubren clasificación, selección, uniforms y recursos.
Las sondas controladas son evidencia local, no FPS ni una aprobación anticipada
de las suites completas. [Plan](specs/001-reliability/plan-static-material-program.md).
El estado real de CI, revisión e integración está en el PR vinculado desde #6.

# v0.20.19 · Coherencia · 2026-09-28

Pistola ↔ SMG conserva pose y pieza mostradas en cambio libre y desde recarga,
selector congelado y retorno. Reutiliza captura/montaje de0.90 s y caché canónica,
sin alterar acciones lógicas, munición, geometría, rig o partidas.

El arco de 0.08 m falló a −7.772 mm en chaqueta. Se verifica 0.12 m sólo para esta
pareja, manteniendo la tolerancia de 2 mm. Los bucles existentes suman64 casos
dirigidos y152 poses de culata. Se mantienen exclusiones de terceros modelos.
El catálogo gráfico pasa de 94 a 112 checks, veinte secuencias distribuidas entre
los mismos tres jobs (48 + 31 + 33), sin elevar límites ni quitar guardas.
[Plan](specs/003-weapon-contact/plan-pistol-smg-handoff.md). Consultar el PR
vinculado en #6 para CI, revisión e integración reales, no inferirlas del conteo.

# v0.20.18 · Coherencia · 2026-09-28

SMG ↔ revólver desde recarga conserva pose y pieza visibles usando captura,
montaje y retorno existentes. Mantiene acciones lógicas inmediatas, munición,
partidas, caché canónica y rechazo de terceros modelos todavía mostrados.

Las regresiones existentes cubren fases activas, selector congelado, retorno,
reselección y caché fría/inicializada. Sight conserva sus 84 checks y añade diez,
en el tercer job existente: 40 +26 +28. No modifica los workflows, los límites
de tiempo, la geometría ni las tolerancias. La transición es cosmética, no una
recarga mecánica certificada. [Plan y criterios](specs/003-weapon-contact/plan-smg-revolver-reload.md).
La evidencia de CI e integración del HEAD está en el PR vinculado desde #6.

# v0.20.17 · Coherencia · 2026-09-28

SMG ↔ revólver libre conserva la pose mostrada usando captura/montaje existentes.
Mantiene acciones lógicas inmediatas y excluye recargas activas, piezas retornando
y terceros modelos mostrados para esta nueva pareja. El arco de 0.08 m fue
rechazado por penetración muestreada de 4.068 mm en chaqueta. Se adopta 0.12 m
sólo tras verificar la geometría de SMG, conservando el límite de 2 mm.

El catálogo gráfico único añade dos casos y ocho checks a la capacidad del job
existente sight-revolver-reload: 40 + 26 + 18 = 84, catorce secuencias. No agrega
jobs ni eleva límites o tolerancias. [Plan](specs/003-weapon-contact/plan-smg-revolver-free.md).
Integración/CI y verificación posterior se registran en el PR del HEAD exacto.

# v0.20.16 · Coherencia · 2026-09-27

Rifle ↔ revólver desde recarga reutiliza la captura de pose y pieza visible,
el retorno cosmético de 0.90 s y la caché canónica existente. Conserva selección,
cancelaciones, munición, partidas y prioridad inmediata de disparo/nueva recarga.
Mantiene excluido un tercer modelo mostrado ajeno a la pareja.

La regresión existente cubre 128 casos dirigidos y 304 poses de culata, siete
fases de recarga, selector congelado, reselección de pieza retornando y caché
fría/inicializada. Sight conserva los 66 checks anteriores y añade diez en
una partición disjunta: 40 + 26 + 10, doce secuencias de 61 estados cada una.
Las cinco guardas compartidas siguen siendo bloqueantes y se cuentan una vez.
Sin cambios de rig, geometría, solver, tiempos lógicos o guardados. Se mantienen
1800 s por productor y 40 minutos por job, con mayor presupuesto agregado de
runners. [Plan y límites](specs/003-weapon-contact/plan-rifle-revolver-reload.md).
Verificación remota e integración pendientes al escribir esta candidata.

# v0.20.15 · Coherencia · 2026-09-27

Intercambio **libre rifle ↔ revólver**, conservando la pose mostrada, las
palmas, coordinación corporal y dedos. Reutiliza el montaje de 0.90 s y el
arco frontal existente, medido para esta pareja sin relajar la tolerancia.
Selección, cancelaciones y acciones reales inmediatas. Recarga activa,
devolución de pieza pendiente y otro modelo mostrado quedan excluidos.

Tres tests Node adicionales y extensión de los observadores existentes,
selector congelado, reversión antes/después del reemplazo, marcha, prioridad
y persistencia. Sight conserva sus 58 checks y añade ocho: 40 base + 26 cruces,
diez secuencias, 61 estados por intercambio. No cambia workflows, presupuesto,
geometría, rig, munición ni partidas. [Plan y límites](specs/003-weapon-contact/plan-rifle-revolver-free.md).
Resultados completos e integración: [HANDOFF](docs/project/HANDOFF.md) y PR
del HEAD exacto. Una candidata no implica CI ni publicación aprobadas.

# v0.20.14 · Coherencia · 2026-09-27

El ajuste canónico de los dedos deja de depender del primer equipo mostrado.
Durante rifle ↔ pistola se conserva el cargador anterior, pero su superficie
transitoria ya no inicializa el perfil de la nueva arma. Misma caché de cuatro
entradas, sin precalentamiento, nuevas claves o cambios de geometría, gameplay,
munición, huesos, acciones prioritarias o partidas.

Cuatro regresiones comparan procesos fríos e inicializados, ambas direcciones,
libre/recarga y dos configuraciones. Se comparan ajustes, matrices completas,
palmas y piezas. [Plan y límites](specs/003-weapon-contact/plan-finger-cache-order.md).
Estado de verificación e integración: [HANDOFF](docs/project/HANDOFF.md).

## QA integrada de 0.20.13

PR #50 (`7231aa5`) distribuyó sight en 40 + 18 comprobaciones. Su PR y su
push aprobaron, incluidas ambas particiones, benchmark y Pages. El timeout
anterior de #49 permanece como fallo histórico. No volver a implementar #50.

# v0.20.13 · Coherencia · 2026-09-27

Primer cruce rifle ↔ pistola, libre y desde recarga: continuidad de la pose
visible, coordinación corporal, dedos y cargador anterior. Arco cosmético de
0.90 s con 4 cm frontales adicionales sólo en esta pareja, tras reproducir una
penetración muestreada de chaqueta. No se relajan umbrales ni se cambian piezas,
huesos, controles, disponibilidad, munición, cámara, física o partidas.

Siete regresiones dirigidas; sight conserva sus 40 checks y añade 18 mediante
cuatro secuencias con tecla real. Otros cruces y criterios globales permanecen
pendientes. [Contrato y límites](docs/project/CROSS-FAMILY-HANDOFF.md).
Verificación completa e integración: consultar el PR del HEAD exacto.

# v0.20.4 · Coherencia · 2026-09-23

La excursión longitudinal de los pies se atenúa al acercarse al reposo, como su
elevación e inclinación. Evita la caída brusca del cuerpo al frenar a velocidad
baja, sin cambiar simulación, longitudes óseas, controles o datos persistentes.
Pruebas de fase/velocidad, trayectoria normal sin cambios y parada nativa.
La revisión de superficies de equipo sigue separada. [Detalle](docs/project/GAIT-REST.md).

## Historial conservado

# v0.20.1 · Coherencia · 2026-09-18

## 0.20.3 · Familias largas

Coordinación ocular, apoyo de prenda y filtro de presentación para SMG, escopeta y sniper. Geometría de culata por familia, validación de superficies ampliada y transiciones continuas. Rifle, recurso humano, munición y partidas conservados. Validación final del HEAD e integración registradas en su PR.

Parche parcial de #6 / #21: pistola y revólver colocan su montaje según el ojo articulado durante el apuntado, conservando las superficies relativas de manos y objeto. El retroceso se aplica alrededor de la empuñadura sobre la referencia estable. Recarga/equipamiento liberan la alineación gradualmente. Los límites de alcance tienen prioridad en poses extremas. Sin cambios de malla, pesos, esquemas o reglas de munición. Armas largas y ópticas mantienen su postura anterior.

La revisión final incluye el primer intervalo al equipar y apuntar: preparación visual gradual de armas cortas, sin retrasar el disparo o la transferencia de munición. En neutral, el máximo medido a 60 pasos/s pasa de 76.70 a 26.21 mm. Se añaden cuatro regresiones y dos comprobaciones del renderer.

[Plan y alcance](specs/003-weapon-contact/plan-sidearm-sight.md). La aceptación requiere pruebas y CI del commit exacto, no esta nota.

# v0.20 · Coherencia · 2026-09-16

Versión de producto 0.20.0, prototipo. Fuente canónica en `version.json` e identificación coherente en inicio, pestaña, pausa y `build-info.json`. Construcción determinista con `--check` no mutante. No se cambian esquemas ni claves de guardado.

Consolida los cambios integrados desde la publicación de v0.19: QA portable, persistencia HTTP nativa, recuperación WebGL y protección de generaciones retiradas, benchmark de personajes, pesos de mangas, codos ópticos, contacto de falanges y pulgares y apoyo entre manos en armas cortas. Añade el correctivo de contorno de la unión palma/pulgar recuperado de la rama pendiente.

La última corrección modifica sólo posición/normal de una zona de piel, hasta 4 mm, preservando el apoyo palmar medido, pesos, UV, topología y 49 huesos. Mantiene las reglas y animaciones existentes. Alineación ojo/mira, aprobación artística y vertical slice siguen abiertas en #5/#6/#7. [Guía](docs/v020/GUIA.md).

### Revisión de publicación de 0.20.0

Se fijan los saltos de línea de texto mediante `.gitattributes` y se comprueba el checkout con las tres políticas de `core.autocrlf`. Evita diferencias de huella debidas sólo a CRLF; medios binarios, contenido del juego y formato de partidas no cambian.

# v0.19 · Contacto articulado · resumen histórico

Montaje palmar del equipo, posturas coordinadas, índice independiente, recargas y selector translúcido. Base original importada en `23f9e9d`. La evidencia de esa entrega permanece en `docs/v019/` y `qa/v019/`; no se atribuye a v0.20.

# v0.18 · Manejo y contacto · resumen histórico

Orientación de muñecas, apoyos por familia, retroceso y manipulación de piezas visibles. Guía y límites originales en `docs/v018/`.

# v0.17 · Arsenal

Catálogo de catorce opciones, celdas y munición por partida, armas originales compartidas, poses de uso/recarga, Gauss cargable, EMP temporal y binoculares con zoom real y GPS. Pruebas actuales y límites en `docs/v017/VERIFICACION.md`. Se conservan personajes y perfiles de Rasgos v0.16.

# v0.16 · Rasgos

- Ajuste cervical corto con pivotes coherentes, sin comprimir el rostro.
- Giro deliberado distribuido parcialmente hacia el tórax para reducir torsión localizada.
- Once opciones de cabello con geometría/LOD compartidos y cejas separadas.
- Longitud cervical, volumen de pelo y vinculación de cejas editables y persistentes.
- Compatibilidad de perfiles anteriores y biblioteca de partidas preservada.
- Pruebas de CPU/GPU, geometría real, editor, catálogo, campaña y bucle continuo.

# v0.15 · Integración cervical

Nueva masa cervical en ancho y profundidad, perfiles distintos de nuca/garganta y transición submandibular gradual. Complexión vinculada al cuello sin alterar huesos o colisionadores, grosor independiente acotado y abertura de chaqueta/cierre sincronizados. Revisión de pesos para reducir compresión bajo el mentón en giro combinado. Normales del morph de cuerpo calculadas con Jacobiano completo. Misma topología, rig de 49 huesos, juego, creador y catálogo. Detalle y límites en `docs/v015/`.

# v0.14 · Equilibrio cervical

Corrección dirigida del abultamiento cervical inferior a la mandíbula, nuevas influencias regionales que mantienen rígido el mentón, normales continuas y transición de pigmento/rugosidad. Grosor de cuello y abertura de prenda sincronizados, con normal corregida por el Jacobiano del morph. Cuello y cabeza coordinados sin alterar objetivos de muñeca, pies ni reglas físicas. Dos estudios de revisión cervical en el creador. Caída del borde exterior del hombro moderada. Se conservan la topología y las otras partes, catálogo, campaña y mundo. Detalle, pruebas y limitaciones en `docs/v014/`.

# v0.13 · Movimiento orgánico

Apoyos posteriores a pose del torso, contacto talón/punta continuo, memoria visual acotada de pies, cadencia compartida por distancia real, brazos de carrera y respiración. Objetivos de volante alcanzables y perfiles de dedos por contexto. Superficies de prendas suavizadas sin inflación geométrica y normales de manos continuas. Microdetalle ligado al modelo con filtrado, ojos esféricos y mirada intermitente. Estudio con poses de conducción/alcance, enfoque de pies y cámara lenta exclusiva del editor. Se preservan creador, biblioteca de 12 historias y mundo. Detalle de límites y pruebas en docs/v013.

## Historial anterior

# v0.12 · Continuidad anatómica

* Cuello con base torácica y contorno cervical corregido. Abertura de la chaqueta y unión torso/mangas suavizadas.
* Muñecas/palmas más contenidas, uñas ajustadas al dorso real, detalle procedural de piel.
* Skinning por cuaterniones duales sobre el mismo rig de 49 huesos para todo el reparto.
* Grosor de cuello, inspección cercana, iluminación de estudio y comparación no destructiva en el creador.
* Búsqueda de partidas/personajes y orden por nombre, actividad o progreso. Catálogo y respaldo anteriores conservados.
* HTML y modelo GLB reproducibles, pruebas actualizadas y comparaciones del renderer.

# Cambios

## 0.11 · Identidad

- Editor inicial y edición desde Pausa con simulación de vista previa aislada y render WebGL real.
- Cuatro estilos base, nombres, complexión acotada, contorno facial, colores y cuatro variantes de pelo.
- Suavizado de perfil de prendas, volumen torácico/abdominal y collar. Rig y manos de v0.10 conservados.
- Aplicación de apariencia por actor mediante textura compartida, con sombras coherentes y LOD.
- Doce partidas con IDs únicos, nombres y revisiones, guardado activo y copias independientes.
- Importación no destructiva de JSON individual, grupo y versiones anteriores.
- Renombrado, exportación, respaldo completo y borrado confirmado.
- Detección de almacenamiento denegado/cuota/datos corruptos/revisiones obsoletas, sin borrado automático.
- Recarga confirmada tras conflicto, cancelación de borrador y reversión si falla el guardado de apariencia.
- Se conservan campaña, policía, territorio, daño e interacciones con conductores.

Los cambios anteriores están documentados en `docs/` y `assets/`. No se renombra un recurso histórico como si fuera nuevo.
