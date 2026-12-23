# Arbitraje de los cuatro trabajos de ventanas (23-12-2026)

## Resultado
Ninguno es null. He leído los cuatro informes enteros y he seguido sus demostraciones. **Los teoremas principales aguantan.** Hay una frase falsa que corregir, un contraejemplo que no prueba lo que dice, y varias hipótesis o matices que faltan.

| Trabajo | Balance |
|---|---|
| Bordes | Se sostiene entero. Sin huecos encontrados |
| Azar | Los teoremas 0, A, B y C se sostienen. La conjetura de la media resiste hasta n = 12. Tres frases de más |
| Ruido | Los teoremas 1 a 7 se sostienen, con «determinista» añadido al factor óptimo. **Falso** el hueco prometido para δ moderado |
| Certificado | Los teoremas 1 a 3 y el límite del 5 % se sostienen; el bloque de 7 ya tiene segundo método. Su contraejemplo no afecta al sobrecoste real R; aquí hay otro que sí |

## Correcciones obligatorias
### 1. Ruido, Teorema 6: «para toda x y todo δ se pierde como mucho max(k,m) y el logaritmo de n» — FALSO
La propia cota lleva el sumando δ·Σcᵢτᵢ, que no depende de C\*. Con costes dispares domina.

*Contraejemplo.* n = w = 3, k = 2, costes (1,1,H), x = 110, p = 0,1, δ = 0,05, δᵢ = δ/3.
- Se para con 2 votos de diferencia. Un bit falla con probabilidad 1/(1+9²) = 0,0122 y gasta 2,44 lecturas de media.
- Si falla uno solo de los dos baratos (probabilidad 0,0241), hay que leer el caro.
- Coste medio = 4,88 + 0,0588·H. En cambio C\* = 2, sea cual sea H: la cota inferior 5(a) es 2,41 y max(k,m)·C\*·τ = 14,3.
- Desde H ≈ 160 se supera ese tope, y el cociente crece sin límite con H.

La desigualdad del Teorema 6 es correcta. Lo falso es la lectura que se hace de ella, también en la respuesta resumida. Debe decir: max(k,m)·C\*·τ **más δΣcᵢτᵢ**. No contradice el Teorema 7, que fija los costes y hace δ→0.

### 2. Ruido, Teorema 1: falta «determinista»
El adversario del factor max(k,m) responde según lo ya leído. Solo cubre algoritmos deterministas. En su propio ejemplo, leer los m caros en orden aleatorio paga de media (m+1)/2 cuando hay un solo uno caro. Si el azar mejora el factor en general queda sin decidir.

### 3. Certificado: el contraejemplo no refuta la forma literal
El informe dice que «una constante dividida por f+1» es falsa por el ejemplo de 4 estados y 3 preguntas. Allí R_d = 1 siempre, luego R_d − 1 = 0/(f+1): **cumple** la forma literal. Lo que oscila es A_d, medido contra el certificado fraccionario.

La conclusión es cierta, pero necesita otro ejemplo. **DEMOSTRADO aquí** (lo encontró «oscila.py»; la prueba es a mano):

| Estado | q₁ | q₂ | q₃ | q₄ |
|---|---|---|---|---|
| 0 | 0 | 0 | 1 | 2 |
| 1 | 1 | 1 | 0 | 2 |
| 2 | 0 | 1 | 0 | 1 |
| 3 | 1 | 0 | 0 | 1 |

> d(R_d − 1) vale 0 para todo d impar ≥ 3 y al menos 2/5 para todo d par.

*Prueba.* Sean a, b, c, e las veces que se hacen q₁, q₂, q₃, q₄, y T su suma.
- **Estado 0.** Hace falta a+b+c ≥ d, b+c+e ≥ d y a+c+e ≥ d. Sumando, 2(a+b+e)+3c ≥ 3d, luego T ≥ d+(a+b+e)/3. Así C_d = d, solo con q₃; cualquier otra pregunta obliga a T ≥ d+1.
- **Estados 1, 2 y 3.** De las tres condiciones, dos no contienen q₃ y una sí. Son las sumas de dos entre a, b y e. Sumando, 2(a+b+e)+c ≥ 3d, luego T ≥ (3d+c)/2. Así C_d = ⌈3d/2⌉.
- **d par.** Sea s la probabilidad de empezar por q₃. Si no se empieza así, el estado 0 paga al menos 1 de más. Si se empieza así, c ≥ 1 y los otros pagan al menos 1 de más. Luego d(R_d−1) ≥ máx(1−s, 2s/3) ≥ 2/5.
- **d impar ≥ 3.** Se empieza por q₃. Si responde 1, el estado es 0 y se repite q₃ hasta d veces. Si responde 0, q₁ y q₂ identifican el estado y se completa hasta (a,b,c,e) = (h,h,1,h+1) en el estado 1, (h+1,h,1,h) en el 2 y (h,h+1,1,h) en el 3, con h = (d−1)/2 ≥ 1. El total es 3h+2 = ⌈3d/2⌉. Exceso 0 en todos. ∎

El cálculo da exactamente 0 y 0,4 alternados para d de 15 a 22. (MEDIDO)

Además, el punto 1 del informe dice que el sobrecoste por f+1 «acaba siendo periódico». Su Teorema 2 solo prueba eso para A_d. Para d(R_d−1) prueba que se *acerca* a una función periódica, con error O(1/d).

