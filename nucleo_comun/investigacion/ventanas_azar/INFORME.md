# Leer al azar o para la media: cuánto se gana en el problema de ventanas (23-12-2026)

## Respuesta
Sea w el ancho, k el umbral con 2 ≤ k ≤ m = w−k+1 (sin pérdida, por simetría), d = w−k y D = d/(w+1), el peor exceso determinista por posición. Exceso = lecturas menos certificado mínimo de la cadena.

1. **Azar, peor caso.** Mejora siempre, pero poco si la ventana es ancha. Si ρ es el mejor peor exceso medio por posición:

   máx₁≤ₐ≤ₖ d·a/((a+1)(w+a)) ≤ ρ ≤ D − c(w,k), con c(w,k) > 0 explícita (Teoremas A y B).

   - El ahorro del exceso nunca pasa del 50 % a la larga. Si k ≥ ⌈√w⌉, es menor que **2/√w** (con w = 1000, menos del 6 %).
   - Con una sola ventana el valor es exacto: **kd/(k+1)** frente a d. Se ahorra 1/(k+1) del exceso.
   - La c de la prueba es minúscula. En anchos 3 a 6, una regla sencilla ahorra ya entre el 9,8 % y el 13 % del exceso (calculado).
2. **Media de bits independientes.** En los 78 casos pequeños calculados, **ningún lector gana nada a la regla de la derecha**. En general está demostrado que lo ganable es como mucho (w/p)(n−w+1)·P(Bin(w,p) < k): despreciable si casi todas las ventanas son positivas (y lo simétrico si son negativas). Que sea cero siempre es CONJETURA.

El ahorro es sobre el *exceso*, no sobre el total de lecturas, que baja en menor proporción.

## Teorema 0. Una sola ventana [DEMOSTRADO]
**Enunciado.** Para n = w, el mejor peor exceso esperado con azar es kd/(k+1).

*Cota superior.* Se lee en orden aleatorio uniforme hasta decidir. Con u ≥ k unos, C = k y el k-ésimo uno sale en media en la lectura k(w+1)/(u+1); lo peor es u = k y da kd/(k+1). Con ventana negativa, igual, el peor exceso es m(k−1)/(m+1). La primera no es menor: k(m−1)(m+1) − m(k−1)(k+1) = (m−k)(km+1) ≥ 0.

*Cota inferior.* Es el Teorema A con a = k y un bloque. ∎

Los ingredientes (orden aleatorio, principio de Yao) son CONOCIDOS; no se presenta como novedad.

## Teorema A. Cota inferior [DEMOSTRADO]
**Enunciado.** Sea n ≥ w y 2 ≤ k ≤ m. Todo lector con azar que acierte siempre tiene, en alguna cadena, exceso esperado de al menos

 máx₁≤ₐ≤ₖ ⌊(n+k)/(w+a)⌋ · d·a/(a+1).

**Demostración.** Por Yao basta una distribución de cadenas contra lectores deterministas. Se fija a y J = ⌊(n+k)/(w+a)⌋. (Si J = 0 no hay nada que probar.)

*Cadena.* El bloque j empieza en t_j = (j−1)(w+a) y tiene d+a posiciones *libres*, con exactamente a unos en sitios uniformes, independientes entre bloques. Todo lo demás es 1. Entre bloques hay (w+a)−(d+a) = k unos fijos. Los bloques caben porque J(w+a) − k ≤ n.

*Ninguna ventana tiene más de d ceros.* El cero i-ésimo del bloque j está entre t_j+i−1 y t_j+i−1+a. El i-ésimo del bloque siguiente está, pues, al menos (w+a)−a = w más allá. Entre d+1 ceros seguidos, el primero y el último son así: no caben en una ventana. Con d+1 ceros en una ventana habría d+1 seguidos. Luego todas las ventanas son positivas.

*Exceso ≥ ceros leídos.* Al parar, toda ventana tiene k unos conocidos. Los unos leídos son un certificado, así que C ≤ unos leídos.

*Hay que encontrar los a unos de cada bloque.* Alguna ventana contiene el bloque y k−a posiciones fijas (a su derecha, o a su izquierda si es el último y no cabe; con J = 1 sirve cualquier ventana que lo contenga, porque n ≥ w). Tiene exactamente k unos: hay que conocerlos todos.

