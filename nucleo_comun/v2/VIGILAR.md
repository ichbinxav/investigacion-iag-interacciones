# Vigilar, versión 2 (23-12-2026)

Código: "vigilancia.py" (344 líneas). Pruebas: "prueba_vigilancia.py". Resultados: "vigilancia.jsonl" (la última línea es el resumen). Solo se usó la mitad de desarrollo.

## Respuesta

- **Avisa donde la versión 1 no avisaba.** Con el riesgo al triple, hecho con casos reales, avisa dentro del retraso prometido en el 95,1 % de 4.800 repeticiones (promesa: 90 %; la peor tanda, 91,3 %). El Ejecutor de la versión 1 lo hace en el 20-33 % (votos) y el 57-68 % (documentos y selector) en ese mismo plazo.
- **Gasta menos que la versión 1** con el ajuste recomendado (como mucho un 5 % de casos auditados, garantizado): 34-35 % menos en votos, 1,3 % menos en documentos y un 4 % menos en selector, auditoría incluida.
- **Falsas alarmas:** 0 en 4.000 órdenes sin cambio (versión 1: 13) y 3 en 1.300 tramos de 100.000 casos. La garantía permitía una media de 0,05 por tramo, 65 en total.
- **Dónde pierde.** En documentos, con un cambio muy grande y ese mismo ajuste, la mediana mejora (141-200 casos frente a 192-207) pero la cola empeora (percentil 90: 440-585 frente a 364-522). Y con el primer ajuste que probé (10 % de sobrecoste en todas) documentos gasta entre un 0,7 % y un 2,3 % **más** que la versión 1.
- **El retraso es largo cuando el riesgo prometido es pequeño.** En votos (1 %), ver una subida al 3 % pide unos 550 casos auditados. Con un 5 % de auditoría garantizado son 10.962 casos. Para ese retraso gasta 1,6 veces el mínimo de auditorías demostrado para cualquier método.

## Qué hace

1. **Centinelas.** Un caso al azar de cada bloque de m se audita. La posición se sortea al empezar el bloque, sin mirar ningún caso.
2. **Ráfaga.** Si un centinela falla, se audita todo lo que sigue. La ráfaga lleva su cuenta (auditorías, fallos) y se suelta cuando su propia mezcla de apuestas baja de `suelta` (0,2 en los diseños que salen) o a las n2 auditorías.
3. **Detector.** El de "investigacion/nucleo_alarma/detector.py": apuestas mezcladas para subidas de 1,5, 2, 3, 5 y 10 veces, con reinicio. Cambia el reloj: recibe masa ε por caso y masa 1 por cada centinela fallido, en vez de 1 por caso. Avisa cuando la media llega al umbral A. Solo avisa él.
4. **Auditoría cortada.** Se sigue la referencia desde la parada y se para en cuanto `veredicto(parada, ahora)` dice que el resultado ya es seguro. Es un método opcional del adaptador, o un argumento. Sin él, se llega al final.
5. **Al avisar**, vuelve a la referencia. `rearma()` devuelve la política, tras probar otra vez su riesgo con casos nuevos.
6. **Registro.** Una línea por caso, encadenada con SHA-256. `verifica` comprueba la cadena, repite la vigilancia y, con el adaptador, repite cada decisión.

`disena(riesgo, tasa, entre)` elige m, n2, `suelta` y A en un segundo y devuelve el retraso prometido. Probé también exigir varios fallos en una ventana de centinelas (el diseño de "investigacion/nucleo_auditoria"): con ráfagas que se sueltan, un solo fallo salió siempre mejor y lo dejé fijo.

```python
import vigilancia as V
med = V.mide_costes(ad, pol, casos_resueltos, veredicto)     # costes de política y de auditoría; falla si el veredicto anticipado se equivoca
d = V.disena(riesgo, tasa=0.05, entre=2e6)                   # o tasa=V.tasa_para(sobrecoste, med); d['D'] es el retraso prometido
v = V.Vigilante(ad, pol, riesgo, diseno=d, semilla=7, registro=open('registro.jsonl', 'w'), veredicto=veredicto)
nodo, coste = v.caso(c)                                      # v.alarma: ya trabaja con la referencia
v.cierra(); V.verifica(open('registro.jsonl'), ad, pol, veredicto)
```

