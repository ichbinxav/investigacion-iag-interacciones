# Interacciones Cero XVIII — planos progresivos y certificados transportables

23-12-2026. Continuidad exclusiva de Interacciones, no IAG. Todos los experimentos se realizaron en CPU, sin entrenamiento sobre estados, sin modificar los pesos, sin tocar main ni exámenes reservados. La versión recomendada por velocidad es planos.Index (modo 1). temporal.Index agrega reutilización certificada; universal.ExactRank y LazyExactRank ofrecen la referencia entera y atajos exactos.

## Prueba real reproducible

WeightLab 7, Pythia-70M, 70_safe.bin, SHA256 59206876ef8f666296622c33ab7af369d3562b055ffe2333fa3472f57cba1435. Matriz de salida de 50.304 × 512 (25.755.648 componentes binary32). 63 prefijos históricos WikiText-2 de IV, 16 tokens iniciales y 32 decisiones voraces. 2.016 top-3, 101.412.864 filas potenciales. No son datos nuevos reservados, ni pruebas de perplejidad, ni cuantización de un 7B. Todos los hashes de resultados coinciden con IX y con los controles XV/XVI/XVII y barrido exacto XI. Se usó un hilo BLAS, sin batch, CPU AMD EPYC 9V74.

### Tiempo completo: generación.json

Incluye generación de todos los estados, selección y construcción del índice desde pesos en memoria. Excluye carga de archivo y decodificación comunes, compilación y auditorías opcionales. Un recorrido por partición y método, orden invertido. No se afirma una mejora uniforme para todo hardware.

| Método | Construcción (s) | Solo selección (s) | Construcción + selección (s) | Generación + construcción (s) |
|---|---:|---:|---:|---:|
| XV | 0,660 | 1,948 | 2,608 | 17,251 |
| XVI | 0,328 | 2,212 | 2,540 | 17,188 |
| XVII | 2,159 | 3,024 | 5,183 | 20,229 |
| XVIII planos | **0,272** | **1,300** | **1,571** | **16,052** |
| Directo exacto | 0 | 10,455 | 10,455 | 25,502 |

El directo usa la interfaz de planos con modo 2; no necesita construcción, se le cobra cero. XVIII reduce el tiempo completo un 6,6 % frente a XVI, 20,6 % frente a XVII y 37,1 % frente al barrido exacto. En selección+construcción mejora 38,1 % frente a XVI y 69,7 % frente a XVII. La prueba intercalada (pareados.json) confirma la mejora de selección+construcción: XV 2,862 s, XVI 2,568 s, XVII 5,131 s, XVIII 1,697 s. El control GEMV FP32 con filtro certificado y refinamiento entero consume 15,306 s de cabezal+preparación (2.016 consultas intercaladas, 8.039 refinamientos) en esta máquina, no se afirma que supere a toda implementación BLAS/GPU.

### Lecturas de XVIII

| Métrica | XVI | XVII | XVIII |
|---|---:|---:|---:|
| Filas con primer código leído | 99.948.720 | 99.393.795 | 100.448.192 |
| Productos completos con W | 2.045.965 | 146.424 | 148.514 |
| Bytes lógicos de código (GB decimales) | 25,587 | 28,479 | 30,218 |

XV lee 51,113 GB lógicos de código. XVIII mejora 40,9 % frente a XV, pero aumenta memoria de códigos leída frente a XVI/XVII; el resultado positivo de XVIII es velocidad y preparación, no menor lectura en cada métrica. Los productos completos añaden 2.048 bytes/fila; XVIII 0,304 GB. El directo lee 207,694 GB de W (101.412.864×2048). No son contadores de caché/DRAM. Metadatos, resúmenes y coste de carga se distinguen; no se contabilizan como códigos. XVIII abrió 17.592.688 segundos planos, es decir solo 17,5 % de los primeros planos. Los 16 lanes de un bloque se cuentan como leídos aunque solo uno esté activo, no se esconden lecturas SIMD.

Sin semillas, había 101.283.840 primeras filas posibles. Por certificados colectivos estáticos evitamos 835.648 (0,825 %). Por tanto el barrido inicial masivo sigue siendo un problema real. La construcción recorre W, aunque solo una vez para levantar los planos después de un cálculo barato del centro y eje. Al reutilizar la W original y quitar una permutación inútil, la versión v2 reduce la preparación frente a v1 (0,268 vs 0,581 s en pareados).

## Certificados transportados entre consultas

temporal.json alternó las dos versiones en las mismas 2.016 consultas:

| Métrica | Sin transporte | Con transporte |
|---|---:|---:|
| Primeros planos (filas) | 100.448.192 | 100.108.160 |
| Segundos planos (filas) | 17.592.688 | 17.389.648 |
| Productos completos | 148.514 | 148.514 |
| Selección + preparación (s) | 1,865 | 1,752 |
| Familias descartadas adicionalmente | 0 | 5.313 |

