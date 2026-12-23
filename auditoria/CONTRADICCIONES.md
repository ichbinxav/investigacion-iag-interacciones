# Contradicciones entre auditorías y cómo quedan

23-12-2026. He leído los 39 `INFORME.md` (01 a 06, 08 a 38, 47 y 48) y las 7 comprobaciones. «Ejecutado» es calculado hoy por mí desde los datos. «Leído» es contrastado solo con textos, código o salidas guardadas. No he tocado ningún archivo existente.

## Lo principal

- Casi nunca discrepan las cuentas. Discrepan el rival, el criterio de empate, la muestra o la fecha.
- **Dos cifras cambian al mirar los datos y no estaban resueltas en ninguna parte:** el ahorro de los circuitos con 4 y 5 bits (A1) y los encargos de CIFAR-10H (A2).
- **Las copias «corregidas» de la 15 no se pueden usar tal cual:** conservan cinco afirmaciones que otras partes corrigen (B).
- Queda una pregunta abierta de verdad: la sensibilidad en Qwen a 3 bits (A6).

## A. La misma cifra con dos valores

### A1. Circuitos: cuánto ahorra la tabla exacta frente a un buen Gauss
**Decían:** 06, «el mejor Gauss» queda a +2,46 % con 4 bits y +6,7 % con 5. 09, a +1,96 % con 4 bits. 06, los seis órdenes solos dan 585; 09, dan 579.

**Queda (ejecutado):** usan dos Gauss distintos. La 06 usa el de dos pasadas y la 09 el de Jordan. Un rival justo prueba los dos, y la 06 no lo hizo.

| Exceso sobre el óptimo | Dos pasadas | Jordan | **Los dos** |
|---|---:|---:|---:|
| 4 bits, las 20.160 matrices (óptimo 114.610) | 117.432, +2,46 % | 116.642, +1,77 % | **116.328, +1,50 %** |
| 5 bits, 650 al azar (óptimo 5.241) | 5.603, +6,9 % | 5.530, +5,5 % | **5.492, +4,8 %** |

- El ahorro de la tabla es **1,5 % con 4 bits y cerca del 4,6 % con 5**, no 2,4 y 6,3 %. La cifra de 5 bits es de una muestra pequeña.
- Con 3 bits, ambas partes aciertan: 585 con dos pasadas y 579 con Jordan (salidas de 06 y 09, leídas). El ahorro es cero.
- El 1,96 % de la 09 es Jordan tomando siempre la primera fila útil. Yo probé además la fila más ligera, y por eso baja a 1,77 %.

### A2. CIFAR-10H: 157, 143, 142 o 131 encargos evitados
**Decían:** 16, LII da 157 y está reproducido 100 de 100. 26, con «la forma de LII» salen 143 de media y 131 por identificador. Comprobación 5, 131 no mejora los 142 ya publicados. Sección 59.1, LII «no está reproducido».

**Queda (ejecutado, 12 órdenes, primera ronda del 75 % y bloques de 128):** la diferencia es **el empate**. LII da por decidida una imagen si el empate posible lo gana la clase de número menor. La 26 la deja sin decidir.

| Programa | Empate como LII | Empate sin decidir |
|---|---:|---:|
| El de la 16 | 156,8 | 144,8 |
| El de la 26, órdenes al azar | 156,9 | 145,8 |
| El de la 26, por identificador | 154 | 131 |

- **Vale 157 (6,1 % de 2.571) para la regla de LII.** Los 131 y 143 son de una regla más estricta. La frase «no está reproducido» de 59.1 cae.
- La comprobación 5 acierta en que 131 no mejora 142, pero 142 tampoco es el techo. El 203 de LV es una sola ejecución favorable (16, leído).
- La regla de certeza sí pasa el límite del 3 % que se había fijado. Sigue ahorrando mucho menos que parar por ventaja, que gasta alrededor de un 73 % menos a igual calidad (26 y comprobación 5).

