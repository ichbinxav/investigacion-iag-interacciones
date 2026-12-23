# ¿Cuánto se puede comprimir como mínimo, y cuánto margen queda?

23-12-2026 · Qwen2.5-0.5B, capas internas · etiquetas: DEMOSTRADO, MEDIDO, DEDUCIDO, CONJETURA, CONOCIDO

## Respuesta

1. **Para un modelo concreto no hay un mínimo demostrable solo con sus pesos.** Hay un mínimo para pesos «típicos», gaussianos e independientes. Los reales se parecen lo bastante para usarlo como referencia, no como certificado.
2. **En codificación pura queda poco frente a EXL3: 0,10 bits por peso a 3 bits y 0,13 a 4, un 3 % del tamaño.** Es el tope, con un código ideal. A igual tamaño serían entre un 13 y un 16 % menos de KL.
3. **Nuestro códec está más lejos: unos 0,25 bits a 3 bits (8 %).** La mitad es la escala de 16 bits por cada 128 pesos; la otra mitad, la rejilla.
4. **El margen grande está en qué errores se evitan, no en cómo se escriben los números.** En cuatro matrices reales, la distancia total a 3 bits es de 0,38 a 0,87 bits. En la única MLP medida, 0,27 de sus 0,49 bits aparecen porque el texto de calibración no es el de examen. Es una cota optimista de lo recuperable y se midió con poca calibración.
5. **Bajar de ese suelo exige cambiar los pesos (ajuste fino) o la medida de calidad.** Entonces este límite ya no se aplica.

| | 3 bits | 4 bits |
|---|---:|---:|
| EXL3, bits reales por peso interno | 3,025 | 4,025 |
| Distancia de su rejilla al límite (emulada, gaussiana) | 0,074 | 0,101 |
| Más sus vectores de escala | 0,025 | 0,025 |
| **Suelo gaussiano con la distorsión de EXL3** | **2,93** | **3,90** |
| **Margen máximo de tamaño** | **3,2 %** | **3,1 %** |
| KL mínima a igual tamaño, frente a EXL3 | ×0,87 | ×0,84 |

La tabla es DEDUCIDA a partir de errores MEDIDOS. Supone pesos fijos, gaussianos, un bit constante en todas las capas y KL proporcional al error. No incluye vocabulario ni reparto de bits entre capas.

## 1. Qué está demostrado

Notación: W es una matriz m×n, N = mn. H es simétrica definida positiva con autovalores λ₁…λₙ. Distorsión: d(W,Ŵ) = (1/N)·tr((W−Ŵ)H(W−Ŵ)ᵀ). GM(H) = det(H)^{1/n}. Es la aproximación cuadrática de la pérdida que usa GPTQ.

### Proposición 1. Suelo aunque el decodificador conozca H (DEMOSTRADO; resultado CONOCIDO)

**Hipótesis.** Entradas de W independientes N(0,σ²), H fija y conocida por ambos lados, código prefijo de longitud media ≤ NR bits, E d ≤ D, con 0 < D ≤ σ²·media(λ).
**Tesis.** R ≥ (1/n) Σᵢ ½log₂ max(1, σ²λᵢ/θ), con θ dado por (1/n)Σ min(σ²λᵢ,θ)=D. Si D ≤ σ²·min λᵢ, queda R ≥ ½log₂(σ²GM(H)/D).

**Demostración.**
1. NR ≥ H(código) ≥ I(W;Ŵ), porque Ŵ es función del código (con aleatoriedad común independiente, se condiciona a ella).
2. Sea H=UΛUᵀ, Z=WU, Ẑ=ŴU. U es ortogonal: las entradas de Z son independientes N(0,σ²), I no cambia y d=(1/N)Σλᵢ(Z_{ki}−Ẑ_{ki})².
3. Por independencia, I(Z;Ẑ) ≥ Σ I(Z_{ki};Ẑ_{ki}).
4. Si e_{ki}=E(Z_{ki}−Ẑ_{ki})², entonces h(Z_{ki}|Ẑ_{ki}) ≤ ½log₂(2πe·e_{ki}), y cada término es ≥ ½log₂⁺(σ²/e_{ki}).
5. Queda minimizar una función convexa con Σλᵢe_{ki} ≤ ND. Por KKT, λᵢe_{ki}=min(σ²λᵢ,θ). ∎

### Proposición 2. Lo mismo, para una matriz concreta (DEMOSTRADO)

