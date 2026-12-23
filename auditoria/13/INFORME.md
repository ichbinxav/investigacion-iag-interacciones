# Auditoría 13: Cognition Zero H108 a H120

## Veredicto
Los recuentos que he recalculado son correctos. Una conclusión de nuestra propia revisión es falsa y hay que retirarla: el rival "con signo" no supera a H120.
Dos piezas mejoran con medida en semillas nuevas: el sintetizador de H115 ya encuentra ramas que antes no veía, y el agente de H110 ya se recupera cuando el mundo cambia.
Nada de esto es una IAG. Son módulos para mundos pequeños, deterministas y de familias diseñadas.

## Fallos

**Grave. `agentes/cz_h110_h120/INFORME.md`, sección 2: "El rival con signo sí gana" (7,21 %).** No vale.
- `h120_signo.py` calcula los 41 candidatos en cada posición para decidir el orden, y no cobra ese cálculo. Es justo lo que H120 cuenta como evaluación.
- El 72,4 % de sus claves es el error verdadero exacto; en 24 de los 41 candidatos lo es siempre. Con esas claves ya se sabe el ganador en el 91-100 % de las teselas, según la fuente, antes de buscar.
- Cobrándolo, gasta al menos las 52.174.080 evaluaciones de la búsqueda completa, frente a 29.339.551 de H120.
- Debe decir: no se ha encontrado un rival sin memoria que gane a H120 en evaluaciones. Sigue en pie que H120 no ahorra tiempo.
- Contexto que faltaba: ordenando por el coste verdadero, el ahorro es del 11,5 %. H120 logra un 4,82 %, el 42 % de eso.
- Defecto de la propia medida de H120: tras pagar los cuatro primeros predictores, 24 de los otros 41 se deducen con aritmética. "Evaluaciones" no equivale a trabajo.
- Prueba: `a_rival_signo.py`, `a_rival_signo.json`.

**Grave. H115 entrega intérpretes falsos sin avisar si la rama no toca la primera celda.**
- Causa: `composition.py`, `synthesize`, solo lee la celda 0 (`read(op,v,0)`), y las comprobaciones de `autonomous.py` también.
- En 100 mundos nuevos entrega 20 modelos y los 20 son falsos. Aciertan 925 de 1.000 programas, así que parecen buenos.
- La revisión anterior decía "dos de cuatro fallan". Con el certificado son falsos los cuatro: contar aciertos lo ocultaba.

**Media. El agente de H110 no sabe olvidar.** `engine.refine` solo parte grupos, nunca los rehace. Aunque se le deje escribir tras un cambio, gasta 703,6 preguntas finales frente a 297 de unas preguntas fijas.

**Media. El 50,4 % de H116 depende de la familia.** Recalculado por familias: "wide" 63 %, "alias" 49 %, "double" 42 %, "delayed" 42 %, "single" 38 %. Solo "wide" pasa del 50 % fijado como criterio.

**Leve.** `frozen.sha256` de H115 cuadra, pero cubre 3 archivos y no sus dependencias.

## Mejoras medidas
El criterio y las huellas de los dos programas se escribieron antes del examen (`CRITERIO.txt`). Semillas de examen no usadas antes.

### 1. H115: mirar a profundidad al azar (`c_profundo.py`)
Compara cada instrucción con su ley usando argumentos y profundidades al azar, y pregunta en la celda donde las dos ramas difieren.

| Mundos nuevos | | Entregados | Certificados | Falsos | Preguntas |
|---|---|---:|---:|---:|---:|
| Rama oculta (100) | antes | 20 | 0 | 20 | 2.138 |
| | después | 100 | 99 (IC95 94,6-99,8 %) | 1 | 1.292 |
| 1-3 controladores (120) | antes | 120 | 120 | 0 | 2.344 |
| | después | 120 | 119 | 1 | 1.735 |
| Sin controladores (40) | antes | 40 | 40 | 0 | 496 |
| | después | 40 | 40 | 0 | 856 |

- Gasta un 40 % menos en rama oculta y un 26 % menos con controladores.
- En contra: gasta un 73 % más cuando no hay ramas. Con controladores certifica uno menos, así que no cumple mi criterio de "no menos". Un caso de 120 no permite distinguirlos.
- No arregla las palabras secretas (0/40 publicado): una rama que casi nunca se activa seguirá sin verse. No lo he ejecutado.