### A3. E frente al contexto completo: 943/1.302, 945/1.304 o 968/1.334
**Decían:** 22, 38 y sección 23.1, por ese orden. La comprobación 4 usa las cifras de la 22 y la 7 cita las de 23.1.

**Queda (leído en los dos programas y sus salidas):** son tres definiciones de «contiene». La 22 exige que un «sí» o «no» sea la primera palabra; la 38 lo acepta en cualquier sitio; la 23.1 busca letras seguidas y admite trozos de palabra. Conviene citar **943 → 1.302 (497 ganadas, 138 perdidas)**, la más estricta. La conclusión es la misma en las tres. Con coincidencia exacta es 116 → 123, sin diferencia demostrada.

### A4. Ahorro de B, E y L: por encima o por debajo del 60 %
**Decían:** 18, B 60,22 %; 22, E 60,598 %. 38, B 58,75 %, E 59,12 % y L 58,66 %.

**Queda (leído):** los dos grupos son correctos. El primero omite la plantilla de chat, unos 29 tokens por pregunta. **Lo que recibe el modelo es lo segundo, y B, E y L no llegan al 60 %.** La nota «la cifra aguanta» de la 18 vale solo para el recuento sin plantilla.

### A5. WeightLab 22 a 2,5 bits: +277, +354 o +389 %
**Queda (cuentas rehechas con las cifras leídas):** no se contradicen, comparan cosas distintas.
- +354 %: 77,45 frente a 17,06 del original, en desarrollo.
- +277 %: 77,45 frente a 20,53 de AWQ, en desarrollo.
- **+276,69 %: 100,59 frente a 26,70 de nuestro control de 4 bits, en examen.** Que coincida con la anterior es casualidad.
- +389 %: 256 posiciones; no usar.

### A6. «`sensitivity` es ruido»
**Decían:** 28, la regla está mal construida y no ordena las matrices (correlación 0,09 y 0,25). 36, a 3 bits mejora en 7 de 8 pares, un −6,6 %. Informe general, es ruido.

**Queda:** las dos medidas son compatibles. En el código (`run_model.py`, leído), activar la sensibilidad pasa dos veces las 4 primeras ventanas de calibración: el interruptor cambia dos cosas. El −6,6 % no se puede atribuir a la sensibilidad.
- «Es ruido» no está demostrado, y «funciona a 3 bits» tampoco.
- **Abierto:** hay que medir en Qwen la regla corregida, sin contar doble. Son 3 artículos y modelos mini.

### A7. WL27 frente a Q5_K en hindi
**Decían:** 29, la derrota se mantiene. 37, deja de estar demostrada.

**Queda (ejecutado):** +0,33 % en ambas. Corrigiendo por 6 idiomas, [+0,03; +0,55] (salida de la 29); por las 18 comparaciones, [−0,01; +0,64]. La sección 61 hace las 18, así que **vale la 37: en hindi no está demostrada**. En español, coreano y árabe sí.

### A8. Tanda v4 de la automejora
**Decían:** 03 y 04, sin topes y con 15,6 s como máximo. Comprobación 1, dos topes y la Memoria de la vida 5 parada en 6 mundos.

**Queda (ejecutado, 12:40):** es cuestión de fecha. Hay dos topes de la Inventora en la vida 5, mundos 90 y 97, con 18,3 y 17,5 s. **La Memoria de la vida 5 ya se ha relanzado: 89 mundos cuando la miré por última vez.** El consejo de relanzarla está cumplido y la tabla de la comprobación 1 habrá que rehacerla con las 6 vidas.

### A9. Falsas alarmas de PHI-152: 8, 13 u 87 por 200.000 pasos
**Queda (leído):** 87 es el lote de la 08 y viene sobre todo de un universo: sin él, 34. Con 440 universos nuevos salen 13. **Usar 13, y no repetir «11 veces más».** El aviso con palanca reduce las falsas de 29 a 13 y de 41 a 6; el «387 a 52» es del lote con rachas.

