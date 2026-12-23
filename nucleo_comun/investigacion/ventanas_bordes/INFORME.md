# Fórmula de ventanas en los bordes: k = 1 («al menos uno») y k = w («todos»)

## Respuesta
Para n bits, ventanas de ancho w ≤ n y umbral k = 1 o k = w, el peor desperdicio es

> **G(n) = R(n) = (w−1) · ⌊(n+1)/(w+1)⌋**

- G es el de la regla de la derecha y R el del mejor algoritmo determinista exacto. Coinciden: la regla también es óptima en los bordes.
- Con n−w = q(w+1)+r y 0 ≤ r ≤ w, equivale a (w−1)(1+q). Es la fórmula general **sin su segundo sumando**, min(d, max(0, r−2)).
- Una sola expresión cubre todos los umbrales, con m = w−k+1 y d = max(k,m)−1:

> d(1+q) + [min(k,m) ≥ 2] · min(d, max(0, r−2))

- La fórmula general sigue siendo una cota superior válida en los bordes, pero se pasa en max(0, r−2): como mucho w−2. Falla exactamente cuando 3 ≤ r ≤ w, es decir, en w−2 de cada w+1 longitudes (nunca si w ≤ 2).
- **Por qué cambia:** con k = 1 un solo uno cierra una ventana. Dos lecturas seguidas se reparten un único presupuesto de w−1 ceros sobrantes, y un tramo final incompleto no puede añadir nada. Con 2 ≤ k ≤ w−1 los unos ya conocidos dejan una ventana «a falta de uno» y ese tramo sí puede desperdiciar.

*Desperdicio* = lecturas menos certificado mínimo de esa misma cadena.

## Reducción
Al cambiar ceros por unos, k = w pasa a k = 1. La regla lee posiciones sin mirar el valor y para cuando la ventana está decidida, así que lecturas y certificados no cambian. Basta k = 1: una ventana es positiva si tiene un uno (basta conocerlo) y negativa si es toda ceros (hay que conocer los w).

Si w = 1, se lee todo y todo es necesario: desperdicio 0, como dice la fórmula. En adelante w ≥ 2. Posiciones 1…n.

## Cota superior de la regla — DEMOSTRADO
Sean u₁ < … < u_t los unos que lee la regla, W_j la ventana en la que lee u_j y e_j el final de W_j.

**1. Orden.** Al llegar a W_j no se conoce en ella ningún uno. Se lee desde la derecha hasta el primer uno. Por tanto u_j es el uno más a la derecha de W_j, y todo (u_j, e_j] queda conocido y a cero. W_{j+1} no contiene u_j, luego empieza después de u_j. El uno u_{j+1} está en W_{j+1} y no era conocido, así que no está en (u_j, e_j]. Queda

u₁ ≤ e₁ < u₂ ≤ e₂ < … < u_t ≤ e_t ≤ n.

**2. Qué sobra.** Sea Z el conjunto de posiciones cubiertas por ventanas todo ceros. Todo certificado contiene Z. También contiene un uno de cada W_j. Esos unos son distintos: los de W_j son ≤ u_j y W_{j+1} empieza después de u_j. Así C ≥ |Z| + t. Al terminar, la regla ha leído todo Z, y Z junto con los t unos decide todas las ventanas. Luego C = |Z| + t, y **el desperdicio es el número de ceros leídos fuera de Z**.

**3. Dónde están.** Un cero sobrante se leyó en una ventana positiva, es decir, en algún W_j y a la derecha de u_j. Sea S_j el conjunto de los leídos en W_j. Entonces S_j ⊆ (u_j, e_j] y |S_j| ≤ w−1, porque W_j contiene además u_j.

**4. Presupuesto compartido: |S_j| + |S_{j+1}| ≤ w−1.** Si S_j = ∅, es el punto 3. Si S_j ≠ ∅ y j < t, considérese la ventana N = [u_j+1, u_j+w].
- N cabe en la cadena: si no, toda ventana posterior a W_j contendría u_j y no habría u_{j+1}.
- N no es toda ceros: contiene (u_j, e_j], porque e_j ≤ u_j+w−1, y entonces S_j ⊆ Z, imposible.
- Las ventanas entre W_j y N contienen u_j: no se lee nada en ellas. En N no se conoce ningún uno. Luego W_{j+1} = N y e_{j+1} = u_j+w.

Entonces |S_j| + |S_{j+1}| ≤ (e_j − u_j) + (u_j + w − u_{j+1}) = w − (u_{j+1} − e_j) ≤ w−1.

**5. Recuento.** Sea j₁ el primer índice con S_j ≠ ∅; j₂ el primero no vacío con j₂ ≥ j₁+2; y así hasta j_J. Cada S no vacío está en una pareja {j_i, j_i+1}. Por el punto 4, el desperdicio es ≤ J(w−1).

Además e_{j₁} ≥ w. Y si j = j_i, W_{j+2} empieza después de u_{j+1} ≥ e_j+1, o sea en e_j+2 o más, y termina en e_j+w+1 o más. Luego e_{j_{i+1}} ≥ e_{j_i} + w+1. Sumando:

