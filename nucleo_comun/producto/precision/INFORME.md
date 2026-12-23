# Precisión adaptativa certificada (23-12-2026)

## Respuesta
**Se puede parar de leer bits con seguridad total, y se puede probar cuánto es lo mínimo. Pero con seguridad total no se gana, en general, al mejor rival que acepta algún error.**

- **Con esto basta (exacto):** se leen los bits del más alto al más bajo y se para cuando los que faltan ya no pueden cambiar la decisión. 0 cambios en 791 casos de examen con umbral.
- **Con menos no se puede (exacto, en dos sentidos):**
  - Si el aparato lee por planos (un bit de todos los datos a la vez), parar así usa el mínimo exacto de planos en cada caso.
  - Si elige bit a bit, no siempre alcanza el mínimo, pero el exceso está acotado caso a caso. En el peor caso ningún método seguro lo mejora.
- **Límite comercial:** en datos de cáncer la garantía absoluta exige al menos 42,5 bits por caso. Una cascada sin garantía usa 23 y cambia 3 de 191 decisiones. Ningún ingenio cierra ese hueco sin aceptar riesgo o suponer algo más de los datos.
- **El criterio práctico previo NO se cumplió** (10 % menos que el mejor rival): se gana un 6 % en un caso sintético y se pierde en los demás.
- Todo son **bits de entrada leídos**, no energía, tiempo ni dinero.

## Problema e hipótesis
S = Σ aᵢxᵢ con n datos y pesos aᵢ ≠ 0 conocidos. Hay que decidir si S ≥ θ. Cada xᵢ tiene p bits y se lee **del más alto al más bajo**; cada bit cuesta 1. Tras leer b bits de xᵢ, lo que falta vale entre 0 y w(b) = 2⁻ᵇ − 2⁻ᵖ. Se admite **cualquier** combinación de los bits no leídos: no se supone nada sobre los datos.

- **Certificado:** un reparto (b₁…bₙ) de bits leídos tras el cual la respuesta ya no puede cambiar. C(x) es el tamaño del menor.
- **Regla voraz:** leer siempre el bit que más reduce la duda, |aᵢ|2^−(b+1). Ese orden no depende de los datos: se fija una vez en fábrica. Para en cuanto el intervalo de S queda a un lado de θ. Q(x) son los bits que lee.
- **Bit útil:** el que acerca a la respuesta verdadera. Si es «sí», un 1 con peso positivo o un 0 con peso negativo; si es «no», al revés.

## Qué está demostrado

**Proposición 1 (suelo de cada caso).** Un método que nunca falla lee al menos C(x) bits en x. *Prueba.* Si para antes, lo leído no es un certificado. Existe entonces otra entrada con los mismos bits leídos y la respuesta contraria, y falla en una de las dos. ∎
C(x) se calcula exactamente con programación dinámica (menor duda para cada total de bits), pero **solo después, conociendo todos los bits**. Sirve para auditar, no para decidir sobre la marcha.

**Proposición 2 (mínimo exacto por planos).** Sea *cualquier* función de los datos, no solo una suma. Si se leen planos completos y se para en el primero en que la función es constante sobre todo lo posible, el número de planos es la mayor profundidad del certificado que la tiene menor. Ningún método seguro llega menos hondo. *Prueba.* Si un certificado tiene profundidad máxima D, leer D bits de todos lo contiene y también certifica. Luego se para en D o antes. Un método seguro termina siempre en un certificado (Prop. 1). ∎
Es sencilla, pero es la garantía de minimalidad más vendible. Exige que la prueba de parada sea exacta. En «gana el mayor de varias sumas» lo es comparando el ganador con cada rival, salvo empates.

