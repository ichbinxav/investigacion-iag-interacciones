# Campañas locales de Interacciones y WeightLab

Actualizado el 2026-12-22T04:06:18+01:00. Modelo de inferencia completo Qwen2.5-0.5B-Instruct, salvo donde se indica Pythia.

## Interacciones

Las 21 políticas comprimidas pierden al menos una coincidencia exacta del contexto completo. Ninguna cumple el objetivo conjunto en este banco con este modelo.

Referencia guardada para 3205/3205 preguntas. Comparación de todos los métodos en curso. Cada fila usa exclusivamente preguntas ya evaluadas con ambos contextos.

| Política | Pares | Aciertos completos | Aciertos del método | Perdidos | Ganados | Ahorro de entrada | Ahorro de entrada y salida |
|---|---:|---:|---:|---:|---:|---:|---:|
| full | 3205 | 116 | 116 | 0 | 0 | 0.000 % | 0.000 % |
| E | 3205 | 116 | 123 | 70 | 77 | 59.119 % | 57.950 % |
| B | 20 | 2 | 0 | 2 | 0 | 52.653 % | 51.467 % |
| L | 8 | 1 | 0 | 1 | 0 | 60.932 % | 59.572 % |
| A | 8 | 1 | 0 | 1 | 0 | 59.931 % | 58.758 % |
| C | 8 | 1 | 0 | 1 | 0 | 64.862 % | 63.510 % |
| D | 8 | 1 | 0 | 1 | 0 | 64.837 % | 63.486 % |
| prior | 8 | 1 | 0 | 1 | 0 | 57.372 % | 56.242 % |
| crossfit | 8 | 1 | 0 | 1 | 0 | 59.931 % | 58.758 % |
| bm25_docs | 8 | 1 | 0 | 1 | 0 | 78.593 % | 76.893 % |
| A_bm25 | 8 | 1 | 0 | 1 | 0 | 60.326 % | 58.709 % |
| A_tfidf | 8 | 1 | 0 | 1 | 0 | 60.264 % | 58.831 % |
| A_rrf | 8 | 1 | 0 | 1 | 0 | 60.326 % | 58.758 % |
| B_bm25 | 8 | 1 | 0 | 1 | 0 | 63.021 % | 61.262 % |
| B_tfidf | 8 | 1 | 0 | 1 | 0 | 62.860 % | 61.420 % |
| B_rrf | 8 | 1 | 0 | 1 | 0 | 62.823 % | 61.213 % |
| F | 8 | 1 | 0 | 1 | 0 | 66.246 % | 64.957 % |
| G | 8 | 1 | 0 | 1 | 0 | 61.303 % | 59.985 % |
| H | 8 | 1 | 0 | 1 | 0 | 60.845 % | 59.487 % |
| I | 8 | 1 | 1 | 1 | 1 | 69.262 % | 67.947 % |
| J | 8 | 1 | 0 | 1 | 0 | 61.154 % | 60.204 % |
| K | 8 | 1 | 0 | 1 | 0 | 61.204 % | 59.840 % |

En wiki:7766, B, E y L nombran la película correcta y añaden una explicación. El proyecto exige coincidencia exacta normalizada. Las cifras de tokens corresponden a prompts generativos con planes históricos precalculados.

## WeightLab

Estado registrado: stopped_after_pilot. 

| Etapa y variante | Bits medidos del payload | PPL sin temperatura | Tokens evaluados |
|---|---:|---:|---:|
| pilot / b2.5-m31 | 2.499943307404257 | 58.79981 | 256 |
| pilot / b3.5-m31 | 3.499798474906021 | 15.37784 | 256 |
| pilot / b4-m31 | 3.9999416233054403 | 12.02105 | 256 |
| pilot / bf16 | BF16 | 10.10544 | 256 |

pilot: el candidato con menor PPL observada a 2,5 bits presenta +389.140 % de cambio frente al mejor control interno probado con presupuesto de 4 bits. Comparación descriptiva, con 1 candidatos y 1 controles.

Pythia-70M ya evaluado: 2,493972 bits/parámetro y +6,2033 % de PPL frente al control local en 8.064 tokens históricos. La comparación de Qwen con las mejores alternativas externas de cuatro bits y su validación estadística siguen pendientes.

Los ensayos del códec en muestras de Qwen 7B, Qwen 14B y Mistral 7B miden reconstrucción de pesos. La evaluación generativa completa de esos tres modelos sigue pendiente.

## Barrido local de WeightLab

Pruebas de desarrollo completadas: 63/167. Evaluaciones reservadas completadas: 0/8. La selección usa la perplejidad de desarrollo con temperatura 1.

## Recarga de los archivos comprimidos y prueba conjunta

- b2.5-m31. Diferencia máxima de pérdida por ventana 0. Respuestas generadas tras la recarga 32/32.
- b3.5-m31. Diferencia máxima de pérdida por ventana 0. Respuestas generadas tras la recarga 32/32.
- b4-m31. Diferencia máxima de pérdida por ventana 0. Respuestas generadas tras la recarga 32/32.

## Controles oficiales de cuatro bits nominales

Perplejidad sin ajuste de temperatura, con pesos reconstruidos en BF16 y evaluación en Metal. Los bits por parámetro de la tabla incluyen todo el archivo de pesos publicado.

| Control | Etapa | Posiciones | Bits por parámetro | Perplejidad |
|---|---|---:|---:|---:|
| GPTQ | dev | 6144 | 7.4389 | 20.56705 |
| AWQ | dev | 6144 | 11.8316 | 20.52785 |

Control seleccionado por la perplejidad de desarrollo: AWQ.
- Piloto AWQ con política full. Coincidencias exactas 2/8.
- Piloto AWQ con política E. Coincidencias exactas 2/8.
- Piloto AWQ con política B. Coincidencias exactas 2/8.
- Piloto AWQ con política L. Coincidencias exactas 2/8.
