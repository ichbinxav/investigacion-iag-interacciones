# Arbitraje de «Unir las dos líneas» (23-12-2026)

Leí enteros los cuatro informes, su código y sus salidas. Ninguno es null. Repetí una cuenta corta ([programa](comprueba.py), [salida](salida.txt)) sobre las curvas guardadas; no repetí ningún entrenamiento ni ejecuté modelos.

## Conclusión
- **Ninguna demostración se cae.** Fallan varias lecturas prácticas.
- **Ninguno aporta matemática nueva acreditada.** El único candidato, «centinelas», tiene un antecedente muy cercano de 1998.
- **Lo más sólido es `union_riesgo`.** Lo más frágil, las recomendaciones de `union_contexto` y `union_coste`.

## Qué hay que corregir
1. **Contexto, umbral del 20 %.** Compara métodos con fallos distintos (1,3 % y 0,5 %). A igualdad, el cambio está en ρ ≈ 0,55 frente al histórico (8 fallos ambos) y en ρ ≈ 0,31 frente al método que lo ve todo (fallos parecidos, 1,2–1,3 %). Mirarlo todo compensa en muchos más casos de los que dice.
2. **Contexto, «al 0,5 % verlo todo no mejora al histórico».** Falso con los mismos fallos. El histórico tiene 8 de 1.573 (0,509 %) y el corte «≤ 0,5 %» solo dejaba 7 al rival. Con 8, verlo todo gasta 477 frente a 494, y el estricto 716 en vez de 751 (36 % de ahorro, no 33 %). Umbrales elegidos a posteriori.
3. **Coste, selector E.** En su propia tabla, I cuesta menos (1,004 frente a 1,148 USD) y acierta más (147 frente a 142). C y F también. Por su propia regla, «comparar con la mejor alternativa», E no compensa con ningún volumen en esas 350 preguntas. I no se midió en las 3.205, y elegirlo ahora sería a posteriori.
4. **Coste, WL28.** Con 24 GB su tabla da 209 conversaciones a Q5_K y 209 a WL28. Por su propio T5, el 0,2 % vale 0. Con 8 GB son 28 y 29: un escalón, no un 1,6 %.
5. **Leer pesos, memoria de «centinelas».** Hay que guardar la tabla entera de 16 bits. Frente a una cabeza de 4,5 bits son al menos 0,78 GB más en el 7B (545 M de pesos × 11,5 bits). El informe anterior avisaba de que no ahorra espacio; este lo omite. Además, el 3,0 % del total incluye un 2,2 % que ya daba la regla anterior: lo añadido son unos 0,8 puntos.

## 1. union_contexto
| Afirmación | Veredicto | Motivo |
|---|---|---|
| Cuenta exacta del coste | se sostiene | Identidad algebraica. Los signos y el caso H vacío están bien |
| 545 = 99 + 446; 426 < 522 | se sostiene | Coincide con `examen_documentos.json` y `oraculos.txt`. 446 es neto, y la parada perfecta es inalcanzable |
| Teorema 3 y corolario | se sostiene | Cada paso es correcto. Cota floja: da todo α a cada t. No es un certificado con p_t estimadas |
| 778 / 660 / 600 / 440 / 494 | se sostiene | Con otros 200 repartos obtengo 601 en el método estricto. Es desarrollo, no confirmación |
| Razón 0,791 [0,772; 0,810] | hueco | Umbral elegido con esos casos y modelo fijo. Entre repartos va de 0,70 a 0,85: esa es la cifra honrada |
| Riesgo del 2 % cumplido en la mezcla | hueco | La media es 1,3 %, pero en un 11–12 % de los repartos la mitad de prueba pasa del 2 %. Está en `analisis.jsonl` y no en el informe. Parte es ruido de la propia mitad |
| Al 0,5 %, verlo todo no mejora | falso | Punto 2 |
| Fórmula de ρ | se sostiene | Álgebra correcta |
| Umbral práctico ρ ≈ 0,20 | falso | Como regla a igual calidad. Punto 1. El informe avisa de que no iguala fallos, pero lo recomienda |
| Regla p/c y contraejemplo 2,75 / 2,5 | se sostiene | Rehecho a mano. Smith, 1956 |

**HotpotQA:** 18 de 574 es 3,1 %, IC95 de 1,9 a 4,9 %. No demuestra que el riesgo real pase del 2 %, pero tampoco lo certifica. La regla sencilla falla aún más ahí: 22.

**D2 no es estable.** Se recomienda con «19 fallos», pero en otras particiones tuvo 26 y 34 (`revision/verificador/docs.jsonl`); 34 de 1.632 pasa del 2 %.

**Pregunta abierta con respuesta parcial.** Según `revision/auditor.json`, el selector histórico se entrenó con otras filas. No hay entrenamiento directo sobre estas, aunque sus variantes sí se exploraron en ellas. No lo comprobé en el origen.

