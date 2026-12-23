# PHI: memoria, macros, cachés y economía (PHI-01 a 10, 34 a 94, 114 a 120)

23 de diciembre de 2026. De esta zona no hay código original, solo las cifras del documento. Todo lo medido aquí es código nuevo.

## Lo principal

1. **Las cuentas del documento cuadran.** No he encontrado ningún porcentaje ni suma equivocados en esta zona.
2. **Ninguna cifra del documento demuestra ganar a un rival fuerte.** Donde gana, suele ser a repetir la operación una a una. Contra el método conocido, en mis pruebas empata o pierde. La excepción prometedora es el orden adaptativo de preguntas (PHI-92/94): gana al azar y a ordenar solo por la cota, pero no lo he comparado con métodos bayesianos.
3. **En tiempo total**, según el propio documento: mejoran 3 bloques (51-52, 77-78, 117-118), empeoran 3 (74-76, 85-87, 119-120) y el resto no da tiempos.
4. **He podido deducir qué problema había detrás de PHI-41/42, 49, 50, 114-118 y 119.** Las cifras son creíbles, pero algunas solo cuentan «estados × operadores» y no miden inteligencia.
5. **Lo aprovechable** es: qué pregunta hacer primero, guardar comprobaciones que no se usaron para ajustar, y evaluar políticas repitiendo el registro.

Palabras usadas: **exacto** (el problema está determinado y sale lo mismo), **coherente** (sale parecido, con parámetros míos o deducidos), **no comprobable** (falta información).

## Tiempo total según el documento

| PHI | De → a (ms) | Cambio | Resultado |
|---|---|---|---|
| 51-52 macros afines | 405,08 → 377,53 | −6,8 % | mejora poco (−46,9 % de operaciones, pero cada una sale 1,75 veces más cara) |
| 74-76 protegido | 97,15 → 122,18 | +25,8 % | empeora |
| 74-76 compartido | 97,15 → 133,97 | +37,9 % | empeora, con menos evaluaciones que el protegido |
| 77-78 memoria completa | 111,28 → 60,39 | −45,7 % | mejora |
| 77-78 memoria selectiva | 111,28 → 58,64 | −47,3 % | mejora; frente a la completa, −2,9 %: empate |
| 85-87 menos consultas | 265 → 397 | +49,8 % | empeora |
| 86 sumas acumuladas | 265 → 0,661 | 401 veces menos | mejora; es la técnica clásica |
| 117-118 potencia afín | 204,846 → 9,565 | 21,4 veces menos | mejora solo frente a iterar |
| 119-120 potencias, base 4 | 171,43 → 186,54 | +8,8 % | empeora; `pow` tarda 22,34 (8,35 veces menos) |

## Iteraciones sin tiempo: qué dice el recuento

| PHI | Recuento del documento | Lectura |
|---|---|---|
| 03 | 6.360 / 8.007 / 28.259 consultas | si el orden es fijo / algoritmos / inventor, **el inventor cuesta 4,4 veces más**; el orden no está claro |
| 41-42 | instrucciones −33,0 %, expansiones +100 % | empeora la búsqueda |
| 49 | desde cero 1.934.913; memoria 19.188; macros 38.376; selectivo 25.584 | **gana la memoria sola**; las macros la encarecen +100 % y +33 % |
| 50 | instrucciones −34,0 %, más 9.549 comprobaciones | 5,8 comprobaciones por instrucción ahorrada |
| 53-55 | 1.773.497 / 70.058 / 11.006 | −84,3 % frente a detectar ciclos; falta el rival fuerte |
| 56-58 | certificar 30.903, tabla 30.300 | **+2,0 %: cuesta más que mirarlo todo** |
| 65-67 | 1.119 → 556; 856 con aprendizaje | mejora −23,5 %, solo 11 problemas emparentados |
| 68-70 | 29.672 → 71.744, evolucionar 234.848 | **empeora +141,8 %**, y evolucionar cuesta 7,9 veces la base |
| 71-73 | 71.945 / 101.783 / 89.749 | evolucionado +41,5 %; protegido +24,7 % |
| 79-81 | LRU 369.695 → 322.093; aprender 1.528.267 | −12,9 %, pero **hacen falta 32 bloques (513.682 tareas) para amortizar** |
| 82-84 | 4.167.467 → 3.217.644 | −22,8 % aunque descarta el 87,5 % de los criterios: descarta tarde |
| 88-91 | 1.015.333 actualizaciones | ambiguo: es el 99,2 % de 128×8.000 o el 49,6 % de 256×8.000 |
| 92-94 | consultas 400 / 249 / 221 | −44,8 %, sin contar el selector |
| 114-116 | 2.709.030 → 3.234 + 5.304 | −99,7 % frente a iterar |
| 01-02, 04-10, 34-40, 43-48, 59-64 | sin comparación de coste | nada que clasificar |

Cuentas en [01_aritmetica.py](01_aritmetica.py).

## Reconstrucciones

### Macros y mapas (PHI-41/42, 49, 50): coherente, y muy ajustado

