> Copia corregida por la auditoría 25. El original no se ha tocado. Cambios: bordes, Teorema 3, alcance y procedencia de las comprobaciones. Los Pasos 1 a 7 están igual.

# Fórmula de ventanas: demostración para cualquier ancho y prueba de que es lo mejor posible (23-12-2026)

## Enunciado
Hay n bits x₁…xₙ, un ancho w ≤ n y un umbral k con 1 < k < w. De cada ventana de w posiciones seguidas hay que saber si tiene al menos k unos. Una ventana queda decidida cuando se conocen k unos (**positiva**) o m = w−k+1 ceros (**negativa**).

**Regla de la derecha.** Se recorren las ventanas de izquierda a derecha. Mientras la actual no esté decidida, se lee su posición sin leer más a la derecha.

Sea Q el número de lecturas, C el certificado mínimo (los menos bits de x que deciden todas las ventanas) y G(n) el máximo de Q−C sobre todas las cadenas. Sea d = max(k,m)−1 y n−w = q(w+1)+r con 0 ≤ r ≤ w.

> **Teorema 1.** G(n) = d(1+q) + min(d, max(0, r−2)).
>
> **Teorema 2.** Ningún algoritmo determinista que acierte siempre tiene un peor exceso menor. Si R(n) es el mejor posible, R(n) = G(n).

> **Teorema 3 (leerlo todo).** Leer los n bits tiene un peor exceso L(n) = cd + min(d, ρ), con n = cw + ρ y 0 ≤ ρ < w. Con w ≤ n < 2w es, como mucho, 2 más que el óptimo. Con n grande, L/G tiende a (w+1)/w.

**Bordes.** Con k = 1 o k = w el Teorema 1 no vale: el valor es d(1+q), sin el segundo sumando ([prueba](../../nucleo_comun/investigacion/ventanas_bordes/INFORME.md)).

Al cambiar ceros por unos se intercambian k y m. Por eso se puede suponer 2 ≤ k ≤ m. Entonces d = m−1 y w = k+d.

*Ganador* de una ventana: el valor que la decide (uno si es positiva, cero si es negativa). Su *necesidad* es k o m, según el caso. *Conocido* = leído hasta ese momento.

## Paso 1. Qué lecturas sobran
**Certificado voraz T.** Ventana a ventana, se añaden los ganadores aún no elegidos más a la derecha hasta cubrir la necesidad. Unos y ceros se tratan por separado.

Es mínimo, |T| = C. Sea O un certificado mínimo que contiene lo elegido hasta ahora, T₀, y sea t el siguiente que elige T, en la ventana V. Si t no está en O, como T₀ no cubre V, O tiene en V otro ganador o fuera de T₀, y o < t. Se cambia o por t. Las ventanas anteriores de ese valor ya las cubre T₀, y las posteriores que contienen o contienen también t. Repitiendo, O acaba siendo T.

**Lema 1.** Tras procesar una ventana V, todos sus ganadores conocidos están en T, y todo lo que hay en T se ha leído.

*Prueba*, por inducción en las ventanas.
- *Primera ventana.* Se lee desde la derecha hasta conocer justo los ganadores necesarios. Son los de más a la derecha: los que elige T.
- *La anterior tiene el mismo ganador.* Los ganadores conocidos de V que ya se conocían estaban en la anterior, luego están en T. Los no elegidos de V son, pues, los no leídos. Si la ventana ya está decidida, no se lee ni se elige nada. Si no, se lee desde la derecha hasta cubrir la necesidad: se descubren justo los ganadores no leídos más a la derecha, los mismos que elige T.
- *La anterior tiene el otro ganador.* Digamos que era negativa y V es positiva (el otro caso es igual). La anterior tenía al menos m ceros conocidos y V tiene como mucho m−1 ceros. Solo se pierde una posición, así que V tiene exactamente m−1 ceros, todos conocidos, y las otras k posiciones son unos. V solo se decide al conocer los k. Todos hacen falta y todos los elige T. ∎

Por tanto **Q − C es el número de posiciones leídas que no están en T**. Las llamamos *sobrantes*.

**Consecuencia.** Si en una ventana se lee algo, la última posición leída en ella está en T, porque es la que la decide y, por tanto, un ganador conocido.

## Paso 2. Lema clave
**Lema 2.** Entre w+1 posiciones seguidas hay como mucho d sobrantes.

