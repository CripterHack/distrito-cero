# Jugador y residentes bajo la misma luz

En v0.20.32 el perfil Ébano muestra más blanco del ojo bajo el párpado superior que el residente del Mercado, la camiseta urbana tiene facetas radiales y los zapatos de otros transeúntes desaparecen en la acera. La escena de referencia y los dos guardados de visita están en la [revisión anterior](../008-jugador-personalizable/README.md). Esta unidad continúa el PR #76 desde `2aeee8e` y contribuye al issue #5.

| Situación en el juego | Comparación de aceptación |
| --- | --- |
| El jugador mira al frente y parpadea | Revisar el arco del párpado, iris y blanco inferior en varios tonos de piel bajo la misma cámara. El reflejo debe seguir la luz y la superficie ocular. |
| El residente camina con luz frontal y rasante | Conservar la posición de los rasgos y la ropa en ambos niveles de detalle al recuperar los mapas del civil de Higgsfield. Comprobar por separado la unión de los dedos. |
| El jugador gira el cuello o se sienta con el corte urbano | Revisar la dirección de las caras y la continuidad del tejido en la camiseta y comprobar el estiramiento del pantalón. |
| Un peatón cambia entre calzada y acera | Comparar el plano de apoyo de los zapatos y la sombra con la superficie de la calle. Conservar los asientos y la posición de simulación. |

El creador, las partidas y la escala en metros se mantienen. La comparación de calle fija la pareja de personajes, sus posiciones, la cámara y las luces de cada toma. El coste en hardware físico y la aprobación artística se evalúan aparte.

## Qué se aprecia en el juego

Las cartas y el vídeo ponen v0.20.32 y v0.20.33 lado a lado en la calle del Mercado, con la misma cámara y los mismos actores. Hay primeros planos con luz de día, rasante y de noche, y una secuencia de 1,20 s en la que ambos personajes caminan unos 1,62 m. [Comparación en la calle, retratos y vídeo](../../qa/cast-lighting-v02033/README.md).

- Con el tono Ébano, la sombra del párpado superior llega hasta el iris y el blanco inferior conserva el 95 % de su luminancia diurna. Se repite la toma con los tonos Trigo y Marfil, al girar la vista y durante el parpadeo. [Retratos y medidas de la abertura del ojo](../../qa/player-eye-contact/README.md).
- En el residente se distinguen mejor el borde del párpado, el puente de la nariz y los pliegues de la chaqueta. En la cara, el error angular medio del mapa de normales respecto al original 4K baja de 7,87° a 2,10°. Persiste pigmento oscuro alrededor de los ojos. [Material bajo luz diurna y lateral](../../qa/market-resident-material-v02033/README.md).
- En las quince muestras de marcha de otro residente, la suela de apoyo queda a la altura de la acera. En la revisión anterior se hundía 13 cm. [Fotos y medidas de la suela y la sombra](../../qa/native-crowd-ground/README.md).
- Al cambiar el tinte urbano, el centro del ribete mantiene el mismo gris y las solapas toman el nuevo color. Al sentarse, una arista del vaquero que mide 13,6 cm en reposo llega a 20,0 cm, frente a los 23,3 cm anteriores. [Tres luces, tres tintes y medidas del vaquero](../../qa/urban-garment-v02033/README.md).

Para inspeccionar la geometría y las acciones del civil en otro motor, se pueden reconstruir sus dos mallas de calle. La escena de Blender reúne a los tres personajes en reposo bajo la misma iluminación y conserva las acciones importadas. [Receta de exportación y escena](../../assets/mercado-20261126/residente-de-calle.md).

## Partidas y revisión técnica

Se importaron las visitas de Nómada y Aurora de v0.20.32, se cerró Chromium y se reabrió el mismo perfil. Los dos guardados conservaron los 14 campos de apariencia y las coordenadas del Mercado. El residente quedó a 3,77 m de ambos jugadores y las suelas quedaron entre 0 y 0,70 mm de la acera. Otra prueba cubrió cuatro apariencias y quince fotogramas del creador y del juego. [Partidas de visita y pasos para abrirlas](../008-jugador-personalizable/README.md) · [Verificación del creador y las partidas](https://github.com/CripterHack/distrito-cero/actions/runs/46847512530).
