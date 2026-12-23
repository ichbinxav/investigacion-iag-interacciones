# Antecedentes del códec con compensación y cómo cerrar la distancia con EXL3

> **Corregido tras la revisión (23-12-2026).** Manda este recuadro si contradice al texto.
> - **El empate con EXL3 es el caso favorable de una proyección sin comprobar.** El rival imitado va un 13 % por delante de media, pero un 27 % si se pondera por el tamaño de las matrices. Con esa cuenta, nuestra mejor versión sigue un 10 % por detrás.
> - Falta un antecedente cercano: OJBKQ (arXiv 2602.08376) ya arrastra el error en varios candidatos, sin rejilla. La pieza propia queda más estrecha.
> - Los 256 estados se eligieron en desarrollo, después de ver los datos: no son una confirmación. La ventana de 16 bits de EXL3 sale de su código, no de exl3.md.

23-12-2026. No se ha ejecutado ningún modelo. Las medidas usan ruido gaussiano y tres matrices reales del 0,5B con Hessianas que ya estaban capturadas.

## Respuesta corta

1. **Casi todas las piezas están publicadas.** De los trabajos encontrados, el más cercano es QTIP (2024), y EXL3 es su versión distribuida. En octubre de 2026 salieron dos más: CurveTQ y XOR-Trellis.
2. **Queda una pieza sin antecedente encontrado para pesos de modelos:** que cada camino de la rejilla arrastre su propio error dentro del grupo de 128. La idea general es clásica en codificación de voz e imagen, así que es una aplicación nueva posible, no un principio nuevo.
3. **La distancia con EXL3 a igual tamaño viene en gran parte de las escalas.** Guardamos un número de 16 bits por cada 128 pesos (0,125 bits por peso); EXL3 gasta unos 0,025. Con una escala por fila y otra por bloque, el error a igual tamaño baja un 10 % de media en tres matrices, y un 12 % con dos vueltas de repaso.
4. **En los MLP eso no basta.** Son el 88 % de los pesos comprimidos, y en la única matriz MLP probada el rival imitado sigue por delante.

## La distancia de partida (recalculada)

| | 3 bits | 4 bits |
|---|---:|---:|
| Razón de KL, comps / EXL3, tal como están | 0,969 | 1,007 |
| Bits por peso que gastamos de más | 0,100 | 0,100 |
| **Razón a igual tamaño** (la KL cambia 3,91 veces por bit) | **1,11** | **1,15** |

Fuente: `exl3_05B/resultados/analisis.txt` y `PROTOCOLO.md`. No se ha leído `exl3_05B/revision`.

## Pieza a pieza

