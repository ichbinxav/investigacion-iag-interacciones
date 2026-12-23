# Interacciones LXVI · Cuándo se puede alcanzar siempre el mínimo

Consultas exactas deterministas, conjunto finito de entradas, acciones estáticas de coste positivo aditivo, salidas identificables. La salida puede ser una tupla. No hace falta distribución.

Sea C(S,x) el coste mínimo de distinguir la respuesta de x entre las entradas compatibles S, conociendo x. Sea T el subconjunto que queda tras observar la respuesta de x a la acción a. Definimos la pérdida de esa consulta como

    L(S,x,a) = c(a) + C(T,x) − C(S,x).

Es no negativa porque preguntar a y completar el certificado ofrece una solución factible. En cualquier ruta que termine con la respuesta fijada, la suma telescópica de pérdidas es exactamente el coste pagado menos el certificado inicial. Una pérdida positiva nunca se recupera.

## Criterio necesario y suficiente

Un estado admite una estrategia simultáneamente mínima para todas sus entradas si ya está resuelto o existe una pregunta que divide el estado, tiene pérdida cero para TODAS las entradas y deja TODAS sus ramas con la misma propiedad recursiva. Necesidad por la suma no negativa. Suficiencia por inducción sobre el tamaño del conjunto. Si ninguna pregunta pasa el criterio, ningún árbol exacto alcanza siempre el mínimo. Tampoco una mezcla de árboles exactos puede alcanzarlo en esperanza para cada entrada por no negatividad y finitud.

Ejemplo de por qué hay que mirar las ramas. En a XOR (b OR c), preguntar a es indispensable y tiene pérdida cero para todos. Después, para 10 se necesitaría consultar primero b y para 01 primero c. El mínimo simultáneo es imposible.

## Verificación

Ejecutar python interacciones_originales/LXVI/lxvi.py desde la raíz. Implementación para bits individuales de coste uno. Devuelve el árbol o None. Contraste con LXV, que calcula el exceso minimax por otra recurrencia y enumera certificados. Las 276 funciones booleanas de una a tres variables coinciden. Admiten mínimo simultáneo 4/4, 8/16 y 40/256. Se comprueba cada hoja con cada entrada.

Con seis bits, la selección condicional de LXV alcanza el mínimo en las 64 entradas con cuatro consultas, y la paridad exige las seis. Alarma y ventanas no lo admiten. Conservar el algoritmo histórico de ventanas para su régimen. Es un criterio de existencia, no una política escalable. Coste de análisis exponencial. Sin ruido ni prueba de novedad bibliográfica.