# Usar un pronóstico sin arriesgar: hasta dónde se puede (23-12-2026)

## Respuesta
**Sí: un pronóstico puede ahorrar con una pérdida máxima fijada de antemano, si comprobarlo es mucho más barato que resolver.** El control que propongo es un «monedero»: solo se prueba el pronóstico cuando, aun fallando, el gasto acumulado no pasaría del habitual más un ε elegido (por ejemplo, 1 %).

- **Garantía:** nunca se gasta más de (1+ε) veces lo habitual, en ningún momento y con cualquier secuencia de aciertos y fallos.
- **Precio si el pronóstico es perfecto:** solo se retrasa el comienzo. Si comprobar cuesta el 20 % y ε = 1 %, se dejan pasar 19 casos.
- **Es lo mejor posible en el peor caso** entre reglas sin azar, salvo como mucho un caso.
- **Ahorrar la mitad exige dos cosas:** que pronosticar y comprobar cueste menos de la mitad que resolver, y acertar al menos el 50 % más ese coste. Si cuesta el 20 %, hay que acertar el 70 %.
- **Dónde no sirve:** ningún pronóstico permite leer menos que el certificado mínimo. En los votos reales probados mejoró las lecturas menos del 1 % frente a parar a tiempo.

El ahorro está en la unidad en que se midan los costes (lecturas, cálculos, tiempo o dinero). No hay ninguna medida de energía ni de un producto real.

## Modelo e hipótesis
Resolver un caso por el método habitual cuesta R. Intentar el pronóstico cuesta p (hacerlo) + v (comprobarlo). Si falla, se resuelve como siempre, aprovechando una parte s del trabajo.
- Acertar ahorra **g = R−p−v**. Fallar pierde **L = p+v−s**. Se supone g > 0 y L > 0.
- La comprobación es exacta: nunca da por buena una respuesta mala. Si puede equivocarse, hay riesgo de error y esta garantía solo cubre el coste.
- R, g y L son constantes y conocidos. R = 1 en las fórmulas. Al final se trata el caso variable.
- ε es el sobrecoste permitido por caso; q, la frecuencia de aciertos.

## 1. Cuándo compensa (DEMOSTRADO; cuenta conocida)
El ahorro medio es qg − (1−q)L. Es positivo si y solo si **q > L/(L+g) = (p+v−s)/(R−s)**. Llega a la mitad de R si y solo si **q ≥ (R/2+p+v−s)/(R−s)**. Con s = 0 y a = (p+v)/R, queda q ≥ ½+a, imposible si a > ½.

| Coste de pronosticar y comprobar (s = 0) | Acierto para no perder | Acierto para ahorrar el 50 % |
|---:|---:|---:|
| 5 % | más del 5 % | 55 % |
| 20 % | más del 20 % | 70 % |
| 40 % | más del 40 % | 90 % |
| más del 50 % | más de ese coste | imposible |

## 2. El monedero (DEMOSTRADO)
**Regla.** W empieza en 0. En cada caso, se intenta solo si W+ε ≥ L. Después se suma a W: ε si no se intentó, ε+g si acertó, ε−L si falló.

**Teorema 1.** Sea 0 < ε ≤ L. Para toda secuencia y todo t:
1. el coste acumulado es como mucho (1+ε)t;
2. los casos no intentados son menos de t(1−ε/L)+1. Por tanto, se ahorra como mucho g[t(1−ε/L)+1] menos que intentándolo siempre;
3. si el pronóstico acierta siempre, solo se dejan pasar ⌈L/ε⌉−1 casos, y ninguna regla con la garantía 1 deja pasar menos.

*Prueba.*
1. W = εt + (ahorro neto hasta t). Solo puede bajar al fallar, y entonces queda en W+ε−L ≥ 0. Como W ≥ 0 siempre, el sobrecoste neto es como mucho εt.
2. Sea τ el último caso no intentado, con m fallos y h aciertos antes. Como no se intentó, ετ − Lm + gh < L, luego m > ετ/L − 1. Los no intentados son τ−m−h < τ(1−ε/L)+1 ≤ t(1−ε/L)+1. En cada uno, intentar habría ganado como mucho g.
3. Se intenta por primera vez en el menor t con εt ≥ L. Una regla que intente antes puede fallar ahí y su sobrecoste L supera εt. En adelante, si se intentó con W+ε ≥ L y se acertó, el nuevo W es mayor que el anterior; la condición se sigue cumpliendo y se intenta siempre. ∎

