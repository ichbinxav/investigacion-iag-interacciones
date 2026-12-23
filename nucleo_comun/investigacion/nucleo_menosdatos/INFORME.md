# Menos casos con la misma garantía (23-12-2026)

## Respuesta

Sí. **Las reglas sencillas no necesitan apartar casos.** Basta con fijar las familias antes de ver datos y recorrer cada una de la más segura a la más barata, parando en el primer suspenso. Así se prueban con todos los casos, y los umbrales sí pueden salir de esos mismos datos. Solo la tabla aprendida necesita separar aprendizaje y prueba.

**Procedimiento P\*** (delta = 0,05 en total):

| Parte | Casos con que se prueba | Margen |
|---|---|---|
| Tabla aprendida (con el 55 %) | el 45 % restante | 1/2 |
| Familia propuesta por quien escribe el adaptador, antes de ver datos | todos | 1/4 |
| Las demás familias de un rasgo, a partes iguales | todos | 1/4 |

Se usa la más barata de las aceptadas; si no hay ninguna, la referencia. El 1/2-1/4-1/4 es una elección razonable, no un óptimo.

**Casos mínimos para aceptar algo, sin ningún fallo observado** [DEMOSTRADO, cuenta exacta]:

| Riesgo | Núcleo actual | P\*, familia propuesta | Una sola familia con todo delta | Mínimo posible, una familia |
|---|---|---|---|---|
| 2 % | 452 | 217 | 149 | 149 |
| 1 % | 907 | 437 | 299 | 299 |

**Lo que no arregla:**
- Con muchos casos la ventaja se reduce. En las particiones ya medidas de desarrollo, P\* mejora al núcleo en 1 de 5 y empata en 4.
- El ahorro grande depende de que la familia propuesta sea buena. Las aquí usadas se conocían por haber mirado antes estos datos.
- Sin propuesta, probar todas las familias no siempre gana: en documentos con 450 casos gasta más que el reparto actual.

## 1. Planteamiento

Casos Z₁…Zₙ independientes y de la misma distribución. Una **familia** es (rasgo, signo, acción): se repite la acción y se para en el primer paso permitido en que signo·rasgo ≥ u; si no ocurre, se llega a la referencia, con fallo 0. Cada caso tiene un número finito de pasos y rasgos finitos. Fᵢ(u) ∈ {0,1} es el fallo del caso i con umbral u, y R(u) = E[F(u)]. Una política es **mala** si R > r, con 0 < r < 1.

k(n,d) es el mayor k con P(Bin(n,r) ≤ k) ≤ d, o −1 si no hay ninguno. Aceptar con «fallos ≤ k(n,d)» equivale a exigir que la cota de Clopper-Pearson no pase de r [CONOCIDO].

## 2. Teorema 1: umbrales sacados de los datos, sin apartar casos [DEMOSTRADO]

