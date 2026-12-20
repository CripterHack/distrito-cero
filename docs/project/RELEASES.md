# Identidad de producto y proceso de publicación

`version.json` es la única fuente de número de producto, nombre, canal y fecha. No cambiar los números de esquemas de datos al publicar un cambio visual. El nombre de un GLB histórico tampoco define la versión actual del juego.

`python3 build.py` genera `index.html` y `build-info.json`. El HTML incorpora `DC.BuildInfo` inmutable, metadatos y etiquetas visibles. El sidecar contiene tamaño y SHA-256 del HTML, además de la huella de sus insumos explícitos. `--check` no escribe: falla si falta o está desactualizada una salida. No introduce una llamada HTTP en runtime.

Una publicación exige pruebas aplicables, revisión de diferencias, documentación vigente, CI del PR, CI del push a master y comprobación del sitio público. El estado success de un PR no equivale al resultado de otro runner posterior. Conservar los fallos históricos, no reetiquetarlos ni reintentar hasta ocultarlos.

El número completo usa tres componentes, como `0.20.0`. La UI muestra `v0.20` cuando el parche es cero y muestra el parche cuando no lo es. La etapa sigue siendo `prototype`; aprobar otro canal requiere decisión de producto, no sólo editar el manifiesto.

Al actualizar versión, revisar README, índice de recursos, STATE, guía vigente, changelog y handoff. Los tests comparan las etiquetas vigentes con el manifiesto, sin exigir que los archivos históricos pierdan sus versiones originales. Los resultados nuevos de CI siempre identifican el SHA del HTML.

Para soporte, solicita la versión y el identificador que muestra Pausa. Recargar conserva datos del mismo origen. Borrar el almacenamiento local no es un procedimiento de actualización. GitHub Pages publica master por configuración existente, no cambiada por este proceso.

## Presentación del Mercado v0.20.54

HTML autónomo de 13.961.663 bytes, 48.760 más que v0.20.53. Se actualizan el sedán cercano y el kit de equipo. La mezcla y los efectos se sintetizan durante la partida. Se mantienen las partidas, la personalización y el esqueleto. [Comparación](../../qa/mercado-v02054/README.md) · [Verificación](../../specs/030-mercado-audiovisual/evidence.md) · [Reversión](../../specs/030-mercado-audiovisual/plan.md).

## Índice y pulgar derechos v0.20.53

El HTML autónomo ocupa 13.912.903 bytes. El gesto y la transferencia entre equipos se calculan al animar el personaje. El [kit de equipo](ASSETS.md) incorpora la nueva posición del tambor del revólver. Se conservan el esqueleto, las apariencias y las partidas. [Pruebas de reproducción](../../specs/029-indice-derecho/evidence.md) · [Reversión](../../specs/029-indice-derecho/plan.md).

## Mano izquierda y cargadores v0.20.52

Las nuevas trayectorias se calculan durante el juego. El HTML autónomo ocupa 13.911.238 bytes. No cambian los recursos de autoría, los esquemas de datos ni las reglas de munición. [Reproducción y resultados](../../specs/028-recarga-cargadores/evidence.md) · [Reversión](../../specs/028-recarga-cargadores/plan.md).

## Trayectoria de los prismáticos v0.20.51

Se revisan los oculares, el giro de las dos manos y el desplazamiento del codo. Se regenera el [equipo](ASSETS.md) antes de reconstruir el HTML de 13.909.640 bytes. Se conservan los esquemas de datos y las partidas. [Comparación con la versión anterior](../../specs/027-movimiento-prismaticos/evidence.md) · [Plan de reversión](../../specs/027-movimiento-prismaticos/plan.md).

## Contacto de las manos v0.20.50

El [ajuste de la pistola y los prismáticos](../../specs/026-contacto-manos/evidence.md) modifica el montaje durante la partida. No se añaden clips a los GLB. Se conservan el contrato de guardado y el catálogo de equipo. HTML autónomo de 13.908.476 bytes, SHA-256 `691dc02922014399593509386b57837c6e29082fc04aa3e169bc0ef67a122ba0`.

## Continuidad de equipo v0.20.49

Comprobar el [cambio de equipo](../../specs/025-continuidad-equipo/README.md) en el HTML generado. Repetir las tres comparaciones con la misma cámara y los controles de versión, contacto, exportación y guardados. Comprobar la importación de la [partida de prueba](../../specs/004-vertical-slice/antes-de-la-terminal.json) en un perfil de prueba. El gesto de cambiar de equipo pertenece al motor y no se incluye en los clips genéricos de los perfiles.

## Recarga de pistola v0.20.48

