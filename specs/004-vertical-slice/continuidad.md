# De la terminal de Vértice al muelle

[DC-018 · #7](https://github.com/CripterHack/distrito-cero/issues/7) · [Criterios de SPEC-004](spec.md) · [Prueba de continuidad](../../tests/terminal-story-continuity.test.cjs)

Esta prueba prepara SLICE-05, SLICE-06 y SLICE-07 con dos capítulos de la campaña existente, **La frecuencia** y **Última salida**. Permite comprobar qué conserva una partida entre un objetivo con tiempo, una persecución y una decisión. La propuesta de SPEC-004 continúa pendiente de los [hitos de personaje, contactos y mundo](../../docs/project/ROADMAP.md).

## Repetición en el juego

1. En **Mis partidas**, usa **Importar JSON** con [Antes de la terminal](antes-de-la-terminal.json). La importación y cada copia adicional consumen un espacio libre. Es un punto de partida sintético de la semilla 1337 con Río, apariencia de Aurora, prismáticos a 8× y ocho cartuchos en la pistola. Solo se ha preparado el punto de salida, a once metros de la terminal. Usa **Duplicar** para conservarlo.
2. A pie, sigue el objetivo hasta que aparezca **Iniciar la transmisión**. Pulsa E. Durante la transmisión abre **Pausa → Mis partidas**, pulsa **Guardar activa** y usa **Duplicar** en esa partida. Continúa en la activa y conserva la copia para comprobar el reinicio más tarde. Anota el dinero y la búsqueda. Al reabrir la partida interrumpida, el capítulo y la búsqueda persisten y hay que iniciar de nuevo la transmisión.
3. En la partida en curso, permanece junto a la terminal durante los doce segundos. Debe aparecer **Última salida** y abonarse $900 una vez. Guarda el progreso, cierra el juego y vuelve a abrirlo en el mismo origen. Comprueba que el próximo objetivo sea el muelle y que la búsqueda siga activa.
4. Prueba la salida a pie por la calle transversal junto a la terminal, sigue hacia el oeste y gira hacia el muelle. Usa Shift para correr. Si hay persecución, rompe la línea de visión y comprueba que la conversación se habilita al perder la búsqueda. Evita el viaje rápido. Registra los desvíos y cualquier bloqueo.
5. Antes de decidir, guarda y crea dos duplicados de la partida. Prueba **Publicar el archivo** en una copia y **Vender la clave** en la otra. Cierra y abre cada una. Anota el saldo, el nombre del personaje y el equipo. Comprueba que volver a hablar con Lía no vuelve a pagar el cierre ni modifica la otra copia.

## Ensayo reproducible

Desde la raíz del repositorio, con Node 24.22.3, ejecuta `node --test tests/terminal-story-continuity.test.cjs`. La partida inicial se generó con la serialización y validación del juego en [v0.20.48](https://github.com/CripterHack/distrito-cero/commit/6f08a7992ddab95cea35c5e1b356e3d02c60b732). Después de cargarla, todos los desplazamientos usan entradas de la simulación a 60 Hz con tráfico, obstáculos y policía activos. Los guardados pasan por `SaveStore` y se leen con instancias nuevas desde un almacén de cadenas en memoria.

La copia intermedia se toma tres segundos después de iniciar la transmisión. El cronómetro de subida y la interacción en curso son temporales. Se conservan el capítulo, el nivel de búsqueda y el dinero. Para probar la salida, la partida original termina la transmisión y guarda manualmente 0,4 s después del evento de autoguardado. La hora de salida importa. En una prueba exploratoria con reanudación justo al emitirse el evento, el mismo itinerario llegó al muelle con un nivel de búsqueda todavía activo.

En el ensayo de v0.20.49 la aproximación, la transmisión y la huida sumaron 107,55 s de simulación y 584,12 m a pie. El nivel interno de alerta al reabrir la partida fue de 63,80 y llegó a cero antes de decidir. La prueba terminó con una huida registrada, sin reapariciones ni viajes rápidos.

| Punto de control | Saldo al cargar | Estado de historia |
|---|---:|---|
| Durante la transmisión | $850 | La frecuencia, lista para reiniciar |
| Tras la transmisión | $1.750 | Última salida, con búsqueda activa |
| Publicar el archivo | $4.150 | Completada, «publicado» |
| Vender la clave | $6.750 | Completada, «vendido» |

Ambas decisiones parten de copias del mismo guardado en el muelle. Una segunda confirmación en cada copia no añade dinero ni emite otro evento de guardado. La partida previa a decidir se conserva íntegra.

El ensayo de Node comprueba el dato interno del desenlace, la apariencia y todo el inventario. Su alcance excluye el almacenamiento real del navegador, la claridad de los textos, el audio y la percepción de las manos durante el trayecto. Tampoco acredita una sesión humana de 10–15 minutos. Para aceptar el encargo siguen pendientes las rutas alternativas, el interior, la conducción y la conexión a periferia, la grabación continua, la revisión audiovisual, los ensayos con cinco participantes y las mediciones de rendimiento en el equipo de referencia.

## Comprobación de importación en Chromium

La [prueba de navegador](importacion.py) verifica el punto de salida y los dos guardados de la terminal con el importador de la interfaz. La [prueba de Node](../../tests/terminal-story-continuity.test.cjs) cubre por separado la huida y los dos desenlaces.

Desde la raíz del proyecto, con Python 3, Playwright para Python y Chromium, ejecuta lo siguiente. Ajusta la ruta de Chromium a la instalación local.

```sh
python3 build.py --check
DC_QA_BROWSER=/usr/bin/chromium python3 specs/004-vertical-slice/importacion.py
```

El servidor HTTP de prueba solo escucha en la interfaz local. Se usa un perfil temporal que se elimina al terminar y se bloquean las solicitudes a otros orígenes. La prueba verifica la huella del HTML recibido en ambos arranques. Tras inicializar WebGL, detiene el bucle de dibujo. Las entradas W, E y Escape se envían al navegador y el reloj de simulación avanza en pasos controlados de 1/60 s. El guardado utiliza el almacenamiento nativo de Chromium.

[Resultados de la importación](importacion.json). Se importó el JSON original desde **Mis partidas**, se abrió la partida, se inició la transmisión y se duplicó el guardado a los tres segundos. La activa recibió el autoguardado al completar los doce segundos. Tras cerrar y relanzar Chromium con el mismo perfil, el catálogo conservó exactamente los mismos bytes. Al abrir cada partida, se mantuvieron la apariencia, el equipo, el saldo, la posición y la búsqueda. En la copia intermedia volvió a estar disponible el inicio de la transmisión. La comprobación en navegador termina en la terminal y no mide el rendimiento de la GPU.
