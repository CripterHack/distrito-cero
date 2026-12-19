# Mano de primer plano del jugador

La [base HM08 de MakeHuman Community y su morfología adulta](../ATTRIBUTION-v09.md) son recursos artísticos CC0. Para la mano se usan los mismos archivos que para el rostro. El [mapa relativo de la mano](../hand-detail/manifest.json) deriva de Aksel Skin de Mindfront, también CC0. El manifiesto identifica los tres originales con SHA-256. Los originales completos se necesitan únicamente para volver a realizar los recortes.

## Geometría

`hand-hm08.npz` conserva 1.678 cuadriláteros de una sola mano adulta hasta el antebrazo. Incluye las posiciones en milímetros en el marco local de la muñeca, las caras, sus índices de origen, las UV por esquina y las referencias de articulación. SHA-256 del archivo incluido en esta entrega, `375bb05ee88ea58f61fe6d37ddeac9888d84eb67dd56e5208422695802584b5a`.

[El generador](../../tools/author_player_hands.py) ajusta longitudes y secciones al esqueleto de juego, da volumen al dorso y la palma, calcula influencias entre vecinos de superficie y subdivide donde hace falta. Calcula las normales después de redondear las posiciones. Se reflejan la geometría, las normales, el orden de las caras y las referencias de hueso para la otra mano. La plantilla de [desempaquetado](../../tools/templates/player-hands.js.in) mantiene el formato nativo de 24 bytes por esquina.

Con NumPy y SciPy de `requirements-dev.txt` se puede regenerar sin conexión desde la raíz. Quitar `--check` para escribir `src/player-hands.js`.

```sh
python3 tools/author_player_hands.py --check
```

## Rehacer los recortes desde los originales

En un directorio de trabajo externo reunir `base.obj`, `caucasian-male-young.target` con el nombre `adult.target` y `Aksel_Skin_diffuse.png` según la [atribución y los enlaces de origen](../ATTRIBUTION-v09.md). Se necesita también Pillow. Las recetas verifican las huellas antes de procesar los archivos.

```sh
python3 tools/author_player_hands.py --extract "$FUENTES" --check
python3 tools/prepare_hand_detail.py "$FUENTES" --output "$DESTINO"
cmp "$DESTINO/src/hand-detail.js" src/hand-detail.js
cmp "$DESTINO/assets/hand-detail/pigment.png" assets/hand-detail/pigment.png
```

El mapa de 416 × 400 reduce el contraste en el dorso. El valor 128 conserva el tono elegido. Las coordenadas del antebrazo fuera de esta isla reciben el valor neutro del borde. La textura de los perfiles GLB se prepara con el tono correspondiente y un segundo canal UV. [Verificación](../../specs/023-manos-anatomicas/evidence.md).
