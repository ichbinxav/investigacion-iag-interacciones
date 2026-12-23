# Buscadores e índices de vectores: cuánto hay que leer de verdad

## Respuesta
- **Se puede certificar la respuesta exacta leyendo mucho menos que el vector entero**, si los datos tienen estructura. La cascada certificada leyó el 7,6 % y el 3,9 % de los bytes de un recorrido en float32, sin ningún fallo en 600 consultas de examen por conjunto (300 normales y 300 cambiadas). MEDIDO.
- **Eso no es un ahorro nuevo del 50 %.** Frente al mejor rival que ajusté (código corto y reordenación, sin certificado), la cascada lee un 6 % más en dígitos, un 7 % menos en el sintético con estructura y 3,2 veces más en el caso sin estructura. MEDIDO.
- **Lo que sí aporta es el certificado casi al mismo precio** cuando hay estructura: esos rivales dejan entre el 4 % y el 10 % de las consultas con algún vecino perdido.
- **Queda poco por ganar por este camino.** Ni un orden de lectura perfecto dentro de esta familia bajaría más del 21 % (dígitos) o del 37 % (sintético) frente a ese rival. MEDIDO en estos datos, no es una ley general.
- **Qué vendería:** una capa de garantía y auditoría sobre el índice que el cliente ya tiene, no otro buscador.

**Mi criterio previo no se cumple**: C2 (ahorro) pasa en 1 de 3 conjuntos y C3 (parada en listas) en 0 de 3. C1 (exactitud) sí se cumple.

## Qué necesita el sistema
| Decisión real del cliente | Mínimo que basta |
|---|---|
| Los k más próximos exactos | Un umbral que separe: cota superior de los k elegidos ≤ umbral ≤ cota inferior de los demás. No hacen falta las distancias ni el orden |
| «¿Hay algo a menos de r?» (duplicados, copias) | Cota de cada vector frente a r. Más fácil: el umbral ya se conoce |
| Contexto para una IA, recomendación | A menudo sirven varios resultados equivalentes; exigir los k exactos puede ser pedir de más. Lo debe fijar el cliente |

Hoy se usan códigos comprimidos y un número fijo de listas o de nodos visitados, elegido para una exhaustividad (recall) **media**. CONOCIDO.

## Los dos certificados
**1. BASTA (exacto, por consulta).** Base ortonormal; de cada vector se leen las primeras coordenadas y la norma ρ del resto. Si A es la distancia en el prefijo y σ la norma del resto de la consulta:

A² + (σ−ρ)² ≤ d² ≤ A² + (σ+ρ)² (desigualdad de Cauchy-Schwarz). DEMOSTRADO; la cota es conocida, no nueva.

En int8 se sustituye A por A−E (o 0 si es negativo) y A+E, con E el mayor error de redondeo del prefijo, precalculado. Sin hipótesis sobre consultas ni datos. Límite: el guion usa coma flotante con una holgura de 1e-7; un producto tendría que redondear hacia el lado seguro.

**2. CON MENOS NO SE PUEDE (exacto, pero solo dentro de un modelo de lectura).**

*Hipótesis.* Cada vector se lee por prefijos anidados; el nivel ℓ<L revela sin error sus coordenadas 1..d_ℓ (con d_ℓ<d) y la norma del resto, y el nivel L, el vector entero. Nivel 0 es no leer nada (cotas 0 e infinito). El coste c_ℓ no decrece con ℓ. Los vectores pueden ser cualesquiera y no se sabe nada más de ellos: ni centros de listas, ni grafo, ni distribución. El algoritmo puede ser adaptativo, no falla nunca, y d_k<d_{k+1}.

*Enunciado.* Todo algoritmo así paga al menos

M = mín sobre τ en [d_k², d_{k+1}²] de Σ_{i en S} c(primer nivel con cota superior ≤ τ) + Σ_{i fuera de S} c(primer nivel con cota inferior ≥ τ), con S los k más próximos.

