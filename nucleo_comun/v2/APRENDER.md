# Versión 2: aprender y certificar (23-12-2026)

Archivos: [nucleo2.py](nucleo2.py) (el núcleo), [banco2.py](banco2.py) (rivales y reparto), [desarrollo2.py](desarrollo2.py) (medidas y pruebas), [desarrollo.jsonl](desarrollo.jsonl) (todo lo medido, según salió). Ejecutar y avisar de cambios no están aquí.

## Resultado en una pantalla

Solo mitad de desarrollo. **No confirma nada**: los rasgos, los rivales y el propio diseño se hicieron mirando estos casos. Seis semillas por aplicación que no intervinieron en el diseño (20 a 25), `nucleo2.py` congelado antes (SHA-256 `9adcbfb47c…`). Todos ajustan con los mismos casos (70 %) y se juzgan con los mismos (30 %). Cada rival recibe todo el margen del 5 % para él solo.

| | Votos | Documentos | Selector |
|---|---:|---:|---:|
| Referencia | 51,43 votos | 1.125,9 tokens | 1.135,3 tokens |
| **Versión 2** | **2,467** | **755,4** | **437,1** |
| Versión 1 | 3,162 | 847,8 | 645,0 |
| Mejor regla sencilla | 3,220 (ventaja de m votos) | 773,8 (enlace con umbral) | 455,4 (un tamaño para todas) |
| Regla de dos rasgos del competidor | 2,653 | — | — |
| D1 del competidor (árboles potenciados) | — | **692,6** | 772,0 |
| v2 / v1 | 0,780 (gana 5, pierde 1) | 0,891 (gana 5, empata 1) | 0,678 (gana 4, pierde 2) |
| v2 / mejor regla sencilla | 0,766 (gana 6) | 0,976 (gana 2, pierde 1, empata 3) | 0,960 (gana 3, pierde 3) |
| v2 / mejor rival de todos | 0,930 frente a dos rasgos (gana 3, pierde 1, empata 2) | **1,091 frente a D1 (gana 1, pierde 5)** | 0,960 |
| Fallos de v2 al juzgar (prometido) | 0,70 % (1 %) | 1,17 % (2 %) | 1,27 % (2 %) |
| Suelo certificado de coste (cualquier política / las que solo miran rasgos) | 0,87 / 1,60 | 306 / 315 | 278 / 277 |

«Gana» y «pierde» cuentan semillas con el intervalo del 95 % del cociente emparejado entero a un lado de 1. Los cocientes son de costes medios.

- **Gana** a la versión 1 en las tres (22 %, 11 % y 32 % menos) y a la ventaja de m votos (23 % menos).
- **Empata** con *enlace con umbral* (2,4 % menos, sin claridad) y con *un tamaño para todas* (4,0 % menos; tres semillas ganadas por un 2-12 % y tres perdidas por un 0,3-1,3 %).
- **Pierde** en documentos frente a D1 del competidor: gasta un 9,1 % más. En las seis semillas anteriores (10 a 15) perdió por un 14,0 %.
- Con el criterio de la versión 2 («en ninguna gasta más de un 3 % extra»), documentos **no lo cumpliría** frente a D1.

## Qué hace `aprende()`

Cada candidata es una **sucesión** de políticas ordenada de la más segura a la más barata. Se recorre en ese orden y se corta en el primer suspenso. Hay tres escalones, según cuántos datos mira cada sucesión antes de probarse:

| Escalón | Qué sucesiones | Con qué casos se eligen | Con qué casos se prueban | Margen |
|---|---|---|---|---|
| 1. Fijas | Todas las reglas de un rasgo (acción, rasgo, signo) y las propuestas por quien escribe el adaptador | Ninguno | **Todos** | 1/4 |
| 2. Elegidas | La mejor regla de un rasgo y, si promete más, la mejor de dos rasgos | Primer 20 % | El 80 % restante | 3/8 |
| 3. Aprendida | Parada óptima hacia atrás con árboles potenciados, y la mixta (la regla elegida, con los empates deshechos por lo aprendido) | Primer 40 % | El 60 % restante | 3/8 |

Sale la más barata de las aceptadas, con el coste medido en el 60 % final. Si no hay ninguna, la referencia.

**Reparto del margen, fijado antes de ver datos** (`REPARTO` y `PARTES` en el código):
- Escalón 1: a partes iguales entre rasgos y signos; la acción habitual se lleva la mitad más su parte. Si hay propuestas, la mitad es para ellas.
- Escalón 2: entero para la regla de un rasgo, o a medias con la de dos si se probó.
- Escalón 3: a medias entre aprendida y mixta, o entero para la aprendida si no hay mixta.
- En los escalones 2 y 3 el reparto depende solo de los casos que eligen, nunca de los que prueban.

