# Diseño de la trayectoria

[Especificación](README.md) · [Montaje](../../src/weapon-handling.js) · [Simulación](../../src/equipment-simulation.js)

## Diagnóstico y alcance

La guardia baja ya acercaba las muñecas a la camiseta. La recarga aplicaba además un retroceso de 110 mm y una inclinación descendente de 0,25 radianes al objeto. Su sistema de coordenadas dirigía la extracción del cargador hacia la pelvis. Desplazar la mano sola perdería el contacto. Modificar la talla o acortar los dedos tampoco corrige la posición del cargador.

## Cambio

1. En la pistola, partir de una guardia más adelantada. Usar el mismo espacio del actor para los giros y las cuclillas. El agarre de ambas manos y la pieza visible siguen derivados del montaje existente.
2. Entre el inicio y el 27 % de la acción, subir y nivelar la pistola. Compensar ligeramente la extracción con el brazo derecho. Después del 73 %, recuperar la posición de origen. El desplazamiento del cargador mantiene sus tiempos y anclas. El último tramo de la inserción coincide con el comienzo de la recuperación.
3. Regular con la misma curva cuánto influye el ojo en la orientación del conjunto. Con la vista muy baja, separar la base del cargador de la camisa a lo largo del eje visual. Resolver después el límite de alcance de los brazos. Mantener los puntos de contacto capturados al cancelar la acción.
4. Separar la lectura de la salida del disparo mediante `shotOrigin`. La simulación ejecuta la misma función de montaje con los parámetros anteriores. No se calcula una segunda pose por cuadro ni se añaden datos persistentes.

Para revertir, deshacer la unidad integrada en una rama nueva, reconstruir con `python3 build.py` y repetir las pruebas de contacto y de versión. Se conserva el esquema de partidas.
