# Revisión del área «Núcleo común» (23-12-2026)

## Resultado
Ninguno de los cuatro trabajos es null. **No encontré error en los teoremas principales.** Lo que falla son lecturas que van más allá de lo demostrado o medido:

1. **alarma:** «con un 5 % de auditoría ningún detector ve pronto una subida al doble» es falso si el 5 % es el gasto en marcha normal. Hay un contraejemplo calculado. El «mínimo posible» en casos solo lo es con auditoría fija.
2. **limite:** «una adaptativa gana *solo si*…» es falso tal como está escrito. Y «queda como mucho un 11 %» en votos no es un máximo: con el suelo certificado sale un 27 %.
3. **auditoria:** el suelo «para cualquier diseño» no vale si hay señales gratis. En votos las hay, y su propio T3 da entonces suelo 0.
4. **menosdatos:** «P\* con 700 casos gasta menos que el reparto actual con 1.100» no se distingue del ruido. P\* con una propuesta mala no se midió.

Ninguno debe presentarse como matemática nueva. Nada está confirmado con datos nuevos.

**Método.** Leí los cuatro informes y sus programas, seguí las demostraciones y recalculé cifras con `comprueba.py` (salida en `comprueba.jsonl`). No repetí las simulaciones ni las ejecuciones con datos reales: esas cifras las cotejé con sus registros.

## 1. menosdatos
| Afirmación | Veredicto | Motivo |
|---|---|---|
| T1, umbrales con todos los casos | Se sostiene | Continuidad por la izquierda, R(u\*) ≥ r y u\* ajeno a la muestra: correcto. |
| T2, garantía de P\* | Se sostiene | Suma de márgenes y condición sobre A correctas. Las familias deben fijarse de verdad sin datos. |
| T3, límite inferior | Se sostiene | El cambio de P₀ a Pⱼ es correcto. Solo cubre fallos independientes y una política sin fallos. |
| Reparto delta·π | Se sostiene | Desigualdad de Gibbs. Solo optimiza aceptar sin fallos. |
| Mínimos 217/452 y 437/907 | Se sostiene, incompleto | Recalculados. Solo valen si la buena es la propuesta. |
| 700 casos mejor que 1.100 | Hueco | Documentos: 0,753 ± 0,011 frente a 0,775 ± 0,017. Selector: 0,497 ± 0,042 frente a 0,571 ± 0,056. Diferencias de alrededor de un error típico, y el informe no da los errores. |
| 1 de 5 particiones | Se sostiene | Coincide con el registro. Una sola mejora y con la familia ya conocida. |

**Lo que falta en la tabla de mínimos.** Si la familia buena no es la propuesta, P\* le deja (delta/4)/(M−1):

| Riesgo | Núcleo | Propuesta acertada | Propuesta fallada, M = 14 / 32 / 52 |
|---|---|---|---|
| 2 % | 452 | 217 | 344 / 387 / 412 |
| 1 % | 907 | 437 | 692 / 778 / 828 |

Con 52 familias la ventaja baja a cerca del 9 %.

