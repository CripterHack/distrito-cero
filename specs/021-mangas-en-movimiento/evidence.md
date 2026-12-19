# Mangas en movimiento · v0.20.45

[Objetivo y solución](README.md) · [Mediciones por muestra](serie.json) · [Comparaciones del juego](../../qa/sleeves-v02045/README.md)

La referencia es v0.20.44 en `a393ba514835e97c3780588bfd4a7f06cb43800e`. El HTML de v0.20.45 examinado tiene SHA-256 `ff5be38e4919989df1a9fa8eafb69fa2a726373bb1a1ef89d016cff889b938b3`. Las paletas de los 49 huesos coinciden en ambas versiones. Las huellas de los HTML y de las paletas se conservan en el registro.

## Geometría de la cazadora

Se agrupan los vértices coincidentes de las islas UV y se comprueba que comparten influencias. Quedan 2.797 posiciones y 5.164 triángulos sin colapsar, incluida la unión entre cuerpo y manga. Blender comprueba intersecciones entre pares de triángulos sin vértices comunes en las coordenadas de la referencia de CPU. Cada pareja se cuenta una vez por muestra. Una arruga puede dar lugar a muchas parejas.

| Serie | Muestras | Muestras con cruces en v0.20.44 | Pares en v0.20.44 | Pares en v0.20.45 |
|---|---:|---:|---:|---:|
| Cuatro perfiles y doce poses | 48 | 8 | 1.324 | 0 |
| Giros con variación de cuello y complexión | 162 | 12 | 402 | 0 |
| Fases adicionales de recarga, apuntado y giros amplios | 20 | 20 | 3.405 | 0 |
| Apuntar y recargar con 21 complexiones | 42 | 42 | 5.273 | 0 |
| Complexión alta con distintos ajustes de cuello | 9 | 9 | 3.107 | 0 |

En la primera serie se contaban 452 pares al apuntar y 872 al recargar. Las otras diez poses de cada perfil siguen sin cruces. El ajuste máximo respecto a la misma pose sin corrección es de 60,14 mm al recargar en la complexión máxima. La corrección no desplaza ninguno de los 141 vértices del borde de los puños medidos hasta Y = 0,91 m ni los 322 compartidos con la camisa. Las esquinas superiores de los triángulos que parten de ese borde sí se mueven con el antebrazo.

En v0.20.44 se contaban 13.511 pares en 91 de las 281 muestras. Las series incluyen repeticiones entre series. Los giros usan ambos sentidos, tres valores por control de cuello, longitud y complexión, y ángulos de 0,40, 0,62 y 0,80 radianes. La tercera serie cubre la recarga al 12, 25, 32, 52, 72, 75 y 92 % en los perfiles neutro y extremo, apuntado en −100 y +35 y cuatro giros de ±0,85. La cuarta serie usa pasos de diez entre −100 y +100 con el resto de controles neutros. La quinta recorre cinco longitudes de cuello en +100 al recargar y comprueba +99 y +100 con el resto de controles de la complexión ligera al apuntar y recargar. En esta última combinación, una versión intermedia aún presentaba 10 y 14 pares durante la recarga. La manga necesitaba más margen al descender el antebrazo.

## Seguimiento del perfil de Nómada

En una [serie adicional de 40 instantes](nomada.json) con el perfil de Nómada de fábrica (complexión −25) y el fusil, los pares de caras que se cruzan bajan de 2.638 a 1. El único par restante también estaba en v0.20.44. Aparece al 2 % de la recarga entre el cuello y el hombro izquierdo, a más de 1,51 m en reposo. El ajuste de la manga termina a 1,47 m. El registro incluye las coordenadas en milímetros para localizar esas caras.

Para reproducir esta observación, tomar el escenario de recarga de [la matriz](../../tests/benchmarks/characters.json) con `DC.Appearance.presets` de Nómada, sin reemplazar los parámetros por el perfil neutro. Variar la fracción de recarga desde 0,02 hasta 0,995 en pasos de 0,025. Esta serie usa las matrices de `SkinRig.pose` en Node con el seguimiento de movimiento y la presentación del equipo del motor. Se comprobaron las mismas paletas en los cuatro perfiles de la matriz al 52 %. El cuadro del 2 % queda pendiente en DC-005.

## Apariencia en el motor

La lectura del sombreador por realimentación de transformaciones en WebGL2 incluye apuntado y recarga con los perfiles neutro y extremo, y ambos giros de 0,80 radianes con complexión máxima. El error de posición máximo frente a la referencia fue inferior a 0,000451 mm. Se exige además que la cazadora se mueva en cada una de esas poses. En las 1.902 comprobaciones de la dirección de las normales (317 esquinas por pose), el error máximo por componente frente a diferencias centrales fue inferior a 0,00000136.

En las 15 parejas de la galería coinciden cámara, pose y controles. En las 13 con equipo se mantienen las posiciones de las palmas y el cargador. En el Mercado el fotograma frontal permanece intacto. Durante el giro hacia el residente cambia la manga de Nómada y se mantienen los recortes del rostro y del residente. Se sigue apreciando un brillo claro en el interior del codo y una pequeña zona de piel en el borde de un puño. Ambos detalles son anteriores al ajuste.

## Regresiones de vestuario

Se comprobaron las 201 posiciones enteras del control de complexión al sentarse y girar el volante, 4.422 muestras con las dos correcciones de la cazadora activadas donde corresponde. No se detectaron cruces internos. También pasaron las 12.864 muestras de costuras de pantalón y las 79 poses de cadera en 201 complexiones con cada método de deformación. Cada barrido cubre la región de su prueba.

## Reproducción

Desde la raíz de v0.20.45 con Node, Playwright, Chromium y Blender 4.3 con NumPy. Si se usa un Chromium instalado fuera de Playwright, indicar su ejecutable con `DC_QA_BROWSER`. Para las imágenes, seguir la [guía de captura](../../qa/sleeves-v02045/README.md).

```sh
python3 build.py --check
mkdir -p artifacts/mangas-qa
node --test tests/jacket-fit.test.cjs tests/player-garment-fit.test.cjs
python3 tests/check_player_jacket_poses.py --extra --builds --mixed --out artifacts/mangas-qa/poses.json
python3 tests/player_shape_range.py --out artifacts/mangas-qa/forma.json
blender -b -t 1 --python-exit-code 1 -P tests/check_player_jacket.py -- --sweep
blender -b -t 1 --python-exit-code 1 -P tests/check_player_hip.py
blender -b -t 1 --python-exit-code 1 -P tests/check_player_jeans.py -- --sweep
```

Para reproducir el fallo anterior, extraer el HTML con `git show a393ba514835e97c3780588bfd4a7f06cb43800e:index.html > artifacts/mangas-qa/v44.html`. Repetir el comando de poses con `--html artifacts/mangas-qa/v44.html` y otro nombre de informe. En v0.20.44 la comprobación de cruces falla después de guardar las mediciones.

## Límites

Son poses preparadas en Chromium y SwiftShader. No se ha medido el rendimiento en GPU física. La ausencia de cruces internos en estas muestras no garantiza la separación con la piel, la camisa o los objetos, ni cubre todas las combinaciones de postura y apariencia. La holgura dinámica se aplica en WebGL2. Los GLB conservan los pesos y la malla de reposo.
