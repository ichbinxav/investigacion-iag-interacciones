# Un piloto que un cliente pueda creer (23-12-2026)

## Respuesta

**Hacer el piloto en etiquetado o revisión con varios votos por caso**, porque ahí cada voto evitado es una compra que no se hace. Empezar por el modo A.

| | **Modo A: mismo resultado** (recomendado) | **Modo B: riesgo firmado** |
|---|---|---|
| Referencia | Lo que el cliente hace **hoy**; aquí, 5 votos por caso | La misma |
| Regla | Pedir 3; si coinciden, parar; si no, pedir los otros 2 | Pedir 2; si coinciden, parar; si no, pedir los otros 3 |
| Resultado distinto del actual | **Nunca**, con los mismos votos (T1) | Se tolera menos del 1 %, firmado antes |
| Fase en sombra | No hace falta para la calidad | 1.200 casos; pasa con **6 fallos o menos** |
| Fase real | **16 pares de lotes de 100 casos: 3.200 casos** | Igual, y auditar 20 de cada 100 casos tratados |
| Ahorro neto que se debe demostrar | Más del **10 %** de la factura | Más del **20 %** |
| Parada por daño | Un solo resultado que no cuadre al recalcularlo | **Séptimo fallo** entre los 320 auditados |
| Probabilidad de aprobar si va como se espera | 92 % (simulado) | 91 % (simulado) |
| Probabilidad de aprobar sin merecerlo | 5 % como mucho en calidad; en dinero, 5 % bajo las hipótesis de T6 (simulado: 4,7 %) | Igual (simulado: 4,5 % y 2,5 %) |

Los 16 pares valen si la factura de un lote varía cerca de un 20 % por causas ajenas a la regla. **Ese 20 % y el 10 % de gastos de gestión son supuestos**: hay que medirlos con facturas del cliente antes de fijar el tamaño. Si varía un 30 %, hacen falta 31–33 pares.

**Lo que hay que decirle al cliente:**
- Las dos reglas son sencillas y conocidas. El núcleo común no las mejora en votos. Se vende la medición, la integración y la garantía, no un algoritmo secreto.
- El «93 % de ahorro» de votos es frente a unos 51 votos por caso. **Con 5 votos es un 35 % (A) o un 55 % (B) antes de gastos**, y con 3 votos un 31 % (A). No se debe usar el 93 %.
- En los casos difíciles del banco, el modo A ahorra un 13,5 % antes de gastos y el piloto suspendería. Es lo correcto.
- No se ha hecho con ningún cliente. Todo lo medido sale de votos de CIFAR-10H ya guardados.

## 1. Protocolo

### Fase 0. Antes de empezar, sin comprar nada
1. **Referencia.** El proceso actual, con sus facturas de las últimas semanas. No se admite inflarlo. Si el cliente ya para antes cuando hay acuerdo, esa es la referencia.
2. **Rival sencillo.** Se calcula también el mejor número fijo de votos con la misma calidad. En el modo B, el rival es además el modo A. Solo se atribuye a nuestro trabajo lo que supere al rival.
3. **Repetición con registros.** Aplicar las reglas a votos antiguos en su orden real. Sirve para elegir modo y prever el ahorro; **no cuenta como prueba**.
4. **Variación de la factura.** Emparejar lotes antiguos tratados igual y medir cuánto difieren. De ahí sale el número de pares (sección 3).
5. **Se elige un solo modo y se firma:** regla, desempate (gana la clase que apareció antes), margen, tamaños, fórmula de la factura, exclusiones, plazo y las tablas de este informe. Se guarda la huella SHA-256.

Se cancela aquí si el neto previsto no supera el objetivo, si hacen falta más de 40 pares, si la plataforma cobra los votos cancelados o si se necesita la distribución de opiniones y no solo la ganadora.

