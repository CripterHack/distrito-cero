# Piel de los personajes personalizables

En la cara del jugador se distinguen mejor el borde del labio inferior, las aletas nasales y la transición entre la mejilla y el párpado. La carta enfrenta los mismos tres tonos en el Mercado con luz de día y con una luz rasante de 12°. El encuadre, la pose, los ojos y las cejas coinciden en cada par. Esta comparación aísla el cambio del pigmento y las normales. [Carta de doce retratos](piel.webp) · [Regiones medidas y huellas de cada captura](capturas.json).

En la mejilla de Trigo, la mediana de luminancia codificada de pantalla pasa de 151,80 a 150,68 sobre 255 con luz de día. En Ébano pasa de 48,24 a 47,24 y en Marfil, de 184,69 a 183,94. Las diferencias locales se aprecian especialmente en la luz rasante. El mentón mantiene variación de piel sin el grupo de manchas oscuras que aparecía bajo la boca.

## Del original al jugador

La cabeza de Distrito Cero usa el basemesh HM08 de MakeHuman con su target adulto. La receta identifica cada uno de los 2.174 vértices de la media cabeza compacta en el cuerpo original y comprueba los quads de ambas mitades. El error máximo de correspondencia es 0,0814 mm. La superficie anterior superior aporta 11.769 esquinas con posición idéntica a la del juego. Esto permite recuperar las UV originales por esquina en 8.424 triángulos y conservar los 1.248 del cuello añadido. [Procedencia, licencia CC0 y enlaces a las fuentes](../../assets/ATTRIBUTION-v09.md).

El mapa difuso Aksel de Mindfront incluye una contusión verde-púrpura bajo un ojo, un corte pequeño sobre el labio y manchas en el mentón. La reproyección toma la piel del lado sano de la misma cara donde hace falta, con transición gradual en ambos extremos. Para el mentón interpola el pigmento de la piel vecina y recupera la variación fina de una zona próxima. El mapa de normales se expresa en el espacio tangente de cada triángulo del atlas nativo, incluso cuando las UV reflejan el lado opuesto.

Se toman cuatro muestras por téxel del mismo original de 2048 × 2048. El albedo nativo sigue siendo de 1024 × 1024 y las normales de 512 × 512. La rugosidad conserva su mapa anterior de 256 × 256. Los dos WebP crecen 111.420 bytes en conjunto. La malla, sus UV, su esqueleto y la memoria de textura permanecen iguales. En el GLB, el pigmento recibe el tinte del perfil y las normales proceden del atlas del neutral recién generado.

## Comparación con la fuente

Las medidas usan el centro de 56 triángulos exteriores en cada región del lado sano. El color se expresa como error absoluto medio por canal sRGB de 8 bits. Para las normales se calcula el ángulo entre la muestra nativa y la normal de la textura original, con intensidad de relieve 0,45 y ambos vectores en la misma base tangente. En los labios, la cifra corresponde al tejido exterior visible en la selección de triángulos. [Muestras independientes y huellas de las dos imágenes de origen](referencia.json).

| Región | Error de color anterior | Error de color revisado | Error de normal anterior | Error de normal revisado |
| --- | ---: | ---: | ---: | ---: |
| Ala nasal | 7,65 | 0,64 | 5,69° | 2,35° |
| Labio | 2,90 | 0,63 | 4,31° | 3,14° |
| Mejilla | 1,64 | 0,54 | 2,98° | 2,31° |

## Reproducción

Las herramientas de autoría requieren Python, NumPy, SciPy y Pillow. La captura necesita además Chromium y Playwright. El SHA-256 del HTML anterior es `ae3886c4f679b57aca5b7aafe5770b2d075b4dd2c1d595073a3bb7e5554ee2b2`. El HTML de la misma base con sólo el commit `278a4b9` tiene SHA-256 `f1d379c67ea89f7b4a1e6a79c8f20e92a9cdd92c0a38989f2f99f02922b317c3`.

```sh
git worktree add --detach ../dc-piel-antes 1cedf25
git worktree add --detach ../dc-piel-despues 278a4b9
(cd ../dc-piel-despues && python3 build.py)
python3 tests/player_skin_source.test.py
python3 tools/qa/player_skin_reference.py --maps ../dc-piel-antes/assets/native-face-atlas
python3 tools/qa/player_skin_reference.py --maps ../dc-piel-despues/assets/native-face-atlas
export DC_QA_BROWSER=/usr/bin/chromium
python3 qa/player-skin-source/capturar.py --html ../dc-piel-antes/index.html --output artifacts/piel/antes
python3 qa/player-skin-source/capturar.py --html ../dc-piel-despues/index.html --output artifacts/piel/despues
python3 qa/player-skin-source/comparar.py --antes artifacts/piel/antes --despues artifacts/piel/despues --salida artifacts/piel/carta
```

Para reconstruir la reproyección original, guardar el `base.obj`, el target `caucasian-male-young.target` con el nombre `adult.target`, y `Aksel_Skin_diffuse.png` y `Aksel_Skin_NRM.png` en `artifacts/piel/insumos/`. La receta verifica el SHA-256 de cada insumo antes de interpretarlo. La compilación ordinaria toma las texturas ya incluidas en el proyecto.

```sh
python3 tools/reproject_player_skin.py --reference ../dc-piel-antes --inputs artifacts/piel/insumos --output artifacts/piel/material
python3 tools/qa/player_skin_reference.py --reference ../dc-piel-antes --originals artifacts/piel/insumos --output artifacts/piel/referencia.json
cmp qa/player-skin-source/referencia.json artifacts/piel/referencia.json
cmp src/human-materials.js artifacts/piel/material/src/human-materials.js
```
