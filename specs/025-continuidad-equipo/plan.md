# Plan de la unidad 025

1. Repetir las posturas de v0.20.48, fijar valores de control y escribir pruebas que distingan cada regresión. Usar el mismo avatar, equipo, reloj y cámara en las comparaciones.
2. Mantener un único montaje en el [manejo de equipo](../../src/weapon-handling.js). Limitar cada corrección a su acción. Conservar longitudes, hombros y ajuste al personaje.
3. Distinguir las trazas de pistola con el número del disparo transitorio. El [renderer](../../src/equipment-renderer.js) conoce la posición que realmente dibuja. Anclar allí los efectos sin escribir en el estado de la simulación. Probar los casos de muro entre cuerpo y origen lógico, y entre ambos orígenes.
4. Verificar las acciones desde la selección normal y al cancelar. Revisar el material visual, el contacto de manos y la persistencia sin asumir una aprobación artística.

Presupuesto de presentación de la pistola limitado a una referencia de traza, una posición y una consulta corta de obstáculos por fotograma mientras el destello está activo. Mantener el número de mallas y las llamadas de dibujo en espacio libre. No añadir materiales, descargas ni pasos de animación para personajes lejanos.

Para revertir, deshacer la integración en una rama nueva y ejecutar la reconstrucción y las pruebas de versión, animación y contacto. Los guardados conservan su formato.
