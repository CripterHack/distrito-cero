# 020 · Caída de los hombros de la cazadora urbana

[DC-005](https://github.com/CripterHack/distrito-cero/issues/5) · [Prueba anterior del vestuario](../019-pliegues-en-movimiento/README.md)

## Problema

A complexión +100 el extremo de la manga de Nómada sobresale como una hombrera. Al girar los brazos, la tela forma una arista cerca de la clavícula. El cuello de la cazadora termina en dos puntas altas. La luz lateral subraya los tres defectos. En el corte entallado hay que distinguir el contacto del muslo con el bajo de un pliegue dentro del propio pantalón durante una zancada.

## Criterios

- En los dos extremos de complexión, conservar el volumen de la manga al ensanchar o estrechar el torso. Mantener la forma de los puños, las costuras compartidas, los anclajes de las manos y el ajuste del cuello del personaje.
- Suavizar el cambio de dirección entre triángulos sobre el hombro en reposo y al volante. Comprobar el sombreado en WebGL2 y la concordancia con la geometría exportada.
- Mantener la revisión de la cazadora completa de v0.20.43. Cubrir la fase de carrera intermedia del corte entallado.
- Reutilizar los recursos del [residente](../../assets/higgsfield-20261125/manifest.json) y los [perfiles de jugador](../../assets/mercado-20261126/jugador-portatil.md). Conservar los controles del creador, los materiales, el esqueleto, las acciones y el sistema de partidas.

## Implementación

En el material 54, el centro del brazo cede al del tronco entre 1,442 y 1,505 m de altura. El sombreador deriva la normal con el mismo intervalo. Se hacen dos pasadas sobre los vecinos de la parte alta de la manga antes de subir la malla. Se suavizan tanto las posiciones como las influencias del pecho, la clavícula y el brazo. Las copias de una costura reciben el mismo desplazamiento y los mismos pesos. Se conserva el trazado original de los UV y parte de la normal de autoría.

El borde alto del cuello baja gradualmente hasta 12 mm. Se deja espacio para el forro de la nuca y la solapa derecha. En la unión delantera de la cazadora y la camisa se corrige la misma puntada en ambas mallas. El corte entallado amplía en 2 mm la zona de transición de los pesos del tiro. No se añade simulación de tela ni se cambia la longitud de los huesos.

[Plan y reversión](plan.md) · [Tareas](tasks.md) · [Mediciones](evidence.md) · [Comparación en WebGL2](../../qa/shoulders-v02044/README.md)
