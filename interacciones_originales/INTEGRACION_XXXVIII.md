# Integración de refuerzo con costes variables en Interacciones XXXVIII

23-12-2026. Se conserva `decode` y `train` originales. Solo cambia la selección de consultas de refuerzo concordantes: `complete()` se compara con el óptimo de coste de `refuerzo_costes.py`. Ante discrepancia se usa la misma recuperación de XXXVIII para `f=1`: la primera respuesta falsa ya ha consumido el presupuesto y se reconstruye de nuevo.

## Verificación

`python3 interacciones_originales/integra_xxxviii.py --autocontrol`: 903 inversiones posibles de una respuesta inicial sobre todos los vectores de longitud 1 a 6; el candidato final fue exacto y el fallo se detectó en todos. Esto no prueba fallos persistentes ni causa común.

`python3 interacciones_originales/integra_xxxviii.py`: toma `concrete.csv` de XXXV, umbral calculado con su primer tercio y solo el resto (687 bits; 6 positivos), en seis bloques hasta 128. Simula las consultas OR. El coste es una **función supuesta** de la longitud, no una medición de hormigón ni de sensor. No usa el resto para ajustar parámetros.

| Coste supuesto por consulta | Refuerzo original, coste total | Refuerzo óptimo, coste total | Doble lectura del árbol inicial | Triple lectura del árbol inicial | Original con una respuesta inicial invertida por bloque | Óptimo con la misma inversión |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 272 | 272 | 442 | 663 | 482 | 476 |
| 1 + 0,5·(longitud−1) | 842,5 | 842,5 | 950 | 1.425 | 1.174 | 1.174 |
| 1 + 0,05·(longitud−1) | 329,05 | 329,05 | 492,8 | 739,2 | 551,2 | 551,2 |
| 1 hasta longitud 8; 4 para longitud 9–16 | 401 | **317** | 448 | 672 | 554 | **509** |

En el último modelo, el coste total sin fallo baja un 20,95 % frente al refuerzo original. Con la inversión escogida en cada uno de los seis bloques, baja un 8,12 %. **Este modelo de costes fue propuesto para explorar el método tras observar que los tres primeros empataban; el resultado es exploratorio.** La doble y triple lectura mostradas son costes nominales sin avería y no se deben comparar directamente con la recuperación tras una avería. Ambas variantes detectaron las seis inversiones.

## Interpretación y límites

El óptimo de refuerzo no puede encarecer el refuerzo concordante a coste fijo, pero no garantiza mejorar el coste total bajo fallo: cambia qué pregunta se hace primero y, por ello, cuándo se detecta la discrepancia. Aquí mejoró o empató. La política inicial sigue ignorando el coste por longitud. Las etiquetas de `concrete.csv` son umbrales estadísticos, no fallos de un sensor de hormigón. No se midieron tiempo, energía, euros ni señales físicas. Los costes de resolver cada LP tampoco están incluidos.

La siguiente prueba debe registrar costes reales de acciones OR y tiempo del optimizador, contrastar varios flujos y frecuencias de avería antes fijadas, y estudiar el árbol inicial conjuntamente con la protección. Para un sensor averiado permanentemente hace falta otro contrato de fallos: `f=1` respuestas falsas por bloque no basta.
