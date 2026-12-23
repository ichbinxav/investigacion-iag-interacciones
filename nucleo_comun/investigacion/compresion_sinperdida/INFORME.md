# ¿Cuánto más se puede quitar sin pérdida a los archivos ya cuantizados?

## Respuesta

Depende de cómo se cuantizó. Todo es del Qwen2.5-0.5B-Instruct; nada se ha medido en el 7B.

| Archivo o parte | Ahora | Sin pérdida | Se quita | Etiqueta |
|---|---:|---:|---:|---|
| Índices GPTQ de 4 bits | 4 bits/peso | **3,397** con códec real; 3,357 con mejor contexto, sin construir | 15 % (16 %) | MEDIDO |
| Índices AWQ de 4 bits | 4 | 3,53 (contexto por grupo o por grupo y columna), sin códec | 12 % | MEDIDO, 113 de 168 matrices |
| Bits de rejilla tipo EXL3, 4 bits | 4 | 3,996 | **0,1 %**; como mucho 2,9 % | MEDIDO en gaussiana emulada |
| Bits de rejilla tipo EXL3, 3 bits | 3 | 2,998 | **0,1 %**; como mucho 2,6 % | igual |
| Vocabulario en F16 (viene de BF16) | 16 bits/valor | **10,546** con códec real; 13 con solo quitar bits nulos | 34 % (19 %) | MEDIDO |
| Archivo GPTQ entero | 459,4 MB | **337,2 MB** | **26,6 %** | MEDIDO por partes |
| Archivo AWQ entero | 730,7 MB | cerca de 350 MB | cerca del 52 %; 37,3 puntos son una copia repetida | DEDUCIDO |

Tres conclusiones:

1. **Lo grande no está en los índices.** De los 122 MB que se quitan al GPTQ, 93 salen del vocabulario sin cuantizar y 27 de los índices. En AWQ, la cabeza de salida es una copia exacta del vocabulario: 272 MB que sobran.
2. **En los índices casi todo es que unos valores salen más que otros.** Las dependencias entre pesos que hemos sabido buscar valen 0,01 bits o menos por peso.
3. **Esto no permite superar a EXL3.** Su rejilla ya gasta casi todos sus bits. La codificación entrópica y la rejilla cobran la misma ganancia por dos caminos: no se suman.

**Coste de lectura:** el códec propio, sin optimizar, tarda 17-20 ns por índice en un hilo. Descodificar una vez al descargar compensa con conexiones de menos de unos 90 Mbit/s. Descodificar en cada lectura con esta CPU no compensa.

## 1. Demostraciones

### Teorema 1. Límite inferior desde la distorsión. DEMOSTRADO (argumento clásico, CONOCIDO)

**Hipótesis.** W=(W₁…Wₙ) es una fuente aleatoria. El archivo es Q=f(W), quizá con azar independiente. De Q se reconstruye Ŵ=g(Q), con distorsión media esperada por peso D. Rₙ(D) es el mínimo de I(W;V)/n entre todas las V con distorsión media ≤ D. Un código sin pérdida, de descodificación única, usa L(Q) bits.

**Enunciado.** E[L]/n ≥ H(Q)/n ≥ Rₙ(D). Si el archivo gasta R bits por peso, ningún compresor sin pérdida quita de media más de R − Rₙ(D).

**Demostración.**
1. Descodificación única implica la desigualdad de Kraft, y de ella E[L] ≥ H(Q).
2. H(Q) ≥ H(Q) − H(Q|W) = I(W;Q), porque la entropía condicionada de una variable discreta no es negativa.
3. Ŵ depende solo de Q: por procesado de datos, I(W;Q) ≥ I(W;Ŵ).
4. Ŵ cumple la restricción de distorsión, luego I(W;Ŵ) ≥ n·Rₙ(D). ∎

Para gaussianas independientes de varianza σ² y D ≤ σ², Rₙ(D)=½·log₂(σ²/D) (CONOCIDO, Shannon).

**Alcance.** Es un límite en media sobre una fuente, no sobre un archivo concreto. Para un archivo suelto no hay límite calculable: siempre podría existir un programa corto que lo genere. Lo único general es el recuento: menos de una fracción 2^(1−k) de los archivos de n bits puede acortarse k o más bits, porque hay menos de 2^(n−k+1) programas de longitud ≤ n−k. ∎

### Teorema 2. Las simetrías de la red casi no dan nada. DEMOSTRADO

**Enunciado.** Sea Γ un grupo finito que actúa sobre los archivos Q sin cambiar la función de la red. Guardar solo la clase [Q] ahorra como mucho log₂|Γ| bits de media.

**Demostración.** H(Q)=H([Q])+H(Q|[Q]), y cada clase tiene como mucho |Γ| elementos, así que H(Q|[Q]) ≤ log₂|Γ|. ∎

