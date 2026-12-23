# Compensación de error guiada por activaciones en el códec (Qwen2.5-0.5B-Instruct)

**Resultado.** Con los mismos bytes exactos, añadir compensación baja la perplejidad un 60,2 % a 2 bits, un 12,8 % a 3 y un 3,0 % a 4. Los tres contrastes principales cumplen el criterio firmado. Quitar además la escala por columna la mejora otro 15,4 %, 4,0 % y 0,9 %, con algo menos de bytes.

## Tabla del examen
854 ventanas de 256 tokens de `dev`, desde la 152. Vocabulario, normas y sesgos sin comprimir en todos los brazos. "Total" = internos + 272.412.416 bytes. Solo se cuentan datos de tensores, sin cabeceras de archivo.

| Brazo | Bytes internos | Total | Perplejidad | Frente al original [IC 95 %] |
|---|---:|---:|---:|---:|
| Original (BF16) | 715.653.120 | 988.065.536 | 24,388 | |
| **2 bits** | | | | |
| Códec actual | 95.539.200 | 367.951.616 | 116,979 | +379,7 % [365,5; 396,1] |
| Códec, escala nueva, sin compensar | 95.539.200 | 367.951.616 | 83,630 | +242,9 % [238,1; 247,8] |
| **Códec + compensación** | 95.539.200 | 367.951.616 | 46,526 | +90,8 % [87,1; 94,9] |
| Códec + compensación, sin escala | 95.047.680 | 367.460.096 | 39,360 | +61,4 % [59,7; 63,2] |
| **3 bits** | | | | |
| Códec actual | 140.267.520 | 412.679.936 | 32,167 | +31,9 % [31,2; 32,6] |
| Códec, escala nueva, sin compensar | 140.267.520 | 412.679.936 | 30,283 | +24,2 % [23,6; 24,7] |
| **Códec + compensación** | 140.267.520 | 412.679.936 | 28,052 | +15,0 % [14,6; 15,5] |
| Códec + compensación, sin escala | 139.776.000 | 412.188.416 | 26,921 | +10,4 % [10,0; 10,8] |
| Cuadrícula sin compensar (RTN) | 139.776.000 | 412.188.416 | 849,914 | +3.385 % [3.286; 3.486] |
| GPTQ propio | 139.776.000 | 412.188.416 | 38,888 | +59,5 % [58,0; 60,9] |
| **4 bits** | | | | |
| Códec actual | 184.995.840 | 457.408.256 | 25,959 | +6,4 % [6,2; 6,7] |
| Códec, escala nueva, sin compensar | 184.995.840 | 457.408.256 | 25,559 | +4,8 % [4,6; 5,0] |
| **Códec + compensación** | 184.995.840 | 457.408.256 | 25,188 | +3,3 % [3,1; 3,5] |
| Códec + compensación, sin escala | 184.504.320 | 456.916.736 | 24,965 | +2,4 % [2,2; 2,5] |
| Cuadrícula sin compensar (RTN) | 184.504.320 | 456.916.736 | 34,257 | +40,5 % [39,7; 41,3] |
| GPTQ propio | 184.504.320 | 456.916.736 | 26,992 | +10,7 % [10,3; 11,0] |
| GPTQ oficial | 186.885.120 | 459.297.536 | 29,037 | +19,1 % [18,6; 19,5] |
| AWQ oficial | 185.902.080 | 458.314.496 | 28,972 | +18,8 % [18,4; 19,3] |

El archivo AWQ duplica además el vocabulario como `lm_head` (272.269.312 bytes); no se cuenta.

## Cuánto aporta cada pieza
| Cambio de perplejidad | 2 bits | 3 bits | 4 bits |
|---|---:|---:|---:|
| Compensación en el códec, mismos bytes (**principal**) | −60,2 % [−61,6; −58,9] | −12,8 % [−13,2; −12,4] | −3,0 % [−3,2; −2,7] |
| Ventanas que mejoran | 845/854 | 830/854 | 690/854 |
| Quitar la escala, ya con compensación | −15,4 % | −4,0 % | −0,9 % |
| Solo cambiar la regla de escala, sin compensar | −28,5 % | −5,9 % | −1,5 % |
| Compensación en la cuadrícula escalar | no medido | −95,4 % | −21,2 % |
| Códec en vez de cuadrícula, ambos compensados | no medido | −27,9 % | −6,7 % |

