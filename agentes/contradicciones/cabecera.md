# Contradicciones en AUDITORIA_WEIGHTLAB.md

23 de diciembre de 2026. Leído entero (3.144 líneas, versión con SHA-256 `ec36dee3…4358c`). No lo he modificado.

**Resultado: 75 casos.** 13 contradicciones (A), 29 conclusiones superadas sin aviso (B), 20 frases que dicen más de lo medido (C) y 13 cuentas o rótulos mal (D). He comprobado 50 en los archivos y 22 con el propio texto; en 3 faltan los datos. Los 14 casos de la primera tabla cambian conclusiones; conviene empezar por ellos.

El patrón más repetido: la corrección existe, pero está cientos de líneas después. Quien lea solo la síntesis (sección 22) o el capítulo de producto (27) se lleva ideas que el propio informe ya abandonó. **Bastaría un aviso al principio de las secciones 4, 8, 17, 22, 27 y 35.**

## Qué se puede afirmar hoy

| Afirmación | Respaldo | Condición que hay que decir |
|---|---|---|
| WL28 (salida del 7B, 337 MB) cambia las predicciones la mitad que Q5_K calibrado (375 MB): razón de KL 0,51 [0,50; 0,53] | Medido, 240 textos en seis idiomas | Fuera de esos idiomas cambia más: 1,23. En perplejidad la ventaja es de una décima. Q6_K calibrado (447 MB) es mejor |
| WL27 pierde un 0,41 % en inglés y libera 738 MB al servir | Medido en 200 textos; memoria en Mac | Empata con Q5_K en inglés y pierde en español, coreano, árabe e hindi. No acelera |
| A 4 bits, nuestro códec compensado pierde un 4,9 % menos que un GPTQ reforzado y propio | Medido, 180 artículos, Qwen 0,5B, solo capas internas | No es «el mejor GPTQ» y no supera a EXL3 |
| A igual tamaño, compensar el error baja la perplejidad un 11 % a 3 bits y un 53 % a 2 | Medido en WikiText, Qwen 0,5B | Es la idea de QTIP y EXL3, no un método nuevo |
| Repartir mejor los bits baja la perplejidad un 21 % sin ocupar más | Medido, 180 artículos, Qwen 0,5B | Con el códec antiguo; sigue un 57 % peor que AWQ, que ocupa 2,6 veces más |
| Interacciones: con un 59 % menos de tokens de entrada, el modelo pequeño dice la respuesta más veces (1.334 frente a 966 de 3.205) | Medido; aguanta exigiendo la palabra entera (1.304 frente a 945) y barajando soluciones (3 por azar) | Banco de desarrollo, modelo de 0,5B; un filtro sencillo acierta lo mismo. En coincidencia exacta no hay diferencia (123 y 116) |
| Parar con 3 votos de ventaja gasta un 69 % menos que 11 votos fijos | Simulado con votos reales | Regla conocida; supone encargos siempre llenos |
| La aritmética y los bytes de los paquetes históricos cuadran | Medido por la auditoría; yo he repetido una parte | No dice nada de la calidad de los métodos |

## Qué no se puede afirmar

| No decir | Por qué |
|---|---|
| «Un 7B a 3 bits con menos del 2 %» | Lo más cercano medido a 3,0 bits es +16 % frente a GPTQ (Órbitas 11) |
| «Nunca se probó un 7B a 3 bits» | Sí se probó, y no cumplió |
| «Ganamos a EXL3» o «a llama.cpp» | EXL3: el examen dio «no ganamos». llama.cpp: solo reimplementaciones, ningún archivo suyo |
| «3 bits igualan a 4» | Pierde por 1,90 % calibrando en inglés y por 0,78 % en tres idiomas |
| «Responde un 15 % más rápido» | Medido: sin diferencia con una conversación y un 8 % más lento con 16 |
| «F de Órbitas 12 mejora a GPTQ» | −0,85 % [−3,5; +2,1]: no se distingue. Sí ocupa un 40 % menos que ese archivo |
| «La salida de Órbitas 11 es mejor que la de WL27» | Medidas sobre modelos y textos distintos; nunca enfrentadas |
| «Comprimir el vocabulario sale casi gratis» | Depende de los bits, la calibración y el reparto |
| «El error de pesos no sirve» | La prueba citada medía otra cosa y no detectó diferencia |
| «El reparto por frecuencia o por fila es nuestro» | VBQ y SoftWater ya lo publicaron, según la sección 62 |
| «Ahorro de 157 o 203 encargos» | Ninguno se ha reproducido |

## Lista completa

A = contradicción, B = superada sin aviso, C = dice más de lo medido, D = cuenta o rótulo. «Datos» = recalculado o leído en archivos; «texto» = basta el propio informe.
