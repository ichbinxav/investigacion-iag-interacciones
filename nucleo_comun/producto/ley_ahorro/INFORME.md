# Ley de la mínima información para decidir (23-12-2026)

## Respuesta

**Sí hay una definición común a sensores, cámaras e IA. Un certificado de mínimo también común, sacado solo de datos, no puede existir (Teorema 4).**

- **Definición.** La mínima información es el menor gasto de lecturas con el que ya no quedan situaciones posibles que exijan respuestas distintas, salvo un riesgo pactado.
- **«Con esto basta» se puede certificar con ejemplos.** Con 299 casos nuevos sin fallo se acredita un riesgo menor del 1 % con 95 % de confianza, si los casos futuros son como esos.
- **«Con menos no se puede» exige además una hipótesis comprobable**: el ruido del aparato, una lista cerrada de situaciones o una ley física. En un sensor es viable. En una foto o en un texto, no: solo se puede dar dentro de un modelo declarado, por ejemplo votos independientes.
- **Ley práctica para umbrales.** Basta con la distancia al umbral medida en ruidos (el margen), el riesgo y la parte del gasto que depende de leer. A la mitad de margen, cuatro veces más lecturas.
- **Sobre el 50 %.** Si todos los casos son igual de difíciles, el techo de ahorro **en lecturas** frente a la mejor cantidad fija es 51 % con riesgo del 5 %, 58 % con el 1 %, y con riesgos aún menores se acerca al 75 % sin alcanzarlo (ruido gaussiano, ambos lados igual de probables). Se supera cuando la dificultad varía mucho entre casos. No es una cifra de energía ni de dinero.

No he demostrado que el 60-70 % de los sistemas pueda ahorrar la mitad. La ley dice qué tres números medir en cada uno para saberlo.

## 1. Definición

- Una **situación** x es todo lo desconocido que influye en la respuesta. A(x) son las respuestas aceptables; si la referencia es el sistema actual, A(x) es lo que él contestaría.
- Una **lectura** i cuesta c_i y devuelve un dato con ley P_i^x. Puede ser exacta o ruidosa. Dada x, las lecturas son independientes; el ruido compartido se mete dentro de x.
- Un **método** elige cada lectura según lo visto, puede usar azar, para cuando quiere y contesta.
- Dos situaciones **chocan** si A(x) y A(y) no comparten ninguna respuesta.
- **Mínima información** I(δ): el menor gasto medio de lecturas entre los métodos con riesgo δ. El riesgo puede exigirse en cada situación o en promedio sobre una distribución μ. Son promesas distintas y el mínimo cambia.

| Certificado | Qué se entrega |
|---|---|
| Suficiencia exacta | Las lecturas hechas; ninguna situación compatible choca con la respuesta |
| Suficiencia con riesgo | Un examen con casos nuevos y su cota |
| Minimalidad | Una lista de situaciones que chocan, con pesos (Teorema 2), o la distribución de márgenes (Teorema 3) |

«Mínimo» se refiere siempre al **menú de lecturas** declarado. Un sensor mejor cambia el menú y el mínimo.

## 2. Suelo situación a situación

**Teorema 1 (DEMOSTRADO; piezas conocidas).** Sea n_i(x) el número esperado de lecturas i en x. Si el método falla como mucho con probabilidad δ_x en x y δ_y en y, y ambas chocan:

> Σ_i n_i(x) · TV_i(x,y) ≥ 1 − δ_x − δ_y

TV_i es la distancia de variación total entre P_i^x y P_i^y: 1 si la lectura las distingue siempre, 0 si nunca.

*Demostración.*
1. Se ejecuta el método en x y en y con el mismo azar interno. Mientras los datos coinciden, elige lo mismo en ambas.
2. Cada dato se sortea con el acoplamiento que más coincide: difiere con probabilidad TV_i.
3. La primera diferencia ocurre en el paso t con probabilidad E_x[1{sin diferencias, aún leyendo} · TV_i]. Hasta ese paso la historia es la de x, así que es como mucho E_x[1{aún leyendo} · TV_i].
4. Sumando pasos, la probabilidad de alguna diferencia es ≤ Σ n_i(x) TV_i.
5. Si no hay diferencia, la respuesta es la misma y es mala en x o en y. Eso ocurre con probabilidad ≤ δ_x + δ_y. Luego 1 ≤ Σ n_i(x) TV_i + δ_x + δ_y. ∎

**Segunda regla (CONOCIDO: Wald, Chernoff, Garivier y Kaufmann).** Con riesgo δ < ½ en ambas, Σ n_i(x) · KL_i(x‖y) ≥ (1−2δ) ln((1−δ)/δ). Es mejor con mucho ruido; la primera, con lecturas exactas. Las dos son lineales en n_i, así que el suelo de cada situación es un problema lineal que cumple ambas a la vez.

