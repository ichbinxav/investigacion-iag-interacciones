# Primera aplicación de la versión 2: votos de Galaxy Zoo (fijada el 23-12-2026, antes de mirar resultados)

- **Datos:** `datos_nuevos/galaxy_zoo/desarrollo.npz` (46.569 galaxias; campos `ids`, `votos` con tres recuentos, `aviso`). Se excluyen las que llevan aviso de tamaño. El examen (`examen.npz`) está cerrado.
- **Pregunta:** ¿cuál de las tres respuestas (lisa, con rasgos, artefacto) es la más votada por el panel entero?
- **Acción:** pedir un voto más. Coste: 1 por voto. El orden de los votos de cada galaxia lo fija `v2/gz.py` (función `orden`), igual para todos.
- **Fallo:** parar con una respuesta que no está entre las más votadas del panel entero (función `correctas`).
- **Riesgo:** como mucho el 2 % de galaxias con fallo, con confianza del 95 %.
- **Presupuesto de calibración:** 3.000 galaxias de desarrollo con panel entero, las mismas para todos (las 3.000 primeras por orden de `sha256('calibra-v2-' + id)`). Lo que cada método gaste en aprender se cuenta aparte.
- **Coste total:** votos pedidos, más los de vigilar y los de volver al panel entero tras un aviso.
- **Rivales que debe incluir el examen:** número fijo de votos; ventaja de m votos; regla de dos señales; regla Beta de Adaptive-Consistency; parada óptima por programación dinámica con un modelo de votos ajustado en calibración.
- **Solo recuentos:** no hay orden real ni identidad del votante. Vale para «coincidir con el panel guardado», no para predecir votos nuevos.
