# Casos fáciles y difíciles: cuándo una cascada reduce la información a la mitad (23-12-2026)

## Respuesta
Una cascada mira primero algo barato, responde si ya basta y, si no, sigue hasta el final.

- **Condición exacta, con dos etapas.** Se llega a la mitad si, y solo si, la parte de casos que se puede cerrar pronto sin pasar del riesgo pactado, `A(ε)`, es al menos:
  - `1 / (2(1−c))` si la segunda etapa aprovecha lo ya leído;
  - `1/2 + c` si empieza de cero.

  `c` es el coste de la primera etapa, reconocedor incluido, como parte del coste completo.

| Primera etapa | Casos fáciles necesarios, reutilizando | Sin reutilizar |
|---|---|---|
| 5 % | 52,6 % | 55 % |
| 10 % | 55,6 % | 60 % |
| 25 % | 66,7 % | 75 % |
| 40 % | 83,3 % | 90 % |
| 50 % o más | solo si c = 50 % y se cierran todos | imposible |

- **El acierto medio de la etapa barata no decide.** Con un 10 % de fallos medios, riesgo del 1 % y diez respuestas posibles, se puede cerrar pronto desde el 10 % hasta el 90 % de los casos. Lo que cuenta es que los fallos estén concentrados y se reconozcan.
- **Si todos los casos son igual de dudosos, la cascada no aporta nada** frente a parar al azar.
- **Reutilizar lo leído importa mucho.** Con muchas etapas y un reconocedor perfecto y gratis, basta una dificultad media del 50 % si se reutiliza. Si cada etapa empieza de cero, la mitad solo está garantizada para toda distribución hasta una media situada entre 20,5 % y 21,9 %.
- **Prueba en dígitos (píxeles leídos, no energía):** la cascada lee el 41,9 % de lo que lee la referencia. **Pero no demuestra ser mejor que un método fijo:** leer siempre 24 píxeles (37,5 %) también cumplió el 5 % en los 10 exámenes. La cascada ganó solo al rival fijo obligado a certificarse con los mismos 449 casos (67,5 %).

**Qué certificado hay.** «Con esto basta»: sí, con riesgo y confianza, si los casos futuros se parecen a los de calibración. «Con menos no se puede»: exacto si se conoce la distribución; con datos, solo si se consiguen *gemelos* (dos casos independientes con la misma lectura). Siempre respecto a unas etapas y un orden dados, no a cualquier método imaginable.

**No demuestra** el 50 % en el 60-70 % de los sistemas: habría que medir `A(ε)` y `c` en cada uno.

## Planteamiento
Caso `X`; respuesta de referencia `Y = f(X)`, coste 1. La etapa barata da `S = s(X)` con coste `c`. Seguir cuesta `r` más: `r = 1−c` si reutiliza, `r = 1` si no. `K` respuestas posibles. Riesgo = probabilidad, sobre **todos** los casos, de discrepar de la referencia; al seguir es 0. No es el error frente a la verdad.

- `η(s) = min_a P(Y≠a | S=s)`: duda que queda tras mirar `s`. Siempre `0 ≤ η ≤ h`, con `h = 1−1/K`.
- `φ(s) ∈ [0,1]`: probabilidad de parar en `s`. `A(ε) = máx E[φ]` con `E[φη] ≤ ε`.

## Teorema 1. Dos etapas — DEMOSTRADO; la forma de la regla es CONOCIDA
**El coste mínimo con riesgo ≤ ε es `c + r(1−A(ε))`. Se llega a la mitad si y solo si `A(ε) ≥ a* := 1 − (1/2−c)/r`.**

*Demostración.*
1. Al parar en `s`, ninguna respuesta falla menos que `η(s)`, y alguna lo iguala. El riesgo mínimo de `φ` es `E[φη]`.
2. El coste es `c + r(1−E[φ])`, decreciente en `E[φ]`. El mínimo se alcanza en `A(ε)`; despejar `≤ 1/2` da `a*`.
3. Forma de `A(ε)`. Si `E[η] ≤ ε`, se para siempre. Si `ε = 0`, se para solo donde `η = 0`. En otro caso sea `t = inf{t : E[η; η≤t] ≥ ε} > 0`, y `φ*` para si `η<t`, sigue si `η>t` y sortea en `η=t` hasta que `E[φ*η]=ε`. Para toda `φ` admisible, `(φ*−φ)(t−η) ≥ 0` en cada punto. Tomando esperanzas, `t(E[φ*]−E[φ]) ≥ ε−E[φη] ≥ 0`. ∎

**Con auditoría.** Si se completa al azar una parte `a` de los casos cerrados, la condición pasa a `(1−a)A(ε) ≥ a*` (si no se usa la auditoría para rebajar el riesgo).

