# Álgebra de optimizaciones: cuándo se suman, se multiplican o se anulan (23-12-2026)

## Respuesta
- **Lo decide el solape**, es decir, si dos ahorros quitan el mismo trabajo. Sin solape se suman; si coinciden por puro azar, se multiplican; si uno ya quita lo que quita el otro, el segundo vale cero.
- **Conociendo solo los ahorros por separado, únicamente se puede garantizar el mayor de ellos.** Tres ahorros del 30 % pueden dar entre el 30 % y el 90 %. Prometer «multiplicados, 66 %» exige medir.
- **Se puede medir barato:** un solo registro de los mismos casos, anotando qué quitaría cada ahorro, da las 2^m combinaciones a la vez con margen de error demostrado. Sirve si cada ahorro actúa igual con o sin los demás.
- **El orden suele importar poco cuando solo cambia el coste de decidir:** nunca más que la suma de esos costes. Con dos ahorros hay regla exacta; con tres o más, los solapes pueden cambiar el mejor orden. Si comprimir pierde información, el orden cambia también la calidad.
- **Con gasto fijo, quitar una parte s del trabajo ahorra entre (1−φ)·s y s de la energía**, donde φ es la parte fija (hipótesis en T6). Para ahorrar el 50 % de la energía hay que quitar al menos el 50 % del trabajo, y muchas veces más.
- **En dígitos reales**, tres ahorros del 27 %, 34 % y 56 % de las lecturas no dan 100 % (suma) ni 79 % (producto): dan **56 %**. Dos no aportaban nada.

**Dónde no se llega.** Nada de esto demuestra el 50 % en el 60-70 % de los sistemas. Tampoco garantiza la calidad: eso se mide con la cadena entera (["../../investigacion/union_riesgo/INFORME.md"](../../investigacion/union_riesgo/INFORME.md)). Las piezas matemáticas son conocidas o elementales y **no reclamo novedad**; lo útil es reunirlas en una herramienta.

## Regla práctica
| Situación | Resultado conjunto | Qué hacer |
|---|---|---|
| Quitan trabajo distinto | Suma | Poner los dos |
| Quitan trabajo sin relación entre sí | Producto de lo que queda | Poner los dos |
| Uno contiene al otro | El mayor | Quitar el que sobra |
| Hay un gasto que solo cae si desaparece *todo* el trabajo | Dos ceros pueden dar un ahorro grande | Probarlos juntos |
| Tareas en paralelo, manda la más lenta | Igual: puede no verse nada hasta mejorar todas las que empatan | Atacar los cuellos de botella a la vez |
| Cada uno se apoya en lo que el otro borra | Puede fallar siempre | Certificar cada paso con lo que **queda**, no con el original |

## 1. Modelo e hipótesis
Hay átomos de trabajo (lecturas, bloques, tokens) con coste; el total de la referencia es 1. El ahorro i deja una parte r_i(ω) ∈ [0,1] de cada átomo y quita a_i = 1−r_i. Media ponderada por coste: E. Ahorro aislado: s_i = E[a_i].

**(H) Actuación por átomo:** r_i no cambia al activar otros. Entonces s(S) = 1 − E[∏_{i∈S} r_i]. Todo se mide en la unidad de los átomos. Para pasar a energía hace falta T6; para dinero o tiempo, otra justificación.

## 2. Resultados
### T1. Ley exacta para dos [DEMOSTRADO; elemental]
s(1,2) = s₁ + s₂ − E[a₁a₂] = 1 − (1−s₁)(1−s₂) − Cov(a₁,a₂).

*Demostración.* Se desarrolla r₁r₂ = 1 − a₁ − a₂ + a₁a₂, se toma la media y se usa E[a₁a₂] = s₁s₂ + Cov. ∎

Por tanto, **se suman** si y solo si a₁a₂ = 0 en todo átomo con coste; **se multiplican** si y solo si Cov = 0; **el 2 se anula** si y solo si a₂ = 0 donde el 1 deja algo. Bajo (H) nunca superan la suma.

### T2. Lo que garantizan los ahorros aislados [DEMOSTRADO; cotas de Fréchet, CONOCIDO]
máx s_i ≤ s(S) ≤ mín(1, Σ s_i), y **ambos extremos se alcanzan**.

*Demostración.* ∏r_i ≤ r_j para cada j da la izquierda. ∏(1−a_i) ≥ 1−Σa_i, por inducción, da la derecha. Conjuntos encajados alcanzan el mínimo. Arcos consecutivos de longitudes s_i en una circunferencia de longitud 1 alcanzan el máximo. ∎

