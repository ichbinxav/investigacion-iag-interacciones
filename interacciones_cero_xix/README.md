# Interacciones Cero XIX — cierre técnico (23-12-2026)

Continuación de XVIII, exclusivamente Interacciones/WeightLab. No se modifica main ni se utilizan exámenes reservados. El objetivo certificado es el top-3 exacto de productos escalares reales del cabezal WeightLab 7 safe (Pythia-70M), no la reproducción del modelo original BF16 ni una garantía de calidad de todo modelo. No hay entrenamiento del selector.

## Entrega para Claude

- producto.py: interfaz perezosa y atajos exactos para vector cero y último vector proporcional positivo; persistente.py/.cpp: núcleo nativo, mmap, identidad de checkpoint y dos modos (1 rápido, 6 menos lecturas).
- PRUEBA.md: identidad E8, seis bits más excepciones, cotas colectivas y numéricas, transporte, certificado mínimo condicionado y límite online.
- certificado.py y prueba_certificado.py: solver offline por generación de restricciones con oráculo exacto; verificado en 160 casos pequeños con dependencias (787 llamadas, máximo 14).
- motor.cpp/.py: prueba incremental de varias referencias y planos. nativo.*, compacto.*, flujo.*: variantes intermedias; no sustituir la final sin medir.
- final.py/final.json: medición principal de generación, reconstrucción bit a bit y contextos desplazados; adversarial.py/.json: 135 consultas sintéticas exactas, 135 de caché, 1.680 filas bit a bit y casos de manifiesto incorrecto.
- topk.json: repetición de III sobre sensores reales, relieve y fotografía. Datos y licencias según README de III y NOTICE de WeightLab 7.
- reproducir.sh: comandos de reconstrucción; no incluye binarios ni una sidecar redundante. La sidecar es regenerable.

## WeightLab real

50304 filas por 512 columnas, 25.755.648 componentes. Reconstrucción idéntica en bits de cada componente respecto al lector del mismo checkpoint. Representación q entera de seis bits + 4081 excepciones (0,01585%), coeficientes r,k,u conservados exactos. La identidad nativa ya existía en III; se la combina con las cotas y el índice de las fases posteriores.

63 prefijos históricos WikiText2, 2016 posiciones generadas, top-3 idéntico en todas a cálculo directo exacto y XVIII/IX; adicionalmente 63 estados de contextos históricos desplazados (no conjunto ciego). Medición en CPU AVX512-VNNI, un hilo BLAS, misma sesión; segundos de reloj, no estimación energética. El benchmark mide Index/ask, no el envoltorio producto.py ni el primer acceso al archivo tras arranque en frío.

| Medida | Directo exacto | XVIII | XIX modo 1 | XIX modo 6 |
|---|---:|---:|---:|---:|
| Preparación al abrir | 0,36885 s | 0,64248 s | 0,000643 s | 0,000504 s |
| Cabezal 2016 posiciones | 10,38287 s | 1,53642 s | 1,81884 s | 2,11170 s |
| Cabezal + abrir | 10,75171 s | 2,17889 s | 1,81948 s | 2,11220 s |
| Generación total + abrir | 26,53803 s | 16,94430 s | 16,88140 s | 16,89317 s |
| Filas exactas consultadas/reconstruidas | 101.412.864 | 148.514 | 55.437 | 51.893 |
| Filas del primer plano leídas | — | 100.448.192 | 100.690.176 | 96.516.272 |
| Filas del segundo plano leídas | — | 17.592.688 | 38.990.944 | 36.304.304 |

Apertura XIX con artefacto de confianza previamente verificado: no decodifica ni recorre códigos. Con SHA-256 completo activado (por defecto) 0,01515 s, sí se leen los bytes del archivo. Creación desde checkpoint 0,25918 s + guardar y hash 0,04249 s = 0,30166 s. Si se cobra también esta creación una sola vez, el tiempo de cabezal modo 1 asciende a 2,12115 s, frente a 2,17889 de XVIII; generación completa 17,18306 s frente a 16,94430. No es victoria universal: el tiempo de cabezal ya preparado es peor que XVIII y la diferencia de generación con índice existente ronda ruido de reloj. Frente a directo exacto, generación total un 36,4% menor con índice existente. 

