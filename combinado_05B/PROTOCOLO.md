# ¿Se suman las dos mejoras de reparto?

Escrito antes de medir, 22 de diciembre de 2026. Qwen2.5-0.5B-Instruct a 3 bits de archivo completo.

## Variantes, todas sin superar los bytes de la 1

| | Vocabulario | Capas internas |
|---|---|---|
| **0. Uniforme** | igual proporción de teselas a 3 y 2 bits en cada tipo de matriz, contando todas las capas | igual que el vocabulario |
| **1. Actual** | reparto b3-m15 | reparto b3-m15 |
| **2. Vocabulario** | por frecuencia, calibrada en inglés, español y chino | igual que 1 |
| **3. Capas** | igual que 1 | los cambios elegidos por el método sencillo en `intercambios_05B` |
| **4. Ambos** | como 2 | como 3 |
| 2-en (control) | por frecuencia calibrada solo en inglés | igual que 1 |

El vocabulario por frecuencia ocupa lo mismo que el de la variante 1, **incluidos 3 bits por fila que indican su precisión**. Reparto fijo, tomado de la prueba anterior: 6 bits a las 8.192 filas más usadas, 4 a las siguientes y 2 o 3 al resto hasta agotar los bytes. Los cambios de capas se eligieron con textos en inglés; no se reajustan.

**Referencias, de otro tamaño:** original BF16; GPTQ-Int4 y AWQ oficiales, que dejan el vocabulario **sin comprimir** y ocupan unos 459 MB, 2,6 veces más que nuestras variantes; y ese GPTQ con el vocabulario a 5 bits, un modelo completo de unos 4,4 bits.

IQ3 no entra: trabaja con bloques de 256 columnas y solo el 21,2 % de los pesos de este modelo los admite. El IQ3_M real de este modelo ocupa 5,45 bits por peso. Hay que compararlo en el 7B, con un GGUF escrito por el programa original.

Todos los tamaños son solo del modelo, sin tokenizador (11,5 MB). Así, nuestras variantes ocupan unos 174 MB, 2,81 bits por peso.

Son pesos descomprimidos en memoria; los bytes salen del formato, no de un archivo escrito. Todo se evalúa en float32.

## Textos

- **Calibración de frecuencias:** 150 artículos al azar de Wikipedia en cada idioma (inglés, español y chino), con el mismo peso por idioma.
- **Examen:** 60 artículos recién creados por idioma, 512 predicciones cada uno. No están en la calibración ni en la prueba de WeightLab 27.

- **Segunda fuente:** 30 noticias al azar de Wikinews por idioma. Es secundaria: sirve para ver si el resultado depende de Wikipedia. Pueden estar en los textos con los que se entrenó Qwen.

## Análisis

Diferencia de pérdida por documento, intervalo del 95 % remuestreando documentos (20.000 repeticiones, semilla 7), por idioma y en conjunto con el mismo peso por idioma.

- **Cada mejora aporta sobre la otra** si la 4 mejora a la 2 y a la 3 en el conjunto, con los dos intervalos excluyendo el cero. No basta para decir que se suman enteras.
- **Daño por idioma**, 4 frente a 1: «no daña» si el límite superior es menor que +1 %; «daña» si el inferior es mayor que 0; en otro caso, «no concluyente».
- **Distancia a la meta:** 4 frente al mejor de los dos controles oficiales de 4 bits. La meta es menos del 2 %.
- **Solapamiento:** 4 − 2 − 3 + 1 en pérdida. Si el intervalo queda por encima de cero, se solapan; por debajo, se refuerzan; si lo incluye, solapamiento no detectado. Se refiere a estos cambios de capas concretos, elegidos en inglés y con la tabla de la 1: un solapamiento no demuestra que el reparto por capas deje de servir con la tabla nueva.
- **Daño oculto:** pérdida según la frecuencia de la palabra que toca predecir, por idioma. Es descriptivo.

## Revisión previa

Tres revisores independientes buscaron fallos antes de congelar. Se corrigieron seis: el uniforme dejaba `k_proj` y `v_proj` a 2 bits y gastaba 2,79 MB menos; los tamaños mezclaban modelos con y sin tokenizador; «no daña» podía aprobar un daño no medible; «se suman» prometía demasiado; las bandas de frecuencia estaban mal rotuladas; y faltaba el límite sobre el solapamiento.

Para comprobar ese fallo, un revisor midió el uniforme y el actual en 32 ventanas en inglés de `intercambios_05B`: 38,82 frente a 31,47 de perplejidad con el uniforme corregido. La comparación con el uniforme es, por tanto, informativa, no una predicción a ciegas. Ninguna otra variante se ha medido.