Las expansiones son exactamente estados × operadores: 2.790 = 930×3 y 19.188 = 6.396×3. Además 930 = 31·30 y 6.396 = 31·30 + 43·42 + 61·60. Con esos módulos y las operaciones x+1, 2x, 3x, las cifras **no usadas para deducirlos** también encajan:

| Cifra | Documento | Mi cálculo | Desvío |
|---|---|---|---|
| instrucciones, 200 problemas | 1.347 / 903 | 1.366 ± 24 / 898 ± 14 | −0,8 / +0,3 |
| instrucciones, 600 problemas | 4.838 / 3.083 | 4.833 ± 51 / 3.078 ± 27 | +0,1 / +0,2 |
| selectivo (macro 9x) | 3.924 | 3.949 ± 36 | −0,7 |
| desde cero | 1.934.913 | 1.917.900 ± 51.267 | +0,3 |

- En un mundo pequeño que se recorre entero, una macro **nunca** puede ahorrar: añade operadores y los estados son los mismos.
- En búsqueda en árbol compensa solo si longitud nueva/vieja < ln(b)/ln(b+m). Con 3 operadores y 3 macros, 0,613. El documento obtiene 0,637: pierde.
- Rival fuerte: la búsqueda bidireccional cuesta 334 pasos por problema. El mapa compensa desde 6 problemas frente a empezar de cero y desde **57** frente a la bidireccional.
- Mod 7, sobre las 9.435 funciones alcanzables, las macros x+2 y 4x² encarecen la búsqueda un 54 %. Elegir siempre lo mejor ahorraría un 1 %.
- La protección 4:1 cumple su cota de +25 %, pero la paga casi entera (+24,75 % y +24,96 %).

[02_mapas_macros.py](02_mapas_macros.py), [03_mapas_rival.py](03_mapas_rival.py), [13_algebra_y_macros.py](13_algebra_y_macros.py)

### Órbitas (PHI-53 a 55): no comprobable

No constan ni las funciones ni su tamaño. Con parámetros míos, 600 consultas:

| Caso | Detectar ciclo | Grafo una sola vez |
|---|---|---|
| 20 funciones aleatorias, n=101 | 7.870 evaluaciones, 1,7 ms | **1.180, 0,7 ms** |
| 20 permutaciones, n=1.009 | 353.848, 58,7 ms | **19.444, 6,1 ms** |
| 600 cuadráticas, una consulta cada una | 23.190, **4,6 ms** | 23.190, 10,8 ms |

El grafo nunca evalúa más. Si cada función se consulta una sola vez, no ahorra y tarda el doble. [04_orbitas.py](04_orbitas.py)

### Potencias (PHI-51/52 y 114 a 120): coherente

- PHI-114 a 118 encajan con t entre 1.000 y 10.000. PHI-119 encaja con exponentes de hasta 64 bits (93,02 productos; el documento da 93,03).
- 300 potencias afines: iterar 128 ms, composición binaria 0,99 ms, **fórmula cerrada con `pow` 0,43 ms**.
- Exponentes: base 4 usa 86,3 productos; base 8, 85,1; **ventana deslizante, 79,9**. En Python la binaria sigue siendo la más rápida de las escritas a mano.
- `pow` gana entre 1,7 y 3,5 veces en mi prueba, no 8: depende de cómo esté escrito el rival y del módulo.
- Si el módulo es primo y pequeño, reducir antes el exponente (la periodicidad que el propio documento demuestra) baja de 93 a 18 productos con módulo 10.007.
- PHI-51/52: compilar el programa a (a,b) **pierde un 65 % si se usa una vez y gana desde la segunda** (−14 %; −79 % con 10 usos).

[05_potencias.py](05_potencias.py), [06_pow_modulos.py](06_pow_modulos.py), [14_programas_afines.py](14_programas_afines.py)

### Recurrencias (PHI-34/35): exacto, pero es Prony

- Con dos componentes, sin ruido y sabiendo que son dos, 4 observaciones bastan siempre: 200/200. Es un teorema, no un hallazgo.
- **Si no se sabe cuántas hay, 4 observaciones no avisan.** Con 3 componentes reales se acepta «son dos» el 86-99,9 % de las veces. Una observación extra lo baja a 0 %. Con 4 o más componentes queda en torno a 1/p, y cada extra vuelve a dividir.
- Con ruido del 1 % (error al predecir 10 pasos más):

| Observaciones | Prony | Haz de matrices | Mínimos cuadrados no lineales | Acierta cuántas hay |
|---|---|---|---|---|
| 4 | 50 % | 50 % | 13 % | – |
| 16 | 7,3 % | 2,2 % | 1,8 % | 47 % |
| 32 | 7,5 % | 0,55 % | 0,42 % | 85 % |
| 64 | 8,6 % | 0,18 % | 0,15 % | 97 % |

[07_recurrencias.py](07_recurrencias.py)

### Elegir políticas (PHI-82 a 94): coherente