## Teorema 2. Varias etapas — DEMOSTRADO; dualidad CONOCIDA
Etapas anidadas con finitos estados, coste acumulado `C_t`, duda `η_t`, última etapa sin duda. Sea `V(λ) = mín_τ E[C_τ + λη_τ]`, que se calcula hacia atrás. **Existe una regla de parada con riesgo ≤ ε y coste ≤ 1/2 si y solo si `V(λ) ≤ 1/2 + λε` para todo `λ ≥ 0`.**

*Demostración.* Las paradas con sorteo forman un politopo (masas que paran en cada estado); coste y riesgo son lineales en él. Llegar al final siempre es admisible, así que el programa lineal tiene óptimo y su valor es `máx_{λ≥0} (V(λ)−λε)`. Ese máximo es ≤ 1/2 justo cuando lo son todos sus términos. ∎

**Certificado corto de imposibilidad:** un solo `λ` con `V(λ) − λε > 1/2`. Con riesgo cero la condición es más simple: la media del primer coste en que la respuesta ya es segura ha de ser ≤ 1/2.

## Teorema 3. Lo que dice, y lo que no, el fallo medio — DEMOSTRADO
Sea `m = E[η] ≥ ε`, `m > 0`. Entonces **`ε/m ≤ A(ε) ≤ 1 − (m−ε)/h`**, y ambos extremos se alcanzan.

*Demostración.* Parar al azar con probabilidad `ε/m` tiene riesgo `ε`: cota inferior. Para toda regla admisible, `m−ε ≤ E[(1−φ)η] ≤ h(1−E[φ])`: cota superior. Si `η` es constante, `E[φ] = E[φη]/m ≤ ε/m`: se alcanza la inferior. Si `η` solo vale 0 o `h`, se paran todos los de 0 y una masa `ε/h` del resto: se alcanza la superior. ∎

- **Imposible** llegar a la mitad si `m > ε + h(1−a*)`. **Seguro** si `ε/m ≥ a*`. En medio hace falta la curva entera.
- **Cambio de mezcla.** Con una regla fija que para el `u_F` de los fáciles y el `u_D < u_F` de los difíciles, hay mitad si y solo si la parte de fáciles es `p ≥ (a*−u_D)/(u_F−u_D)`. Si bajan los fáciles se pierde el ahorro, aunque el riesgo siga bien.

## Teorema 4. Precio de no reutilizar — DEMOSTRADO, salvo la horquilla
Cada caso tiene una dificultad `D ∈ (0,1]`: el menor presupuesto que lo resuelve. Hay un reconocedor perfecto y gratis. Una escalera `b₁<…<b_k=1` prueba presupuestos hasta que `b_i ≥ D`. Reutilizando con pasos finos se paga `D`. Sin reutilizar se paga `b₁+…+b_i`.

**(a) Distribución conocida, condición exacta.** Hay mitad si y solo si el camino más corto de 0 a 1, con peso `b_j·P(D>b_i)` en el tramo `b_i→b_j`, mide ≤ 1/2. *Demostración:* el escalón `b_j` se paga justo cuando falló el anterior; el coste medio es la suma de esos pesos. ∎

**(b) Basta `E[D] ≤ 1/(2e) ≈ 0,184`; hace falta `E[D] ≤ 1/2`.** *Demostración:* todo caso paga al menos `D`, de ahí lo segundo. Para lo primero, escalones `e^{k−U}` con `U` uniforme en [0,1], recortados en 1. El primero que alcanza `D` es `D·e^V`, con `V` uniforme; la suma hasta él es ≤ `D·e^V/(1−1/e)`. Su media es `D(e−1)·e/(e−1) = eD`. Si la media sobre `U` cumple, algún `U` fijo cumple. ∎

**(c) El factor `e` no se puede mejorar para dificultades pequeñas.** *Demostración:* a escala, sea `P(D>x)=1/x` en `[1,R)`, con el resto de la masa en `R`; `E[D]=1+ln R`. Con `k` escalones y `b₀=1`, el coste es `Σ b_j/b_{j−1} ≥ k·R^{1/k} ≥ e·ln R`, por la desigualdad entre medias. El cociente tiende a `e`. ∎

**(d) Umbral crítico `μ*`** (la mayor media que garantiza mitad para toda distribución): **`0,2047 ≤ μ* ≤ 0,2195`**. MEDIDO con programas lineales. El redondeo de la malla va a favor de cada cota, así que solo queda el error numérico del programa. Hay, pues, distribuciones con media 21,95 % que ahorran un 78 % reutilizando y no llegan al 50 % sin reutilizar.

## Teorema 5. Certificar con datos que NO se llega — DEMOSTRADO
Sean `X, X'` independientes con la misma lectura `S`, y `G = P(Y≠Y')` la tasa de gemelos contradictorios. Entonces **`A(ε) ≤ 1 − (G−2ε)/h`**, y no hay mitad si **`G > 2ε + h(1−a*)`**.

