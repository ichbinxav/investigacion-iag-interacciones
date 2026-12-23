# Cierre del área «Núcleo común» (23-12-2026)

## Resultado

| Pregunta | Respuesta final |
|---|---|
| Menos casos | **Sí.** Las reglas sencillas se prueban con todos los casos. La tabla aprendida tampoco obliga a apartar casi la mitad: hay una prueba válida si se despliega la mezcla de las tablas sucesivas (teorema C1). Su ahorro real no está medido. |
| Alarma | **Sí** avisa con subidas de 2 o 3 veces, con falsas alarmas acotadas. El «mínimo posible» publicado solo valía con auditoría de ritmo fijo. |
| Límite | **Sí hay un techo calculable:** votos 52 %, con selector 38 %, sin selector 71 %, ya con el error del coste de la regla. Un techo no promete que se alcance. |
| Auditoría | **Cortar cuando el veredicto ya es seguro y no auditar a ritmo fijo.** Solo el corte ya baja el sobrecoste en votos del 70 % al 35 %. |

- Los teoremas numerados de los cuatro trabajos siguen en pie. Se retiran cinco frases y se corrige una cifra.
- La revisión acertó en sus objeciones. Se le escapó que los ahorros del 91,0 % y el 91,8 % no eran comparables: uno incluía el corte de auditoría y el otro no.
- **Nada está confirmado con datos nuevos y nada se presenta como matemática nueva.** `nucleo.py` no se ha tocado.

Lo marcado **[R]** lleva la etiqueta «reparado, sin segunda revisión».

## Qué se retira o corrige

| Trabajo | Decía | Queda |
|---|---|---|
| menosdatos | P\* con 700 casos gasta menos que el reparto actual con 1.100 | **Retirado.** 0,753 ± 0,011 frente a 0,775 ± 0,017, y 0,497 ± 0,042 frente a 0,571 ± 0,056: cerca de un error típico. |
| menosdatos | 217 casos en vez de 452 | **[R]** Solo si la familia propuesta es la buena. Si no, ver la tabla de abajo. |
| alarma | «Con un 5 % de auditoría ningún detector ve pronto una subida al doble» | **Retirado.** [R] Con 250 auditorías **después del cambio** y un 5 % de falsas alarmas, nadie pasa de 0,55 (del 1 % al 2 %). |
| alarma | Mínimo posible: 10.420 y 4.540 casos | **[R]** Mínimo con ritmo fijo del 5 %, y calculado con una rejilla de error no acotado. |
| limite | Una adaptativa gana «solo si» sobra riesgo o hay precios distintos | **Retirado.** [R] Ver la condición exacta abajo. |
| limite | En votos queda como mucho un 11 % sobre el mejor método | **Retirado como máximo.** [R] 11 % estimado; 27 % con el suelo certificado. Las dos cifras mezclan mitades de datos. |
| limite | Diferencia máxima 2·10⁻¹⁶ | 2,2·10⁻¹⁵. Sin consecuencias. |
| auditoria | Suelo «para cualquier diseño» | **Retirado así.** [R] Vale sin señales gratis. Con ellas hay que restar su información (T3); en votos, para el cambio visible estudiado, el suelo es 0 desde unos 6 casos. |

**Comprobación de las objeciones.**
- Repetí a mano los mínimos con propuesta fallada, el 27 % y el suelo 0: son correctos.
- El contraejemplo de auditoría variable no lo volví a ejecutar, pero es coherente: avisar con una razón de 20 limita las falsas alarmas al 5 % (Ville), y abandonar exige unas 124 auditorías limpias, que con riesgo del 2 % ocurren el 8 % de las veces.
- Un cálculo distinto lleva a lo mismo [DEDUCIDO]. Para ver el doble (riesgo habitual 0,41 %) con probabilidad 0,9 en 5.000 casos y un 5 % de avisos falsos por ventana, el suelo T3 es del 4,2 % de auditoría. Un gasto del 5 % no queda excluido.
- Matiz: ese contraejemplo solo detecta así si el cambio llega **al empezar un tramo**. No demuestra que un 5 % baste para cualquier momento.

## 1. Menos casos con la misma garantía

**Qué usar.** Reglas sencillas: P\* tal como está en su informe (teoremas 1 y 2, DEMOSTRADO). Familias y márgenes se escriben antes de ver datos.

**Mínimo para aceptar algo sin fallos observados** [DEMOSTRADO, cuenta exacta; R]:

| Riesgo | Núcleo | Propuesta acertada | Propuesta fallada, con 14 / 32 / 52 familias |
|---|---|---|---|
| 2 % | 452 | 217 | 344 / 387 / 412 |
| 1 % | 907 | 437 | 692 / 778 / 828 |

Con 52 familias y mala propuesta, la ventaja es solo del 9 %.

