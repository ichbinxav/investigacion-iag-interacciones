# Criterio escrito antes de medir (23-12-2026)

**Decisión:** la palabra siguiente. **Pieza:** la capa de salida, donde sí hay un ganador que certificar.
**Modelo:** Qwen2.5 0.5B real, copia local. **Respuestas:** las ya generadas en `../../energia/ia_movil/fichas.jsonl`.
**Referencia (define qué es acertar):** capa de salida en 8 bits (una escala por fila) por estado en 8 bits. Aritmética entera, sin ambigüedad.

**Método:** leer de todas las filas un resumen (64 direcciones comunes en 8 bits + resto en 2 bits + escalas y norma del error). Ordenar por V = resumen + tau·norma del error·norma del estado. Abrir filas enteras de mayor a menor V y parar cuando la mejor nota exacta alcance a la siguiente V.
- tau = 1: garantía absoluta.
- tau aprendido: el mayor valor que hizo falta en las 32 respuestas de ajuste. Riesgo por respuesta entera de 1/33 como mucho, si las respuestas son intercambiables.

**Reparto:** direcciones con documentos 8-11; tau con documentos 0-3 (32 respuestas); examen con documentos 4-7 (32 respuestas).

**Rivales:** (a) leer toda la capa en 8 bits; (b) el fuerte: mismo resumen y repasar un número fijo de filas k (potencia de 2), el menor sin fallos en el ajuste.

**Éxito:**
1. tau = 1: 50 % o menos de los bytes de (a). Predigo que NO.
2. tau aprendido: como mucho 1 respuesta de examen con algún fallo, 45 % o menos de los bytes de (a), y al menos un 30 % menos de tiempo en un hilo.
3. tau aprendido frente a (b): no más de un 5 % peor en bytes. Predigo casi empate.

**Secundario:** lo mismo eligiendo al azar (temperatura 0,7) con el ruido fijado por semilla. Los estados son los de la respuesta sin azar: prueba parcial.
Se cuentan bytes leídos y tiempo de CPU. No energía.

## Enmienda, antes de ver ningún resultado del examen
Hallar los ganadores exactos tardó 274 s, muy por encima de los 30 s permitidos (máquina ocupada; no lo preví). Para no repetirlo, las filas abiertas y el tiempo se miden en una muestra regular de unas 100 palabras del examen. Los fallos se cuentan en TODAS las palabras del examen con el valor de tau que cada una necesitó (Teorema 2 del informe), y la muestra comprueba que ambas cuentas coinciden. Los umbrales de éxito no cambian.