| Pieza | Antecedente | Qué queda propio |
|---|---|---|
| Rejilla de 4 estados | [TCQ, Marcellin y Fischer, 1990](https://experts.arizona.edu/en/publications/trellis-coded-quantization-of-memoryless-and-gauss-markov-sources/); en redes, [Haase y otros, 2020](https://rc.signalprocessingsociety.org/conferences/icip-2020/icip20vid197), con el estándar NNC | Nada |
| Rejilla de 64 estados con tabla | [QTIP](https://arxiv.org/html/2406.11235v4): ventana de hasta 16 bits. [EXL3](https://raw.githubusercontent.com/turboderp-org/exllamav3/master/doc/exl3.md) usa 16. [Proteus](https://proceedings.mlr.press/v306/yang26ah.html) (2026) cambia el código | Los valores de nuestra tabla y que entre 1 bit por paso. Es una variante, no una idea |
| Hadamard con signos | [QuIP#](https://arxiv.org/html/2402.04396), por los dos lados; EXL3 también, en bloques de 128 | Nada. Nosotros solo rotamos el lado de entrada |
| Compensar el error entre columnas o grupos con la matriz de calibración | [GPTQ](https://arxiv.org/abs/2210.17323) (2022); [QuIP](https://arxiv.org/html/2307.13304) (LDLQ, 2023); por bloques, QuIP#. [GPTQ equivale al plano más cercano de Babai](https://arxiv.org/html/2507.18553v4) | Nada |
| Pesar cada posición dentro de la búsqueda (pivotes D) | [CurveTQ](https://alphaxiv.org/abs/2610.09212v1) y [XOR-Trellis](https://arxiv.org/html/2610.00432), otoño de 2026 | Nada. Es de hace dos meses: hay que citarlo |
| **Error arrastrado por cada camino dentro del grupo** | Clásico: [predicción dentro de cada camino superviviente](https://www.nokia.com/bell-labs/publications-and-media/publications/trellis-based-scalar-vector-quantization-of-sources-with-memory) y [una patente de Samsung](https://patents.justia.com/patent/8706481). En pesos, CurveTQ lo omite expresamente y usa solo la diagonal; QTIP compensa entre bloques de 16 | **Candidato propio:** aplicarlo a pesos con la Hessiana completa del grupo |
| Escala por columna | QuIP ya publica la raíz cuarta de H/W² | Nada. Con compensación, aquí empeora |
| Escala FP16 por grupo de 128 | Común en formatos por grupos. EXL3 guarda una por fila y otra por columna | Nada, y es nuestra pieza más cara |
| Vectores (AQLM) | [AQLM](https://arxiv.org/html/2401.06118v4): códigos sumados, búsqueda en haz, Hessiana completa y ajuste fino por bloque | No lo usamos |
| Reparto de bits | [AMQ](https://arxiv.org/html/2509.12019v1), [ScaleBITS](https://arxiv.org/html/2602.17698v1) (vuelve a medir en cada paso), [Q-Palette](https://arxiv.org/html/2509.20214) (reparto con rejillas de bits fraccionarios) y [llama.cpp](https://raw.githubusercontent.com/ggml-org/llama.cpp/master/tools/quantize/README.md) | Nada |

**Alcance de la búsqueda.** Es una búsqueda web de un día. De CurveTQ solo se ha leído el resumen y una página que lo resume, no el artículo. Las páginas de Marcellin y Fischer y de Nokia bloquearon la lectura: se citan por el extracto del buscador, igual que las de Haase, Proteus y Samsung. «Sin antecedente encontrado» no es «nuevo».

**Un aviso sobre el rival.** El EXL3 comparado es la versión 0.0.38. El programa actual ya repasa las escalas al final por defecto y admite, como opción, compensar también por el lado de salida. Un EXL3 recién hecho puede ser mejor que el que medimos.

## Medidas

Criterio en `CRITERIO_original.md`, escrito antes de medir. Una mejora «tiene posibilidades» si el error a igual tamaño queda en 0,90 o menos a 3 bits **y** en 0,87 o menos a 4. Los números son razones frente a comps: por debajo de 1 es mejor. Matrices: q_proj 12, up_proj 6 y o_proj 0, con 256 filas cada una.

| Versión | 3 bits | 4 bits | up_proj sola, 3 / 4 bits | ¿Cumple? |
|---|---:|---:|---:|---|
| comps actual | 1 | 1 | 1 / 1 | |
| Escala por fila y bloque | 0,896 | 0,894 | 0,878 / 0,885 | Solo a 3 bits |
| Lo mismo y dos vueltas de repaso | 0,875 | 0,878 | 0,875 / 0,886 | Solo a 3 bits, por 0,008 |
| **Lo mismo con 256 estados** | **0,850** | **0,858** | 0,865 / 0,867 | **Sí** |
| Lo mismo, con Hadamard también en la salida (exploratorio) | 0,831 | 0,837 | 0,843 / 0,851 | Sí |
| **Rival: imitación de EXL3** | **0,883** | **0,882** | **0,766 / 0,769** | |

- **La imitación reproduce la distancia real:** comps sale un 13 % por detrás a igual tamaño, dentro del 11-15 % medido con el modelo entero.
- **La media engaña.** Ganamos al rival en o_proj y empatamos o ganamos por poco en q_proj, pero perdemos en up_proj.
- **Por qué gana en up_proj.** Con ruido gaussiano, su código de ventana ancha y cierre circular tiene un 10-11 % menos de error que nuestros 64 estados, antes de contar bytes (0,01736 frente a 0,01939 a 3 bits; límite teórico, 0,01563).

**Ventana ancha en up_proj** (128 filas, exploratorio):

| Versión | 3 bits | 4 bits |
|---|---:|---:|
| 256 estados, escala por fila y bloque, repaso | 0,861 | 0,889 |
| Ventana ancha circular con error arrastrado | 0,820 | 0,856 |
| Lo mismo con la escala por columna de EXL3 | 0,792 | 0,828 |
| Rival imitado | 0,768 | 0,772 |

## Tres mejoras, por orden

### 1. Quitar la escala por grupo
- **Qué:** una escala FP16 por fila y otra por bloque de 128 columnas. Es lo que hace EXL3 en esencia; no es nuevo.
- **Bytes exactos en las 168 matrices:** las escalas pasan de 5.591.040 a 612.096 bytes. comps3 bajaría a 134.797.056 y comps4 a 179.525.376, algo menos que EXL3 (135.285.408 y 180.013.728).
- **Qué cabe esperar:** el error de cada matriz sube entre un 1,5 y un 4 % y el tamaño se iguala. Si la KL sigue al error, la razón frente a EXL3 pasaría de 1,11 y 1,15 a **entre 0,97 y 1,03**: un empate. Es una proyección, no una medida.
- **Riesgo encontrado:** en `o_proj` no siempre vale. Sin Hessiana, el error sube hasta un 59 % (capa 2) y pasa del 16 % en 5 de 24 capas. Dejar ahí la escala por grupo cuesta 257.712 bytes y sigue ocupando menos que EXL3. En las otras 144 matrices sube un 5 % como mucho.

### 2. Más estados y, en los MLP, ventana ancha con cierre circular
- **256 estados** no cambian los bytes ni el tipo de decodificador; solo tardan más en comprimir. Bajan otro 2-3 %.
- **La ventana ancha** baja otro 4-5 % en up_proj y otro 3 % más con la escala por columna, pero **empeora o_proj** (1,08 a 3 bits y 1,13 a 4). Hay que elegir por matriz, solo con datos de calibración.
- Aun así, en up_proj queda un 3 % por detrás del rival a 3 bits y un 7 % a 4.

### 3. Compensar también por el lado de salida
- **Qué:** usar cuánto afecta cada salida al resultado final del modelo, como [YAQA](https://arxiv.org/html/2505.22988) o, más sencillo, [GuidedQuant](https://arxiv.org/html/2505.07004v4).
- **Publicado, no medido aquí:** con el cuantizador de QTIP y sin ajuste fino, YAQA baja la KL un 40 % a 3 bits y un 41 % a 4 en Llama 3.2 1B. Es la única de las tres que, por tamaño, podría dar una ventaja y no solo un empate.
- **Coste:** necesita una pasada hacia atrás por el modelo y otra matriz por capa.
- **Límite:** EXL3 ya lo admite como opción. Si nosotros la usamos, el rival justo también.

## Lo que salió mal

- **Encadenar el estado** entre grupos: no aporta nada (1,001).
- **Cierre circular con 64 estados:** ayuda con ruido gaussiano, pero empeora q_proj y o_proj (media de 0,96 frente a 0,90 sin cierre).
- **Repasar los bloques sin tocar la escala:** solo un 2 %, casi todo en o_proj.
- **Escala por grupo de 4 o 2 bits:** peor que quitarla (0,91 frente a 0,875; 0,915 frente a 0,896).
- **Ordenar columnas por energía:** mejora o_proj (0,85) y empeora q_proj (1,05). En orden inverso es mucho peor.
- **Escala por columna de QuIP:** 0,95 frente a 0,875. Confirma que hay que dejarla fuera.
- **1.024 estados a 3 bits:** no mejora a 256, pero la tabla se entrenó con pocos datos y se sobreajustó. No cierra la cuestión.

## Límites

- **Medido:** error ponderado en tres matrices de 168, con 256 filas o menos. Una sola MLP y ningún `down_proj` con Hessiana; justo ahí hay columnas extremas conocidas en los bloques 2 y 3.
- **No medido:** perplejidad, KL, velocidad y memoria. En este proyecto el error por matriz ya engañó una vez (AQLM, sección 68).
- **El rival es una imitación,** escrita a partir de su código público y de la transcripción que ya había en el proyecto. El cierre circular sigue el algoritmo de QTIP, no el núcleo real de EXL3.
- **Exploratorio:** la rotación de salida, el orden de columnas, la escala por columna y las pruebas de 128 filas se añadieron después de ver resultados. Está anotado en `CRITERIO.md`.
- Las Hessianas son de WikiText y del modelo sin comprimir.

## Comprobaciones

- El motor nuevo da los mismos códigos que `motor64` en 4.000 grupos, y el mismo error que `comp64.py` en las tres matrices a 3 bits.
- Un decodificador aparte reconstruye los mismos pesos solo desde códigos, escala y estado inicial.
- El atajo vectorizado da los mismos códigos que la versión lenta.

**Incidencias.** Al abrir el artículo de XOR-Trellis, la herramienta de lectura web guardó sola un PDF de 2,9 MB en su caché, fuera de esta carpeta. No se ha usado; después se leyeron solo páginas. Detuve varias pruebas mías por lentas y las repetí tras acelerar el motor. La imitación de EXL3 falló con 128 filas por un índice de muestra; se corrigió y se repitió.

## Siguiente paso

Un brazo nuevo a 3 y 4 bits: 256 estados, escala por fila y bloque (por grupo en `o_proj`) y dos vueltas de repaso. Mismo protocolo que `exl3_05B`, con **textos nuevos**, porque los 193 artículos ya están abiertos. Si empata con EXL3, probar la ventana ancha en los MLP y después el lado de salida.

## Archivos

`motor.cpp`, `lib.py` (motor); `gauss.py`, `matrices.py`, `escalas.py` (pruebas); `valida.py`, `valida2.py`, `prueba_*.py` (comprobaciones); `matrices.jsonl`, `gauss_*.json`, `escalas.json` (datos brutos); `tabla.txt` (resumen); `SHA256SUMS`.