### Fase 1. Sombra (solo modo B)
- 1.200 casos nuevos, elegidos al azar del flujo. Se compran los 5 votos como siempre y la regla se calcula aparte. **El cliente no corre riesgo ni ahorra.**
- Un fallo es que la regla dé peor respuesta que la referencia. Solo se examinan los casos en que discrepan (T3), por un experto que no sabe qué respuesta es de quién. **Una duda cuenta como fallo.** Sin experto, toda discrepancia cuenta.
- Con el séptimo fallo se termina: ya no puede aprobar.

### Fase 2. Real, con dinero
- Cada tanda de 200 casos se baraja y se parte en dos lotes de 100. **Una moneda decide** cuál va con el proceso actual y cuál con la regla. Van a la vez, con el mismo precio y el mismo tipo de revisores.
- La moneda sale de dos claves, una de cada parte, entregadas selladas antes y abiertas después.
- Los lotes no se cambian de grupo. Si uno se interrumpe, cuenta con lo pagado.
- En el modo B, en cada lote tratado se eligen al azar 20 casos **antes** de verlos y se completan los 5 votos. Ese gasto se cobra al método.
- El cliente guarda datos, facturas y claves, y puede repetir la cuenta sin nosotros.

### Medida del ahorro neto
Para cada lote:

> coste del método = votos pagados + comisiones y mínimos + rondas y cancelaciones + auditoría + horas de gestión y arbitraje a precio pactado + nuestra tarifa variable
>
> **ahorro neto = 1 − (suma del método) / (suma del proceso actual)**

- Se usa **lo facturado**, no votos multiplicados por un precio medio: las comisiones pueden tener escalones y mínimos.
- La instalación se informa aparte, con el volumen necesario para recuperarla (T7).
- El coste de los fallos también se informa aparte. No puede compensar un suspenso en calidad.
- Se publican tres cifras: ahorro bruto, neto y neto frente al rival sencillo.

### Reglas para parar

| Motivo | Regla | Qué pasa |
|---|---|---|
| Daño, modo A | Una respuesta no coincide al recalcularla desde el registro | Parar, volver a 5 votos y corregir. Se empieza de cero |
| Daño, modo B en sombra | Séptimo fallo | Suspende |
| Daño, modo B real | Séptimo fallo auditado | Volver a 5 votos y suspende |
| Fallo irreversible | Uno, en un tipo de caso marcado antes como intocable | Parar; no aprueba |
| Dinero | Tras 8 pares, el método ha costado igual o más | Se puede parar; suspende |
| **Va muy bien** | **Nunca se para antes por esto** | Se termina lo firmado |

Parar por ir mal no regala aprobados (T5). Parar por ir bien sí lo haría sin una corrección específica.

### Veredicto
**Aprueba** solo si se cumple todo:
1. Calidad: A, cero respuestas que no cuadren; B, 6 fallos o menos de 1.200 y no saltó la parada real.
2. Dinero: la prueba por pares supera el objetivo con un 5 % de error.
3. Plazo: el tiempo de cierre no empeora más de lo firmado (propuesta: 25 %), con la misma prueba por pares. **Este tamaño no está calculado**: falta la variación de los tiempos.
4. Hay registro y factura del 100 % de los casos.

**Fracasa** si:
- falla la calidad o salta una parada por daño;
- el intervalo del 95 % del ahorro queda por debajo del objetivo;
- el plazo empeora más de lo firmado;
- el rival sencillo da igual calidad y ahorra lo mismo o más: el cliente debe usar el rival;
- alguien cambió la regla, el margen o las exclusiones después de empezar;
- el volumen previsto no recupera la instalación.

**No concluyente**: no aprueba, pero tampoco se demuestra que esté por debajo. No se amplía la muestra para rescatarlo. Otro intento lleva casos nuevos, protocolo nuevo y se informa del anterior.

El aprobado vale para ese flujo, ese precio y esa dificultad. Después hay que seguir auditando en el modo B.

