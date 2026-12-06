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

## Cómo se trasladó el relieve

En el modelo urbano se toman secciones de la manga y del vaquero a distintas alturas y direcciones alrededor de cada extremidad. Se descuenta la curvatura general de la prenda. Las ondulaciones restantes se adaptan al radio y a los anclajes del corte entallado. El desplazamiento se aplica antes de doblar los huesos y la normal se corrige según la pendiente local. Alrededor de la sisa el efecto se reduce gradualmente para unir manga y torso. [Generación a partir de las prendas originales](../../tools/prepare_fitted_relief.py) · [Comparación de posiciones y costuras](../../tests/fitted_relief.test.py).

La tabla de medidas ocupa 14.016 bytes y el módulo que la incorpora al HTML, 19.250. Los dos búferes de vértices añaden en conjunto 407.580 bytes para la chaqueta y el pantalón. Se usan las mallas y llamadas de dibujo existentes. El HTML de v0.20.36 ocupa 13.537.085 bytes, 23.271 más que el anterior. La copia editable aplica el cambio en la malla y en sus normales y vuelve a usar los tintes del perfil. [Modelos importados y comparación en Blender](../../qa/portable-tailoring-v02036/README.md).

| Región | Desplazamiento izquierdo, p90 | Desplazamiento derecho, p90 |
| --- | ---: | ---: |
| Hombro | 4,45 mm | 5,06 mm |
| Codo | 5,15 mm | 4,21 mm |
| Rodilla | 6,91 mm | 6,31 mm |

Las distancias se miden sobre los mismos vértices del mismo modelo en reposo activando y desactivando el atributo de relieve. El percentil 90 indica que el 90 % de los desplazamientos de la zona es igual o inferior al valor de la tabla. El control conserva los anclajes fuera de las zonas activas y comprueba todas las caras de ambas prendas. [Comparación visual en reposo y al agacharse](../../qa/tailored-folds-v02036/README.md) · [Cambio de tinte, corte y recuperación de la visita](../../qa/aurora-wardrobe-v02036/README.md).