*Prueba.* Sea B = [i, i+w] y supongamos que tiene al menos d+1 = m sobrantes. Como |B| = k+m, quedan como mucho k posiciones no sobrantes. Las ventanas V₁ = [i, i+w−1] y V₂ = [i+1, i+w] contienen cada una al menos min(k,m) = k elementos de T. Luego:
- B tiene exactamente k elementos de T, y todas las demás posiciones son sobrantes;
- esos k están en V₁ y también en V₂, así que la posición i+w es sobrante;
- al terminar V₁, T ya tiene en V₁ tantos elementos como su necesidad, que es al menos k. En B solo hay k elementos de T, luego son esos y ya estaban elegidos. Por el Lema 1, ya estaban leídos.

La posición i+w se leyó en alguna ventana V' que la contiene, posterior a V₁. La última posición p leída en V' está en T, así que p ≠ i+w. Se lee de derecha a izquierda, luego p < i+w. Además V' empieza en i+1 o después, así que p ∈ B. Entonces p es uno de los k elementos de T de B, pero se ha leído después de V₁. Contradicción. ∎

## Paso 3. Cota superior
Se escribe n = c(w+1) + ρ con 0 ≤ ρ ≤ w. Se separan las ρ primeras posiciones y c bloques de w+1. Por el Lema 2, los bloques aportan como mucho cd.

Las ρ primeras aportan como mucho min(d, max(0, ρ−1)):
- Como mucho d, por el Lema 2 si n > w, y porque la única ventana tiene al menos k elementos de T si n = w.
- No todas son sobrantes. La posición 1 solo está en la primera ventana; si se lee, es la última que se lee ahí y está en T.

Queda G(n) ≤ cd + min(d, max(0, ρ−1)). Es la fórmula: si r ≥ 1, entonces c = q+1 y ρ = r−1; si r = 0, entonces c = q y ρ = w, y min(d, w−1) = d. ∎

## Paso 4. La cota se alcanza
**Al alargar la cadena, G no baja.** Se añade a x el bit que hace que la ventana nueva tenga los mismos unos que la anterior: el mismo valor que la posición que sale. Lo leído y elegido en las ventanas anteriores no cambia. La nueva tiene el mismo ganador que la anterior, y en ese caso (segundo punto de la prueba del Lema 1) solo entran en T posiciones recién leídas. Q−C no baja.

**n = w.** La cadena 1ᵏ0ᵈ obliga a leerlo todo: sobran d.

**n = c(w+1) + ρ con c ≥ 1 y 1 ≤ ρ ≤ d+1.** Se toma

> x = 1 0^(ρ−1) · Bᶜ, con B = 1^(k−1) 0^(d−ρ+1) 1 1 0^(ρ−1).

B mide w+1 y tiene k+1 unos y d ceros. x es el final de una cadena de periodo w+1. Cada ventana deja fuera una posición del periodo, la equivalente a la anterior a su comienzo. Tiene k unos si esa posición es un uno y k+1 si es un cero. Todas son positivas.

*Se lee todo.* Diremos que la ventana que empieza en s es *completa* si, tras procesarla, está leído todo hasta su final y x₍ₛ₋₁₎ = 1 (en la prolongación periódica). Entonces tiene exactamente k unos.
- La primera es completa: x₀ = 1, x₁ = 1 y tiene k unos, luego se lee entera.
- Si la de s es completa, sean z ≥ 0 los ceros seguidos que empiezan en s. Las z ventanas siguientes conservan los k unos conocidos y no se lee nada. En la de comienzo s+z+1 se conocen k−1 unos y faltan las posiciones s+w,…,s+w+z. Por el periodo valen lo mismo que s−1,…,s+z−1: un uno y luego z ceros. Desde la derecha se leen los z ceros y por fin el uno. Está todo leído y x₍ₛ₊z₎ = 1, luego también es completa.
- Así son completas todas las ventanas con x₍ₛ₋₁₎ = 1, porque s+z+1 es el siguiente comienzo de ese tipo. La última empieza en n−w+1 y x₍ₙ₋w₎ = x₍ₙ₊₁₎ = 1, el primer bit del B siguiente (aquí se usa k ≥ 2).

Todas son positivas, así que T solo tiene unos y sobran todos los ceros: cd + ρ−1.

Para los demás n basta con que G no baja. Entre ρ = d+1 y ρ = w la fórmula es constante, y también al pasar a ρ = 0 y ρ = 1 del bloque siguiente. ∎

# Segunda parte: ningún algoritmo lo hace mejor

Se construye un adversario: contesta a cada lectura de modo que cualquier algoritmo acabe con un exceso de al menos f(n) = d(1+q) + min(d, max(0, r−2)). Se sigue suponiendo 2 ≤ k ≤ m, con d = m−1 = w−k. En esta parte las posiciones se cuentan desde 0.