## 2. Lo previsto con votos reales guardados — MEDIDO
5.145 imágenes de la mitad de **desarrollo** de CIFAR-10H, primeros votos en el orden guardado. Son datos ya usados: planifican, no confirman. «Difíciles»: las 311 en las que al menos el 20 % del panel completo discrepa.

| Votos hoy | Regla | Votos usados | Ahorro bruto | Resultado distinto | Ahorro en difíciles | Distinto en difíciles |
|---:|---|---:|---:|---:|---:|---:|
| 3 | 2+1 | 2,08 | 30,7 % | 0 | 17,4 % | 0 |
| **5** | **3+2 (A)** | 3,23 | **35,4 %** | **0** | 13,5 % | 0 |
| **5** | **2+3 (B)** | 2,24 | **55,3 %** | 8 (0,16 %) | 31,3 % | 6 (1,9 %) |
| 5 | 3 fijos | 3 | 40,0 % | 61 (1,19 %) | 40,0 % | 43 (13,8 %) |
| 7 | 4+3 | 4,43 | 36,7 % | 0 | 9,6 % | 0 |

- **La ventaja real de B sobre A es pequeña:** auditando el 20 %, B ahorra un 44,2 % frente al 35,4 %. Son 0,44 votos por caso. Si el riesgo de B fuera el máximo tolerado, 1 %, solo compensaría con fallos que costasen menos de unos 44 votos (DEDUCIDO). Por eso recomiendo A.
- Tres votos fijos ahorran algo más que A, pero cambian el 1,19 % de los resultados. En estos datos no servirían con un límite del 1 %.
- En el modo B, 6 de los 8 fallos están en el 6 % más difícil. El 1 % global **no protege a ese grupo**. Si importa, se firma un límite propio y su muestra: para un 2 % con riesgo real del 0,5 %, 456 casos difíciles.

## 3. Tamaño de muestra

**Calidad** (binomial exacta; 5 % de aprobar indebidamente y al menos 90 % de aprobar si el riesgo real es el indicado). Casos / fallos admitidos:

| Límite firmado | Riesgo real 0 | Una décima parte | Una cuarta parte | La mitad |
|---:|---:|---:|---:|---:|
| 0,5 % | 598 / 0 | 947 / 1 | 1.829 / 4 | 5.096 / 17 |
| **1 %** | 299 / 0 | 473 / 1 | **913 / 4** | 2.546 / 17 |
| 2 % | 149 / 0 | 236 / 1 | 456 / 4 | 1.271 / 17 |
| 3 % | 99 / 0 | 157 / 1 | 303 / 4 | 846 / 17 |

Propongo 1.200 / 6 en vez de 913 / 4 para tener holgura: aprueba el 96,7 % de las veces con riesgo real del 0,25 %, el 79 % con 0,4 % y el 4,5 % con 1 %. Con 6 fallos la cota del 95 % es 0,984 %; con 7, 1,093 %.

**Comparar los mismos casos ahorra muchísimo.** Con grupos de casos distintos, un 10 % de errores habituales y margen del 1 %, harían falta unos **15.415 casos por grupo** (aproximación normal).

**Dinero.** x = (1 − objetivo) × factura actual − factura del método, por par y dividido por la factura media. Pares necesarios para el 90 % de potencia (t de una cola, 5 %):

| Previsto menos objetivo | Desviación de x: 5 % | 10 % | 15 % | 20 % | 30 % |
|---:|---:|---:|---:|---:|---:|
| 5 puntos | 11 | 36 | 79 | 139 | 310 |
| 10 puntos | 4 | 11 | 21 | 36 | 79 |
| 15 puntos | 4 | 6 | 11 | 17 | 36 |
| 20 puntos | 4 | 4 | 7 | 11 | 21 |

