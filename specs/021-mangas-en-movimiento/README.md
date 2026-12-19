# 021 · Mangas en movimiento

[DC-005](https://github.com/CripterHack/distrito-cero/issues/5) · [Punto de partida](../020-caida-hombros/evidence.md)

Al apuntar y recargar, la manga de la cazadora urbana atraviesa el costado y se pliega sobre sí misma en la sisa y el codo. En la complexión máxima, la rotación del pecho también empuja el costado contra el antebrazo. En v0.20.44 se reproducen 1.324 pares de caras en ocho de las 48 poses y 402 en doce de los 162 giros.

## Criterios

- Reducir los cruces internos sin empeorar las otras poses y comprobar ambos sentidos de giro en el rango del creador.
- Mantener la malla base, UV, colores, controles de personalización, contactos de las manos, paletas del esqueleto y archivos de partida.
- Contrastar la deformación del motor con la referencia geométrica y revisar la continuidad visual en los dos lados con el equipo visible.
- Conservar la prueba específica de asiento y volante. Documentar por separado los casos de uso que siguen pendientes.

## Solución

El ajuste lee la posición del codo y la muñeca de cada brazo respecto al pecho. Cuando el brazo se recoge hacia delante, la manga gana espacio hacia fuera y el panel lateral cede. La cara interior del codo se abre al aumentar la flexión. La holgura varía con la complexión. En cuerpos anchos, al bajar el antebrazo frente al abdomen, la manga gana hasta 8 mm más hacia delante. En las tallas más estrechas, el borde derecho del cierre se recoge hasta 0,6 mm. En las más anchas, la rotación entre la columna y el pecho aparta el antebrazo hasta 12 mm del costado.

[El sombreador](../../src/renderer.js) aplica el ajuste a la cazadora urbana del jugador después de la mezcla de cuaterniones duales. Conserva la paleta y corrige la normal de la tela a partir de las derivadas de los desplazamientos, con los pesos locales constantes. La [referencia de CPU](../../src/jacket-fit.js) reproduce las posiciones para autoría y pruebas. El cálculo depende de la postura y de la complexión. No requiere identificar el arma o la fase de animación.

Se conserva la ropa de reposo en los GLB. Los visores glTF genéricos aplican su propia deformación de esqueleto y carecen de este paso posterior. El residente sigue sirviendo como referencia de proporción, materiales y pliegues bajo la misma luz.

[Plan y reversión](plan.md) · [Tareas](tasks.md) · [Mediciones y alcance](evidence.md) · [Galería WebGL2](../../qa/sleeves-v02045/README.md)
