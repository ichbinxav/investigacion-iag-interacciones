# Crítica final de las seis áreas (23-12-2026)

## Veredicto
- **Las tres afirmaciones matemáticas que he comprobado se sostienen.** No he encontrado ningún teorema falso entre los que he seguido.
- **Las áreas sí se contradicen en lo práctico.** Lo más grave: usan dos definiciones incompatibles de «fallo». Con una, el selector E aprueba con holgura; con la otra, suspende.
- **No está todo resuelto.** Falta medir la cadena completa, una factura real y tiempo o energía. Más teoría no lo sustituye.
- Lo añadido aquí tampoco tiene segunda revisión.

## 1. Las tres afirmaciones comprobadas

Elegidas por lo que depende de ellas: el mejor candidato propio, el cambio que evita apartar datos y la regla que une las dos líneas. Programa: "critica.py"; salida: "critica.txt". Lo escribí sin mirar los programas ajenos.

| Afirmación | Cómo la comprobé | Resultado |
|---|---|---|
| **Fórmula de ventanas y su optimalidad**, con bordes | Juego exacto sobre los 3ⁿ estados: el mejor lector determinista contra el peor adversario, con el certificado calculado aparte | **Se sostiene.** 86 de 86 casos con k ≤ m y n ≤ 9 (MEDIDO). No repasé entera la demostración general |
| **Teorema C1**: probar una tabla aprendida sin apartar casi la mitad | Seguí los seis pasos y programé el peor adversario adaptativo | **Se sostiene** (DEMOSTRADO). En cuatro casos, el adversario supera la binomial y nunca la cota de C1 |
| **Medir la cadena directamente nunca da peor cota que sumar las de los pasos** | Demostración corta propia, abajo, y 225 casos con dos pasos | **Se sostiene** (DEMOSTRADO). 0 fallos; con 3 pasos y 3.000 casos sin fallos, 0,0998 % frente a 0,4092 % |

C1, cifras propias:

| r, K, k | Binomial | Adversario | Cota C1 |
|---|---:|---:|---:|
| 0,2, 25, 2 | 0,0982 | 0,1212 | 0,2511 |
| 0,3, 16, 2 | 0,0994 | 0,1226 | 0,2533 |
| 0,2, 30, 3 | 0,1227 | 0,1605 | 0,3326 |
| 0,1, 30, 1 | 0,1837 | 0,2160 | 0,3777 |

**Demostración de la tercera.** *Hipótesis:* los mismos n casos independientes; xᵢ fallos en el paso i; x ≤ Σxᵢ fallos de la cadena; riesgos estadísticos δᵢ > 0 con suma δ < 1; U(x, δ) es la cota de Clopper-Pearson.
1. Sea pᵢ = U(xᵢ, δᵢ). Si Σpᵢ ≥ 1 no hay nada que probar.
2. Si no, se toma una multinomial de n casos con categorías de probabilidad pᵢ y recuentos Nᵢ. Si ΣNᵢ ≤ Σxᵢ, algún Nᵢ ≤ xᵢ.
3. Luego P(Bin(n, Σpᵢ) ≤ Σxᵢ) ≤ Σδᵢ = δ, y por tanto U(Σxᵢ, δ) ≤ Σpᵢ.
4. U crece con x, así que U(x, δ) ≤ Σpᵢ. ∎

**Seguidas solo a mano, sin hallar huecos:** el algoritmo por fases con ruido (Teorema D), los teoremas B1 y B2 de la media, y el valor con azar (w²−1)/(2w+1) para n = w+1.

## 2. Contradicciones entre áreas

### 2.1. «Fallo» significa dos cosas. Es lo más importante
- «Unir» y «Dudas» quieren acotar los **fallos añadidos**: casos que el original acertaba y la cadena no.
- «Práctica» acepta la cadena si el acierto **neto** no baja más de 3 puntos. Ahí los aciertos nuevos tapan los perdidos.

