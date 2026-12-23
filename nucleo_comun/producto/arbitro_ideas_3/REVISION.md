# Arbitraje: estructura, geometria, aprender_coste y libre (23-12-2026)

## Resumen
- **Las demostraciones principales aguantan.** Las repasé paso a paso y no encontré ningún teorema roto. Es una revisión mía, no una revisión externa.
- **Lo que falla son frases más anchas que su teorema, dos pruebas que miden menos de lo que dicen y un rival flojo.**
- **Ningún trabajo demuestra un 50 % de ahorro neto** en energía, tiempo o dinero, ni frente al mejor rival. Los cuatro lo admiten.
- **Entregas nulas:** en mi lista no hay ninguna; llegaron los cuatro trabajos.

Criterio escrito antes: `CRITERIO.md`. Guion: `comprueba.py`. Datos: `comprueba.json` (7,7 s de cálculo).

## 1. estructura
| Afirmación | Veredicto | Motivo |
|---|---|---|
| Techo por cambio único | se sostiene | Prueba correcta. Exige que el método deba acertar también en el caso cambiado |
| DESCARTA es una prueba útil con pocos casos, sin depender del tamaño | hueco | El número de casos no depende del tamaño, pero la utilidad sí. En mayorías con votos al azar, el techo sube con n: 62,5 % con 5 votos y 92,0 % con 101. El ahorro óptimo real es 17,5 % y 7,0 %. Con sumas, umbrales y votos casi nunca descartará |
| Estructura oculta indetectable (teorema 3) | se sostiene | Prueba correcta. Es una tabla secreta al azar: demuestra que no hay prueba universal, no que eso sea frecuente |
| 299 y 712 casos | se sostiene | Cuentas correctas. 299 usa todo el 5 %; con el 2,5 % que el informe reserva a SIGUE serían 368. Solo rige si la regla se juzga por ensayos, no si se demuestra |
| 65.536 funciones y tasas de error | se sostiene | El guion hace lo que dice. Las tasas son de reglas independientes simuladas |
| 68,7 % certificado con riesgo ≤ 10 % | se sostiene | Repetí el modelo con otro producto de matrices: mismas respuestas, los avisos no cambian nada. También aguanta si se corrige por probar tres riesgos (límite 9,95 %). Es coincidir con el modelo, no acertar |
| «El mejor rival sencillo ahorra el 50 %» | hueco | **Rival flojo.** Un modelo reentrenado con 24 píxeles fijos ahorra el 62,5 % y pasa el mismo límite (14 fallos de 300, tope 9,8 %; 4,4 % en los 297 aparte). La ventaja baja de 18,7 a 6,2 puntos. El ahorro fijo es exacto; el adaptativo solo garantiza el 57,8 %. Con 20 píxeles el rival no pasa (tope 10,7 %) |
| Se amortiza en 519 casos | hueco | Omite los 600 casos leídos enteros para ajustar las reglas. Contándolos: 900/0,578 = unos 1.557 |
| φ·s − h | se sostiene | Aritmética. φ debe incluir todo gasto que baja al leer menos, también cálculo |

Las reglas fijas se juzgaron con un margen estadístico sobre un ahorro que es exacto. Por eso «32 píxeles» figura como no apta en la tabla del programa, aunque cumple 50 % y riesgo ≤ 10 %.

