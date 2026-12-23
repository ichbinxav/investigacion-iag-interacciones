# Detector de desperdicio evitable

## Respuesta
**Funciona en registros sintéticos, con una condición: hay que comprobar una muestra. El registro solo no basta.**

- El programa separa cinco grupos de operaciones, pide unas 200 comprobaciones elegidas al azar según su coste y devuelve cuánto se puede evitar, con intervalo. MEDIDO: en 105 registros de examen, el intervalo del total acertó en el 99,2 % de las auditorías.
- **Sin comprobar, el resultado puede ser falso.** Construí dos sistemas con el registro idéntico, línea a línea. En uno era evitable el 12 % del coste y en el otro el 70 % (MEDIDO). Ningún programa puede distinguirlos mirando solo el registro (DEMOSTRADO).
- Frente a auditar al azar con las mismas comprobaciones, el intervalo es menos de la mitad de ancho: 6,0 puntos frente a 13,5 (medianas, MEDIDO).
- **No ahorra por sí mismo.** Dice dónde falta un remedio conocido: guardar resultados, preguntar si algo cambió, no guardar lo que nadie usa o parar a tiempo. No he demostrado ahorro frente a un sistema que ya los tenga bien puestos.
- **No predice si el sistema cambia.** Tras un cambio de régimen, el intervalo para el futuro solo acertó en el 7 % de los registros.

Todo está en unidades de coste del registro. No son euros ni energía, y no he probado registros reales.

## Qué certifica

| Grupo | ¿Basta con lo que queda? | ¿Es lo mínimo? |
|---|---|---|
| Votos leídos con la decisión ya tomada («al menos k de n») | **Exacto**, si la regla declarada es la real | **Exacto** para cada decisión: calcula el menor coste de prueba posible |
| Cálculo repetido | Con riesgo: necesita comprobar que no hay entradas ocultas | No |
| Relectura sin cambio | Con riesgo: necesita que la fuente pueda avisar de cambios | No |
| Resultado que nadie usa | Con riesgo: puede haber usuarios fuera del registro | No |
| Resto | Con riesgo: busca lo que los patrones no ven | No |

Ejemplo de votos (MEDIDO, 15 registros): leerlos todos cuesta 100. Parar a tiempo, en el mismo orden, cuesta 69,5. El suelo es 57,1: ni sabiendo la respuesta de antemano se puede probar con menos. Entre 69,5 y 57,1 solo cabe elegir mejor el orden, y no sé cuánto de eso es alcanzable.

## Resultado del examen
Criterio escrito antes de medir en [CRITERIO.md](CRITERIO.md): 7 tipos de sistema, 15 registros nuevos de cada uno y 20 auditorías por registro.

| Criterio | Pedido | Medido | |
|---|---|---|---|
| Aciertan a la vez todos los patrones | ≥ 95 %; ningún tipo < 93 % | 99,1 %; el peor, 98,0 % | Cumple |
| Acierta el total | ≥ 95 %; ningún tipo < 93 % | 99,2 %; el peor, 97,3 % | Cumple |
| Anchura frente a auditar sin patrones | ≤ 0,8 veces | 0,44 veces | Cumple en conjunto |
| Acierta los 14 días siguientes | ≥ 90 % de los registros | 99,0 % (104 de 105) | Cumple, pero es muy ancho: 18 puntos de mediana |
| Recomienda un remedio que no compensa | ≤ 5 % | 0 de 2.100 | Cumple, con gastos del remedio **supuestos** |

Los aciertos superan el 95 % pedido: los intervalos son prudentes y quizá se puedan estrechar.

