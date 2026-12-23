# Originalidad, industria y protección · confidencial

## Mapa de anterioridades al 20 de diciembre de 2026

La matriz separa tasas nominales y mecanismos de los resultados medidos. No es una clasificación por calidad. La muestra de publicaciones y repositorios no es exhaustiva. Las etiquetas de precisión de terceros no incluyen necesariamente los mismos costes.

| Área | Documentos para cotejar | Implicación |
|---|---|---|
| Agrupación y cuantización | [WO2021003210A1](https://patents.google.com/patent/WO2021003210A1), [EP3994622A1](https://patents.google.com/patent/EP3994622A1) | Revisar familia y alcance antes de alegar novedad en diccionarios |
| Rango y residual | [US20220188633A1](https://patents.google.com/patent/US20220188633A1/en), [CN121390159A](https://patents.google.com/patent/CN121390159A/en) | No reivindicar globalmente una corrección de rango reducido |
| Tablas de cálculo | [US20240249121A1](https://patents.google.com/patent/US20240249121A1/en), [US11488016B2](https://patents.google.com/patent/US11488016B2/en) | Comparar operaciones, disposición y acceso a memoria |
| Lenguaje | [US20240104346A1](https://patents.google.com/patent/US20240104346A1/en) | Revisar cuantización de modelos preentrenados |
| Claves y consultas | [KIVI](https://arxiv.org/abs/2402.02750), [Transform Coding](https://arxiv.org/abs/2608.14191), [Spend Bits Where Queries Look](https://arxiv.org/abs/2608.04074), [Output-Aware Rotation](https://arxiv.org/abs/2608.02691), [WUSH-KV](https://arxiv.org/abs/2609.38121) | Ya hay compresión por canal, transformaciones dependientes de consultas y atención al error funcional |
| Ejecución | [T-MAC](https://arxiv.org/abs/2407.00088), [LUT-GEMM](https://arxiv.org/abs/2206.09557), [EntroPack](https://arxiv.org/abs/2609.34185) | Tablas, ejecución de baja precisión y E8 con entropía ya tienen antecedentes |

Busquedas.txt recoge consultas indexadas. Espacenet y PATENTSCOPE devolvieron principalmente ayuda, por lo que su cobertura es insuficiente. Los tres resultados de la gaceta de USPTO se refieren a aplicaciones específicas de cuantización o compresión, sin cotejo exhaustivo de reivindicaciones. Los documentos de Google Patents son candidatos de búsqueda. Falta examinar expedientes, prioridades, equivalentes nacionales, estado jurídico y citas, además de trabajos sobre programación paramétrica, cuantización de logits, optimización de razones y normalizadores logarítmicos. No hay dictamen de libertad de operación.

## Ficha técnica para revisión profesional

Problema concreto. Escribir códigos de claves después de la rotación posicional manteniendo un presupuesto fijo y reduciendo el desajuste de las probabilidades en un punto de transición entre prefijo y generación.

Flujo propuesto. Capturar la consulta del último token y sus probabilidades antes de descartar las claves densas. Fijar escalas, determinar los incrementos de código por canal y ordenar umbrales. Acumular variaciones del normalizador y del coste lineal, tomar el mejor prefijo y empaquetar códigos. Conservar el desplazamiento al combinar prefijo y tokens nuevos. Limitar la actualización a capas seleccionadas sobre datos de desarrollo independientes.

Posible objeto estrecho para investigar con un profesional. Un método implementado en un controlador de memoria de atención que ejecute esa selección durante la escritura, emplee almacenamiento por bloques y reutilice el resultado en consultas posteriores sin reconstruir el prefijo completo. La reutilización directa y el controlador aún requieren implementación. El algoritmo matemático aislado, la identidad variacional, E8, la mezcla de bits y la idea general de preservar atención no deben tratarse como propiedad exclusiva. La vía de hardware solo tendría fundamento experimental tras demostrar un efecto técnico reproducible.

Decisión. Mantener el código y los datos privados. Conservar registro fechado de contribuciones humanas concretas y autoría. Revisar con un agente francés o europeo antes de comunicar detalles a congresos, repositorios o inversores sin confidencialidad. La OEP explica [requisitos y divulgación](https://www.epo.org/en/new-to-patents/is-it-patentable) y [programas de ordenador](https://www.epo.org/en/legal/guidelines-epc/2026/g_ii_3_6.html). No se ha presentado ninguna solicitud.

## Ruta industrial

Primero evaluar la transformación en PyTorch con capturas de consultas posicionales reales y peso original. Después sustituir la ordenación completa por una selección paralela verificable y medirla con CUDA o Triton. Antes de portar a vLLM o TensorRT-LLM se necesitan bloques direccionables, escalas por página y una operación de atención que incluya todos los desplazamientos. llama.cpp requeriría lector GGUF y operador. ONNX requeriría una conversión o extensión del runtime. El formato actual es experimental.

Coste incremental por periodo = compresión amortizada + mantenimiento + cambio de coste de almacenamiento + cambio de horas de acelerador × tarifa + energía adicional si no está incluida. Los GB de archivo no predicen horas de acelerador. No hay datos que justifiquen proyectar beneficio económico. El tiempo de calibración, los buffers temporales y la latencia de escritura de la caché son riesgos comerciales principales.