Se evitan 340.032 primeras filas adicionales (5.313×64), y 203.040 segundos planos. En total el transporte evita 1.175.680 primeras filas de las 101.283.840 posibles (1,16 %). Pequeña mejora real; no demuestra barrido sublineal en WL. Se mantienen cotas matemáticas, no aprendizaje en línea. En la prueba sintética de 4.096 filas, 63 familias descartadas adicionales en la segunda consulta idéntica (ninguna lectura de miembros, solo 64 semillas); la API lazy además evita las semillas si la consulta es exactamente proporcional a la anterior. Otra distribución sintética permite omitir las 63 familias incluso en el primer uso. Separar esto de los resultados de W real.

## Reducción dimensional condicionada

diagnostico.json: 32 estados iniciales reales, umbral final conocido, cálculo diagnóstico en double, no algoritmo online ni garantía numérica de esos porcentajes aislados.

| Dimensiones | Orden espectral fijo | Orden por energía de consulta |
|---|---:|---:|
| 128 | 21,59 % de filas descartables | 41,84 % |
| 192 | 45,25 % | 84,51 % |
| 256 | 74,07 % | 98,30 % |
| 320 | 92,93 % | 99,84 % |

Exactitud en línea: los motores de coordenadas, rotación, fino, y planos obtuvieron los mismos hashes. El motor fino (fino.json) abre 16 dimensiones por bloque y comprueba cada 128 adaptativamente; su coste supera al motor de planos. Los contadores 0–3 de fino son filas-tile (16 componentes), no filas distintas. dinamico.json es un piloto incompleto (solo fresh, modo 4 antiguo), no prueba completa; rapido.json repite 63 estados iniciales para identificar el coste del recorrido y planos_piloto.json identifica el coste de los dos modos de refinamiento. Estos pilotos no son sustitutos del benchmark completo. Los experimentos se conservan para Claude, sin seleccionar solo resultados favorables.

## Estado

- Certificados multidimensionales: implementados y demostrados bajo contrato.
- Descartes de familias antes de tocar miembros: demostrados, reales pero pequeños; no se elimina el barrido de WeightLab.
- Planos progresivos de cuatro bits: implementados. Segundo plano recupera exactamente el código int8, no el peso original; la comparación original es la que garantiza exactitud.
- Dimensiones condicionadas: demostración de energía óptima a cardinalidad fija y prueba online; la vía no gana en tiempo.
- Coste de construcción: ~87 % menos que XVII, inferior a XVI en esta prueba, no cero. Integrar con la decodificación de WL puede evitar una pasada duplicada, aún no realizado.
- Elección de vía: garantía local de bytes y regla de inversión bajo costes fijos; no mínimo global universal ni latencia garantizada.

adversarial.json: 216 comparaciones de planos, 36 con rotación, 108 GEMV y 108 transporte contra enteros Python, más pruebas de familias, transporte, cambio de signo, consulta nula/proporcional y umbral. Sin discrepancias en las pruebas finales. La primera prueba sintética temporal no provocó descartes adicionales porque su centro ya explicaba el grupo; se cambió explícitamente a residuos simétricos para ejercer la vía de transporte. No se cambió la prueba real.

## Reproducción

Entorno Python NumPy, g++, procesador AVX512-VNNI, rama completa y carpeta WL7 con 70_safe.bin/model.py. Ejecutar:

    bash reproducir.sh /ruta/absoluta/WL7

Se recompilan los controles, se ejecutan pruebas adversariales, intercaladas, transporte y generación. PRUEBA.md contiene las demostraciones y sus hipótesis. Los binarios y pesos no se suben de nuevo. Los controles históricos no se modifican. Para ejecutar la referencia en hardware que no soporte AVX512, usar universal.ExactRank(W,accelerate=False).

## Prioridad siguiente

XVIII consiguió ventaja neta de tiempo dentro de este dominio. Para XIX: reducir la primera lectura real (no únicamente el segundo plano), optimizar certificados transportados con varias referencias sin disparar memoria y construir resúmenes durante la propia decodificación de WL. El objetivo mínimo absoluto universal no es demostrable para entradas arbitrarias sin estructura adicional; el objetivo práctico es mejorar el mínimo verificable en cada dominio. Añadir modelos mayores y datos verdaderamente nuevos antes de afirmar generalización industrial.

### Modo de mínimo de bytes local

minbytes.json: en los mismos 2.016 estados, modo 0 y modo 1 coinciden exactamente. Modo 0 lee 3.905.104 segundos planos frente a 17.592.688, pero verifica 1.229.886 filas en vez de 148.514. Sumando únicamente bytes lógicos de código y pesos completos, baja de 30,523 GB a 29,233 GB (4,2 %). El cabezal+construcción se encarece ligeramente frente al modo 1. Es una elección de menor lectura local certificada, no de menor latencia ni de mínimo global. El modo 1 es el ganador por tiempo medido; el modo 0 es preferible en este ensayo si se valora solo esa cuenta de bytes. 