## Matices
- **Certificado, 6,73 %.** 43/639 = 6,7293 %. «Al menos» exige redondear hacia abajo: 6,72 %. Igual con 5,05 %, que es 5,0469 %.
- **Azar, «mejora exponencialmente pequeña».** No siempre. M = C(w+1,d) = C(w+1,k+1): con k fijo crece como un polinomio en w. Es exponencial si k crece en proporción a w.
- **Azar, «solo protege de cadenas elegidas sin ver el sorteo».** Contradice su propia medición: el 9,8–13 % se calcula contra un adversario que ve lo ya sorteado antes de elegir el bit siguiente. Lo que no puede ver es el sorteo futuro.
- **Azar, «con bits independientes basta la regla actual».** Que sea óptima es conjetura. La cota del propio informe deja sin excluir hasta un 7 % de lecturas en (33,17) con p = 0,5.
- **Límite común.** Con coste 1 y n = cw, leerlo todo ya tiene peor exceso cd (Ruido, Teorema 4). Que la regla de la derecha sea «óptima» en peor exceso, también en los bordes, no acredita ahorro práctico. Conviene decirlo junto a la fórmula.

## Demostraciones seguidas
- **Bordes.** Comprobados el orden de los unos, C = |Z|+t, el presupuesto compartido (también si N coincide con la ventana siguiente), el salto w+1 entre parejas, el ejemplo extremo y el adversario. (n+1) = (q+1)(w+1)+r da la equivalencia. Los recuentos 169, 66 y 46 = 26+20 cuadran con los registros.
- **Azar.** En A: los d+1 ceros seguidos abarcan más de w, y hay k−a fijas a un lado. En B: la cuenta del abandono (≤ 3w), α ≥ 8w y la mezcla. En C: la identidad de Wald y el uso del Lema 1. Sin fallos.
- **Ruido.** En 1: S contiene s−k+1 ganadores. En 3 y 4: ninguna ventana toca dos bloques elegidos. En 5(b): Gibbs, Jensen y el recorte Σ ≤ 1. La malla de 0,87 se puede hacer rigurosa: sobra 0,0019 y entre puntos vecinos la función cambia menos de 0,0001. En 7: Markov, Hoeffding y el coste del paso 3. En 8 y 9: sin fallos.
- **Certificado.** Lema 0, Teoremas 1 a 3, fórmula de las cajas y corolario a mano: sin fallos. Los bloques se suman porque una pregunta que toca un separador recibe «sí» siempre.

## Cálculos propios (MEDIDO)
- **Media, «media.c».** Óptimo exacto frente a la regla de la derecha: 1.719 casos, n ≤ 12, k ≤ m incluido k = 1, nueve valores de p de 0,02 a 0,98. Cero casos en que la regla no sea óptima (diferencia máxima 4·10⁻¹⁵). Amplía los 78 del informe; sigue siendo conjetura.
- **Bloque de 7, «bloque7.cpp».** Otro algoritmo: guarda la lista de «no» y evalúa todas las marcas al final. Con los pesos guardados da el mismo entero, 1638157473247 / 3892561983462 = 0,420843. También k = 5 (7/20) y k = 6 (53/136). Ya hay segundo método.
- **Costes, «costes.c» y «escalada.c».** 72.697 juegos con costes muy dispares y 923.720 de una búsqueda dirigida con w = 3 (hay repetidos), n ≤ 9. La conjetura de los d más caros por tramo no falla. El peor cociente entre el algoritmo de precios y el óptimo sube de 2,25 a **3,00** (n = 5, w = 3, k = 2, costes 9, 9, 9, 18, 9). No refuta que haya una constante, pero 2,25 no es el máximo.

**Incidencia:** la primera vez ejecuté «bloque7» para k = 5, 6 y 7 sin pasar por «turno.sh», alrededor de un segundo en total. Lo repetí con turno y los datos guardados son los de esa repetición. El resto fue siempre con turno.

## Qué ya se conocía
- **C_d/d → C\*.** Es el paso habitual de cubrimientos múltiples al fraccionario. El caso paralelo del [número cromático fraccionario](https://en.wikipedia.org/wiki/Fractional_coloring) lo cuenta la página, leída con resumen automático. El informe lo etiqueta DEMOSTRADO; debe añadir CONOCIDO.
- **Ruido, 5(a) y 7.** Son del tipo «cota por entrada y algoritmo que la alcanza cuando δ→0» de [Garivier y Kaufmann, 2016](https://arxiv.org/abs/1602.04589) (leído el resumen). El informe solo cita la versión con costes; debe citar también esta. Lo propio es identificar el valor con C\*/D en ventanas.
- **Ruido, 1.** Para cualquier función monótona el mejor factor es el tamaño del mayor certificado ([Cicalese y Laber, 2008](https://www.springerprofessional.de/en/function-evaluation-via-linear-programming-in-the-priced-informa/2759442), visto en el buscador). La extensión a muchas ventanas es corta.
- **Certificado fraccionario** = sensibilidad por bloques fraccionaria: confirmado como conocido, visto en el buscador ([ejemplo](https://arxiv.org/pdf/1810.02393)).
- [Wang y otros](https://arxiv.org/abs/2403.07227) y [k de n robusto](https://arxiv.org/abs/2603.23705) dicen lo que los informes les atribuyen (leídos los resúmenes).
- No he encontrado las fórmulas de bordes ni los teoremas A y B del azar. No los he buscado a fondo: no prueba que sean nuevos.

## Sin comprobar
- La estrategia de XLIV que da 9/(8(f+1)) y, por tanto, el 5 % desde f = 22. La división es correcta: 4,89 % con f = 22 y 5,11 % con f = 21.
- Las tablas en coma flotante del azar (9,8–13 %) y las simulaciones con ruido: he leído los programas y casan con los registros, pero no los he repetido.
- Los 1.144 juegos originales de costes: no repetidos uno a uno.
- Esta revisión también es de un agente. Falta un matemático de fuera.