**Relación (DEMOSTRADO).** Si G es la proporción de aciertos ganados y L la de perdidos, el neto es G−L y la discordancia G+L. Por tanto L = (discordancia − neto)/2.

- Con la discordancia del 20 % y el neto cero que supone el plan de cuatro brazos, **L = 10 %**. Pasaría la prueba de 3 puntos y tendría cinco veces los fallos que permite un límite del 2 %.
- Ya ocurre con datos guardados: E acierta el 41,6 % frente al 30,1 %, pero **pierde 141 de 3.205 aciertos, un 4,4 %**. No cumple un límite del 1 ni del 2 % de fallos añadidos (DEDUCIDO de cifras MEDIDAS con un modelo de 0,5B).
- «Bastan 299 casos sin fallos» para la cadena es cierto como cuenta, pero irreal si incluye E: con un 4,4 %, la probabilidad de no ver ninguno es de cerca de 1 entre 700.000.

**Decisión necesaria antes de medir:** elegir acierto neto, fallos añadidos o ambos, cada uno con su límite. Es una decisión del dueño, no estadística.

### 2.2. El 88,7–92,1 % de ahorro en votos usa un rival que otra área descarta
«Núcleo» compara con el panel completo de 51,43 votos. «Cifras» dice que 7 votos fijos ya fallan menos del 1 %. Con los mismos datos (DEDUCIDO):

| Auditoría | Votos por caso | Frente al panel | Frente a 7 sin auditar | Frente a 7 con igual auditoría |
|---|---:|---:|---:|---:|
| Actual, sin corte | 5,82 | 88,7 % | 17 % | 38 % |
| Con corte | 4,61 | 91,0 % | 34 % | 44 % |
| Centinelas y ráfaga | 4,20 | 91,8 % | 40 % | 46 % |
| Detector variable | 4,09 | 92,1 % | 42 % | 47 % |

La mejora por auditar mejor es real. El titular del 92 % no debe usarse solo. Además, casi todo el ahorro lo da una regla conocida: parar con tres votos de ventaja usa 3,40.

### 2.3. Una vía se cerró con un argumento ya retirado
«Dudas» pasa a «conviene cerrarla» la pregunta de llegar a KL 0,87 frente a EXL3, apoyándose en el límite gaussiano. «WeightLab» retiró ese límite como tope real: en la matriz medida, EXL3 emulado queda a 0,39 bits de su suelo ponderado.
- **Debe quedar abierta, con prioridad baja para la rejilla.** Lo prometedor es la calibración.
- Orientación (DEDUCIDO): bajar el error a 0,87 equivale a unos 0,10 bits, y la regla de la mitad sugiere unos 0,14 recuperables en una MLP. Supone que la KL sigue al error ponderado, y EXL3 también podría calibrarse mejor. No es una promesa de victoria.

### 2.4. No hay un selector definido para la prueba conjunta
«Práctica» usa «nuestro selector»; su informe aclara que E no sirve tal cual y espera a la versión 2, sin congelar. «Unir» retira E, prefiere I (elegido tras ver los datos) y además propone mirar todos los documentos. **Los cuatro brazos no pueden empezar hasta fijar uno.**

### 2.5. El riesgo se promete en la media o por grupo, según el área
- El núcleo promete el 2 % en la mezcla. «Unir» lo exige por procedencia y el ahorro baja del 46,5 al 34,7 %. «WeightLab» lo exige en cada idioma.
- El detector limita las falsas alarmas solo si el riesgo no pasa de lo prometido **en cada momento**. Una política aprobada en la mezcla puede saltar cuando llegue una racha del grupo difícil, sin que nada haya empeorado (DEDUCIDO).
- **Propuesta:** prometer por grupo reconocible; la mezcla, solo como dato secundario.

### 2.6. El mismo «dev» de MuSiQue tiene dos destinos
Está reservado para el aviso de cambios y «Práctica» lo quiere para los cuatro brazos; además, «Unir» necesita preguntas nuevas para confirmar su método. Solo se abre una vez: hay que congelarlo todo antes o asignarlo a un único fin.