Sidecar 21.674.396 B vs W FP32 103.022.592 B (-78,96%); no equivale a RSS y ocupa más que el cabezal WL original comprimido (12.788.838 B). Metadatos de archivo 2.357.660 B; el resto son planos mapeados. Frente a W expandida no hay lecturas de esa matriz en servicio. Modo 6 evita 4.896.592 de 101.412.864 consultas lógicas de primer plano (4,83%) y reduce un 65,06% las reconstrucciones exactas respecto a XVIII; aún recorre ~95,17% del plano grueso. Lecturas contadas por lanes de bloques SIMD, no I/O físico. Costes de metadatos/bytes exactos no deben confundirse con número de filas.

En final.json, counts modo XIX: [filas plano 1, filas plano 2, reconstrucciones exactas, resúmenes familiares, filas metadata consultadas, familias abiertas, atajo directo, familias extra omitidas por transporte, hojas extra omitidas por transporte, semillas exactas]. Modo 6: 16.182 familias y 196.141 hojas extra omitidas; familias de 64 y hojas de 16, sin solapamiento en el recuento adicional respecto a sus cotas locales. El modo 1 es el predeterminado por coste temporal. La variante de transporte usa referencias de consultas, no aprendizaje. Las vías fueron exploradas sobre estos mismos estados, por lo que su elección no es ciega.

## Repetición sensores e imágenes

| Datos | Registros | Bloques | Consultas exactas | Mínimo posterior |
|---|---:|---:|---:|---:|
| Beutenberg | 473.328 | 3.287 | 15.420 | 15.392 |
| Saaleaue | 471.456 | 3.274 | 12.309 | 12.265 |
| Relieve | 138.496 | 541 | 1.042 | 1.032 |
| Foto | 307.200 | 1.200 | 27.422 | 27.419 |

8.302/8.302 top-k correctos, 8.226 óptimos; 56.193 consultas, 56.108 mínimo retrospectivo (+85, 0,152%). 30.000 controles exhaustivos pequeños coinciden con III. Se reciben intervalos gruesos antes de consultar; generar/transmitirlos tiene coste no incluido. No es prueba de reconstrucción de imagen ni adquisición física.

## Qué queda cerrado y qué no

- Error adicional cero para top-3 dentro del contrato de PRUEBA.md y verificación exacta fuera del rango acelerado para x FP32 finito; no se garantiza hardware defectuoso ni formatos arbitrarios.
- Sin barrido de W ni de códigos al abrir índice persistente de confianza. La preparación inicial del índice y su hash completo necesitan una pasada; en consultas no se elimina el barrido grueso masivo.
- Dependencias arbitrarias: definición de certificado y solver offline exacto si existe oráculo exacto factible; coste exponencial posible. No es una resolución eficiente general de todas las dependencias a gran escala.
- Mínimo absoluto online universal: imposible aun en OR; demostración en PRUEBA.md. La reducción dimensional lineal universal del cabezal completo también queda descartada por su rango afín completo de XVII. Se conservan atajos exactos cuando hay estructura.
- No se ha medido 7B, sensores físicos ni evaluación externa nueva, ni demostrado originalidad internacional. Cerrar la investigación no convierte las limitaciones matemáticas en objetivos superados.

## Reproducción

Entorno de las fases anteriores, Linux x86-64 AVX512-VNNI, Python, NumPy, SciPy, Pillow, Matplotlib, g++ con IEEE sin contracción, librerías nativas de WL7 (setup.sh). Recupere el checkpoint safe original según III (verificación del ZIP, NOTICE y licencia). Ejecute desde raíz:

    bash interacciones_cero_xix/reproducir.sh /ruta/al/WL7/preparado

Para repetir variantes exploratorias añadir --exploratorio. El script prueba el top-k de III desde su ZIP histórico. No ejecutar pruebas reservadas. Los datos y pesos se conservan en los entregables originales; no se duplican en esta carpeta.
