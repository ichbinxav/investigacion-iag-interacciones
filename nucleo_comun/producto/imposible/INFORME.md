# Dónde hay que leerlo todo, o casi (23-12-2026)

## Respuesta
**Hay familias enteras de problemas en las que ningún método, presente o futuro, ahorra lecturas de verdad.** Con riesgo del 1 % por respuesta:

| Lo que se pide | Máximo ahorro en lecturas | Por qué |
|---|---:|---|
| Total exacto, paridad o suma de control de datos impredecibles | 1-2 % | El último dato cambia la respuesta (Teorema 1) |
| «No hay ninguna anomalía», si una puede estar en un solo dato cualquiera | 1 % | Detectar el 99 % exige leer el 99 % (Teorema 2) |
| Cuál es exactamente el mayor, sin saber nada de los valores | 1-2 % | El mayor puede ser el que falta (Teorema 3) |
| Guardar bits impredecibles para contestar luego cualquier pregunta sobre uno de ellos | 8,1 % en bits | Teorema 4 (conocido) |

- **Ese 1 % no es ahorro útil:** se consigue contestando a ciegas de vez en cuando. En los tres primeros casos, el riesgo pactado es todo el ahorro que hay.
- **Regla del 50 %.** Para ahorrar la mitad de las lecturas cuando todo va bien y detectar el 99 % de los fallos, cada fallo debe dejar huella en **al menos 7 lecturas** cualesquiera (en lotes grandes). Para detectar el 99,9 %, 10. Para fallar una vez por millón, 20.
- **Consecuencia para la meta.** Si más de la mitad de los casos de un sistema son de «el último dato decide», el 50 % es imposible ahí, salvo por la parte δ/η que se regala al azar.
- **Se sale cambiando el problema, no el algoritmo:** huella repartida, respuesta aproximada, ley conocida de los datos u otro sensor que resuma muchos datos en una lectura.

**Qué certificado es.** Minimalidad, «con menos no se puede», en **número medio de lecturas**, con riesgo y para cualquier método adaptativo o con azar. No es energía, tiempo ni dinero. **Ahorro conseguido por este trabajo: ninguno;** sirve para no vender lo imposible.

**Novedad.** No la afirmo. Los ingredientes son conocidos (§6). La forma del Teorema 1 que tolera casos fáciles no la he encontrado escrita, pero la búsqueda fue corta y la prueba es sencilla.

## 1. Reglas del juego
Hay n datos. Leer uno cuesta 1. El método elige cada lectura según lo visto, puede usar azar y para cuando quiere. **Las lecturas son de un dato cada una.** Si son ruidosas, con ruidos independientes entre sí y de todo lo demás, las cotas inferiores siguen valiendo: un método con lecturas exactas puede fabricar el ruido por su cuenta. «Ahorro» es la fracción media de datos no leídos.

Se usan dos promesas distintas:
- **Riesgo medio:** se falla como mucho una fracción δ de los casos que llegan.
- **Riesgo en cada situación:** se cumple también en el peor caso.

## 2. Teorema 1: la ley del último dato [DEMOSTRADO]
**Hipótesis.** El caso x sigue una ley cualquiera, conocida o no por el método. La respuesta correcta es f(x). Sea

η_i(x) = error inevitable al contestar conociendo todos los datos menos el i = 1 − máx_a P(f = a | los demás datos).

Para un nivel η > 0, B_η es el conjunto de casos **fáciles**: aquellos en que algún dato tiene η_i(x) < η.

> Todo método con riesgo medio ≤ δ cumple: **P(para sin leerlo todo) ≤ P(B_η) + δ/η**, para todo η > 0.
> Por tanto, ahorro ≤ P(B_η) + δ/η.

*Demostración.*
1. Se fija el azar interno. Si el método para antes de tiempo, sea I el dato no leído de menor índice.
2. Para cada i, el suceso «para antes de tiempo con I = i» y la respuesta dada dependen solo de los datos distintos de i, porque i no se ha leído.
3. Así, condicionando a los demás datos, la probabilidad de error es al menos η_i(x), que también depende solo de ellos.
4. δ ≥ P(error y parar antes) ≥ E[η_I(x); parar antes] ≥ η · P(parar antes y x ∉ B_η) ≥ η · (P(parar antes) − P(B_η)).
5. Se despeja y se promedia sobre el azar interno. El ahorro es como mucho 1 cuando se para antes y 0 cuando no. ∎

