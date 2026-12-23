# Comprobación 6: auditorías 31 a 36

23-12-2026. He intentado tumbar cada fallo grave o medio y cada mejora. No he tocado ningún archivo existente. Lo leve, solo por muestreo.

## En resumen

- **Los números de los seis auditores son reales.** Repetí 14 de sus programas de análisis: 13 dan una salida idéntica byte a byte a la guardada, y el otro (`estadistica.py`, 32) no tenía salida guardada, pero da sus cifras. Las medidas de matrices que repetí también coinciden.
- **Hay un error importante en el 33.** Dice que no está demostrado en perplejidad que 64 estados ganen a 4 cuando ambos parten de una buena escala. **Con compensación, sí está medido**, y ganan (tabla de abajo).
- **La huella del códec sí se selló.** El 31 dice que nada demuestra qué copia se usó; el 34, que nunca se selló. Hay un sello de esa misma ruta hecho en plena ejecución de `rondas_05B`.
- **Ninguna mejora está medida en perplejidad o KL**, salvo las que solo reanalizan pérdidas ya guardadas. La que más promete es quitar la escala por grupo (34).
- Ningún auditor puso fallos «graves», y no he encontrado motivo para subir ninguno.

## Lo que se cae o cambia

### 33: «64 estados con escala buena, sin demostrar en perplejidad»

Falso para el códec compensado, que es el que se usa. Las pérdidas están en `compensacion_05B/textos_nuevos` desde el 22-dic, y la sección 70 de la auditoría general lo cuenta. Recalculado por mí: 180 artículos y 90 noticias, mismos bytes en cada pareja, `comps` (64 estados) frente a `compn` (4), los dos compensados y sin la escala por columna que estorbaba.

| Bits, calibración | Artículos | Noticias |
|---|---:|---:|
| 2, inglés | −14,97 % [−16,27; −13,66] | −14,41 % [−16,43; −12,28] |
| 3, inglés | −3,91 % [−4,58; −3,21] | −4,82 % [−5,72; −3,93] |
| 3, tres idiomas | −2,85 % [−3,26; −2,46] | −2,14 % [−2,78; −1,46] |
| 4, inglés | −0,55 % [−0,88; −0,22] | −0,73 % [−1,16; −0,30] |
| 4, tres idiomas | −0,26 % [−0,51; −0,01] | −0,35 % [−0,69; −0,01] |

Sigue sin medirse: 256 estados con escala buena, varios juegos de signos, y 64 frente a 4 con escala buena **sin** compensar (solo un ensayo de 16 ventanas).

### 31 y 34: «nada demuestra que sea el códec usado» / «nunca se selló»

`compensacion_05B/textos_nuevos/CONGELADO_F.sha256` (22-dic, 14:49:50) guarda la huella de `.../042050857586/scratchpad/cabeza/lib/codec.py`, la ruta exacta que carga `rondas_05B/comun.py`. `rondas_05B` midió de 13:25 a 15:32. La huella (`b9dd176d…`) es la de las dos copias que quedan. También sella `weights.py`. `libwl22.so` tiene huella en `combinado_05B/SHA256SUMS.despues` (12:43).

Es un indicio fuerte, no una prueba absoluta. Sigue siendo cierto que esos archivos faltan en los sellos propios de `rondas_05B` y `exl3_05B`. Para `combinado_05B` (10:42 a 10:59) el sello es posterior: ahí el 35 tiene razón.

### Gravedad rebajada a leve

| Nº | Qué | Por qué |
|---|---|---|
| 32 | «La cifra −60/−13/−3 parte de una escala mala» | Los números (−52,9, −11,1, −2,3 %) son correctos. Pero `INFORME.md` ya trae en su tabla las filas con «escala nueva, sin compensar» y la línea «solo cambiar la regla de escala»: el lector puede verlo. Falta la resta |
| 34 | «Calibración igualada» es una suposición | Lo es, y está declarada dos veces: en el protocolo, en ese mismo apartado, y en la sección 71.3. Es cuestión de título |
| 36 | El reparto por frecuencia no estaba preinscrito | El preregistro sí anuncia «cabeza protegida (filas frecuentes con más bits)» a 3 bits de media y elegida en dev. Lo nuevo es ordenar por cuentas y el escalón de 6 bits. No encontré ningún texto que lo presente como preinscrito |
| 36 | El examen se abrió antes de cerrar la selección | Cierto (25 de 32 máscaras a 3 bits; 0 a 3,25 y 3,5). No toca el número principal: 2,5 y 4 bits estaban completos |
| 36 | El test de WikiText está gastado (99,9 %) | Cierto, pero es un límite para el futuro, no un defecto de lo publicado |

## Fallos confirmados