Acepta sin cambios `ad_votos`, `ad_documentos` y `ad_selector`. Acepta la política de la versión 1, una política ajena con solo `decide` y `corre` (probada: regla de dos rasgos) y la de "nucleo2.py" tal como estaba a las 12:21 (probada solo con el adaptador de juguete). Para esta última, el sorteo de cada caso sale de la semilla del registro, así que se puede repetir. Para votos, `V.veredicto_votos(ad)` da el veredicto anticipado sin tocar el adaptador.

## Garantías

**Notación.** Los casos atendidos con la política se numeran 1, 2, … F_i = 1 si la política falla en el caso i. «El pasado» de i es todo lo ocurrido antes: fallos vistos o no, y los sorteos del vigilante, incluido el del bloque en curso. r es el riesgo prometido. Apuesta c: L_c(1) = c, L_c(0) = (1−cr)/(1−r). Parámetros: ε = r/m y A ≥ entre·2r/m (se redondea hacia arriba).

- **(H0) Marcha buena:** P(F_i = 1 | pasado) ≤ r en cada caso. No pide independencia ni riesgo constante. Sí pide que el caso no dependa de si va a ser auditado.
- **(H1) Cambio desde ν:** P(F_i = 1 | pasado) ≥ q para todo i ≥ ν. Aquí q = 3r.
- **(HA)** La auditoría dice la verdad.

### G1. Falsas alarmas — DEMOSTRADO
**Enunciado.** Con H0 y HA, el número M_N de avisos en los primeros N casos atendidos con la política cumple **E[M_N] ≤ (N + m)/entre**, para todo N, con rearmes incluidos. Por tanto P(algún aviso en N casos) ≤ (N + m)/entre. Con entre = 2 millones: como mucho un 5 % cada 100.000 casos.

**Demostración.** Sea δ_i la masa sumada antes del caso i: ε, más 1 si el caso i−1 fue un centinela fallido. Depende solo del pasado, igual que la decisión de auditar. Sea R_i la media de los R_c con la masa pendiente incluida, y R̃_i su valor antes de un posible reinicio.
1. L_c es lineal y creciente y vale 1 de media cuando el riesgo es r. Con H0, E[L_c(F_i) | pasado] ≤ 1. Sin auditar el factor es 1. Luego E[R̃_i | pasado] ≤ R_{i−1} + δ_i.
2. Sea Z_i = A·M_i + R_i − Σ_{j≤i} δ_j. Sin aviso, R_i = R̃_i. Con aviso, R̃_i ≥ A, M sube uno y R_i = 0, así que A·M_i + R_i ≤ A·M_{i−1} + R̃_i. Un rearme pone R a 0 y solo baja Z. Luego E[Z_i | pasado] ≤ Z_{i−1}, y A·E[M_N] ≤ E[Σ_{j≤N} δ_j].
3. En N casos hay como mucho ⌈N/m⌉ centinelas (los bloques no se reinician) y cada uno falla con probabilidad ≤ r. Así E[Σδ] ≤ εN + r(N/m + 1) ≤ (N + m)·2r/m ≤ (N + m)·A/entre. ∎

Es el teorema 1 de "investigacion/nucleo_alarma/INFORME.md" con su «generalización inmediata» (masa cualquiera fijada antes del caso). Lo propio es contar la masa de los disparos.

*Comprobado.* Árbol completo de posibilidades en seis casos pequeños, dos con riesgo no constante (uno depende del pasado): E[M_N] entre 0 y el 39 % de la cota. Con fallos simulados y el diseñador real: 0,59 avisos por tramo frente a una cota de 1,00.

### G2. Retraso — DEMOSTRADO
**Enunciado.** Con H1 y HA, para todo ν y todo pasado en el que la política siga en uso,

 P(aviso en los D casos que empiezan en ν) ≥ Σ_{j≥1} q(1−q)^{j−1} · C[min(n2, D + 1 − (j+1)m)],

con C[n] = 0 si n ≤ 0 y, si no, la probabilidad de que la mezcla de apuestas, partiendo de masa 1 y con fallos independientes de probabilidad q, llegue a A en n auditorías o menos sin bajar antes de `suelta`. `cruces` calcula C exacta y `retraso` da el menor D que deja la suma en 1 − β o más (β = 10 %). Ese D es el **retraso prometido**.