*Cuenta.* Fijado lo demás, los bits del bloque son intercambiables. Lea en el orden que lea, aunque dependa de lo visto, la sucesión de valores es una permutación uniforme de a unos y d ceros. Cada cero sale antes del último uno con probabilidad a/(a+1). Son al menos da/(a+1) ceros esperados por bloque. Se suma en J bloques. ∎

**Corolario [DEMOSTRADO].** Por posición, ρ/D ≥ máx a(w+1)/((a+1)(w+a)).
- Con a = 1: ρ ≥ D/2.
- Si ⌈√w⌉ ≤ k, con a = ⌈√w⌉: (a+1)(w+a)/a = w+1+a+w/a ≤ w+2+2√w. Ahorro relativo ≤ (2√w+1)/(w+2+2√w) < 2/√w.
- Si k < √w, con a = k: ρ/D ≥ k(w+1)/((k+1)(w+k)).

## Teorema B. El azar siempre mejora a la larga [DEMOSTRADO]
**Enunciado.** Sea R(n) el mejor peor exceso esperado con azar. Existe ρ = lím R(n)/n. Con M = C(w+1, d) y μ = ⌈8wM/(d(w−1))⌉,

 ρ ≤ D − 1/((2w+3)·μ·w(w+1)) < D.

**El límite existe.** Se resuelven dos trozos por separado y se leen como mucho w−1 posiciones más para las ventanas que los cruzan. El certificado de la cadena es al menos la suma de los de los trozos. Así R(n₁+n₂) ≤ R(n₁)+R(n₂)+w−1, y se aplica el lema de Fekete a R(n)+w−1.

