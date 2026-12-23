# Auditoría 37: precision_certificada y AUDITORIA_WEIGHTLAB.md (23-12-2026)

## Veredicto
- **precision_certificada:** los números son ciertos y la garantía por decisión es correcta. Repetido: 3,205 bits, 100 de 100. Pero se compara con rivales flojos y con una vara poco exigente. Mejorado, el certificado baja a **2,61 bits** (3.000 estados, 0 decisiones cambiadas). La regla sencilla, bien hecha, gasta **1,96**: sigue ganando en gasto.
- **AUDITORIA_WEIGHTLAB.md:** de 13 secciones, he recalculado 166 valores desde los datos guardados, con código y semilla propios. **Cuadran los 166.** El problema no son las cifras, sino frases superadas que siguen en el texto y un error estadístico sin corregir en 19.5.

## Fallos

### precision_certificada
1. **Media. La vara oculta un mal resultado.** El archivo de referencia, `mix_337.bin`, ya ocupa 4,95 bits por peso (337.341.872 × 8 / 544.997.376). El certificado A gasta 6,30: **más que leer la respuesta exacta**. «Apenas ahorra» (RESULTADO.md:7) debería decir «gasta un 27 % más». El rival fijado (4,67) solo ahorra un 6 %. El criterio 2 comparaba con 8 bits.
2. **Media. El rival de 2 bits era flojo.** `rival3000.py` le hace pagar el sorteo del redondeo (2,32 bits en vez de 2), que solo necesita el certificado. Con tres valores por peso y repasando 256 filas gasta 1,96 bits y acierta 3.000 de 3.000 (con 64 filas: 1,94 y 2.999). B gasta un **64 % más** que esa regla, no un 20 % (RESULTADO.md:23). El 256 lo elegí después de ver el resultado.
3. **Leve. La garantía no cubre todo lo que se cobra.** `mide.py` cobra las 64 coordenadas comunes a 16 bits, pero calcula con 32. Ese redondeo llega a 0,0085 y supera la holgura fija de 0,002 en el 0,6 % de los pares. No rompió ninguna cota, porque la de Hoeffding sobra; al afinarla hay que contarlo.
4. **Leve. Un límite falso.** «No vale para elegir al azar según probabilidades» (RESULTADO.md:33). Sí vale; ver la demostración.
5. **Leve. Reproducción incompleta.**
   - Las direcciones se leían de una ruta externa (`DIRS`) que no se guardó. Se regeneran con `direcciones.py`.
   - `otro.py` no guardó su salida, y su primera línea dice 20.000 filas más 300 cuando usa 12.000.
   - Hubo un ensayo con 8 estados antes de congelar (`ensayo_8.jsonl`, 08:36; huellas, 08:38) que RESULTADO.md no menciona.
6. **Leve. «0 fallos en 456 millones de pares» pesa menos de lo que parece:** es un solo sorteo compartido. La garantía sale de la demostración, no de esa cuenta.

### AUDITORIA_WEIGHTLAB.md
1. **Media. Sección 19.5 (líneas 827-835), sin corregir.** Trata las predicciones de un mismo texto como independientes. Con 2.048 dice ±6,2 %; agrupando por texto o ventana sale entre 10,7 y 16,9 % (de 1,9 a 2,9 veces más). Además usa ese error para F frente a GPTQ, que es una comparación emparejada. Para eso valen los intervalos de la sección 5.
2. **Media. Se puede citar mal.** Hay 70 correcciones, casi siempre debajo de la frase falsa, que sigue escrita. Ejemplos: título de la sección 4, «El mejor resultado del proyecto»; línea 1067, «el resultado más sólido del proyecto»; tabla de 22.1, «sale casi gratis».
3. **Leve. Sección 61.** Los intervalos no se corrigen por hacer muchas comparaciones. Con 18, la desventaja de WL27 frente a Q5_K se mantiene en español, coreano y árabe; en hindi deja de estar demostrada ([−0,01; +0,64]). Y perder 512 aciertos y ganar 409 en inglés **sí** es una bajada demostrada, aunque pequeña (0,10 puntos; p = 0,0009 cambiando signos por texto).
4. **Leve. Sección 54.** No dice que el +276,69 % es a temperatura 1. Con la calibrada del mismo archivo es +273,2 %. La conclusión no cambia.

## Mejoras medidas

| Certificado B, riesgo 0,001 | Bits | Estados | Cambiadas |
|---|---:|---:|---:|
| Antes, mismos 100 estados | 3,205 | 100 | 0 |
| Cota ajustada, mismos 100 | 2,720 | 100 | 0 |
| Antes, 300 estados nuevos | 3,154 | 300 | 0 |
| Cota ajustada, mismos 300 | 2,715 | 300 | 0 |
| **Y primer nivel de 3 celdas (elegido)** | **2,607** [2,583; 2,632] | 3.000 | 0 |
| Primer nivel de 4 celdas (secundario) | 2,550 [2,536; 2,565] | 3.000 | 0 |