**Demostración.**
1. *Acoplamiento.* Se escribe F_i = 1{U_i ≤ θ_i}, con U_i uniformes independientes y θ_i ≥ q fijado por el pasado, y G_i = 1{U_i ≤ q}. Entonces G_i ≤ F_i y los G_i posteriores a ν son independientes de probabilidad q.
2. *Disparo.* Los bloques completos posteriores a ν tienen cada uno un centinela, en posición independiente de los casos. Sea J el primero cuyo centinela tiene G = 1: P(J = j) = q(1−q)^{j−1}. Ese centinela cae como tarde en el caso ν + (J+1)m − 2. Como F ≥ G, el primer disparo posterior a ν, S, no es más tardío.
3. *Ráfaga.* En S se suma masa 1 y se abre una ráfaga. Mientras esté abierta se audita todo. Con los fallos G, tras n auditorías con k fallos su mezcla vale (1/|C|)Σ_c c^k((1−cr)/(1−r))^{n−k}; con F tiene los mismos fallos o más, así que su mezcla es mayor o igual: no se suelta antes y, si la de G llega a A, la media del detector, que es al menos la mezcla de la ráfaga, también. Dado todo lo ocurrido hasta S, los G posteriores son nuevos: la probabilidad de aviso en las n auditorías siguientes es ≥ C[min(n, n2)]. Un aviso anterior, posterior a ν, también cuenta.
4. Quedan D − 1 − (S − ν) ≥ D + 1 − (J+1)m casos tras S dentro del plazo, y C no decrece. Se toma la media sobre J. ∎

*Comprobado.* Con fallos simulados y un diseño pequeño: aviso en plazo en el 96,7 % de 1.492 repeticiones (promesa: 90 %). Con casos reales, abajo.

### G3. Gasto de auditoría — DEMOSTRADO
**Enunciado.** Con H0, las auditorías esperadas en los primeros N casos son ≤ ⌈N/m⌉·(1 + r·ℓ_r), donde ℓ_θ es la duración media de una ráfaga con fallos independientes de probabilidad θ si nunca hubiera aviso (`largos`). `gasto(d, θ)` da (1 + θ·ℓ_θ)/m. El diseño cumple gasto(d, r) ≤ `tasa`.

**Demostración.** Hay ⌈N/m⌉ centinelas como mucho. Cada ráfaga la abre un centinela fallido y dura, como mucho, lo que tarda su cuenta en bajar de la frontera, que no decrece si se cambian aciertos por fallos. Acoplando F_i ≤ H_i, con H_i independientes de probabilidad r, «el centinela s falla y su ráfaga dura t» queda acotado por lo mismo con H, donde el fallo y la duración son independientes: r·ℓ_r por centinela. ∎

*Comprobado.* Árbol completo: gasto exacto entre el 55 % y el 65 % de la cota. En los tramos largos, lo medido coincide con `gasto(d, tasa real)`: 0,0143 frente a 0,0142 en votos y 0,0334 frente a 0,0338 en documentos.

### G4. Auditoría cortada — DEMOSTRADO para votos, con una hipótesis
Si `veredicto` solo responde cuando el resultado de la referencia ya está fijado por lo consultado, la auditoría cortada da el mismo fallo que la entera y no cuesta más. Para votos es el teorema T1 de "investigacion/nucleo_auditoria/INFORME.md": con d = mejor cuenta ajena − cuenta elegida y q votos por llegar, acierto seguro si d ≤ −q y fallo seguro si d > q. **Hipótesis:** se sabe de antemano cuántos votos tendrá el panel.

*Medido.* `mide_costes` compara las dos auditorías caso por caso y falla si difieren: coincidieron en las tres mitades de ajuste (2.572 imágenes cada una) y con las dos políticas. El coste baja de 48,1 a 23,9 votos por caso auditado. En documentos y selector no hay veredicto anticipado: saber si falta evidencia exige la respuesta.

### G5. Registro — qué demuestra y qué no
- **Cadena.** Cada línea lleva 64 bits de SHA-256(huella anterior + línea) y el cierre lleva la huella entera. Cambiar, borrar o reordenar líneas sin rehacer todo lo posterior se detecta, salvo colisión.
- **Reglas.** Con la semilla, el diseño y los fallos apuntados, la vigilancia es determinista. `verifica` la repite: si pasa, se auditó exactamente lo que tocaba y cada disparo, aviso y vuelta a la referencia es el debido. No necesita datos.
- **Decisiones.** Con adaptador y política, repite cada caso y compara pasos, costes y fallos.
- **No demuestra** que las auditorías apuntadas sean ciertas si nadie las repite: un operador que apunta fallos falsos pero coherentes pasa las dos primeras comprobaciones y solo cae en la tercera. Publicar la huella final impide reescribir después.