*Demostración.*
1. Al parar, cada vector i está en un nivel ℓ_i. Si ℓ_i<L queda al menos una coordenada libre: las dos cotas se alcanzan poniendo el resto paralelo u opuesto al de la consulta con norma ρ (si σ=0, coinciden). En el nivel 0 se alcanza la distancia 0 y distancias tan grandes como se quiera.
2. Supongamos que para un a de S y un b de fuera, sup(a) > inf(b). Se cambia el resto de a para acercarlo a sup(a) y el de b para que llegue a inf(b). Lo leído no cambia, así que el algoritmo responde lo mismo, S. Pero ahora a está más lejos que b y S es falso. Contradicción.
3. Luego máx sup(S) ≤ mín inf(fuera). Con τ = máx sup(S): d_k² ≤ τ ≤ d_{k+1}², y cada ℓ_i es al menos el primer nivel que cumple su condición con ese τ. Sumando, coste ≥ M. ∎

Al revés, alcanzar esos niveles certifica S. Por eso M es el certificado mínimo exacto de este modelo. Si hay azar pero nunca falla, vale para cada tirada. También vale con vectores de norma 1, porque el cambio conserva la norma.

*Caso pequeño (k=1, dos dimensiones, consulta (0,1)).* a=(0,1), b=(3,1): con el primer nivel, sup(a)=4 e inf(b)=9; bastan dos lecturas parciales. Con b=(1,1): inf(b)=1<4, y a'=(0,−1) daría lo mismo leído y otra respuesta; hay que leer a entero.

