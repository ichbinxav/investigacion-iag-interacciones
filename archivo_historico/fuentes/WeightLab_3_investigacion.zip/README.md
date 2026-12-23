# WeightLab 3 · Prueba de compresión integral de Pythia

20 de diciembre de 2026. Investigación exploratoria privada. Los tres archivos de pesos cumplen el límite de 2,5 bits por parámetro. Ninguno cumple simultáneamente el límite de 2 % de aumento de perplejidad. Véanse RESULTADOS.md, los JSON con pérdidas por ventana y AVISO.txt.

## Ejecución

Linux x86-64, Python 3.12 y g++ con OpenMP y _Float16. Entorno reproducible en requirements.txt. La aritmética de coma flotante puede variar por CPU y BLAS. Ejecutar dentro de una copia de trabajo.

Para repetir la inferencia con los pesos entregados, descomprimir ambos ZIP en la misma carpeta. El fichero test.npy ya contiene los identificadores de prueba. Los lectores en C++ están pensados únicamente para los archivos de confianza de este experimento.
```bash
python -m pip install -r requirements.txt
bash setup.sh
source env.sh
sha256sum -c files.sha256
python verify.py
python model.py 70 opt:test
python model.py 160 tail:test
python model.py 410 tail:test
python compare.py
```
Para repetir solo el análisis, basta con NumPy y los JSON. Ejecutar python compare.py. Para reconstruir todas las variantes desde las fuentes, ejecutar bash reproduce.sh. Esto descarga los pesos originales y WikiText-2 y vuelve a generar archivos locales. Se recomienda disponer de 6 GB libres. Los scripts fetch.sh y checksums.txt identifican exactamente los datos utilizados. La repetición completa desde cero depende de que sigan disponibles esas revisiones. El script reproducirá las fases del experimento en serie. Los binarios entregados se comprobaron por separado con verify.py.

## Medición y límites

- Arquitectura GPT-NeoX de EleutherAI. Pythia-70M, 160M y 410M. El recuento incluye todas las tablas de entrada y salida, matrices, sesgos y parámetros de normalización. Se regeneran máscaras y frecuencias rotatorias deterministas. La cifra original FP16 es dos bytes por parámetro, sin cabecera Safetensors ni buffers. Para los comprimidos se usa el tamaño físico completo, 8 × bytes / número de parámetros. Se cuentan permutación, índices, escalas, vectores, codebooks variables y datos de corrección. El decodificador y diccionarios fijos del algoritmo, configuración y tokenizador comunes quedan fuera. g4float es un control en memoria con tamaño estimado sustituyendo los payloads de ambas tablas. No es un archivo íntegramente de 4 bits.
- Evaluación causal, sin reentrenar. La inferencia carga una matriz interna a la vez y las tablas en bloques de 1.024 filas. Cálculo en FP32. WikiText-2 raw v1, se unen las filas con dos saltos de línea y se tokeniza con el tokenizador de Pythia-70M. Se eligen 64 inicios equiespaciados y se usan 24 ventanas de test de 129 tokens cada una. Se reinicia el contexto en cada ventana y se predicen 128 objetivos. Se usan las ventanas 24 a 47 para la comprobación adicional de bias.py. La calibración de GPTQ toma las primeras 12 ventanas de validación para 70M y 160M y las primeras 6 para 410M, con 1.536 y 768 posiciones, respectivamente. dev usa las ventanas 20 a 27 de validación. Las frecuencias léxicas vienen de 524.003 tokens de las primeras 8.000 filas de entrenamiento, divididas en lotes de 100 filas. No se usaron las etiquetas del test para ajustar los pesos. Durante la exploración se observaron resultados de test antes de modificar el método. La selección de la mejor variante es descriptiva y precisa una réplica nueva.
- PPL = exp(media de la pérdida en nats). Se exige Δ de pérdida < ln(1,02) ≈ 0,019803 y tamaño ≤ 2,5 bits. Acertar la primera opción y mejorar perplejidad miden propiedades distintas. El número de ventanas es pequeño. No se pueden inferir razonamiento, seguridad funcional, tareas de negocio, velocidad en GPU ni memoria máxima. Medidas de tiempo concurrentes, sin valor de benchmark. Implementación propia de inferencia, sin comprobación independiente contra Transformers.
- La referencia de cada tamaño se escoge entre dos implementaciones locales. g4 usa GPTQ de orden natural en las capas internas, escala FP16 por grupo de 128, redondeo afín y búsqueda de recorte, amortiguación del 1 % y compensación por Cholesky. En 410M, las proyecciones de 4.096 columnas se dividen en dos partes de 2.048 por memoria, omitiendo covarianzas entre partes. En g4 el vocabulario usa NF4. nf usa NF4 en todas las matrices con grupos de 128. Ambos protegen la misma dirección de salida y usan rANS. Los sesgos y las normalizaciones siguen en FP16. Las cifras no son las de un paquete oficial de GPTQ o bitsandbytes. No se ejecutaron AWQ, AQLM ni todos los demás competidores. Los resultados de la literatura con otras ventanas o arquitecturas no son comparaciones directas.
- Las variantes opt, tail y relaxed guardan el orden del vocabulario, invierten la permutación para entradas y etiquetas, y codifican los índices con rANS. Cuando se cambia de orden se conserva el significado de cada token. Los archivos .plan contienen nombre, primera fila reordenada, nivel, bytes y coste de distorsión estimada de cada bloque. La escala de los grupos de 128 se ajusta por mínimos cuadrados en alternativas de 3, 4 y 8 niveles. El nivel 16 es NF4. El nivel 2 usa signos y magnitud media por grupo.
- opt en 70M mantiene el núcleo g4. En 160M usa 3 bits GPTQ en las seis capas centrales, 4 en las restantes. En 410M usa 6 niveles enteros en 20 capas centrales y 4 bits en las cuatro exteriores. En tail, 160M conserva g4 en todo el núcleo. En 410M se pasa de 6 a 8 niveles en las capas centrales. Para compensar se admiten códigos dispersos en las tablas. En los niveles −8 y −32 se conserva un solo extremo con signo por cada 8 o 32 valores, con módulo de reconstrucción común por fila. El número de parámetros de partida permanece fijo. El control index aplica las mismas decisiones por bloque al orden de índices original sin reoptimizar. Cambian levemente los bytes porque cambia la distribución. relaxed cambia el presupuesto, mantiene el núcleo de la mejor referencia y no compite por el objetivo original.
- El método depende de la fracción de parámetros dedicada al vocabulario. Las dos tablas representan aproximadamente 73,1 %, 47,6 % y 25,4 % de Pythia-70M, 160M y 410M, respectivamente. Ni siquiera unos embeddings de coste nulo permitirían mantener las capas internas de 410M al coste medio observado de g4 y alcanzar 2,5 bits. Es una restricción de ese diseño concreto.

