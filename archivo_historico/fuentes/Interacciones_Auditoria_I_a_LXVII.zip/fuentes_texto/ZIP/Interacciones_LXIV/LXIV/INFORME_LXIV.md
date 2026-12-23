# Interacciones LXIV — investigación y auditoría (21/12/2026)

Se conserva LXIII auditado como archivo anidado sin modificar. El nuevo trabajo se realizó en otra carpeta. No se ha hecho ninguna llamada comercial a modelos, publicado código ni presentado patentes.

## 1. Resumen ejecutivo
- 3.205 preguntas documentales de 2Wiki y HotpotQA (cohortes históricas, no una nueva validación externa); diferentes políticas sobre las mismas entradas no son observaciones independientes.
- Nuevo planificador de orden esperado y optimizador por cierre máximo; demostrado el óptimo de objetivos auxiliares específicos. No son una demostración de originalidad.
- Selector relativo elegido por calibración: 50,22% menos tokens de contexto y 99,60% de evidencia documental en 2.000 preguntas Wiki. Una configuración exploratoria maxrel obtuvo 50,96% y 99,65%, pero no fue la elegida antes del test.
- El selector Wiki congelado aplicado a HotpotQA solo conserva 83,90% de evidencia; recalibrar o usar modelo específico es obligatorio.
- 176 preguntas con grupos de candidatos idénticos naturalmente repetidos: 58,56% menos tokens de entrada, evidencia completa anotada en 176/176; ahorro hipotético 37,31–52,37% frente a baseline con caché de prefijo de descuento 90%, según mínimo de cacheabilidad.
- Chat experimental: SDK local con caché de respuestas exactas y comparación de costes. 8 tests unitarios con backend simulado. Demostrador HTML de 150 resultados históricos, no chat generativo vivo.
- Ejecución generativa interrumpida: 8 preguntas completas y 1 omitida por límite de memoria. No evidencia de superioridad general. La primera ejecución terminó con código 137 y la revisión de seguridad bloqueó el seguimiento de la ejecución por posible telemetría externa no autorizada. No se intentó eludir el bloqueo ni se debe reejecutar inferencia hasta validar un entorno realmente aislado y sus dependencias. Se conservan el código y datos parciales como evidencia de auditoría.
- No hay GPU, nuevo benchmark 7B de generación libre, comparación moderna completa, factura real o patente acreditada.

## 2. Experimentos documentales
Modelo congelado de LXII; calibración separada por dominio. Wiki calibración filas 4000–4749, evaluación 7500–9499. Hotpot calibración 3200–4199, evaluación 6200–7404. Comparación de métodos en los mismos datos, con mismo prompt/tokenizador. Las cohortes ya existen en el histórico de investigación. Métrica: conservar todos los títulos anotados, no la respuesta final. Los umbrales conformales usan alpha=.005 y dependen de intercambiabilidad.

| Wiki | Tokens | Evidencia /2000 | Ahorro |
|---|---:|---:|---:|
| Full | 2053294 | 2000 | 0% |
| LXII congelado | 1018633 | 1991 | 50,39% |
| Parejas calibrado | 1109800 | 1998 | 45,95% |
| DP orden óptimo | 1139400 | 1998 | 44,51% |
| Greedy | 1139692 | 1998 | 44,49% |
| Cierre óptimo | 1107862 | 1997 | 46,04% |
| Selector relativo nuevo (elegido en tune, calibración independiente) | 1022141 | 1992 | 50,22% |
| Maxrel (exploratorio no elegido) | 1006974 | 1993 | 50,96% |

El DP mejora 3,73% el coste esperado respecto a orden marginal bajo la distribución estimada (736861 vs 765400); frente a greedy solo 0,12%. No logra superioridad real general. Los 20 candidatos de adaptive64 se ajustaron en filas 4000–4749 y recalibraron en 4750–5499; la política elegida mixrel_0 se determinó en tune. Otras variantes reportadas son exploratorias.