**Lema 3 (basta contar ceros).** Si el adversario contesta de forma que ninguna ventana llega a tener más de d ceros conocidos, el exceso es al menos el número de ceros leídos.

*Prueba.* El algoritmo solo puede parar cuando todas las ventanas están decididas: si en una se conocen menos de k unos y como mucho d ceros, rellenar con unos la hace positiva y rellenar con ceros, negativa. Al parar se toma cualquier cadena x compatible con las respuestas. Como el algoritmo es determinista, con x hace exactamente esas lecturas. Como ninguna tiene d+1 ceros conocidos, todas tienen k unos conocidos. Los unos leídos forman entonces un certificado, así que C ≤ unos leídos y Q − C ≥ ceros leídos. ∎

## Paso 5. Bloques
Un *bloque* son d+1 posiciones libres seguidas. Entre dos bloques seguidos hay k posiciones *fijas*, donde siempre se contesta 1. El bloque j empieza en (j−1)(w+1). En un bloque se contesta **0 si toda ventana que contiene esa posición tiene menos de d ceros conocidos, y 1 si no**.

**Lema 4.** Supongamos que las k posiciones a cada lado del bloque I son fijas o se salen de la cadena, y que hay una ventana que contiene I y otras k−1 posiciones fijas. Entonces el algoritmo lee al menos d ceros en I.

*Prueba.* Una ventana que toca I sin contenerlo se sale por un solo lado, y al menos k posiciones. Contiene, pues, k fijas y como mucho d libres. Si a una posición p de I se le contesta 1, alguna ventana W que la contiene tiene ya d ceros conocidos. Como p no estaba leída, W tiene al menos d+1 libres, luego contiene I. Sus otras k−1 posiciones son fijas, así que esos d ceros están en I. La ventana del enunciado solo puede decidirse con k unos y solo tiene k−1 fijas: necesita un uno de I. ∎

Ninguna ventana pasa de d ceros: las que contienen un bloque, por la regla; las demás, porque tienen como mucho d libres.

## Paso 6. Casos r ≤ 2 y r ≥ d+2
Se ponen J bloques: J = q+1 si r ≤ 2 y J = q+2 si r ≥ d+2. Lo que sobra al final es fijo. Caben si J(w+1) − k ≤ n = (q+1)(w+1) − 1 + r. Con J = q+1 se cumple siempre; con J = q+2 equivale a r ≥ d+2. La ventana que pide el Lema 4 es la que termina donde termina el bloque, y la primera de la cadena para el primer bloque. El exceso es al menos Jd = f(n).

## Paso 7. Caso r = t+2 con 1 ≤ t ≤ d−1
Se ponen q bloques, cada uno seguido de k fijas. Quedan w+2+t posiciones, que se reparten así (contando desde donde empieza este tramo):

| Posiciones | Qué son |
|---|---|
| 0 … t | A′: t+1 libres |
| t+1 | fija |
| t+2 … w−1 | d−t libres (M) y k−2 fijas |
| w | fija |
| w+1 … w+1+t | D′: t+1 libres |

La ventana que empieza en 0 tiene k−1 fijas y las libres A = A′ ∪ M. La que empieza en t+2 tiene k−1 fijas y las libres D = D′ ∪ M. Cada una tiene d+1 libres. Las intermedias contienen t+1, el centro y w: k fijas y d libres.

Un lado, A o D, está *resuelto* cuando ya se conoce un uno en él. Se contesta así:
1. *Ninguno resuelto.* En M, 0. En A′, 0 si A′ tiene menos de t ceros conocidos; si no, 1. En D′, lo mismo con D′.
2. *Solo uno resuelto.* En el otro lado, 0 si ese lado tiene menos de d ceros conocidos; si no, 1. No hace falta decir más: el uno del lado resuelto sale en la última posición sin leer de A′ (o D′), que ya está leído entero.
3. *Los dos resueltos, y siempre en las fijas:* 1.

*Ninguna ventana pasa de d ceros.* En la fase 1 cada lado tiene como mucho t + (d−t) = d. En la fase 2, el lado pendiente está limitado por la regla y el resuelto tiene como mucho t + |M| = d. Las intermedias tienen d libres. Las que empiezan en las k fijas anteriores solo tienen libres de A. Las que empiezan antes y llegan a tocar el tramo contienen esas k fijas enteras, luego tienen como mucho d libres y nunca provocan un 1 en un bloque. Las que no tocan el tramo son las del Paso 5. Para cada uno de los q bloques, la ventana que pide el Lema 4 es la que empieza donde empieza el bloque, porque le siguen k fijas.

