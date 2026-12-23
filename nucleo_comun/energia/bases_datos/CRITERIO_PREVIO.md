# Criterio, escrito antes de medir (23-12-2026)

**Idea:** guardar por bloque mínimo, máximo y suma; responder con ellos y leer solo los bloques que hacen falta para certificar la respuesta, empezando por el que más incertidumbre quita.
**Consulta:** SUM(v) con dos filtros de rango (tiempo t y clave k), v ≥ 0. Tres preguntas: exacta, con error garantizado (1 % y 5 %) y «¿supera el umbral T?».
**Rival principal:** suma exacta con mínimos, máximos y sumas por bloque (los totalmente dentro no se leen), con tamaño de bloque y orden físico elegidos con los datos de ajuste. Segundo rival: el mismo certificado, leyendo en el orden natural.
**Éxito:** en examen, tiempo de CPU total (incluidos metadatos y decisiones) de la idea / rival principal < 0,5, con el extremo alto del intervalo del 95 % también < 0,5, y ningún incumplimiento de la garantía. Se juzga por separado cada pregunta.
**Ajuste:** semilla 1. **Examen:** semillas 11, 12 y 13 (datos y consultas nuevos). Los dos métodos usan el mismo criterio de ajuste: menos CPU.
**Umbral:** T = verdad × exp(N(0; 0,2)). Es una elección mía; se da también el resultado según la distancia al umbral.
**No se mide energía.** El tiempo de CPU es un indicio, y los datos están en memoria: el coste de disco solo se ve en bloques leídos.

## Segunda ronda (escrito tras ver la primera y antes de la segunda)
En la primera, los ocho métodos eligieron el extremo de la rejilla (casi todos bloques de 256, y todos el orden dos1), así que el rival podía estar mal ajustado. Repito con rejilla más ancha (64, 128, 256, 512, 1024 filas; órdenes dos0 a dos3), mismo ajuste (semilla 1) y examen nuevo (semillas 21, 22 y 23). Mismo criterio de éxito. La primera ronda se conserva en `resultado.json`.
