# Interacciones · Rondas defectuosas y límite del redondeo exacto

**COGNITION ZERO · H118**  
23 de diciembre de 2026 · Nota matemática con pruebas reproducibles

Presentamos dos resultados distintos. El primero determina el coste adaptativo óptimo con cualquier presupuesto de fallos. El segundo identifica una frontera de cinco a seis canales para calcular ese coste a partir de una sola fracción. El primero tiene prueba analítica. La parte positiva del segundo usa una enumeración exhaustiva con testigos verificados por otro programa. El segundo no es nuevo y el primero solo en parte (véase el contexto bibliográfico).

## I. Modelo y resultado adaptativo

Sea un conjunto finito y no vacío de canales, cada uno con un valor verdadero fijo en un alfabeto conocido de al menos dos símbolos. Cualquier combinación de símbolos es admisible. Una ronda consulta un subconjunto permitido, cuesta una unidad y devuelve los valores de todos los canales de ese subconjunto. Las preguntas pueden repetirse. Toda coordenada pertenece a alguna pregunta permitida. Como máximo f rondas, elegidas incluso adaptativamente, pueden devolver un vector arbitrario. Se requiere exactitud para cualquier entrada y cualquier patrón de fallos. El número de rondas se minimiza en el peor caso.

Sea Cᵣ el tamaño mínimo de un multiconjunto de preguntas permitidas que cubra al menos r veces cada canal. El coste óptimo determinista adaptativo es

$$ Q_f = C_{f+1} + f. $$

En el modelo de sensores con dos extremos posibles por canal se toma como subconjunto informado el de las aristas que cruzan el corte. Se normaliza el sentido de los bits según el orden de los extremos. Los bits fuera del corte son constantes que podemos ignorar. El adversario también puede dejarlos intactos al construir la cota inferior.

## Cota superior por cancelación

Se consulta una cobertura mínima de multiplicidad f+1. Se guardan registros individuales formados por la pregunta y la respuesta, incluso cuando varias preguntas son iguales. Comenzamos con presupuesto residual b=f.

Mientras haya dos registros A y B que den respuestas diferentes a un mismo canal compartido, retirar ambos registros, volver a formular A, guardar su respuesta nueva y reducir b en una unidad. La elección de A y B puede ser cualquiera entre los pares en conflicto.

El invariante después de cada sustitución tiene dos partes.

1. Cada canal tiene al menos b+1 observaciones conservadas. Al retirar A y B y reponer A, la lista de subconjuntos pierde exactamente una copia de B. La cobertura de cada canal decrece a lo sumo en uno, aunque A y B tengan la misma máscara.
2. Como máximo b respuestas entre las conservadas y todas las que todavía se van a recibir pueden ser incorrectas. Cada par eliminado contenía al menos un error. Los pares retirados son disjuntos como registros históricos. Hasta una respuesta de reposición puede ser incorrecta y posteriormente eliminarse en otro par.

Cuando b llega a cero no hay desacuerdos posibles. En cuanto cesan los desacuerdos cada canal tiene observaciones unánimes y al menos una verdadera, pues b+1 excede a b. Se recupera el vector exacto. Se han pagado como máximo f consultas adicionales.

## Cota inferior por dos mundos indistinguibles

Para f=0, basta cubrir todas las coordenadas y es necesario hacerlo. Para f positivo, seguir una ejecución sin fallos de una estrategia que siempre acierta. Cada canal ha debido recibir al menos f+1 observaciones antes de terminar. En caso contrario bastaría cambiar exclusivamente ese canal y simular sus respuestas originales con hasta f fallos.

Sea t el primer instante de esa trayectoria en que todos los canales tienen f+1 observaciones o más. Se cumple t ≥ C_{f+1}. Hay un canal i que alcanza su observación f+1 exactamente en t. Considérese un segundo mundo que cambia solo i por otro símbolo. Se conserva el historial sin fallos del primer mundo hasta t−1. Desde t y durante f rondas, contando t, se responde según el segundo mundo. Si la estrategia intentara parar antes, se considera el prefijo obtenido.

Todo prefijo de ese historial es compatible con los dos mundos. El original exige a lo sumo f alteraciones a partir de t. El segundo exige a lo sumo f alteraciones anteriores a t. El historial común obliga al mismo algoritmo a escoger las mismas preguntas. No puede decidir con exactitud hasta haber superado la ronda t+f−1. Por tanto Q_f ≥ t+f ≥ C_{f+1}+f.

## Límites