Por eso A pide demostrar un 10 % y no un 20 %: con un neto previsto del 25,4 %, demostrar más del 20 % costaría 98 pares. Los cuatros son aritmética: por debajo de 5 pares la prueba por sorteo no puede llegar al 5 % (1/2⁴ = 6,25 %), y yo no bajaría de 10.
Si los lotes comparten revisores o jornada, la unidad es el par completo, nunca el voto ni el caso.

**Parada real del modo B.** 320 auditados, parar al séptimo fallo:

| Riesgo real | 0,25 % | 1 % | 2 % | 3,44 % | 5 % | 10 % |
|---|---:|---:|---:|---:|---:|---:|
| Para durante el piloto | 0,0 % | 4,4 % | 45,8 % | 92,5 % | 99,7 % | 100 % |

No ve bien una subida al doble. Con 120 auditados en vez de 300, el 3,44 % se detectaría el 59,5 % de las veces, no el 89,3 %.

**Ensayo entero** (1.000 repeticiones por fila, 16 pares, 10 % de gestión; simulado con los votos de desarrollo):

| Situación | Ahorro neto medio | Aprueba |
|---|---:|---:|
| A, como el banco | 25,5 % | **92,0 %** |
| A, facturas que varían un 30 % | 25,2 % | 67,5 % |
| A, neto justo en el 10 % exigido | 10,0 % | 4,7 % |
| A, solo casos difíciles | 3,5 % | 0,1 % |
| B, como el banco | 34,1 % | **90,6 %** |
| B, neto casi en el 20 % exigido | 19,8 % | 4,5 % |
| B, riesgo real del 1 % | 34,0 % | 2,5 % |
| B, solo casos difíciles | 15,0 % | 0 % |

**Corrección durante el trabajo:** mi primera propuesta tenía 12 pares y en el modo B solo aprobaba el 66 % de las veces (con 25 % de auditoría). La subí a 16 y bajé la auditoría al 20 % tras verlo. El ensayo no incluye el criterio de plazo, que solo puede bajar estas cifras.

## 4. Demostraciones

**T1. El modo A no cambia el resultado, y su ahorro tiene techo — DEMOSTRADO.**
*Hipótesis:* K votos en orden fijo; gana la clase más votada y, en empate, la que apareció antes; los primeros votos son los mismos se pare o no.
(a) Si los a primeros coinciden y a > K/2, el ganador ya está decidido. (b) Con al menos dos clases, toda regla que dé siempre el ganador de los K votos lee al menos ⌈K/2⌉. Su ahorro bruto en votos nunca pasa del 50 %.
*Prueba.* (a) Otra clase recibe como mucho K − a < a votos. (b) Supóngase que para tras t < K/2 votos y anuncia g. Si los K − t restantes son todos de otra clase h, h tiene al menos K − t > t votos y g como mucho t. Gana h: contradicción. Así que t ≥ K/2. ∎
*Comprobado:* 0 cambios al enumerar 2+1, 3+2 y 4+3 con cuatro clases. En 654 secuencias pequeñas, la parada segura voto a voto nunca leyó menos de ⌈K/2⌉.
*Consecuencia:* quien prometa más del 50 % en votos sin cambiar **nunca** el resultado de la mayoría, no puede cumplirlo.

**T2. Prueba de calidad — DEMOSTRADO (método CONOCIDO, binomial exacta).**
*Hipótesis:* los n casos son independientes y cada uno tiene probabilidad p de fallo añadido. Se aprueba con c fallos o menos, y P(Bin(n, r) ≤ c) ≤ α.
*Enunciado:* si p ≥ r, se aprueba con probabilidad ≤ α.
*Prueba.* P(Bin(n, p) ≤ c) decrece con p: con uniformes U_i, el recuento de U_i < p crece con p. Luego es ≤ P(Bin(n, r) ≤ c) ≤ α. ∎