*Medido.* Cinco manipulaciones, tres de ellas rehaciendo la cadena entera: detectadas las cinco. Auditorías falsas pero coherentes: pasan sin datos y caen con el adaptador. Registros reales de votos, documentos y selector: correctos y repetidos caso por caso. Ocupan entre 71 y 76 bytes por caso.

### G6. Subidas menores que el triple — DEMOSTRADO, holgado
Para toda q con alguna apuesta ganadora (desde 1,23 veces la promesa con r = 1 %), la media de casos hasta el aviso es ≤ m·(1 + mín_c [ln(A·|C|/ε) + ln c]/g_c(q)), con g_c(q) = q ln c + (1−q) ln((1−cr)/(1−r)). Es el teorema 3 de "investigacion/nucleo_alarma/INFORME.md" con masa ε en vez de 1 y un centinela por bloque (`retraso_medio`). Para votos con el ajuste recomendado da 132.149 casos al triple y 434.148 al doble: cierto, pero muy por encima de lo medido.

### Mínimo posible — referencia
Por el teorema T3 de "investigacion/nucleo_auditoria/INFORME.md", con ese retraso cualquier vigilancia necesita en marcha buena al menos 0,0119 auditorías por caso si el riesgo habitual es la mitad del prometido (votos). Este diseño gasta 0,0193: **1,6 veces el mínimo**. El de dos ritmos de aquel informe estaba entre 2,6 y 6,4 veces.

## Retraso que se puede prometer si el riesgo sube al triple

Probabilidad ≥ 90 %, sea cual sea el pasado (G2). Falsas alarmas: E ≤ (N + m)/2.000.000 (G1). El retraso solo depende del riesgo prometido y de la tasa de auditoría garantizada: aproximadamente 5,5/(tasa·r).

| Auditorías por caso, garantizadas (G3) | r = 1 % (votos) | r = 2 % (documentos, selector) |
|---|---:|---:|
| 0,5 % | 99.944 | 49.448 |
| 1 % | 50.852 | 25.163 |
| 2,5 % | 21.108 | 10.400 |
| **5 %** | **10.962** | **5.415** |
| 10 % | 5.872 | 2.916 |
| 20 % | 3.391 | 1.698 |

Lo que cuesta cada fila, sobre el coste de la política, si el riesgo es justo el prometido (con riesgo a la mitad, un 39 % de eso):

| | Política | Auditoría | 2,5 % | **5 %** | 10 % |
|---|---:|---:|---:|---:|---:|
| Votos | 3,37 votos | 23,9 (cortada) | 17,7 % | **35,4 %** | 70,9 % |
| Documentos | 733 tokens | 367 | 1,3 % | **2,5 %** | 5,0 % |
| Selector | 491 tokens | 619 | 3,2 % | **6,3 %** | 12,6 % |

**Propuesta para el criterio:** tasa garantizada del 5 % en las tres, es decir, nunca más casos auditados que la versión 1. Retraso prometido: **10.962 casos en votos y 5.415 en documentos y selector.** Con una falsa alarma de media cada 100.000 casos (entre = 100.000) bajarían a 10.071 y 5.025.

## Pruebas con casos reales de desarrollo

**Cómo.** Cada semilla parte el desarrollo en dos mitades. Una ajusta la política (la regla sencilla más barata que pasa la prueba de riesgo de "banco.py") y mide los costes. La otra juzga. Tres semillas; votos 2.572 + 2.573 imágenes, documentos y selector 786 + 787 preguntas. Cada caso se resuelve de verdad una vez con el código de producción y se recuerda, para poder repetir órdenes. El Ejecutor de la versión 1 corre sin tocar, con su 5 % de auditoría.

**Políticas.** Votos: «ventaja de 3 votos» (falla un 0,27-0,43 % en el juez) y la regla de dos rasgos del competidor (0,62-0,66 %; dos semillas). Documentos: «enlace con umbral» (0,89-1,65 %). Selector: tamaño fijo (0,25-1,52 %).

### Sin cambio y coste total, tasa garantizada del 5 %

200 órdenes del juez por semilla; el cociente lleva su intervalo del 95 %.