**Teorema 1 (exceso por caso).** Sea (bᵢ) un certificado mínimo y eᵢ los bits de xᵢ desde bᵢ+1 hasta el siguiente bit útil, incluido (o hasta el final si no hay más). Entonces **Q(x) ≤ C(x) + Σ eᵢ**.
1. Sea m la distancia de S al umbral, contada del lado de la respuesta. Sea ρᵢ lo que aún aportarían a favor los bits de xᵢ no leídos. Un reparto certifica si y solo si Σ|aᵢ|ρᵢ ≤ m (en «no», <).
2. Sea b'ᵢ = bᵢ + eᵢ. Si hay bit útil en b'ᵢ, entonces ρᵢ(bᵢ) ≥ 2^−b'ᵢ > w(b'ᵢ). Si no lo hay, b'ᵢ = p y w = 0 ≤ ρᵢ(bᵢ).
3. Luego la duda total cumple W(b') = Σ|aᵢ|w(b'ᵢ) ≤ Σ|aᵢ|ρᵢ(bᵢ) ≤ m (estricto en «no», por el paso 1).
4. Dentro de cada dato las reducciones bajan a la mitad en cada bit. Por eso, para cada total t, la voraz tiene la menor duda W posible con t bits.
5. Con t = Σb'ᵢ la voraz tiene duda ≤ W(b') ≤ m, y duda ≤ m siempre basta para decidir. Ya ha parado. ∎

**Corolario.** Si ningún dato tiene más de g bits iguales seguidos, el exceso es como mucho n(g+1).

**Teorema 2 (el peor caso no se mejora).** Para todo método seguro hay una entrada con exceso ≥ (n−1)p, y la voraz alcanza justo ese valor en esa familia. Con sorteo, el exceso medio en alguna entrada es ≥ (n−1)p/2.
*Prueba.* Pesos 1 y θ = 2⁻ᵖ: «¿hay algún 1?». El adversario responde 0 salvo en el último bit que quede. Hasta entonces nadie puede parar, y se leen np. Ese último bit es el p-ésimo de un dato, así que C = p. Con sorteo: se elige al azar qué dato tiene un único 1, en su último bit. Antes de encontrarlo se han leído enteros, de media, al menos (n−1)/2 datos ajenos. Se aplica el principio de Yao. ∎
Consecuencia: **no puede existir** un método exacto que prometa «siempre cerca del mínimo» sin hipótesis sobre los datos.

## Qué se ha medido
Criterio escrito antes: [CRITERIO_PREVIO.md](CRITERIO_PREVIO.md). Programas: `prueba.py`, `despues.py`. Cifras: `resultados.json`, `despues.json`.

**Intento de romper el Teorema 1:** 46.464 casos pequeños, todas las entradas y umbrales de 10 configuraciones. 0 violaciones, 0 decisiones mal, y la cota se alcanza justa en 1.104. En los 791 casos de examen, 0 violaciones.

Bits leídos por caso en el examen (entre paréntesis, decisiones cambiadas):

| | Cáncer, 30 datos × 12 bits | Sintético, 32 pesos iguales × 8 | Sintético, 32 pesos decrecientes × 8 |
|---|---:|---:|---:|
| Leer todo | 360 | 256 | 256 |
| Precisión fija uniforme | 150 (0 de 191) | 224 (1 de 300) | 224 (1 de 300) |
| Presupuesto fijo, orden óptimo | 192 (0) | 245 (1) | 137 (0) |
| **Cascada: barato y, si hay duda, todo** | **23 (3)** | **113,9 (0)** | 52,6 (3) |
| Exacto por planos | 82,9 (0) | 142,8 (0) | 118,1 (0) |
| **Exacto voraz** | 55,7 (0) | 129,0 (0) | **49,2 (0)** |
| *Suelo C de cualquier método exacto* | *42,5* | *95,7* | *36,5* |
| Cota del Teorema 1 | 114,9 | 188,6 | 112,1 |

- Los rivales se ajustaron para 0 cambios en el tramo de ajuste. **Eso no les garantiza 0 en el examen**, y se ve.
- Frente a la cascada: +142 %, +13 % y −6 % de bits. Frente a la precisión fija uniforme: −63 %, −42 % y −78 %.
- La voraz lee un 31-35 % más que el suelo. La cota del teorema es bastante floja en la práctica.
- **Dígitos** (10 clases, 4 planos): exacto 3,01 planos, un 25 % menos que leer todo. Aquí el programa solo mide cuándo se puede parar; que la clase no cambie sale de la demostración, no de un contraste aparte. La precisión fija necesitó los 4. La cascada, añadida **después** de ver los resultados, usa 2,21 y cambia 1 de 599.