### 2. H110: agente que olvida (`b_olvida.py`)
Tras resolver cada matriz, repite mentalmente la tarea con varias memorias (últimas 1, 2, 4... tareas) y usa la que menos habría gastado. Si nada encaja, lee grupos hasta el primero roto y pasa a las preguntas universales.
Preguntas medias por secuencia de 50 tareas, 40 semillas nuevas por familia:

| Familia | H110 | Híbrido anterior | Fijas | Con olvido | Diferencia con el híbrido (IC95) |
|---|---:|---:|---:|---:|---:|
| Cambio de agrupación | 994,9 | 617,6 | 1.350 | **448,0** | -175,7 a -163,5 |
| Cambio cada 10 tareas (familia nueva) | 2.711,3 | 1.205,6 | 1.350 | **715,2** | -511,5 a -469,3 |
| Dos grupos / mezclas | 482,9 | 573,6 | 1.350 | **465,8** | -109,3 a -106,0 |
| Estable | 350,9 | **320,6** | 1.350 | 340,8 | +18,8 a +22,1 |
| Una excepción | 383,2 | **352,9** | 1.350 | 375,7 | +20,8 a +25,2 |
| Aleatorio | 3.200 | 1.350 | 1.350 | 1.350 | 0 |

- En contra: un 6,3 % peor en estable y un 6,5 % peor con una excepción. No cumple mi tope del 5 %.
- La comparación no es del todo igual: el protocolo del autor congela la memoria en la tarea 39 y este agente sigue aprendiendo. El híbrido, dejándole escribir, gasta 567,6 en el cambio: sigue perdiendo por 120.
- Con la memoria congelada, el cambio de método por sí solo baja dos grupos y mezclas de 573,6 a 454,3, y sube el cambio de agrupación de 617,6 a 630,3.
- Tope demostrado para la fase de lectura por grupos: 28 preguntas, una más que las fijas. Cada grupo entero de 4 o más columnas ahorra al menos una pregunta universal (comprobado en todos los tamaños hasta 64) y solo se malgasta la del primer grupo roto. 1.500 casos: peor, 28. El certificado previo va aparte; el peor total visto es 35.
- Incidencia: el disco se llenó y se perdieron tres bloques de "cambio cada 10". Los repetí con el mismo programa (misma huella) y las mismas semillas.

## Comprobado y correcto
- H116, 400 mundos desde `datos/`: 516.013, 349.256, 173.174, 160.506 y 34.555 consultas; 66,4 %, 50,4 % y 7,3 %. Coincide todo.
- H115, 60 mundos de la revisión anterior: 58 certificados, 2.260 preguntas y 267.935 pasos. Repetido igual.
- H120: 30.824.317 (suma) y 28.602.197 (signo) repetidos. La cifra aprendida, 29.339.551, solo la he leído.

## Para PHI CORE
**Ayuda:**
- Elegir memoria repitiendo mentalmente el pasado: no cuesta observaciones y permite olvidar. Encaja en `ajusta` y `repara` del contrato. Exige que cada caso quede resuelto con exactitud; con ruido está sin probar.
- Vigilar cada modelo donde el aprendiz no miró, no solo con más ejemplos iguales.
- Tener una salida universal con coste acotado cuando la estructura aprendida falla.
- Medir modelos certificados, no aciertos: 92,5 % de aciertos con 0 modelos correctos.

**No ayuda:** el orden aprendido de H120, el lenguaje de 39 o 45 símbolos de H118 V2 y el certificado de H116 tal cual, que crece de forma exponencial con los estados que sobran.

No he integrado ninguna pieza en PHI CORE.

## No mirado
- H118 LAB y H118 V2: solo leí los informes y la lista de archivos. No recalculé certificados, agenda, 39/45, coberturas ni caché.
- H108, H109, H111-H114, el teorema de dos fallos de H120 y las pruebas de H116: no repetidos.
- Ningún tiempo de reloj (máquina muy cargada).
- No busqué novedad: sin comprobar.

## Repetir
`a_rival_signo.py CARPETA_H120 salida`; `b_olvida.py CARPETA_H110 agentes/cz_h110_h120 9130000 5 salida familia`; `c_profundo.py CARPETA_H108 D3 913300000 50 salida`; `b_tope.py CARPETA_H110 agentes/cz_h110_h120`; `resumen.py datos resumen.json`. Las carpetas salen de los ZIP.
