# WeightLab 28 · Plan de ataque prioritario

## Objetivo

Maximizar la probabilidad de alcanzar un Qwen 7B físicamente cercano a 3 bits con menos del 2 % de degradación frente a un control fuerte, sin confundir tamaño, memoria activa ni velocidad.

## Principio

No probar combinaciones indiscriminadas. Congelar un banco, medir cada ingrediente a igual número de bytes y combinar únicamente mejoras reproducibles.

## P0 · Antes de optimizar

1. Repetir BF16, GPTQ, AWQ y WeightLab 27 en textos nuevos.
2. Añadir IQ3/QTIP o el mejor control de tamaño comparable.
3. Contar pesos, escalas, índices, tablas, correcciones y ambos vocabularios.
4. Separar calibración, desarrollo y prueba por documento.
5. Ampliar desde 144 predicciones hasta miles y añadir razonamiento, código, comprensión e instruction-following.
6. Congelar hashes, semillas, tokenizer y protocolo.

## P1 · Resultado estrecho vendible

### Proyección de salida

- Replicar el recorte de 12,98 % de GPTQ en prueba virgen.
- Usar pérdida de logits/KL, no solo MSE.
- Cuantización vectorial por filas con grupos sensibles a activaciones.
- Separar dirección y radio, asignando dinámicamente el presupuesto por matriz/fila.
- Proteger tokens frecuentes, raros sensibles y filas con mayor margen de decisión.
- Probar residuo disperso de alta precisión y residuo de bajo rango.
- Exportar checkpoint y medir GPU.

Puerta: <1 % de PPL, sin caída material en tareas, ahorro físico >10 % y overhead de runtime <3 %.

## P2 · Modelo completo a 3 bits

1. Partir siempre del BF16/FP16 original.
2. Crear controles QTIP/AQLM/IQ3 de tamaño comparable.
3. Usar rotación aprendida o seleccionada, no asumir que cualquier Hadamard es óptimo.
4. Aplicar VQ/trellis en matrices grandes; reservar escalar para excepciones.
5. Agrupar canales de diferentes niveles energéticos y ponderar por activaciones.
6. Repartir bits entre dirección, radio, escalas e índices.
7. Asignar precisión con una métrica de Hessiano factorizado y refinar con pérdida extremo a extremo.
8. Proteger embeddings, normas, primera/última capa y salida solo si la ablation lo justifica.
9. Añadir un residuo disperso para outliers y uno de bajo rango únicamente si mejoran a igual tamaño.
10. Recorrer 3,5 → 3,25 → 3,0 → 2,875 → 2,75 bits.

## P3 · Adaptación y destilación

- Currículum BF16 → 4 bit → 3 bit; dejar 2–2,5 para después.
- Congelar códigos y recalibrar escalas con KL/JSD frente al profesor.
- QAT corta que reasigne códigos o codewords.
- Mezclar texto general, instrucciones, matemáticas, código y razonamiento.
- Evaluar después de cada etapa; no asumir que QAT siempre mejora.
- Conservar una versión PTQ pura para comparar coste y generalización.

## P4 · Interacciones matemáticas

- Medir interacciones en espacio de activaciones/logits, no solo entre errores de pesos.
- Buscar parejas/grupos con término cruzado negativo estable en documentos distintos.
- Co-cuantizar únicamente grupos donde la cancelación sobreviva fuera de calibración.
- Estimar ganancia marginal de pérdida por byte para cada posible cambio.
- Usar búsqueda local extremo a extremo después del reparto analítico.
- Evitar diccionarios residuales compartidos si sus índices consumen el ahorro.

## P5 · Runtime

- Elegir primero hardware objetivo: NVIDIA y un segundo backend CPU/llama.cpp.
- Diseñar formato alrededor del kernel, no al revés.
- Fusionar lectura, decodificación y GEMM; nunca reconstruir el modelo completo.
- Mantener tablas pequeñas en caché/L2/shared memory.
- Medir prefill y decode por separado.
- Reportar VRAM pico, tokens/s, latencia, energía y coste por millón de tokens.
- Probar si 3 bits es realmente más rápido que 4 bits; si no, vender almacenamiento, no velocidad.

## P6 · Interacciones AI

Desarrollar en paralelo pero medir separadamente:

- selector de contexto con fallback;
- memoria de agente;
- caché semántica;
- estimación de incertidumbre;
- ampliación progresiva de contexto;
- router de paquetes de precisión solo después del modelo estático.

La unificación final puede compartir una misma señal de riesgo para decidir simultáneamente cuánto contexto y cuánta precisión usar.

## Equipo y recursos que más ayudarían

1. Investigador experto en cuantización/vector quantization.
2. Ingeniero CUDA/Triton.
3. Evaluación independiente externa.
4. Asesor de patentes de software/ML.
5. Acceso estable a una o varias GPU con almacenamiento suficiente.
6. Repositorio Git único, tracker de experimentos y manifiestos automáticos.
7. Créditos cloud o colaboración universitaria.

## Diez experimentos, en orden

1. Réplica ciega de la salida GPTQ.
2. Salida con pérdida KL y split dirección/radio.
3. Salida con agrupación sensible a activaciones.
4. Salida con recalibración/distil-QAT corta.
5. QTIP/IQ3 externo como baseline físico.
6. Modelo 3,5 bits con VQ/trellis desde BF16.
7. Rotaciones aprendidas a 3,25 bits.
8. Asignación cross-layer a 3 bits.
9. Residuo disperso + bajo rango, por separado.
10. Kernel GPU y medición económica del mejor checkpoint.

## Qué no hacer

- No seguir bajando a 2,5 antes de dominar 3 bits.
- No seleccionar y evaluar en las mismas 144 predicciones.
- No comparar únicamente contra un nombre “4-bit”; comparar bytes físicos.
- No recomprimir pesos ya deteriorados como ruta principal.
- No afirmar ahorro energético a partir del tamaño de archivo.
- No añadir un router adaptativo antes de que el producto estático funcione.
- No perseguir sub-1-bit ni arquitecturas nuevas mientras falte el 3-bit.
- No patentar la idea amplia de “interacciones”; proteger mecanismos concretos.

## Criterio de éxito de WeightLab 28

Un archivo completo releíble, con todos sus metadatos, evaluado en datos vírgenes y situado en la frontera de Pareto frente a los mejores métodos del mismo tamaño. El objetivo principal es 3,0–3,25 bits físicos, <2 % de PPL frente al control acordado, tareas conservadas y un kernel que materialice parte del ahorro.
