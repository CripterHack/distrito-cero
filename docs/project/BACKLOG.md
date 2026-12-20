# Backlog priorizado

Las filas del reparto recogen el trabajo comprobado hasta v0.20.54. La columna de estado se refiere a la capacidad completa. La versión que se está revisando y sus pruebas se consultan en [STATE](STATE.md) y [QA](QA.md).

| ID | Prioridad | Estado | Capacidad / salida | Dependencia |
| :--- | :--- | :--- | :--- | :--- |
| DC-001 | P0 | accepted | Harness portable, evidencia fresca; PR #8. Corrección adicional del staging en PR #11 | M0 |
| DC-002 | P0 | accepted | Guardado HTTP y reapertura nativa; PR #9 | DC-001 |
| DC-003 | P0 | accepted en alcance #3 | Conflicto entre páginas nativas y recuperación por copia/recarga; cuotas/corrupción conservan sus fixtures | DC-002 |
| DC-004 | P0 | accepted en alcance #4 | Recuperación WebGL con reanudación explícita; PR #10 | DC-001 |
| DC-005 | P1 | in-progress · #5 | Prioridad actual del reparto. [Coherencia del jugador frente al residente](../../specs/016-coherencia-jugador/README.md) al combinar todos los controles. La [costura central](../../specs/017-ajuste-prendas/README.md) pasa la prueba de carrera y asiento. [Manga, costado y cadera izquierda](../../specs/018-holgura-urbana/README.md) comprobados al sentarse. [Pliegues en movimiento](../../specs/019-pliegues-en-movimiento/README.md) cubre sisa al volante, cadera derecha, rodillas y forro. [Caída de los hombros](../../specs/020-caida-hombros/README.md) cubre cuello, solapas, manga y tiro al correr. [Mangas en movimiento](../../specs/021-mangas-en-movimiento/README.md) cubre apuntado, recarga y giro de cabeza. [Cuello y puños](../../specs/022-cuello-y-punos/README.md) cubre el inicio de recarga y la salida de la mano. [Manos y muñecas](../../specs/023-manos-anatomicas/README.md) cubre la anatomía y los agarres en recarga. Revisar la costura del ribete entallado en complexiones altas, los prismáticos, la manga al cambiar de arma, los contactos con el equipo y el coste en GPU física | M0 |
| DC-006 | P1 | in-progress · #5 | Dos perfiles del jugador y dos niveles de detalle del residente exportables para editar mallas, UV y pesos. El civil conserva [la misma cabeza en ambas mallas](../../specs/015-rostro-a-distancia/README.md). Falta revisar la procedencia del conjunto que se apruebe. [Modelos del reparto](ASSETS.md) | DC-005 |
| DC-007 | P1 | in-progress · #5 | Piel, párpados y cejas contrastados en la calle. El residente sigue al jugador cercano con la mirada y parpadea. Queda la revisión artística del conjunto bajo las mismas luces. [Párpados en el Mercado](../../specs/014-parpadeo-del-residente/README.md) | DC-006 |
| DC-008 | P1 | in-progress · #5 | Silueta, volumen y transiciones entre mallas del pelo comprobados en el Mercado. Falta medir en GPU física el coste de las capas superpuestas. [Marcha y distancia](../../qa/groom-motion-v02035/README.md) | DC-005 |
| DC-009 | P1 | in-progress · #6 | [Pistola](../../specs/026-contacto-manos/cargador.md), [prismáticos](../../specs/027-movimiento-prismaticos/marcha.md) y [cinco cargadores largos](../../specs/028-recarga-cargadores/evidence.md). [Índice derecho en nueve equipos](../../specs/029-indice-derecho/evidence.md). Revisar el meñique en la pistola y la recuperación del apoyo delantero | DC-006 |
| DC-010 | P1 | in-progress · #6 | [Retorno de la pieza al cancelar la recarga](../../specs/028-recarga-cargadores/marcha.md). Resolver cambios inmediatos con equipo pesado, interrupciones del alcance y el puño de Aurora | DC-009 |
| DC-011 | P1 | in-progress | [Transferencia de peso y seguimiento de la mirada](../../specs/030-mercado-audiovisual/movimiento.md). El residente del Mercado frena sobre el pie de apoyo y gira en la acera. Falta validar el conjunto de transiciones, incluido el asiento. [Último paso](../../specs/007-mercado-braking/README.md) | DC-006 |
| DC-012 | P1 | in-progress | [Entorno y luz del Mercado](../../qa/mercado-v02054/README.md). Comparación de los materiales del jugador y del residente bajo las mismas luces en la calle del Mercado. Se compararon los pliegues de mangas y rodillas al agacharse. Falta la aprobación del conjunto con vehículos y entorno. [Vestuario del Mercado](../../specs/012-pliegues-del-vestuario/README.md) · [Reparto en la calle](../../qa/cast-lighting-v02033/README.md) | DC-005 |
| DC-013 | P1 | proposed | Streaming por trabajos acotados y memoria | DC-001 |
| DC-014 | P1 | proposed | Superficie común de terreno, vías, pies y colisiones | DC-013 |
| DC-015 | P1 | proposed | Tráfico/peatones, cruces y recuperación de bloqueos | DC-014 |
| DC-016 | P1 | proposed | Percepción policial y escape reproducible | DC-015 |
| DC-017 | P1 | proposed | Destrucción, sonido, proxy y persistencia | DC-014 |
| DC-018 | P1 | proposed · #7 | Encargo de 10–15 minutos y playtest. [Guardado y reanudación en dos capítulos existentes](../../specs/004-vertical-slice/continuidad.md) como preparación | DC-010–017 |
| DC-019 | P1 | in-progress | [Pasos, tráfico, clima y equipo](../../specs/030-mercado-audiovisual/audio.md). Quedan señales accesibles para eventos fuera de campo y evaluación con altavoces y auriculares | DC-012 |
| DC-020 | P1 | proposed | Remapeo, gamepad y auditoría táctil/teclado | DC-001 |
| DC-021 | P1 | blocked | Benchmark de rendimiento en GPU/dispositivos físicos | Hardware identificado disponible |
| DC-022 | P2 | blocked | Licencia global y política de contribuciones | Decisión del titular |
| DC-023 | P2 | proposed | Beta, migraciones, sesiones largas y rollback | Gates M1–M8 |