## 3. Suelo medio: el acta de mínimo

**Teorema 2 (DEMOSTRADO).** Hay una lista finita de situaciones con probabilidades μ(x) y un riesgo medio ≤ δ. Se ponen pesos w(x,y) ≥ 0 a pares ordenados que chocan, tales que:

- para cada x y cada lectura i: Σ_y w(x,y) TV_i(x,y) ≤ μ(x) c_i;
- para cada x: Σ_y [w(x,y) + w(y,x)] ≤ K μ(x).

Entonces **todo método, aunque conozca μ, gasta de media al menos W − Kδ**, con W la suma de los pesos.

*Demostración.* Se multiplica la desigualdad del Teorema 1 por w(x,y) y se suma. A la izquierda queda ≤ Σ_x Σ_i n_i(x) μ(x) c_i, que es el gasto medio. A la derecha queda W − Σ_x δ_x Σ_y[w(x,y)+w(y,x)] ≥ W − K Σ μ(x)δ_x ≥ W − Kδ. ∎

Los mejores pesos salen de un problema lineal. Comprobar el acta solo requiere sumar: el cliente no tiene que fiarse de quien la calculó.

**Caso a mano.** ¿Hay alguna alarma entre n sensores exactos? «Ninguna» tiene probabilidad ½ y «solo la i», 1/(2n) cada una. Con peso ½ en cada par (ninguna, solo i) sale W = n/2 y K = n: suelo n(½ − δ). Leer solo una fracción 1−2δ de los sensores cumple el riesgo. Lo que gasta en los casos sin alarma ya suma justo ese suelo; los casos con alarma añaden algo más, así que el suelo se queda algo corto.

**Contra el óptimo exacto (MEDIDO, funciones al azar):**

| Prueba | Casos | Suelo mayor que el óptimo | Suelo / óptimo: mediana (rango) |
|---|---:|---:|---|
| 3 bits, lectura exacta | 150 | 0 | 0,89 (0,71–1,00) |
| 4 bits, lectura exacta | 60 | 0 | 0,86 (0,73–0,98) |
| 3 bits, ruido del 10 %, máximo dos lecturas por bit | 30 | 0 | 0,68 (0,41–0,83) |

En la tercera fila el tope de dos lecturas encarece el óptimo, así que esa comparación es más fácil de superar.

**Dónde se rompe.** El suelo es válido, pero puede quedarse muy corto. En una cuadrícula de √n × √n sensores, «¿hay alguna fila entera encendida?» tiene pruebas de √n lecturas y el suelo sin riesgo no pasa de ahí; el mejor método determinista necesita n en el peor caso (CONOCIDO). Si el suelo queda lejos del método, el acta debe decir «no sabemos», no «es mínimo».

## 4. La ley del margen

Para «¿está por encima del umbral?» con ruido gaussiano independiente σ y margen M = |valor − umbral|/σ.

**Teorema 3 (DEMOSTRADO).** Si, dado M, ambos lados del umbral son igual de probables, todo método con riesgo medio δ < ½ gasta de media al menos

> mín E[ φ(e_M) / (2M²) ], con E[e_M] ≤ δ, 0 < e_M ≤ ½ y φ(e) = (1−2e) ln((1−e)/e).

*Demostración.*
1. Los dos lados, +M y −M, tienen KL = 2M² por lectura.
2. Por la identidad de Wald y el procesamiento de datos, kl(e₊, 1−e₋) ≤ 2M² E₊[n], y lo mismo al revés.
3. La función kl es convexa en sus dos argumentos. Al promediar los dos lados, con e_M = (e₊+e₋)/2, sale φ(e_M) ≤ 2M² E[n | M]. Si e_M > ½ el suelo es 0, igual que con ½.
4. Se promedia sobre M y se toma el reparto de errores más favorable. ∎

El reparto óptimo **acepta más error en los casos difíciles y gasta en los demás**. Es un problema convexo con un solo parámetro; lo resuelve `calculadora.py`.

- **Alcanzable (CONOCIDO).** Con M conocido, el test secuencial de Wald llega al suelo, salvo el pequeño exceso de la última lectura.
- **Si un lado es mucho más probable**, por ejemplo en alarmas raras, el suelo solo vale para la fracción s de casos equilibrada: s · suelo(δ/s). Baja mucho: con s = 10 %, de 225 a 9 lecturas.

**Números de bolsillo (DEDUCIDO, riesgo 1 %):**

| Sensor: margen | Suelo de lecturas | Mejor cantidad fija |
|---|---:|---:|
| 1 ruido | 2,3 | 5,4 |
| 0,1 ruidos | 225 | 541 |
| 0,01 ruidos | 22.516 | 54.119 |

