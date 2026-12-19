# Plan y reversión

1. Recuperar las posiciones y pesos de v0.20.46. Medir componentes de la malla, cambios de longitud por arista en poses del juego y el borde de la manga. Añadir regresiones.
2. Comprobar las huellas y licencia de HM08 y del target adulto. Extraer únicamente la mano y el tramo de muñeca cubierto por la manga. Alinear el carpo y las falanges con el rig, repartir pesos de oposición y flexión y soldar las transiciones.
3. Revisar las dos manos en WebGL2 y al reabrir las exportaciones. Comprobar los ensayos de agarre con los vértices nuevos, los controles del creador, los contratos de LOD y el HTML autónomo.
4. Actualizar la documentación y los límites de cobertura. Para revertir, deshacer el cambio en una nueva rama, reconstruir el HTML y volver a exportar ambos perfiles. No cambia el formato de las partidas.