La fórmula no mide el coste computacional de encontrar la cobertura mínima. Si se usa cualquier cobertura válida de longitud L, la misma cancelación garantiza L+f rondas a lo sumo. Las preguntas deben ser repetibles y el vector verdadero debe permanecer fijo. No se suponen fallos independientes. Una pregunta averiada que contesta siempre lo mismo rompe el resultado, porque repetirla no sirve. Si f cuenta preguntas averiadas distintas, cada canal debe estar en 2f+1 preguntas distintas o más. Un canal averiado no se recupera. El número f es un tope conocido, no una tasa de error: con fallos al azar esta regla no es la más barata. Con elecciones acopladas entre canales, el argumento de cambiar solo i puede fallar. La cota inferior solo necesita un vector posible con un vecino posible en cada canal.

## Verificación de la estrategia adaptativa

Desde la carpeta del proyecto se ejecuta con Python 3 y las aserciones activas.

```sh
(cd auditoria && python validate_cover.py)
```

El programa calcula coberturas mínimas por programación dinámica. Por separado busca árboles minimax con estados de compatibilidad para respuestas binarias. Esa búsqueda ignora las preguntas contenidas en otras de mayor soporte porque una proyección puede simular cualquier pregunta menor, incluso bajo fallos adversarios. No usa la fórmula para decidir la profundidad. Se revisan todas las 115 familias de subconjuntos no vacíos que cubren entre uno y tres canales, con f desde cero hasta cuatro. Además se enumeran las posibles respuestas de la estrategia de cancelación para el vector verdadero cero. Invertir los bits de cualquier canal durante todo el episodio preserva los desacuerdos y los pasos del algoritmo, de modo que basta comprobar este representante binario. Cuando dos familias generan exactamente la misma cobertura inicial ordenada, comparten la ejecución exhaustiva. Las sumas de hojas están ponderadas por familia. No son realizaciones aleatorias independientes.

En total, las 575 profundidades minimax coincidieron. Las sumas por familia de las hojas normalizadas fueron 12.170.879, de ellas 10.693.635 con algún fallo en una reposición. El verificador de la máquina sintetizada ensayó además 200.782 ejecuciones de los modos de reposición inmediata y aplazada, con patrones equivalentes. Las comprobaciones finitas son controles de implementación.

### Óptimo con lista fija

Una lista prefijada necesita y admite exactamente C₂f₊₁ rondas. Si algún canal aparece a lo sumo 2f veces, se eligen dos mundos que difieren solo en él. Se reparten sus respuestas discrepantes entre los dos mundos, dejando como máximo f discrepancias por mundo. La misma transcripción admite dos explicaciones. Con 2f+1 votos por canal la mayoría siempre es correcta.

### Variante de reposición aplazada

Al eliminar un par, en vez de pedir A de inmediato, se guarda una solicitud pendiente de A. La cobertura de los registros reales y los pendientes juntos sigue siendo como mínimo b+1. Solo se buscan conflictos entre registros reales. Si no quedan conflictos y cada canal tiene b+1 votos reales, se termina. En otro caso se ejecuta una solicitud pendiente que cubra algún déficit. Existe por el invariante. Cada petición diferida se carga a una cancelación previa, de modo que como máximo se ejecutan f. Es lícito descartar peticiones que sobren al terminar. Este cambio de calendario lo propuso el investigador.

## II. Hasta cinco canales basta una fracción y con seis puede fallar

Sea A la familia de subconjuntos permitidos. Su coste fraccionario para una cobertura se define por

$$
\rho^*(A)=\min\left\{\sum_{a\in A} x_a\ \middle|\ x_a\ge 0,\ \sum_{a\ni i}x_a\ge1\text{ para todo canal }i\right\}.
$$

**Resultado con verificación exhaustiva.** Para toda A que cubre entre uno y cinco canales y todo entero r ≥ 0,

$$
C_r = \left\lceil r\rho^*(A)\right\rceil, \qquad
Q_f = f+\left\lceil (f+1)\rho^*(A)\right\rceil .
$$

Las demandas son uniformes para todos los canales, se permiten repeticiones y todas las rondas cuestan lo mismo. La segunda identidad usa el modelo del apartado I.

### Lema de certificado finito

Elegimos un multiconjunto T de canales. Sea D el máximo de apariciones de T cubiertas por una sola pregunta, con multiplicidad. Escribamos |T|/D = p/q en forma reducida. Para cada j entre 1 y q se entrega una lista de preguntas de longitud ⌈jp/q⌉ que cubre al menos j veces cada canal.

1. Cada cobertura de orden r debe aportar r|T| apariciones y cada pregunta contribuye como máximo D. Por tanto Cᵣ ≥ ⌈rp/q⌉. El mismo recuento en una cobertura fraccionaria implica ρ* ≥ p/q.
2. El plan de orden q usa p preguntas. Dividir sus multiplicidades entre q da una solución fraccionaria de coste p/q. Así ρ* = p/q.
3. Para r = kq + j con 0 ≤ j < q, concatenar k copias del plan de orden q y una del plan de orden j. Se usa el plan vacío cuando j = 0. La longitud es kp + ⌈jp/q⌉, exactamente la cota inferior.

