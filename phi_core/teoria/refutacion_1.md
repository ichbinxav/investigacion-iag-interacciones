# Refutación 1: trabajos 01, 02, 03 y 04

**En corto.** Leí todas las demostraciones y no encontré ningún teorema falso. Lo que cae es lo de alrededor: la novedad (01), la ventaja de las máquinas (02), la medida del parentesco (03) y parte de la ganancia (04). Solo 04 merece probarse, y solo su parte de permutaciones. ± = 2 errores típicos.

| | ¿Aguanta? | Novedad | Utilidad |
|---|---|---|---|
| 01 peaje | sí | conocido en lo esencial | no aporta hoy |
| 02 bit de memoria | corregido | variante | no aporta |
| 03 parentesco | corregido | variante | no aporta |
| 04 forma del error | corregido | variante | probar |

## 01
- Teoremas 1 a 5 y corolarios: repasados, correctos. Prueba propia (`refuta_1_01.py teoremas`): 60.000 prefijos con curvas de 5 precios, pesos 1 a 4 y óptimo por fuerza bruta. 0 fallos en el lema 1, el teorema 1 y el teorema 4.
- **Ya existe lo central.** "Combinatorial Ski Rental" (Zhang y Conitzer, EC 2020): varios recursos, precio de compra submodular, compra por ampliación, regla determinista con razón 2. Un precio que depende del número de piezas y baja con él es un caso particular. Un trabajo de NeurIPS 2025 (Li y otros) trata el mismo problema con consejos. Lo sé por los resúmenes de la búsqueda, no por leer los artículos enteros.
- Rival más justo, la bolsa común con la misma ansia 1/2 (240 casos, semillas nuevas): peaje 1/2, 1,347; bolsa 1/2, 1,598; diferencia −0,251 ± 0,068. **El peaje gana en conjunto** y el 1,34 se repite. En las dos curvas que bajan, que son el motivo de la teoría, gana la bolsa: 1,27 y 1,29 frente a 1,34 y 1,32.
- El núcleo no cobra por inventar piezas, así que hoy no hay nada que decidir.

## 02
- T1 a T5: correctos. Son argumentos cortos; no encontré T1 escrito igual en una búsqueda breve.
- **La ventaja de DUELO es fallar más.** Mundo "comunes", 580 universos por casilla, semillas nuevas:

| Memoria | Máquina | Umbral | Observaciones | Fallos |
|---|---|---|---|---|
| mismo tipo | bayes | 0,99 | 14,22 | 0,00 % |
| mismo tipo | bayes | 0,97 | 9,75 | 0,17 % |
| mismo tipo | DUELO | 0,99 | 10,01 | 0,17 % |
| 80 % mismo | bayes | 0,99 | 13,83 | 0,34 % |
| 80 % mismo | bayes | 0,97 | 9,93 | 1,72 % |
| 80 % mismo | DUELO | 0,99 | 11,07 | 1,21 % |
| 80 % mismo | DUELO | 0,997 | 14,47 | 0,17 % |

  Bajando el umbral de bayes se llega al mismo sitio. Hay pocos fallos, así que no descarto una ventaja pequeña.
- **El sello pierde contra una regla trivial:** parar tras dos "fiable" seguidos, mirando cada 12 observaciones. 14 semillas, su mismo juguete:

| Casillas fuera de la ley | 300 fijas | Sello | Dos fiables |
|---|---|---|---|
| 0 de 25 | 1,000 | 1,000 con 99 obs. | 1,000 con 26 |
| 1 de 25 | 0,961 | 0,959 con 144 | 0,960 con 27 |
| 3 de 25 | 0,879 | 0,884 con 236 | 0,875 con 69 |

- **El sello no certifica lo que dice.** Con 5 de 25 casillas fuera de la ley (20 %, más del 15 % que debería descartar) sella en el 43 % de los casos; con 7 de 25, en el 14 %. Causa probable: la ley ya apunta esas excepciones como ruido, y la prueba solo busca desvíos *añadidos*. También influye que cada reajuste abre otro intento.
- `02_enchufe.py` ejecuta su experimento al importarlo; así no se puede enchufar.

## 03
- T1 a T6: correctos, y su programa exhaustivo da lo mismo. Son identidades conocidas, como dice el autor.
- **La definición no mide parentesco tal cual.** Kappa es positiva también cuando la pieza encaja *menos* que por azar: con q0 = 0,3, vale 0,446 para q = 0,01 y 0,126 para q = 0,5. El código lo corrige poniendo 0 si q ≤ q0; el enunciado no.
- **Lo medido no es kappa.** Las AUC y los pesos del enchufe usan q, la frecuencia suavizada de reencuentro; q0 no entra. Es un contador corriente.
- Midiendo kappa de verdad (15 secuencias nuevas): AUC 0,733 en parientes y 0,658 en clanes. La frecuencia da 0,733 y 0,659; contar éxitos, 0,728 y 0,643. **No añade nada a contar.**
- Con sus propias cifras, el enchufe da 88,5 y 81,4 frente a 88,5 y 81,1 del reparto "mitad", que no necesita historia.

## 04
- T1 a T5: correctos; el programa de teoremas repite sus cifras. T2 es que si a = b − c y dos no cambian, el tercero tampoco.
- La ganancia sobre su rival se repite con semillas nuevas: registros +0,018 (n = 130), permutaciones +0,12 (n = 111), 300 datos.
- **El rival tenía mucho menos cálculo.** Le di el mismo tiempo de CPU para repetir la fusión con algo de azar, sin reescrituras, y elegir por la misma nota (`refuta_1_04.py`):

| Mundos | n | Forma − rival repetido |
|---|---|---|
| registros, 300 datos | 130 | +0,001 (tandas de −0,010 a +0,009) |
| permutaciones, 300 datos | 111 | +0,09 (tandas de +0,06 a +0,14, todas por encima de su margen) |
| registros, 150 datos | 19 | +0,02 y +0,01, dentro del margen |
| al azar, 300 datos | 12 | +0,04 ± 0,06, no dice nada |

  **En registros la ganancia era cálculo, no la idea. En permutaciones sí es la idea.**
- Las permutaciones son el caso más favorable: "aa = nada" y "aaa = nada" están entre las candidatas y describen a casi todas sus letras.
- No se ha medido sobre el error de una ley real, que es lo que promete el título.
- Antecedente cercano: Dieck y Verwer (2023) aprenden monoides sintácticos de muestras con fusión de estados. No vi las reescrituras elegidas por verosimilitud ni aplicadas al error de una ley.

## Límites de esta refutación
- Todo con mundos de juguete. No probé los enchufes con los lenguajes reales del núcleo.
- Los totales de 04 son medias ponderadas de tandas cortas; las tandas se cortan a los 50 segundos, y añadí tandas después de ver las primeras.
- No repetí el exhaustivo grande de 02 ni las tablas completas de 03.

Fuentes: [Zhang y Conitzer](https://hanruizha.github.io/papers/combinatorial_ski_rental.pdf) · [NeurIPS 2025](https://papers.nips.cc/paper_files/paper/2025/hash/ae3e173398d6e43fea63cbcc16fbaa98-Abstract-Conference.html) · [Dieck y Verwer](https://proceedings.mlr.press/v217/dieck23a.html)