**Hipótesis.** W como antes; decodificador fijado antes de ver W, con a lo sumo 2^{NR} salidas; 0<ε<1.
**Tesis.** La probabilidad de que alguna salida cumpla d ≤ D es a lo sumo
e^{−Nε²/4} + 2^{−N[½log₂(σ²GM/D) − R − (ε/2)log₂e]}.

**Demostración.**
1. P(‖W‖² < Nσ²(1−ε)) ≤ e^{−Nε²/4} (cola de la ji cuadrado).
2. Fuera de ese suceso, la densidad de W es ≤ (2πσ²)^{−N/2}e^{−N(1−ε)/2}.
3. El conjunto {W: d(W,c) ≤ D} es un elipsoide de volumen (πND)^{N/2}/[Γ(N/2+1)·det(H)^{m/2}]. Como Γ(x+1) ≥ (x/e)^x, es ≤ (2πeD/GM)^{N/2}.
4. Se suman 2^{NR} elipsoides y se multiplica por la densidad. ∎

**Lectura (DEDUCIDO).** Con los 4,36 millones de pesos de `up_proj`, bajar 0,01 bits del suelo tiene probabilidad menor de 2⁻¹⁵⁰ (ε=0,01).

**Contraejemplo a «este modelo no baja de X bits» (DEMOSTRADO).** Un decodificador que lleve dentro ese modelo lo reproduce con 0 bits. Todo certificado de mínimo necesita fijar antes el decodificador y un supuesto sobre los pesos.

### Proposición 3. No conocer H casi no cuesta (DEMOSTRADO)

**Hipótesis.** W como antes; un conjunto finito de matrices H posibles; n fijo y m→∞; codificador sin límite de cálculo. El decodificador no sabe qué H se usó.
Para s²,β>0: vᵢ=(1/s²+2βλᵢ)⁻¹, aᵢ=2βλᵢvᵢ,
Dᵢ=λᵢ[(1−aᵢ)²σ²+vᵢ],  Rᵢ=½log₂(s²/vᵢ)+(log₂e/2)[vᵢ/s²−1+aᵢ²σ²/s²].
**Tesis.** Si para cada H hay un β (con s² común) tal que media(Rᵢ)<R y media(Dᵢ)≤D, existe un único decodificador de tasa R+o(1) que logra D+o(1) con todas ellas.

**Demostración.**
1. Se sortean M=2^{N(R+δ)} palabras con entradas N(0,s²) y se añade la palabra cero. La ley es invariante por rotación, así que se trabaja en la base de H.
2. Canal auxiliar: Ẑᵢ|Zᵢ ~ N(aᵢZᵢ,vᵢ). Su distorsión media es Dᵢ y su divergencia media respecto de N(0,s²) es Rᵢ (cálculo gaussiano directo).
3. Por la ley de grandes números en las m filas, bajo el canal se cumple con probabilidad →1 que d ≤ media(Dᵢ)+δ y que la log-verosimilitud es ≤ N(media(Rᵢ)+δ/2).
4. Cambiando de medida, una palabra al azar sirve con probabilidad p ≥ (1−o(1))·2^{−N(media Rᵢ+δ/2)}. Ninguna sirve con probabilidad ≤ e^{−Mp} → 0.
5. Si ninguna sirve se usa la cero. Su aportación tiende a 0 porque ‖W‖²/N es uniformemente integrable.
6. Se suma el exceso esperado de todas las H del conjunto: alguna colección de palabras vale para todas. ∎

**Corolario (DEMOSTRADO).** Con s²=σ² y β→∞, D→1/(2β) y R−½log₂(σ²GM/D)→0: a tasa alta la ignorancia de H es gratis. El fenómeno es CONOCIDO (Martinian, Wornell y Zamir). **MEDIDO:** con las H reales, esta cota cuesta 0,001–0,012 bits más que la de la proposición 1 a 3 bits, y 0,007–0,047 a 2. No hay algoritmo eficiente que la alcance.

### Proposición 4. Tope de buscar mejor sin tocar el formato (DEMOSTRADO)

**Hipótesis.** Red ΔZⁿ sin límites de rango, H=KKᵀ (Cholesky) y pesos uniformes módulo la red.
**Tesis.** GPTQ (plano más cercano) da error por fila Δ²/12·ΣK_jj². Cualquier otra búsqueda, incluso la exacta, da ≥ nΔ²·GM(H)·Gₙ, con Gₙ=Γ(n/2+1)^{2/n}/((n+2)π). La ganancia máxima es de ½log₂(media/GM de K_jj²) + ½log₂(1/(12Gₙ)); el segundo término no pasa de 0,255 bits.