| | Votos, ventaja 3 | Votos, dos rasgos | Documentos | Selector |
|---|---|---|---|---|
| Coste de la política sola | 3,47 / 3,38 / 3,39 | 2,43 / 2,33 | 742 / 743 / 823 | 506 / 486 / 431 |
| Coste total, versión 2 | 3,79 / 3,79 / 3,76 | 2,97 / 2,87 | 752,5 / 749,8 / 829,7 | 514,0 / 493,9 / 451,2 |
| Coste total, versión 1 | 5,84 / 5,76 / 5,77 | 4,85 / 5,42 | 762,3 / 760,1 / 841,5 | 538,3 / 516,4 / 469,4 |
| Versión 2 entre versión 1 | 0,649 [0,642; 0,659], 0,659 [0,647; 0,672], 0,651 [0,641; 0,661] | 0,612 [0,590; 0,637], 0,529 [0,463; 0,597] | 0,987 [0,983; 0,992], 0,987 [0,984; 0,989], 0,986 [0,981; 0,990] | 0,955 [0,953; 0,957], 0,957 [0,954; 0,960], 0,961 [0,945; 0,975] |
| Sobrecoste de auditar, v2 | 9,3 / 12,2 / 10,6 % | 22,3 / 22,9 % | 1,4 / 1,0 / 0,8 % | 1,6 / 1,7 / 4,7 % |
| Sobrecoste de auditar, v1 | 68,3 / 70,3 / 70,0 % | 100 / 132 % | 2,8 / 2,4 / 2,2 % | 6,4 / 6,3 / 8,9 % |
| Ahorro sobre la referencia, v2 (v1) | 92,6-92,7 % (88,6-88,8 %) | 94,2-94,4 % (89,5-90,6 %) | 34,2 / 30,8 / 27,0 % (33,3 / 29,9 / 25,9 %) | 55,4 / 54,8 / 60,6 % (53,3 / 52,7 / 59,0 %) |
| Falsas alarmas en órdenes, v2 / v1 | 0 / 0 de 600 | 0 / 3 de 400 | 0 / 3 de 600 | 0 / 1 de 600 |
| Falsas alarmas en tramos de 100.000 | 0 de 300 | 0 de 200 | 3 de 300 | 0 de 300 |

En votos con dos rasgos, parte de la ventaja viene de las tres falsas alarmas de la versión 1, que la dejan en la referencia.

Las tres falsas alarmas de los tramos largos son de documentos, semilla 0, donde la política falla un 1,65 % con un 2 % prometido. La garantía es una media de 0,05 por tramo: 3 de 100 está dentro.

### Riesgo al triple exacto, con casos reales

Se sortean casos del juez de modo que falle justo el triple de lo prometido; 150 repeticiones desde el arranque y 150 tras 5.000 casos normales, por semilla.

| | Retraso prometido | Avisa en plazo (peor tanda) | Mediana de casos | Fallos antes del aviso, mediana (p90) | Versión 1 en ese plazo |
|---|---:|---:|---:|---:|---:|
| Votos, ventaja 3 | 10.962 | 94,2 % (92,0 %) de 900 | 2.728-3.272 | 79-92 (237-280) | 25-33 % |
| Votos, dos rasgos | 10.962 | 95,0 % (92,7 %) de 600 | 2.539-2.864 | 71-86 (177-290) | 20-28 % |
| Documentos | 5.415 | 94,6 % (91,3 %) de 900 | 1.180-1.580 | 72-98 (210-291) | 57-62 % |
| Selector | 5.415 | 96,0 % (94,0 %) de 900 | 1.326-1.592 | 77-100 (198-269) | 62-68 % |

### Cambios reales

100 repeticiones por semilla: media vuelta al juez en marcha normal y después el cambio. Casos hasta el aviso: mediana / percentil 90 / máximo.

**Votos, pasar a las imágenes difíciles** (acuerdo menor de 0,9; 310-340 imágenes del juez). El riesgo sube a 2,1, 3,6 y 2,8 veces lo prometido según la semilla: no siempre llega al triple.

| Política, subida | Versión 2: casos | Fallos antes del aviso | Versión 1 (tope 20.000 casos) |
|---|---|---|---|
| Ventaja 3, ×2,06 | 6.746 / 18.294 / 55.160 | 138 / 363 / 1.121 | no avisa en ninguna de 99 |
| Ventaja 3, ×3,55 | 2.608 / 6.929 / 17.137 | 91 / 233 / 580 | avisa en el 14 % |
| Ventaja 3, ×2,81 | 3.318 / 10.011 / 15.752 | 92 / 276 / 424 | avisa en el 5 % |
| Dos rasgos, ×4,71 | 1.479 / 5.161 / 8.573 | 69 / 244 / 402 | 68 %; mediana 11.376 |
| Dos rasgos, ×5,16 | 1.717 / 3.708 / 6.844 | 88 / 199 / 338 | 91 %; mediana 6.152 |

