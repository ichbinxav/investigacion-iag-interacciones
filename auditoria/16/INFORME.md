# Auditoría 16: MATRIZ_INTERACCIONES

23-12-2026. Los originales no se han tocado. Las filas se numeran desde 0, como en el JSON.

## Veredicto

La matriz copia bien sus fuentes: en 25 filas al azar no hay ninguna cifra mal copiada, y CSV y JSON son iguales en las 537 filas. Pero **está anticuada y tiene una conclusión falsa** sobre los votos de CIFAR-10H. No conviene usarla tal cual para decir qué falta o qué no se puede comprobar. Hay una copia corregida en esta carpeta.

## Fallos

**Graves**
1. **Da por perdido lo que ya está.** 45 de las 67 versiones figuran sin su paquete, y hoy hay archivos suyos en `Descargas/CAMBRA_CODIGO_E_INFORMES_PARA_CLAUDE_2026-12-23.zip` (llegó después de hacerse la matriz). No todas están completas: XI tiene 47 de 90. Las versiones X–XX, XXIII, XXIV, XXXIV–XLII y XLIV no tienen ninguna fila.
2. **Votos de CIFAR-10H (filas 261 y 262, y línea 797 del texto).** Dice que «el máximo obtenido es 158» y que LII no describe las rondas. LII trae la regla en `datos/frente.py`. La he escrito de nuevo y ejecutado con los votos originales: 100 de 100 ejecuciones iguales. Da 157 de media con 5 rondas, 202 con 12 y 234 con 22. El 203 de LV sale en 1 de las 100: es el mejor de cinco órdenes, cuya media es 191,8. Que LV lo tomara de ahí es una deducción.

**Medios**
3. **El JSON contradice al texto y a sus propias filas** en `cruce.arrastradas` (203 y 97,44) y en tres entradas de `cruce.comprobaciones`: sigue diciendo «no encontrada en la entrega». `version_anterior/actualiza_lv.py` actualizó el texto, no esa parte.
4. **Fila 130 (IX).** «Certificar el 99 % exige el 43 % del censo» depende de dónde se pusieron los controles. Con la misma fórmula y el mismo riesgo bastan 201.163 consultas (34,6 %). Este cálculo elige el punto a posteriori. Además, `auditoria.py` de IX usa `m−v` donde el texto dice `m−s`; las 38 cotas publicadas salen con la fórmula del texto.

**Leves**
5. Fila 394 (H70): «casi a la mitad» es cierto en dos familias; en la tercera es un 7,3 %.
6. Tres fórmulas del texto rotas al cambiar `|` por `/` (líneas 224, 415 y 425).
7. «Solo 6 filas proceden de una medición física o de tiempo»: hay al menos otras 11 con tiempos (10, 43, 49, 67, 107, 222, 240, 244, 265, 285 y 336).
8. El rastro de XV está cortado a media frase en el texto, y el experimento 5 no consta como hecho en el JSON.

## Mejoras medidas

| Qué | Antes | Después |
|---|---:|---:|
| Filas del texto distintas del JSON | 3 | 0 |
| Entradas de `cruce` distintas del texto (cuatro tablas) | 3 | 0 |
| Versiones dadas por ausentes o solo texto que ya tienen archivos | 45 | 0 |
| Filas de Interacciones reproducidas | 199 | 220 |
| Filas de Cognition Zero reproducidas | 81 | 82 |

Las 21 filas nuevas son 72, 73, 75, 77, 80–84, 111–113, 115–117, 119, 219, 227, 261, 262 y 332. «Reproducido» significa aquí recalculado desde las tablas guardadas, no repetir los modelos; en 261 y 262 sí se ejecutó la regla. En 73 y 219 queda una cifra sin recalcular, anotada en la fila.

La medida la hace `comprueba.py`, escrito por mí, y parte de lo que cuenta es lo que `corrige.py` arregla: demuestra coherencia, no que cada fila sea cierta.

Archivos: `MATRIZ_INTERACCIONES.md/.csv/.json` (copia corregida), `CAMBIOS.csv` (antes y después de los campos de las filas; no recoge la columna Archivos, ni cobertura, ni cruce, ni la cabecera, que están en `corrige.py`), `recalcula.py`, `recalculo.json`, `corrige.py`, `comprueba.py`.

## Para la IAG

- **Sirve:** la lista de resultados negativos y rivales fuertes, como examen de PHI CORE; y las filas exactas o demostradas (identificación con errores, regla de umbral conformal, equivalencia de programas de H121).
- **No sirve:** contar filas favorables. Solo 31 de las 537 son experimento, reproducido y favorable a la vez, y varias reconocen rivales débiles. Los ahorros de tokens o de votos no aportan razonamiento general.

## Lo que falta

- 512 filas no se han revisado a fondo. De la muestra, 7 se recalcularon desde los datos o se ejecutaron de nuevo por completo (0, 31, 51, 111, 192, 429 y 514); las demás se contrastaron en parte o solo leyendo la fuente.
- 14 filas sin reproducir citan archivos ausentes cuyo nombre ya aparece; `comprueba.py` las lista. Puede ser otro archivo con el mismo nombre.
- Leer X–XX, XXIII, XXIV, XXXIV–XLII y XLIV y añadir sus filas. Siguen faltando XXXIII (solo una tabla), XLIII y el original de LV.
- No se repitieron inferencias, entrenamientos ni tiempos. No se abrió `phi_core/universos`.
