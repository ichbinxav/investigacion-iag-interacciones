# Interacciones LXVII · Lectura mínima sin entrenamiento

Ejecutar python pixeles.py y python prueba.py sin -O con NumPy, scikit-learn 1.8 y Matplotlib 3.10.8. Desarrollo sobre datos reales almacenados, consultas simuladas y exactas. No se cuenta el acceso inicial al catálogo ni el tiempo de diseño como consultas al objeto nuevo. No se ha medido energía.

## Identidad de imágenes

Primeras N filas de load_digits en orden original, 8 por 8, intensidades enteras 0 a 16. Cada lectura da una intensidad. Se conoce que la entrada coincide exactamente con una fila del catálogo. La salida es su índice y permite recuperar la fila almacenada. No es clasificación de imágenes nuevas. No hay aprendizaje estadístico. Se inspecciona el catálogo completo para construir el índice.

Se prueba primero cada columna y cada pareja fija. Para dos lecturas adaptativas se prueba cada primera columna j. Para cada valor v se agrupan las filas compatibles y se exige que haya una columna que tome valores distintos en todas ellas o que quede una sola fila. Es necesario porque no queda más que una lectura tras v. Es suficiente por consulta directa. Si ninguna j sirve, dos lecturas no bastan. Se devuelve la primera estrategia válida, sin optimizar la media. El coste de diseño depende del tamaño del catálogo.

10 imágenes requieren una columna (26). Para 20 sirven 2 y 26, índices desde cero. Para 50 ninguna pareja fija entre 2016 funciona. La primera columna adaptativa válida es 3 (fila 1 columna 4 contando desde uno). El segundo índice depende de la intensidad. 98 consultas para 50 aciertos sobre 50, dos casos terminan tras una. El máximo dos es óptimo. Para 100 se descartan todas las estrategias de profundidad dos. No se afirma que tres basten.

Fuera del contrato hay colisiones. Con las dos posiciones fijas del catálogo de 20, otras 377 de 1777 entradas dan una clave presente. Si se permite cualquier imagen nueva, cambiar un píxel omitido deja intacta la transcripción e impide reconstrucción exacta universal. Si diez píxeles binarios son libres hay 1024 entradas y dos consultas binarias producen a lo sumo cuatro hojas.

## Umbral con costes individuales positivos

Para decidir si hay k unos entre n bits arbitrarios se consulta por coste creciente hasta ver k unos o n-k+1 ceros. Los ganadores observados son el certificado de coste mínimo para esa entrada. Para d=max(n-k,k-1) el peor exceso óptimo determinista es la suma de los d costes más altos excluido previamente un máximo. El exceso es el coste de los perdedores leídos, como mucho d, y ninguno es la última lectura, que cuesta al menos tanto como cualquiera anterior. Esto da la cota superior.

Si d=n-k, fijar los k-1 más baratos a uno. Entre los d+1 restantes contestar cero a los primeros d consultados y uno al último. Hay que descubrir el último porque hasta entonces siguen siendo posibles ambos resultados. Los d ceros cuestan como mínimo la suma indicada. Invertir bits y umbral para d=k-1. Demostración propia en esta entrega sin afirmación de novedad. En la primera prueba falló la hipótesis de sumar los d costes más baratos. Se corrigió y repitió todo.

## Ventanas y prueba de escala

Se reutiliza la demostración histórica de ventanas para umbral intermedio, consulta individual unitaria, sin ruido. Cola de posiciones pendientes, cada índice entra y sale una vez. Tiempo O(n), memoria O(w) en el lector. El banco auxiliar sí recorre datos completos para contrastar.

Relieve por diferencias horizontales mayores que 5, fotos por suma RGB de al menos 384, dígitos por intensidad al menos 8. Ventanas por fila de ancho 16 y umbral 8, dígitos aplanados por imagen. Sobre 799856 valores se resolvieron 754931 ventanas sin discrepancias con 516707 consultas. El certificado retrospectivo suma 482021. La regla reflejada gastó 516980. Prueba separada de mayoría estricta por fila con costes simulados 1+(7i mod 11). 2995 decisiones correctas, coste 2341635 frente a 3297532 en orden natural con parada, certificado 1679384. No sumar ambos ensayos. Los segundos del CSV incluyen verificaciones y rivales. Los datos no prueban optimalidad media ni universalidad.