**Preparación.** Tramos de longitud ℓ = μw(w+1), n = Hℓ. Se usan de la demostración determinista: *sobrante* = leída por la regla de la derecha y fuera del certificado voraz T; hay como mucho d en w+1 posiciones seguidas (Lema 2); y el peor exceso determinista G cumple G(n') ≤ Dn'+d.

Un tramo es *tenso* si todos sus intervalos de w+1 posiciones tienen exactamente d sobrantes. Sea θ la fracción de tramos tensos.

**(i) La regla de la derecha pierde menos si hay tramos no tensos.** Sea s(i) el número de sobrantes en [i, i+w], con i de −w a n−1. Cada sobrante se cuenta w+1 veces. Todos los s(i) ≤ d y cada tramo no tenso tiene un i con s(i) ≤ d−1. Exceso ≤ [d(n+w) − (1−θ)H]/(w+1) ≤ Dn + d − (1−θ)H/(w+1).

**(ii) Lector adivino.** En cada tramo sortea un conjunto S de d restos módulo w+1 entre los M posibles. Recorre las ventanas leyendo solo posiciones con resto fuera de S. Si una ventana no queda decidida, la lee entera, abandona y aplica desde su comienzo la regla de la derecha, sin reutilizar nada. Al final lee lo que falte en las ventanas entre tramos (≤ w−1 por tramo).

- *Si no abandona:* lee como mucho μw(k+1). Cada ventana exige al menos k elementos en el certificado y caben μ(w+1) disjuntas. Exceso ≤ μw(k+1) − kμ(w+1) = μd, frente a Dℓ = μwd.
- *Si abandona en la ventana que empieza tras j posiciones:* antes ha gastado como mucho (k+1)(j/(w+1)+1) + w, con certificado ≥ kj/w − k en esas j. Como (k+1)/(w+1) − k/w = D/w, el exceso total es ≤ jD/w + 2k+1+w + D(ℓ−j) + d ≤ Dℓ + 2w+k+1 ≤ Dℓ + 3w.
- *Si el tramo es tenso, con probabilidad 1/M acierta y no abandona.* Que todo intervalo de w+1 tenga d sobrantes obliga a que «ser sobrante» se repita con periodo w+1: es un S posible. Fuera de S está todo T, que certifica cada ventana.

Exceso esperado ≤ H(Dℓ+4w) − θH·α, con α = μd(w−1)/M ≥ 8w.

**(iii) Mezcla.** Se usa el adivino con probabilidad ε = 1/(8w(w+1)+1) y la regla con 1−ε. Entonces (1−ε)/(w+1) = 8wε. El exceso es a lo sumo

 Dn + d + H[4wε − εθα − (1−θ)8wε] ≤ Dn + d − 4wεH,

porque el corchete es lineal en θ y en θ = 0 y θ = 1 no pasa de −4wε. Por último, 4wε ≥ 1/(2w+3), y se divide por n = Hℓ. ∎

**Límite de esta prueba.** M crece exponencialmente: demuestra que hay mejora, no una mejora útil.

## Una regla útil para anchos pequeños [MEDIDO]
En cada ventana sin decidir: con probabilidad ε se lee en orden aleatorio; si no, de derecha a izquierda. Se deja al adversario ver el estado del lector y elegir el bit siguiente. Eso solo puede empeorar el resultado, así que la cota superior vale. Si F es el operador de un paso, es monótono y aditivo, y la densidad es ≤ máx(FᴾV − V)/P para todo V. Está calculado en coma flotante, sin aritmética de intervalos.

| w, k | Mejor determinista D | Cota inferior (A) | Cota superior | ε | Ahorro asegurado | Ahorro máximo posible |
|---|---|---|---|---|---|---|
| 3, 2 | 0,2500 | 0,1333 | 0,2176 | 0,6 | 13,0 % | 46,7 % |
| 4, 2 | 0,4000 | 0,2222 | 0,3488 | 0,4 | 12,8 % | 44,4 % |
| 5, 2 | 0,5000 | 0,2857 | 0,4349 | 0,6 | 13,0 % | 42,9 % |
| 5, 3 | 0,3333 | 0,1905 | 0,2992 | 0,4 | 10,2 % | 42,9 % |
| 6, 2 | 0,5714 | 0,3333 | 0,4969 | 0,6 | 13,0 % | 41,7 % |
| 6, 3 | 0,4286 | 0,2500 | 0,3865 | 0,4 | 9,8 % | 41,7 % |

ε se eligió en una rejilla; no hay sesgo de selección, porque cada valor es una cota de peor caso. Leer siempre al azar (ε = 1) es peor que la regla determinista en (3,2) y (5,3). En (6,3) el cálculo se cortó por tiempo antes de ε = 0,8.

**Valor exacto en cadenas cortas** (programa lineal, 19 casos, n ≤ 7): el cociente entre el azar y el determinista va de 0,50 a 0,81. Ejemplos: n=6, w=3, k=2 → 1 frente a 2; n=7, w=6, k=3 → 2,4 frente a 3. En todos, valor ≥ cota A, con igualdad en todos los n = w. Faltan n=7 con w=7 y n=8, por tiempo.

## Media de bits independientes
Bits independientes, uno con probabilidad p, q = 1−p. C₁ y C₀ son los unos y los ceros del certificado mínimo; Q_R, las lecturas de la regla de la derecha.

**Una ventana [DEMOSTRADO].** Los valores leídos son independientes en cualquier orden. Todo lector que no lea de más tiene la misma media τ: el orden no importa.

**Teorema C [DEMOSTRADO].** Para todo lector exacto, con azar o sin él:
1. E[Q] ≥ máx(E[C₁]/p, E[C₀]/q, ⌊n/w⌋·τ).
2. 0 ≤ E[Q_R] − mín E[Q] ≤ (w/p)(n−w+1)·P(Bin(w,p) < k). También vale con (w/q) y P(Bin(w,p) ≥ k).

*Demostración.* Cada lectura da un uno con probabilidad p, sea cual sea el pasado: E[unos leídos] = p·E[Q] (identidad de Wald, CONOCIDA). Al parar, los unos leídos cubren todas las ventanas positivas, luego son ≥ C₁. Igual con ceros. En ⌊n/w⌋ ventanas disjuntas, lo leído en cada una la decide, y fuera de ella no hay información sobre sus bits: al menos τ en cada una. Eso da 1.

Para 2, en la regla los unos leídos son C₁ más los unos sobrantes. Por el Lema 1, todo uno conocido tras procesar una ventana positiva que lo contiene está en T; un uno sobrante solo pudo leerse procesando una ventana negativa, y en cada una se leen ≤ w posiciones. Así p·E[Q_R] ≤ E[C₁] + w·E[ventanas negativas] ≤ p·mín E[Q] + w(n−w+1)P(Bin(w,p) < k). Lo otro es simétrico. ∎

**Óptimo exacto [MEDIDO].** La programación dinámica sobre todos los lectores da la misma media que la regla en los 78 casos: n ≤ 7 con p = 0,2, 0,5 y 0,8, y n = 8 con p = 0,5 (diferencia < 10⁻⁹).

**CONJETURA.** La regla de la derecha minimiza E[Q] para todo n, w, k y p. Intenté probarlo intercambiando la lectura u por la de más a la derecha, r. Solo falla el caso en que un valor decide la ventana y el otro no: habría que probar que saber gratis r vale al menos tanto como saber gratis u. No lo he conseguido.

**Cadenas largas [MEDIDO, una sola cadena por fila].** «Margen» es lo más que otro lector podría bajar las lecturas, según la cota 1 estimada con la misma muestra.

| w, k, p | Lecturas/n | Exceso/n | Peor determinista | Margen |
|---|---|---|---|---|
| 5, 3, 0,5 | 0,928 | 0,036 | 0,333 | 2,7 % |
| 17, 9, 0,5 | 0,947 | 0,066 | 0,444 | 6,9 % |
| 33, 17, 0,5 | 0,959 | 0,074 | 0,471 | 7,0 % |
| 33, 11, 0,5 | 0,722 | 0,275 | 0,647 | 1,5 % |
| 33, 17, 0,7 | 0,763 | 0,198 | 0,471 | ≈ 0 |

El exceso medio es mucho menor que el peor, pero ya lo consigue la regla actual. En (33,17,0,7) la cota estimada queda un 0,1 % por encima de lo medido, y en (33,11,0,45) un 1,5 %: es ruido de muestra, no una contradicción. Con mayoría y p = 0,5 se lee casi todo porque el propio certificado ocupa casi el 90 %.

## Consecuencia práctica [DEDUCIDO]
- Con bits que parecen independientes no compensa buscar otro orden: la regla de la derecha basta.
- El azar solo protege de cadenas malas elegidas sin ver el sorteo, y con ventanas anchas y umbral no muy pequeño protege poco.
- No cubre bits dependientes, costes distintos por lectura ni errores permitidos. Ahí sí podría haber ganancia.

## Comprobaciones
- Teorema A: las 15.599 cadenas de dos bloques con w ≤ 8 cumplen lo que usa la prueba.
- Teorema B: 300 cadenas (anchos 3 a 6, μ = 1) contra todos los S. En las 150 tensas, el S correcto nunca abandona; sin abandonar, el exceso nunca pasa de d; la pérdida mayor fue 1,0·w (la prueba permite 3w).
- Las pruebas no las ha revisado nadie más.

## Antecedentes
- La demostración determinista de partida es "../../../ventanas/DEMOSTRACION.md".
- Vistos solo en el buscador, sin leerlos: [complejidad por instancia de funciones booleanas](https://arxiv.org/abs/2309.15026), [evaluación estocástica de funciones simétricas](https://arxiv.org/abs/2111.08793) y [k de n no adaptativo](https://arxiv.org/abs/2507.05877). Los resúmenes del buscador tratan una función cada vez, no ventanas solapadas. Fueron dos búsquedas: no permiten decir que esto sea nuevo.

## Abierto
1. El valor exacto de ρ. Para w = 3, k = 2 está entre 0,1333 y 0,2176.
2. Si, con k ≥ √w, el ahorro verdadero es del orden de 1/√w: falta una cota superior que no sea exponencialmente débil.
3. Con k fijo y w grande, si se alcanza el ahorro 1/(k+1) que permite la cota.
4. La conjetura de la media.

## Archivos
"juego.py" (óptimo medio y programa lineal; salidas "media.txt" y "azar.txt") y "densidad.py" (modos comp, dens y media; salidas "comp.sal.txt", "dens.sal.txt" y "media.sal.txt").