En los 100 estados originales, las dos últimas dan 2,599 y 2,570.

- **Cota ajustada.** El error de redondeo es uniforme y su varianza es p²/12. Hoeffding usa el peor caso, p²/4. El radio baja un 42 % sin leer nada más. Incluye ya el redondeo del fallo 3.
- **Primer nivel.** Lo elegí con 200 estados de calibración, donde los dos casi empataban (2,484 y 2,485). En el examen ganó el otro. La cifra que vale es la elegida: 2,607.
- **La cota ya casi no tiene holgura.** En 3.000 estados, uno de 8.200 millones de pares se salió, sin cambiar ninguna decisión. Si el error fuera normal se esperaría 1,1; la cota permite 18.
- **Elegir al azar según probabilidades** (300 estados, temperatura 1): 2,536 bits y 300 de 300 iguales.
- **En el modelo entero** ahorraría un 4,3 % de los bits leídos por palabra, con cuerpo GPTQ y frente a leer `mix_337.bin`. La regla sencilla, un 5,5 %.

### Demostración completada
Sea U el sorteo del redondeo, hecho una vez.
1. **Cota.** Con paso p, el error de cada peso es uniforme en [−p/2, p/2] e independiente entre columnas. E[exp(tX)] = senh(tp/2)/(tp/2) ≤ exp(t²p²/24). Entonces P(error > r) ≤ exp(−6r²/Σp²h²).
2. **Sucesos.** Para no perder a la ganadora basta con que ninguna fila quede sobrevalorada y que la ganadora no quede infravalorada: V+1 sucesos por nivel, no 2V.
3. **Muchas palabras.** Sea h₁…h_T el camino del modelo de referencia, que no depende de U. Si la cota se cumple en esos T estados, por inducción el camino certificado es el mismo. Riesgo total: como mucho T·δ. Hace falta que el texto de partida no dependa de U y que la aritmética del cuerpo sea la misma.
4. **Al azar.** Elegir según las probabilidades equivale a tomar el máximo de puntuación/temperatura + ruido de Gumbel. Si ese ruido se sortea aparte de U, el camino de referencia sigue sin depender de U y vale el punto 3.

La cota subgaussiana y el truco de Gumbel son conocidos. No he buscado si alguien los ha juntado así.

### Texto que propongo
- **RESULTADO.md:7:** «El certificado sin riesgo gasta más que leer el archivo exacto (6,30 frente a 4,95). Con riesgo de 1 entre 1.000 baja a 2,61. Una regla sencilla sin garantía gasta 1,96».
- **19.5:** «Agrupando por texto, el error típico con 2.048 predicciones es del 11 al 17 %. Para comparar dos versiones se usa el intervalo emparejado».

## Para la IAG (PHI CORE)
- **Sirve:** descartar candidatos con cálculo barato y afinar solo los dudosos, con la cota ajustada. Encaja si algún día hay que elegir el mejor entre miles de planes o leyes. También sirve la idea del punto 3: un solo sorteo vale para toda una vida si las decisiones certificadas no lo delatan.
- **No sirve ahora:** el núcleo guarda pocos candidatos (hasta 8 por lenguaje) y ahí no hay nada que ahorrar. Tampoco vale para cantidades sin ganador.
- **De WeightLab:** nada hace a la máquina más lista; es compresión. Lo aprovechable es el método: congelar antes, contar por universo y no por observación, y poner el rival más fuerte.

## Lo que falta
- Tiempo y energía reales: todo son bits leídos. Subir de nivel filas sueltas puede ser más lento.
- Un solo modelo y una sola capa. Los 3.000 estados salen de 340 textos y ya se habían usado para medir la regla sencilla.
- No recalculado: secciones 1-50, 52, 53, 55, 57 a 60, 62, 64, 65, 67, 68 y 72, salvo la 19.5 y cinco cuentas sueltas en 5, 38, 58 y 62. De 1 a 47 solo he leído partes. No he abierto los paquetes originales ni comprobado citas de internet.

## Repetir
`cifras37.py` y `errores37.py` van sin argumentos. `cert37.py` (cota), `cert37b.py` (primer nivel), `cert37b_cien.py` (100 originales) y `cert37c_azar.py` (al azar) explican su uso arriba; necesitan antes `cert37.py dirs CARPETA`, y `cert37.py` un `CORRIDA_tramos.json` con el inicio de cada tramo. Resultados en los `.json`. Usan la GPU del Mac en tramos de menos de 25 segundos.