### Teorema C1. La tabla aprendida sin apartar una parte grande [DEMOSTRADO; R]

**Hipótesis.**
- Casos Z₁…Zₙ independientes y de la misma distribución.
- m, 0 < d < 1 y 0 < r < 1 fijados sin datos; K = n − m.
- Para cada i > m, la política πᵢ se aprende solo con los casos anteriores a i.
- Rᵢ es su riesgo real, Fᵢ ∈ {0,1} su fallo en el caso i, S = ΣFᵢ y R̄ la media de los Rᵢ.

**Regla.** Aceptar si S/K < r y K·kl(S/K, r) ≥ ln(1/d). Lo que se despliega es la **mezcla**: en cada caso nuevo se sortea una de las K políticas. Su riesgo es R̄.

**Enunciado.** P(aceptar y R̄ > r) ≤ d.

**Demostración.**
1. kl(·, r) decrece en [0, r]. Por tanto se acepta si y solo si S ≤ k, con k el mayor entero que cumple la regla. Si no hay ninguno, nunca se acepta. k depende solo de K, r y d.
2. Sea p = k/K < r y a = p(1−r)/(r(1−p)), que está en [0, 1). Se toma 0⁰ = 1.
3. Sea M el producto de los factores a^{Fᵢ}/(1 − Rᵢ(1−a)). Dado el pasado, Rᵢ está fijado y E[a^{Fᵢ}] = 1 − Rᵢ(1−a), luego cada factor vale 1 de media. El denominador solo se anula si a = 0 y Rᵢ = 1; ahí el fallo es seguro y se define el factor como 0. En todo caso E[M] ≤ 1.
4. x ↦ ln(1 − x(1−a)) es cóncava y decreciente. Por Jensen, si R̄ > r, el producto de los denominadores es ≤ (1 − R̄(1−a))^K ≤ (1 − r(1−a))^K.
5. Si además S ≤ k, entonces a^S ≥ a^k y M ≥ a^k/(1 − r(1−a))^K. Como 1 − r(1−a) = (1−r)/(1−p), ese valor es exp(K·kl(p, r)) ≥ 1/d. (Si k = 0, el suceso exige S = 0 y ningún denominador es nulo, salvo con probabilidad 0.)
6. Por Markov, P(M ≥ 1/d) ≤ d. ∎

**La prueba binomial del núcleo no sirve aquí** [contraejemplo exacto]. Un adversario que elige cada riesgo viendo el pasado, con riesgo medio ≥ r:

| r, K, k | Binomial promete | Peor caso alcanzado | Prueba de C1 |
|---|---|---|---|
| 0,2, 25, 2 | 0,098 | **0,121** | 0,251 |
| 0,3, 16, 2 | 0,099 | **0,123** | 0,253 |
| 0,2, 30, 3 | 0,123 | **0,161** | 0,333 |

Con k = 0 las tres coinciden. La prueba de C1 nunca fue superada en los seis casos calculados.

**Casos de prueba para aceptar con probabilidad 0,8**, margen 0,025 [cálculo exacto, suponiendo riesgo constante]:

| Promesa | Riesgo real | Binomial, con casos apartados | C1 | Total si se aparta el 55 % | Total C1 si m = 10 % |
|---|---|---|---|---|---|
| 1 % | 0,25 % | 874 | 1.209 | 1.943 | 1.344 |
| 1 % | 0,5 % | 2.470 | 3.595 | 5.489 | 3.995 |
| 2 % | 0,5 % | 436 | 603 | 969 | 670 |
| 2 % | 1 % | 1.233 | 1.794 | 2.740 | 1.994 |

Son entre un 27 % y un 31 % menos de casos.

**Precio y límites.**
- La mezcla incluye tablas aprendidas con pocos casos, y su coste es la media de todas. Puede ahorrar menos que la última tabla. **No está medido.**
- Desplegar solo la última tabla no queda cubierto.
- Con L niveles de prudencia hay que usar d/L en cada uno. El truco del orden fijo no vale: cuál es el primer nivel malo depende de los datos.
- Dentro de P\*, C1 ocupa la parte de la tabla y sus márgenes se suman igual.

### Mirar varias veces y parar antes [DEMOSTRADO; R]
Para cada umbral u, sea W_n(u) = Σ_a w_a·a^{N(u)}/(1−r(1−a))ⁿ, con a ∈ [0,1) y pesos w_a que suman 1, todo fijado sin datos. Se acepta u en el momento n si todo u' ≥ u ha llegado alguna vez a 1/d.

*Prueba.* Es el teorema 1 con otra prueba en el umbral límite u\*, donde R(u\*) ≥ r. Cada factor a^F/(1−r(1−a)) tiene media ≤ 1, así que W_n(u\*) es una supermartingala no negativa que empieza en 1. Por Ville llega alguna vez a 1/d con probabilidad ≤ d, y aceptar un umbral malo lo exige. ∎

