# Interacciones · ¿Cuándo permiten las restricciones ahorrar mediciones?

**Nota de investigación · 23 de diciembre de 2026**

Dos sistemas con el mismo número de estados posibles pueden requerir cantidades distintas de información para identificar su estado sin error. Esta nota caracteriza cuándo las restricciones permiten ahorrar por lo menos una consulta en el peor caso. La conclusión se refiere a mediciones binarias individuales bajo un presupuesto de errores. Su originalidad bibliográfica queda abierta.

## Dos costes distintos para cuatro estados

Hay tres interruptores. Cada vez se consulta uno. Cada interruptor conserva su posición y hasta dos respuestas en total pueden ser falsas. Se pretende averiguar con certeza las tres posiciones. El orden de las consultas puede depender de lo observado.

| Regla conocida de antemano | Estados compatibles | Mínimo de consultas en el peor caso |
|---|---|---:|
| Se permiten todas las combinaciones | Los ocho estados | 11 |
| Como máximo uno está encendido | 000, 001, 010, 100 | 11 |
| El primero y el tercero siempre coinciden | 000, 010, 101, 111 | 8 |

En la segunda fila, si los tres están apagados, hay que descartar por separado cada uno de los tres encendidos posibles. En la tercera, el primero y el tercero son dos maneras de consultar la misma incógnita. Quedan dos incógnitas libres. La diferencia es de 3 consultas sobre 11, un 27,3 % en este ejemplo.

## Proposición y supuestos

Sea S un conjunto conocido y no vacío de configuraciones de m bits, con m ≥ 1. La configuración verdadera está en S y permanece fija. Cada consulta revela un bit y cuesta una unidad. Se permiten repeticiones. Un adversario puede falsear a lo sumo f respuestas en total, con f entero y f ≥ 1. Sea Q(S,f) el mínimo sobre estrategias adaptativas deterministas del máximo número de consultas para identificar la configuración sin error.

Llamaremos vecino de x a cada vector que difiere de x en un único bit. La **estrella completa** de x consta de x y de sus m vecinos. En este dominio finito, su existencia en S equivale a que el número estrella de la clase sea m, según la definición de Hanneke y Yang.

**Resultado.** Sea B = (f + 1)m + f. Entonces

- Q(S,f) ≤ B para todo S.
- Q(S,f) = B si y solo si S contiene una estrella completa.
- Si no la contiene, Q(S,f) ≤ B − 1. El ahorro exacto puede ser mayor.

Por ejemplo, permitir como máximo un bit activo reduce el número de estados de 2ᵐ a m + 1 y conserva el coste máximo B. La estrella tiene por centro al vector de ceros.

## Demostración

**1. Cota superior.** Consultar cada bit hasta acumular f + 1 respuestas iguales sobre él. El valor aceptado es verdadero porque solo se permiten f mentiras en total. Al terminar se han recibido exactamente (f + 1)m respuestas veraces y como máximo f falsas. La estrategia cuesta a lo sumo B.

**2. Si hay una estrella completa.** Sea x su centro. Seguir las respuestas veraces de x. Para cada bit i hay un vecino válido que solo difiere en i. Mientras i se haya consultado a lo sumo f veces, ese vecino puede explicar la misma secuencia de respuestas gastando una mentira en cada consulta de i. Es imposible terminar en esa situación.

Sea t la primera ronda al final de la cual cada bit ha sido consultado al menos f + 1 veces. Entonces t ≥ (f + 1)m. Sea i el último bit en alcanzar ese umbral. Justo antes de t, se le ha preguntado exactamente f veces.

Conservar las respuestas hasta t − 1. Desde t y durante f rondas, responder según el vecino que difiere en i. Para x, esas últimas rondas cuestan como máximo f mentiras. Para el vecino, las primeras t − 1 rondas cuestan exactamente f mentiras y las posteriores ninguna. El historial sigue siendo ambiguo hasta la ronda t + f − 1 incluida. Por tanto se requieren al menos t + f ≥ B consultas en alguna ejecución. Esta parte adapta el argumento de la nota de Interacciones H120 a un subconjunto de estados.

**3. Si no hay estrella completa.** Para m = 1 solo queda un estado y no hace falta consultar. Para m ≥ 2, preguntar inicialmente f veces por cada bit y conservar todas las respuestas.

- **Hay una discrepancia en un bit j.** Al menos una mentira se ha gastado en j. Elegir un bit i distinto de j. Para i bastan f votos iguales, ya que solo quedan como máximo f − 1 mentiras fuera de j. Para todos los demás, incluido j, reunir f + 1 votos iguales. Los votos iniciales cuentan. En total hacen falta como máximo (f + 1)m − 1 respuestas veraces y f falsas.
- **Todos los bloques son unánimes y el vector obtenido y pertenece a S.** El estado verdadero es y o un vecino suyo. Dos bits distintos de y requerirían 2f mentiras, y 2f > f. Falta en S al menos un vecino de y. El bit que distinguiría a ese vecino queda fijado al valor de y sin más preguntas. Sus f votos iniciales eran veraces. Completar los otros bits hasta obtener f + 1 votos iguales por bit. De nuevo el total es como máximo B − 1.
- **Todos los bloques son unánimes e y queda fuera de S.** El estado verdadero es un vecino de y. Se han gastado las f mentiras y todas las nuevas respuestas son fiables. Con m − 1 preguntas adicionales basta para localizar el bit invertido, por descarte si fuese necesario. El coste es como máximo fm + m − 1 ≤ B − 1.

