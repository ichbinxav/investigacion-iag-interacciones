# Coste total: cuándo compensa cada optimización (23-12-2026)

## Respuesta
Una optimización compensa si, **comparada con la mejor alternativa sencilla que ya cumple la calidad**,

> **N · [ s − φ·C_ref − V·Δe − auditoría ] > D + a·n**

N: casos que se atenderán. s: ahorro por caso en tokens, tiempo y memoria, descontado lo que cuesta decidir. φ: proporción de reintentos con la referencia, que cuesta C_ref. V: coste de un fallo. Δe: fallos añadidos por caso. D: desarrollo. a·n: comprobar n casos antes de usarla.

Con las cifras ya medidas:

1. **El rival decide el resultado.** El selector E ahorra 1,39 USD por 1.000 preguntas frente a enviar todo, pero 0,19 frente al filtro de documentos. Para recuperar 5.000 USD de desarrollo (supuesto) hacen falta 3,6 millones de preguntas en el primer caso y **25,9 millones** en el segundo.
2. **Comprobar puede costar más que lo ahorrado.** Si revisar a mano cuesta 5 céntimos (supuesto), auditar el 5 % cuesta 2,50 USD por 1.000 preguntas: más que todo el ahorro de E. El máximo soportable es el 2,8 % frente a enviar todo y el 0,39 % frente al filtro.
3. **Comprimir pesos vale 0 para quien paga por token.** En máquina propia vale lo que permita la memoria. WL27 ahorra 738 MB, sin ahorro de tiempo demostrado.
4. **Frente a Q5_K, los 37 MB de WL28 son un 0,2 % más de conversaciones con 24 GB** y un 1,6 % con 8 GB (deducido). Reducir contexto con E da 2,4 veces más en ambos casos.
5. **Los ahorros no se suman.** Si actúan como factores, cada uno vale menos después de aplicar otro. La excepción son los escalones de memoria: dos mejoras inútiles por separado pueden ahorrar juntas una tarjeta.

No hay ninguna factura real detrás de estas cifras. Las matemáticas son sencillas y sus piezas, conocidas: **no reclamo novedad**.

## 1. Modelo
**Por token (API):** C = p_e·entrada + p_s·salida + p_cpu·t_selector + φ·C_ref + V·e + α·a, con α la proporción auditada. Con caché, cada token de contexto cuesta w veces p_e al escribirlo y r veces al releerlo.

**En máquina propia:** C = h·T/(3600·X) + V·e + φ·C_ref + α·a. h: precio por hora; T: segundos por caso; X: casos simultáneos efectivos. T ≈ c₀ + t_e·entrada + t_s·salida. La memoria limita los simultáneos a ⌊(M−W)/(κL)⌋: M memoria útil, W pesos, κ caché por posición, L posiciones.

La calidad mínima es una **condición previa**. V sirve para comparar las opciones que la cumplen, no para comprar un incumplimiento.

## 2. Puntos de equilibrio

### T1. Volumen, error y reintento — DEMOSTRADO
**Hipótesis.** Ahorro neto por caso constante; D se paga una vez.
**Enunciado.** Con ahorro neto s > 0, compensa si y solo si N > D/s. Con s ≤ 0, nunca. Dejando fijo lo demás, el ahorro se anula con V* = s/Δe, φ* = s/C_ref y α* = s/a.
**Prueba.** El beneficio es N·s − D, lineal en N. Los otros umbrales salen de igualar a s cada término. ∎

### T2. La comprobación previa también se amortiza — DEMOSTRADO
**Hipótesis.** Casos independientes con el mismo riesgo p de fallo añadido. Comprobar uno cuesta a. Se exige demostrar, con confianza 1−δ, V·p ≤ θs (0 < θ < 1, θs < V). Se acepta solo con cero fallos.
**Enunciado.** Bastan n = ⌈ln δ / ln(1−θs/V)⌉ casos, y n < ln(1/δ)·V/(θs) + 1. Sin contar ese redondeo, el volumen que garantiza recuperar la inversión es como mucho

N(θ) = (D + A/θ) / ((1−θ)s), con A = ln(1/δ)·a·V/s,

