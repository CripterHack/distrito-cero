# Altas luces de Aurora en glTF

El tinte de piel que el juego aplica a Aurora lleva el canal rojo por encima de 1 en parte de la frente y las mejillas. El estudio inicial perdía allí las diferencias de pigmento al guardarlas en una textura sRGB de 8 bits. La conversión actual comprueba el material en GPU. Cuando algún fragmento supera 1, comprime los máximos desde 0,90 en luz lineal y escala los tres canales por el mismo factor. La pendiente de la curva es continua en ese umbral. El tono oscuro y la rugosidad se conservan.

| Medida sobre el albedo facial portátil de Aurora | Conversión inicial | Conversión revisada |
| --- | ---: | ---: |
| Texels con rojo 255, incluidos los márgenes dilatados | 53,53 % | 0,00 % |
| Error absoluto medio de cromaticidad en luces altas | 0,01577 | 0,00099 |

La referencia es el pigmento del shader del juego, capturado a media exposición antes de aplicar luces, llevado de nuevo al espacio lineal y multiplicado por dos. La cromaticidad es RGB lineal dividido por la suma de sus canales. Para medirla se toman los texels con máximo nativo mayor que 1,01. Los texels con máximo menor que 0,89 coinciden byte por byte. Estos dos márgenes cubren el redondeo de la referencia de 8 bits.

La corrección cambia un único bloque binario del GLB de Aurora, la imagen de albedo de la cara. Se verificaron la igualdad de las demás imágenes, la forma, las normales, los ojos, los pesos y las once acciones. El GLB de Nómada coincide en todos sus bytes. En el estudio de tres personajes el cambio de Aurora es discreto. La iluminación dinámica de la córnea, la sombra del párpado y la diferencia de contraste con el residente siguen dependiendo de las superficies y de la luz de cada escena.

## Reproducir

Genera ambos perfiles con el exportador inicial de textiles y el revisado, usando exactamente el mismo HTML y neutral. La prueba compara los dos pares de GLB, comprueba los bloques binarios y mide el pigmento nativo con el shader del archivo HTML especificado.

```sh
export DC_QA_BROWSER=/usr/bin/chromium
python3 tools/qa/check_player_face_gamut.py --before artifacts/perfiles-anteriores --after artifacts/perfiles-nuevos --html index.html
```

En la entrega el HTML tiene SHA-256 `ae3886c4f679b57aca5b7aafe5770b2d075b4dd2c1d595073a3bb7e5554ee2b2`. Nómada conserva `e80b26289a94ea7e0d81b972390142222e2605224d06f8bc9eb7c5baa45d45d2`. El GLB revisado de Aurora tiene `6d3da8e5ade5ffcfd94f4ab4bc137a8cbe39729216e2b6170af03ef477a02a8a`. Ambos pasaron el validador Khronos sin errores ni avisos.