**T3. Basta adjudicar las discrepancias — DEMOSTRADO.**
*Hipótesis:* la valoración de una respuesta depende del caso y de la respuesta, no de quién la dio. Sean b los casos en que la regla es peor y m aquellos en que es mejor.
*Enunciado:* la diferencia de errores es (b − m)/n, y b y m solo dependen de los casos discrepantes. Si se cuentan las dudas como fallos y el experto nunca declara buena una respuesta peor, el recuento b′ ≥ b y T2 sigue valiendo.
*Prueba.* Si coinciden, reciben la misma valoración y su diferencia es 0. Sumando el resto sale (b − m)/n. Como b′ ≥ b, b′ ≤ c implica b ≤ c: aprobar con b′ no es más probable que con b. ∎
Limitarse a b ignora las mejoras y es prudente: p_b < r implica que el error neto empeora menos de r.

**T4. Exigirlo todo no obliga a corregir por hacer varias pruebas — CONOCIDO** (prueba de intersección y unión; enunciado leído en [Li y otros, 2023, teorema 2](https://arxiv.org/html/2306.06698v1)).
*Prueba.* Si el método no merece aprobar, al menos un requisito j es falso. Aprobar exige pasar la prueba j, cosa que ocurre con probabilidad ≤ α. ∎ No exige que las pruebas sean independientes. El precio es la potencia: con fallos de potencia β_j, aprobar tiene probabilidad ≥ 1 − Σβ_j.

**T5. Parar por ir mal no aumenta los aprobados indebidos — DEMOSTRADO (idea CONOCIDA).**
*Hipótesis:* aprobar exige completar lo firmado y pasar la prueba final; toda parada anticipada cuenta como no aprobar.
*Prueba.* Sea F el suceso «la prueba final pasaría si se completase» y S «se para antes». Se aprueba en F \ S ⊆ F, así que P(aprobar) ≤ P(F) ≤ α, sea cual sea la regla de parada. ∎ Con esto se puede mirar cada día, siempre que solo sirva para parar.

**T6. Prueba del dinero — DEMOSTRADO bajo la hipótesis fuerte; aproximada para la media.**
*Hipótesis fuerte:* en cada par los dos lotes están fijados, la moneda es justa e independiente, y en cada lote el método costaría exactamente (1 − g) veces lo que cuesta el proceso actual.
*Enunciado:* con x_i = (1 − g)A_i − M_i, la proporción de los 2^P cambios de signo cuya suma iguala o supera la observada es un valor p válido.
*Prueba.* Sean c_1 y c_2 los costes actuales de los dos lotes. Según la moneda, x_i vale (1 − g)(c_1 − c_2) o su opuesto, con probabilidad 1/2 e independencia entre pares. La suma observada es una extracción uniforme de los 2^P valores. La probabilidad de que su rango superior sea ≤ α·2^P es ≤ α. ∎
*Límite:* la afirmación «el ahorro **medio** supera g» necesita además pares independientes con diferencias aproximadamente normales o simétricas. La simulación dio 4,5–4,7 % de aprobados indebidos, pero con ruido normal elegido por mí.

**T7. Cuándo se recupera el gasto — DEMOSTRADO.**
*Hipótesis:* ahorro neto s > 0 por caso, constante; instalación F; riesgo añadido p ≤ u; cada fallo cuesta L.
*Enunciado:* el beneficio en N casos es al menos N(s − uL) − F. Si L < s/u, se recupera con N > F/(s − uL).
*Prueba.* El coste medio de fallos es pL ≤ uL; se resta y se despeja. ∎
*Ejemplo con precios supuestos:* A con 25,4 % neto, 5 votos de 0,05 € y 5.000 € de instalación ahorra 0,0635 € por caso y necesita unos **78.700 casos**. Para volúmenes pequeños no hay negocio aunque el piloto apruebe.

**T8. Parada al séptimo fallo — DEMOSTRADO.**
*Hipótesis:* máximo n auditados fijado; en cada uno, la probabilidad de fallo dado el pasado es ≤ r.
*Enunciado:* la probabilidad de parar alguna vez es ≤ P(Bin(n, r) ≥ c), aunque se mire tras cada caso.
*Prueba.* El recuento no baja: llegar a c alguna vez equivale a acabar en c o más. Con uniformes U_i, el fallo i es U_i < p_i(pasado) ≤ r, luego el recuento no supera al de U_i < r, que es binomial. ∎
*Límite:* vale para un piloto con final. Para vigilar sin fin hace falta otro detector.

**T9. En el modo B no se puede certificar la fase real sin auditar — DEMOSTRADO.**
*Hipótesis:* los votos no comprados no se observan y no se supone nada sobre ellos.
*Prueba.* Tras dos votos iguales, compárense dos mundos con los mismos dos primeros votos: en uno los tres restantes confirman y en otro contradicen. El registro es idéntico, así que cualquier certificado da lo mismo en ambos, con riesgos distintos. ∎ Ver cero reclamaciones no demuestra calidad.

## 5. Si el cliente es otro
| Caso | Referencia | Medida | Advertencia |
|---|---|---|---|
| Asistente con documentos | Su sistema actual **y** el mejor filtro sencillo | Respuestas juzgadas a ciegas; factura con caché y reintentos | Menos tokens no es menos factura. El núcleo sin selector pierde un 12 % frente al filtro |
| Modelo comprimido | El mejor formato disponible a igual memoria | Mismas preguntas; coste por respuesta en su servidor | Si paga por token, comprimir no le ahorra. No se gana a EXL3 en compresión |

Yo no empezaría por ninguno de los dos.

## 6. Qué es conocido
Nada de esto es estadística nueva; no reclamo novedad.
- Votar hasta alcanzar una ventaja y calcular su coste: [Boyarskaya e Ipeirotis](https://arxiv.org/abs/2111.06390) (leído el resumen).
- Alternar tratamientos en el tiempo, efectos que se arrastran y valores p exactos por sorteo: [Bojinov, Simchi-Levi y Zhao](https://arxiv.org/abs/2009.00148) (leído el resumen). Aquí los dos lotes van a la vez para evitar parte del problema.
- Acordar una línea de base y ajustarla es práctica habitual al medir ahorro de energía: [guía M&V 5.0](https://www.energy.gov/sites/default/files/2024-10/mv_guide_5_0.pdf) (solo buscador; no pude leer el PDF).
- Comisiones con escalón: Mechanical Turk añadía un 20 % a partir de 10 asignaciones ([precios](https://www.mturk.com/pricing), solo buscador). Su [ayuda](https://www.mturk.com/help) dice que cerró en 2026, también visto solo en el buscador.

## 7. Qué queda abierto
1. **Ningún cliente, ninguna factura.** Falta conocer sus votos por caso, su precio por ronda y la variación entre lotes.
2. Tamaño para el criterio de plazo. Dos rondas pueden retrasar el cierre.
3. Si los revisores actúan distinto al saber que hay parada, o si ambos lotes compiten por ellos, T1 sigue valiendo para los votos recibidos, pero no garantiza igual calidad que el proceso antiguo.
4. CIFAR-10H es fácil. Con más desacuerdo, A puede no llegar al 10 % neto.
5. El 1 %, el 10 %, el 20 % y el 25 % son propuestas; los decide el cliente.
6. Ya existe otro protocolo para «qué debe revisar una persona» en "agentes/piloto_revision/PROTOCOLO_CLIENTE.md". Responde a otra pregunta: aquel mide errores restantes y este dinero ahorrado. No conviene mezclarlos en el mismo piloto.

## Archivos
"plan.py" y "plan.txt": tamaños y banco. "piloto.py" y "piloto.txt": tandas, cuentas exactas y primer ensayo con 12 pares. "final.py" y "final.txt": ensayo de 16 pares. Al multiplicar matrices, el primer ensayo dio avisos numéricos; el final comprueba que todas las sumas son finitas.