**No sale gratis.** Con cinco apuestas iguales (0; 0,2; 0,4; 0,6; 0,8), promesa del 2 % y margen 0,05, sin fallos pide 200 casos en vez de 149. Con riesgo real del 1 % para de media a los 1.098, frente a 969 con número fijo. Solo compensa si no se sabe cuántos casos harán falta.

**Antecedentes** [CONOCIDO]
- [Learn then Test](https://arxiv.org/pdf/2110.01052): orden fijo.
- [2606.30852](https://arxiv.org/abs/2606.30852): certifica una familia aprendida y otra fija, y despliega la más barata (leí el resumen; el reparto de delta consta en `revision/antecedentes.json`). El informe original lo omitía.
- C1 es una versión de la validación progresiva con mezcla al azar, de [Blum, Kalai y Langford](https://www.ri.cmu.edu/pub_files/pub1/blum_a_1999_1/blum_a_1999_1.pdf) (vista solo en el buscador).

## 2. Un aviso que sí salta

**Respuesta.** `nucleo_alarma/detector.py`, con esta garantía: falsas alarmas esperadas en N casos ≤ N/A (DEMOSTRADO). El actual pierde capital de media por debajo de 4,22 veces la promesa del 1 % (2,80 veces la del 2 %), y por eso no vio el cambio de 3,44 veces en votos.

| Subida, promesa 1 % | Retraso medio, ritmo fijo del 5 %, peor inicio, A = 100.000 | Mínimo **con ese mismo ritmo** |
|---|---|---|
| ×2 | 14.756 casos | unos 10.420 |
| ×3 | 6.313 casos | unos 4.540 |

Auditando a ritmo variable se puede bajar de esos «mínimos». El suelo general es el T3 de «auditoria».

**Comparación que faltaba: detector con ritmo variable frente a centinelas y ráfaga** [MEDIDO en simulación; R].

Mismos requisitos: promesa 1 %, riesgo habitual 0,35 %, riesgo malo 3 %, falsas alarmas ≤ 5 % por 100.000 casos. El detector se ajustó con unas semillas y se juzgó con otras (4.000 cambios).

| Retraso D | Detector: auditorías/caso, detección | Centinelas y ráfaga: auditorías/caso, detección |
|---|---|---|
| 5.000 | 0,061, 94,4 % | 0,075, 95,4 % |
| 10.000 | 0,028, 90,0 % | – |
| 10.000 | 0,037, 96,3 % | 0,032, 95,9 % |
| 20.000 | 0,0134, 89,7 % | ≤ 0,0141, ≥ 90,6 % (cotas, sin simular) |

**No hay un ganador claro.** La diferencia de fondo es la garantía:
- Centinelas y ráfaga: detección demostrada para cualquier pasado, pero solo para el riesgo malo elegido.
- Detector: detección medida solo empezando de cero. A cambio no hay que decir cuánto subirá el riesgo. Si sube solo al 2 %, detectó entre el 39 % y el 70 % en 10.000 casos; el otro garantiza un 32 %.

**Recomendación** [DEDUCIDO]: centinelas y ráfaga si se conoce el daño que hay que ver y su plazo; el detector si no se conoce.

## 3. Cuánto se puede ganar como máximo

**Condición exacta** [DEMOSTRADO, T2(a)]. La regla es óptima si y solo si existe un precio λ ≥ 0 por fallo para el que minimiza coste + λ·fallo en la clase, con λ(α − ρ) = 0. Si no existe, algo la mejora. Tres vías suficientes [R]:
1. Queda riesgo sin gastar y gastarlo ahorra coste.
2. Dos grupos distinguibles pagan precios distintos por evitar un fallo.
3. Hay consultas que no bajan el riesgo. Si quitarlas ahorra s por caso sin subirlo, el coste baja s con el mismo riesgo. Es la vía que faltaba.

**Techos con el error del coste de la regla incluido** [MEDIDO, solo desarrollo; R]:

| Aplicación | Coste de la regla (error típico) | Suelo certificado | Techo estimado | Techo publicado | **Techo con ambos errores** |
|---|---|---|---|---|---|
| Votos, por recuentos | 3,407 (0,030) | 1,669 | 40 % | 51 % | **52 %** |
| Con selector, oráculo | 411,6 (9,9) | 268,9 | 22 % | 35 % | **38 %** |
| Sin selector, oráculo | 756,1 (16,3) | 232,2 | 60 % | 69 % | **71 %** |

Última columna: 1 − suelo/(coste + 1,96 errores). Confianza conjunta aproximada, 92,5 %: el suelo está certificado, el coste usa la aproximación normal. El techo de votos solo limita a políticas por recuentos y supone orden al azar, que no se ha comprobado.

### Teorema 3, sin la hipótesis que faltaba [DEMOSTRADO; R]
**Objeción correcta.** Si la regla gasta justo α, en la ley empírica P_N puede pasarse, y el techo no tiene por qué valer allí. Si ρ < α no hay problema: por la ley de los grandes números cumple en P_N con probabilidad tendente a 1.

**Reparación para ρ = α.**
1. Sea f el fallo medio de la regla en cada caso. Si f es constante, su riesgo en P_N es exactamente α y no hay nada que arreglar.
2. Si no, se usa Q_N, que da a cada caso de la muestra un peso proporcional a 1 − εf, con ε = N^(−1/4).
3. El riesgo de la regla en Q_N es f̄ − ε·Var_N(f)/(1 − εf̄), con f̄ y Var_N su media y varianza en la muestra.
4. f̄ − α es del orden de N^(−1/2), y lo restado, de N^(−1/4). Luego la regla cumple en Q_N con probabilidad tendente a 1.
5. Los pesos de Q_N difieren de 1/N en un factor 1 + O(ε). Los costes y riesgos medios cambian en ese mismo factor, así que el paso 3 de la prueba original vale igual con su holgura ζ.
6. La distancia entre n casos de Q_N y n casos de P_N es ≤ n·O(ε) → 0, con n fijo. El resto de la prueba no cambia. ∎

Basta, pues, que el techo sea válido para las leyes en que la regla cumple el riesgo.

**Antecedente que faltaba** [CONOCIDO]: relajar el riesgo en la muestra para obtener una cota inferior es de [Luedtke y Ahmed, 2008](https://core.ac.uk/display/100815306) (resumen, visto en el buscador).

**Qué hacer** [DEDUCIDO]
- Votos: no está cerrado; queda entre un 11 % estimado y un 27 % certificado sobre el mejor método conocido.
- Con selector: prioridad baja.
- Sin selector: es donde más sitio hay, sin saber cuánto es alcanzable.

## 4. Auditar al menor coste

1. **Cortar cada auditoría cuando el veredicto ya sea seguro.** En votos, 48,01 → 23,87 votos con el mismo resultado (DEMOSTRADO y MEDIDO). Es muestreo truncado, [ya conocido](https://home.iitk.ac.in/~kundu/curtailed-sampling.pdf) (visto en el buscador). Exige saber de antemano el total de votos.
2. **Ritmo variable**, con uno de los dos diseños de la sección 2.
3. **Fijar un horizonte.** Falsas alarmas acotadas para siempre y retraso acotado no caben juntos (DEMOSTRADO). «alarma» y «auditoria» lo prueban por separado: es un solo resultado.

**Suelo** [DEMOSTRADO]: sin señales gratis, unas ln(1/β)/(D·kl(θ,ρ)) auditorías por caso. Los diseños finitos quedan entre 2,6 y 6,4 veces por encima en votos con riesgo malo del 3 %.

**Ahorro en votos con la misma cuenta para todos** [DEDUCIDO de desarrollo; R]. Referencia 51,43 votos, política 3,42 y auditoría cortada a 23,87:

| Auditoría | Auditorías/caso | Ahorro |
|---|---|---|
| Actual, sin corte | 0,050 | 88,7 % |
| Actual, **con corte** | 0,050 | 91,0 % |
| Centinelas y ráfaga, D = 10.000 | 0,0327 | 91,8 % |
| Detector variable, D = 10.000 | 0,0280 | 92,1 % |

Casi toda la mejora viene del corte, que es lo más simple. El riesgo habitual sale de solo 18 fallos.

## Qué queda abierto
1. Confirmarlo todo con casos nuevos y familias escritas antes. La mitad de examen ya está usada.
2. Medir cuánto cuesta la mezcla de C1 frente a la última tabla.
3. El óptimo de auditoría con retraso finito, y una detección demostrada del detector para cualquier pasado.
4. Un techo mejor que el oráculo en documentos: exige un supuesto comprobable.
5. Comprobar si los votos llegan en orden al azar.
6. Bajar el precio de probar muchas familias parecidas.
7. Votos, semilla 1, con P\* completo: sigue sin medir.
8. Integrar algo en el núcleo: no se ha hecho.

## Archivos
- `cierre.py`: prueba para mirar varias veces (`progresiva`) y comparación de alarmas (`alarma D detección`).
- `adaptativa.py`: contraejemplo y tamaños de C1. `costes.py`: error del coste de las reglas.
- `cierre.jsonl`: todas las salidas. `corre.sh`: lanza con turno y corta a los 58 segundos.

No repetí las simulaciones ni las medidas de los cuatro trabajos. El ajuste del detector probó pocas opciones, así que su gasto puede mejorarse.