### A10. BFS sin extrapolar: entre 2,7 y 8,2 veces más, o entre 1,9 y 2,8
**Queda (leído):** vale el segundo rango, medido en tiempo de CPU y con menos carga. El sentido no cambia.

### A11. Filas del vocabulario vistas al calibrar: 35.858 o 40.273
**Queda (leído en `combinado.py` y `repasa.txt`):** son dos calibraciones distintas. `combinado_05B` vio 35.858, pero usa el corte fijo 40.273, igual al número de filas vistas en la campaña anterior. Por eso 4.415 filas no vistas reciben 4 bits. Refuerza el fallo que señala la 35.

## B. Copias «corregidas» que contradicen a otra parte

En `15/IAG_TODO_LO_UTIL_corregido.md` (leído hoy):

| Línea | Dice | Debe decir | Quién lo corrige |
|---|---|---|---|
| 38 | H115 entregó 2 modelos con fallos | Los 4 entregados eran falsos | 13 |
| 50 | H120 ahorra un 7,2 % sin memoria | Retirarlo: ese rival no cobra calcular los 41 candidatos | 13 y comprobación 3 |
| 87 | Con 4 y 5 bits, 2,4 y 6,3 % | 1,5 y cerca de 4,6 % | A1 |
| 88 | 435 frente a 500, un 13 % | 3,6 % frente a un plan fijo que también para | 09 y comprobación 2 |
| 134 | La memoria no compensa por debajo del 20–25 % | Eso es del programa Q22; aprovechando las comprobaciones, 0,86 al 20 % y empate sin repetición | 09 y comprobación 2 |

- `15/INVENTARIO_MATEMATICAS_corregido.md`, líneas 85 y 86, repite los errores de las líneas 87 y 88.
- **Hay dos copias corregidas del teorema**, en 14 y en 27. Las dos ponen bien 12 y 11. **Usar la de la 27**, que además corrige antecedentes y límites.
- `26/TEXTO_59_PROPUESTO.md` debe rehacerse con A2.
- `38/VEREDICTO_HANDOFF_corregido.md` no vale: dice que seis políticas solo se probaron en 8 preguntas (ver C).

## C. Una parte lo da por bueno y otra lo tumba

| Asunto | Choque | Cómo queda |
|---|---|---|
| **H140, dos estímulos** | 14: no encontró un par fijo y propone 250 intervenciones. 15 y comprobación 3: el par existe | **Ejecutado con programa propio: el par fijo da 2.632 firmas para 2.632 reglas.** Cada estímulo solo da 128. La mejora de la 14 sobra: 240 intervenciones bastan |
| **64 estados frente a 4, con escala buena** | 33: sin demostrar en perplejidad. Comprobación 6: demostrado | **Ejecutado: demostrado con compensación.** Examen: −15,0 % a 2 bits, −3,9 y −2,9 % a 3, −0,55 y −0,26 % a 4. En noticias, igual sentido. Sin compensar sigue abierto |
| **BM25 frente al contexto completo** | 23 dice que no mejora y, en el mismo informe, que `bm25_docs` pasa la corrección | **Ejecutado:** `bm25_docs` sí, 119 frente a 91 (+54/−26). `A_bm25`, `A_tfidf`, `B_bm25` y `B_tfidf`, no: de 96 a 101. La frase general de la 23 es falsa |
| **Seis políticas «sin medir»** | 38: solo 8 preguntas. 23 y comprobación 7: hay de 350 a 400 | Leído: están medidas y pierden de 8 a 10 aciertos exactos sin contar wiki:7766. El descarte vale para «cero pérdidas»; también ganan de 10 a 19 |
| **PHI-150 y 153** | 09: «está bien». 08: rival flojo | Leído: las cifras están bien y la conclusión no. Una lista fija iguala a elegir, salvo con ruido en la medida y muchos experimentos |
| **Control de `leyes_nuevas`** | 48: el sesgo es conservador. Comprobación 7: escondía falsas alarmas | Recontado de los 1.620 registros guardados: 0 falsas con dos varas y **26 con una sola**, todas con ruido sesgado. La 48 se equivoca. El 26 depende del código de la comprobación |
| **«No hay ley», dato irrecuperable** | 48: sí. Comprobación 7: se rehace en 1,4 s | Vale la comprobación (leído) |
| **Aviso `ITIMER_PROF` tarde** | 04: un 33–43 %. Comprobación 1: no | **Ejecutado: 8 de 8 a su hora**, con carga de 15 a 20. No lo doy por fallo; con carga superior a 30 no está probado |
| **Huella del códec** | 31, 34 y 35: nunca se selló. Comprobación 6: sí | Comprobado: `CONGELADO_F.sha256` (22-dic, 14:49) tiene la huella de `combinado_05B/lib/codec.py`. Vale para `rondas_05B`; para `combinado_05B` es posterior |
| **Inventario de la 47** | 47: 0 credenciales abiertas. Comprobación 7: abre tres tipos | **Ejecutado el filtro:** no reconoce `credentials.json`, `id_ed25519` ni `cert.p12`. No usarlo donde haya claves |
| **«Nadie consolidó los borrados»** | 47: nadie. Comprobación 7: sí | Comprobado: la tabla está en `ESTADO_resto.md`. La 47 se equivoca |
| **Aviso de edición en `leyes_nuevas`** | 48: no hay. Comprobación 7: línea 12 | Comprobado: está en la línea 12 |
| **Regla de matriz de H90** | 11: 0 % de fallos en silencio. Comprobación 2: del 14 al 92 % según la excepción | Leído: el 0 % vale solo para excepciones que suman una constante |
| **Memoria de H97** | 12: ocupa el triple. Comprobación 2: ahorra | Leído: comparaba texto con binario. Vale la comprobación |
| **Rutas rotas** | 09: 8 programas. Comprobación 2: 9 | Comprobado: 9 archivos con la ruta; uno solo la usa para escribir |

