# Plan de trabajo y reversión

1. Congelar las cámaras y poses de [019](../019-pliegues-en-movimiento/README.md) que corresponden al asiento y los giros. Añadir luz lateral de calle y vistas cercanas de hombro a ambos extremos de complexión.
2. Medir el desplazamiento lateral al cambiar la complexión y el ángulo entre caras en la parte alta de las mangas. Descartar reducir globalmente los reflejos de la tela porque la silueta ya muestra la arista.
3. Repartir el giro entre pecho, clavícula y brazo al cargar la malla urbana. Ajustar el intervalo vertical de la deformación en CPU y WebGL2 y comprobar sus normales. Proteger el material de las otras prendas.
4. Probar la zancada del corte entallado con mayor resolución temporal y volver a medir la costura central en todo el rango de complexión.
5. Verificar el juego autónomo, las pruebas de geometría, los perfiles editables y la galería. Dejar constancia de los límites en el seguimiento de DC-005.

Para revertir el cambio, revertir el commit integrado en una rama de trabajo, reconstruir con `python3 build.py` y volver a generar las exportaciones. Los identificadores de aspecto se conservan.
