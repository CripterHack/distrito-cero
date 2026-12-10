# El parpadeo del residente del Mercado

En la visita de Aurora de v0.20.37, el residente sigue al jugador con los ojos. En los primeros planos de la calle, el borde de cada párpado permanece fijo durante toda la secuencia. Esta revisión busca que el párpado superior cubra el iris y vuelva a descubrir la mirada del residente durante un encuentro. [Mirada en v0.20.37](../../qa/market-resident-gaze-v02037/README.md) · [Visita guardada](../008-jugador-personalizable/partidas/aurora-entallado.json) · [Issue #5](https://github.com/CripterHack/distrito-cero/issues/5).

## Criterios de revisión

| Situación | Qué comprobar |
| --- | --- |
| Aurora se detiene ante el residente | En una secuencia continua se distinguen el ojo abierto, el descenso del borde de las pestañas sobre el iris, el cierre y la reapertura. |
| Aurora se desplaza a un lado | Durante el cierre la piel oculta el iris. Al abrirse el ojo, la mirada corresponde a la posición del jugador. Las comisuras permanecen en su sitio. |
| El personaje cambia de nivel de detalle | Reproducir las mismas fases con ambas mallas, la misma pose, luz y cámara de v0.20.37. Comparar el ojo abierto y la piel que rodea los párpados con la referencia. |
| Pausa durante el encuentro | Comprobar que la pausa congela el parpadeo y que la reanudación permite terminar el gesto. Verificar el aspecto y la identidad de Aurora al importar su partida. |
| Revisión del modelo en Blender | Comparar los dos párpados abiertos, a medio cerrar y cerrados. Identificar qué parte del gesto reproduce cada GLB y cómo se conservan el esqueleto y las acciones. |
| Coste en el juego | Registrar qué cambia en el HTML, en las texturas y en el dibujo de cada residente. La medida de tiempo de GPU requiere hardware identificado. |

La referencia artística es el mismo civil de Higgsfield de la versión anterior. El parpadeo pertenece a su presentación en la calle. La comparación del jugador con el resto del reparto y las medidas en GPU física continúan en el seguimiento artístico. [Fuente del modelo](../../assets/higgsfield-20261125/manifest.json) · [Ficha de autoría](../../assets/mercado-20261126/residente-de-calle.md).

## De dónde sale el movimiento

El residente usa el ciclo de parpadeo del esqueleto del reparto. Su duración es de 0,17 segundos de simulación, con un intervalo de 3,7 a 4,5 segundos según la identidad del actor. En cada columna de la abertura, el párpado superior recorre el 85 % de la distancia hasta el contacto y el inferior cubre el 15 % restante. Las dos trayectorias proceden de sus contornos trazados sobre el pigmento del donante. Al cerrar, el material de la cara lleva la piel hacia la abertura y desplaza con ella la línea de las pestañas. [Ciclo del reparto](../../src/skin-rig.js) · [Contornos de los párpados](../../tools/prepare_market_eyes.py) · [Aplicación sobre el rostro](../../src/renderer.js).

La geometría de calle conserva 9.953 triángulos en la malla próxima y 5.683 en la lejana. El grado de cierre viaja en un componente de la instancia del residente. Los márgenes usan bandas de 13 y 8 texeles de piel por encima y por debajo de cada abertura. Durante el cierre, el material emplea una lectura del contorno y hasta tres de pigmento por fragmento de esa zona. Una de ellas recupera la piel que deja a la vista el párpado superior, a partir de muestras tomadas entre 5 y 6,5 mm por encima y entre 2 y 4,75 mm por debajo del mismo ojo. El material mueve el borde visible de las pestañas sobre la cara. La silueta y las normales de perfil corresponden a la malla en reposo. En tres cuartos se aprecia aún la cresta de relieve junto al lagrimal. Con el ojo abierto se omiten esas lecturas. Se reutilizan la textura orbital, los atributos de instancia y el pase de dibujo existentes. El actor puede mirar a ambos lados durante un parpadeo. [Tiempo y mirada en la calle](../../src/market-ped-renderer.js) · [Autoría de las poses en glTF](../../assets/mercado-20261126/residente-de-calle.md).

## Distribución y escenas comparables

El HTML pasa de 13.580.760 a 13.594.527 bytes, una diferencia de 13.767 bytes. La imagen PNG del atlas orbital pasa de 85.042 a 92.788 bytes. La textura reutiliza el espacio reservado en el atlas WebGL. Tras la recuperación del contexto, los siete niveles de detalle del atlas volvieron a producir las huellas medidas antes de la pérdida. [Huella del HTML](../../build-info.json) · [Lecturas de la textura](atlas-webgl.json) · [Proceso de publicación](../../docs/project/RELEASES.md).

- [Retrato frontal y movimiento en el juego](../../qa/market-resident-blink-v02038/README.md). La cámara óptica mantiene el encuadre de v0.20.37 para observar la abertura de cada ojo.
- [Tres cuartos con luz rasante](../../qa/market-resident-blink-v02038/oblicua/README.md). El ángulo de tres cuartos permite distinguir el pigmento del relieve de la malla.
- [La visita de Aurora](../../qa/market-blink-visit-v02038/README.md). El recorrido utiliza los controles del juego y una partida existente.
- [Estudio en Blender](../../qa/portable-resident-blink-v02038/README.md). Se comparan las poses horneadas de los dos niveles de detalle con la misma cámara y el mismo material.

Para revertir esta unidad, recuperar en conjunto el material y su receta, la presentación del residente, la exportación y los archivos de distribución a partir de la revisión publicada de v0.20.37. El encuentro de Aurora sirve también para verificar la reversión. [Revisión de partida](https://github.com/CripterHack/distrito-cero/commit/35cbbf6d9b1feb2a39ca0930f6ad5c435e88524d).
