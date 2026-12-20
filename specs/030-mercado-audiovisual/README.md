# 030 · Barrio del Mercado en movimiento

Al recorrer el barrio, el asfalto, las fachadas y el coche deben compartir la misma hora y el mismo tiempo. El sonido del paso debe corresponder al movimiento. El cuerpo del jugador y el del residente deben reaccionar al andar y al detenerse. Al sacar el equipo se debe poder distinguir cómo se unen sus piezas y dónde lo sujeta la mano.

El trabajo parte de [v0.20.53](https://github.com/CripterHack/distrito-cero/commit/f79f745e87260b9a13535c8b29515faa274fd0af). Afecta al reparto [#5](https://github.com/CripterHack/distrito-cero/issues/5), el equipo [#6](https://github.com/CripterHack/distrito-cero/issues/6) y la presentación del recorrido [#7](https://github.com/CripterHack/distrito-cero/issues/7).

## Alcance verificable

- Compartir dirección y paleta entre cielo, iluminación directa, ambiente y reflejos. Comprobar noche, hora dorada, día y lluvia. Mantener la luz de inspección y los materiales de cada apariencia.
- Aportar volumen a las fachadas y accesorios de vehículos y equipo con geometría nativa. Comprobar uniones y escala, contacto del jugador y coste de las instancias.
- Revisar transiciones y movimiento de personajes en el esqueleto existente. Proteger el agarre, el asiento y la personalización.
- Hacer distinguibles el paso a pie, la conducción y el ambiente sin descargas, también al pausar, silenciar y reanudar.
- Comparar el juego antes y después desde las mismas cámaras, documentar límites, verificar modelos portátiles y validar la compilación sin red.

La ciudad, las colisiones, los vehículos ocupados, la progresión, los disparos y las partidas siguen bajo control de la simulación. Se conserva el motor y la distribución en un archivo. La aceptación artística y las pruebas en equipos físicos son evaluaciones independientes.

[Plan](plan.md) · [Tareas](tasks.md) · [Verificación](evidence.md)
