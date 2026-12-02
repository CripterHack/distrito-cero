# Apoyo del reparto en la acera

En la semilla 1337, los 71 peatones nativos de la zona inicial aparecen sobre pavimento elevado a 0,145 m. En el recorrido de `ped:29`, el elenco de v0.20.32 colocaba la suela de apoyo 13 cm por debajo de la acera y la sombra 15,5 cm por debajo. Ahora la suela apoyada llega al plano del pavimento y la sombra se dibuja 3 mm por encima.

La [comparación](apoyo-en-la-calle.jpg) muestra dos cámaras de la misma calle a los 0,8 s de marcha. Para la [medición](mediciones.json) se tomaron 15 muestras cada 0,1 s. La posición, fase, velocidad, nivel de detalle y superficie coinciden en ambas ejecuciones. La altura se reconstruye con los vértices y la instancia de la suela leídos de los buffers de WebGL, más la paleta de cuaterniones duales del actor. El observador y la cámara están colocados para la inspección. El peatón conserva su ruta de simulación.

La prueba usa Chromium con SwiftShader y almacenamiento aislado. Desde la raíz del proyecto, `DC_QA_BROWSER=/usr/bin/chromium python3 tests/native_crowd_ground_browser.py --out artifacts/native-ground/current` mide el HTML construido. Para reproducir la comparación previa se añade `--root DIRECTORIO_V032 --baseline`, donde `DIRECTORIO_V032` contiene su `index.html`. Las pruebas de aceras, calzada, conductores sentados, estudio y recuperación de errores están en `tests/player-surface.test.cjs`.