y su mínimo está en θ* = 1/(1+√(1+D/A)). Si D = 0: θ* = ½ y **N* = 4·ln(1/δ)·a·V/s²**.
**Prueba.** Si p > θs/V, ver cero fallos tiene probabilidad (1−p)ⁿ < (1−θs/V)ⁿ ≤ δ. La cota de n sale de −ln(1−x) ≥ x. Aceptada la opción, queda al menos (1−θ)s por caso: el gasto D + a·n se recupera en N(θ). La derivada se anula si A(1−2θ) = Dθ², cuya raíz positiva es θ*. N(θ) tiende a infinito en 0 y en 1 y ese punto crítico es único, luego es el mínimo. ∎

**Consecuencia:** sin desarrollo, la mitad de ahorro exige **cuatro veces** más volumen. Las mejoras pequeñas son caras de demostrar.
**Límite:** exige cero fallos. Si el riesgo real es p₀, solo se aprueba con probabilidad (1−p₀)ⁿ.
Comprobado: 300 casos al azar contra una rejilla, 0 fallos.

### T3. Cuánto auditar — DEMOSTRADO en este modelo
**Hipótesis.** El funcionamiento bueno dura de media 1/λ casos. Después cada caso pierde L de más. La alarma necesita de media m auditorías, es decir, m/α casos. Reparar cuesta R y todo vuelve a empezar. No se cuentan falsas alarmas.
**Enunciado.** El coste medio por caso es g(α) = αa + (Lm/α + R)/(1/λ + m/α) ≤ αa + λLm/α + λR. La cota es mínima en α* = mín(1, √(λmL/a)). Si α* < 1, vale **2√(λmLa) + λR**. Basta que s supere esa cifra para que quede ahorro tras auditar.
**Prueba.** g es la ganancia media por ciclo (renovación con recompensa). Al quitar m/α del denominador sale la cota. αa + λLm/α es convexa y su mínimo libre es √(λmL/a); si pasa de 1, decrece en (0,1]. ∎