**Demostración.**
1. Sea y_j=e_j+Σ_{i>j}K_ij e_i/K_jj. Entonces eHeᵀ=ΣK_jj²y_j², y e→y es triangular con determinante 1.
2. GPTQ deja y uniforme en el cubo de lado Δ, y E y_j²=Δ²/12.
3. Todo codificador deja una región de error de volumen ≥Δⁿ que cubre el espacio módulo la red. A igual volumen, la bola en la métrica H minimiza el segundo momento. ∎

**Comprobación (MEDIDO, `reticula.txt`).** En 8 casos con n=2 y 3, GPTQ coincide con la fórmula a menos del 1 %, y la búsqueda exacta queda siempre por encima de la cota.
La forma media/GM ya está publicada en WaterSIC (2026): **no es nuestra**.

## 2. Distancia al límite en datos gaussianos

Bits por encima de R(D)=½log₂(1/D). Sin contar escalas.

| Método | 2 bits | 3 bits | 4 bits | Origen |
|---|---:|---:|---:|---|
| Escalar óptimo (Lloyd-Max) | 0,46 | – | – | QTIP, tabla 1 |
| QuIP# (E8) | 0,26 | – | – | QTIP, tabla 1 |
| Códec antiguo, 4 estados | 0,24 | 0,29 | 0,31 | auditoría |
| Nuestro, 64 estados, escala por grupo | 0,107 | 0,125 | sin medir | `vectores_05B` |
| Nuestro, 64 estados, escala fija | 0,154 | 0,174 | 0,191 | MEDIDO aquí |
| QTIP publicado | 0,07 | – | – | QTIP, tabla 1 |
| **EXL3 emulado** | **0,062** | **0,074** | **0,101** | MEDIDO aquí |

A lo nuestro hay que sumarle 0,125 bits de escala por grupo; a EXL3, 0,025. EXL3 se midió con 40.960 valores y un emulador, no con el programa original.

**Paso a KL (MEDIDO en trabajos previos).** Un bit más divide la KL por 3,91 en nuestro examen y por 3,91, 3,74 y 3,70 en los pasos de 3 a 6 bits que publica el archivo EXL3. La teoría dice 4.

## 3. Distancia en matrices reales

Rejilla de 64 estados con compensación, sin escala por grupo. H de calibración y H de examen salen de textos distintos, 24.576 posiciones cada una. Bits por encima del suelo de la proposición 1, a 3 bits:

| Matriz | Distancia total | Con la H del examen | Diferencia | Media/GM que queda tras rotar (bloque de 8) |
|---|---:|---:|---:|---:|
| 12.v_proj | 0,38 | 0,29 | 0,09 | 0,08 |
| 23.up_proj (896 filas) | 0,49 | 0,21 | 0,27 | 0,04 |
| 0.q_proj | 0,64 | 0,52 | 0,12 | 0,14 |
| 23.o_proj | 0,87 | 0,53 | 0,34 | 0,52 |

- **La diferencia es optimista.** Usar la H del examen también aprovecha su ruido. Lo recuperable con más texto es menor. El examen contra EXL3 ya usó 512.000 posiciones, así que allí debería pesar menos.
- **Rotar ya captura buena parte del reparto por columnas.** El término media/GM baja de 0,53 a 0,06 en `q_proj` y de 0,14 a 0,03 en `up_proj` (columna a columna, amortiguación del 1 %). En `o_proj` no: de 0,70 a 0,49.
- **`q_proj` y `o_proj`, con cautela.** En la primera los pesos no son isótropos: cargan 11,8 veces más energía donde H es grande. En la segunda, el redondeo de la H guardada deja dos autovalores negativos. Subir los autovalores un 1 % baja las cuatro distancias a 0,30–0,67.
- Son cuatro matrices, con una sola MLP. No representan el modelo entero.

**¿Se apartan los pesos de la gaussiana?** (MEDIDO, 25 matrices, juzgado en filas no ajustadas)

| Posible ahorro | Bits por peso | ¿Aprovechable? |
|---|---:|---|
| Forma de la distribución | 0,000–0,016 | Casi nada |
| Escala por fila y columna | 0,01–0,12 en MLP; 0,12–0,61 en atención | Las escalas de EXL3 y las nuestras por grupo ya cubren buena parte |
| Correlación entre columnas (15 MLP) | de −0,05 a +0,04 | No: enviarla costaría unos 0,56 |
| Reordenar neuronas de la MLP | 0,004 | Despreciable (log₂ 4864! / pesos) |