| Sistema simulado | Evitable de verdad | Lo que diría contar candidatos | Anchura, detector | Anchura, rival |
|---|---|---|---|---|
| sensores | 40,2 % | 67,5 % | 11,4 | 14,1 |
| servicio | 59,6 % | 62,2 % | 7,1 | 13,8 |
| ia | 32,9 % | 37,3 % | 6,1 | 13,5 |
| almacén | 51,9 % | 59,0 % | 8,0 | 14,3 |
| decisiones | 31,9 % | 34,9 % | 2,0 | 13,4 |
| limpio | 0,7 % | 0,9 % | 2,5 | 2,8 |
| trampa | **0,0 %** | **67,7 %** | **3,8** | **1,8** |

**Estos porcentajes los elegí yo al construir los sistemas. No dicen cuánto se desperdicia en sensores, IA o almacenes reales.**

## Dónde pierde
1. **Sistema trampa:** todo parece desperdicio y nada lo es. El detector no se deja engañar, pero su intervalo es el doble de ancho que el del rival.
2. **Sensores:** la mejora es solo de 0,81 veces; por separado no llegaría al 0,8 pedido. Gran parte de la ventaja en «decisiones» viene de que los votos se calculan exactamente, sin gastar comprobaciones.
3. **Comprobaciones equivocadas:** con un 5 % de errores, el total acierta el 68 % de las veces, y el 0 % en los sistemas limpio y trampa, donde inventa desperdicio. Los patrones a la vez aciertan solo el 6 %. *Fallo de mi prueba:* dejé al rival sin errores, así que ahí no se puede comparar con él. También fallaría (DEDUCIDO).
4. **Cambio de régimen:** ya dicho, un 7 % de aciertos. El intervalo del pasado sigue siendo bueno (98,6 %).
5. **La comprobación cuesta.** Si cada una cuesta lo mismo que la operación, supone el 6,6 % del coste de estos registros pequeños. El número de comprobaciones no crece con el registro: en uno diez veces mayor sería cerca del 0,7 % (DEDUCIDO). El tiempo de una persona no está contado.
6. **Cuánto no es cuáles.** Saber que es evitable el 60 % de un grupo no autoriza a quitarlo entero ni dice qué parte quitar.

## Demostraciones

**1. Sin comprobar no hay intervalo útil (DEMOSTRADO).** Sean dos sistemas A y B que producen el mismo registro, con desperdicio a < b. Sea I(registro) cualquier intervalo que acierte con probabilidad ≥ 1−α en ambos.
- Como el registro es el mismo, I tiene la misma distribución en A y en B.
- Contiene a «a» con probabilidad ≥ 1−α y a «b» con probabilidad ≥ 1−α.
- Luego contiene a los dos con probabilidad ≥ 1−2α, y entonces mide al menos b−a. ∎

Esos pares existen: una fuente que puede avisar de cambios y otra que no dejan las mismas lecturas. Es el ejemplo del 12 % y el 70 %. El argumento es estándar; no lo presento como nuevo.

**2. La muestra por coste da un intervalo válido por patrón (DEMOSTRADO).** Hipótesis: registro fijo, costes positivos conocidos, comprobación sin errores y sorteo independiente con reposición.
- La operación i, de coste cᵢ, sale con probabilidad cᵢ/Σc. Sea yᵢ = 1 si es evitable.
- La probabilidad de sacar una evitable es Σcᵢyᵢ/Σc: justo la fracción evitable del coste.
- El número de evitables en m sorteos es binomial, y el intervalo de Clopper-Pearson cubre al menos 1−α.
- Con h patrones se usa α/h en cada uno; por la cota de la unión, aciertan todos a la vez con probabilidad ≥ 1−α. ∎

No exige que las operaciones sean independientes entre sí. Muestrear por coste es CONOCIDO en auditoría contable.

**3. Parar a tiempo y prueba mínima en «al menos k de n» (DEMOSTRADO).** Hipótesis: la regla es esa, cada voto es 0 o 1 y no hay lecturas falsas. Tras leer un conjunto con u unos y z ceros:
- Si u ≥ k, la respuesta es 1. Si z ≥ n−k+1, quedan como mucho k−1 unos y es 0. En ambos casos basta.
- Si no, u < k y z ≤ n−k. Con ceros en lo no leído, la respuesta es 0; con unos, los unos son n−z ≥ k y es 1. No basta.
- Por tanto, en el orden dado no se puede parar antes. Y toda prueba de un 1 contiene k unos, y toda prueba de un 0 contiene n−k+1 ceros. El coste mínimo es la suma de los más baratos de esa clase. ∎