**Familias.** Ninguna usa nada propio de una aplicación.
- *Sorteo.* Cada caso lleva un número al azar entre 0 y 1, el mismo en todos sus pasos. Deshace los empates de toda regla. Con un rasgo de pocos valores (ventaja 2 o 3, dos tamaños vecinos) permite quedarse a medias entre dos umbrales y gastar el riesgo que sobra.
- *Un rasgo:* se para cuando (signo·rasgo, sorteo) ≥ (umbral, s).
- *Dos rasgos, «umbral de un rasgo según otro»:* se para cuando (signo·A, signo·B, sorteo) ≥ (a, b, s) en orden lexicográfico. Es decir: umbral *a* para A si B ≥ *b*, y el valor siguiente de A si no. «Dos votos de ventaja si nadie discrepa, tres si alguien discrepa» es un punto de esta familia.
- *Aprendida:* p(x) es la probabilidad de fallar si se para en x; c(x), el coste previsto de seguir, ajustado hacia atrás para un precio del fallo. Se para cuando (c(x)/p(x), sorteo) ≥ (umbral, s). El umbral lo fija la prueba, no el ajuste.
- *Mixta:* la regla de un rasgo elegida, con c(x)/p(x) como segundo rasgo.

La política es un diccionario JSON. Los árboles se guardan como listas y se evalúan sin scikit-learn.

## Garantías

### Teorema 1. Orden fijo sobre cualquier sucesión, con umbrales sacados de los datos [DEMOSTRADO]
**Hipótesis.** W₁…W_m independientes y de la misma ley; cada W es un caso con su sorteo. Una colección numerable de políticas π_u, con los índices u totalmente ordenados, fijada sin mirar esos m casos. F_i(u) ∈ {0,1} es el fallo de π_u en W_i, N(u) = ΣF_i(u) y R(u) = E F(u). k cumple P(Bin(m, r) ≤ k) ≤ d.

**Enunciado.** Si se acepta u solo cuando N(u′) ≤ k para **todo** u′ ≥ u, entonces P(se acepta algún u con R(u) > r) ≤ d.

**Demostración.** Sea B el conjunto de índices con R(u) > r; si está vacío no hay nada que probar. Para u en B, sea E_u = {N(u′) ≤ k para todo u′ ≥ u}. Se cumple E_u ⊂ {N(u) ≤ k}, y E_u crece con u, porque un índice mayor impone menos condiciones. El suceso «se acepta alguno malo» es la unión de los E_u con u en B. Como B es numerable, tiene máximo o una sucesión creciente u₁ < u₂ < … que supera a cualquiera de sus elementos, y la unión es el límite creciente de los E_{u_j}. Cada N(u_j) es Bin(m, R(u_j)) con R(u_j) > r, y la cola inferior de la binomial decrece con su probabilidad: P(E_{u_j}) ≤ P(Bin(m, r) ≤ k) ≤ d. El límite hereda la cota. ∎

**Notas.**
- No pide que el fallo sea monótono ni continuo. Vale para claves compuestas, para el sorteo y para la puntuación aprendida.
- En el programa los índices son tuplas de números de máquina: un conjunto finito. N(u) solo cambia en los valores presentes en los datos, así que comprobarlo ahí equivale a comprobarlo en todos. Por eso los umbrales salen de los propios datos sin coste.
- Es el Teorema 1 de [investigacion/nucleo_menosdatos/INFORME.md](../investigacion/nucleo_menosdatos/INFORME.md) con otra demostración. Allí están la enumeración exacta y el contraejemplo de saltarse umbrales.
- `k_max` y `cota` son exactos y equivalentes (fallos ≤ k_max ⇔ cota ≤ r). [MEDIDO] contra scipy, error máximo 1,6·10⁻¹² hasta un millón de casos.

### Teorema 2. Garantía de `aprende()` [DEMOSTRADO]
**Hipótesis.**
1. Los casos son independientes, del mismo origen que los futuros, sin copias ni grupos.
2. Adaptador, rasgos, propuestas, `REPARTO`, `PARTES` y semilla se fijan antes de mirar los casos. No se repite con varias semillas para elegir.
3. Al ejecutar, cada caso nuevo recibe un sorteo uniforme e independiente del caso.
4. La referencia no falla (es la definición de fallo del contrato).

**Enunciado.** P(la política devuelta tiene riesgo real > r) ≤ delta.