*Consecuencia (minimalidad de la información):* con los aislados y (H), ningún certificado puede prometer más que el mayor. Ahorros menores del 50 % por separado nunca **certifican** el 50 % sin medir el solape.

### T3. Acotar combinaciones no probadas [DEMOSTRADO; submodularidad, CONOCIDO]
Sea N el conjunto de todos y Δ_i = s(N) − s(N∖{i}) lo que se pierde al quitar i. Con 2m+1 medidas, para toda combinación S:

máx( Σ_{i∈S} Δ_i , s(N) − Σ_{i∉S} s_i ) ≤ s(S) ≤ s(N) − Σ_{i∉S} Δ_i.

*Demostración.* Lo que añade j a S es E[a_j ∏_{i∈S} r_i], que baja al crecer S. Está, pues, entre Δ_j y s_j. Se suma al construir S desde el vacío, o N desde S, de uno en uno. ∎

### T4. Un registro basta; sin él hacen falta 2^m − 1 medidas
**(a) Suficiencia [DEMOSTRADO].** Si se anotan los r_i en cada átomo, se calcula s(S) para todo S. Si se sortean n casos independientes con el mismo coste de referencia, todas las combinaciones quedan a la vez dentro de ±ε con confianza 1−δ cuando

n ≥ ln(2(2^m−1)/δ) / (2ε²).

*Demostración.* El ahorro por caso está en [0,1]: Hoeffding para cada S y suma de riesgos sobre 2^m−1 combinaciones. ∎ Con m=10, ε=0,05 y δ=0,05 son 2.124 casos. Con costes desiguales hay que sortear en proporción al coste. Es una condición **suficiente**; no afirmo que ese n sea mínimo.

**(b) Minimalidad [DEMOSTRADO].** Si solo se puede preguntar «¿cuánto ahorra S?», conocer *exactamente* todas las combinaciones exige las 2^m−1 preguntas, incluso eligiéndolas sobre la marcha.

*Demostración.* Supóngase coste divisible. Para ahorros que quitan o dejan entero cada átomo, sea w_T el coste quitado exactamente por los de T. Entonces s(S) = Σ_{T∩S≠∅} w_T, y por inclusión-exclusión se recuperan todos los w_T a partir de los s(S): la relación es lineal e invertible. Tómense todos los w_T > 0 con suma < 1 y respóndase según ellos. Si falta preguntar U, se cambia s(U) en una cantidad muy pequeña y se conservan los demás valores. Los nuevos w_T siguen siendo positivos, así que ese mundo es posible y da las mismas respuestas. ∎

### T5. Orden cuando decidir cuesta
Decidir con i cuesta d_i por unidad que **aún queda**. Bajo (H) lo que queda al final no depende del orden; solo cambia el coste de decidir.

- **(a) Dos ahorros [DEMOSTRADO]:** primero el de menor d_i/s_i, **sea cual sea su solape**. *Demostración:* d₁+d₂(1−s₁) ≤ d₂+d₁(1−s₂) equivale a d₁s₂ ≤ d₂s₁. ∎
- **(b) Independientes [CONOCIDO]:** la misma regla vale para m, por intercambio de vecinos. Es la ordenación por rango de las bases de datos.
- **(c) Con solape y m ≥ 3 los aislados no bastan [DEMOSTRADO, contraejemplo]:** 20 átomos iguales, d=1. A quita 1-10, B quita 1-9 y C quita 11-18. El orden por aislados A, B, C cuesta 2,0; A, C, B cuesta 1,6. En general es NP-difícil; el método voraz (el mejor cociente *sobre lo que queda*) no pasa de 4 veces el óptimo [CONOCIDO, 1].
- **(d) Cuánto puede valer ordenar [DEMOSTRADO]:** como mucho Σd_i − mín d_i. *Demostración:* todo orden cuesta como mucho Σd_i y al menos el primer d. ∎ Si decidir cuesta en total el 2 %, ordenar vale menos del 2 %.
- **(e) No descartar por separado [DEMOSTRADO]:** un ahorro malo solo puede ser bueno después de otro. Con s₁=0,5, s₂=0,3, sin solape y d₂=0,4, el segundo solo pierde 0,1; detrás del primero cuesta 0,2, quita 0,3 y gana 0,1. Al final de la cadena compensa si E[a_j ∏r] > d_j E[∏r].

