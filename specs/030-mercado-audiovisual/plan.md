# Plan de implementación

1. Partir del HTML verificado de v0.20.53. Fijar luces, posiciones y cámaras de las comparaciones en el juego. Reproducir defectos y establecer regresiones independientes por subsistema.
2. Mantener las interfaces entre simulación y presentación. El renderizador calcula la luz al dibujar, el generador construye fachadas por sectores, la presentación del vehículo interpreta su estado y el mezclador consume movimiento y eventos.
3. Compartir los materiales entre las pasadas de reflexión y escena, sin añadir texturas obligatorias. Verificar la geometría del equipo, el coche y las animaciones y los perfiles de referencia. Registrar qué parte del resultado se ejecuta únicamente en el motor.
4. Repetir las vistas, el movimiento y la mezcla después del cambio. Revisar recompilación, exportaciones, pruebas de lógica y recuperación gráfica antes de integrar.

Para volver a v0.20.53 revertir la unidad completa, incluidos los GLB, y reconstruir con `python3 build.py`. No hay migración de partidas.