Fuente: la [ficha de arXiv 1911.07375](https://arxiv.org/abs/1911.07375) (leído solo el resumen) trata de construir árboles y no menciona sensibilidad ni profundidad media. La desigualdad es conocida, pero esa cita no queda confirmada.

## 2. geometria
| Afirmación | Veredicto | Motivo |
|---|---|---|
| Suelo μ·⌊n₁/a⌋·⌊n₂/b⌋ | se sostiene | Prueba y coloreado correctos |
| «Con mayoría nunca se ahorra el 50 %» | falso | Solo vale con w impar y lados múltiplos. **Contraejemplo:** 7 celdas en fila, ventanas de 5, mayoría 3, todo unos: bastan las celdas 3, 4 y 5 (42,9 %, ahorro 57,1 %). Con w par, el suelo puede ser justo el 50 %. En cuadrículas grandes con w impar la idea sí se mantiene |
| Cotas del peor exceso (teorema 4) | se sostiene | Repasé los 7 pasos. Inferior floja en casos pequeños |
| «Leerlo todo casi iguala al mejor» | hueco | 1,44 es el cociente entre cotas en 5×5. En 3×3 es 1,78 y en 2×2 es 2,25. Además es exceso en el peor caso, no lecturas corrientes |
| Celdas para el final (teorema 5) | se sostiene | Prueba correcta |
| Suelo en árboles (teorema 6) | se sostiene | Inducción correcta |
| «Leer de arriba abajo ya lo logra» | falso | Solo si se hace por tramos de w niveles. **Contraejemplo:** árbol binario de 4 niveles, w = 2, k = 1, todo unos: bajar nivel a nivel lee 7 nodos; el mínimo es 5. Con w = 5, k = 3 y 10 niveles: 255 frente a 231. El informe dice «en cada tramo»; el resumen entregado lo pierde |
| 49 juegos | se sostiene | El recuento y las cotas cuadran con `juego.txt`. No los volví a ejecutar |
| 38-47 % menos lecturas | se sostiene | Cuadra con `resumen_examen.txt`. Son 4 imágenes con 4 ventanas, no 16 pruebas independientes, y tres son sintéticas. No descuenta contadores |
| Teorema 14 de Axenovich | se sostiene | [Leído](https://ar5iv.labs.arxiv.org/html/1704.00042): dice eso |

## 3. aprender_coste
| Afirmación | Veredicto | Motivo |
|---|---|---|
| Suficiencia (teorema 1) | se sostiene | Prueba correcta. Simulé el proceso uso a uno: se incumple entre el 4,7 % y el 5,8 % |
| Mínimo de vigilancia (teorema 2) | se sostiene | Prueba correcta. Es una media, calculada cuando la regla nunca falla y sin señales previas |
| Pérdida ≤ 2√(H(s+a)Dk) y orden inferior | se sostiene | Cuentas correctas, también el factor √2. La inferior es para una sola candidata |
| 50 % neto admitiendo 16 fallos, «sean mil usos o un millón» | hueco | Supone una regla que **no falla nunca**. Si falla, se retira al primer fallo visto. Con m = 100 y un fallo por mil, en un millón de usos la regla trabaja de media en el 3,4 %: el ahorro casi desaparece. Con un fallo por diez mil, en el 32 % |
| Prueba en «4 patrones de fallo» | hueco | El programa solo lanza monedas por número de fallo; la posición no interviene. Son repeticiones del mismo experimento y no prueban «cambio a mitad». Mi simulación sí lo hace y pasa |
| 3 medias sobre la cota son ruido | se sostiene | Distan 0,9, 1,4 y 1,7 errores típicos del valor teórico |
| Dígitos: 29,4 % frente a 35,0 % | se sostiene | Cuadra con los datos. Derrota bien contada; un solo reparto y comparación gratis |
| La raíz de H era conocida | se sostiene | [Leído en 2310.19064](https://arxiv.org/html/2310.19064v2): cota y orden inferior descritos |
| Dodge y «selective auditing» | sin comprobar | No abrí esas fuentes |

## 4. libre
| Afirmación | Veredicto | Motivo |
|---|---|---|
| Una pista falsa no causa respuesta falsa | se sostiene | Casi por definición: solo se admiten lectores seguros con cualquier pista |
| 1/v ≤ K ≤ ⌈ln\|X\|/v⌉ | se sostiene | Correcta, pero **conocida en lo esencial**: 1/v es un cubrimiento fraccionario y K el entero. Es la relación de [Lovász, 1975](https://portal.mardi4nfdi.de/wiki/Publication:1224109) (solo buscador) |
| Mayoría: C(c,m+1)/C(n,m+1) | se sostiene | Prueba y cuentas correctas. Con 101 votos de un bit, 60 lecturas y 64 bits de pista suman 124 bits: más que leerlo todo |
| Techo 1 − E[C]/D | se sostiene | Inmediato. No descuenta la pista ni crearla |
| 10,2 % de bits en dígitos | se sostiene | Cuadra. El criterio propio falló en 10 de 10. Sin crear la pista ni margen de error; con ella se pierde hasta 19-61 relecturas |
| Grandes ahorros en documentos o agentes | sin comprobar | Conjetura sin un solo dato |
| Propuesta distinta de leer menos | falso | El encargo lo pedía. La pista solo sirve para leer menos y se mide en lecturas |

**Antecedentes que faltan:** [algoritmos certificadores](https://en.wikipedia.org/wiki/Certifying_algorithm) (la respuesta lleva un testigo que otro comprueba) y [flujos anotados](https://people.cs.umass.edu/%7Emcgregor/papers/09-icalp.pdf) (ayudante no fiable, con balance entre longitud de la ayuda y memoria). Ambos solo vistos en el buscador. La idea general no es nueva.

## Qué corregir antes de usarlo en el producto
1. Decir que DESCARTA apenas sirve en sumas, umbrales y votos; ahí usar el techo por certificado.
2. Poner como rival el modelo reentrenado con 24 píxeles.
3. Añadir «w impar y lados múltiplos» al techo de mayoría, y «por tramos» a los árboles.
4. En la vigilancia, preguntar también cada cuánto falla la regla. Si se esperan más de m fallos en toda la vida, no prometer ahorro.
5. Presentar las pistas como aplicación de ideas conocidas.

## Límites de esta revisión
No repetí las imágenes, los juegos exactos ni los dígitos de "libre" y "aprender_coste"; solo leí programas y salidas. El rival de 24 píxeles sale de un único reparto y seis tamaños probados. No busqué a fondo la novedad.