Comprobado por fuerza bruta en 642 casos con n ≤ 6 y costes distintos.

**4. Permiso para quitar un grupo entero (DEMOSTRADO).** Mismas hipótesis que en 2. Si se aprueba solo cuando las m comprobaciones salen bien, un grupo con una parte no evitable ε pasa con probabilidad (1−ε)ᵐ. Para que un grupo con más de ε no pase más del 5 % de las veces hace falta m ≥ ln 0,05 / ln(1−ε), y con eso basta: **299 comprobaciones para ε = 1 %**. Con menos, esta regla no puede prometerlo. Vale para un grupo fijado antes de mirar.

**Sin demostrar:** los intervalos del total (combinan los de cada patrón) y del periodo siguiente (usan los días como unidades) son aproximados. Su acierto solo está MEDIDO aquí.

## Qué hay ya hecho
- Muestrear por coste es habitual en auditoría contable: [Berger, Chiodini y Zenga, 2021](https://link.springer.com/article/10.1007/s00362-020-01209-w), [Stark](https://www.stat.berkeley.edu/~stark/Preprints/ppebwrwd08.pdf).
- Hay programas que buscan trabajo repetido dentro de un ordenador: [LoadSpy, lecturas redundantes](https://research.buaa.edu.cn/en/publications/redundant-loads-a-software-inefficiency-indicator/), [JXPerf, Java](https://arxiv.org/pdf/1906.12066).

Todo esto lo he **visto solo en el buscador**; intenté abrir dos de los documentos y no se dejaron leer. No afirmo que la combinación sea nueva.

## Para el producto
Sirve como **diagnóstico de entrada**: el cliente entrega un registro, se comprueban unas 200 operaciones y recibe «se puede evitar entre X e Y, y en qué patrón». Si sale cerca de cero, se le dice que no compre (DEDUCIDO). Pide lo mismo a un fabricante de sensores que a una empresa de IA: huella de entrada y salida, coste, y quién usó cada resultado. **Muchos sistemas no guardarán ese último dato (CONJETURA)**, y sin él todo parece «sin uso».

No cubre exceso de precisión o de bits, aparatos encendidos sin trabajar ni trabajo físico.

## Lo que queda abierto
- Probarlo con un registro real y comprobaciones hechas por su dueño.
- Corregir los errores de comprobación, repitiendo una parte para medirlos.
- Decir *cuáles* quitar, grupo a grupo, y no solo cuánto.
- Avisar cuando el sistema deja de parecerse al registro.

## Archivos y uso
[detector.py](detector.py) (programa), [genera.py](genera.py) (registros con verdad conocida), [prueba.py](prueba.py), [analiza.py](analiza.py). Salidas: [ajuste.txt](ajuste.txt), [examen.txt](examen.txt), [romper.txt](romper.txt), [analiza.txt](analiza.txt).

```
python detector.py candidatos registro.csv muestra.csv    # escribe qué comprobar
python detector.py estima registro.csv muestra.csv        # tras rellenar 0/1 en «evitable»
```
Entre los dos pasos no se puede cambiar el registro. El último día solo se usa para ver usos tardíos. Tarda unos 3 µs por fila (MEDIDO, sin contar la lectura del archivo).

Cambios tras el ajuste y antes del examen: arreglé un intervalo a futuro que salía con anchura cero y reduje el examen de 30 a 15 semillas y de 40 a 20 auditorías por batería. En [analiza.txt](analiza.txt), la línea «remedios que compensan» cuenta los patrones con algún desperdicio real, no los que compensan su gasto.
