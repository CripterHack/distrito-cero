# Distrito Cero

Aventura criminal original de navegador con exploración, conducción y una ciudad procedural. **Versión jugable: v0.20.54 · Barrio del Mercado (`0.20.54`, prototipo).** JavaScript, WebGL2, Canvas 2D y Web Audio nativos. Un HTML autónomo, sin librerías externas, CDN, telemetría remota ni conexión obligatoria durante la partida.

El proyecto es un prototipo integrado en desarrollo. La dirección artística busca realismo, pero **no se presenta como un juego AAA terminado ni como fotorrealista**.

En [la comparación de v0.20.54](qa/mercado-v02054/README.md) se puede recorrer una misma calle a distintas horas, ver cómo cambia la zancada y examinar las piezas del coche y del equipo. Al jugar, prueba a pasar de la acera al asfalto con lluvia y escucha el motor desde dentro y fuera del coche. [Cambios y pruebas](specs/030-mercado-audiovisual/evidence.md).

## Empezar

```sh
git clone git@github.com:CripterHack/distrito-cero.git
cd distrito-cero
python3 build.py
python3 -m http.server 8080 --bind 127.0.0.1
```

Abrir `http://127.0.0.1:8080`. También se puede abrir `index.html` directamente como archivo local, pero no se debe asumir que dos rutas `file://` comparten guardados. El servidor local es una comodidad de desarrollo, no un servicio obligatorio del juego. **Exportar las partidas JSON antes de cambiar de versión, ruta, navegador o dispositivo.**

No hace falta instalar paquetes para construir el HTML. Python 3.12 y Node 22 son los objetivos del entorno de integración continua. Las dependencias de `requirements-dev.txt` son exclusivamente de autoría y pruebas.

## Estado jugable

[![Portada del Mercado con el jugador y el sedán bajo la lluvia](qa/mercado-v02054/portada.webp)](qa/mercado-v02054/README.md)

En v0.20.54 la [carrera](specs/030-mercado-audiovisual/movimiento.md) coordina el apoyo de los pies con la cadera y los brazos. En las [esquinas comerciales](specs/030-mercado-audiovisual/ciudad.md) se ven toldos, puertas y balcones desde ambas calles. La [ventanilla del sedán](specs/030-mercado-audiovisual/vehiculos.md) abre con la puerta. Los [sonidos](specs/030-mercado-audiovisual/audio.md) de la calle y del [equipo](specs/030-mercado-audiovisual/equipo.md) siguen los movimientos y las acciones de la partida.

En v0.20.53 el [índice derecho](qa/index-v02053/README.md) rodea el borde del cargador al flexionarse. Al cambiar de equipo con el dedo aún cerrado, el movimiento continúa desde la postura visible. [Contacto y límites](specs/029-indice-derecho/evidence.md).

En v0.20.52 los cinco dedos de la mano izquierda siguen el [cargador de las armas largas](qa/reload-v02052/README.md) al extraerlo y devolverlo. La palma rodea el borde delantero y los dos equipos pesados se adelantan para dejar libre la cintura durante la extracción. [Ensayos de recarga y cancelación](specs/028-recarga-cargadores/evidence.md).

En v0.20.51 Nómada y Aurora levantan y bajan los [prismáticos](qa/optics-v02051/README.md) con un giro más gradual de las manos. Los oculares se alinean con las pupilas y las diez yemas conservan su apoyo al caminar. [Mediciones de movimiento y contacto](specs/027-movimiento-prismaticos/evidence.md).

En v0.20.50 los dedos acompañan al [cargador de la pistola](qa/reload-v02050/README.md) al recargar y cambiar de arma. Las dos manos sujetan los [prismáticos](qa/optics-v02050/README.md) por los tubos al levantar y bajar los brazos. [Mediciones y límites](specs/026-contacto-manos/evidence.md).

