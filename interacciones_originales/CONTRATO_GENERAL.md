# Interacciones: contrato general de información mínima

La unidad del producto es una **decisión verificable**, no un tipo concreto de dato. Una aplicación declara: mundos posibles `X`, respuesta exigida `Y(X)`, acciones disponibles `a`, observaciones `Z_a`, costes totales `c(a)` y límite de error `ε`. Una acción puede ser medir un sensor, consultar una base de datos, ejecutar un cálculo, pedir una verificación o añadir contexto a un modelo. La salida puede contener varias decisiones que comparten observaciones.

Con acciones exactas, el motor conserva `S(h)`, los mundos compatibles con la historia `h`, y para cuando `Y` es idéntica en todos ellos. Si una observación sirve para varias decisiones, se paga una sola vez. Con respuestas ruidosas o un riesgo permitido, se requiere un modelo de fallos o una calibración válida; el criterio de parada cambia a una cota justificada sobre el error de la decisión. No se puede transportar automáticamente una garantía entre sensores, datos y modelos de IA.

**Dos mínimos distintos:**

- `C_Y(x)`: certificado más barato si se conociera el mundo `x` antes de elegir las acciones. Es una cota retrospectiva.
- `V(S)`: coste mínimo de una política que todavía no sabe cuál es el mundo. En distribución conocida, `V(S)=min_a[c(a)+Σ_z P(z|S,a)V(S_{a,z})]`; `V(S)=0` si todas las respuestas `Y` compatibles coinciden.

En general `E C_Y(X) ≤ V(S_inicial)` y la desigualdad puede ser estricta. Por ello **no existe una promesa universal de alcanzar siempre el mínimo retrospectivo**. Sí podemos calcularlo exactamente en problemas pequeños, construir cotas inferiores y superiores en problemas grandes y medir el exceso que aún es reducible. La recurrencia de Bellman es conocida; no se presenta como invención.

## Tres tareas con el mismo motor

`python3 interacciones_originales/motor_general_exacto.py` enumera mundos y busca la política exacta. La implementación no cambia entre aplicaciones; cambian las acciones y la respuesta declaradas.

| Tarea artificial | Respuesta | Mejor coste esperado | Certificado retrospectivo esperado | Primera acción |
|---|---|---:|---:|---|
| Tres sensores, positivos raros | ¿Alguno positivo? | 1,5 | 1,3645 | Medición de grupo |
| Dos filas de una base de datos | ¿Existe un registro pendiente? | 1,2 | 1,05 | Consulta de existencia |
| Tres componentes de un cálculo | Paridad | 3,0 | 3,0 | Calcular un componente |

Los costes y probabilidades de estas tareas son supuestos y no resultados empíricos. La tercera es especialmente importante: **si todas las piezas son necesarias, el motor no inventa un ahorro**. Las tres instancias son pequeñas, finitas, exactas y con acciones estáticas. No incluyen fallos, cambios de distribución ni coste de planificar.

## Arquitectura escalable pendiente

1. Adaptadores que describan decisiones, acciones, costes y condiciones de verdad sin ajustar a mano la política.
2. Representaciones compactas del conjunto de respuestas posibles y certificados de parada. En sensores monótonos pueden ser cotas; en datos, predicados e índices; en cálculo, invariantes o residuos. Algunas aplicaciones solo admitirán garantías estadísticas.
3. Selección de la siguiente acción por coste esperado y valor para **todas** las decisiones compartidas, contabilizando verificación, exploración y recuperación.
4. Vigilancia de supuestos y vuelta a referencia cuando ya no se sostiene el riesgo prometido.
5. Ensayos nuevos y específicos frente al mejor método de cada aplicación, con coste completo. Que funcione en tres juguetes no demuestra universalidad ni ventaja comercial.

La línea de XXXV–XXXVIII es un adaptador valioso para sensores y consultas OR. No define por sí sola el alcance de Interacciones.