*Recuento.* Las dos ventanas extremas necesitan un uno de A y otro de D. El primero sale en A′ o en D′, digamos en A′, cuando A′ ya tiene t ceros. Después, D solo recibe un uno cuando tiene d ceros. A′ y D no comparten posiciones: son al menos t+d ceros. Los bloques aportan qd. En total, d(q+1) + t = f(n). ∎

Los casos cubren todos los r. Con el Teorema 1, **R(n) = G(n) para todo n, todo w y todo umbral intermedio**.

## Paso 8. Leerlo todo (Teorema 3)
*Cota.* Un certificado tiene al menos k posiciones en cada ventana, luego deja fuera como mucho w−k = d. Las n posiciones se cubren con c ventanas y ρ posiciones sueltas, que caben en otra ventana. Quedan fuera como mucho cd + min(d, ρ).

*Se alcanza.* Se ponen ceros en las d primeras posiciones de cada periodo w y unos en el resto. Toda ventana tiene justo k unos, así que hacen falta todos los unos. Los ceros son cd + min(d, ρ).

*Comparación.* Si w ≤ n < 2w y ρ = n−w, entonces L = d + min(d, ρ) y G = d + min(d, max(0, ρ−2)). ∎

El caso ρ = 0 ya estaba en [ventanas_ruido](../../nucleo_comun/investigacion/ventanas_ruido/INFORME.md), Teorema 4.

## Qué dice y qué no dice
- **Lo más importante para usarlo:** ser óptimo en este criterio apenas distingue de leerlo todo. Con w = 17, k = 9 y n = 128, el óptimo es 57 y leerlo todo da 64. Con una sola ventana empatan. El ahorro de la regla está en las cadenas fáciles y hay que medirlo aparte.
- **Demostrado:** el peor exceso de la regla de la derecha y que ningún algoritmo determinista exacto lo mejora.
- **No dice** que la regla sea la mejor en promedio, ni frente a algoritmos que eligen al azar, ni en número total de lecturas. Es el peor *exceso* sobre el certificado de cada cadena.
- Supone bits exactos y el mismo coste por lectura.

## Cómo se ha revisado
- **Teorema 1:** dos revisiones separadas, hechas por agentes míos, lo dan por correcto. Pidieron cuatro aclaraciones de redacción, ya incluidas. Las comprobaciones por ordenador no dan ningún fallo.
- **Teorema 2:** la prueba la encontró un agente. La he seguido línea a línea y he programado el adversario desde cero ([programa](../../ventanas/optima.cpp)): fuerza la fórmula en los 203 casos con k ≤ m hasta n = 14. Después, otro agente con el encargo de tumbarla no encontró ningún hueco; sus retoques de redacción ya están incluidos. Dijo haber jugado 1,8 millones de partidas con cadenas de hasta 63 posiciones, sin fallos; ese programa no está guardado en la carpeta, así que la cifra no se puede repetir.
- **Juegos exactos:** otro programa calcula el mejor algoritmo posible y da la fórmula en los 680 casos hasta n = 17 ([tablas](../../ventanas/exactos)). No usa la fórmula ni el adversario, pero **sí el certificado voraz del Paso 1**. La auditoría 25 ha comparado ese certificado con otro método en todas las cadenas de 3 a 17 bits: coinciden siempre. Las tablas de n ≤ 15 tienen otro formato y no se guardó qué programa las escribió; los 455 casos se han recalculado con `sweep.cpp` y salen iguales.
- **Falta** que la lea un matemático de fuera. Tampoco está escrita en un verificador formal.

## Antecedentes
Dos búsquedas no han encontrado la fórmula, el Lema 2 ni un teorema que los contenga. Eso no prueba que sean nuevos. Lo que sí existe y hay que citar:
- El marco «lecturas frente al certificado de cada entrada»: [Charikar y otros, 2000](https://www.cs.princeton.edu/courses/archive/spr04/cos598B/bib/CharikarFGKRS.pdf) y [Liu y Mande, 2023](https://arxiv.org/abs/2309.15026). Usan el cociente, no la diferencia.
- El caso de una sola ventana (n = w), que se deduce de [Cicalese y otros, 2010](https://arxiv.org/abs/1006.4136). **No es nuestro.**
- Varios umbrales a la vez sobre los mismos bits: [Deshpande y otros, 2013](https://arxiv.org/abs/1303.0726). Incluye nuestro problema, pero solo da un factor sobre el coste medio.
- Excesos aditivos con un solo umbral: [Gupta y otros, 2011](https://arxiv.org/abs/1108.5525) y [Yu y otros, 2026](https://arxiv.org/abs/2610.10829), el más parecido en forma.