**Teorema 2 (no se puede mejorar sin azar).** Si una regla determinista garantiza un sobrecoste de como mucho At tras t casos, hay una secuencia en la que ahorra al menos **g(1−A/L)t** menos que intentándolo siempre.

*Prueba.* Como la regla es determinista, el adversario conoce su decisión. Falla cuando intenta y acierta cuando no. Con N intentos pierde LN ≤ At, luego N ≤ At/L. En los t−N restantes, intentar habría ganado g; en los N, ambos pierden lo mismo. ∎

La frontera entre sobrecoste A y ahorro perdido B, por caso, es **A/L + B/g = 1**. El monedero la alcanza para cada ε, salvo un término menor que g en total.

*Caso pequeño.* L = 0,5, g = 0,5, ε = 0,25: no intenta el caso 1 (0,25 < 0,5) y sí el 2. Si siempre falla, intenta uno de cada dos y paga exactamente 0,25 más por caso.

**Con azar se puede mejorar en promedio (CONOCIDO).** Reglas como Hedge hacen que la pérdida media por caso tienda a 0, del orden de 1/√t, si la secuencia no reacciona a los sorteos. El teorema 2 no las cubre. A cambio, prometen un promedio y no un tope seguro, y necesitan saber si habría acertado también cuando no se intenta.

**Costes variables (DEMOSTRADO con el mismo argumento).** Se intenta solo si W+ε·R̲ₜ ≥ L̄ₜ, donde R̲ₜ es una cota inferior de lo que costaría el caso y L̄ₜ una superior de lo que se puede perder. Se conserva el punto 1. Hace falta esa cota porque, al acertar, el método habitual no se ejecuta y su coste no se ve.

## 3. Lo que ningún pronóstico puede hacer
**Teorema 3 (límite, DEMOSTRADO).** En un problema de leer posiciones con respuesta exacta, aunque el pronóstico sea perfecto hay que leer al menos el certificado mínimo C(x). *Prueba:* con lecturas que no certifican, existe otra entrada con las mismas lecturas y otra respuesta; como el pronóstico puede ser falso, no permite distinguirlas. ∎

En una mayoría de n = 2k−1 votos, C = k: se ahorra como mucho (k−1)/(2k−1), **siempre menos de la mitad** de leerlos todos.

**Teorema 4 (un umbral: obedecer es gratis, DEMOSTRADO).** Hay n bits y hay que saber si hay al menos k unos; m = n−k+1 y d = max(k,m)−1. Se leen primero las posiciones que el pronóstico da como ganadoras, luego el resto, y se para al decidir. Con pronóstico correcto se lee justo C. Con cualquiera, el exceso sobre C es como mucho d, el mismo peor exceso óptimo que sin pronóstico (el de la fórmula de ventanas con una sola ventana). *Prueba:* si acierta, todas las primeras lecturas son ganadoras. En todo caso, al parar se conocen menos votos perdedores de los que harían falta para ganar, es decir, como mucho d. ∎

**Pero un solo error puede costar casi todo.** Si el pronóstico tiene exactamente k unos, todo algoritmo exacto debe leer los k para confirmarlo. Si el último resulta ser cero, sobran k−1 lecturas. No hay degradación suave en general.

**Con varias ventanas, obedecer deja de ser gratis (MEDIDO, cálculo exacto de casos pequeños).** Exigir exceso cero cuando el pronóstico acierta empeora en 1 lectura el peor exceso en 7 de los 11 tamaños probados. El menor ejemplo: n = 4, w = 3, k = 2, pronóstico 0010; el peor exceso pasa de 1 a 2. No hay fórmula general.

## 4. Pruebas
Criterios escritos antes en [CRITERIO.md](CRITERIO.md); programa en [prueba.py](prueba.py); datos en [resultados.jsonl](resultados.jsonl).

**Teorema 1:** 28.910 secuencias exhaustivas (hasta 12 casos, siete juegos de costes), ningún incumplimiento.

**Simulación** (5.000 casos, ε = 1 %, a = 20 %; ahorro respecto al método habitual; datos sintéticos):