*Demostración.* Dado `s`, sea `g(s) = 1−Σp_y²`. Por un lado `g ≤ 1−(1−η)² ≤ 2η`; por otro, `g ≤ 1−1/K = h`. Luego `G = E[φg]+E[(1−φ)g] ≤ 2ε + h(1−E[φ])`. ∎ Se alcanza con `K=2`, `ε=0` y `η ∈ {0, 1/2}`.

Con pares independientes, el límite inferior binomial de `G` da un certificado con confianza. No supone nada sobre el modelo, pero exige poder fabricar o encontrar gemelos. Ejemplo: `K=10`, `c=0,25` reutilizando, `ε=1 %`: imposible si `G > 32 %`. Es suficiente para descartar, no necesario.

Con lecturas continuas no aparecen gemelos en una muestra y no hay certificado de este tipo solo con datos: véase el Teorema 2 de `"../cota_verificacion/INFORME.md"` (leído solo su resumen; no lo repito).

## Comprobación
Criterio escrito antes en `CRITERIO.md`. Todo pasó por `turno.sh`.

- **Fórmulas (MEDIDO):** 300 problemas pequeños al azar frente a programa lineal; discrepancia máxima 2,2·10⁻¹⁶ (Teorema 1) y 5,6·10⁻¹⁶ (Teorema 2).
- **Dígitos de scikit-learn (MEDIDO),** 10 repartos, riesgo pedido 5 %, confianza 95 %:

| | Píxeles leídos | Discrepancia en examen |
|---|---|---|
| Referencia | 100 % | 0 |
| Cascada certificada | **41,9 %** | 1,3 % |
| Fijo certificado con los mismos datos | 67,5 % | 1,8 % |
| Fijo con ventaja: elegido mirando el examen | **37,5 %** | ≤ 5 % |

- El criterio previo se cumplió: coste ≤ 50 % en 10 de 10, gana al fijo certificado en 9 de 10, riesgo en 10 de 10. **Caso perdido:** reparto 4, 40,1 % frente a 37,5 %. Contra el fijo con ventaja pierde en 10 de 10.
- **Lectura honrada (DEDUCIDO):** la ventaja sobre el fijo viene de lo difícil que es certificar con 449 casos, no de una superioridad probada. En 3 repartos el fijo no pudo certificarse y se le contó el 100 %. La cascada discrepa menos, así que la comparación no es a igual riesgo real.
- **Coste del certificado (DEDUCIDO):** contando a coste completo los 449 casos de calibración, la media total baja del 50 % a partir de unos 3.200 casos; contando también los 898 de ajuste, de unos 9.700. No incluye cálculo ni entrenamiento.
- **Límites:** los 10 repartos comparten datos. Se certificó el riesgo; el coste es solo una medida.
- **Error corregido:** la primera versión ordenaba los píxeles con la varianza de todos los datos, examen incluido. Las cifras son de la segunda (`salida_2.txt`); la primera se conserva y da la misma media de la cascada.

## Qué existe ya
- Regla «parar si la duda es baja, sortear en el borde»: CONOCIDA. [Franc, Prusa y Voracek](https://ar5iv.labs.arxiv.org/html/2101.12523) (leídos en parte los teoremas 3 y 6).
- Cascadas óptimas como programa lineal con presupuesto: CONOCIDO. [Dekoninck, Baader y Vechev](https://arxiv.org/abs/2410.10347) (visto solo en el buscador).
- Escaleras sin reutilizar: es el problema de pujas en línea de [Chrobak, Kenyon, Noga y Young](https://arxiv.org/abs/cs/0504103v2). Leído el resumen; los factores 4 y `e`, solo en el buscador.
- Imposibilidad con lecturas continuas: pariente de [Barber y otros](https://arxiv.org/pdf/2105.14075) (visto solo en el buscador).

No he encontrado escritos así el umbral `a*`, la horquilla de `μ*` ni la cota por gemelos del Teorema 5. **No afirmo que sean nuevos**: la búsqueda fue corta y las piezas son estándar.

## Para el producto
1. Medir en una muestra `c`, la curva `A(ε)` y si se reutiliza el trabajo. Si `A(ε) < a*`, decir que no se llega a la mitad con esas etapas.
2. Comparar siempre con el mejor método fijo. Si gana el fijo, vender el fijo.
3. Vigilar la parte de casos cerrados pronto: si baja de `a*`, el ahorro prometido se ha perdido.

## Abierto
- Valor exacto de `μ*`, y qué pasa con reutilización parcial o reconocedor imperfecto en muchas etapas.
- Cascada frente a fijo a igual riesgo y con más datos de calibración.
- Elegir también **qué** leer, no solo cuándo parar.
- Paso de píxeles a tiempo, energía o dinero: no medido.

Archivos: `CRITERIO.md`, `exacto.py`, `escalera.py`, `digitos.py`, `digitos2.py`, `salida_1.txt`, `salida_2.txt`.