Comprobar la [trayectoria de la pistola](../../specs/024-recarga-pistola/README.md) en el HTML generado. Los clips de los perfiles de autoría no incluyen esta acción procedimental. Contrastar las mallas y los pesos de los perfiles con v0.20.47 y verificar por separado la posición de las manos en el juego. Conservar los guardados y la secuencia de orígenes de disparo.

## Manos y muñecas v0.20.47

Ejecutar `python3 tools/author_player_hands.py --check` y las pruebas de piel y uñas. En los dos GLB comprobar la textura de la mano y sus pesos. Comparar la recarga con el mismo encuadre y distinguir el cambio intencional de gesto en reposo de cualquier cambio en el resto del cuerpo.

[Manos y muñecas](../../specs/023-manos-anatomicas/README.md) · [Pruebas](../../specs/023-manos-anatomicas/evidence.md) · [Comparación en el juego](../../qa/hands-v02047/README.md)

## Cuello y puños v0.20.46

Comparar las huellas del HTML, las paletas y las tomas del motor. Revisar en la exportación la piel de los dos perfiles y la cazadora de Nómada frente a v0.20.45. Verificar pesos, índices, UV, animaciones y los dos niveles del residente. Se mantienen los esquemas de guardado y apariencia.

[Cuello y puños](../../specs/022-cuello-y-punos/README.md) · [Comparación en el motor](../../qa/collar-v02046/README.md)

## Mangas en movimiento v0.20.45

Contrastar el HTML con la huella de las capturas, las paletas de poses y el informe de WebGL2. Comparar las mallas de los cuatro GLB con v0.20.44 y comprobar los datos de autoría. El cambio es una corrección de tela en el motor. Los esquemas de partida y de apariencia se conservan.

[Mangas en movimiento](../../specs/021-mangas-en-movimiento/README.md) · [Sisa y codo en WebGL2](../../qa/sleeves-v02045/README.md)

## Hombros y cuello v0.20.44

Comprobar la huella del HTML en la serie de WebGL2 y validar los perfiles generados por el flujo de autoría del mismo commit. Los cambios se limitan a cazadora y camisa de Nómada y pantalón de Aurora. Confirmar que los dos niveles del residente permanecen iguales al descontar la etiqueta de versión. Sin migración de partida.

[Caída de los hombros](../../specs/020-caida-hombros/README.md) · [Comparación en WebGL2](../../qa/shoulders-v02044/README.md)

## Pliegues en movimiento v0.20.43

Correcciones en sisa, codo, cadera derecha, rodillas y forro de tobillo. Se conserva el esquema de partidas y el esqueleto de 49 huesos. [Pliegues en movimiento](../../specs/019-pliegues-en-movimiento/README.md) · [Giro y zancada](../../qa/steering-fit-v02043/README.md).

## Holgura del corte urbano v0.20.42

La manga acompaña el gesto de sentarse, se estabiliza el lateral del pantalón y se suaviza el reflejo de la cazadora. Se conserva el esquema de partidas. Para comparar con v0.20.41 usar la misma cámara y el mismo valor de complexión. [Holgura del corte urbano](../../specs/018-holgura-urbana/README.md) · [Secuencia de asiento](../../qa/urban-fit-v02042/README.md).

## Cadera y cintura del vestuario v0.20.41

Cambian los pesos de los vaqueros, las mangas y el costado urbanos, el bajo del entallado y el ajuste del cierre. Se mantiene el canal de prototipo y el esquema de partidas. Reproducir las poses de carrera y asiento en los dos cortes antes de comparar la versión publicada. [Ajuste de las prendas](../../specs/017-ajuste-prendas/README.md) · [Comparación en movimiento](../../qa/garment-motion-v02041/README.md).

## Contorno del jugador y luz del reparto v0.20.40

La entrega del 13 de diciembre de 2026 ocupa 13.597.452 bytes, 4.800 más que la anterior. SHA-256 del HTML `bff802cfcf3815670ba8c6d5545ba14a4ff3e784523a025b98d650f527811964`. Se conservan el esquema de guardado y los trece controles de aspecto. Los modelos editables de Nómada y Aurora se regeneran con el juego de esta versión. [Comparación y criterios](../../specs/016-coherencia-jugador/README.md) · [Guía del creador](../v020/GUIA.md).

## Rostro del residente a distancia v0.20.39

La entrega del 13 de diciembre de 2026 ocupa 13.592.652 bytes. La tabla de vértices compartidos pasa de 8.276 a 8.145 entradas. El HTML disminuye en 1.875 bytes y los dos búferes de vértices decodificados crecen en conjunto 97.536 bytes. La versión de las partidas se conserva. [Mediciones de las mallas](../../specs/015-rostro-a-distancia/README.md) · [Pruebas](QA.md).

