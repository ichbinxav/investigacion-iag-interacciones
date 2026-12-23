# Energía en la inferencia de modelos de lenguaje (centros de datos)

## Respuesta
**Ahorrar el 50 % no está demostrado frente a un servicio ya bien ajustado. Sí se ha publicado frente a servicios mal ajustados.**
- La energía se va sobre todo en el acelerador: 58 % en la única flota con desglose publicado que he leído. Para bajar el total a la mitad tocando solo el acelerador habría que recortarle un 79 %.
- Lo que más ahorra ya se usa: lotes grandes, máquinas ocupadas, bajar la frecuencia y especular (un borrador barato propone y el modelo grande verifica).
- **Mi prueba no cumplió el criterio que escribí antes.** Decidir en cada momento cuánto proponer cuesta entre un 0,4 % y un 8,4 % menos que la mejor longitud fija; pedía un 10 %. Son unidades de un modelo de coste, no julios.
- Esta prueba no dice nada sobre si «el 60-70 % de los sistemas» puede lograrlo.

## 1. En qué se va
Petición mediana de texto de Gemini, mayo de 2025, 0,24 Wh (CONOCIDO, leído: [Google, tabla 1](https://arxiv.org/pdf/2508.15734)):

| Parte | Wh | % |
|---|---|---|
| Acelerador activo | 0,14 | 58 |
| Procesador y memoria del servidor | 0,06 | 25 |
| Máquinas en espera | 0,02 | 10 |
| Refrigeración y reparto eléctrico (PUE 1,09) | 0,02 | 8 |

Es una empresa muy optimizada que mide su propia flota; no representa a todas.

**Amdahl (DEDUCIDO).** Suponiendo que la refrigeración baja en proporción al resto, un recorte x del acelerador baja el total 0,64·x (el acelerador es 0,14 de los 0,22 Wh informáticos). Si el servidor baja igual, 0,91·x. Para un 50 % total hace falta x = 79 % o x = 55 %.

## 2. Qué es evitable y qué se hace ya
Leído con un extractor automático, salvo donde pone «buscador» (visto solo en el resumen del buscador).

| Palanca | Cifra publicada | Aviso |
|---|---|---|
| Lotes grandes | 3-5 veces menos por token ([2601.22076](https://arxiv.org/html/2601.22076)) | Se aplana al saturar; sube la espera |
| Conjunto de mejoras habituales | hasta 73 %; 38 % en código ([2504.17674](https://arxiv.org/html/2504.17674v1)) | Frente a PyTorch sin optimizar: rival débil |
| Escalado de máquinas, reparto y frecuencia | 52 % ([DynamoLLM](https://arxiv.org/abs/2408.00741), buscador) | No comprobé cómo de ajustado estaba su rival |
| Frecuencia | hasta 34 % ([GreenLLM](https://arxiv.org/html/2508.16449v1), buscador) | Frente al control de fábrica; en una prueba de generación, 8,9 % |
| Especular, lote 64 | 15-52 % según modelo ([2610.40287](https://arxiv.org/html/2610.40287)) | Solo tarjeta; elige el mejor borrador por modelo |
| Especular, lote 128 | **25,65 % más** energía ([2504.17674](https://arxiv.org/html/2504.17674v1)) | Otro borrador y otro equipo |
| Pesos de 8 bits frente a 16 | −11 % con lotes de 65-256; **+30 %** con 8-16 (medianas, [2601.22076](https://arxiv.org/html/2601.22076)) | Un modelo; en otro, 8 bits pierde siempre |

La última fila importa para WeightLab: **la mitad de bits no es la mitad de energía**, y puede gastar más.

**Cuánto queda (CONJETURA).** Un 27 % en el acelerador (mediana de los nueve modelos con cifra a lote 64) daría un 17-25 % del total a quien aún no especule. Sumar un 20 % por frecuencia llevaría a un 26-38 %, si ambos efectos se multiplicaran, cosa que nadie ha medido aquí. Quien ya usa las dos cosas tiene menos margen.

Google atribuye su mejora de 33 veces en un año sobre todo a cambios del modelo (23×), y a mejor ocupación 1,4×. El salto grande vino de hacer menos trabajo por respuesta, no de afinar el mismo.

## 3. Límite y regla
Coste de una ronda con k propuestas y lote B: a/B + s + t(k+1) + d·k. a: leer los pesos, compartido por el lote; s: coste por conversación y ronda; t: verificar un token; d: dibujarlo. Todos ≥ 0 y t > 0. Se define ρ = (a/B+s)/t.

**Proposición 1 (DEMOSTRADO en este modelo).** Si cada ronda acepta n ≤ k y emite n+1 tokens, el ahorro frente a no especular es como mucho ρ/(1+ρ).
*Prueba.* Como k+1 ≥ n+1, el coste por token emitido es al menos t(k+1)/(n+1) ≥ t. Sin especular es a/B+s+t = t(1+ρ). El cociente es al menos 1/(1+ρ). ∎
*Casos:* ρ=0,25 → 20 %; ρ=1 → 50 %; ρ=4 → 80 %. Si ρ < 1, ningún borrador ahorra la mitad.

**Proposición 2 (DEMOSTRADO con estas hipótesis).** Sea d=0, λ un precio fijo por token emitido y S_j la probabilidad, según lo visto hasta la propuesta j, de que las j primeras se acepten. Si S_j está bien calibrada y no crece con j, minimiza E[coste − λ·emitidos] proponer mientras λ·S_j > t.
*Prueba.* Decidir si k ≥ j usa solo lo visto hasta j. Luego E[coste − λ·emitidos] = constante + E[Σ_{j≤k}(t − λS_j)]. Los sumandos no bajan con j, así que la suma mínima, caso a caso, se obtiene parando antes del primero no negativo. ∎
Si las rondas son independientes e iguales, el λ que minimiza el coste por token es ese mismo coste mínimo (método de Dinkelbach, CONOCIDO). En texto real eso es solo aproximado.

No es una idea nueva: [SpecDec++](https://arxiv.org/abs/2405.19715) (buscador) ya prueba que la regla óptima es un umbral sobre la probabilidad de rechazo.

**Contraste con julios publicados.** Con s=0, dos lotes (1 y 64) bastan para estimar a y t. El techo resultante **se incumple en 4 de 9 modelos**: por ejemplo, gemma-4-31B, techo 37 %, publicado 51 %. La versión simple con s=0 (o t constante) es, pues, falsa para ellos, y no se puede sacar ρ de la curva de lotes. Hay que medir t variando k con el lote fijo.

## 4. Prueba (MEDIDO en simulación)
Criterio previo en [CRITERIO.md](CRITERIO.md). Texto: código de la biblioteca de Python; 185 archivos disponibles para el borrador (453.555 tokens), 30 para ajustar y 40 de examen, separados. El texto real hace de modelo grande y el borrador es de n-gramas. No se ejecutó ningún modelo de lenguaje.

Coste por token en el examen (menos es mejor; verificar un token = 1, d = 0,02):

| ρ | Sin especular | Mejor longitud fija | Umbral por token | Regla | Adivino perfecto | Regla / fija [95 %] |
|---|---|---|---|---|---|---|
| 0,25 | 1,25 | 1,25 | 1,351 | 1,244 | 1,150 | 0,996 [0,993; 0,998] |
| 1 | 2 | 2 | 1,895 | 1,832 | 1,573 | 0,916 [0,909; 0,922] |
| 4 | 5 | 4,051 | 3,970 | 3,864 | 3,268 | 0,954 [0,944; 0,963] |
| 16 | 17 | 11,744 | 11,556 | 11,193 | 10,044 | 0,953 [0,947; 0,959] |
| 64 | 65 | 39,847 | 40,198 | 38,999 | 37,149 | 0,979 [0,972; 0,985] |

- **Criterio no cumplido:** 0 de 5 casos llegan al 10 % frente a la longitud fija.
- Frente a no especular, la regla ahorra 0,4, 8, 23, 34 y 40 %. Ni con ρ=64 llega a la mitad.
- Gana al umbral por token un 2,7-3,3 % (7,9 % con ρ=0,25), pero **esa ventaja está algo inflada**: a ese rival no le ofrecí «no especular» y le cobré una propuesta de más al llegar al tope (hasta cerca de un 0,6 % con ρ=1).
- Pierde frente a la fija en 12, 0, 4, 0 y 6 de los 40 archivos; el peor, un 1,3 % más caro.
- El adivino, que sabe cuántas acertarán, solo mejora la regla entre un 5 y un 15 %. Con este borrador, afinar cuándo parar da poco más; haría falta un borrador mejor.
- El resultado del modelo grande no cambia: todo se verifica (con elección determinista y salvo redondeos numéricos).
- La regla solo usa aritmética simple, cuyo coste no se midió. El cálculo duró 35 s, por encima de los 30 pedidos.

## 5. Qué haría
1. Medir antes de inventar: julios por respuesta útil, ocupación, tamaño de lote y espera. Si la ocupación es baja, empezar por ahí.
2. Especular solo donde ρ, medido variando k con el lote fijo, sea claramente mayor que 1.
3. En WeightLab, comparar julios por token con el lote real, no bits por peso.

## Abierto
- Julios reales de la regla, con modelos y tarjeta de verdad.
- Si frecuencia y especulación se suman: ambas aprovechan que la memoria sea el freno, así que podrían solaparse.
- Reparto de energía en operadores menos optimizados que Google.

Reproducir: `./lanza.sh`. Archivos: [prueba.py](prueba.py), [resultado.json](resultado.json), [salida.txt](salida.txt).