**Con costes distintos** vale igual para la fracción de coste ahorrado: el paso 5 no cambia.

**Corolario A: totales exactos.** Datos independientes y uniformes en {0,…,K−1}; se pide la suma módulo K. Entonces η_i = (K−1)/K siempre y

> ahorro máximo = **δ·K/(K−1)**, y se alcanza (si no pasa de 1).

*Se alcanza:* con esa probabilidad no se lee nada y se contesta al azar; en otro caso se lee todo. El error es δ. ∎ Con paridad (K = 2) es 2δ; con K grande, δ.
Para un total ordinario (sin módulo) la cota vale con η = 1 − la probabilidad del valor más frecuente de un dato, si los datos son independientes.

**Corolario B: mezcla de casos.** Si una fracción p de los casos es difícil (todos los η_i ≥ η), el ahorro medio es ≤ (1−p) + δ/η. Para que quepa un 50 % hace falta **p ≤ 1/2 + δ/η**. Es condición necesaria, no suficiente.

**Límite del teorema.** Trata igual dejar un dato que dejarlos todos. Si los datos son muy predecibles, sigue siendo cierto pero dice poco (§5).

## 3. Teorema 2: «no hay ninguna anomalía» [DEMOSTRADO]
**Hipótesis.** Cada dato es normal o anómalo y al leerlo se ve. Se promete, en cada situación:
- si todo es normal, falsa alarma ≤ α;
- si hay **k o más** anomalías, en las posiciones que sean, no avisar ≤ β.

Sea h(m) = C(n−m, k)/C(n, k), la probabilidad de que m lecturas al azar no toquen k posiciones, unida por segmentos entre enteros. Supongamos β ≤ 1−α.

> Mínimo exacto de lecturas medias cuando todo es normal: **(1−α) · h⁻¹(β/(1−α))**.

*Demostración de que hacen falta.*
1. En la situación normal, el método lee un conjunto M y dice «normal» con probabilidad p ≥ 1−α.
2. Se colocan k anomalías al azar, con el mismo azar interno. Si no tocan M, todo transcurre igual. Luego el fallo medio es ≥ E[h(|M|); dice «normal»], y debe ser ≤ β.
3. h es convexa y decreciente: h(m) − h(m+1) = C(n−m−1, k−1)/C(n,k), que baja con m. Por Jensen, la media de |M| cuando dice «normal» es ≥ h⁻¹(β/p).
4. Las lecturas son, pues, ≥ g(p) = p·h⁻¹(β/p). Como φ = h⁻¹ es convexa y φ(1) = 0, la derivada φ(s) − sφ′(s) es ≥ 0 para s ≤ 1, y g crece con p. El mínimo está en p = 1−α.

*Se alcanza:* con probabilidad α se avisa sin leer; si no, se lee un subconjunto al azar, sorteando entre dos tamaños consecutivos. Con más de k anomalías se falla menos. ∎

**Tabla: fracción que hay que leer para confirmar que todo va bien** (n = 10.000, α = 0; exacta):

| Lecturas que toca cada fallo (k) | detectar 95 % | 99 % | 99,9 % | fallar 1 por millón |
|---:|---:|---:|---:|---:|
| 1 | 95 % | 99 % | 99,9 % | 100 % |
| 2 | 78 % | 90 % | 97 % | 99,9 % |
| 5 | 45 % | 60 % | 75 % | 94 % |
| 7 | 35 % | 48 % | 63 % | 86 % |
| 10 | 26 % | 37 % | 49,9 % | 75 % |
| 20 | 14 % | 21 % | 29 % | 49,8 % |
| 50 | 6 % | 9 % | 13 % | 24 % |

**Regla:** basta **k ≥ log₂(1/β)** para bajar a la mitad, y en lotes grandes es también necesario. *Prueba:* h(n/2) = ∏(n/2−i)/(n−i) ≤ 2⁻ᵏ, y tiende a 2⁻ᵏ al crecer n. ∎ En lotes pequeños ayuda agotar la población: con n = 20 y 99 % bastan 6.