**Antecedentes.** [Learn then Test](https://ar5iv.labs.arxiv.org/html/2110.01052) (leído con resumen automático, primera mitad) ya usa orden fijo sin exigir riesgo monótono, sobre una rejilla finita. El umbral continuo es una extensión corta. El informe omite el antecedente más cercano que ya consta en `revision/antecedentes.json`: arXiv 2606.30852, que reparte delta entre familias recorridas en orden fijo (según ese archivo; no lo he leído).

## 2. alarma
| Afirmación | Veredicto | Motivo |
|---|---|---|
| T1, avisos ≤ N/A | Se sostiene | A·M + R − i es supermartingala también con reinicios. |
| T2, por qué falla el actual | Se sostiene | 4,22, 2,80 y 0,51 coinciden con el registro; las dos primeras, también a mano. |
| T3, techo de retraso | Se sostiene | Submartingala y salto máximo ln c correctos. Muy holgado. |
| T4a, 0,55 y 0,82 | Se sostiene | Recalculado: 0,549 y 0,817. El 250 son auditorías esperadas **tras el cambio**. |
| «Con 5 % de auditoría ningún detector…» | Falso como regla general | Ver contraejemplo. |
| «Mínimo posible» en casos | Hueco | CUSUM es mínimo por auditoría. En casos, solo con ritmo fijo. |
| Simulaciones | Sin comprobar (no repetidas) | Coinciden con `simula.jsonl` y el programa hace lo descrito. |
| 88,8 % → 91,0 % | Sin comprobar | Deducción con riesgo simulado; el informe lo dice. |

**Contraejemplo** (cálculo exacto por recurrencia). Tramos de 5.000 casos. En cada uno se auditan seguidos todos los casos desde el principio. Se abandona hasta el tramo siguiente si la verosimilitud favorece al riesgo habitual por e²; se avisa si favorece al 2 % sobre el 1 % por 20.

| Riesgo real | Auditoría media | Avisa en el tramo |
|---|---|---|
| 0,41 % (habitual) | 4,2 % | 0,005 % |
| 1 % (promesa) | 22,9 % | 3,4 % |
| 2 % (cambio al empezar el tramo) | 13,3 % | **86,5 %** |

Cumple el 5 % de falsas alarmas por tramo y gasta menos del 5 % en marcha normal, pero detecta el 86,5 %, no el 55 %. No contradice T4a, porque gasta 664 auditorías tras el cambio y no 250. Si el riesgo habitual es ya el 1 %, el gasto sí es alto. Vale para un cambio al empezar el tramo, que es el caso de T4a.

Sus datos apuntan a lo mismo: con cambio en el caso 50.000, la variante variable tiene medias de 9.880 (×2) y 4.048 (×3) casos, por debajo de los «mínimos» 10.420 y 4.540. No es el peor estado inicial, pero basta para no llamarlos mínimos sin más.

## 3. limite
| Afirmación | Veredicto | Motivo |
|---|---|---|
| T1, suelo certificado | Se sostiene | Solo se vigila una política fija; vale para todos los λ a la vez. |
| T2(a) y (b) | Se sostiene | Dualidad correcta. |
| «Gana solo si…» | Falso | Ver contraejemplo. |
| T3, no mejora al oráculo | Se sostiene con una hipótesis por escribir | Si la regla gasta justo α, en P_N puede pasarse. Û debe ser válido también para esas leyes. |
| Lema 4 | Se sostiene | El orden al azar no está comprobado en los datos; el informe lo dice. |
| Diferencia máxima 2·10⁻¹⁶ | Falso, sin consecuencias | `comprueba.txt` dice 2,2·10⁻¹⁵. |
| Techos 40/51, 22/35, 60/69 % | Se sostiene | Coinciden con el registro. El de votos solo limita a políticas por recuentos con orden al azar. |
| Queda como mucho un 11 % en votos | Hueco | 2,03 es una estimación. Con el suelo certificado, 1 − 1,67/2,28 = 27 %. |
| 3.000 y 1.500 casos | Aproximado | Con la fórmula exacta para 1,5α: 3.370 y 1.666. |
| 87 y 409 votos por fallo | Se sostiene | Recalculado de la traza. Con 9 y 13 fallos la incertidumbre es grande. |

**Contraejemplo a «solo si».** Todos los casos son iguales. Parar tras una o tras dos consultas falla con la misma probabilidad α. La regla siempre hace dos. Gasta todo el riesgo y hay un solo grupo, así que no hay precios distintos entre grupos; parar tras una ahorra la mitad. Falta la tercera vía: consultas que no bajan el riesgo. La condición exacta es la de T2(a).

**Antecedente omitido.** Relajar el riesgo permitido en la muestra para obtener una cota inferior del óptimo es de [Luedtke y Ahmed, 2008](https://core.ac.uk/display/100815306) (visto en el buscador, por el resumen). Es más cercano al T1 que las dos fuentes citadas.

## 4. auditoria
| Afirmación | Veredicto | Motivo |
|---|---|---|
| T1, corte sin pérdida | Se sostiene; **ya conocido** | Es muestreo truncado (*curtailed sampling*), clásico en inspección de lotes: [Kundu](https://home.iitk.ac.in/~kundu/curtailed-sampling.pdf) (visto en el buscador). El informe no lo señala. |
| 48,01 → 23,87 votos | Se sostiene | Coincide con el registro; el programa comprueba el veredicto en cada caso y excluye los votos ya pagados. |
| T2, imposible sin horizonte | Se sostiene | Cambio de medida correcto. |
| T3, suelo | Se sostiene | Cadena de divergencias y Jensen correctas. |
| «Suelo para cualquier diseño» | Falso como está en la respuesta | Falta «sin señales gratis». |
| T3b, 7.200 casos con 5 % fijo | Se sostiene | Recalculado: 7.172. |
| T4, cotas | Se sostiene | Tres grupos disjuntos y tiempo de parada correctos. |
| T5, límite | Se sostiene | Bajo sus hipótesis. No dice nada del caso finito. |
| Simulación D = 10.000 | Sin comprobar (no repetida) | Coincide con el registro y con mis cotas exactas. |
| 91,8 % | Sin comprobar | Previsión con el riesgo habitual estimado con 18 fallos. |

Recalculado para el diseño de D = 10.000: retraso 9.992, falsas alarmas ≤ 3,6 %, detección ≥ 90,1 %, gasto 0,0327 y 2,95 veces el suelo. Si el riesgo sube al 2 % en vez del 3 %, la detección garantizada es del 32 %.

**Antecedentes.** Subir la frecuencia tras una señal de aviso es la idea de los gráficos de control con intervalo o tamaño de muestra variable, que cuentan con líneas de aviso (visto en el buscador, por ejemplo [este](https://arxiv.org/pdf/2203.15438)). [Banerjee y Veeravalli](https://arxiv.org/abs/1211.3729) (leído el resumen) limitan la observación previa al cambio y prueban optimalidad asintótica.

## 5. Entre trabajos
- «alarma» y «auditoria» proponen dos diseños de ritmo variable y **no se han comparado con los mismos requisitos**. Hay que hacerlo antes de integrar uno.
- Los dos demuestran por separado que «nunca una falsa alarma» y «retraso acotado» no caben juntos. Es un resultado, no dos.
- Los ahorros del 91,0 % y el 91,8 % son alternativas con supuestos distintos. No se suman.

## 6. Qué corregir
1. alarma: escribir «250 auditorías tras el cambio» y «mínimo con ritmo fijo».
2. limite: cambiar «solo si» por la condición de T2(a); «como mucho 11 %» por «11 % estimado, 27 % con suelo certificado»; corregir 2,2·10⁻¹⁵.
3. auditoria: añadir «sin señales gratis» al suelo y citar el muestreo truncado.
4. menosdatos: dar errores en las curvas y la columna de propuesta fallada; citar 2606.30852.
