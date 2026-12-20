# Sonido de la calle, locomoción y equipo

[Mezclador](../../src/audio.js) · [Pruebas automáticas](../../tests/audio.test.cjs) · [Medidor en Chromium](audio.py)

## Diseño sonoro

En v0.20.53 los pasos eran un mismo tono cada 340 ms y un oscilador se encargaba del motor. Los eventos del arsenal usaban un solo tono por acción. El motor de Web Audio de v0.20.54 genera las capas de sonido en el dispositivo. No incluye grabaciones, servicios externos, paquetes de música ni voces de terceros.

- La suela golpea al cruzar cada medio ciclo de la marcha del personaje. La [postura de cada pie](../../src/character-motion.js) permite consultar el material superior de la [calle dibujada](../../src/frontier-renderer.js). El paso varía entre asfalto, pavimento y terreno blando. Cambian el nivel al correr o agacharse y la salpicadura al llover. Se omiten los pasos en el aire, al esquivar y durante el acceso al coche. El primer contacto después del salto produce un impacto más grave.
- El sonido de fondo cambia con el suelo. La lluvia usa dos fuentes filtradas y pequeños impactos separados. Dentro del coche baja la frecuencia de corte y se oyen golpes cortos de gotas sobre el techo.
- El motor combina combustión y escape con una estimación de carga y marcha a partir de la velocidad y la aceleración. Rodadura y fricción de frenado son independientes. Un pulso EMP silencia el motor afectado sin cortar el contacto de las ruedas con el asfalto.
- Se sitúan en estéreo el vehículo activo de tráfico más cercano y la patrulla en servicio más próxima, con atenuación por distancia y orientación de la cámara. El tono del tráfico sigue su velocidad radial. La patrulla queda fuera de la señal de alarma si está robada o si el EMP la ha desactivado.
- En el equipo se distinguen ataque, cuerpo y reflejos cortos del disparo, el giro de carga de Gauss y el pulso EMP. Los clics mecánicos de recarga se activan al cruzar el 24, 57 y 82 % del tiempo de la acción. Si se interrumpe, no quedan temporizadores que activen fases posteriores. La explosión usa la posición del último efecto de ese tipo, con un retardo máximo de 650 ms.
- La radio opcional mezcla percusión, bajo y acordes originales. Se conservan los avisos de recompensa y los controles de sonido y volumen del juego.

## Mezcla y límites

El grafo mantiene doce capas continuas, una tabla de ruido compartida de cuatro segundos y hasta 48 voces transitorias. Las fuentes cortas se desconectan al terminar. Un compresor común controla los picos antes del volumen general. Al pausar o silenciar se atenúa la salida y se interrumpen las colas. La pausa se aplica también al ocultar la pestaña, incluso si cesan los fotogramas. Los efectos observan los eventos y el estado del juego. El generador de variación es independiente de la simulación y no modifica inventario, física, partidas ni el reloj del mundo.

El cambio de marchas es una aproximación acústica. La dirección horizontal se calcula desde el personaje con el giro de cámara y no considera paredes ni altura. Los reflejos son breves capas sintetizadas. No se calcula la reverberación de cada edificio. En equipos sin panoramización estéreo se conserva la ruta mono. El ensayo necesita complementarse con escucha en dispositivos físicos y con evaluación de accesibilidad.

## Ensayo de 27 segundos

Se carga el HTML construido en Chromium con la creación de la ventana del juego diferida. La simulación, el despacho de eventos y el mezclador del juego alimentan un contexto de audio sin conexión a 48 kHz. La escena se prepara a 30 actualizaciones por segundo y Chromium redondea la pausa de cada actualización al bloque de audio. El volumen del juego se fija al 80 % en las dos versiones. Se comparan señales PCM sin normalización. El escenario permite repetir condiciones iguales, sin medir rendimiento de una partida ni retardo de los altavoces.

| Intervalo en segundos | Escena |
|---|---|
| 0–2,5 | Marcha sobre asfalto y coche en movimiento |
| 2,5–5 | Carrera sobre acera, lluvia, salto y aterrizaje |
| 5,2–10 | Conducción, claxon, paso de patrulla y frenada |
| 10,4–15 | Pistola y revólver con sus recargas |
| 15,2–20 | Ráfaga, carga, explosión y EMP |
| 20–24 | Radio |
| 24–27 | Pausa, silencio y regreso con claxon |

En Chromium 156.0.8078.79 se midieron 1.296.000 muestras por canal en cada versión. La actual registró 17 contactos, incluido un único aterrizaje, y un máximo de 14 voces transitorias simultáneas. Se comprobó la ausencia de pisadas en el aire. El valor de pico antes de cuantizar pasó de 0,2180 a 0,5692, con 1 como límite de escala. El incremento de volumen es relevante al escuchar las dos mezclas consecutivamente.

La tabla presenta el valor eficaz de la señal PCM de 16 bits en cada canal, izquierdo / derecho. La patrulla se desplaza de izquierda a derecha. Las últimas ventanas se toman tras la atenuación, con la lluvia activada.

| Ventana en segundos | v0.20.53 | v0.20.54 |
|---|---:|---:|
| Patrulla, 7,23–7,85 | 0,0335 / 0,0335 | 0,1391 / 0,1091 |
| Patrulla, 8,38–8,95 | 0,0365 / 0,0365 | 0,1103 / 0,1232 |
| Pausa, 24,30–24,98 | 0,0062 / 0,0062 | 0,0000 / 0,0000 |
| Silencio, 25,30–25,98 | 0,0001 / 0,0001 | 0,0000 / 0,0000 |
| Regreso, 26,20–26,90 | 0,0236 / 0,0236 | 0,0400 / 0,0388 |

Se verificó el grafo de audio y el estado de simulación que consume. Las medidas no expresan preferencia musical, calidad percibida ni volumen acústico en una habitación.

## Reproducción

En la raíz del proyecto se necesitan Node, Python 3, NumPy, Playwright y Chromium. Cada salida contiene un WAV y un informe JSON. Las cifras pueden cambiar ligeramente por diferencias de navegador y descodificación.

```sh
set -eu
node --test tests/audio.test.cjs tests/player-surface.test.cjs
python3 build.py --check
destino="$(mktemp -d)"
export DC_QA_BROWSER=/usr/bin/chromium
git show f79f745e87260b9a13535c8b29515faa274fd0af:index.html > "$destino/v53.html"
python3 specs/030-mercado-audiovisual/audio.py "$destino/v53.html" "$destino/antes" --reference
python3 specs/030-mercado-audiovisual/audio.py index.html "$destino/actual"
```