## Seguimiento de los issues

- [#5 · Personaje patrón](https://github.com/CripterHack/distrito-cero/issues/5) conserva la revisión de anatomía y materiales, la procedencia del recurso aprobado y el presupuesto por nivel de detalle. Para el siguiente defecto visual, partir de las cámaras y comparativas del [handoff](HANDOFF.md).
- [#6 · Contactos y animación](https://github.com/CripterHack/distrito-cero/issues/6) sigue las fases de interacción y su continuidad por familia. El caso histórico de la membrana bajo el brazo de apoyo, `neutral--aim--neutral--front`, tiene diagnóstico, correctivo de pesos y capturas en [la revisión de mangas y tórax](GARMENT-BINDING.md).
- [#7 · Vertical slice](https://github.com/CripterHack/distrito-cero/issues/7) mantiene los criterios del encargo jugable, las decisiones al guardar y reanudar, el playtest y la medición en el equipo de referencia.

Los issues #2, #3 y #4 se cerraron para sus criterios de ejecución reproducible de QA, almacenamiento y recuperación gráfica, respectivamente.

## Prioridad

Primero pérdida de datos/crashes, luego acciones bloqueadas y defectos visibles repetidos, después coste y variedad. No introducir más armas, biomas masivos, multijugador o física completa de pelo/tela antes de esos gates. No mezclar una migración de guardados con remodelado en el mismo PR.

## Registro histórico de DC-009/DC-010

Cuatro perfiles no pulgares y apertura visual de recarga documentados en [FINGER-CONTACTS.md](FINGER-CONTACTS.md). No cierra #6. Próxima regresión: oposición/base del pulgar, preservando las correcciones de falanges, mangas y codos.

Avance de DC-009: oposición del pulgar integrada en la unidad descrita en [THUMB-CONTACTS](THUMB-CONTACTS.md), con cobertura limitada a referencias de empuñadura, apoyo delantero y pieza extraíble. No implica cierre de DC-009/010: mano-mano, zonas mixtas, ojo/mira y fases por familia siguen pendientes. Consultar PR/CI para estado efectivo de integración.

Actualización posterior a PR #17: la CI de master y Pages aprobaron la corrección de generaciones WebGL liberadas. DC-009/010 incorpora una unidad parcial de apoyo entre manos en armas cortas, con regresiones de contacto, disparo y recarga. Las zonas mixtas y coordinación ojo/mira siguen pendientes. No cerrar #6 ni adelantar la vertical slice por este cambio.

Actualización parcial DC-009: correctivo de contorno palma/pulgar sobre PR #18, con cohorte fija, receta idempotente y pruebas. No reemplaza el contacto físico completo ni cierra la revisión artística. Ojo/mira y otras fases de interacción mantienen prioridad después de verificar la superficie.

## Unidad de publicación v0.20

#19 controla versión canónica, construcción verificable y publicación. Integra el contorno recuperado de `91ba765` como avance de #6. #5/#6/#7 mantienen sus criterios pendientes. La identidad activa se consulta en `version.json`, no se infiere de evidencia histórica.

## Unidad #21 de DC-009/010

0.20.1 prepara la alineación ocular de pistola/revólver con contactos conservados. El alcance se verifica por PR/CI antes de integrar. No marca completas las armas largas, revisión artística, transiciones generales o vertical slice.