| Hotpot | Tokens | Evidencia /1205 | Ahorro |
|---|---:|---:|---:|
| Todo | 1730972 | 1205 | 0% |
| LXII Wiki sin adaptación | 491792 | 1011 | 71,59% |
| DP recalibrado | 1348110 | 1197 | 22,12% |
| Cierre recalibrado | 1419283 | 1199 | 18,01% |
| Control histórico específico Hotpot (recalculado) | 768189 | 1202 | 55,62% |

La alternativa histórica específica gana a las nuevas variantes de transferencia. No confundir mejora de coste con calidad. La calibración específica por corpus es parte esencial del sistema.

### Frases
Se entrenó una selección supervisada a nivel de frase y se probó en las mismas 2000 preguntas Wiki; 65 filas excluidas por títulos ambiguos, anotaciones inconsistentes o estructura no soportada (no se contaron como aciertos). En 1935 filas comparables, full 1980860 tokens 1935/1935 hechos anotados; LXII por documentos 946199 y 1926; lexical por frases 1025357 y 1931; clasificador supervisado 1393719 y 1928. El control léxico supera al clasificador supervisado en ambos indicadores; no sustituir el motor principal con esta variante. No hubo inferencia generativa de estas políticas. Para uso práctico las filas excluidas deben mantener todo el contexto.

## 3. Escalabilidad matemática
60 comprobaciones exhaustivas de DP, 270 cadenas de cierre y 6750 comprobaciones de objetivo con lambda, 135 comparaciones exactas de min-cut versus enumeración. Simulaciones de redes esparsas:
10 documentos 33 pares 0.00067 s; 100/485 0.00222 s; 1000/4988 0.01944 s; 10000/49981 0.26864 s. Sólo resolución del objetivo con pesos enteros preexistentes; no incluye cálculo de relaciones por modelo, lectura de documentos ni adquisición externa. Véase TEORIA_LXIV.md para hipótesis, demostraciones y antecedentes históricos.

## 4. Generación y certificación
Se recuperó FLAN-T5-Small ONNX cuantizado ya presente (Xenova, dos archivos con SHA de LIX). La prueba de capital de Francia devolvió Paris. Luego se ejecutaron 8 preguntas completas con generación greedy de hasta 12 nuevos tokens, 1 caso omitido por límite 2048 tokens tras falta de memoria. Todo: 8890 tokens, 1/8 exacta, F1 0,125, 15,87 s CPU. LXII: 5306 tokens, 1/8 exacta, F1 0,175, 8,01 s CPU. DP: 5352, 1/8, F1 0,175, 8,16 s CPU. Los tiempos se refieren a las llamadas de modelo (resultados idénticos reutilizados dentro de la pregunta); selector no incluido en estos tiempos. Muestra demasiado pequeña y precisión baja. Protocolo previsto 240→1000 no completado. No volver a ejecutar el modelo en este entorno hasta resolver el riesgo de telemetría y memoria.

Cota oracular en 150 resultados históricos FLAN: ni conociendo las cinco pérdidas de acierto y eligiendo gratuitamente dónde recuperar contexto se consigue >50% ahorro. Pre-gate ideal 48,43%; post-gate ideal 47,14%. No es un límite de otros métodos. Cálculo de riesgo sobre 7B archivado: 400 calibración/1600 evaluación; 0 fallos en calibración no acredita riesgo <0,1%, ni siquiera <1% con corrección de 13 candidatos. Umbral que admite riesgo superior 2% en calibración: 45,29% ahorro, 10 aciertos perdidos en test; un umbral más conservador observado sin pérdidas en test ahorra 13,79%, no seleccionado como prueba pre-registrada. Necesitamos al menos 2995 observaciones independientes sin pérdida para cota unilateral 95% de 0,1% en una política fijada.

