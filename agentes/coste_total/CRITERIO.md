# Criterio, escrito antes de calcular (23-12-2026)

Aviso: antes de escribir esto ya conocía los agregados publicados en la auditoría (ahorro de entrada, aciertos,
equilibrios de caché de LXIII y LXV). No es un preregistro ciego. Sí es anterior a todo cálculo de coste total,
a medir la CPU del selector y a medir el recorte.

## Pregunta
¿Cuesta menos, contándolo todo, usar el selector de Interacciones (política principal: E) que un rival sencillo,
sin perder calidad?

## Coste por pregunta
entrada·precio + salida·precio + CPU del selector·precio de CPU + reintentos (segunda llamada completa) + errores añadidos·valor del error.

## Límite de calidad
- Neto: el extremo inferior del IC95 pareado de (aciertos E − aciertos rival) no baja de −1 punto.
- Estricto: como máximo un 1 % de las preguntas pierde un acierto que el contexto completo tenía. Se informa siempre.
- Acierto = la respuesta contiene la solución (misma normalización de la campaña). Coincidencia exacta, como control.

## Éxito
Ahorro de coste total con extremo inferior del IC95 ≥ 20 % frente al rival MÁS BARATO que cumpla el límite neto
(contra el contexto completo), a 2 USD/M de entrada, 8 USD/M de salida y 1 USD/h de CPU.
Si no se alcanza contra algún rival admisible, se dice «no compensa» contra ese rival.

## Rivales
1. contexto completo sin caché; 2. contexto completo con caché de prefijo bien usada (el rival fuerte);
3. BM25 por documentos y por frases con el mismo presupuesto; 4. filtro de documentos solo (`prior`);
5. recorte: quedarse con el principio del contexto hasta los mismos tokens que E.
El recorte no tenía respuestas medidas: se generan en CPU (Qwen 0,5B, 2 hilos) en las primeras preguntas del orden
congelado, junto a E y al contexto completo regenerados en la misma CPU para no mezclar equipos. N: las que quepan, en el
orden congelado y con los tres brazos completos (objetivo 150; tope 60 minutos de reloj).

## Reintentos
a) Ideal: detecta cada acierto perdido (cota, no desplegable). b) Tres avisos desplegables fijados ahora, sin ajustar:
respuesta cortada a 32 tokens; respuesta con frases de «no consta»; respuesta con alguna palabra de contenido que no está
en la pregunta ni en el contexto enviado. c) Tasa de reintento libre, para hallar el equilibrio.

## Estadística
Remuestreo de preguntas, 10.000 veces, semilla 20261223, IC95 por percentiles, siempre pareado. McNemar exacto.
Todos los conjuntos son bancos históricos ya explorados: nada de esto es validación externa.

## Precios (rejilla)
Entrada 0,02 a 10 USD/M; salida a 1, 4, 5 y 8 veces la entrada; lectura en caché a 0,025, 0,05, 0,1, 0,25 y 0,5 veces;
escritura a 1 y 1,25 veces. Contextos de 1.000 a 128.000 tokens por extrapolación (supuesto: misma proporción de ahorro y CPU lineal).

## Enmienda de las 05:42, sin haber calculado todavía los aciertos del recorte
El Mac está muy cargado (carga 40 por otros trabajos) y salen unas 1,7 preguntas por minuto con tres brazos: no se llega a 150.
Desde ahora solo se generan E y recorte, que es la comparación pendiente. El brazo completo en CPU se queda en las preguntas ya hechas
y sirve para comparar tiempo de CPU y estabilidad entre equipos. Se mantiene el tope de reloj: se para a las 06:25 y se analizan las que haya.
SHA-256 del criterio antes de esta enmienda: f7bf44c2623f7211edc3652142e207359b2d85135ffe659b1f7ff1a303bc7e2f