La versión 2 avisó en las 500 repeticiones. En la de ×3,55 el máximo (17.137) pasa del retraso prometido y el percentil 90 no: es lo que dice la promesa.

**Documentos, puntuación barajada.** El riesgo pasa a 16-18 veces lo prometido. Las dos versiones avisan siempre.

| Ajuste de la versión 2 | Coste frente a v1 | Versión 2: casos | Fallos antes | Versión 1: casos | Fallos antes |
|---|---|---|---|---|---|
| Tasa 5 % (recomendado) | 0,986-0,987 | 141 / 440 / 997; 152 / 522 / 998; 200 / 585 / 1.067 | 51, 51, 66 | 194 / 364 / 574; 192 / 391 / 834; 207 / 522 / 738 | 67, 65, 66 |
| Tasa 10 % | 1,002; 0,995; 0,991 | 84 / 251 / 604; 134 / 403 / 693; 102 / 318 / 652 | 30, 50, 32 | las mismas | |
| Sobrecoste 10 % (tasa 20 %) | 1,023; 1,017; 1,007 | 50 / 134 / 359; 43 / 125 / 223; 62 / 162 / 229 | 18, 15, 20 | las mismas | |

Con el mismo tope de auditorías que la versión 1, la versión 2 gana en mediana y **pierde en la cola**. La causa: espera a que falle un centinela, y con uno de cada 97 casos eso tarda. A igual coste (tasa 10 %) gana en mediana y queda a la par en el percentil 90. Para ganar con claridad en este cambio hay que gastar más que la versión 1.

### Orden en que se decidió el ajuste
Empecé con un 10 % de sobrecoste garantizado en todas, fijado antes de medir. Vi, con la semilla 0, que en documentos eso gasta más que la versión 1. Entonces fijé la regla «5 % de casos auditados como mucho» y la corrí en las tres semillas. La tasa del 10 % en documentos la añadí después, para enseñar la curva. Los tres ajustes están en "vigilancia.jsonl". Las garantías no dependen de esta elección; la comparación de coste con la versión 1, sí.

## Límites

- **H0 pide riesgo ≤ r en cada momento, no de media.** Rachas malas dentro de una media buena pueden dar avisos que la garantía no cubre.
- **Barajar un banco finito** no cumple H0 exactamente, y sortear con reposición no reproduce las derivas de producción.
- **La promesa inicial tiene un 5 % de probabilidad de ser falsa.** Si la política ya incumple al empezar, un aviso no es falsa alarma y G1 no se aplica.
- **Si el riesgo real está pegado al prometido, hay más ráfagas.** El gasto sube hacia la tasa garantizada, y no más (G3). Pasó en documentos, semilla 0.
- **Quien conoce la semilla sabe qué casos se auditan.** El registro la publica al principio. Si el operador no es de fiar, hay que entregarla sellada y abrirla después.
- **El retraso prometido vale para subidas al triple o más.** Por debajo solo queda G6, que es holgada. Medido en votos con ×2,06: mediana de 6.746 casos.
- **Volver a la política tras un aviso es manual.** No está hecha la prueba de riesgo con casos nuevos que lo justificaría.
- En documentos y selector, auditar exige que alguien anote la evidencia. Aquí solo se cuentan tokens.
- Las políticas probadas con datos reales son reglas. La aprendida de "nucleo2.py" no estaba lista cuando empecé: solo comprobé que se conecta y que su registro se repite.
- En selector no hay un cambio real definido: solo sin cambio y triple.
- Nada de esto se ha visto con datos nuevos. El examen antiguo no se ha tocado.

Las piezas son conocidas (detectores con apuestas, muestreo a dos ritmos, registros encadenados). Lo propio es juntarlas con cuentas exactas para tamaños finitos. No he buscado si la combinación está publicada.

## Cómo repetir

Siempre detrás de "../turno.sh", con el Python del proyecto y un solo hilo; cada orden tarda menos de un minuto:

- `prueba_vigilancia.py basicas`: seis comprobaciones sin datos (4 s).
- `prueba_vigilancia.py tabla votos|documentos|selector`: la tabla de retrasos.
- `prueba_vigilancia.py real APP SEMILLA quieto largo cambio triple t=0.05`: las pruebas con casos reales. Sin `t=`, sobrecoste del 10 %. Con `dos`, la regla de dos rasgos.

"nucleo.py", "banco.py" y los adaptadores no se han tocado: sus huellas coinciden con "../CONGELADO.sha256".