| Situación | Siempre | Monedero | Seguir al marcador | Hedge |
|---|---:|---:|---:|---:|
| Acierta el 90 % | 69,8 % | 69,5 % | 69,8 % | 69,4 % |
| Acierta el 60 % | 39,7 % | 39,5 % | 39,7 % | 39,3 % |
| Acierta el 10 % | −9,9 % | −1,0 % | 0,0 % | −0,4 % |
| Malo y luego bueno | 30,0 % | 39,2 % | 30,0 % | 29,6 % |
| Secuencia hecha contra el marcador | 0,0 % | −1,0 % | **−16,0 %** | −0,1 % |

«Seguir al marcador» intenta si hasta ahora habría compensado. Es mejor que el monedero cuando el pronóstico es malo de forma estable, pero puede perder mucho más que ε (16 % en la secuencia hecha contra él) y necesita conocer también los aciertos de los casos no intentados. El monedero gasta todo su ε con un pronóstico inútil: es el precio de seguir probando. Cumple el criterio 2: queda a menos de 0,5 puntos de «siempre» en todos los casos estables en que compensa.

**Votos reales: fracaso del pronóstico.** Bosque de 101 árboles, cáncer de mama de scikit-learn, mitad para ajustar y mitad para examinar, tres repartos:

| Reparto | Todos | Parar al decidir, orden fijo | Orden pronosticado | Mínimo posible |
|---:|---:|---:|---:|---:|
| 0 | 101 | 55,04 | 54,92 | 51 |
| 1 | 101 | 56,02 | 55,81 | 51 |
| 2 | 101 | 56,55 | 56,15 | 51 |

Mejora entre el 0,2 % y el 0,7 %; el criterio pedía el 5 %. Casi todo el ahorro (44-46 %) viene de parar a tiempo, no del pronóstico. Son árboles evaluados, no tiempo ni energía.

## 5. Certificados que se dan
| | Qué certifica | Tipo |
|---|---|---|
| Suficiencia por caso | La respuesta es correcta, si la comprobación es exacta | Lo aporta la comprobación, no el monedero |
| Tope de gasto | Coste ≤ (1+ε) veces el habitual | Exacto, para cualquier secuencia |
| Minimalidad de la regla | Ninguna regla sin azar mejora la frontera | Exacto, en el peor caso, salvo menos de g en total |
| Minimalidad de lecturas | No se baja de C(x) | Exacto, pero hay que calcular C(x) aparte |

## 6. Qué existe ya
- **CONOCIDO:** el equilibrio entre acertar («consistencia») y no hundirse («robustez») tiene límites óptimos en alquilar o comprar y en planificación: [Wei y Zhang](https://arxiv.org/abs/2010.11443) (resumen leído). Que un error diminuto pueda causar un salto brusco se estudia en [Benomar y Perchet](https://arxiv.org/abs/2501.12770) (solo buscador).
- **CONOCIDO y muy cercano:** mantener el resultado por encima de una fracción de la opción segura en todo momento es el problema de [Conservative Bandits](https://arxiv.org/abs/1602.04282) (resumen leído). El monedero es de esa familia; no lo presento como idea nueva.
- Otros antecedentes, vistos solo en el buscador: [consultas con predicciones](https://arxiv.org/abs/2011.07385), [consejo no fiable](https://arxiv.org/abs/1905.05655) y [pérdida frente al mejor y frente a una opción fija](https://www.cis.upenn.edu/~mkearns/papers/BestAvgMLJ.pdf).
- La frontera A/L+B/g = 1 y el efecto en ventanas no los he visto escritos así. La búsqueda fue corta (cuatro consultas) y la prueba es sencilla: pueden existir.

## 7. Uso en el producto (DEDUCIDO)
Encaja donde comprobar es mucho más barato que resolver: reutilizar un resultado anterior con una comprobación exacta, u ordenar qué leer primero. No encaja si comprobar cuesta casi lo mismo.

El tope es del gasto acumulado: un caso concreto que falle tarda R+L, y eso importa si hay plazo por caso. Para la energía habría que medir R, p, v y s con un medidor en el aparato, incluido el consumo en reposo. El coste de llevar el monedero (una suma y una comparación por caso) debe entrar en p.

## Queda abierto
- Fórmula del sobrecoste por obedecer pronósticos en ventanas de cualquier tamaño.
- Una regla que gaste menos de ε con un pronóstico malo estable y conserve la garantía y la frontera.
- Medir R, p, v y s en una aplicación real con un pronóstico útil.
