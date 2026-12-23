# A · Descubrir frente a certificar en intervalos OR

Nota de investigación confidencial. Cálculo asistido por IA. Coste limpio bajo obligación de corregir f mentiras, no coste máximo cuando ocurren. Se devuelve todo el vector fijo. El algoritmo puede aleatorizarse y la entrada no conoce la semilla. Cada pregunta OR de longitud hasta B cuesta una unidad. La siguiente derivación también precisa una condición suficiente para estabilización con otras familias de pruebas.

Sea d=f+1. Para x, un testigo de la coordenada i es una prueba que cambia al invertir ese bit. Se necesitan d por coordenada, pues en otro caso el vecino reproduce la historia limpia. Bastan porque un uno añadido contradice las pruebas negativas de esa posición, y si solo se eliminan unos, los positivos que aíslan cualquiera de ellos contradicen la alternativa. En una rama de respuestas incompatibles con la ruta limpia prevista se puede completar por mayoría con 2f+1 repeticiones nuevas por posición. Esto garantiza corrección, aunque fuera de ruta el precio crece.

Para una ruta de descubrimiento H, sea c_i su número de testigos ya adquiridos. El coste residual de los unos es la suma de (d−c_i) positivos truncados a cero, pues una prueba positiva aísla como máximo un uno. En cada racha de ceros se maximiza la suma de déficits sobre índices separados al menos B. La cota es alcanzable. Con déficits u_i, el máximo de prefijo F_i satisface F_i=max(F_{i−1},F_{i−B}+u_i) con F_j=0 para j≤0. Iniciar F_i−F_{i−1} intervalos en i, de largo B recortados al final de la racha. Cubren i al menos F_i−F_{i−B} veces. El telescopaje da exactamente el máximo. Sin historia el precio es dC(x), con C número de unos más suma de techos longitud/B por racha.

Basta considerar árboles que separen candidatos limpios. Una prueba que no separa se puede trasladar al final de la ruta sin cambiar su respuesta limpia. Una vez separado x se completa por la regla anterior. Un historial durante la ejecución que contradice lo previsto activa el respaldo. El valor R es el mínimo sobre mezclas de árboles del máximo en x del coste medio de ruta más residual dividido por dC(x).

## Extensión condicional

Supongamos que en un sistema finito el coste residual tiene representación exacta max_P (d |P| − Σ_{i en P} c_i), incluyendo vacío, con cardinal máximo C(x), y que cada pregunta testimonia a lo sumo un elemento de cada P. El exceso escalado por d respecto a 1 es el valor minimax de

    (|H| + max_P [−d(C(x)−|P|) − Σ c_i])/C(x).

Cada término decrece débilmente. Para d≥D, siendo D la profundidad máxima de los árboles reducidos, los conjuntos de cardinal inferior aportan a lo sumo −D y algún conjunto máximo aporta al menos −|H|≥−D. Por tanto el exceso escalado se estabiliza. El máximo y la minimización preservan el orden. Para intervalos D≤B(2n−B+1)/2 por no repetición. No se presupone esa representación en sumas cuantitativas.

## Evidencia y límites

audit.sh recompila el verificador de XLV y contrasta 42 certificados de juego con aritmética racional, entre ellos n=B=6 y d=3,4,21 con exceso escalado 8/15. La monotonía y el límite 21 cubren d≥3 para ese par. Para d=2 el exceso es 235/438. No hay auditoría externa, prueba de Lean completa ni reproducción integral de los bancos de XLIV–XLV. [Instance Complexity and Unlabeled Certificates](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.ITCS.2020.56) sitúa el problema en una tradición anterior. Revisar la diferencia del canal con mentiras y coste limpio antes de consultar a especialistas como Guy Blanc o considerar Theoretical Computer Science.

Para los cuatro motores, el estado común puede representarse por hipótesis factibles y presupuestos residuales. En horizonte finito, minimizar entre coste terminal admisible de aceptar, reparar, repetir o abstenerse y mínimo de coste de consulta más valor posterior esperado. Se obtiene por inducción sobre el horizonte separando la primera acción. Para un entorno adversario rectangular sustituir la esperanza por máximo entre sucesores factibles. Mantener el presupuesto restante como parte del estado evita conceder cuatro fallos por ronda. Es programación dinámica conocida. Sin hipótesis comunes no hay razón para que C_descubrir/C_verificar y C_recalcular/(C_verificar+C_reparar) coincidan.