La idea es CONOCIDA: diseño económico de gráficos de control (Duncan, 1956; visto en [este listado](https://core.ac.uk/download/31144486.pdf) y otros solo por el buscador, sin leer el original).
Comprobado: 300 casos contra una rejilla, 0 fallos.

### T4. Seleccionar contexto o usar caché — DEMOSTRADO
**Hipótesis.** q preguntas seguidas sobre el mismo contexto, dentro de la caducidad y por encima del mínimo de la caché. La selección deja una fracción ρ, cambia en cada pregunta y no usa caché. Salida y pregunta cuestan lo mismo. ρ puede incluir la CPU, en tokens equivalentes.
**Enunciado.** Si w > r y ρ > r, seleccionar es más barato si y solo si **q < q* = (w−r)/(ρ−r)**. Si w > r y ρ ≤ r, seleccionar gana siempre.
**Prueba.** Por pregunta y token de contexto, la caché cuesta (w+(q−1)r)/q = r + (w−r)/q. Es mayor que ρ si y solo si (w−r)/q > ρ−r. ∎

**Combinar ambas.** Filtrar una vez por sesión, dejando una fracción ρ_U que sirva a las q preguntas, y guardar eso en caché:
- siempre cuesta menos que guardar todo, si ρ_U < 1 y el filtro sale gratis;
- gana a seleccionar por pregunta si y solo si ρ_U/ρ < q/(w+(q−1)r).

Con w = 1,25 y r = 0,1, la unión puede ser hasta 2,6 veces una selección con 4 preguntas, y 4,7 veces con 10. Hay que conocer las preguntas de antemano o filtrar por tema. **Calidad sin medir.**

### T5. Valor de la memoria — DEMOSTRADO
**Hipótesis.** Memoria = W + κL por conversación; 0 ≤ ΔW, W < M.
**Enunciado.** Sin redondear, quitar ΔW de los pesos multiplica las conversaciones por 1 + ΔW/(M−W); dejar el contexto en ρ las multiplica por 1/ρ. Las dos ganancias se multiplican. Quitar ΔW equivale a recortar el contexto una fracción **ΔW/(M−W+ΔW)**.
**Prueba.** La capacidad es (M−W)/(κL). La equivalencia sale de 1/(1−x) = 1 + ΔW/(M−W). ∎
Con redondeo, un ahorro que no completa otra conversación ni evita otra máquina vale 0. Más capacidad solo es dinero si hay cola y el cálculo no está saturado.

### T6. Combinar optimizaciones — DEMOSTRADO
**Hipótesis.** C(A) = Σ_j c_j·Π_{i∈A} f_ij, con c_j ≥ 0 y 0 ≤ f_ij ≤ 1.
**Enunciado.** Lo que ahorra añadir i no aumenta al haber aplicado antes otras. El ahorro conjunto no pasa de la suma de los ahorros por separado.
**Prueba.** Añadir i a A ahorra Σ_j c_j(1−f_ij)Π_{k∈A} f_kj, y cada producto baja o se mantiene al ampliar A. Sumando los pasos uno a uno sale lo segundo. ∎ Comprobado: 19.710 comparaciones, 0 fallos.

**Contraejemplo si hay escalones.** Hacen falta 12 GB y las tarjetas son de 10. Quitar 1 GB de pesos deja 11: dos tarjetas. Quitar 1 GB de caché, también. Quitar ambos deja 10: **una**. Por separado ahorran 0; juntos, una tarjeta.

**Regla práctica:** medir cada mejora encima de las que ya estén puestas.

## 3. Ejemplo A: preguntas por API
MEDIDO antes: tokens y respuestas con Qwen 0,5B, y CPU. SUPUESTO: 2 y 8 USD por millón de tokens de entrada y salida, 1 USD por hora de CPU, D = 5.000 USD, revisión a 0,05 USD. Datos: `../../../agentes/coste_total/`. Reproduzco su coste de E: 1,1709 USD por 1.000.

Mismas 350 preguntas:

| Opción | USD por 1.000 | Aciertos |
|---|---:|---:|
| Todo el contexto | 2,553 | 92 |
| Filtro de documentos | 1,342 | 144 |
| E | 1,148 | 142 |
| I | 1,004 | 147 |
| BM25, dos documentos | 0,823 | 120 |

| Umbral para E | Frente a todo (3.205 preguntas) | Frente al filtro (350) |
|---|---:|---:|
| Ahorro por 1.000 | 1,388 USD | 0,193 USD |
| Preguntas para pagar D | 3,60 millones | 25,9 millones |
| Con D y comprobación, fallo a 0,10 USD | 3,95 millones | 33,2 millones |
| Con D y comprobación, fallo a 1 USD | 4,83 millones | 55,8 millones |
| Auditoría manual máxima | 2,8 % | 0,39 % |

- Las filas con comprobación usan T2: suponen cero fallos en 4.866 y 17.009 casos frente a todo, y en 14.094 y 57.806 frente al filtro. **E no lo lograría frente a todo:** perdió 141 aciertos de 3.205. Contando solo pérdidas, deja de compensar si cada una cuesta más de 3,2 céntimos.
- Con un millón de preguntas, E ahorra 1.388 USD frente a todo: no paga los 5.000.
- BM25 casi no pide desarrollo. E solo lo supera si un acierto vale más de 0,52 céntimos (0,326 USD por 1.000 más, 22 aciertos más en 350).
- **Caché:** con ρ = 0,409, w = 1,25 y r = 0,1, q* = 3,7. La caché gana desde 4 preguntas. Coincide con el cálculo anterior (3,6, que incluye CPU y salida).
- **Auditoría óptima (ilustración):** un cambio cada 100.000 casos, 100 auditorías para verlo, 3 puntos más de fallos a 0,10 USD y revisión a 0,05. T3 da 0,77 USD por 1.000: el 56 % del ahorro frente a todo y **cuatro veces** el ahorro frente al filtro.

## 4. Ejemplo B: máquina propia
**Tiempo.** Ajuste sobre 326 respuestas en CPU ya guardadas, Qwen 0,5B (MEDIDO; Mac muy cargado, R² = 0,55):

T ≈ 0,37 s + 3,9 ms por token leído + 86 ms por token escrito.

Escribir un token cuesta como leer 22 (IC95: 15 a 32), no como 4 o 5, que es lo habitual en tarifas. Por eso el 59 % menos de tokens de entrada queda en un **39 % menos de tiempo previsto**; en las 26 preguntas con ambas medidas fue el 34 %. No vale para GPU ni para el 7B.

**Memoria del 7B.** MEDIDO en el Mac: 5.704 MB con salida FP16 y 4.966 con WL27, una conversación de 1.024 posiciones; 67 MB por conversación más. DEDUCIDO: conversaciones que caben usando el 90 % de la memoria, con los tokens medios del ejemplo A y 32 de salida.

| Memoria | FP16, todo | WL27, todo | FP16 + E | WL27 + E | Q5_K, todo | WL28, todo |
|---|---:|---:|---:|---:|---:|---:|
| 6 GB | 0 | 6 | 0 | 14 | 6 | 6 |
| 8 GB | 19 | 28 | 46 | 67 | 28 | 29 |
| 12 GB | 64 | 73 | 152 | 174 | 73 | 74 |
| 24 GB | 200 | 209 | 471 | 493 | 209 | 209 |

- Los pesos importan cuando la memoria va justa: con 6 GB, comprimir la salida decide si el modelo arranca.
- **Ese mérito no es propio:** Q5_K logra casi lo mismo. A 24 GB, pasar de Q5_K a WL28 equivale a recortar un 0,2 % el contexto.
- Q5_K y WL28 se deducen restando tamaños de archivo; no se midió su memoria en marcha. Que quepan no significa que se atiendan a buen ritmo.
- **Tiempo:** WL27 no demostró ahorro con una conversación (192 ms frente a 199) y con 16 salió un 8 % más lento, cerca del ruido. En la fórmula, su ahorro de tiempo es 0.

## 5. Ejemplo C: votos (unidad: votos)

| | Votos por caso |
|---|---:|
| Siete votos fijos | 7,00 |
| Parar con ventaja 3 | 3,38 |
| Lo mismo, auditando el 5 % hasta el final (48 votos) | 5,78 |
| Lo mismo, parando la auditoría al ser seguro el veredicto (23,9) | 4,58 |

DEDUCIDO de medidas. Auditar el 5 % se come dos tercios de la ventaja si los siete votos fijos no se auditan. Si se auditan igual, la diferencia absoluta se conserva.

Con T3, un cambio cada 100.000 casos, fallo valorado en 100 votos y 180 auditorías para avisar, convendría auditar el 1,5 % y costaría 0,72 votos por caso. λ y V son supuestos. Las 180 son una mediana simulada con otras apuestas, no las del núcleo actual, que en ese cambio no avisa.

## 6. Cuándo compensa cada cosa

| Optimización | Compensa | No compensa |
|---|---|---|
| Elegir contexto | Preguntas sueltas, respuesta corta, q < q* | Mismo documento repetido; fallo más caro que V* |
| Filtro por sesión + caché | Preguntas con evidencia común | La unión crece más que el límite de T4 |
| Comprimir pesos | Máquina propia y un escalón de memoria cerca | Se paga por token; sobra memoria; ya se usa Q5_K |
| Parar antes | Consultas caras y casos fáciles | La auditoría cuesta más que s |
| Ajuste propio | N mayor que el de T2 | Ya hay una regla sencilla parecida |

**Orden de decisión:** 1) calidad mínima; 2) mejor alternativa sencilla; 3) s frente a ella, con lo demás ya puesto; 4) restar reintentos, fallos y auditoría; 5) comparar N con T2. Si s ≤ 0 en el paso 4, se para.