### T6. Del trabajo a la energía: el aparato encendido [DEMOSTRADO bajo sus hipótesis]
El trabajo se reparte en bloques que se apagan solo si se quedan sin nada. En cada bloque, una fracción φ de su gasto es fija y el resto es proporcional al trabajo. No se mueve trabajo entre bloques, y apagar y despertar no cuesta. Entonces

**(1−φ)·s ≤ ahorro de energía ≤ s.**

*Demostración.* La parte variable ahorra (1−φ)s y la fija no ahorra menos de 0. Un bloque apagado perdió todo su trabajo, así que el peso de los bloques apagados no supera s; la fija ahorra como mucho φs. ∎

- 50 % de energía: **necesario** s ≥ 0,5; **suficiente** s ≥ 0,5/(1−φ), solo posible si φ ≤ 0,5.
- *Ejemplo ilustrativo:* con φ=0,4, quitar la mitad del trabajo asegura un 30 %; para asegurar el 50 % hay que quitar el 83 %.
- **El gasto fijo rompe T1-T3 [DEMOSTRADO]:** si m ahorros quitan cada uno un trozo distinto de un bloque, su parte fija no baja con ninguna combinación incompleta y desaparece con todos. Probarlos de uno en uno no la descubre.
- Agrupar trabajo en menos máquinas queda fuera: puede ahorrar energía sin quitar cálculos. Despertar puede empeorar la cota inferior. En un motor, el trabajo mecánico útil no es un átomo que se pueda omitir.

### T7. Cuándo se combinan ahorros exactos sin romper la respuesta [DEMOSTRADO; elemental]
Para una entrada fija, un conjunto de lecturas **basta** si obliga a la respuesta. Son equivalentes:
1. omisiones que son seguras por separado lo son siempre juntas;
2. hay **un único** conjunto mínimo que basta.

*Demostración.* (2⇒1) Si M es el único mínimo, todo conjunto que basta contiene uno mínimo, luego contiene M. Cada omisión segura respeta M y su unión también; lo que queda contiene M y basta. (1⇒2) Si hay dos mínimos distintos M y M′, omitir todo salvo M es seguro, y salvo M′ también. Juntas dejan M∩M′, estrictamente menor que M, que no basta. ∎

*Ejemplo:* dos sensores que son copia. «No leo A, tengo B» y «no leo B, tengo A» son correctas por separado; juntas no leen nada.

- **Arreglo:** el paso j debe certificar que basta un subconjunto de lo que dejó el paso anterior. Así el final basta siempre.
- **Techo común (minimalidad):** si μ es el coste del conjunto más barato que basta, ninguna cadena exacta ahorra más de 1−μ. Tras un primer ahorro s₁ quedan como mucho 1−s₁−μ. Es un techo para quien ya conoce la entrada; quien la descubre leyendo puede pagar más. Calcular μ suele ser difícil.

### T8. Orden cuando comprimir pierde información [DEMOSTRADO para la cota; regla CONOCIDA en planificación de tareas]
Si el paso i añade un error de hasta e_i y amplifica el que recibe por L_i, la cota final es la composición de x ↦ L_i x + e_i. El orden que la minimiza pone primero los de L>1, por e/(L−1) creciente, luego los de L=1 y al final los de L<1, por e/(1−L) decreciente.

*Demostración.* Poner i antes que j es mejor si y solo si e_i(L_j−1) ≤ e_j(L_i−1). Esa comparación da el orden indicado, y cada intercambio de vecinos mal puestos no empeora, porque los pasos siguientes son crecientes. ∎ (L_i ≥ 0, e_i > 0.)

Ordena una **cota de peor caso**, no el error real de un modelo. Si todos amplifican igual y L>1, va primero el de menor error. Es compatible con la hipótesis publicada de aplicar antes lo suave [2], y no la prueba.

## 3. Pruebas [MEDIDO]
Criterio previo: ["CRITERIO.md"](CRITERIO.md). Programa: ["prueba.py"](prueba.py). Datos: ["resultados.json"](resultados.json). El primer intento se paró por un error al guardar, antes de mostrar resultados; corregí solo eso.

**Casos pequeños:** cero violaciones de T2, T3, T5a, T6 y T8 en 2.000 sistemas al azar. T7 coincide en los 2.048 pares función-entrada de tres bits; hay certificado mínimo único en 1.424 (69,5 %).

**Dígitos, 900 imágenes de examen, clasificador lineal (acierto 92,3 %).** Ahorro en lecturas de píxel, sin contar cálculos ni energía:

