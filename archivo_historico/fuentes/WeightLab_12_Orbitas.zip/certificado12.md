# Certificado finito del 2 % y de sensibilidad a las ventanas

**Alcance.** Este resultado se refiere exactamente a las pérdidas numéricas archivadas de los cinco modelos y cuatro controles. Se toman como números binarios finitos, convertidos sin redondeo a racionales. No prueba que otro programa produzca las mismas pérdidas, no cubre error numérico de las operaciones previas al archivo y no proporciona una garantía para datos nuevos. Se añadió después de medir la calidad.

## 1. Condición necesaria y suficiente en las muestras

Para un candidato $c$, una referencia $j$ y un lote, sea $d_i$ la NLL media del candidato menos la de esa referencia en la ventana $i$. Si $p_i$ son pesos no negativos que suman uno, se usan los mismos pesos en todos los modelos. Puesto que cada ventana tiene 128 predicciones, para $p_i=1/8$ se recupera la PPL usual por token.

$$
\frac{\mathrm{PPL}_c(p)}{\min_j\mathrm{PPL}_j(p)}=\exp\left(\max_j\sum_i p_i d_{ij}\right).
$$

En efecto, la exponencial es estrictamente creciente y dividir exponenciales resta exponentes. El máximo de las diferencias corresponde al mínimo de las NLL de referencia. Se cumple estrictamente el objetivo si y solo si todas las diferencias son inferiores a $b=\log(1+1/50)$. El programa certify12.py emplea la serie alternada de logaritmo en $1/50$. La suma hasta el término 18 es una cota inferior, y la suma hasta el 19, una superior. Su diferencia es menor que $10^{-30}$. Se comprueban con fracciones exactas los 40 contrastes en los pesos uniformes. La comparación se hace con una referencia global por lote, sin cambiarla por token.

## 2. Peso máximo que puede redistribuirse

Sea $u=(1/8,\ldots,1/8)$ y $T(p,u)=\tfrac12\sum_i|p_i-u_i|$. Es la masa total desplazada de unas ventanas a otras. Para una referencia fija, escribir $d_{(1)}\le\cdots\le d_{(8)}$ y $m=d_{(8)}$. Si se permite desplazar hasta $t\le7/8$, la peor diferencia es

$$
u^\top d+\sum_{k=1}^7 (m-d_{(k)})\min\{1/8,\max(0,t-(k-1)/8)\}.
$$

**Demostración.** En cualquier redistribución, la masa que llega a cada ventana tiene rendimiento por unidad a lo sumo $m$. Puede colocarse toda en una de valor máximo, cuya capacidad es $7/8$. Para minimizar el valor retirado, se toma primero todo lo posible de una ventana de menor $d$. Si se retirase masa de una ventana más costosa existiendo una más barata con saldo, cambiar la procedencia de esa masa solo aumentaría el valor final. Repitiendo se obtiene exactamente la expresión indicada, que también cubre los empates. Para $t>7/8$ el máximo sigue siendo $m$.

Se invierte la función lineal por tramos hasta alcanzar el umbral. Tomar el mínimo de esos radios en todas las referencias es correcto porque el máximo sobre pesos y el máximo sobre el conjunto finito de referencias conmutan. Se repite por lote y se conserva la menor cota. El archivo certify12.json incluye el intervalo racional del radio y porcentajes redondeados hacia abajo. Utilizar desplazamientos estrictamente menores que el valor publicado. En un lote, eliminar una ventana y redistribuir uniformemente su peso tiene $T=1/8$. No se deduce que se pueda eliminar el mismo porcentaje de tokens escogidos libremente dentro de una ventana.

## 3. Mezclas de los dos lotes

Para una mezcla $\alpha\in[0,1]$, la diferencia de NLL en cada referencia fija es una combinación convexa de las dos diferencias. Si ambas son estrictamente menores que $b$, también lo es cualquier mezcla, incluso al volver a elegir la referencia más exigente en la mezcla. El argumento se mantiene si se usa la referencia ganadora de cada lote antes de mezclar las NLL. No cubre nuevas ventanas. El remuestreo estadístico explora también ponderaciones mucho más alejadas e incertidumbres que este certificado determinista no limita.

## 4. Prueba independiente

verify_radius12.py vuelve a resolver los 40 problemas mediante programación lineal sobre pesos y desviaciones absolutas, y comprueba la omisión de cada ventana de F con ambas muestras. La programación lineal en coma flotante es una verificación numérica adicional. El cálculo racional es la base del certificado.