## 7. Afirmaciones y límites
- Precios, D, coste de revisar, λ y V son **supuestos**. Las fórmulas permiten cambiarlos: [coste.py](coste.py).
- Los aciertos vienen de un modelo de 0,5B que mejora al leer menos. **Con uno grande puede invertirse.** Son bancos ya explorados, no una confirmación nueva.
- El ahorro frente al filtro sale de 350 preguntas (informe anterior: 14,4 %, IC95 12,3 a 16,5).
- T2 y T3 suponen casos independientes y cambios de un solo tipo. No incluyen falsas alarmas, latencia, mantenimiento ni recuperación de documentos.
- Antecedentes: el equilibrio de la caché es CONOCIDO en otra forma, comparado con no usarla ([guía](https://digitalocean.com/community/tutorials/prompt-caching-cost-break-even), vista solo en el buscador). El choque entre comprimir según la pregunta y la caché ya está en [2607.15516](https://arxiv.org/abs/2607.15516), según el informe anterior; no lo he releído.

## 8. Abierto
1. Coste real de desarrollar y de revisar: no hay registro de horas.
2. Cuánto crece la unión ρ_U en sesiones reales, y su calidad.
3. Frecuencia real de cambios λ.
4. t_e y t_s en GPU con el 7B, por tamaño de lote.
5. T2 permitiendo algunos fallos, y T3 con falsas alarmas.
6. Repetir el ejemplo A con un modelo de 7B o mayor y factura real.

## Pruebas
[ejemplo.py](ejemplo.py) genera [resultados.json](resultados.json) y [salida.txt](salida.txt). Un proceso, con turno. No se ejecutó ningún modelo.
