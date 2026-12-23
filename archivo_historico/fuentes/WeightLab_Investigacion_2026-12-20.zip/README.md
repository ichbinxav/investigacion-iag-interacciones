# WeightLab — cuaderno privado, 20 diciembre 2026
Investigación exploratoria; no se ha demostrado una mejora significativa sobre todo el estado del arte ni patentabilidad. No publicar antes de evaluar derechos y novedad.

## Fuentes de datos
- https://huggingface.co/gpt2/resolve/main/model.safetensors — SHA256 248dfc3911869ec493c76e65bf2fcf7f615828b0254c12b473182f0f81d3a707
- https://huggingface.co/EleutherAI/pythia-70m/resolve/main/model.safetensors — SHA256 ebfa4e2f18696ebd83716a0d39fe2c025f2ff8483f72a83ca59c475692fc9d15
Los pesos no se redistribuyen aquí. GPT-2 F32, Pythia F16 nativos, sin conversión. Los archivos JSON incluyen ciertos buffers en la ejecución inicial; excluir .attn.bias, .attn.masked_bias y rotary_emb para el agregado de parámetros. Los experimentos INT4 se limitan a matrices 2D con ancho múltiplo de 128; excluyen sesgos y parámetros 1D.
## Reproducción
Entorno: Python 3.12, numpy 2.3.5, scipy 1.17.0, zstandard 0.25.0, ZipNN 0.5.4 compilado (la interfaz nativa zipnn_core se usa sin PyTorch; usar gcc como clang si fuera necesario).
```bash
mkdir -p /tmp/weightlab
curl -L https://huggingface.co/gpt2/resolve/main/model.safetensors -o /tmp/weightlab/gpt2.safetensors
curl -L https://huggingface.co/EleutherAI/pythia-70m/resolve/main/model.safetensors -o /tmp/weightlab/pythia.safetensors
g++ -O3 -shared -fPIC rans.cpp -o rans.so
python experiment.py /tmp/weightlab/gpt2.safetensors gpt2.json 'h.'
python experiment.py /tmp/weightlab/gpt2.safetensors gpt2_extra.json 'wpe.' 'wte.' 'ln_f.'
python experiment.py /tmp/weightlab/pythia.safetensors pythia.json 'layers.'
python experiment.py /tmp/weightlab/pythia.safetensors pythia_extra.json 'embed_' 'final_layer_norm'
python control.py
python whole_baseline.py
python residual.py
python quant.py
python quant_full.py
python rate_distortion.py
python ecsq.py
```
Cada bloque es de hasta 100k valores, particionado por filas. Se cuentan tablas rANS comprimidas, etiquetas, flags y longitudes de streams; nombres, dimensiones y cabecera global no se serializan en un contenedor completo; son comunes a las comparaciones. Se verifica reconstrucción exacta bloque a bloque; los números son tamaños de payload medidos, no archivos de modelos autónomos. ZipNN: núcleo oficial, configuración FP32/FP16 del wrapper, una hebra, chunks de 256 KiB, cabecera de 32 bytes; verificado exacto. No se han ejecutado kernels GPU ni mediciones de latencia/energía; no hay evaluación de perplexity.
## Resultados principales
- GPT2, 124439808 parámetros F32: bytes originales 497759232; ZipNN core 414737853; rANS 413986052; contextual 413627222.
- Pythia, 70426630 parámetros F16: 140853260; ZipNN core 114838628; rANS 116426370; contextual 115710767. Nuestro método es peor que ZipNN en Pythia completo.
- Control permutado: 24 bloques de matrices reales, 3 permutaciones de cada uno; ganancia original total 17861 bytes, control 0. Exploratorio, no test formal.
- INT4 GPT2 124318464 parámetros: empaquetado con escalas 63738713, Zstd 53000200, rANS 52722233, contextual 52457152 bytes.
- INT4 Pythia 70385664 parámetros: empaquetado 36045684, Zstd 31071355, rANS 30901832, contextual 30736775.
- INT4 es una cuantización simétrica por grupo de 128, con escala FP16. Nuestra capa solo comprime sin pérdidas esa representación, no recupera los pesos originales ni prueba calidad del modelo cuantizado.
- Residual fila/columna módulo 256: mejora adicional marginal; resultados de subconjuntos, no validación confirmatoria.
- Codebooks entrenados con filas pares, evaluados en impares: 24 matrices, submuestras. A igual 4 bits nominales, el código condicional reduce SSE relativa a NF4 ~11.8% GPT2 y ~6.7% Pythia; vs un codebook ajustado global ~4.45% y ~0.62%. Menor SSE no implica menor perplexity. La selección de la curva de precisión variable es exploratoria. Los costes de codebooks son estimaciones explícitas; no se empaqueta bitstream de esta variante.
- ECSQ: curva coste-distorsión, códigos rANS de prueba reconstruidos exactamente; tablas y escalas contadas, no archivo autónomo. La variante condicional no muestra dominancia robusta frente a NF4 + rANS y ajuste global.
## Matemática
E = exponente, C = contexto fila/columna o clase de escala. H(E) - H(E|C) = I(E;C) >= 0. Para N símbolos el ahorro ideal es N I(E;C) bits menos el coste de transmitir contexto y tablas; si C es función de la escala ya necesaria para decodificar INT4, no se necesitan etiquetas adicionales. Esto es teoría clásica de información, no un teorema nuevo. Seleccionar el menor payload entre modo base y contextual más un selector da cota determinista, no una garantía de mejora respecto al mejor algoritmo externo. Transformar exponentes por E'=(E-r_i-c_j) mod 256 es invertible con los desplazamientos; no garantiza menor entropía.
## Antecedentes
- ZipNN (2024/25): https://arxiv.org/abs/2411.05239
- DFloat11 (2025): https://arxiv.org/abs/2504.11651
- NeuralZip (2026): https://arxiv.org/abs/2610.09916
- AAAC (2026): https://arxiv.org/abs/2605.08692
- AQLM: https://proceedings.mlr.press/v235/egiazarian24a.html
- US20240364362A1: https://patents.google.com/patent/US20240364362A1/en
- US11728826B2: https://patents.google.com/patent/US11728826B2/en
- EPO: https://www.epo.org/en/news-events/in-focus/digital-innovations/patentability-digital-inventions
El mecanismo específico de derivar contexto de escalas ya almacenadas podría investigarse, pero los antecedentes de codificación contextual, codebooks adaptativos y cuantización son cercanos. No se realizó búsqueda exhaustiva en Espacenet ni reivindicación profesional. No recomendar solicitud en este estado.
## Próxima prueba
Compare en pesos GPTQ/AWQ/NF4 reales, al menos 3 arquitecturas modernas; evaluar perplexity con los mismos tokens, además de tareas, latencia, memoria residente y throughput. Target de investigación: mejora >=10% de bytes vs la mejor alternativa a calidad y velocidad comparables, sin transferir coste a metadatos o decodificación.