| IA por votos: la respuesta mayoritaria sale… | Suelo de votos |
|---|---:|
| 90 % | 2,6 |
| 70 % | 13,3 |
| 60 % | 55,5 |
| 51 % | 5.628 |

La tabla de votos supone dos respuestas, votos independientes y que lo contrario también era posible. Mide si se acierta **la respuesta mayoritaria del modelo**, no la verdad.

**Techo de ahorro en lecturas y lo conseguido (techo DEDUCIDO; resto MEDIDO en simulación).** Rival: la mejor cantidad fija para el mismo riesgo. Regla elegida con 5.000 casos y examinada con otros 15.000.

| Dificultad de los casos | Riesgo pedido | Techo | Conseguido | Error en examen |
|---|---:|---:|---:|---:|
| Todos igual | 5 % | 51,0 % | 38,9 % | 3,39 % |
| Todos igual | 1 % | 58,4 % | 54,2 % | 0,67 % |
| 20 % difíciles, 80 % tres veces más claros | 5 % | 56,8 % | 47,1 % | 4,19 % |
| Igual que la anterior | 1 % | 79,5 % | 70,4 % | 0,85 % |
| Lognormal (0,6) | 5 % | 61,8 % | 58,6 % | **5,04 %** |
| Lognormal (0,6) | 1 % | 77,8 % | 69,4 % | 0,72 % |
| Media normal, muchos dudosos | 5 % | 76,4 % | 68,9 % | 4,89 % |
| Media normal, muchos dudosos | 1 % | 94,0 % | 89,9 % | **1,03 %** |

- Dos filas pasan el riesgo pedido por décimas o centésimas, dentro del error de muestreo. No sirven como garantía: haría falta el margen estadístico del núcleo.
- La rejilla de reglas era gruesa. Por eso «todos igual, 5 %» queda conservadora y lejos del techo.
- **Lo que se pierde:** el 1 % de casos más lentos necesita hasta 287 lecturas, frente a 150 de la cantidad fija. Si importa el peor tiempo de respuesta, puede ser peor.
- El 94 % sale de un rival obligado a leer mucho por unos pocos casos casi imposibles. Un rival que pudiera abstenerse reduciría esa ventaja; no lo he medido.

**De lecturas a gasto total (DEDUCIDO).** Si una parte p del gasto es proporcional a las lecturas y el método consume h:

> ahorro total ≤ p · (1 − suelo/rival) − h

Para llegar al 50 % con dificultad uniforme y h = 0, las lecturas tendrían que ser al menos el 98 % del gasto con riesgo del 5 %, o el 86 % con riesgo del 1 %. Con p = 60 % y h = 2 %, el techo es 33 %. En un motor o una luz, p suele ser pequeño respecto al trabajo físico; hay que medirlo.

## 5. Por qué no se puede certificar el mínimo solo con ejemplos

**Teorema 4 (DEMOSTRADO).** Un procedimiento mira m casos completos, con todas las lecturas y la respuesta, y da una cota inferior L del gasto mínimo. Se le exige acertar (L ≤ mínimo) con probabilidad ≥ 1−α **sea cual sea la distribución**. Si la lectura 1, de coste c₁, nunca repite valor, entonces L > c₁ ocurre con probabilidad ≤ α, por muchos datos que haya.

*Demostración.*
1. Se parte el rango de la lectura 1 en celdas de probabilidad p_j ≤ η.
2. En cada celda se sortea una vez una respuesta fija g(j), con las frecuencias que la distribución real P tiene en esa celda.
3. Se define un mundo P_g: la lectura 1 sale igual que en P, la respuesta es g(celda) y el resto se sortea según P dada esa celda y esa respuesta.
4. En P_g basta la lectura 1: el mínimo es ≤ c₁, sin riesgo. Por tanto P_g(L > c₁) ≤ α.
5. Promediando sobre g, los m casos se ven exactamente igual que en P salvo que dos caigan en la misma celda. Eso tiene probabilidad ≤ m²η/2.
6. Luego P(L > c₁) ≤ α + m²η/2. Como η puede ser tan pequeño como se quiera, queda α. ∎

**Con valores repetibles.** Si la lectura 1 tiene valores con probabilidades p_j, la misma cuenta da P(L > c₁) ≤ α + (m²/2) Σp_j². De ahí salen **condiciones necesarias, no suficientes** (DEDUCIDO), para lograr un 90 % de éxito con α = 5 %:

| Lectura más informativa | Casos necesarios, al menos |
|---|---:|
| Sensor de 12 bits, valores uniformes | 84 |
| Lectura con 64 bits efectivos de variedad | 5.600 millones |
| Bloque de foto de 8×8 a 8 bits, si fuera uniforme | 2²⁵⁶ |

