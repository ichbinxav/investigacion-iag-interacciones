# Interacciones LV · Historial recuperado

## Estado del original

Reconstrucción del informe de LV pegado en la conversación, contrastada en cuanto a procedencia con el índice de Interacciones y el README del ZIP de LVI. El informe de LV atribuye la pérdida del paquete a un fallo 502 durante su consolidación. No se ha localizado su ZIP, código ni resultados individuales. LVI conserva material de LIV y declara expresamente «LV unavailable». LVII vuelve a señalar que LV no se pudo recuperar. Las cifras siguientes son resultados reportados, pendientes de reproducir a partir de sus artefactos originales.

## 1. Qué cambió respecto a LIV

LV integró búsqueda de anomalías dispersas, confirmación individual, comprobaciones aleatorias y recuperación. El objetivo era bajar de 100 lecturas medias en mapas de 256 posiciones, admitir hasta 15 cambios positivos o negativos y tolerar cuatro lecturas defectuosas. El candidato a aportación principal pasó a ser la capa de certificación y recuperación aplicable a propuestas de distintos buscadores.

### Campaña principal

640 mapas sintéticos nuevos y seis escenarios por mapa. Las 3.840 evaluaciones comparten mapas entre escenarios.

| Métrica | Hwang adaptado | Interacciones LV |
|---|---:|---:|
| Mediciones medias | 151,91 | 97,44 |
| Mediana | 154 | 91 |
| Percentil 95 | 198 | 166 |
| Percentil 99 | 214 | 187 |
| Percentil 99,9 | 219 | 194 |
| Máximo observado | 219 | 213 |
| Errores observados | 0 | 0 |
| Abstenciones observadas | 0 | 0 |
| Media con exactamente 15 anomalías | 175,81 | 146,66 |

El informe da una reducción del 35,85 % frente a Hwang y un intervalo bootstrap descriptivo del 95 % de 34,75–36,94 %. Con exactamente 15 anomalías, la mejora se reduce a aproximadamente 16,58 %. El máximo de 213 es experimental. No hay demostración de un máximo universal sin abstención.

El control más informativo fue **división sencilla con el mismo certificado LV**, que obtuvo 97,14 mediciones, frente a 97,44 de LV con bloques de 32. Diferencia estadísticamente inconcluyente. La división en bloques no mostró una ventaja propia en este ensayo.

## 2. Fallos tardíos y matemáticas

El adversario experimental podía introducir discrepancias al final de las verificaciones y forzar un reinicio caro. LV pasó a conservar las verificaciones válidas del mismo candidato y ampliar la evidencia cuando aparecían discrepancias tardías.

| Prueba | Abstenciones | Errores |
|---|---:|---:|
| Versión inicial, fallo tardío | 156/160 | 0 |
| LV corregida, fallo tardío | 0/320 | 0 |
| LV corregida, fallo temprano | 0/440 | 0 |

Para una tanda de m comprobaciones con t discrepancias aceptadas y hasta cuatro lecturas corruptas, el informe usa:

```text
B(m,t) = 2^(-m) · sum_{j=0}^{t+4} C(m,j)
```

La política de tandas y ampliaciones declara **P(aceptación incorrecta) ≤ 0,00090294**, alrededor de **0,0903 % por mapa**. Falta el código para auditar el reparto de riesgo y la corrección por cada decisión adaptativa. Hipótesis declaradas:

- Hasta 15 anomalías y magnitudes absolutas entre 80 y 120.
- Ruido total acotado a una unidad por lectura válida.
- Hasta cuatro lecturas arbitrariamente defectuosas.
- Máscaras binarias aleatorias e independientes en la verificación.
- Objeto estable durante la adquisición.

La salida garantizada en el modelo es el **soporte**, el conjunto de posiciones alteradas. La recuperación de las amplitudes exactas es otro problema. Riesgo de aceptar un soporte erróneo y riesgo de abstenerse se miden por separado.

## 3. Comparación separada en preguntas OR ruidosas

Reimplementación experimental del enfoque 1 de Teo–Scarlett. En 2.000 ensayos con 256 posiciones, 15 positivos conocidos e inversiones independientes del 5 %:

| Algoritmo | Consultas medias | Precisión reportada |
|---|---:|---:|
| Hwang con repetición | 424,19 | 99,65 % |
| Teo–Scarlett, enfoque 1 | 275,81 | 99,40 % |
| Variante LV | 257,48 | 99,45 % |