**Si se sabe la forma de la huella, cambia mucho [DEMOSTRADO].** Si hay r huellas posibles que no comparten datos, hacen falta (1−α−β)·r lecturas de media: cada una debe tocarse con probabilidad ≥ 1−α−β, y se suma. Si la huella son k datos **seguidos**, r = ⌊n/k⌋ y esa cota se alcanza: con probabilidad 1−α−β se leen las posiciones k, 2k, 3k… Con k = 2 ya se ahorra la mitad. Las 7 lecturas son el precio de no saber dónde caerá la huella.

**Trampa comercial.** Si las anomalías aparecen en una fracción q ≤ δ de los casos, «acierto medio ≥ 1−δ» se cumple **sin leer nada**, contestando siempre «normal». Hay que prometer detección por anomalía (β), nunca solo acierto medio.

## 4. Teorema 3: el mayor exacto [DEMOSTRADO]
**(a) Garantía para cada lista.** Valores reales distintos sin límites conocidos, n ≥ 2, error ≤ δ en toda lista. Entonces, en **cada** lista, ahorro ≤ 2δ.
*Prueba.* Sea i un dato que no es el mayor: si se sube por encima de todos, la respuesta cambia. Si i es el mayor, se baja por debajo del segundo y también cambia. Con el mismo azar, si no se lee i, el método contesta lo mismo en las dos listas y falla en una. Luego P(no leer i) ≤ 2δ. Se suma en i. ∎

**(b) Solo comparaciones, orden al azar.** Si solo se ve el orden relativo de lo leído y el orden es uniforme, ahorro máximo = **δ·n/(n−1)**, y se alcanza.
*Prueba.* Con m datos sin leer, 1 ≤ m < n, lo visto es independiente de dónde está el mayor: está entre los no leídos con probabilidad m/n. La mejor respuesta, el mayor de los leídos, falla con probabilidad m/n. Con m = n falla (n−1)/n. En todo caso error ≥ (m/n)·(n−1)/n. Se toma la media. Se alcanza no leyendo nada a veces y eligiendo al azar. ∎

**Qué lo rescata [DEMOSTRADO].** Si vale «uno del mejor 1 %», leer s datos al azar (con reemplazo) y quedarse el mayor falla con probabilidad ≤ 0,99ˢ. Con s = 459 el riesgo baja del 1 %, **sea n mil o mil millones**.

