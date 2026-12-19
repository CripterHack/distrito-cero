# Comprobaciones del vestuario

[019 · Pliegues en movimiento](README.md) · [Galería y entorno de captura](../../qa/steering-fit-v02043/README.md)

Se usó como referencia v0.20.42, revisión `9e03b4aac11671c44553926d22a5e34c56f8ed3d`. El HTML de v0.20.43 tiene SHA-256 `56ee255725334f2f8428347abdd3ef6d5080178399927a56a527929563d66928`. El [manifiesto de compilación](../../build-info.json) identifica las fuentes. Las pruebas locales de geometría usan Node 24.22.3, Python 3.12.14 y Blender 4.3.2.

## Reproducción

Desde la raíz, con las dependencias del proyecto, Chromium y Blender 4.3 con NumPy y `mathutils` disponibles.

```sh
python3 build.py --check
node --test tests/jacket-fit.test.cjs tests/player-jeans-side.test.cjs tests/fitted-knee.test.cjs
blender -b -t 1 --python-exit-code 1 -P tests/check_player_jacket.py -- --sweep
blender -b -t 1 --python-exit-code 1 -P tests/check_player_hip.py
blender -b -t 1 --python-exit-code 1 -P tests/check_player_jeans.py -- --sweep
python3 tests/player_shape_range.py --out artifacts/forma.json
python3 tests/player_cloth_export.test.py
python3 tests/player_profile_export.test.py
```

- **Cazadora.** Se revisan 1.576 caras de manga, 3.514 de torso y 74 mixtas. El barrido de 4.422 casos usa once pasos de asiento con brazos libres y once valores del giro de dirección de −0,5 a +0,5 para cada complexión. Se cuentan las intersecciones entre triángulos que no comparten vértices. Se conservan las exclusiones de caras degeneradas.
- **Pantalones.** El barrido de la costura central mantiene los 12.864 casos de los dos cortes. Las pruebas de Node comprueban la orientación de 5.780 caras de rodilla respecto a las normales de reposo rotadas, el perfil de pesos del forro y los anclajes de las prendas.
- **Motor.** La prueba de WebGL2 coteja el contenido de los búferes y las posiciones deformadas con la referencia de CPU. Para las perneras toma como base el relieve dibujado con las matrices de identidad. La [galería de giro y zancada](../../qa/steering-fit-v02043/README.md) permite comparar la misma pose, complexión y cámara.

## Resultado de las pruebas

Con el HTML indicado pasaron las 4.422 muestras de la cazadora y los 12.864 casos de costura central. El panel derecho del vaquero registró cero cruces y cero cambios de orientación en los dos métodos. En la prueba de flexión, la diferencia máxima de posición entre la superficie de WebGL2 y la referencia de CPU fue de 0,000458 mm. Es un control de concordancia del cálculo. No estima la holgura entre prendas.

## Mediciones adicionales de desarrollo

Estos barridos auxiliares sirvieron para acotar las correcciones. Los comandos anteriores corresponden a las pruebas que se mantienen en el repositorio.

- En seis complexiones se probaron 43 giros de −0,42 a +0,42 y 21 instantes de entrada y 21 de salida con `accessPlayerPose`. En las 510 muestras se contaron cero cruces de la cazadora entre caras sin vértices comunes.
- En ambos bajos del entallado se compararon 312 caras del forro con 1.591 de la superficie exterior bajo Y = 0,262 m. Se probaron seis complexiones en carrera, cuclillas, asiento y 48 fases de zancada. En esas 306 muestras los cruces acumulados pasaron de 14.136 a cero con cuaterniones duales y de 17.570 a cero con deformación lineal. El recuento excluye las caras que unen las dos superficies. No mide el contacto con la zapatilla.
- En la banda de rodillas se contrastaron 1.098 combinaciones distintas por método de deformación en 53 poses. Cuatro poses recorren las 201 complexiones. Las otras 49 se prueban con seis complexiones. No se hallaron cruces entre caras sin puntos comunes. La orientación se comprobó además en −100, 0 y +100 para cada pose. Con complexión +100 los cruces en carrera, cuclillas y asiento bajaron de 139, 155 y 165 a cero con cuaterniones duales. La mezcla lineal pasó de 137, 185 y 184 a cero.
