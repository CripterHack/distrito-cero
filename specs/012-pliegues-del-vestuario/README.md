# Relieve del vestuario entallado del Mercado

En el plano de cuerpo entero de v0.20.35, la chaqueta y el pantalón de Aurora se leen como superficies más lisas que las prendas del residente. En mangas y perneras se aprecia la repetición regular del tejido. La referencia son las prendas del civil de Higgsfield que ya usa el corte urbano del jugador. [Comparación de partida](../011-coronilla-y-mechones/README.md) · [Procedencia de la ropa urbana](../../assets/mercado-20261126/jugador-portatil.md) · [Issue #5](https://github.com/CripterHack/distrito-cero/issues/5).

## Criterios de revisión

| Situación | Qué comprobar |
| --- | --- |
| Aurora en reposo junto al residente | Comparar las dos versiones con la misma cámara e iluminación. Revisar la dirección y la amplitud de los pliegues alrededor del hombro, el codo y la rodilla. |
| Jugador en movimiento | Observar cómo el relieve acompaña la articulación al flexionarla y cómo se une al resto de la prenda. |
| Cambio de apariencia | Abrir la partida del Mercado, alternar los dos cortes, cambiar los tintes y recuperar el aspecto guardado después de recargar. |
| Modelo editable | Inspeccionar las prendas de Aurora exportadas desde el HTML probado y contrastar con el corte urbano de Nómada. Verificar mallas, pesos, materiales, acciones y el informe de Khronos. |
| Coste | Registrar cuánto ocupa el cambio y si añade vértices o llamadas de dibujo. El tiempo de GPU en hardware físico requiere una medición aparte. |

Los límites de esta revisión son las prendas del corte entallado. Las partidas de referencia proceden del creador existente y conservan el mismo formato. Una reversión de la unidad incluye la fuente de relieve, su aplicación, los datos generados de la distribución y su evidencia. [Visitas de prueba](../008-jugador-personalizable/partidas).