Las tres ramas cubren cualquier historial posible. Queda probada la equivalencia.

## Qué aporta a una máquina que aprende

Para cada historial, una máquina podría distinguir entre restricciones demostradas, regularidades estimadas y casos pendientes de observación. En el modelo de esta nota, solo las restricciones demostradas autorizan eliminar estados al exigir una garantía absoluta. Una regularidad estadística puede servir para decidir qué preguntar primero. Incluso una excepción muy rara puede restaurar una estrella completa.

Una pregunta científica concreta que el sistema podría formular es «¿Puede el tercer interruptor diferir del primero en alguna condición permitida?». Un solo contraejemplo verificado refuta la igualdad. Una serie finita de coincidencias por sí sola no establece una ley universal. La validación puede proceder de una especificación comprobada, de una demostración o del examen exhaustivo de un dominio finito.

Para probar transferencia entre disciplinas habría que comparar un agente que aprende y reutiliza estas restricciones con otro que aprende desde cero y con métodos de aprendizaje activo. Habría que contabilizar el coste de descubrir, validar y mantener la regla, además de las mediciones ahorradas. Este trabajo no ejecuta esa prueba de transferencia.

## Comprobación independiente por búsqueda exhaustiva

La búsqueda calcula el coste óptimo sin usar la fórmula para decidir cuándo detenerse. Conserva cada estado aún compatible y el número de mentiras que le quedarían. Una consulta sirve con presupuesto d si ambas respuestas posibles permiten resolver el problema con d − 1 preguntas. Una rama sin candidatos es inalcanzable. La fórmula interviene únicamente después de obtener el óptimo.

Se comprobaron los 273 conjuntos no vacíos para m de 1 a 3, con f igual a 1, 2 y 3. Las 819 comparaciones coincidieron con la proposición. Para m = 3, f = 2 y cuatro estados permitidos hay 70 conjuntos. En 62 el óptimo fue 8 y en los 8 restantes fue 11. Son casos matemáticos exhaustivos de pequeño tamaño. El resultado general se apoya en la prueba anterior.

### Código reproducible

Python 3.12, sin dependencias externas. El programa utiliza enteros para representar vectores binarios.

```python
from functools import lru_cache
from itertools import combinations
from collections import Counter

def prueba(m, f):
    @lru_cache(None)
    def gana(estado, d):
        if len(estado) <= 1:
            return True
        if d == 0:
            return False
        for i in range(m):
            for b in (0, 1):
                hijo = tuple((x, r - e) for x, r in estado
                             if (e := int(((x >> i) & 1) != b)) <= r)
                if not gana(hijo, d - 1):
                    break
            else:
                return True
        return False

    def coste(S):
        raiz = tuple((x, f) for x in S)
        d = 0
        while not gana(raiz, d):
            d += 1
        return d

    resumen = Counter()
    n = 0
    for tam in range(1, 2**m + 1):
        for S in combinations(range(2**m), tam):
            q = coste(S)
            estrella = any(all((x ^ (1 << i)) in S for i in range(m)) for x in S)
            B = (f + 1) * m + f
            assert q <= B and ((q == B) == estrella), (m, f, S, q)
            n += 1
            if (m, f, tam) == (3, 2, 4):
                resumen[q] += 1
    if resumen:
        print("Cuatro configuraciones:", sorted(resumen.items()))
        print("Como máximo uno y primero igual al tercero:",
              coste((0, 1, 2, 4)), coste((0, 2, 5, 7)))
    gana.cache_clear()
    return n

print("Casos comprobados:", sum(prueba(m, f)
      for m in (1, 2, 3) for f in (1, 2, 3)))
```

## Alcance y antecedentes

La proposición no cubre mediciones de grupos, estados que cambian durante las consultas, costes diferentes por bit ni riesgo medio. También presupone que S es correcto. No establece una teoría de la física ni demuestra inteligencia general.

- Nota interna *Interacciones H120 · Recuperación adaptativa ante dos rondas defectuosas*, de 23 de diciembre de 2026. Allí se permiten consultas por grupos y todas las configuraciones son posibles. Aquí se restringe la consulta a una coordenada y se permite cualquier subconjunto conocido de configuraciones.
- S. Hanneke, [The Star Number and Eluder Dimension: Elementary Observations About the Dimensions of Disagreement](https://proceedings.mlr.press/v247/hanneke24a/hanneke24a.pdf), definición 2. El número estrella tiene antecedentes en aprendizaje activo. No se reivindica la invención de esta estructura.
- M. L. Littman, R. S. Sutton y S. Singh, [Predictive Representations of State](https://papers.neurips.cc/paper_files/paper/2001/file/1e4d36177d71bbb3558e43af9577d70e-Paper.pdf). Predicciones condicionadas a acciones como representación del estado.
- S. Javdani y colaboradores, [Near Optimal Bayesian Active Learning for Decision Making](https://proceedings.mlr.press/v33/javdani14.html). Selección de pruebas para llegar a una decisión común a las hipótesis restantes.
- M. Gell-Mann y J. B. Hartle, [Quantum Mechanics in the Light of Quantum Cosmology](https://arxiv.org/pdf/1803.04605), ecuación 19 y sección XII. Contexto conceptual de la pregunta sobre futuros condicionados. La demostración combinatoria no depende de la cosmología.