En v0.20.49 la mano izquierda devuelve el cargador al cancelar la recarga de pistola. Los brazos acompañan la bajada de los prismáticos y el destello coincide con la traza visible al disparar. [Comparaciones en el juego](specs/025-continuidad-equipo/evidence.md) · [Probar la continuidad desde Vértice](specs/004-vertical-slice/continuidad.md).

En v0.20.48 el jugador levanta la pistola antes de sacar el cargador. La mano izquierda se mantiene delante de la cintura durante la recarga, incluso en cuclillas. [Comparación de los dos cortes de ropa](qa/reload-v02048/README.md) · [Mediciones y límites](specs/024-recarga-pistola/evidence.md).

En v0.20.47 el jugador tiene manos nuevas. Los cinco dedos se doblan por separado, las uñas siguen las falanges y la muñeca entra en el puño de la cazadora al girar. [Comparación en el juego](qa/hands-v02047/README.md) · [Alcance y límites](specs/023-manos-anatomicas/evidence.md).

En v0.20.46 la cazadora urbana conserva el pliegue detrás del cuello al levantar el brazo para recargar. En ambos cortes, la muñeca gana volumen junto al puño y el dorso de la mano se une al antebrazo de forma más gradual. [Antes y después](qa/collar-v02046/README.md) · [Alcance y mediciones](specs/022-cuello-y-punos/evidence.md).

En v0.20.45 la cazadora urbana deja espacio al antebrazo cuando la mano se acerca al pecho. La tela se recoge en el interior del codo. Con la complexión alta, la manga se aparta del costado al girar el tronco. [Comparación con la versión anterior](qa/sleeves-v02045/README.md) · [Alcance y pruebas](specs/021-mangas-en-movimiento/README.md).

En v0.20.44 la manga urbana se estrecha de forma gradual al llegar al hombro. La solapa y el cuello acompañan mejor el giro de la cabeza. El pantalón entallado conserva la separación en la parte delantera del tiro al correr. [Antes y después](qa/shoulders-v02044/README.md) · [Alcance y límites](specs/020-caida-hombros/README.md).

En v0.20.43 la manga de la cazadora acompaña el giro del volante y el vaquero cede sobre la cadera derecha. En el corte entallado, la tela se dobla sobre ambas rodillas y el forro se queda dentro de la pernera al correr. [Comparación de las dos versiones](qa/steering-fit-v02043/README.md) · [Pruebas y límites](specs/019-pliegues-en-movimiento/README.md).

En v0.20.42 la cazadora urbana deja espacio al brazo al subir al coche. El vaquero acompaña el giro de la cadera izquierda. Al mirar la espalda, el bajo recoge un reflejo más suave. [Antes y después](qa/urban-fit-v02042/README.md) · [Pruebas y límites](specs/018-holgura-urbana/README.md).

En v0.20.41 los pantalones acompañan el giro del muslo al correr y sentarse. En el corte entallado, el bajo de la chaqueta cae sobre la cinturilla. En el urbano hay más espacio entre la manga y el costado. [Comparación de las prendas en movimiento](qa/garment-motion-v02041/README.md) · [Pruebas y límites](specs/017-ajuste-prendas/README.md).

En v0.20.40 puedes ajustar el contorno de la cara sin mover los párpados ni la raíz del pelo. Observa de perfil cómo cambian la nariz, la mandíbula y el mentón. [Comparación con el residente](qa/player-range-v02040/README.md) · [Modelos para Blender](assets/mercado-20261126/jugador-portatil.md) · [Guía del creador](docs/v020/GUIA.md).

En v0.20.39 el residente de la marquesina del Mercado conserva la forma de la cara al alejarte. Desde la visita de Aurora, acércate de frente para ver cómo te sigue con la mirada y parpadea. [Comparación a dos distancias](qa/market-face-lod-v02039/README.md) · [Partida de Aurora](specs/008-jugador-personalizable/partidas/aurora-entallado.json) · [Parpadeo del residente](specs/014-parpadeo-del-residente/README.md).

