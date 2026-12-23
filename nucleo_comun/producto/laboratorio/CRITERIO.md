# Criterio escrito antes de medir (23-12-2026)
**A. Mezclar muestras (cribado).** Sin error de ensayo, muestras independientes con prevalencia p, tope de g muestras por mezcla. Magnitud: ensayos por muestra.
- Rival: Dorfman de dos fases con el tamaño óptimo para cada p (y el de tres fases, también óptimo). No cuenta ganar a «una a una».
- Éxito: el procedimiento adaptativo óptimo encajado gasta al menos un 10 % menos que el mejor de tres fases en alguna p entre 0,1 % y 10 %, y queda a menos del 10 % de la cota inferior demostrada.
- La simulación debe coincidir con la cuenta exacta (4 errores típicos) y no fallar ningún resultado.
- Se anotan también rondas de espera y qué pasa si p se estima mal.

**B. Panel secuencial (datos `load_diabetes` de scikit-learn, analítica real de 442 personas).** Pregunta: ¿cae el paciente en el grupo de seguimiento según la puntuación con el panel completo? Cuatro determinaciones pagadas: colesterol total, HDL, triglicéridos y glucosa; edad, sexo, IMC y tensión son gratis.
- Reparto al azar: ajuste 142, calibración 150, examen 150. Semilla principal 0; otras 199 solo para ver la variación.
- Certificado: discrepancia ≤ 5 % con 95 % de confianza (Clopper-Pearson, prueba en orden fijo de más a menos prudente).
- Rival: el mejor subconjunto FIJO de determinaciones, con el mismo certificado y los mismos datos.
- Éxito: el secuencial gasta al menos un 10 % menos determinaciones que el rival de media en los 200 repartos, y la frecuencia de repartos con riesgo real claramente superior al pedido es compatible con el 5 %.
- Se da aparte el certificado exacto por paciente (suponiendo rangos) y el mínimo con el resultado ya conocido.
- Comprobación previa: ¿son LDL y cociente deducibles de los demás resultados?

## Añadido DESPUÉS de ver el primer resultado (no es un criterio previo)
El rival fijo resulta flojo. Se añade en `extra.py` la regla refleja que ya usan los laboratorios: «nada o todo» (sin analítica si lo gratis está claro; si no, panel entero en una sola ronda), con el mismo certificado; una variante en que cada ronda extra vale; la sensibilidad (seguimientos que se pierden); y mezclas con ensayos que fallan.