## Pruebas que explican el resultado

En la misma validación de 1.024 objetivos, intercambiar selectivamente las partes de opt y g4 da las siguientes perplejidades. Se conservan las tablas g4 al cambiar solo el núcleo, y el núcleo g4 al cambiar solo las tablas.

| Modelo | g4 | Solo núcleo opt | Solo vocabulario opt |
|---|---:|---:|---:|
| 160M | 84,37 | 124,37 | 103,58 |
| 410M | 62,94 | 249,80 | 65,29 |

Estas perturbaciones interactúan y sus efectos no son aditivos. Reordenar por frecuencia en lugar de conservar el orden de índices redujo la perplejidad de 153,89 a 138,53 en 70M y de 163,60 a 106,71 en 160M, con pequeños aumentos de tamaño. El control no prueba novedad.

## Matemática de la compresión y de la corrección

1. Si u es el autovector unitario principal de XᵀX, guardamos a=Wu y cuantizamos W−auᵀ como Q. Al reconstruir B=Q+(a−Qu)uᵀ se tiene Bu=Wu y (B−W)x=(Q−W)(I−uuᵀ)x. Se preserva exactamente esa dirección en aritmética real. En calibración, la energía sin centrar en u fue de 98,61 %, 97,81 % y 35,67 %, respectivamente. Una sola dirección tiene mucho menos peso en 410M. No se deduce una garantía de perplejidad.
2. En un bloque con un único valor ±s por grupo de k posiciones y un mismo s≥0 por fila, el error cuadrático es ||w||² + Gs² − 2s Σg |w(g,jg)| al escoger el signo del valor. Para s fijo el mejor jg es el del mayor módulo. Derivando en s se obtiene la media de esos G máximos. Así se minimiza el error bajo esta restricción antes de redondear s a FP16. El coste ideal por peso es (1+log₂k)/k más la escala por fila y las cabeceras.
3. Cada bloque j ofrece alternativas r de coste real Cjr y distorsión Djr, una suma de errores relativos por fila ponderados por frecuencia suavizada elevada a 0,78. Para un multiplicador λ≥0 se minimiza por separado Djr+λCjr. Para λ₂>λ₁, sumando las desigualdades de optimalidad de ambos minimizadores se obtiene (λ₂−λ₁)(C₂−C₁)≤0. Esto permite buscar λ por bisección, reservar 5.000 bytes para el índice y usar el resto en mejoras locales. El verificador comprueba el límite físico final. La solución discreta puede ser subóptima. El criterio mide error de pesos, no pérdida causal.
4. En bias.py aplicamos un ajuste multiplicativo iterativo a las masas de probabilidad de los 50 grupos de vocabulario, con 50 desplazamientos FP32 (200 bytes). Para las mismas activaciones cuantizadas x, p es la distribución del cabezal original y q la del comprimido, agrupadas. En cada paso se suma log(p̄g/q̄g) al logit del grupo g. El cambio medio de KL(p||q) es −KL(p̄||q̄)+media_t log(Σg qtg p̄g/q̄g), que no supera −KL(p̄||q̄) por Jensen y normalización. Es una aplicación de ajuste proporcional clásico, válida para las muestras de calibración. En 160M la divergencia agrupada bajó de 0,1504 a 0,0989. En 3.072 objetivos distintos la PPL de tail bajó de 113,02 a 111,38, mientras g4 dio 69,72 antes de la corrección. En 70M la PPL de opt pasó de 128,80 a 128,86. Las garantías locales no resuelven el problema global.

## Contenido

- RESULTADOS.md compara con la mejor referencia de las dos por tamaño. El script auxiliar summarize.py compara siempre con g4.
- EXTENSION.md documenta las tasas intermedias y el límite contable si se conserva el núcleo comprimido.
- PATENTES.md recoge las fuentes de la revisión preliminar.
- pareados.txt y paired.py permiten revisar el control por orden y la sensibilidad a las muestras.
- Cada JSON de evaluación incluye pérdidas por ventana. Las matrices npy contienen los tokens, las frecuencias y las direcciones. El orden de ejecución o la arquitectura de la CPU pueden cambiar tiempos y redondeos. Los ensayos se ejecutaron por etapas. No se repitió el flujo completo desde un entorno limpio.