### 2.7. Textos que se han quedado atrás

| Dónde | Dice | Debe decir |
|---|---|---|
| "dudas_cierre" | Las 289 desigualdades de XLIV no se han repetido | «Ventanas» las rehízo con programa propio para f ≥ 3. La brecha ≤ 4,883 % desde f = 13 ya no depende solo de XLIV |
| "dudas_cierre" | Con f = 2, entre 12,92 y 37,50 % | Entre 14,02 y 37,50 % |
| "dudas_cierre" | La media óptima sigue sin demostración | Demostrada si n ≤ w+1 o w = 2; abierta en el resto |
| "dudas_cierre" | 3,21 bits «con riesgo de 1 entre 1.000 por decisión» | Ese riesgo es sobre el sorteo del redondeo. Para una tabla ya fijada solo se sabe, con un 95 %, que falla menos del 2 % |
| "datos_nuevos/LEEME.md" | Barajar es legítimo porque los votos no dependían de las respuestas | Vale para reproducir el archivo, no para predecir votos nuevos: se quitó el 11 % según lo respondido |

**No es contradicción:** «5 % desde f = 13» es la distancia a la mejor estrategia; «desde f = 22», el sobrecoste frente a quien ya sabe la respuesta. Hay que decir siempre cuál.

## 3. Preguntas importantes sin responder
1. **¿Qué es un fallo y cuánto cuesta?** Ver 2.1. Sin esto no se puede juzgar el motor.
2. **¿Funciona la cadena completa?** Solo hay 18 preguntas, que no deciden nada. El plan de cuatro brazos tampoco incluye el tercer atajo, menos revisión.
3. **¿Para qué sirve la fórmula de ventanas?** Ningún área da una aplicación con coste medido. Leerlo todo ya queda cerca del óptimo en peor exceso.
4. **¿Hay sitio para ganar en los datos nuevos?** Falta medir el techo de Galaxy Zoo y MuSiQue en desarrollo. El criterio de la versión 2 exige ganar con claridad en dos aplicaciones; sin techo, abrir el examen puede gastarlo para nada.
5. **¿Cuánto tiempo, energía y dinero se ahorra?** No hay ninguna medida del conjunto.
6. **¿Cuánto pierde la mezcla de C1 frente a la última tabla?** Puede comerse el 27–31 % de casos ahorrados.

## 4. Sin comprobar
- Lo marcado [R] en los cierres. Aquí solo reciben una segunda lectura C1, el Teorema D, B1, B2 y el valor de n = w+1.
- La tabla de ahorro del azar (9,8–13 %) y los avisos de NumPy en la simulación de ruido.
- Las simulaciones de alarmas y del piloto.
- Que los votos lleguen en orden al azar.
- Las 26 filas Walsh: dependen de un resultado externo y de una enumeración sin repetir.
- Toda la novedad. Varios antecedentes se vieron solo en el buscador, incluido arXiv 2511.06170, cercano al Teorema D.

## 5. Qué cambiaría el rumbo, por orden
1. **Fijar la definición de fallo y el selector.** Cuesta una decisión y evita una prueba inútil.
2. **Medir los techos en desarrollo.** Si no llegan al 5 %, no abrir ese examen.
3. **Hacer la prueba conjunta** publicando siempre aciertos ganados, perdidos y neto, y comparando con GPTQ más una regla sencilla.
4. **Pedir una factura real** antes de programar un producto.
5. **Enviar la fórmula de ventanas a un especialista**, citando a Rivest (1977).

Si la prueba conjunta no supera al control sencillo, lo defendible será un servicio de medición y garantía con métodos conocidos, no un motor propio.

## 6. Límites
No he abierto exámenes, ejecutado modelos ni buscado en la web. Leí completos los seis cierres y "ventanas/DEMOSTRACION.md"; de los demás documentos, solo partes. El cálculo fue uno, con turno y unos 4 segundos de procesador.