## D. Parecen contradicciones y no lo son

- **WL27 y WL28, el número sumado.** La 29 suma +0,244 o +0,120 a las filas de 4 bits de WL27. La 30 suma 0,04 a las filas Q4_K de WL28. Son filas distintas y no se comparan. El de WL27 mejora los seis idiomas de calibración (29 y comprobación 5). El de WL28 corrige el reparto, no la calidad media.
- **Q22 con un 1 % de ruido:** 17 % (05) y 15 % (comprobación 1) son semillas distintas.
- **H98:** 65,9 y 62,9 % son lotes distintos.
- **EBIC** aparece como mejora en la 08 y en la 09. Es una sola idea; contarla una vez.
- **Rutas temporales borradas** en 31, 32, 34 y 35: una sola causa contada cuatro veces.

## Lo que falta

- **La parte 07 (`phi/memoria_economia`) sigue sin informe.** Tampoco existen carpetas 39 a 46; no sé si estaban asignadas.
- No he buscado contradicciones dentro de las 537 filas de la matriz, ni he repetido lo que marco como «leído».
- El 5 bits de A1 son 650 matrices (semillas 55 y 56). Dos intentos con más matrices no cupieron en el tiempo.
- No he cargado modelos, ni usado la red, ni abierto `phi_core/universos`, OneDrive o los cuatro proyectos excluidos.
- **Límite incumplido:** lancé varias consultas en el mismo envío y alguna pudo coincidir con otra mía. Cada programa tenía un tope de 39 segundos.

## Repetir

Programas en `/private/tmp/claude-501/s/366774785156/scratchpad/contra/` (temporal, puede borrarse). Se lanzan desde RAIZ con `py.sh`:
- A1: `gl.py RAIZ/phi/busqueda_circuitos TROZO 6` (trozos 0 a 5), `t3b.py` con 250 y `t3c.py` con 400.
- A2: `votos.py`, con `agentes/reproducibilidad/rescate/cifar10h/votos.npz`.
- A7: `auditoria/37/errores37.py`. A8: `v4.py`.
- C: `par.py`, `k64.py`, `c23.py` y `prof.py`.