En v0.20.37, al cruzarte de frente con el residente del Mercado, sus ojos siguen tu posición y vuelven al frente cuando te alejas. El pigmento procede del personaje original de Higgsfield. [Visita de Aurora](specs/008-jugador-personalizable/partidas/aurora-entallado.json) · [Mirada del residente](specs/013-mirada-del-residente/README.md).

En v0.20.36, el corte entallado toma como referencia las arrugas de las mangas y las perneras del residente del Mercado. Puedes comparar ambos personajes en la visita guardada de Aurora. [Vestuario entallado](specs/012-pliegues-del-vestuario/README.md).

En v0.20.35 el remolino queda cubierto en Nómada y Aurora. Los mechones de Aurora siguen la forma de la cabeza hacia la nuca. El ajuste de volumen utiliza el grosor del corte sobre el cráneo y mantiene la implantación al mover el deslizador. [Cabello del reparto](specs/011-coronilla-y-mechones/README.md) · [Comparación en la calle](qa/cast-hair-v02035/README.md) · [Comparación en Blender](qa/cast-crowns-v02035/README.md).

En v0.20.34 se aprecia el pelo individual en el nacimiento de las cejas, la pupila responde a la luz de la calle y el jugador recupera el pigmento de su fuente anatómica en labios, mejillas y alas nasales. La revisión del civil utiliza el detalle de los ojos del original de Higgsfield. [Retratos en el juego](qa/cast-faces-v02034/README.md) · [Retratos en Blender](qa/cast-portraits-v02034/README.md) · [Criterios de comparación](specs/010-rostros-del-mercado/README.md).

El jugador y el residente del Mercado se pueden comparar en la misma acera al cambiar la luz de la ciudad. Los párpados dan sombra al ojo del jugador, el civil aprovecha el detalle del mismo juego de mapas que el vestuario urbano y el calzado de los demás peatones sigue las superficies de esa calle. [Rostros, escote y vídeo de marcha](qa/cast-lighting-v02033/README.md) · [Cambios y criterios de v0.20.33](specs/009-coherencia-personajes/README.md).

En **Pausa → Editar personaje → Vestuario → Corte** puedes elegir **Urbano** o **Entallado** y teñir por separado chaqueta y pantalón. El corte urbano viste al jugador con las prendas adaptadas del residente de Higgsfield. El entallado incorpora pliegues en mangas y rodillas. Ambos usan el rostro, la complexión y el peinado del creador. [Comparar al jugador con el residente](specs/008-jugador-personalizable/README.md).

En la parada del Taller del Mercado hay un residente con el personaje 3D de Higgsfield. Camina hasta la esquina, frena sobre un pie, reúne el otro y da media vuelta en cinco pasos sobre la acera. Si tocas el claxon con Q desde un vehículo cercano, acelera el giro y sale corriendo. [Ver el último paso y reproducir el recorrido](specs/007-mercado-braking/README.md).

Campaña dirigida y exploración libre, tráfico y persecuciones, vehículos conducibles con daño, objetos destruibles, regiones urbanas/futuristas/retro/rurales, creador de personajes con once opciones de cabello y catálogo local de hasta doce partidas con nombres. Arsenal ficticio con Gauss, EMP y binoculares. Las secuencias de acceso distinguen vehículos vacíos y ocupados. El selector de equipo es translúcido sobre la escena pausada.

| Acción | Control |
| :--- | :--- |
| Caminar / conducir | WASD o flechas |
| Correr / agacharse | Shift / X |
| Entrar, salir o cancelar acceso | F |
| Interactuar | E |
| Selector de equipo | Tab |
| Usar / apuntar / recargar | J o clic izquierdo / Z o clic derecho / L |
| Gauss / EMP / binoculares | 9 / 0 / B |
| Rendición / atlas / foto / pausa | Mantener R / M / P / Esc |