- **Parte del daño eliminada** (en ln de perplejidad, a posteriori): la compensación quita el 59 %, 49 % y 48 % a 2, 3 y 4 bits. Sin escala, el 69 %, 64 % y 62 %.
- **Los aportes no se suman.** La compensación rinde mucho más sobre la cuadrícula, que parte de peor sitio.
- **"Códec en vez de cuadrícula" es un paquete:** Hadamard, rejilla, niveles gaussianos y escala por columna. No aísla la rejilla.
- **Por qué estorba la escala.** Hadamard reparte el ruido por igual, y entonces la escala óptima es (H_ii / E w_i²)^¼, no H_ii^½.

## Método
La Hessiana de cada matriz se pasa al dominio de Hadamard y se factoriza como U·D·Uᵀ. El error de cada grupo de 128 se propaga a los siguientes por bloques. Dentro del grupo, cada uno de los 4 estados de la rejilla arrastra su propio error. El formato no cambia: 16b+2 bytes por 128 pesos, y lo lee el decodificador actual. Calibración: 128 ventanas de 512 tokens, matriz a matriz, con lo anterior ya cuantizado.

**Validación**
- Con H identidad, bytes iguales a los del códec actual en 6.271 de 6.272 grupos a 2 y 4 bits, y en todos a 3 (`q_proj`, capa 12). El grupo distinto se atribuye al redondeo FP16 de la escala inicial; no se comprobó.
- El modelo por etapas coincide con Hugging Face: diferencia de ~1,4·10⁻⁴ en pérdida en 4 ventanas.
- Error ponderado en activaciones no usadas para estimar H (3 bits):

| Matriz | Códec | + entre grupos | + dentro del grupo | sin escala |
|---|---:|---:|---:|---:|
| `o_proj`, capa 0 | 0,00527 | 0,00280 | 0,00150 | 0,00085 |
| `q_proj`, capa 12 | 0,01132 | 0,00740 | 0,00682 | 0,00415 |
| `up_proj`, capa 6 | 0,02106 | 0,01623 | 0,01544 | 0,01493 |
| `down_proj`, capa 12 | 0,02156 | no medido | 0,01227 | 0,01009 |

## A posteriori, fuera del protocolo
- 3 bits compensado sin escala frente a GPTQ propio de 4 bits: −0,27 % [−0,60; 0,07]. No se distinguen, con un 24 % menos de bytes internos.
- El mismo brazo de 3 bits frente al mejor de 4 bits propio: +7,8 % [7,5; 8,2].

## Qué NO queda respaldado
1. **"Superamos a GPTQ y AWQ" en general.** Nuestra calibración es WikiText, igual que el examen; la de los oficiales no consta en sus archivos. El control justo es el GPTQ propio, y es una implementación mía, no la de referencia.
2. **"3 bits con calidad de 4 bits fuerte".** Falta un 7,8 % frente a nuestro mejor 4 bits; el objetivo era menos del 2 %.
3. **Ganar a IQ3 o a llama.cpp.** No se ejecutó.
4. **El modelo completo comprimido.** El vocabulario va sin comprimir y ocupa el 66 % del total a 3 bits. El +6,4 % del códec a 4 bits no es comparable con el 17,5 % del archivo completo.
5. **Que se sume al reparto de bits o a la frecuencia del vocabulario.** No se probó.
6. **Otros modelos, idiomas, tareas o contextos largos.** Un modelo, inglés de Wikipedia, 256 tokens, una calibración.
7. **Memoria o velocidad de uso.** Se evaluó con pesos descomprimidos en float32.
8. **RTN a 3 bits como referencia.** Su 850 refleja un control muy débil, con escala por MSE sin ponderar; no debe citarse como ventaja.

## Incidencias
- `captura.py` murió por falta de disco. `down_proj` se repitió después en GPU con las Hessianas en RAM.
- Las primeras pruebas en GPU usaron hasta 2,7 GB, por encima del límite de 1,5 GB. Los brazos finales no pasaron de 1,46 GB.
- El protocolo se firmó dos veces. Con la primera firma solo terminó `orig` y se paró `comp3` recién empezado. El cambio fue de velocidad y `orig` coincide en ambas (diferencia menor de 10⁻⁴ por ventana).
- El examen se abrió una vez, con los 19 brazos terminados. Los secundarios estaban definidos antes, pero corrieron después de ver el ensayo de los principales. No hay corrección por multiplicidad.
- Los intervalos por bloques de 8 ventanas son casi iguales y no cambian ninguna conclusión. Están en `analisis.txt`.
- Estas 854 ventanas quedan gastadas para decisiones futuras sobre este método.

## Archivos
`PROTOCOLO.md`, `PROTOCOLO.sha256`, `analisis.json`, `analisis.txt`, `posterior.py`, `resultados/` (bytes, SHA-256 de cada carga y ensayo por ventana), `resultados/sellado/` (pérdidas del examen por ventana), `fase1*.jsonl`, `lib/`. No se guardaron pesos ni códigos.
