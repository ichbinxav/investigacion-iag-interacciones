# Antecedentes de los tres resultados (23-12-2026)

**En breve.** El redondeo hasta 5 canales no es nuevo: se deduce de una proposición colgada en arXiv el 1-12-2026, con prueba a mano y más general. El caso principal de la estrella es de 1992. La mitad inferior de Q_f = C_{f+1}+f es una aplicación directa de un lema de 2011. No he encontrado antecedente de dos piezas: la igualdad completa cuando las lecturas son grupos que se solapan, y el «si no hay estrella, se ahorra al menos una consulta».

| Resultado | Veredicto |
|---|---|
| (a) Q_f ≥ C_{f+1}+f | **Consecuencia directa** (Pálvölgyi 2011, Claim 2) |
| (a) Q_f ≤ C_{f+1}+f, lecturas de un solo canal | **Conocido** (Dhagat, Gács y Winkler 1992, teorema 4) |
| (a) Q_f ≤ C_{f+1}+f, grupos con solapes | **Sin antecedente encontrado** |
| (b) Cota superior (f+1)m+f | **Conocido** (mismo teorema 4) |
| (b) Si hay estrella, el coste es (f+1)m+f | **Conocido en esencia**: la prueba de 1992 solo usa el cero y sus m vecinos |
| (b) Si no hay estrella, el coste baja al menos en 1 | **Sin antecedente encontrado** |
| (c) C_r = ⌈rρ⌉ hasta 5 canales | **Consecuencia directa** (Cimpoeaş y otros, 1-12-2026, proposición 3.2) |
| (c) Fallo con dos triángulos en 6 canales | **Conocido** (mismo artículo, proposición 5.4, caso 3) |

«Sin antecedente encontrado» no significa nuevo: describe esta búsqueda.

## (a) Rondas con fallos
- **Lema general.** Pálvölgyi, *Lower bounds for finding the maximum and minimum elements with k lies*, Claim 2: https://arxiv.org/abs/1111.3288. Si las respuestas recibidas pueden ser todas ciertas y aún no se conoce el resultado, faltan al menos k+1 preguntas. Vale para preguntas que no sean de sí o no.
- **Cómo da nuestra cota.** Se responde la verdad durante C_{f+1}−1 rondas. Algún canal tiene como mucho f lecturas, así que sigue en duda. Faltan f+1 rondas: C_{f+1}−1+f+1 = C_{f+1}+f. Es el mismo argumento de la nota.
- **La misma forma en otros problemas.** Buscar el máximo de n números con k mentiras cuesta (k+1)(n−1)+k (Ravikumar y otros, 1987, citado y demostrado en el artículo anterior). Butler, Mao y Graham repiten cada pregunta hasta tener t+1 respuestas iguales y pagan como mucho t más: https://mathweb.ucsd.edu/~ronspubs/07_06_liars.pdf
- **Lo que esas recetas no dan.** Aplicadas a grupos dan (f+1)·C₁+f. La nota da C_{f+1}+f, que puede ser menor: con tres canales leídos por parejas y f=1, son 4 frente a 5. La pieza propia es cancelar dos lecturas de grupo contradictorias y repetir una.
- **Vecino por aplicación.** Hofmeister y otros, https://arxiv.org/abs/2303.13231: con s máquinas maliciosas bastan s+1 copias y s cálculos propios extra. Es otro modelo y no contiene la fórmula.