La correlación se probó completa, con contracción y mitad de filas. No descarta formas de bajo rango o compartidas entre capas.

## 4. Rivales publicados

| Fuente | Dato | Qué implica (DEDUCIDO) |
|---|---|---|
| WaterSIC, Llama-3.2-1B (original 9,76) | 10,57 a 3,00 bits; QTIP 11,17 a 3,02. A 4: 9,92 y 10,12 | Unos 0,4 bits a 3 y 0,6 a 4 a su favor |
| WaterSIC, teoría | A 0,255 bits del suelo para toda H, a tasa alta | Rejilla peor que EXL3, mejor reparto |
| QTIP con ajuste fino, Llama 2 7B (original 5,12) | 2 bits: 6,82→5,86. 3 bits: 5,38→5,28. 4 bits: igual | El ajuste vale unos 0,55 bits a 2, 0,35 a 3 y nada visible a 4 |

La conversión a bits supone que el aumento de log-perplejidad se divide por 3,9 por bit; es orientativa. Las cifras de WaterSIC son del propio trabajo, usan códigos de longitud variable y miden la tasa por entropía. No comparan con EXL3 ni publican velocidad de lectura en lo que leí.

**Tensión sin resolver.** En nuestra única MLP, el reparto por columnas que queda tras rotar vale 0,04 bits, mucho menos que esa ventaja publicada. Puede deberse al modelo, a la calibración, a correcciones añadidas por WaterSIC o a la conversión. No lo sé.

## 5. Consecuencias

1. Más estados o códigos más finos no pueden dar una victoria amplia sobre EXL3: el tope es un 3 % de tamaño.
2. Quitar la escala por grupo (0,125 bits) es la mejora de formato más clara de nuestro códec; solo acerca a EXL3.
3. El rival que falta medir es **WaterSIC**, no otra rejilla.
4. Primer ensayo útil: error reservado frente a cantidad y variedad de texto de calibración, con el mismo códec. Dice qué parte de los 0,27 bits es real.
5. Frase defendible: «a pesos fijos, EXL3 está a 0,10–0,13 bits del límite gaussiano». No es defendible «hemos demostrado el mínimo de este modelo».

## 6. Abierto

- CONJETURA: juntar la rejilla de EXL3 con reparto por columnas y mejor calibración ganaría más que afinar la rejilla. Sin probar.
- Las capas MLP del resto del modelo y `down_proj`, que no tiene H guardada.
- El reparto de bits entre capas (lo estudia `compresion_bits`) y el vocabulario.
- Una cota sobre la KL real. Todo lo anterior usa la aproximación cuadrática, y a 2 bits es dudosa.
- El límite con ajuste fino: no conozco un suelo útil.

## 7. Reproducir y fuentes

`corre.sh` lanza cada guion: `gauss.py`, `espectro.py`, `descomp.py`, `descomp2.py`, `pesos.py`, `ruidoH.py`, `reticula.py`. Salidas en los `.jsonl` y `.txt` del mismo nombre; `descomp2.py` escribe también en `descomp.jsonl`.

Incidencias: `descomp.py` falló en `o_proj` con amortiguación 0,0003, porque la H guardada no era definida positiva; `descomp2.py` completa las otras matrices con 0,01. `reticula.py` se lanzó por error sin `turno.sh` (50 s de cálculo). `gauss.py` y la última tanda pasaron de los 9 minutos por la cola y la carga del equipo.

Leído mediante una herramienta que resume la página:
- [QTIP](https://arxiv.org/html/2406.11235): tablas 1, 3 y 5; el resumen avisa de que las cabeceras salen mal alineadas.
- [WaterSIC](https://arxiv.org/html/2603.04956v1): teoremas y tablas.
- [PRQ](https://arxiv.org/html/2612.11878), en parte: usa el límite gaussiano como referencia; no encontré comparación con EXL3.
- [Ficha del archivo EXL3](https://huggingface.co/blockblockblock/Qwen2.5-0.5B-Instruct-exl3-3.0bpw): KL por tasa.

Visto solo en el buscador: [Martinian, Wornell y Zamir](https://arxiv.org/abs/cs/0408062) y [High-Rate Quantized Matrix Multiplication](https://arxiv.org/html/2601.17187v1). El suelo de la proposición 1 es teoría clásica de Shannon.