**Enunciado.** Familia fijada sin datos. Sea N(u) = ΣFᵢ(u). Se acepta u solo si N(u') ≤ k(n,d) para **todo** u' ≥ u. Entonces P(aceptar algún u con R(u) > r) ≤ d. No hace falta que el fallo sea monótono ni una rejilla.

**Demostración.**
1. *F es continua por la izquierda.* Fijado un caso, al acercarse u a u₀ desde abajo, el conjunto finito de pasos con valor ≥ u acaba siendo el de valor ≥ u₀. La parada, y por tanto F, coinciden.
2. *R también lo es*, por convergencia dominada (0 ≤ F ≤ 1).
3. Si no hay umbrales malos, no hay nada que probar. Si los hay, sea u\* = sup{u : R(u) > r}. Es finito: cuando u → ∞, la probabilidad de parar antes del final tiende a 0 y R(u) → 0 < r.
4. *R(u\*) ≥ r.* Si u\* es malo, es inmediato. Si no, hay umbrales malos u_m ↑ u\* y, por (2), R(u\*) = lim R(u_m) ≥ r.
5. u\* depende de la distribución, **no de la muestra**. Por eso N(u\*) es Bin(n, R(u\*)).
6. Todo umbral malo cumple u ≤ u\*. Aceptarlo exige N(u\*) ≤ k(n,d).
7. La binomial crece estocásticamente con su probabilidad: P(N(u\*) ≤ k(n,d)) ≤ P(Bin(n,r) ≤ k(n,d)) ≤ d. ∎

N(u) solo cambia en un número finito de valores, así que recorrerlos todos basta. **No se puede saltar ninguno.** Es la condición que permite usar umbrales de los propios datos.

*Fuentes.* Es la prueba en orden fijo de [Learn then Test](https://arxiv.org/pdf/2110.01052) (consultado por búsqueda de palabras en el texto; contempla riesgos no monótonos) llevada a un umbral continuo. No la presento como nueva: no he buscado a fondo esta versión.

## 3. Teorema 2: garantía de P\* [DEMOSTRADO]

**Enunciado.** Sean M familias fijadas sin datos, con márgenes d₁…d_M fijados sin datos y probadas con los n casos. Sea A una parte elegida sin mirar los casos y S el resto. Una sucesión de políticas construida solo con A se prueba en S, en su orden y parando en el primer suspenso, con margen d_T. Si d_T + Σdⱼ ≤ delta, la política final, elegida **como se quiera** entre las aceptadas, es mala con probabilidad ≤ delta.

**Demostración.** Por el teorema 1, la familia j acepta alguna mala con probabilidad ≤ dⱼ. Condicionado a A, S sigue siendo una muestra independiente y la primera política mala de la sucesión está fijada; aceptar cualquier mala exige aceptar esa, con probabilidad ≤ d_T. Al promediar sobre A se conserva. Se suman las probabilidades; la suma vale aunque las pruebas compartan casos. Fuera de ese suceso todas las aceptadas cumplen, y también la elegida. ∎

**Consecuencia.** Con la misma A, S y tabla, y d_T ≥ delta/3, P\* acepta todas las políticas de tabla que acepta el núcleo. Con las reglas sencillas no hay dominio caso a caso: los fallos de A ahora también cuentan.

**Límites:**
- Los márgenes de las familias probadas con todos los casos no pueden elegirse mirando A. Los que se repartan entre sucesiones aprendidas y probadas solo en S sí pueden depender de A.
- Si se elige la mejor de M familias con los mismos datos y se prueba con todo delta, la garantía se pierde. Con M fallos independientes y riesgo justo por encima de r, el error se acerca a 1 − (1−d')^M, con d' el nivel real de cada prueba.
- Los rasgos, signos y acciones deben estar fijados antes de mirar los casos.

## 4. Teorema 3: no se puede bajar más [DEMOSTRADO]

**Enunciado.** Hay M políticas no triviales. Un procedimiento cualquiera, incluso con sorteo o separando casos, elige una o la referencia, y para toda distribución elige una mala con probabilidad ≤ delta. Si, siempre que una política tiene riesgo 0 y las otras M−1 fallan de forma independiente con probabilidad q, para todo q > r cercano a r, la encuentra con probabilidad ≥ 1−β, entonces

n ≥ ln(M(1−β)/delta) / (−ln(1−r)).

**Demostración.** Sea P₀ la distribución con los M fallos independientes de probabilidad q, y Pⱼ la misma con la política j sin fallos. Condicionada a que j no falle en los n casos, P₀ coincide con Pⱼ. Así, P₀(elegir j) ≥ (1−q)ⁿ·Pⱼ(elegir j) ≥ (1−q)ⁿ(1−β). Bajo P₀ todas son malas y los sucesos «elegir j» son disjuntos: delta ≥ M(1−q)ⁿ(1−β). Se hace q → r. ∎

**Lectura.** Probar las M con todos los casos y delta/M necesita el menor entero ≥ ln(M/delta)/(−ln(1−r)). Alcanza el límite salvo β y redondeo. En ese peor caso, separar casos para elegir familia no puede mejorarlo. El teorema no cubre riesgos positivos ni familias con estructura conocida; ahí se podría ganar.

## 5. Cómo repartir el margen [DEMOSTRADO]

**Enunciado.** Si πⱼ > 0 es la probabilidad, fijada antes de los datos, de que la familia j sea la buena, y se busca aceptar sin fallos, el reparto que minimiza el promedio de casos es dⱼ = delta·πⱼ. El promedio, sin redondeo, vale

[ln(1/delta) + H(π)] / (−ln(1−r)), con H(π) = −Σπⱼ ln πⱼ.

**Demostración.** La familia j necesita ln(1/dⱼ)/(−ln(1−r)). Con dⱼ = delta·wⱼ y Σwⱼ = 1, Σπⱼ ln(1/wⱼ) = H(π) + Σπⱼ ln(πⱼ/wⱼ) ≥ H(π), con igualdad solo si w = π (desigualdad de Gibbs). ∎

No saber qué familia usar cuesta su entropía, y se paga una vez. Apartar el 55 % multiplica todo por 2,2. Es una cuenta estándar de pesos; hay literatura de [pesos óptimos](https://arxiv.org/pdf/math.ST/0604172) (vista solo en el buscador).

## 6. Casos necesarios cuando hay fallos [cálculo exacto]

Primer tamaño encontrado con probabilidad ≥ 0,8 de aceptar una regla de riesgo real R. La búsqueda mira, para cada número de fallos, el primer n que lo permite. Al núcleo se le regala acertar siempre con la familia.

| r | R | Núcleo | Una familia | 14 familias | 32 | 52 |
|---|---|---|---|---|---|---|
| 1 % | 0 | 907 | 299 | 561 | 643 | 692 |
| 1 % | 0,25 % | 2.405 | 773 | 1.460 | 1.736 | 1.806 |
| 1 % | 0,5 % | 5.969 | 1.941 | 3.918 | 4.486 | 4.851 |
| 2 % | 0 | 452 | 149 | 279 | 320 | 344 |
| 2 % | 0,5 % | 1.200 | 386 | 728 | 865 | 900 |
| 2 % | 1 % | 2.980 | 969 | 1.891 | 2.238 | 2.421 |

Una familia pide unas tres veces menos casos. Probar las 52 a la vez pide entre un 19 % y un 25 % menos.

## 7. Medidas, solo en la mitad de desarrollo [MEDIDO]

El examen no se ha tocado. **No son una confirmación:** los rasgos y las familias propuestas se diseñaron viendo estos casos. Propuestas: ventaja de votos, enlace con umbral y tamaño de contexto.

**Coste medio respecto a la referencia, sin tabla aprendida, 20 repartos** (1,000 = no ahorra nada). «Como el núcleo» separa 55/45, elige dos familias y usa delta/3; no es el núcleo completo.

| Aplicación | Casos | Como el núcleo | Todas, delta/M | 1/2 propuesta + 1/2 resto | P\* sin tabla | Solo la propuesta |
|---|---|---|---|---|---|---|
| Votos | 300 | 1,000 | 1,000 | 1,000 | 1,000 | 0,103 |
| | 500 | 1,000 | 1,000 | 0,121 | 0,121 | 0,080 |
| | 900 | 1,000 | 0,116 | 0,073 | 0,087 | 0,073 |
| | 1.800 | 0,095 | 0,077 | 0,068 | 0,071 | 0,063 |
| | 3.600 | 0,069 | 0,066 | 0,065 | 0,066 | 0,065 |
| Documentos | 160 | 1,000 | 1,000 | 1,000 | 1,000 | 0,881 |
| | 300 | 1,000 | 1,000 | 0,830 | 0,895 | 0,830 |
| | 450 | 0,831 | **0,907** | 0,757 | 0,811 | 0,757 |
| | 700 | 0,803 | 0,811 | 0,727 | 0,753 | 0,709 |
| | 1.100 | 0,775 | 0,751 | 0,695 | 0,710 | 0,674 |
| Selector | 160 | 1,000 | 1,000 | 1,000 | 1,000 | 0,798 |
| | 300 | 1,000 | 1,000 | 0,738 | 0,888 | 0,738 |
| | 450 | 0,732 | 0,723 | 0,475 | 0,641 | 0,478 |
| | 700 | 0,652 | 0,586 | 0,416 | 0,497 | 0,405 |
| | 1.100 | 0,571 | 0,434 | 0,410 | 0,420 | 0,391 |

P\* sin tabla con 700 casos ya gasta menos que el reparto actual con 1.100, en documentos (0,753 frente a 0,775) y en selector (0,497 frente a 0,571).

**Riesgo.** Tomando la mitad de desarrollo como población, ninguna de las cuatro columnas nuevas eligió una regla por encima de r. «Como el núcleo» lo hizo en 1 de sus 300 elecciones, dentro de lo permitido.

**P\* completo, con tabla, frente al núcleo completo:**

| Aplicación | Semilla | Núcleo | P\* | Razón |
|---|---|---|---|---|
| Documentos | 0 | 996,00 (0,21 % de fallos) | 807,00 (1,06 %) | 0,810 [0,786; 0,834] |
| Documentos | 1 | 731,78 (1,91 %) | 731,78 (1,91 %) | 1,000 |
| Selector | 0 | 511,90 | 511,90 | 1,000 |
| Selector | 1 | 478,27 | 478,27 | 1,000 |
| Votos | 0 | 2,72 | 2,72 | empate (núcleo leído de su registro) |
| Votos | 1 | 3,37 | sin medir | parado por falta de turno |

En documentos, semilla 0, *enlace con umbral* ajustado con todo delta cuesta 763,34 (dato del auditor): P\* aún queda un 5,7 % por encima. Reduce la desventaja, no la elimina.

## 8. Comprobaciones

- **Teorema 1, exacto.** 2.587 modelos pequeños al azar con fallo no monótono y las 220 composiciones posibles de 9 casos. Error máximo: 0,195 con tope 0,2; ninguno lo supera.
- **Contraejemplo.** Aceptar cualquier umbral que pase, sin exigir los anteriores, llega a 0,343 y supera 0,2 en 32 modelos. La condición de no saltarse umbrales es necesaria.
- **Programa.** 4.000 casos al azar con empates: 0 discrepancias con la definición directa. Al hacer esta prueba corregí un fallo de `metodo.py` cuando no hay ningún suceso. Las curvas y `completo.py` son posteriores al arreglo. La enumeración exacta es anterior y no la repetí; no le afecta, porque ahí siempre hay sucesos.
- `k_max` trabaja con logaritmos para evitar el desbordamiento descrito para `cota`; no la he contrastado con muestras muy grandes.

## 9. Qué queda abierto

1. Confirmar P\* con datos nuevos y con la familia propuesta escrita antes de verlos.
2. Elegir el reparto entre tabla y reglas. Si la tabla no aporta, su mitad del margen se desperdicia.
3. Aprender la tabla sin apartar casos. No tengo procedimiento ni prueba de imposibilidad.
4. Ir mirando a medida que llegan casos y parar antes. P\* vale para un n fijado; repetirlo al crecer n exige repartir delta entre las miradas u otra prueba secuencial.
5. Bajar el precio ln M cuando muchas familias se parecen. El límite del teorema 3 usa familias independientes.
6. Extender el límite inferior a riesgos positivos.

## 10. Archivos y ejecución

- `metodo.py`: el procedimiento, sin depender de ninguna aplicación.
- `comprueba.py`, `comprueba.json`, `comprueba2.py`, `comprueba2.txt`: comprobaciones.
- `mide_desarrollo.py`, `curva_*.json`: curvas. `completo.py`, `completo.jsonl`: comparación con la tabla.
- `corre.sh`: lanza con turno. `registro.txt`: salida.

**Límite de cálculo superado:** tres ejecuciones de `completo.py` pasaron del minuto pedido (93, 133 y 83 segundos de reloj). La de votos, semilla 1, se quedó esperando turno y paré ese proceso, que era mío.