## 4 bis. Teorema 4: guardar para preguntas futuras [CONOCIDO]
Bits independientes y equilibrados. Se guarda un resumen y después se pregunta por un bit cualquiera; en cada uno se falla con probabilidad ≤ δ ≤ 1/2. Hacen falta **n(1−H(δ)) bits**, con H la entropía binaria.
*Prueba.* El resumen R cumple: bits ≥ I(X;R) ≥ Σ I(X_i;R), por independencia, y cada término es ≥ 1−H(δ), por Fano. ∎
Con δ = 1 %, H = 8,1 %. Está en [Ambainis y otros](https://arxiv.org/abs/quant-ph/9804043). **No se aplica sin más a los pesos de una IA:** no son bits impredecibles y no hace falta recuperarlos uno a uno, solo conservar el comportamiento.

## 5. Intentos de romperlo
[Criterio previo](CRITERIO_PREVIO.md), [programa](prueba.py), [resultados](resultados.json). Son cálculos exactos sobre todas las estrategias en casos pequeños, salvo E.

| Prueba | Resultado [MEDIDO] |
|---|---|
| A. Teorema 1 con 300 leyes al azar, n = 3 | 2.243 comprobaciones, 0 incumplimientos. En 708 los casos fáciles eran menos de la mitad |
| B. Suma módulo K, n ≤ 4 | Coincide con la fórmula (diferencia < 10⁻¹⁵) |
| C. Anomalías, n ≤ 6, α = 0 | 147 casos, diferencia 0. El caso α > 0 solo está demostrado, no comprobado |
| D. Mayor por comparaciones, n ≤ 5 | Coincide (diferencia < 10⁻¹⁵) |
| E. Mayor con ley **conocida** | **Se rompe el 1 %, como se esperaba** |
| F. Paridad de 6 bits con solo un 5 % de unos | La cota aguanta, pero es floja |

**E, con detalle.** Con n = 200 valores uniformes conocidos, el mejor método ahorra un **9,6 % de lecturas con error del 0,95 %**, y un 4,9 % con el 0,24 %. No contradice el Teorema 3: aquí se sabe la ley, y la garantía es media. El ahorro sale casi igual a **√δ** [MEDIDO]. Una cuenta de primer orden da lo mismo [DEDUCIDO, sin demostración rigurosa]: si se para cuando queda poco margen c, se ahorra c/2 y se falla c²/4. Aun así, para un 50 % haría falta un riesgo enorme: ahorrando el 43 % ya se falla el 21 %.

**Mi error.** El primer cálculo de E daba un ahorro del 87 % con error casi nulo, algo imposible. Era un fallo de la rejilla, que perdía probabilidad. Lo corregí; una simulación aparte de una regla más sencilla da valores coherentes (6,7 % de ahorro con 1,6 % de error). Se conserva en [salida_intento1.txt](salida_intento1.txt).

**Otras salidas legítimas**
- **Otro menú de lecturas.** Un contador general da el total con una lectura; una prueba conjunta puede decir «ninguna anomalía» de una vez. Los teoremas cuentan lecturas individuales. Es la salida más potente, pero exige otro aparato.
- **Trabajo ya hecho.** Si alguien guarda el total y avisa de los cambios, basta releer lo cambiado. Quien avisa debe cubrirlo todo: ese gasto se traslada, no desaparece.
- **Datos redundantes.** Si un dato se deduce de otros, η baja y el teorema deja sitio para ahorrar.

## 6. Qué es conocido
- La cota por datos sensibles procede de Nisan; está en el resumen de [Buhrman y De Wolf](https://homepages.cwi.nl/~rdewolf/publ/qc/dectree.pdf) (consultado solo en parte, sin localizar ahí la constante exacta).
- El muestreo para hallar al menos un defecto, con la misma fórmula h, es práctica habitual: [VSP](https://vsp.pnnl.gov/help/Vsample/Design_Discover_Unacceptable_GridCells.htm) (leído). El Teorema 2 añade que ni adaptarse ni usar azar lo mejora; no sé si ya está publicado.
- El Teorema 3 es pariente del problema de la secretaria con coste: [Lorenzen, 1981](https://www.projecteuclid.org/journals/annals-of-probability/volume-9/issue-1/Optimal-Stopping-with-Sampling-Cost-The-Secretary-Problem/10.1214/aop/1176994519.full) (visto solo en el buscador).

## 7. Qué hacer con esto en el producto
Tres preguntas antes de aceptar un cliente [DEDUCIDO]:
1. **¿Puede el último dato cambiar la respuesta?** Si pasa en más de la mitad de los casos, no prometer 50 %.
2. **¿Cuántas lecturas toca el fallo más pequeño que importa?** Buscar k en la tabla. Es dato del cliente; no se deduce de que no haya habido fallos.
3. **¿Hace falta lo exacto, o vale «casi el mejor» o «casi el total»?** Ahí suele estar el margen.

| Encargo | Veredicto |
|---|---|
| Integridad de copias, facturación exacta, recuentos legales | No prometer ahorro de lecturas |
| Buscar un píxel, registro o transacción anómalos aislados | No: detección = fracción leída |
| Cámara o sensor cuyo suceso dura muchas muestras | Sí cabe; con duración mínima k conocida se lee 1 de cada k |
| Avería que altera muchos registros sin saber cuáles | Cabe desde k ≈ 7 (99 %) |
| Elegir la mejor opción exacta entre muchas sin modelo previo | No |
| Elegir una opción entre las mejores | Sí, incluso sin depender de n |

**Rival habitual:** en el Teorema 2 es el muestreo al azar bien calculado, y **es el óptimo**. Ahí no podemos ganarle si no se conoce la huella. La única ventaja vendible sería el certificado.

## 8. Abierto
- Qué fracción de sistemas reales es de «último dato». No la he medido, así que nada aquí confirma ni desmiente la cifra del 60-70 %.
- Estimar P(B_η) con datos reales: exige conocer lo que dirían los casos vecinos, y con datos ricos no se repiten.
- Una versión del Teorema 1 que mida cuántos datos quedan sin leer, no solo si queda alguno.
- Demostrar con rigor la ley √δ para el mayor con ley conocida.