## Parpadeo del residente v0.20.38

El HTML de 13.594.527 bytes tiene SHA-256 `52da1a1b6793c61f8cfa9fbd5e75a6fd69048e042a70dc7bac24dacc8e9fd505`. La versión incorpora el ciclo de parpadeo del residente y el pigmento de sus párpados en la textura orbital. La descarga reúne seis GLB editables con ojos abiertos, entrecerrados y cerrados en los dos niveles de detalle. La exportación de control comprueba también las fijaciones laterales, hasta catorce GLB. La comprobación de la entrega coteja el HTML y el manifiesto con la rama publicada. [Criterios y reproducción](../../specs/014-parpadeo-del-residente/README.md) · [Seguimiento de integración](https://github.com/CripterHack/distrito-cero/issues/5).

## Mirada del residente v0.20.37

La distribución de 13.580.760 bytes incluye el rostro corregido en ambos niveles de detalle y el atlas ocular del residente. El SHA-256 del HTML es `e87299cfc5bf0effeeb7638abb680c325726017f9b3f04f2a26aed43356df547`. La verificación pública coteja tanto el HTML como `build-info.json` con la revisión de `master`. La integración y las ejecuciones finales se registran en el seguimiento del reparto. [Criterios y modelos](../../specs/013-mirada-del-residente/README.md) · [Issue #5](https://github.com/CripterHack/distrito-cero/issues/5).

## Vestuario entallado v0.20.36

El PR #80 continúa la entrega del Mercado con el ajuste del corte entallado, su exportación y la prueba de la visita de Aurora. El HTML de 13.537.085 bytes tiene SHA-256 `a6481a7358482ce4a3374e95aee6bc36a8d1b30cd6f469fa5b23f0dbf087e88b`. La comparación del contenido servido en Pages utiliza esta misma huella. El seguimiento del issue reúne los enlaces al PR y a la verificación de la rama principal. [PR #80](https://github.com/CripterHack/distrito-cero/pull/80) · [Seguimiento del reparto](https://github.com/CripterHack/distrito-cero/issues/5).

## Integración del Barrio del Mercado

La entrega v0.20.35 reúne las revisiones de v0.20.26 a v0.20.35. El PR #79 integró el cabello en la rama del reparto. El PR #78 integró ese historial en la rama principal el 6 de diciembre en `d020492`, después de superar las tres ejecuciones de CI del PR. [Resultado de la integración](https://github.com/CripterHack/distrito-cero/commit/d0204923a27b0be68e4b940008a5c55c0c6437ff). El punto de partida de la integración es `ba9997d` (v0.20.25). El árbol de `a510371` coincide con la entrega del #79 y contiene los commits de los PR #66 a #79. [Integración en master](https://github.com/CripterHack/distrito-cero/pull/78) · [Cabello del reparto](https://github.com/CripterHack/distrito-cero/pull/79).

El HTML de v0.20.35 ocupa 13.513.814 bytes y tiene SHA-256 `63435dad94d36f9d26e546bd30638c9dde45ab66651a9e00546e554a25943246`. Para comprobar una publicación, cotejar el HTML servido por Pages y su `build-info.json` con los dos archivos de la revisión en `master`. Las capturas del reparto y las pruebas de restauración de las partidas corresponden a ese contenido. [Evidencia de v0.20.35](../../specs/011-coronilla-y-mechones/README.md).

## Checkouts con distintas políticas de saltos de línea

La revisión previa a publicar v0.20 reprodujo otro caso: al clonar con `core.autocrlf=true`, Git convertía fuentes y HTML a CRLF. Aunque el código fuese equivalente, las huellas dejaban de coincidir y `build.py --check` fallaba. `.editorconfig` no controla el checkout de Git.

`.gitattributes` conserva LF en los archivos de texto y desactiva la conversión para medios/datos binarios. No modifica la configuración global del usuario, no introduce LFS ni altera el juego. `tests/release_checkout.test.py` crea repositorios temporales y comprueba las tres políticas `true`, `input` y `false`, los hashes del HTML/sidecar y una muestra binaria. El caso `true` falló antes del ajuste y los tres pasan después. Este ensayo reproduce la política de Git, no acredita el juego en un equipo Windows físico.

Ejecutar `python3 tests/release_checkout.test.py` junto a las pruebas de build antes de aceptar cambios de distribución. Una rama ya clonada puede conservar un archivo modificado localmente; no realizar resets destructivos para actualizarla.