Guía vigente: [v0.20](docs/v020/GUIA.md). El arsenal y sus animaciones son ficción de videojuego, no instrucciones de uso o fabricación de equipamiento real.

## Versión e integridad actual

La versión visible se genera desde [version.json](version.json). [build-info.json](build-info.json) contiene el hash exacto del HTML y sus fuentes. Inicio, pestaña y Pausa comparten esa identidad; Pausa muestra el build corto. No cambia el esquema de partidas. [Proceso de publicación](docs/project/RELEASES.md).

## Documentación vigente

**[Empieza aquí](docs/START-HERE.md)** · **[Estado real](docs/project/STATE.md)** · **[Plan de desarrollo](docs/project/ROADMAP.md)** · **[Trabajo siguiente](docs/project/HANDOFF.md)**

[Arquitectura](docs/project/ARCHITECTURE.md), [recursos](docs/project/ASSETS.md), [calidad y pruebas](docs/project/QUALITY.md), [método spec-game-development](docs/spec-game-development.md), [backlog](docs/project/BACKLOG.md), [riesgos y decisiones](docs/project/RISKS.md), [licencias pendientes](docs/project/LICENSING.md).

Los agentes deben leer [AGENTS.md](AGENTS.md) y la [constitución](.specify/memory/constitution.md) antes de implementar. Las especificaciones nuevas están en `specs/`. Las carpetas `docs/v*` y `qa/v*` son evidencia histórica, no el plan actual.

## Construir y comprobar

```sh
python3 build.py --check
python3 tests/release_build.test.py
node --test tests/*.test.cjs
python3 tools/export_contact.py
python3 tests/contact_exports.test.py
```

Desde un checkout limpio, `python3 build.py --check` y `git diff --exit-code -- assets/dc019-equipment.glb` comprueban que las salidas están sincronizadas. Después de modificar fuentes, una diferencia es esperable: revisar y versionar las salidas generadas correspondientes, no ignorarla.

La CI ejecuta construcción reproducible, lógica y exportación. La verificación WebGL usa un entorno aislado y publica sus informes como artefactos. Los resultados actuales se consultan en [Actions](https://github.com/CripterHack/distrito-cero/actions), no se deducen de una cifra histórica. [Protocolo de QA](docs/project/QA.md).

## Integridad de la publicación

Se importaron **730 archivos** del ZIP final de v0.19, con **729 huellas** verificadas. Commit original de importación: `23f9e9d031c7a0ad270cd74ce0805ea0dfc385da`.

HTML de esa base: `3aa9a27f4941ea1c701069c61db133ab3c93087e35d833d4921ba25b8a4b059f` (8,839,156 bytes). ZIP original: `307c8fd0d3093eb7d16a3468470a2dfd20ffa12a654ecbe306f07f8aea8a1241`.

`SOURCE-MANIFEST.json` se conserva como **manifiesto del paquete importado**, no como un inventario actualizado de esta documentación. Git registra los cambios posteriores. Las fuentes, recursos, pruebas y evidencias originales se conservan. La importación automatizada fue de una sola vez y su workflow se retiró después.

## Alcance y derechos

Se han comprobado persistencia HTTP nativa con reapertura y recuperación WebGL en Chromium. Siguen pendientes cobertura completa de situaciones emergentes, GPU física, Safari/Firefox, móviles y sesiones prolongadas. La recuperación no garantiza que el driver nunca pierda contexto. Los vídeos de inspección avanzan el tiempo de forma controlada: no prueban FPS reales.

No se añadió una licencia global al proyecto sin decisión de su titular. Las atribuciones de recursos de terceros se preservan en `assets/ATTRIBUTION-*.md`. Ver [estado de licencias](docs/project/LICENSING.md). No se incluyen archivos de fuentes tipográficas, secretos, partidas personales ni credenciales de desarrollo.
