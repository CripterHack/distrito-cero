# Ajuste de las prendas en v0.20.44

[Especificación](README.md) · [Capturas del juego](../../qa/shoulders-v02044/README.md) · [Registro de las poses](giros.json)

Referencia v0.20.43 en `bd689c4de05564e19125aed8eb8bfb1b9c19229a`. SHA-256 del HTML examinado de v0.20.44, `33820acac6be4e683dd008775797fa056fe3bff217b5f0091318665be0b6eabf`. La galería conserva ambas huellas y las condiciones de la comparación.

## Reproducción de las pruebas de regresión

Desde la raíz con Node, Chromium y Blender con NumPy. Para reproducir la galería, seguir los pasos de su README.

```sh
python3 build.py --check
node --test tests/jacket-fit.test.cjs tests/player-garment-fit.test.cjs
blender -b -t 1 --python-exit-code 1 -P tests/check_player_jacket.py -- --sweep
blender -b -t 1 --python-exit-code 1 -P tests/check_player_hip.py
blender -b -t 1 --python-exit-code 1 -P tests/check_player_jeans.py -- --sweep
python3 tests/player_shape_range.py --out artifacts/forma.json
python3 tests/player_cloth_export.test.py
python3 tests/player_profile_export.test.py
```

## Nómada

En la superficie exterior de la manga (|X| > 240 mm, Y entre 1.385 y 1.490 mm) al pasar de complexión neutra a extrema, el mayor desplazamiento lateral se reduce de 22,92 a 11,93 mm. El límite de regresión es de 13 mm. Es un desplazamiento respecto al reposo de cada versión. La altura máxima del cuello en la malla pasa de 1.569,1 a 1.557,1 mm.

La prueba de curvatura usa las mismas 416 aristas con dos caras de la malla anterior al retoque, con punto medio a más de 152 mm del eje y altura superior a 1.400 mm. Se comparan las normales geométricas tras la deformación por cuaterniones duales. Cada terna indica el número de aristas con giro mayor de 60° para complexión −100, 0 y +100, en ese orden.

| Postura | v0.20.43 | v0.20.44 |
| --- | ---: | ---: |
| Reposo | 19 / 16 / 17 | 1 / 1 / 3 |
| Volante −0,5 | 33 / 21 / 38 | 5 / 8 / 13 |
| Volante 0 | 29 / 19 / 36 | 4 / 7 / 9 |
| Volante +0,5 | 24 / 18 / 40 | 4 / 7 / 11 |

El umbral es el 4 % de las aristas por postura y complexión. Una arista marcada puede corresponder a un pliegue intencionado. Bajo luz lateral todavía se aprecia un borde sobre la manga y una sombra oscura bajo el brazo.

Se leyeron 993 esquinas de triángulo de los hombros del material 54 en WebGL2 para cinco valores de complexión. Frente al cálculo de CPU, el error máximo por componente fue de 0,000152 mm en posición y de 0,00000117 en la normal (cotas redondeadas hacia arriba). Se verificaron también los búferes de la camisa y la cazadora en memoria.

### Cruces dentro de la cazadora

El barrido de asiento y volante comprueba las 5.164 caras no degeneradas. La partición por hueso dominante ahora contiene 1.584 caras de manga, 3.510 de torso y 70 mixtas. Se incluyen las tres clases y se excluyen solo los pares que comparten algún vértice. Se completaron 4.422 casos sin cruces en 201 valores de complexión, con once fases de asiento y once ángulos de volante por valor.

Dos diagnósticos adicionales de Blender 4.3.2 usan la misma topología y las paletas de 49 huesos del juego. El registro conserva los recuentos por muestra. Un pliegue puede afectar a varios pares. Estos datos describen cruces internos de la tela, sin medir contactos con la piel o con el equipo.

| Serie | Casos afectados en v0.20.43 | En v0.20.44 | Pares antes | Pares después |
| --- | ---: | ---: | ---: | ---: |
| [Doce poses](../../tests/benchmarks/characters.json) × cuatro perfiles | 14/48 | 8/48 | 1.361 | 1.324 |
| Giros de cabeza | 127/162 | 12/162 | 744 | 402 |

En el banco de personajes, los cuatro perfiles quedan libres de cruces en diez poses. Al apuntar bajan de 479 a 452 pares. Al recargar siguen en 872. La prueba de giros combina ±0,40, ±0,62 y ±0,80 radianes con tres valores de complexión, grosor y longitud de cuello (−1, 0 y 1), inclinación de 0,14 y alabeo de ±0,03 según el sentido. Los pares del cuello (|X| < 125 mm, Y > 1.500 mm) pasan de 257 a 0 y los del hombro superior (|X| > 125 mm, Y > 1.335 mm) de 160 a 0. La clasificación usa al menos un vértice de las caras en la zona original. Los 12 casos restantes afectan a mangas contra torso en ±0,80 con complexión máxima y cuello corto o medio.

## Aurora

En carrera a 6,1 m/s, fase 38 de 48 (19π/12), la mezcla de pelvis y muslos provocaba un cruce dentro del tiro del pantalón. La captura de las posiciones de los seis vértices en WebGL2 confirmó un segmento de intersección de 0,825 mm en −100. Se ajustaron los pesos de 36 puntos sin desplazar la malla de reposo. Al repetir la captura de WebGL2 se comprobaron los 18 valores de complexión de la prueba sin volver a detectar ese cruce. El barrido independiente de 64 poses y cortes por 201 complexiones completó 12.864 casos sin cruces en la costura.

La [serie complementaria](tiro.json) examina 2.572 caras, 201 complexiones y 63 poses (48 fases de carrera, diez de acceso y cinco de referencia). Evalúa intersecciones estrictas de arista y triángulo, con interpolación de la complexión entre extremos y sin pares adyacentes. La deformación por cuaterniones duales del juego pasa de 15 cruces a 0 en 12.663 muestras. Con mezcla lineal, que usan algunos editores de glTF, pasan de 1.307 a 1.277 y aún afectan a 321 muestras. La prueba no cubre todos los contactos entre prendas.

Estos ensayos son poses preparadas. Quedan pendientes una partida libre, la transición de detalle del residente y las mediciones de rendimiento en una GPU física.
