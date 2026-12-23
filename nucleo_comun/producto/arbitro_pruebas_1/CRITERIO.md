# Escrito antes de calcular
1. SVM: la minimalidad del informe es falsa si, con solución dual única, quitar un vector soporte deja el mismo modelo.
2. Votación: «cambio de respuesta en empates» es artefacto si con 20-20 se cuenta como fallo dar una de las dos más votadas. Se recalcula el riesgo exacto solo con ganadora única (A<B). Rival: Adaptive-Consistency con umbral calibrado al 1 %.
3. Evaluaciones: rival flojo si añadir la parada exacta (o el orden por historia) a la prueba de signos cambia la comparación.
4. Bases de datos: se rehacen medias, pérdidas y certificados con examen_casos.json, y se compara con el mejor de C y D elegido por tabla.