| Nº | Gravedad | Qué | Comprobación |
|---|---|---|---|
| 31 | media | «Las prioridades solo cambian donde se tocan los bits» no se sostiene: la ronda 3 cambió `L12.attn`, ni tocado ni contiguo | `cierre.py` repetido; cambios de cada ronda leídos en `historia.json`. Vale poco: 0,45 % y 0,16 % en validación |
| 31 | media | La diferencia entre suma y efecto real es falta de aditividad, no ruido de muestreo (0,056 de 0,196) | `comprueba.py` repetido. **Reserva:** solo está visto en las ventanas donde se eligieron los grupos; en otras 24 la suma acierta. No probado como regla general |
| 31, 32, 34, 35 | media | No se pueden volver a ejecutar: rutas a una carpeta temporal borrada (43 programas en `compensacion_05B`) | `ls`, `grep`, `shasum -c`. **Es una sola causa contada cuatro veces** |
| 32 | media | El GPTQ propio era flojo: sin reajuste de escala | Repetido en `o_proj` 0 (−7,7 %) y medido en tres matrices nuevas: `k_proj` 0 −4,0 %, `v_proj` 0 −2,1 %, `o_proj` 6 −2,4 %. No explica nuestra ventaja. La sección 68 ya decía «el rival de 4 bits era flojo» |
| 33 | media | La mejora de `vectores_05B` se midió contra un códec con mala escala, y su informe no lo dice | `cruza.py` repetido: 64 estados con escala vieja empatan con 4 con escala buena (+3,2 % y +0,4 %) |
| 33 | media | El intervalo no cubre lo que varía al cuantizar | Dos ejecuciones del mismo códec: −1,37 % [−1,9; −0,8]. **Matiz:** cambian los textos de calibración y el aparato, no los signos |
| 33 | media | Tablas de 256 estados a medio aprender | `gauss.py`, líneas 19-20, y mejora repetida con otro ruido |
| 35 | media | El corte de 3 a 2 bits lo decide el identificador: en chino, el 3,41 % de las palabras cae a 2 bits | `repasa.py` y `empates.py` repetidos. **Matiz:** el identificador no es arbitrario. Al azar saldría peor de media (2,25 % frente a 1,63 %); a quien perjudica es al chino |
| 35 | media | El examen de `intercambios_05B` son 10 artículos | `articulos.py` repetido. La conclusión aguanta: mejoran 10 de 10 |
| 36 | media | Intervalos demasiado estrechos por tratar ventanas como independientes | `verifica.py` repetido y, con otro método (un voto por artículo): 2,5 frente a 4 bits, +284 % [+267; +302]; 4 bits frente al original, +17,4 % [+15,4; +19,5] |
| 36 | media | «`sensitivity` es ruido» no vale a 3 bits | Con un voto por artículo mejora en 8 de 8 pares, y en 7 de ellos en los tres artículos (−6,5 a −6,7 %). Son solo 3 artículos |

**Leves, muestreo.** Confirmados: intervalo mal copiado en la sección 71 (34); KL de EXL3 1,5 veces la de su ficha (34); falta `captura.py` (33); mediana −6,4 % (33); memoria residente de 2,1 a 2,8 GB (33); `KeyError: 4.35` (36); etiqueta equivocada en `potencia.py` (36); la mejora se queda en el 78 % fuera de la elección (35); ronda 5 con z = −2,1 (31). **Matiz al 36:** el programa de análisis y el que cuenta las frecuencias no están perdidos: están en `agentes/reproducibilidad/rescate/cabeza/` (`analiza.py`, `freq_cal.py`, `cfg_prot.json`). El resto de leves no lo he mirado.

## Mejoras

