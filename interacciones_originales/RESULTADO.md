# Interacciones: certificado mínimo con costes variables

23-12-2026. Extensión del certificado retrospectivo de XXXV. El problema sigue siendo reconstruir un vector binario con preguntas OR a intervalos contiguos de longitud máxima `w`. Este cálculo conoce el vector de antemano y sirve como cota de comparación; no descubre el vector.

## Resultado y condición

Sea `c(a,b) >= 0` el coste de consultar `[a,b)`. Si para cada `i` y todo intervalo permitido que contiene `i` se cumple `c(i,i+1) <= c(a,b)`, hay un certificado óptimo que pregunta individualmente cada positivo. Para los ceros, cada intervalo negativo permanece dentro de una racha de ceros. El coste óptimo es

`sum_{i:x_i=1} c(i,i+1) + sum_{rachas R} DP(R)`.

Para una racha `[l,r)`, `DP(l)=0` y `DP(t)=min_{max(l,t-w)<=a<t} (DP(a)+c(a,t))`. Una cobertura óptima de `[l,t)` puede ordenarse por su extremo derecho; su último intervalo empieza en `a`, y la cobertura anterior llega al menos hasta `a`. Con costes no negativos se puede eliminar toda redundancia y aplicar la recurrencia. La condición de dominancia sustituye cualquier intervalo que certifique un positivo por la pregunta individual, sin elevar el coste. Los positivos y las rachas de ceros quedan así separados. Para coste unitario, vuelve exactamente `P + sum_R ceil(|R|/w)` de XXXV.

**Límite:** con costes arbitrarios la separación falla. Para `x=11`, `w=2`, `c(0,1)=c(1,2)=4`, `c(0,2)=1`, el intervalo completo no aísla ningún positivo y ambos individuales siguen siendo necesarios. En cambio para `x=10`, `c(0,1)=4`, `c(0,2)=1`, `c(1,2)=1`, el intervalo `[0,2)` aísla el positivo y el certificado cuesta 2, frente a 5 según la fórmula separada. No aplicar el algoritmo a costes que incumplan la condición.

## Verificación

`python3 interacciones_originales/certificado_costes.py` dio `OK: 370 vectores/ancho, oráculo exhaustivo y fórmula unitaria`. Enumeró todos los vectores para `n=1..6` y `w=1..min(n,3)`, comparó con todos los subconjuntos de intervalos con costes `c(a,b)=b-a`, y verificó la fórmula unitaria. No hay datos industriales ni evaluación de política adaptativa. El código de fuerza bruta solo es apto para casos pequeños.

## Próximo experimento

Medir costes físicos de consultas de distintas longitudes y comprobar la condición de dominancia. Si falla, resolver la cobertura conjunta de positivos y ceros, sin usar la descomposición anterior. Comparar después una política online en datos no usados para ajustar sus parámetros y contar exploración y fallos.
