# Diagnóstico complementario de la salida

Este análisis separa el coste en pérdida atribuible a la tabla de salida del acumulado antes de ella. Queda fuera de la decisión primaria de las 16 tasas. En la primera muestra se prueban los dos extremos y la selección de confirm.md. Se reutilizan los estados ocultos finales ya calculados, sin retocar la red, cruzándolos con la matriz de salida del modelo BF16. Se prueba también la matriz comprimida sobre los estados iniciales del experimento BF16 ya procesados por todos sus bloques.

Para cada candidato, usar los índices $i,j$ para el prefijo (entrada y cuerpo) y la salida, respectivamente, con 0 para BF16 y 1 para comprimido. $L_{ij}$ es la pérdida media por objetivo. Sean

$$
A=L_{10}-L_{00},\qquad B=L_{01}-L_{00},\qquad I=L_{11}-L_{10}-L_{01}+L_{00}.
$$

Entonces $L_{11}-L_{00}=A+B+I$ por cancelación exacta. Medir $I$ evita dar por hecho que las dos contribuciones son aditivas. La diferencia $L_{11}-L_{10}$ cuantifica el efecto de comprimir únicamente la proyección final, condicionada al mismo estado del modelo comprimido. No permite atribuir todo el residuo a las capas internas, pues el prefijo también incluye la tabla de entrada. Las sustituciones con una matriz de 16 bits son controles diagnósticos que cuestan más bytes. Ninguna entra en la búsqueda del mínimo. Un resultado favorable al devolver toda la precisión a la salida no indica que exista una manera de hacerlo al mismo coste.