*Qué no dice.* Un índice con otra información (centros, grafo, códigos distintos) puede leer menos. Con int8 y E global las cotas no son ajustadas: ahí «mínimo» es solo el mínimo **de esa familia de cotas**. No afirmo que el teorema sea nuevo: es la idea habitual del adversario, y la optimalidad en filtrar y refinar es de [Seidl y Kriegel, 1998](https://www.dbs.ifi.lmu.de/Publikationen/Papers/SIGMOD98.pdf) (visto solo en el buscador).

## Prueba
10 vecinos; ajuste y examen separados (300 y 300 consultas) y 300 consultas más ruidosas. Rivales ajustados a exhaustividad media ≥ 0,99. Bytes de vectores y códigos leídos por consulta. Criterio, enmiendas e intentos fallidos: [CRITERIO.md](CRITERIO.md).

| Miles de bytes por consulta | Dígitos (1.197×64) | Sintético con estructura (6.000×128) | Isótropo (6.000×128) |
|---|---:|---:|---:|
| float32 entero | 306,4 | 3.072 | 3.072 |
| int8 + reordenar | 79,2 | 773,1 | 774,1 |
| Mejor rival sin certificado | 22,0 (recall 0,991) | 131,1 (recall 0,986) | 239,7 (recall 0,992) |
| **Cascada con certificado exacto** | **23,3** | **121,3** | **775,8** |
| Certificado mínimo de esa familia | 17,4 | 82,5 | 772,6 |
| Cascada / mejor rival | 1,06 | 0,93 | 3,24 |
| Consultas con algún fallo: rival / cascada | 7,3 % / 0 | 7,0 % / 0 | 7,3 % / 0 |

- **Coste no incluido en la tabla:** girar la consulta exige leer una matriz de 16,4 (64 dim) o 65,5 (128 dim) miles de bytes. La pagan por igual la cascada y los rivales con giro. Sumándola, la cascada queda en 0,50 y 0,24 veces int8. Con bases grandes o consultas por lotes se diluye. DEDUCIDO.
- **Espacio:** el código int8 más las normas añade cerca de un 30 % si se conserva el original. DEDUCIDO.
- **Con las consultas ruidosas** la cascada siguió sin fallos y leyó más (33,6 y 128,9). En el sintético, el rival de 1 bit bajó de 0,987 a 0,871.
- **Códigos de 1 bit con cota segura:** no sirven; sobreviven el 95 %, el 85 % y el 100 % de los vectores. Esos códigos necesitan una cota con probabilidad.
- **Siembra** (leer pronto los 10 mejores candidatos): en dígitos la añadí tras ver ese examen, así que ahí es exploratoria. Sin ella eran 26,9.

### Parar antes en un índice por listas
La regla para cuando la cota geométrica de las listas que faltan supera λ veces la distancia del décimo vecino. Con λ=1 el certificado es exacto; con λ menor se calibra con control conforme del riesgo. Los tres métodos llevan la misma calibración.

| Fracción de vectores leídos | Dígitos | Sintético | Isótropo |
|---|---:|---:|---:|
| Número fijo de listas | 0,200 | 0,290 | 0,963 |
| Poda por distancia al centro | 0,202 | 0,268 | 0,987 |
| Regla de la cota, calibrada | 0,160 | 0,256 | 0,967 |
| Certificado exacto (λ=1) | 0,791 | 0,780 | 1,000 |

Gana un 20 % y un 5 % y empata en el isótropo: por debajo de lo que pedí. Pasar de «casi siempre» a «seguro» multiplica las lecturas por 3 a 5. Al cambiar las consultas en los dos primeros conjuntos, el número fijo bajó a 0,988 y 0,987; la regla de la cota se mantuvo en 0,997 o más, leyendo hasta tres veces más. En el isótropo no hubo diferencia (0,995 y 0,994).

**Esta garantía es con riesgo:** exhaustividad media ≥ 0,99 sobre consultas intercambiables con las de calibración. No protege una consulta concreta ni un cambio de uso.

## Qué se hace ya
- [PQR-Search](https://arxiv.org/pdf/2611.07579) (noviembre de 2026; leídos resumen y partes): garantía con probabilidad **para cada consulta**, sin suponer nada de su distribución, y con altas y bajas. Dicen que cuesta 2,5 veces la latencia de HNSW ajustado. También demuestran cotas inferiores: una regla determinista debe mirar casi todas las celdas ocultas en el peor caso, y bajo una hipótesis habitual de complejidad ningún índice evita un coste casi lineal en el peor caso. Es el competidor más directo.
- [ConANN](https://www.vldb.org/pvldb/vol19/p29-horchidan.pdf) (leído el resumen): control conforme en listas, integrado en FAISS. Mi parada calibrada es de esa misma clase.
- [PDX](https://arxiv.org/html/2503.04422v1) (leído mediante un resumen automático): poda por dimensiones; una variante es exacta y dicen que es 2,5 veces más rápida que FAISS en búsqueda exacta. La poda pierde en algunos datos.
- [DARTH](https://arxiv.org/html/2505.19001v1) (solo visto en el buscador): parada temprana aprendida, sin garantía en su versión básica.

## Adaptador y producto
- **Adaptador:** entra la consulta, el índice y el requisito (k exactos, recall medio o radio r). Salen los identificadores, los niveles leídos y el certificado (umbral, mayor cota de los elegidos, menor cota del resto). Acciones: «leer el siguiente nivel de este bloque» o «abrir la siguiente lista».
- **Cabida:** cabe en un servidor. La ejecución debe ir en código nativo y por bloques; una llamada en Python por vector costaría más que la lectura que evita (DEDUCIDO). El núcleo congelado solo serviría para calibrar y auditar: además, con `exacto=True` hoy ignora `puede_parar`.
- **Qué compraría el cliente**, por orden: (1) una auditoría de sus registros: recall real, consultas malas y lecturas sobrantes; (2) una parada calibrada con aviso de cambios; (3) un modo exacto para duplicados, legal o copias. Falta comprobar que alguien pague (CONJETURA).
- **Dónde no:** datos sin estructura, índices ya bien ajustados cuyo cliente solo quiere rapidez, y bases pequeñas.

## Qué falta
1. **HNSW no está en la prueba.** Es un rival habitual y puede leer mucho menos que cualquier recorrido completo. Tampoco probé RaBitQ con centros por lista, que es más fuerte que mi versión de 1 bit.
2. Vectores reales de texto o imagen, de 384 a 1.536 dimensiones y al menos un millón. Aquí solo son reales los dígitos.
3. Tiempo y energía: no medidos. **Leer menos bytes no demuestra ahorro de ninguno de los dos.**
4. Unir listas y cascada, con sus costes completos.

## Reproducir
Desde esta carpeta: `../../turno.sh ./lanza.sh digitos` (o `decreciente`, `isotropo`), después `lanza2.sh` igual y `python3 resumen.py`. Datos: `res_*.json`, `riv_*.json`, `salida.txt`. Los avisos numéricos del primer intento (`salida_intento1.txt`) parecen falsos avisos de la biblioteca de matrices; el guion comprueba que las cotas de la cascada son finitas.