La variante LV mejora un 6,65 % en consultas medias. Con un tope estricto de 256 consultas, resuelve correctamente el 46,90 %. Este ensayo usa OR binarias con ruido independiente. La campaña principal usa sumas cuantitativas y fallos adversarios. Las dos comparaciones tienen alcances distintos.

## 4. Cotas y construcción Walsh

Para el subconjunto de casos con 15 anomalías iguales y positivas, cada respuesta cuantitativa tiene hasta 16 valores. El informe propone la condición necesaria:

```text
16^m ≥ 0,999 · C(256,15) · sum_{j=0}^4 C(m,j)15^j
```

Reporta cotas de 20 sin fallos y 28 con cuatro fallos para ese modelo. En respuestas binarias reporta 80 sin fallos y 102 con cuatro fallos bajo exactitud. Quedan por auditar el argumento, las hipótesis de adaptatividad y el alcance de la cota probabilística. Una cota de peor caso y una media experimental no sirven para calcular directamente la distancia porcentual al óptimo.

LV informó una segunda implementación interna de la búsqueda Walsh de 26 contra 27. Según el informe, verificó 32.640 pares de columnas, examinó 2.807.871 prefijos sin extensiones válidas y validó el testigo de 27. La conclusión corresponde a la familia estudiada. LVI reprodujo el testigo de 27 y documentó que su auditoría completa de inexistencia de 26 seguía pendiente.

## 5. Escalabilidad y aplicaciones

Ensayo exploratorio de seis escenarios por tamaño con 15 anomalías dispersas. Medias de consultas: 120,67 en 256 posiciones, 153,17 en 1.024, 189,83 en 4.096, 253 en 65.536 y 305,67 en un millón. Para el millón, el tiempo reportado fue de unos 0,68 s por ensayo. No se midió el coste instrumental de hacer las sumas ni densidades de anomalías crecientes.

En adquisición de etiquetas, LV reportó sobre CIFAR-10H 2.368 encargos frente a 2.571, conservando el ganador de 10.000 imágenes, con 304,50 USD de ahorro bruto retrospectivo y una sensibilidad fuerte al coste por ronda. También reportó 5.652/8.000 votos en RTE y 3.038/4.620 en TEMP. **La auditoría posterior encontró 157 encargos evitados en los documentos que tenía y no encontró respaldo para las cifras de 203 encargos y 29–34 % de votos en la entrega.** Todas estas cifras quedan pendientes de conciliación con la fuente original de LV. La auditoría tampoco encontró el 151,91 de Hwang y encontró 97,44 solo en la guía. No usar esos números como evidencia verificada.

En SQLite local, el informe reporta 4,128 ms para Interacciones, 0,103 ms para descarga completa y 0,021 ms para filtro SQL directo. La hipótesis de aplicación queda en consultas remotas y costosas. LV describió el Core modular, el SDK Python, la API local, el adaptador de votaciones y un adaptador simulado de adquisición por sumas. No se ha localizado el entregable que permitiría comprobar esos componentes de LV.

## 6. Sucesión y fuentes

- [Interacciones LIV](https://chatgpt.com/library?file_id=libfile_fde3_f-39a502b0da248191b061baf6381ffe29_351b526fe74c8191b828a889b2e9461b&account_id=personal) contiene el antecedente experimental y Walsh.
- [Interacciones LVI](https://chatgpt.com/library?file_id=libfile_fde3_f-433d1615b44881919054b1f180d93349_351b526fe74c8191b828a889b2e9461b&account_id=personal) conserva un subconjunto de LIV y desarrolla un certificado secuencial con desigualdad de Ville. Reporta 114,30 frente a 122,42 consultas en una campaña distinta. El resultado de LVI no replica las 97,44 de LV.
- [Interacciones LVII](https://chatgpt.com/library?file_id=libfile_fde3_f-2602d988c2a08191a2e63d035fe84c84_351b526fe74c8191b828a889b2e9461b&account_id=personal) continúa la recuperación robusta con 111 mediciones y confirma que LV seguía sin recuperar.
- Fuente principal de este documento. Informe «Interacciones LV — Resultados» reproducido por el usuario en la conversación. El informe declara como candidatos de investigación la reutilización de verificaciones ante fallos tardíos, el control instrumental del riesgo y la recuperación, con novedad y patentabilidad abiertas.

**Clasificación para la matriz.** LV debe quedar como historial recuperado y resultados reportados, con ZIP y datos primarios pendientes. La cifra de 97,44, el control con certificado compartido y el riesgo de 0,0903 % pueden guiar una nueva reproducción. No deben etiquetarse como reproducidos.