Las fotos reales varían menos, pero un bloque con detalle no se repite en la práctica. Por eso la línea divisoria no es «sensor frente a IA», sino **si la lectura vuelve a tomar los mismos valores o si se conoce su ruido**.

**Comprobación con imágenes reales (MEDIDO).** Con 100 dígitos de scikit-learn en 16 bloques y riesgo del 1 %, el suelo del Teorema 2 es 0,98 bloques. Dos dígitos distintos difieren de media en el 84 % de los bloques, así que uno casi basta para reconocer una foto **de esa lista**. No significa que un bloque baste para reconocer dígitos nuevos.

## 6. Qué se puede vender

| Cliente | Suficiencia | Minimalidad |
|---|---|---|
| Sensores con umbral y ruido conocido | Con riesgo, o exacta si el error está acotado | **Sí**, Teorema 3 |
| Registros, grupos, reglas lógicas | Exacta | **Sí** en listas pequeñas, Teorema 2; puede quedar corta |
| Luces | Para la decisión de encender | Para la decisión; no para la luz que hay que dar |
| Cámaras | Con riesgo, mientras no cambie la escena | Solo con un modelo de escena y ruido declarado |
| IA por votos o repeticiones | Con riesgo, respecto a la respuesta del modelo | Condicionada a votos independientes |
| IA: texto o contexto necesario | Con riesgo | **No** de forma general |

Producto honesto: una **auditoría** que devuelve tres cifras —lo que se gasta hoy, lo que basta y el suelo— más la hipótesis de cada una. Si lo que basta y el suelo están cerca, no merece la pena seguir optimizando. Si están lejos, la diferencia es lo que falta por descubrir.

## 7. Qué ya existía

Seis búsquedas; no es una revisión completa. **No reclamo novedad.**

- **Teorema 1:** la versión sin ruido es la complejidad fraccionaria de certificados. Leído solo en el buscador: [Kulkarni y Tal](https://dx.doi.org/10.4086/cjtcs.2016.008), [equivalencia de los métodos de adversario](https://ar5iv.arxiv.org/html/1709.08985). La versión con KL: [transparencias de Koolen](https://www.cwi.nl/documents/195237/Koolen.pdf), también solo en el buscador.
- **Teorema 2:** es dualidad lineal más el principio de Yao. No encontré esta forma exacta (ruido, costes y riesgo medio juntos). Lo más próximo que vi es la [cota de partición](https://arxiv.org/pdf/1512.01968), solo en el buscador.
- **Teorema 3:** Wald más un reparto convexo del error. Lo considero de manual hasta que un especialista diga otra cosa.
- **Teorema 4:** el planteamiento es pariente de [Barber, 2020](https://arxiv.org/abs/2004.09477) (leído el resumen), que prueba límites para intervalos sin hipótesis cuando no hay valores repetidos. No encontré la versión para el mínimo de lecturas.
- **Definición:** hay competencia directa y reciente.
  - [Decision Quotient](https://arxiv.org/abs/2603.14689) (resumen y parte del texto) define qué entradas bastan para una decisión y demuestra que hallar el mínimo es muy difícil en general. En su clasificador de dígitos bastaban 11 bloques en los datos reservados, pero hacían falta 15 en el producto completo.
  - [Bennouna y otros](https://arxiv.org/abs/2602.15365) (resumen) calcula datos mínimos suficientes en optimización lineal.
  - [Certify the Decision](https://arxiv.org/abs/2610.14996) (resumen) certifica los k mejores con 1,14–1,18 veces el mínimo visto a posteriori.

## 8. Límites de este trabajo

- Los márgenes y el ruido se suponen conocidos. Con márgenes estimados falta añadir su incertidumbre.
- Todo son lecturas simuladas o de una lista guardada. No hay tiempo, dinero ni energía medidos.
- El cálculo principal tardó 54 segundos, más de los 30 pedidos. No lo he repetido.
- Al ejecutar salieron avisos numéricos de multiplicación de matrices. Los resultados son finitos y coherentes, pero no investigué la causa.
- Las demostraciones no las ha revisado nadie más.

## 9. Abierto

1. Un suelo que no se quede corto cuando descubrir cuesta mucho más que comprobar.
2. El Teorema 3 con ruido correlacionado y márgenes estimados. Con ruido correlacionado, más lecturas pueden no ayudar.
3. Cuántos casos **bastan** para certificar un mínimo con valores repetibles; aquí solo hay cuántos hacen falta como poco.
4. Medir p, h y los márgenes en un aparato real.

Archivos: [criterio previo](CRITERIO.md), [pruebas](prueba.py), [resultados](resultados.json), [calculadora](calculadora.py) y [su salida](calculadora.log).
