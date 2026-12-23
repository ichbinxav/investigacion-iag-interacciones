
## Casos que descarté

- «24 de 28» frente a «24 de 27» bloques: cambia si se cuenta el bloque 0. Las dos son correctas.
- 1.255 fragmentos «a medias» y 1.255 fragmentos no vistos: coincidencia real (1.435 − 180 = 1.255).
- `protect` da 16,23 MB a la tabla (1736) o 1,37 MB (1769): depende del presupuesto. Yo obtengo 1,9 MB a 2,5 bits y 15,6–16,7 MB a 2,75 y 3 bits, con otra máscara.
- El mismo archivo con +6,20 % y +2,99 %: muestras distintas, ya avisado en 1045.
- 968 o 966 respuestas contenidas: cambia la normalización, avisado en 2550.
- +1,02 % y +0,91 % para la tabla a 5 bits: textos distintos, ya avisado en 2621.
- WL19, +15,1 % y +11,5 %: controles distintos, los dos declarados.
- Matriz de Interacciones: 338, 199, 156 y 91 cuadran.

## Límites

- No he vuelto a ejecutar ningún modelo. Recalculo desde pérdidas y tablas guardadas.
- No encontré los datos de las secciones 31, 34, 35 y 40. De las secciones 18, 19, 26, 29 y 41 a 47 solo revisé coherencia y cuentas.
- No comprobé en la web los antecedentes que cita el informe.
- Con 8 ventanas por lote, mis intervalos de Órbitas son orientativos.
- El examen de EXL3 es posterior al informe: es un hueco, no un error de quien lo escribió. Leí sus resultados; no los recalculé.

## Archivos

`CRITERIO.md` (escrito tras leer el informe y antes de comprobar en los datos), `casos.csv` (lista con el texto literal), `lista.py` (aborta si una cita no está en su línea), `c1` a `c6` (código en `.py` y salida en `.txt`), `SHA256SUMS`. Semilla 20261223.