**Cuenta (DEDUCIDO).** En una capa se pueden permutar las 4.864 neuronas de la MLP (log₂ 4864! ≈ 52.560 bits) y cambiarles el signo (4.864 bits). Entre 14.909.440 pesos son **0,0039 bits por peso, un 0,1 %**. Las cabezas de atención añaden unas decenas de bits por capa. Además, la igualdad es en aritmética exacta: con coma flotante cambia el orden de las sumas, y con grupos de 128 no toda permutación conserva las escalas. No se construye.

### Proposición 3. Cuándo compensa leer comprimido. DEMOSTRADO (álgebra)

Sea s el número de bits ahorrados por peso, t el tiempo de descodificar un peso, B el ancho de banda en bits/s, e_m la energía de mover un bit y e_d la de descodificar un peso. Se supone que el resto del trabajo no cambia.
- En serie, se gana tiempo si y solo si s/B > t, es decir, **B < s/t**.
- Solapando lectura y descodificación, el tiempo por peso es max(b'/B, t), con b' los bits comprimidos. Se gana si y solo si t < b/B, con b los bits originales.
- Se gana energía si y solo si **e_d < s·e_m**.

## 2. Mediciones

### Dónde está el sobrante (`a_inventario.py`)

- GPTQ: 178,9 MB de índices, 272,3 de vocabulario F16, 5,6 de escalas, 1,4 de ceros y 1,0 de `g_idx`.
- Los ceros son constantes en las 168 matrices y `g_idx` es siempre i//128: **0 bits** ambos, 2,4 MB.
- El vocabulario es BF16 guardado como F16. El 99,79 % de los valores tiene los 3 bits bajos a cero; las excepciones encontradas son números subnormales, el 0,33 %. Se comprobó la igualdad con el original en 20.000 filas.
- AWQ: `lm_head` y el vocabulario son idénticos, valor a valor.

### Índices (`b_indices.py`), bits por peso con tablas y parámetros incluidos

| Modelo de probabilidad | GPTQ | AWQ (parcial) |
|---|---:|---:|
| Una tabla por matriz | 3,390 | 3,651 |
| Tabla según la varianza del grupo | 3,367 | 3,534 |
| Varianza de grupo × columna | **3,357** | **3,526** |

En AWQ hay que sumar 0,017 bits de los ceros; el formato gasta 0,031.

**Por qué sale 3,4 (DEDUCIDO y comprobado).** La escala la fija el mayor de 128 pesos, así que los valores extremos se usan poco. Con pesos gaussianos y esa regla, la simulación da 3,48 bits. Los reales dan 3,39 por tener colas más largas.

### Dependencias entre pesos (`d_sondas.py`), cinco recortes de 896×896

| Recorte | Solo varianza | Mezcla de 7 contextos | Igual, pesos permutados | Rango bajo, ganancia neta |
|---|---:|---:|---:|---:|
| capa 3 q_proj | 3,2877 | 3,2796 | 3,2900 | +0,011 (rango 4) |
| capa 3 o_proj | 3,3500 | 3,3500 | 3,3521 | negativa |
| capa 12 up_proj | 3,3441 | 3,3449 | 3,3462 | negativa |
| capa 20 down_proj | 3,3077 | 3,3069 | 3,3098 | negativa |
| capa 20 q_proj | 3,1303 | 3,1281 | 3,1324 | +0,009 (rango 4) |

La mezcla mira vecinos de fila y columna y el máximo del grupo, y se mide sin mirar adelante. Frente al control permutado aporta entre 0,001 y 0,010 bits. La cuenta del rango bajo supone factores de 5 bits. Esto acota **estas** familias de contexto, no todas.

### Escalas

Cuestan 0,125 bits por peso (16 por escala). Quitando el efecto de fila y bloque, un código de Laplace ideal gasta 11,2 bits por escala: ahorra **0,037 bits por peso**. La entropía directa sale en 10,3, pero es optimista porque no cuenta la tabla. No está en el códec. Casi todo lo que queda son decimales de la escala; reducirlos ya sería con pérdida.

### Rejilla de EXL3 (`e_trellis.py`)

No hay archivos EXL3 en el disco y no se descargaron. Se usó el emulador del proyecto, con el mismo libro de códigos, sobre 480 teselas gaussianas por caso.

| | 4 bits | 3 bits |
|---|---:|---:|
| Error relativo | 0,00459 | 0,01738 |
| Límite inferior (teorema 1) | 3,884 | 2,923 |
| Predictor por magnitud, juzgado en la otra mitad | 3,9958 ± 0,0004 | 2,9977 ± 0,0004 |

- Máximo teórico que se puede quitar en este caso: 0,116 y 0,077 bits. El predictor logra 0,004 y 0,002.
- **En los archivos reales la cota es más floja (DEDUCIDO, si los pesos rotados son gaussianos).** Con los errores ya medidos en el proyecto (0,0060-0,0071 a 4 bits; 0,0216-0,0272 a 3), permite hasta 0,43 y 0,40 bits. Ese hueco viene sobre todo de que EXL3 optimiza otro error, el ponderado. No indica que se pueda cobrar.
- **Por qué no se suman (DEDUCIDO).** Un cuantizador escalar uniforme con entropía ideal queda, a tasa alta, a 0,254 bits del límite (CONOCIDO, Gish y Pierce, 1968). La rejilla emulada queda a 0,116 sin codificar nada. A igual error cuadrático, el escalar comprimido sigue unos 0,14 bits por detrás.

## 3. Códec (`codec.cpp`, `c_codec.py`)

- **Índices:** rANS con 8 estados entrelazados, tablas de 12 bits y bloques independientes de 128×128 pesos. Hay dos variantes: una tabla por matriz, o 16 tablas elegidas por la varianza del grupo (4 bits por grupo).
- **Vocabulario:** 9 bits altos con rANS, 4 en crudo y los 3 bajos solo en subnormales.

| | Bytes | Bits | Descodificar, 1 hilo | Vuelta exacta |
|---|---:|---:|---:|---|
| Índices, 1 tabla | 152.239.856 | 3,404 | 16,8 ns | sí, 357.826.560 pesos |
| Índices, 16 tablas | 151.933.958 | 3,397 | 19,6 ns | sí |
| Vocabulario | 179.455.414 | 10,546 | 33,8 ns | sí, 136.134.656 valores |

**Conviene la de una tabla:** la otra ahorra solo un 0,2 % más y lee un 17 % más lenta. La cifra de 337,2 MB suma la de 16 tablas; con una son 337,5 (−26,5 %). Incluye escalas, normas, sesgos y cabecera sin comprimir. No se escribió un archivo completo: se midió cada matriz en memoria.

**Lectura suelta.** Para leer un peso hay que descodificar hasta un bloque: unos 7 kB y 0,27 ms.

**Cuándo compensa (DEDUCIDO de la proposición 3 y estos tiempos).**
- Descarga o disco, una sola vez: 10,6 s de un hilo para ahorrar 122 MB. Umbral: 11,5 MB/s, unos 92 Mbit/s. Solo los índices: 4,5 MB/s.
- En cada lectura: un hilo entrega 60 millones de pesos por segundo. Diez fichas por segundo piden 3.600 millones, es decir, 60 hilos.
- Energía: si un hilo gasta 1 W (supuesto), descodificar cuesta unos 17 nJ por peso. Mover 0,6 bits cuesta pocos pJ si la memoria gasta del orden de 5 pJ/bit (visto solo en el buscador, para DDR5). Pierde por un factor de miles. Haría falta un descodificador en el chip.

Los tiempos se tomaron con batería baja y otros procesos en marcha: son pesimistas y no comparables con códecs optimizados.

## 4. Qué era ya conocido

**Nada de esto es un método nuevo.**
- [Tan y otros, 2606.15789](https://arxiv.org/pdf/2606.15789) (leído en parte): ANS por teselas en GPU. Dan a AWQ y SQ8 un sobrante de 1,1-1,3 veces. En AWQ medimos 4/3,53 = 1,13, compatible. Descodifican dentro del producto de matrices, a velocidad parecida o algo mejor que sin comprimir.
- [EntroLLM, 2505.02380](https://arxiv.org/html/2505.02380v4) (leído mediante resumen automático): 1,39 bits por peso, pero con una sola escala por matriz. Es otra cuantización y no se puede trasladar a GPTQ con grupos.
- [DFloat11, 2504.11651](https://arxiv.org/abs/2504.11651) (resumen leído): BF16 baja un 30 %, a unos 11 bits. Nuestro vocabulario queda en 10,5.
- [Huff-LLM, 2502.00922](https://arxiv.org/abs/2502.00922) (resumen leído): descodificador en hardware. Su ahorro de energía de hasta el 26 % se vio solo en el buscador.
- En el proyecto ya había 3,38 bits en GPT-2 y 3,49 en Pythia-70M. Allí también el contexto aportaba poco.

## 5. Qué hacer

1. Quitar copias repetidas, ceros constantes y `g_idx`: gratis y sin coste de lectura.
2. Guardar el vocabulario en 13 bits fijos: 51 MB menos en GPTQ (11 %), con acceso directo y una lista pequeña de excepciones. No se ha construido.
3. Usar rANS solo para descarga y almacenamiento.
4. No dedicar más esfuerzo a dependencias entre pesos ni a comprimir la rejilla de EXL3.

## 6. Abierto y límites

- Entropía de archivos EXL3 y GGUF reales. Los formatos Q de llama.cpp no se midieron.
- Modelos de 7B o mayores.
- AWQ completo: la ejecución se paró por tiempo en la matriz 113 (capas 0 a 15 y una más).
- Que no existan dependencias útiles de otro tipo es una CONJETURA.
- Un descodificador vectorial o de GPU y su energía medida con un vatímetro.
- **Regla de cálculo incumplida:** el recuento de GPTQ tardó 136 s y el de AWQ varios minutos antes de pararlo. El límite era un minuto.
- Los contextos se miden sobre el mismo archivo que se comprime. No es trampa porque sus tablas se cuentan. En los índices, el coste de los parámetros es entropía ideal, no bytes escritos.