**Demostración.**
- *Escalón 1.* Cada familia es una sucesión fijada sin datos y probada con los n casos. Sus márgenes suman delta/4. Por el Teorema 1 y la suma de probabilidades, acepta alguna mala con probabilidad ≤ delta/4.
- *Escalón 2.* Se condiciona al primer 20 % (elegido por una permutación que no mira los casos). Las sucesiones elegidas y su reparto son funciones de esa parte. El 80 % restante sigue siendo una muestra independiente, y se le aplica el Teorema 1. Los márgenes suman 3·delta/8; al promediar sobre la parte que elige, la cota se conserva.
- *Escalón 3.* Igual, condicionando al primer 40 %, que contiene al 20 %: modelo, precio elegido y regla de la mixta son funciones de esa parte. Márgenes: 3·delta/8.
- La suma da delta. Fuera de ese suceso todas las aceptadas cumplen, y la devuelta es una de ellas o la referencia. Elegir la más barata no añade riesgo. ∎

**Lo que el programa no comprueba.**
- Las hipótesis 1 a 3. En este desarrollo la 2 no se cumple del todo: los rasgos se diseñaron viendo estos casos.
- Un fallo que no sea 0 o 1 se cuenta como 1 si es mayor que 0. Es prudente.
- El número de acciones y de rasgos fija el reparto del escalón 1. Se toman como parte de la aplicación.

### Teorema 3. Suelo certificado, `techo()` [DEMOSTRADO en otro informe]
**Enunciado.** Con probabilidad ≥ 1 − delta, toda política de la clase con riesgo real ≤ r cuesta de media al menos `suelo_certificado`.

**Hipótesis.** Casos independientes del mismo origen; costes ≥ 0; referencia sin fallos y de coste medio finito; el tope M se fija sin mirar los casos que certifican (aquí lo fija el primer 20 %).

**Demostración.** Teorema 1 de [investigacion/nucleo_limite/INFORME.md](../investigacion/nucleo_limite/INFORME.md). Aquí cambia solo el cálculo del mínimo de coste + λ·fallo sobre la clase:
- *Clase «oráculo» (toda política).* El mínimo por caso es mín(g₀, g₁ + λ), con g₀ el coste mínimo de parar sin fallo y g₁ el de parar. Se recorren todas las sucesiones de acciones podando lo que ya cuesta g₀ o más; con costes ≥ 0 la poda no pierde nada. `recorrido_entero` dice si se llegó a todo.
- *Clase «rasgos»* (repetir una acción y parar mirando solo los rasgos vistos). Las historias de rasgos forman un árbol y el mínimo se calcula hacia atrás, exacto.

[MEDIDO] Coincide con el informe citado: votos, oráculo, 0,94 estimado allí y aquí; selector, 319 allí y 325 aquí, con más casos.

### Modo exacto
No hay riesgo que probar: por contrato solo se puede parar cuando el resultado es seguro. Se elige la acción con menos coste por unidad. No hay garantía sobre el coste futuro.

### Riesgo, medido
- Moneda de prueba, riesgo prometido 5 %, riesgo real medido con casos nuevos: **1 de 40 aprendizajes** por encima, con un 5,2 % medido en 8.000 casos (ahí la medida baila ±0,5 puntos). En los otros 39 el máximo es 4,99 %. La media de los 40 es 3,3 %. La garantía admite hasta un 5 % de aprendizajes malos.
- Desarrollo, semillas 20 a 25: la tasa media al juzgar queda por debajo de lo prometido en las tres. Dos semillas de 18 la superan: votos 1,17 % y documentos 2,54 %. Con 1.544 y 472 casos de juicio eso cabe en el azar (probabilidad de ver tanto o más con el riesgo justo en el límite: 0,29 y 0,24, calculada). No demuestra ni desmiente la garantía.

## Defectos de la versión 1 corregidos
| Defecto | Arreglo | Comprobación |
|---|---|---|
| `cota` se desborda con muchos casos | Suma en logaritmos | Ejemplos del auditor: 0,104049, 0,020933 y 0,209533, iguales a los exactos |
| `exacto=True` ignora `puede_parar` | En modo exacto se para en cuanto `puede_parar` lo permite | Moneda de 15 tiradas con dos acciones: 9,99 frente a 15,00 de la referencia, 0 fallos |
| Celda antigua en raíces sin acciones | Ya no hay celdas; una raíz sin acciones es un recorrido de un paso | Una raíz vacía de cada cuatro: coste 0 en todas ellas; medida paso a paso igual a la de matrices |

Otras comprobaciones (`desarrollo2.py pruebas`): la política pasada por JSON y ejecutada paso a paso da lo mismo que la medida sobre matrices, en las 13 políticas aceptadas del ejemplo y en 15 casos de cada medida real; los árboles guardados dan lo mismo que scikit-learn; al ejecutar no se mira la respuesta.

## Por qué gana, empata o pierde

**Votos (gana).** La ventaja fija salta de 3 a 2 votos y deja riesgo sin gastar. El sorteo y el segundo rasgo recorren ese hueco. La versión 2 eligió la mixta en 5 semillas y una regla de dos rasgos en la otra. La regla del competidor (15 reglas a mano, todo el margen, todos los casos) gana cuando le pasa «2 y 3» o «2 y 4» y pierde cuando cae a «2 y 5» o «3 y 3»: en las semillas 10 a 15 quedó un 4,0 % por delante; en las 20 a 25, un 7,0 % por detrás. Mi familia de dos rasgos no contiene «2 y 4» (umbrales separados dos pasos).