El lema demuestra la identidad para **todos** los valores de r de una familia certificada. La búsqueda de T emplea recuentos enteros que actúan como coeficientes del certificado. No hay entrenamiento de parámetros neuronales.

### Cobertura de casos

Si una máscara está contenida en otra permitida se puede sustituir por su superconjunto y descartar las observaciones sobrantes. Esto conserva los óptimos entero y fraccionario. Las opciones vacías son inútiles. Por tanto basta revisar todas las familias de máscaras máximas sin inclusiones mutuas que cubran todos los canales. No se agruparon etiquetas por isomorfismo.

| Canales | Familias | Planes comprobados | Certificados que usaron repeticiones en T |
|---:|---:|---:|---:|
| 1 | 1 | 1 | 0 |
| 2 | 2 | 2 | 0 |
| 3 | 9 | 10 | 0 |
| 4 | 114 | 138 | 8 |
| 5 | 6.894 | 10.616 | 985 |
| **Total** | **7.020** | **10.767** | **993** |

El generador enumera máscaras crecientes y excluye sus superconjuntos. El verificador independiente construye anticadenas por inducción en el número de canales. Separa las máscaras que contienen el último canal de las que lo omiten, borra ese canal y comprueba la ausencia de inclusiones entre ambas partes en la única dirección posible. La descomposición es única. El verificador elimina cada familia aceptada de su propio inventario, rechaza duplicados, exige que el inventario termine vacío y revisa los planes con aritmética exacta. La muestra completa está en pruebas.jsonl.gz, junto a familias.csv con costes de control para r de uno a cuatro.

Desde la carpeta del proyecto, el siguiente comando permite auditar el resultado sin repetir la búsqueda. Solo requiere la biblioteca estándar de Python.

```bash
python auditoria/verificar.py
```

### Primer tamaño donde falla la regla

Tómense dos grupos de tres canales. En cada grupo se permite leer cualquiera de las tres parejas y ninguna pregunta cruza de un grupo al otro. Un grupo necesita al menos ⌈3r/2⌉ preguntas por recuento y alcanza esa cifra concatenando el plan de las tres parejas para cada dos coberturas y dos parejas adicionales si r es impar. Por separación,

$$
C_r=2\left\lceil 3r/2\right\rceil,\qquad \rho^*=3.
$$

Con r = 1, el redondeo único predice 3 frente a 4 necesarias. Con r = 2, son 6. Ninguna fracción α sirve en ⌈rα⌉ simultáneamente para ambos valores, pues el primero exige α > 3 y el segundo exige α ≤ 3. Con f = 2 hacen falta C₃ = 10 preguntas de cobertura, no 9, y el coste adaptativo correcto es 12, no 11. La identidad Q_f = C_{f+1} + f permanece válida. La ruptura afecta al atajo para calcular Cᵣ. Añadir canales que exijan consultas individuales extiende el contraejemplo a todo m mayor que seis.

El programa comparó redondear una vez con sumar los redondeos al componer aparatos independientes. A partir del catálogo de certificados escogió el par más pequeño en el que las predicciones discrepaban y lo comprobó por búsqueda en anchura. El diario queda en frontera.jsonl. La operación de juntar aparatos y las dos formas de redondear se definieron al diseñar la prueba.

## Qué procede del investigador y qué procede del programa

La prueba para fallos arbitrarios se dedujo antes de programar la síntesis. El agente recuperó las dos expresiones en una gramática finita y halló una regla local equivalente entre 768 programas. Para el segundo resultado las plantillas de conteo, concatenación y composición son humanas. El programa generó los multiconjuntos, los planes y las instancias de refutación. La verificación utiliza dos programas distintos en el mismo entorno. Quedan pendientes revisión externa y búsqueda bibliográfica exhaustiva.

## Contexto bibliográfico

El problema se relaciona con los [juegos de búsqueda con mentiras](https://doi.org/10.1137/040617510), las [cubiertas por cortes](https://arxiv.org/abs/0911.2589), las [cubiertas fraccionarias de hipergrafos](https://doi.org/10.1016/j.tcs.2023.114204) y la [propiedad de redondeo entero en coloración](https://arxiv.org/abs/1406.0757). Según la búsqueda de agentes/antecedentes_teoremas/INFORME.md:

- La cota inferior de Q_f se deduce del Claim 2 de [Pálvölgyi (2011)](https://arxiv.org/abs/1111.3288). La cota superior con lecturas de un solo canal es el teorema 4 de Dhagat, Gács y Winkler (SODA 1992). Para la cancelación con grupos que se solapan no se encontró antecedente, lo que no prueba que sea nueva.
- El redondeo hasta cinco canales se deduce de la proposición 3.2 de [Cimpoeaş y otros (2026)](https://arxiv.org/abs/2612.01065), y los dos triángulos están en su proposición 5.4. La enumeración de esta nota es una comprobación independiente.
