# 36. campana_4bits y resultados_vocabulario_05B

**Veredicto.** Las cifras se sostienen. He recalculado desde los datos el +276,69 %, los bytes de cada archivo y las pérdidas por ventana, y cuadran. Las huellas de los textos salen iguales al volver a tokenizar. No hay artículos ni párrafos largos comunes entre calibración y examen. Fallan los márgenes (estrechos), una etiqueta, un programa y algunas frases. No he cargado el modelo: la perplejidad guardada no la he vuelto a medir.

## Fallos

**Medios**
1. **Los intervalos tratan ventanas seguidas del mismo artículo como independientes.** El examen de la campaña toca 7 artículos y la selección de máscaras se hizo con 3 (24 ventanas). Remuestreando artículos enteros, los intervalos son entre 1,3 y 2,2 veces más anchos. Ninguna conclusión cambia de signo. Con 7 artículos el nuevo intervalo también es aproximado. (`salida_verifica.txt`, 1 a 3)
2. **«`sensitivity` es ruido» (auditoría, líneas 592 a 594 y 1872) no vale a 3 bits.** Con trellis mejora en 7 de 8 pares, los 7 con |t|>1,96, un −6,6 % de media. A 2,5 bits sí es contradictorio: 5 a favor y 2 en contra. Son solo 3 artículos y 8 pares por presupuesto. (`salida_sensibilidad.txt`)
3. **El reparto por frecuencia no está en el preregistro con esa forma.** `PREREGISTRO.md`, sección 5, anuncia «cola», «cabeza» y «uniforme»; no el orden por cuentas ni el escalón de 6 bits. Se eligió en dev y se confirmó en test, así que el resultado vale, pero no es preinscrito.
4. **El examen se abrió antes de cerrar la selección.** `barrido.py` lo prohíbe: a 3 bits faltan 7 de 32 máscaras y a 3,25 y 3,5 no hay ninguna. Las selecciones de 2,5 (32/32) y 4 (3/3) sí estaban completas, así que el número principal no se ve afectado. Se omitió `--pack`: los bytes están calculados, no escritos.
5. **El test de WikiText está gastado:** el vocabulario usa el 99,9 %.

**Leves**
6. `campana_4bits/work/curva.py` se para con `KeyError: 4.35` (ya lo vio agentes/reproducibilidad).
7. `campana_4bits/work/potencia.py` llama «diag» a la comparación m31 contra m27, que es `sensitivity` (31−27=4, bit 2).
8. «Error irreducible» a 4,25 bits no es irreducible: a 4,35 baja de +13,1 % a +10,5 % en dev, y es el techo de este programa, no del códec.
9. El reparto por frecuencia declara los mismos 53.177.600 bytes que el uniforme, sin contar qué anchura tiene cada fila. Son 37.984 bytes más (+0,07 %). No cambia nada.
10. Faltan en la carpeta el programa que generó `analisis_*.md`, `cal_counts.npy` y los resultados de dañar solo entrada o solo salida, que `banco3.py` permite. Las cuentas las he rehecho: 40.273 filas vistas, igual que el corte usado.

## Mejoras medidas

| Qué | Antes | Después |
|---|---|---|
| `curva_corregida.py` | se para con error | termina y da 276,6877 % |
| `potencia_corregida.py` | «diag» = −8,5 % | `sensitivity` = −8,5 %; `diag` = −35,9 % |
| Intervalo de 2,5 frente a 4 bits | [+267,7; +285,9] | [+266,5; +294,0] por artículos |
| Intervalo de 4 bits frente al original | [+16,5; +18,5] | [+15,5; +19,8] por artículos |
| Frecuencia a 3 bits frente a 5 uniformes | «iguala», sin intervalo | +0,06 % [−0,08; +0,19] |
| Predecir el daño de un reparto (test, 5 repartos) | error 0,221 si solo cuentan los bits medios | error 0,005 con `verifica.py` |

**El predictor.** El daño de un reparto es, casi, la media del daño uniforme a la anchura de la fila de cada palabra. Se ajusta solo con los puntos uniformes de dev y ordena bien los cinco repartos en dev y en test. Se queda corto hasta 0,014 cuando muchas filas pasan a 2 bits. No distingue entrada de salida: son casi las mismas palabras.

**Lo que no cuenta como mejora.** `reparto_predicho.py` busca el mejor reparto. A 3 bits predice +0,84 % en test, frente al +1,08 % medido (+1,14 % predicho) del hecho a mano; a 2,75 bits, +0,97 % con un 8 % menos de bytes. Esa ganancia es menor que el error del predictor. Es un candidato para medir, no un resultado.

**Dónde está el hueco a 4 bits.** La tabla va a 3,99 bits y el cuerpo a 3,52. Pasar la tabla al reparto por frecuencia de 3 bits liberaría 16,9 MB, unos 0,38 bits por peso para el cuerpo. Es una cuenta, no una medida. La sección 63 ya vio que calibrar solo en inglés empeora el chino un 30 %.

## Para la IAG (PHI CORE)
- **Ayuda:** gastar precisión según el uso, y predecir el daño de un reparto antes de probarlo. Sirve para decidir qué recuerda la memoria con detalle.
- **Ayuda:** contar en `bits` también el mapa que dice qué parte lleva qué precisión.
- **Ayuda:** la unidad estadística es el universo o el episodio, no el paso.
- **Aviso:** lo que no se ha visto en calibración queda con la mínima precisión, y ahí se rompe al cambiar de mundo.
- **No ayuda:** el códec, las máscaras y el +276,69 %. Miden compresión de un modelo ajeno, no aprendizaje.

## Falta
- Medir con el modelo el reparto propuesto, en textos nuevos y varios idiomas.
- Repetir la selección de máscaras con más artículos: 3 son muy pocos.
- No he mirado el códec en C, ni he recodificado la tabla, ni los intervalos por tipo de palabra (alto menos bajo), ni `curva.png`.

Se reproduce con `python -W ignore -I -B` sobre cada programa de esta carpeta; ninguno carga el modelo ni usa la red.