## 5. Caché
Replay de grupos con textos y títulos candidatos exactamente idénticos en 2Wiki, 85 grupos, 176 preguntas (los grupos provienen de todo el banco, pueden solaparse con entrenamiento). El prompt usa contexto primero para que el baseline también pueda reutilizar prefijo, no baseline intencionalmente débil. Simulación de cacheabilidad por bloques de 128, mínimo 128/512/1024, descuento 50/90%; cada política tiene su propio historial, no usa caché del rival. No hay costes de escritura, expiración, salida, selector ni comunicación en este cálculo. La evidencia se conserva en 176/176 para las políticas observadas; no se ha probado generación. Input bruto 256501→106302 (58,56% menos). Descuento 90%: ahorro 52,37% con mínimo128, 44,00% con mínimo512, 37,31% con mínimo1024. El gate eligió siempre reducido: en este caso no supera a compresión sencilla; el caso contrario de caché perdida está en LXIII. Es una proyección sobre tokens reales de prompts, no reducción de facturas.

## 6. Prototipo Chat
chat64.py recibe un callable generador y tokenizador, selecciona contexto, conserva cache exacta por ámbito tenant/ACL/snapshot/modelo/parámetros/prompt, permite una expansión heurística por margen y presencia textual, mide tokens generados y costes estimados. La presencia textual no garantiza entailment. El integrador debe validar permisos y parámetros, marcar approved, tratar inyección de prompt y proporcionar backend autorizado e aislado. Tests de caché, separación de tenant/ACL/versiones, preferencia de cache completa, expansión y costes han pasado (backend simulado). No es un SDK producción ni un chat conectado a ChatGPT/Claude. Interacciones_AI_Test_Lab.html es una visualización autocontenida de 150 respuestas históricas, con filtro de pérdida/ganancia, tokens y cálculo de coste. No ejecuta modelos ni realiza peticiones de red.

## 7. Originalidad e investigación
Antecedentes directos de cierre máximo, inferencia conformal y compresión de contexto: Picard 1976; CAS 2026; LLMLingua-2. Referencias y pruebas en TEORIA_LXIV.md. No se ha acreditado prioridad ni patentabilidad; estudiar la aplicación técnica específica, no reclamar la formulación abstracta. Continuar con Sensing, Imaging, WeightLab y Compute como ramas separadas; no se han realizado experimentos nuevos en ellas en LXIV.

## 8. Reproducción
Entorno Python 3.12 con numpy scipy pandas pyarrow scikit-learn rank_bm25 tokenizers. Trabajar desde LXIV; los datos originales /tmp/wiki.parquet y /mnt/data/hp4.parquet se documentan en el LXII anidado en LXIII. Cambiar rutas en las copias para otra máquina (incluidas las rutas de LXIII y LXII en risk64.py, make_dashboard.py y prior_replay.py). Los scripts frontier64.py, closure64.py y flow64.py ejecutan pruebas matemáticas sintéticas sin datasets ni inferencia neuronal. Los scripts experiment64.py, runclosure.py, sentences64.py, adaptive64.py y cache64.py requieren datasets públicos. risk64.py y prior_replay.py usan archivos históricos. tests_chat64.py usa backend simulado. Los modelos grandes no están duplicados. NO ejecutar infer.py/generation64.py/chat64.py como programa de inferencia real hasta que un entorno sin salida de red y sus dependencias estén verificados; los scripts se conservan para auditoría. Los hashes de protocolos son compromisos locales, no sellos temporales externos.

## 9. Próxima etapa
Prioridad: entorno GPU aislado, comparación real de generación libre 7B+ con al menos 3000 preguntas independientes; LLMLingua-2 y recuperadores avanzados oficiales, baseline optimizado y cacheado, calidad semántica y pérdida de aciertos por pregunta, facturación total. Desarrollar una tercera alternativa a contexto largo/corto que permita certificar y reparar sin repetir toda la inferencia. Continuar sin descartar resultados negativos.