**Documentos (empata con la regla, pierde con D1).** El rasgo que mejor separa es continuo: ahí un segundo rasgo no añade nada, y decide lo aprendido (4 semillas de 6). D1 gana, creo, por tres razones [DEDUCIDO; no las he separado con medidas]:
1. Tiene todo el margen: admite 5 fallos de 550 (0,91 %). Mi sucesión aprendida admite 5 de 661 (0,76 %), porque comparte el margen. En documentos el coste baja deprisa con cada fallo admitido.
2. Entrena con 550 casos y yo con 440.
3. Reajusta el coste de seguir para cada precio; yo uso un solo precio y muevo el umbral.

Probé dos sucesiones más parecidas a D1 (semillas 10 a 15, ya gastadas). La mejor bajaba documentos cerca de un 5 % y las dos empeoraban selector; la que medí en votos también empeoraba. No las adopté.

**Selector (empata).** Entre el cuarto y el quinto tamaño de la escala hay un salto de riesgo. La regla fija certifica el cuarto (más barato) en cuatro semillas y el quinto en dos. La versión 2 se queda entre los dos: gana un 10-12 % cuando el rival cae en el quinto, y queda entre un 2 % por debajo y un 1,3 % por encima cuando cae en el cuarto. D1 se hunde aquí (772): en dos semillas no certificó nada y se quedó en la referencia.

**Frente a la versión 1.** Cambian tres cosas a la vez: prueba con más casos (todos, o el 80 %, en vez del 45 %), el sorteo y el aprendiz. No he medido cuánto aporta cada una. Tarda parecido: 7-17 s en votos, 15-38 s en documentos y 3-6 s en selector.

**Con propuesta.** Dar al núcleo la familia propuesta de cada aplicación apenas cambió nada en las semillas 20 a 25: una elección distinta de 18, con un 0,2 % de diferencia en esa semilla.

## Límites y pendiente
- **Dos rondas de diseño.** Diseñé con las semillas 0 y 1, congelé y medí en las 10 a 15 (`308d384667…`). Al ver que D1 ganaba, probé cambios en esas mismas semillas; solo conservé uno (la promesa de las reglas elegidas interpola el tope de fallos en vez de truncarlo). Las semillas 20 a 25 son las únicas limpias de la versión final. Son repartos de los mismos 5.145 y 1.573 casos: no son independientes entre sí.
- **Los rivales tienen ventaja declarada:** cada uno usa todo el margen y su forma se eligió mirando estos datos. Es la vara que pide el criterio.
- **Repartir el margen según lo que promete cada sucesión** (casi todo para una) podría recuperar parte de la distancia a D1. Es válido si la promesa se calcula solo con los casos que eligen. Sin hacer ni medir.
- **Mezclar acciones.** La política aprendida repite una sola acción. La tabla de la versión 1 podía mezclarlas; en sus medidas no dio ahorro.
- **Modo exacto:** solo elige entre acciones fijas.
- **Unidades fuera del modo exacto:** el aprendiz no las optimiza; solo se usan para elegir.
- **El sorteo obliga al ejecutor** a crear cada caso con `nucleo2.raiz(adaptador, caso)`, que sortea. Con un sorteo fijo la garantía no vale.
- **El suelo es flojo.** Dice que queda como mucho un 35 % en votos mirando rasgos (2,47 frente a 1,60), un 36 % en selector y un 60 % en documentos. No dice que sea alcanzable.
- La idf de documentos sigue usando textos del examen (defecto del adaptador, que no toco).
- Cuatro procesos de la prueba de la moneda pasaron del minuto pedido (entre 75 y 95 s de reloj). Reduje los dos últimos.
- `desarrollo.jsonl` guarda también las líneas de diseño, con otros valores de `codigo`.

## Uso y repetición
```python
import nucleo2
politica = nucleo2.aprende(adaptador, casos_resueltos, riesgo=0.01)       # 95 % de confianza por defecto
final = politica.corre(adaptador, nucleo2.raiz(adaptador, caso, conoce=False), conoce=False)
nucleo2.techo(adaptador, casos_resueltos, riesgo=0.01, clase='oraculo')   # o clase='rasgos'
```
Medidas: `desarrollo2.py caminos APP`, luego `v1 APP SEMILLAS` y `v2 APP SEMILLAS`; `resumen` imprime la tabla. Cada línea de `desarrollo.jsonl` lleva en `codigo` la versión de `nucleo2.py` que la produjo; las anteriores a `9adcbfb47c` son de diseño.