- **PHI-86 es la buena, no PHI-85.** En el mismo lenguaje, las sumas acumuladas ganan unas 100 veces o más (34 → 0,34 ms en Python; 2,1 → 0,02 ms en numpy). La ventaja no venía solo de vectorizar.
- **PHI-92/94:** mi certificado adaptativo usa de 181 a 330 consultas de 400, según lo ajustada que sea la cota. Contándolo todo hace unas 20 veces más operaciones que el exhaustivo. Compensa si cada consulta cuesta más de 0,05-0,23 ms (hasta 1,1 ms si las políticas no tienen estructura de umbral, donde además solo ahorra del 5 al 26 % de las consultas).
- El certificado asegura el ganador de entrenamiento. En problemas nuevos apenas aporta:

| Método | Consultas | Pérdida en problemas nuevos |
|---|---|---|
| leer todo | 400 | 9,0 % ± 0,6 |
| certificado completo | 272 | 9,0 % ± 0,6 |
| **mismo orden, parado antes** | **100** | **9,9 % ± 0,7** |
| al azar | 100 | 14,6 % ± 0,9 |

- **PHI-82/84:** la poda exacta ahorra del 4 al 28 % según lo distintos que sean los criterios. El halving sucesivo (empezando con 200 tareas) ahorra del 86 al 88 % y su elegido cuesta de media de 0,05 a 0,47 % más, pero solo acierta el ganador exacto del 47 al 90 % de las veces.

[08_politicas.py](08_politicas.py), [09_certificado.py](09_certificado.py), [10_descarte_criterios.py](10_descarte_criterios.py)

### Memorias (PHI-77 a 81): coherente

8.091 = 40 + 8.051 sugiere 40 tareas calientes con la mitad de las peticiones y el resto sin repetir: el caso ideal para una memoria de 40. Cálculos necesarios en 16.000 tareas:

| Memoria | Caso ideal | Reparto Zipf | El grupo caliente cambia |
|---|---|---|---|
| completa | 8.002 | **5.845** | **8.282** |
| selectiva aprendida, 40 | 8.002 | 11.433 | **15.025** |
| LRU, 40 | 12.486 | 13.644 | 12.514 |
| LFU, 40 | 8.294 | 11.899 | 15.081 |
| guardar a la 2.ª vez + LRU, 40 (más 400 claves) | 8.042 | 12.286 | 8.602 |
| Belady, mínimo posible con 40 | 8.002 | 10.604 | 8.282 |

La selectiva ahorra memoria, no tiempo, y se hunde si cambia el grupo caliente.

PHI-79/81: GreedyDual (frecuencia × coste, **sin aprender nada**) ahorra 24,1 % frente a LRU; elegir entre 16 criterios ahorra 27,6 %. Con deriva gana GreedyDual (14,0 % contra 11,7 %). El aprendizaje caro se evita: se guarda el registro una vez y se simulan los 16 criterios sobre él (unos 0,5 s de mi máquina, cero tareas repetidas). Con deriva me salen 32,0 bloques para amortizar, como al documento; es casualidad.

[11_caches.py](11_caches.py), [12_criterios_cache.py](12_criterios_cache.py)

### Álgebra (PHI-59 a 64): exacto

42² + 28² = 2.548. Las 28 «lógicas» encajan con 24 permutaciones de 4 puntos + 4 constantes: conjunto cerrado y 3 coordenadas mínimas. **La tabla de decodificación no hace falta:** el cuarto valor es el XOR de los otros tres. Las 625 + 16 composiciones cumplen la fórmula. Las 7.873 firmas no se pueden comprobar.

## Qué sirve para un agente que pregunta poco

| Pieza | Cuándo usarla |
|---|---|
| Preguntar primero donde más discrepan las opciones vivas × cuánto puede importar, y parar pronto | cada respuesta informa a todas las opciones, hay cota de la diferencia y preguntar cuesta más de ~0,2 ms |
| Reservar observaciones que no se usaron para ajustar | siempre; si se gastaron todas en ajustar, no hay motivo para fiarse |
| Evaluar políticas repitiendo el registro | si la política no cambia los resultados ni el orden de las tareas |
| Mapa completo de un mundo pequeño y cerrado | desde ~6 problemas (57 si hay buena búsqueda bidireccional) |
| Compilar o guardar a la segunda vez | si hay repeticiones; resiste cambios mejor que una lista aprendida |
| Halving para descartar pronto | si basta con quedar cerca del mejor |

Las macros no entran en la lista: en estos problemas encarecen la búsqueda.

## Límites

- Datos sintéticos míos en órbitas, recurrencias, políticas y memorias. Los umbrales pueden cambiar con otros datos.
- Los módulos y rangos deducidos son la explicación más simple que encaja, no una confirmación.
- El Mac estaba ocupado: los milisegundos bailan hasta 3-4 veces entre ejecuciones; las proporciones, bastante menos. Medianas con métodos intercalados.
- No he medido memoria en bytes ni energía. Sin reconstruir: PHI-01 a 10, 36 a 40, 43 a 48, 65 a 67 y 88 a 91.
- Cifras completas en los archivos `salida_*.txt`.
