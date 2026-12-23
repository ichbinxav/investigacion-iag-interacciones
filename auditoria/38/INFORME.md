# Auditoría 38 · Reports, Reproducibility, Benchmarks, Leonardo_Jobs y HANDOFF

**Veredicto.** Las cifras copiadas de los datos son correctas y las huellas de la entrega final cuadran. Falla la lectura: el ahorro del 60 % que citan los informes no es el del prompt real, 19 de los 21 descartes dependen de una sola pregunta bien contestada y el tamaño de AWQ está inflado. Los dos objetivos siguen sin cumplirse.

## Fallos

**Graves**
1. **El ahorro anunciado baja del 60 % en el prompt real.** `Reports/INFORME_ESTADO.md` da B 60,2150 %, E 60,5982 % y L 60,1267 %. Ese recuento omite la plantilla de chat (unos 29 tokens por pregunta). Con el prompt que recibe el modelo: 58,745 %, 59,119 % y 58,659 %. Solo 6 de 21 políticas pasan del 60 %. En las 8 preguntas del piloto parecían pasar 18. Ninguno de los documentos que he leído avisa de que la condición de ahorro falla por sí sola. (`salida_ahorro.txt`)
2. **"Objetivo descartado para las 21 políticas" se apoya, en 19 de ellas, en una pregunta** (wiki:7766). Las 19 respuestas contienen la correcta; fallan por escribir una frase. Formalmente vale, porque el criterio es coincidencia exacta y cero pérdidas, pero no mide calidad. Para C, D, F, I, J y bm25_docs es la única prueba en contra. El HANDOFF solo dice que "algunas respuestas" incluyen el título. (`salida_interacciones.txt`)

**Medios**
3. **La métrica casi no mide.** Con todo el contexto hay 116 aciertos de 3.205 (3,6 %) y 0 de 270 en las preguntas de sí o no; el 38 % de las respuestas se corta a 32 tokens.
4. **AWQ a 11,83 bits está inflado.** Su archivo guarda dos veces la tabla de vocabulario (272.269.312 bytes; `evaluar.py` ya comprueba que son iguales). Sin la copia: 7,42. Ni AWQ ni GPTQ comprimen el vocabulario, y WL22 sí: la comparación con 2,5 bits no es a igual presupuesto.
5. **Falta la referencia BF16 en el HANDOFF y en INFORME_LOCAL:** 17,06 en desarrollo. AWQ pierde un 20,3 % y WL22 a 2,5 bits un 354 %. El control interno de 4 bits no se midió en desarrollo; el "+389 %" sale de 256 posiciones y el 77,45 frente a 20,53 de 6.144. Son dos comparaciones distintas.
6. **El umbral de parada no se respetó.** `WeightLab/status.json` paró con 1,52 y 5,82 (límite 1,5) y el README dice que solo se seguía si ambas pasaban. El barrido de 167 pruebas se lanzó igual y ninguno de los documentos que he leído explica por qué.
7. **`resource_gate.py`, `reconcile`:** una reserva dudosa impide liberar todas las que van detrás. Falla del lado seguro (bloquea, no gasta de más). Reproducido con datos sintéticos.

**Leves**
8. `Entrega_Claude/HANDOFF.md` remite a la carpeta `Avance_verificado`, que no existe.
9. `Reproducibility/SHA256SUMS.json` está caducado: 240 huellas, 2 no cuadran (`README.md` y `Reports/dashboard/index.html`) y 361 archivos de `Mac_Qwen` no figuran. El manifiesto del cierre sí los cubre.
10. `Reports/INFORME_ESTADO.md` y `status.json` son de las 02:16 y no recogen la campaña con Qwen, aunque el README raíz los llama informe maestro y estado verificable.
11. `Conjunto/status.json` dice "completed" con `passed: []`: las tres recargas fallaron (error de 0,0020 a 0,0061 frente a 0,001). El README y `resumen.py` apuntan ahí y no a `Conjunto_reparado`, que sí pasó.
12. La elección de AWQ frente a GPTQ es un empate: −0,19 %, intervalo [−2,08, +1,89].

## Lo que está bien
- 8.124 registros, coincidencias exactas, 70 pérdidas y 77 ganancias de E, y 82 pruebas de desarrollo: iguales al recalcular.
- Pythia, desde las pérdidas por token: +6,2036 % en CPU y +6,2022 % en Metal; intervalo [4,84, 7,60].
- Cotas de 197,5 + 3.343,5 = 3.541 horas de GPU: cuadran. Inventario: 32 ZIP, 2.993 entradas, 46 de 68.
- Cierre: 2.610 archivos, sin faltas ni tamaños distintos; 2.555 huellas revisadas (los menores de 3 MB), ninguna mala.
- Las 25 pruebas de software pasan (17 del validador y 8 del control de recursos).

## Mejoras medidas

| Qué | Antes | Después |
|---|---|---|
| Ahorro real de las 21 políticas (`ahorro_exacto.py`, sin modelo) | 2 completas (full y E), B a medias, 19 con 8 preguntas | Las 21 en 3.205; coincide en tokens y huella con los 8.124 registros guardados |
| Segunda métrica y prueba pareada (`interacciones.py`) | Solo coincidencia exacta, sin contraste | E: p = 0,62 en exacta; 945 frente a 1.304 en "contiene" (138 perdidos, 497 ganados) |
| Tamaño de AWQ (`pesos.py`) | 11,83 bits | 7,42 sin la copia |
| `resource_gate_corregido.py` | 0 de 1 reservas terminadas liberadas | 1 de 1, la dudosa sigue retenida; pasan las 8 pruebas originales |
| `VEREDICTO_HANDOFF_corregido.md` | Una causa para las 21 | Separa las 15 que fallan por ahorro de las 6 sin medir |

"Contiene la respuesta" es más laxa y puede dar aciertos por casualidad. La ventaja de E se mantiene sin las preguntas de sí o no ni las cortadas (381 frente a 608 de 1.481). Su ruido no es nulo: con el mismo prompt en E y B, 43 de 540 respuestas cambian de texto y 7 cambian de resultado; en coincidencia exacta, ninguna.

## Para la IAG (PHI CORE)
- **Ayuda:** quitar contexto irrelevante mejora a un modelo pequeño (unas 360 respuestas más de 3.205 con el 41 % de los tokens). Sirve como selector de memoria, no como garantía: pierde 138. También ayudan el manifiesto de cierre y el control que se bloquea ante la duda.
- **No ayuda:** exigir cero pérdidas con coincidencia exacta a un modelo que acierta el 3,6 %, ni WL22 a 2,5 bits en 0,5B.
- **Regla útil:** medir el ahorro sobre la entrada final completa y no descartar con una sola pregunta.

## Lo que falta
- Medir respuestas de C, D, F, I, J y bm25_docs en las 3.205, y el control interno de 4 bits en desarrollo. Requieren cargar el modelo y permiso para reanudar.
- No he mirado: el contenido de los ZIP históricos, las 55 huellas de archivos grandes, los tensores de los modelos (solo cabeceras), el aviso de CINECA ni nada de Leonardo. El script de auditoría remota solo lo he leído. No ejecuté `validate_delivery.py` ni `verificar_entrega.py`; usé un programa propio.
- Los intervalos salen de 24 ventanas seguidas de WikiText-2 (63 en Pythia): valen para comparar aquí, no para generalizar.

Para repetir: `sh py.sh PROGRAMA.py` desde esta carpeta.