| Nº | Mejora | Antes y después, medido por mí | Veredicto |
|---|---|---|---|
| 34 | Quitar la escala por grupo | Capas que él no miró, 128 filas: `gate` 6 a 3 bits, error +2,7 % con 0,107 bits menos; `down` 17 a 4 bits, +3,1 % con 0,122 menos. A igual tamaño, 0,887 y 0,873 | **Aguanta en error.** Falta KL |
| 34 | La excepción de `o_proj` | Capa 6 a 3 bits: +13,3 % sin escala, +5,3 % con 2 bits por grupo. Capa 17 a 4 bits: +8,5 % y +4,5 % | **Hay que usar 2 bits en todos los `o_proj`**, como ya supone su cuenta de bytes. Su texto solo da la capa 23, pero sus datos de la capa 0 a 3 bits también lo piden: 1,025 a igual tamaño sin escala |
| 33 | Tabla de 256 estados a 3 bits | Ruido nuevo: 0,018510 → 0,017918 (−3,2 %). Pesos, con signos nuevos y escala buena: `gate` 0 −3,8 ± 0,5; `up` 23 −3,0 ± 0,9; `o` 23 −2,1 ± 1,2; `q` 0 +1,2 ± 4,6 | **Aguanta**, unos 2-3 %. No se ve en `q` 0, muy ruidosa con 300 filas |
| 33 | Tabla de 64 estados a 3 bits | Ruido nuevo −1,2 %. Pesos, escala buena: `gate` 0 −1,6 ± 0,4; las otras tres, entre −5,1 y +1,1, dentro del ruido | Aguanta en ruido gaussiano y en `gate`; en el resto, dudosa |
| 32 | Repasos | `o_proj` 0: 0,000927 → 0,000871 (−6,1 %). Nuevo, `o_proj` 6: −2,7 %; `k` y `v` 0: −0,4 y −0,5 % | **Aguanta solo en `o_proj`**, que es el 5 % de los pesos internos |
| 32 | Calibrar con 416 ventanas en vez de 128 | `up` 0: 0,013752 → 0,013329 (−3,1 %). Nuevo, `q` 0: 0,000255 → 0,000251 (cerca de −2 %) | Aguanta en capa 0 |
| 32 | Calibrar `down_proj` con 128 en vez de 64 | 0,002960 → 0,002647 (−10,6 %) | Aguanta, pero no es ganancia: lo publicado ya usa 128 |
| 32 | No subir la amortiguación | −2,6 % en capa 0, +31,8 % en capa 2 | Aguanta como aviso |
| 32 | `prepara.sh` | Con él he vuelto a ejecutar el códec | Aguanta |
| 35 | Desempate por escritura | Chino 3,41 → 0,27 %; inglés 0,99 → 1,87 % | **Es un reparto, no una mejora demostrada.** Mi estimación con el daño por palabra ya medido: −0,5 % de media (chino −1,9, inglés +0,4, español +0,1); noticias −0,8 %. Supone que las palabras que cambian de grupo sufren como las que ya estaban |
| 35 | Intervalo por artículo | Repetido, igual | Aguanta |
| 36 | `curva_corregida.py` y `potencia_corregida.py` | El original falla con `KeyError: 4.35`; la copia termina y da 276,6877 % | Aguantan |
| 36 | Predictor del daño de un reparto | Error medio 0,005 en test, máximo 0,0105. Referencia «solo bits medios»: 0,221 | Aguanta. La referencia es muy floja, y se ideó con el test ya visto |
| 31 | Sencillo más una ronda gana al control con el 65 % del gasto | −1,01 % [−1,53; −0,50] en validación | Aguanta como análisis posterior. La ronda se aceptó con esas mismas ventanas |
| 31 | Análisis sin modelo (`base.py`) y textos corregidos | Ejecutado; sus cifras cuadran | Aguantan |

Los resultados negativos de 31 (factor 0,732) y 35 (programación dinámica) también se repiten: no usarlos.

## Qué haría primero

1. **Medir en KL el códec de 64 estados sin escala por grupo**, con 2 bits por grupo en todos los `o_proj`: 134,84 MB a 3 bits frente a 135,28 de EXL3. Con protocolo y textos nuevos. Lo esperable es un empate, no una victoria.
2. Corregir en `vectores_05B` la conclusión, citando la tabla de arriba.
3. Una carpeta única con el códec y sus huellas. Arregla de una vez el fallo repetido en 31, 32, 34 y 35.

## Lo que no he mirado

- No he cargado el modelo entero ni medido perplejidad nueva: las que cito salen de pérdidas guardadas.
- No he repetido `decision.py` (31, tarda más de 40 s; solo leí su salida), `rehace_capa0.py` (32 y 34), `identidad.py`, `traza.py`, `entrena.py` ni `reparto_predicho.py`.
- Del 34, las capas nuevas van sin compensar y con error simple, 128 filas y sin intervalo.
- Mis signos nuevos (33) son 4 por matriz, con 300 filas (600 en `gate`).
- Dos órdenes mías llegaron al tope de 39 s y se cortaron; las repetí con menos filas.
- No he abierto `phi_core/universos`, OneDrive ni nada de los cuatro proyectos excluidos.

## Para repetirlo

- 64 frente a 4 estados: media por idioma de `sellado/comps*.npy` menos `sellado/compn*.npy` en `compensacion_05B/textos_nuevos/{wiki,tres}`, con los grupos de `textos.json`.
- Códec sellado: `grep codec.py compensacion_05B/textos_nuevos/CONGELADO_F.sha256` y `shasum -a 256 combinado_05B/lib/codec.py`.
- Escala corta: `mide_escala.py simple 6 g 3 128 0:0.05`, `simple 17 d 4 128 0:0.05`, `simple 6 o 3 128 0:0.05,2:0.12`, `simple 17 o 4 128 0:0.05,2:0.12`.
- Repasos: `prepara.sh RAIZ TMP` y `AUD32=TMP error_reservado.py RAIZ 6 32 self_attn.o_proj 3 gptq,gptqLS,4x2`.