## 2. union_leerpesos
| Afirmación | Veredicto | Motivo |
|---|---|---|
| Teorema 1, radio exacto | se sostiene | Cauchy-Schwarz en los dos sentidos. Elemental |
| «Capas: no» | hueco | Solo se descartan certificados con una norma, en un modelo de 0,5B y sin entrenarlo para salir antes. El titular va más lejos que la prueba |
| Teorema 2, deuda; 11,0 % y 30,5 % | se sostiene | Rehice las cuentas: 10,95 % y 30,53 % |
| Teorema 3, comprobar en bloque domina | se sostiene | Cuenta lecturas, no cálculo ni espera, y exige que ambos reutilicen igual lo ya leído. Eso falta en el enunciado |
| Teorema 4, S₁ > c | se sostiene | Correcto con sus supuestos |
| 39,9 / 14,8 / 0 / 0 % | se sostiene | Coincide con `simulacion.json`. Seis peticiones de juicio; no se midió generando de verdad, sino simulando rondas sobre aciertos por posición |
| Teorema 5 | se sostiene | 3.000 tablas pequeñas por fuerza bruta: ningún certificado baja del mínimo |
| 4,90 y 2,76 bits | hueco | El dato es correcto. La mejora frente a 6,30 y 3,21 usa otros estados, sin emparejar. Faltan la memoria extra y el acceso a filas sueltas |
| Riesgo de 1 entre 1.000 | hueco | Es sobre el sorteo del redondeo, no para una tabla ya fijada. Cero fallos en 40 no prueba 1 entre 1.000: el límite superior del 95 % es 7,2 % |
| «Centinelas» puede ser propio | hueco | Hay un antecedente muy cercano que no buscaron (abajo). El informe no lo da por nuevo |
| SPEQ y energía | se sostiene | SPEQ leído: 97,7 % y 1,74 veces. En 2610.40287 está la mediana del 54 % con un usuario y la pérdida al agrupar |

**Antecedente.** Seidl y Kriegel, [SIGMOD 1998](https://www.dbs.ifi.lmu.de/Publikationen/Papers/SIGMOD98.pdf) (visto en el buscador, sin leer el artículo): búsqueda por filtro y repaso con el mínimo número de candidatos, usando cotas. Es la misma idea de optimalidad; aquí hay varios niveles de bits. [FEXIPRO](https://www.comp.polyu.edu.hk/~csmlyiu/conf/SIGMOD17_fexipro.pdf) ya la acerca al producto escalar.

## 3. union_riesgo
| Afirmación | Veredicto | Motivo |
|---|---|---|
| T1, suma dentro de la cadena | se sostiene | Prueba correcta; de manual |
| T2, con sistemas incompletos no hay cota | se sostiene | Matiz: el ejemplo solo oculta las **decisiones**. Quien vea los márgenes notaría la erosión. El enunciado sigue siendo cierto: basta otro sistema con las mismas puntuaciones en todo S incompleto y un cambio arbitrario en el total |
| T3, medida directa ≤ suma de cotas | se sostiene | Seguí la multinomial y los casos límite. Exige mismos casos y mismo δ total |
| T4, juntar fallos | se sostiene | La condición c ≤ media − 1 queda cubierta por el término (t+1)/(mn). Necesita m·n casos: con 3 pasos, el 0,100 % cuesta 9.000 ejecuciones de casos, no 3.000 |
| T4 con tamaños distintos | se sostiene | Hacen bien en excluirlo: con 10 y 200 casos, sin corregir, la cota puede fallar casi siempre |
| T5, independencia y solape | se sostiene | Bonferroni y Hunter-Worsley |
| T6, margen | se sostiene | Correcto; hoy sin utilidad demostrada, faltan cotas pequeñas |
| WeightLab 6,269 frente a 7,879 | se sostiene | Cuenta exacta; 96 predicciones y modelos rotos, solo ilustra |
| Ya publicado en 2608.05199 | se sostiene | Leído en parte: teorema 6 (árbol) y observación 3 (Clopper-Pearson directo sobre la unión, K = 2). No vi la desigualdad general de T3 |

**Lo que falta de verdad:** ninguna medida de la cadena completa. Es una buena regla de uso, no un resultado sobre este motor.

## 4. union_coste
| Afirmación | Veredicto | Motivo |
|---|---|---|
| T1 | se sostiene | Aritmética |
| T2, N* | hueco | El álgebra es correcta. «Garantiza amortizar» no: si la comprobación suspende, ese gasto se pierde, y si aprueba, la garantía vale con confianza 1−δ. El factor cuatro es de esta cota y este método de cero fallos |
| T3, auditoría | se sostiene | Minimiza la cota, no el coste exacto. Sin falsas alarmas. Conocido |
| T4, caché, 3,7 preguntas | se sostiene | Rehecho. Solo si las preguntas comparten contexto y no caduca |
| T5, memoria | se sostiene | Correcto |
| T6, ahorros decrecientes | se sostiene | Solo con todos los factores ≤ 1. Si un paso **encarece** algo (procesador, borrador), falla: costes 10 y 10, i = (0,5; 1,5), k = (1; 0,1) ahorran 0 y 9 por separado y 13,5 juntos |
| 22 tokens leídos por escrito | hueco | Ajuste con R² 0,55, equipo cargado y modelo de 0,5B. No sirve para GPU ni 7B, y lo dicen |
| 3,6 y 25,9 millones de preguntas | hueco | Aritmética correcta. D es supuesto y E está dominado por I. Punto 3 |
| WL28, +0,2 % y +1,6 % | falso | Como conversaciones reales. Punto 4 |
| Votos: 5,78 y 4,58 | se sostiene | 3,38 + 0,05 × 48 y 3,38 + 0,05 × 23,9. El 23,9 sale de otro informe que no revisé |

## Qué se puede usar ya
1. Medir la cadena final contra el original (riesgo T3) y contar cada mejora encima de las ya puestas.
2. Exigir siempre la comparación con la mejor alternativa, a igual número de fallos.
3. Si los documentos están en local, mirarlos todos: el umbral corregido lo favorece aún más.
4. No invertir en salir antes de las capas ni en «centinelas» mientras no se midan tiempo y memoria.

## Sin comprobar
Los entrenamientos del método estricto, las medidas con modelos, el ajuste de tiempos, los precios supuestos y las fuentes que los autores vieron solo en el buscador, salvo las citadas arriba.