## Lo que gasta el propio método
- Orden fijo: no hay que calcularlo ni transmitir qué bit toca.
- La voraz hace una suma y hasta dos comparaciones por bit. En cáncer, unas 56 sumas y 110 comparaciones, frente a 30 multiplicaciones y 30 sumas del cálculo normal. **En un procesador corriente, que lee palabras enteras, probablemente pierde** [DEDUCIDO].
- Por planos son dos comparaciones por plano: unas 6 por caso en cáncer. Es la versión razonable para un circuito.
- En la nube o el móvil solo hay ahorro si los bits se guardan por planos y se pueden dejar de traer.

## Dónde sirve y dónde no
| Encaja [DEDUCIDO, sin probar en aparatos] | No encaja |
|---|---|
| Conversores que obtienen los bits del más alto al más bajo, con una alarma o un umbral detrás | Si el conversor entrega todos los bits a la vez |
| Circuitos bit a bit y memorias por planos | Procesador normal leyendo palabras |
| Búsqueda del más parecido, filtros, elegir la clase ganadora | Salidas que son un número o una imagen que alguien usará entera |
| Decisiones donde un solo cambio es inaceptable | Decisiones que toleran un 1 % de error: gana la cascada |

- En capas internas de una IA no hay decisión que certificar. La medida anterior del proyecto dio 6,30 bits por peso con garantía absoluta y 3,21 con riesgo 0,1 %: el mismo patrón.
- El certificado asegura la misma decisión que leer los p bits, **no** que esa decisión sea cierta. El ruido del sensor o el error del modelo quedan fuera.

**Producto defendible:** una pieza de «parada por planos» con mínimo exacto, más un informe que diga por caso cuánto sobró sobre el suelo C. Ese suelo dice a un cliente, antes de invertir, si la garantía absoluta le compensa o si debe aceptar un riesgo.

## ¿Es nuevo?
Las piezas, no [CONOCIDO]:
- **[Khanna y Tan, 2001](https://www.cs.princeton.edu/courses/archive/spr04/cos598B/bib/KhannaT.pdf)** (leídos fragmentos): para sumas con error absoluto y costes iguales, la voraz es óptima. Es la base del paso 4. También usan un adversario como el del Teorema 2. Allí cada consulta revela el valor entero.
- **[ANSMET, 2025](https://people.iiis.tsinghua.edu.cn/~gaomy/pubs/ansmet.isca25.pdf)** (leídos fragmentos): parada por bits sin pérdida en búsqueda de vecinos. Sus autores declaran 1,31 veces más velocidad media en procesador y 1,52 en su circuito junto a la memoria. **Es el rival comercial directo.**
- **[Imbach y otros, 1912.02820](https://arxiv.org/pdf/1912.02820)** (leído el lema 2.1): comparar dos números subiendo la precisión, con cota de bits pedidos.
- **[Patente US 11562235](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/11562235)** (vista solo en el buscador; no pude leer el texto): producto bit a bit con tabla de umbrales para detectar pronto un negativo. **Hay que revisarla antes de vender un circuito.**
- [BitStopper](https://arxiv.org/pdf/2512.06457) y [BitFair](https://arxiv.org/pdf/2607.05445) (solo buscador): parada por bits con umbrales de incertidumbre o aprendidos.

No encontré la cota «mínimo + distancia al siguiente bit útil» del Teorema 1. La búsqueda fue corta y la prueba es breve: puede existir o ser conocida entre especialistas. No la llamo nueva.

## Abierto
1. Riesgo pequeño garantizado que se acerque a la cascada: es donde está el ahorro.
2. Exceso medio con datos al azar; la cota actual es floja.
3. Costes distintos por dato y lectura por bloques: la voraz deja de ser óptima en general.
4. Tiempo y energía en un aparato real, y lectura completa de la patente.