| Ahorros | Real | Registro | Suma | Producto | Misma respuesta |
|---|---:|---:|---:|---:|---:|
| V: píxeles casi constantes | 26,6 % | 26,6 % | – | – | 100 % |
| Z: coeficiente cero | 34,4 % | 34,4 % | – | – | 100 % |
| P: parada exacta | 56,0 % | 56,0 % | – | – | 100 % |
| F: saltar filas impares | 50,0 % | 50,0 % | – | – | **65,1 %** |
| Z+F | 67,2 % | 67,2 % | 84,4 % | 67,2 % | 65,1 % |
| V+Z+P | **56,0 %** | 56,0 % | 100 % | 78,8 % | 100 % |
| P+F | 76,3 % | 76,9 % | 100 % | 78,0 % | 65,1 % |
| Los cuatro | 76,3 % | 76,9 % | 100 % | 89,4 % | 65,1 % |

- **Éxito según el criterio:** los 200 sorteos de 323 imágenes quedaron dentro de 0,10 en las 16 combinaciones; peor error, 0,016. Error máximo frente a lo real: registro 0,006, producto 0,228, suma 0,440.
- **Intento de romperlo:** P recalculada tras quitar filas se aparta del registro 0,006 (límite previo: 0,02). (H) aguanta aquí, pero **no es exacta**, y la copia de T7 muestra que puede fallar del todo.
- **Donde se pierde:** el 76 % con F no es un ahorro válido, porque cambia una de cada tres respuestas.
- **Rival justo:** frente a Z, que es gratis en uso, P reduce las lecturas un **33 %** (DEDUCIDO: 1−0,4397/0,6562), no un 56 %. No descuenta las operaciones que P añade para saber si puede parar; puede salir perdiendo en energía.
- **Coste de averiguarlo:** 64 lecturas por imagen con el registro y 465 al ejecutar las 16 combinaciones. Pero quien guarde los datos y repita sin conexión también lee 64: frente a ese rival **no hay ahorro de lecturas**, solo de ejecuciones, que no cronometré.

Es un solo conjunto de datos, pequeño y con una sola partición.

## 4. Antecedentes
- [1] [«The Pipelined Set Cover Problem»](https://scholars.duke.edu/publication/758508): filtros con solape, dificultad y factor 4. Resumen leído.
- [2] [«Prune-then-Quantize or Quantize-then-Prune?»](https://arxiv.org/abs/2603.18426): orden de compresión, de suave a fuerte. Resumen leído. También hay estudios experimentales del orden en [redes de imagen](https://arxiv.org/html/2403.17447v2) y [modelos de lenguaje](https://arxiv.org/html/2511.19495v1) (solo vistos en el buscador).
- [«Interaction cost and shotgun profiling»](https://api.crossref.org/works/10.1145%2F1022969.1022971): **antecedente directo** de medir si dos mejoras interactúan con signo positivo, cero o negativo. Resumen leído.
- [Predicate Migration](https://cs.utexas.edu/~dsb/cs386d/Readings/QueryProcessing/PredicateMigration.pdf): orden por rango. Solo visto en el buscador.
- [Aprender funciones de cobertura](https://arxiv.org/pdf/1304.2079): la familia de T3-T4. Solo visto en el buscador; no comprobé si contiene T4b.
- [Tareas que se alargan al esperar](https://ideas.repec.org/a/inm/oropre/v38y1990i3p495-498.html): el problema de T8. Solo visto en el buscador; que la regla sea la misma lo digo de memoria.

## 5. Qué llevar al producto
Un **registro de solapes**: el cliente pasa una muestra por su sistema y recibe el ahorro de cada combinación con margen, los ahorros que sobran, el orden y un aviso si la ejecución conjunta se aparta de lo previsto. Pasos:
1. Anotar por átomo qué quita cada ahorro y cuánto cuesta decidirlo.
2. Calcular todas las combinaciones (T4) y restar los costes de decidir.
3. Elegir una y **ejecutarla de verdad** en casos nuevos. Eso comprueba (H), la calidad y la energía.

Vale para lecturas, tokens o cálculos. Que alguien pague por ello es CONJETURA.

## 6. Abierto
- Una cota útil cuando (H) falla poco, sin ejecutar todas las combinaciones.
- El menor número de casos para elegir la mejor combinación, en vez de estimarlas todas.
- Probarlo en una cadena real de IA (menos contexto, caché, cuantización), con energía medida.
- Calcular μ en problemas grandes: sin él hay suficiencia, no minimalidad.