## (b) Estrella completa
- **Antecedente principal.** Dhagat, Gács y Winkler, *On Playing “Twenty Questions” with a Liar*, SODA 1992, 16–22, teorema 4: https://sites.cs.ucsb.edu/~suri/cs231/Rlist/20qLies.pdf. Con L mentiras y M bits, preguntar bits de forma adaptativa cuesta (L+1)M+L. Ellos lo escriben con una fracción r de mentiras, L=⌊rQ⌋.
- **Por qué cubre media estrella.** El mentiroso contesta «no» y al final cambia un solo bit. Solo hacen falta el cero y los vectores con un uno: una estrella completa.
- **La condición también tiene nombre.** Que haya estrella completa equivale a que la «dimensión de enseñanza» sea m. Hanneke y Yang 2015, teorema 13: https://www.jmlr.org/papers/volume16/hanneke15a/hanneke15a.pdf
- **Cercano, sin leer entero.** Kenyon y Yao 1990 evalúan funciones booleanas con un tope de mentiras (doi 10.1142/S0129054190000023). Solo pude ver el resumen y lo que cuenta el repaso de Pelc de 2002: cotas de orden, no la equivalencia.
- **Hace falta f ≥ 1 [medido].** Sin fallos, 28 de los 255 conjuntos de 3 bits cuestan 3 consultas y no tienen estrella. Ejemplo: 000, 001, 010, 101, 110. La nota ya exige f ≥ 1; conviene decir por qué.

## (c) Redondeo hasta 5 canales
- **Antecedente exacto.** Cimpoeaş, Nasernejad, Qureshi y Toledo, *Persistence of square-free monomial ideals in six variables*, 1-12-2026: https://arxiv.org/abs/2612.01065. La proposición 3.2 dice que todo ideal monomial libre de cuadrados en 5 variables o menos es normal. Es un preprint; no he visto revisión por pares.
- **Traducción [demostrado].** Cada lectura permitida se cambia por los canales que NO lee. Entonces r lecturas cubren la demanda w si y solo si sus complementos suman como mucho r−w en cada canal. «Normal» significa que, si eso se logra con fracciones, se logra con enteros. Sale C_w = ⌈mínimo fraccionario⌉ para **cualquier** demanda w; la nota solo trata la misma r en todos los canales. Comprobé la equivalencia en 40.242 casos.
- **El contraejemplo también está.** En la proposición 5.4, caso 3, los complementos forman dos triángulos separados y falla el exponente 3. Son nuestras 3 lecturas insuficientes frente a 4.
- **Marco clásico.** Se llama «propiedad de redondeo entero» (Baum y Trotter). Brennan, Dupont y Villarreal la ligan a la normalidad en los teoremas 2.5 y 2.11: https://arxiv.org/abs/0812.0823. Para grafos conexos, Dupont y Villarreal prueban que falla justo cuando hay dos ciclos impares disjuntos sin arista entre ellos: https://arxiv.org/abs/0803.1208 (teorema 3.2).
- **Pariente cercano.** En corte de material, el redondeo (en su versión «proper») se cumple siempre hasta 9 piezas y falla con 10: https://arxiv.org/abs/1405.5988

**Comprobación propia [medido, con enteros].** Las 7.020 familias de 1 a 5 canales (208 clases) y 224.568 demandas, también desiguales: 0 fallos. Revisar hasta 4 lecturas basta para todas las demandas; la prueba está en `redondeo_general.py`. Control con los 156 grafos de 6 vértices: falla uno solo, los dos triángulos separados, como predice la bibliografía.

## Qué cambiar en la nota
1. (c): citar la proposición 3.2, retirar cualquier pretensión de prioridad y presentar la enumeración como comprobación independiente.
2. (a): citar el Claim 2 en la cota inferior y reservar lo propio para la cancelación con grupos.
3. (b): citar el teorema 4 de 1992 y reservar lo propio para el recíproco.

## Límites
- No leí completos, por acceso cerrado o por no abrirlos: Ravikumar 1987, Kenyon y Yao 1990, Baum y Trotter, y Bisht, Bshouty y Khoury (consultas con errores). Este último podría contener algo cercano a (b).
- De Pelc 2002 y de Hanneke y Yang leí solo los apartados pertinentes.
- Las dos piezas sin antecedente tienen pruebas cortas. Un especialista podría darlas por sabidas.

Archivos: `CRITERIO_PREVIO.md` (escrito antes de medir), `redondeo_general.py`, `redondeo_base.py`, `traduccion_y_f0.py`, `resultados.jsonl`, `resultados_traduccion_f0.json`, `SHA256SUMS`. Sin azar ni semillas.
