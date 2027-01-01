# SPEC-002 · Continuidad del contacto en el cuello urbano

[Referencia de personaje](spec.md) · [#5](https://github.com/CripterHack/distrito-cero/issues/5) · [Mediciones del barrido](../../qa/neck-orbit-v02054/README.md)

## Pregunta

¿Se conserva la sombra en la unión de la piel y la camiseta al girar 0,61 radianes alrededor de Nómada en el Mercado? Las [dos tomas estáticas del PR #100](https://github.com/CripterHack/distrito-cero/pull/100) orientan el encuadre. La prueba debe ejecutarse desde la base de v0.20.54 por sí sola.

## Controles antes de evaluar el resultado

- Usar una sola escena del Mercado con semilla 1337, calidad alta, ropa urbana, complexión +1, luz diurna, peatón LOD0 y la misma pose. El tiempo de simulación permanece fijo. Mover solo el ojo de la cámara en 16 pasos de ida y otros 16 de vuelta, sin repetir el extremo oblicuo. Comprobar que el objetivo, el radio horizontal de 0,93 m y el campo de 0,54 rad no varíen.
- Conservar la cadencia del mapa de sombras de la calle. Verificar en cada imagen el pase de sombras, su matriz, la textura de profundidad, la luz y los dibujos de ambos personajes. Aislar el contacto en pantalla repitiendo únicamente el pase final y comprobar la recuperación exacta del original.
- Fijar puntos en la piel a partir de la profundidad de la primera toma. Reproyectarlos en cada cámara, comprobar la visibilidad y contabilizar los centros de píxel compartidos. Registrar por separado el borde y una franja contigua de piel. Comparar los ángulos coincidentes en sentido inverso.
- Registrar saltos entre muestras sucesivas, incluida la posición del mayor cambio. Distinguir una variación con el ángulo de una divergencia al regresar a la misma cámara. El paso angular limita lo que se puede detectar. No se fija un umbral de aceptación artística.

## Alcance y reversión

Las sondas se ejecutan en una página de QA aislada. Conservar intactos el HTML autónomo, el reloj del juego, los materiales, las UV, los mapas y el esqueleto de 49 huesos. Retirar esta unidad de QA revierte el ensayo sin migraciones. El coste de renderizado, la física en hardware real y la aprobación artística de #5 quedan pendientes.