w + (J−1)(w+1) ≤ e_{j_J} ≤ n, es decir, J ≤ ⌊(n+1)/(w+1)⌋. ∎

## La regla la alcanza — DEMOSTRADO
Sea x_i = 1 si i deja resto 0 o 1 al dividir por w+1, y 0 si no: 1 0^(w−1) 1 | 1 0^(w−1) 1 | …

- En [1, w] se leen w−1 ceros y el uno de la posición 1.
- La ventana [2, w+1] se decide leyendo solo w+1.
- Las ventanas hasta la que empieza en w+1 contienen ese uno. En [w+2, 2w+1] se repite el ciclo.

No hay ventanas todo ceros, así que cada ciclo desperdicia w−1. El ciclo J lo hace en la ventana que acaba en J(w+1)−1, que cabe si J ≤ (n+1)/(w+1). ∎

## Ningún algoritmo determinista exacto lo mejora — DEMOSTRADO
Sea J = ⌊(n+1)/(w+1)⌋. Los *bloques* son I_j = [(j−1)(w+1)+1, (j−1)(w+1)+w], j = 1…J, y caben. Las demás posiciones son *fijas*. El adversario contesta 1 en las fijas. En un bloque contesta 0, salvo en su última posición sin leer, donde contesta 1.

- Toda ventana que no sea un bloque contiene una posición fija: entre bloques hay una sola fija, y w posiciones seguidas sin ninguna son un bloque entero.
- Luego ninguna ventana llega a tener w ceros conocidos. Al parar, todas han de tener un uno conocido: si a una le faltara, rellenarla con unos o con ceros daría respuestas distintas.
- La ventana I_j solo tiene un uno conocido cuando se ha leído entera: w−1 ceros.
- Para cualquier cadena compatible, los unos leídos forman un certificado. Luego Q−C ≥ ceros leídos ≥ J(w−1). ∎

Como R ≤ G, queda R = G. ∎

## Por qué cambian los bordes
- **Qué se conserva (DEDUCIDO de la prueba anterior).** Los pasos 1 a 3 de «ventanas/DEMOSTRACION.md» no usan k ≥ 2. Su cota superior vale en los bordes, pero no se alcanza.
- **Qué se rompe.** La cadena extrema del paso 4 usa k ≥ 2 de forma expresa. En el adversario del paso 7, las dos ventanas extremas tienen k−1 unos fijos y en el centro hacen falta k−2 posiciones fijas. Con k = 1 serían 0 y −1: no existe. Si se pone un solo uno fijo dentro de una ventana extrema, ya queda decidida.
- **En la regla.** El punto 4 lo dice con números: los ceros sobrantes de una lectura se descuentan de los de la siguiente. Para volver a gastar hacen falta w+1 posiciones completas.
- **Efecto visible.** G deja de crecer poco a poco: sube de golpe w−1 cuando n+1 llega a un múltiplo de w+1. Por eso el borde puede ser más barato que su vecino. Con n = 11 y w = 6 sale 5 para k = 1 y 7 para k = 2.
- **Lo que no cambia.** El ritmo a la larga es d/(w+1) por posición en todos los umbrales: (w−1)/(w+1) en los bordes. La diferencia con la fórmula vieja no crece con n.

## Pruebas — MEDIDO
«bordes.c» no usa la demostración ni el certificado voraz. Calcula por fuerza bruta el certificado mínimo de cada cadena, la regla sobre las 2ⁿ cadenas y el valor exacto del juego sobre los 3ⁿ estados.

- Todos los anchos con n de 1 a 13: **169 casos de borde y 66 de control, 0 fallos**, tanto para la regla como para el óptimo.
- La fórmula general falla en 46 de los 169 casos de borde, justo los que tienen r ≥ 3.
- Resultados: «r1_11.txt» y «r12_13.txt». Unos 12 segundos de cálculo.

El caso k = 2 se incluye como control de la fórmula general. Las 26 diferencias hasta n = 11 cuadran en número con los «26 de 90» de «revision_ventanas/REVISION.md», aunque no he comprobado que sean los mismos casos.

## Antecedentes
- **CONOCIDO:** con una sola ventana (n = w) es el O de w bits: hay que leer los w en el peor caso y el certificado es 1, luego w−1.
- El certificado mínimo para alertas O por ventanas ya figuraba en la investigación propia (XXVI).
- Dos búsquedas web no dieron esta fórmula. Solo vi resultados del buscador, no leí los artículos. Lo más cercano es k-de-n con una sola función ([ejemplo](https://arxiv.org/abs/2603.23705)). No prueba que sea nueva; la demostración es elemental.

## Qué queda abierto
- Algoritmos que eligen al azar: el adversario de aquí no los cubre.
- Desperdicio medio, costes distintos por posición y lecturas con error.
- Lectura de la prueba por una persona ajena o un verificador formal.
