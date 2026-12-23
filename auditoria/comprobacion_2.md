# Comprobación 2: auditores 07 a 12

23‑12‑2026. He intentado refutar cada fallo grave o medio y cada mejora. Lo leve, solo por muestreo.

## Veredicto

- **Los números de los auditores son reales.** Todo lo que he repetido con sus semillas sale igual.
- **Cuatro conclusiones no aguantan** con semillas o casos nuevos:
  1. «Las falsas alarmas de PHI‑152 son 11 veces más»: viene sobre todo de un universo.
  2. La mejora de redes de PHI‑146: contra el programa publicado no gana.
  3. «Fallo en silencio 0 %» del sondeo por matriz de H90: solo con un tipo de excepción.
  4. «La memoria de H97 ocupa el triple»: compara texto con binario.
- **La parte 07 (`phi/memoria_economia`) sigue sin auditar.** Yo tampoco la he mirado.

Mis programas: `/private/tmp/claude-501/s/366774785156/scratchpad/comp2` (carpeta temporal, puede borrarse). «Ejecutado» quiere decir que lo he ejecutado yo.

## 08: phi/dinamica y phi/reconstruido

| Afirmación | Resultado | Prueba |
|---|---|---|
| PHI‑153 usa un rival flojo | **Confirmado; lo bajo a medio** | Ejecutado, 500 universos nuevos (600 a 1099), ruido 1e‑3, tras 2 experimentos: elegir 89,2 %, lista fija 91,4 %, azar 56,4 %. Elegir menos fija: −2,2 ± 2,7. `t08.py`, `j08.py` |
| Falsas alarmas 11 veces más frecuentes | **Descartado como cifra** | Ejecutado, 440 universos nuevos, ruido 1e‑5: 13 por 200.000 pasos, no 87. Con sus propios datos, el intervalo por universos va de 13 a 208; sin el universo 599 queda en 34. Por bloques de 200 universos salen 59, 112, 11, 26 y 3 |
| Casi todas vienen de leyes mal elegidas | **Confirmado (leve)** | Ejecutado: 27 de 29 y 40 de 41 en mis universos; 172 de 182 en los suyos |
| El aviso «no está en la lista» conocía las respuestas | **Confirmado, medio** | Leído: `08_fuera_biblioteca.py`, función `extra` (`p*u`, `r`, tiempo por `p`). Ejecutado: 1 de 40 y 32 de 40 |
| «Empata con una secuencia fija» es falso con ruido en la medida | **Confirmado, medio** | Ejecutado, 1.000 universos nuevos, N=80: +8,5 ± 3,1. Con N=10 pierde: −5,8 ± 4,1 |
| Detectores «igualados» que no lo estaban | **Confirmado; lo bajo a leve** | Leído `res_07.json`: 2,4–2,8 % y 5,4–6,4 %. Ejecutado con semillas nuevas: 12 contra 9. La conclusión no cambia |
| PHI‑146 «ninguna falsa» depende de saber que los coeficientes son ≥ 0,1 | **Descartado como fallo medio** | Ejecutado, 60 observaciones: cualquier corte entre 0,0003 y 0,1 da 0 falsas y 480 de 480. Basta un corte de 3 veces el ruido, y el informe ya declara que hay un corte |

**Matiz sobre PHI‑153.** El auditor resume que «lo que ayuda es salir a un rango amplio, no elegir». No es exacto: el azar usa el mismo rango amplio y se queda en 56–62 %. Lo que ayuda es ir a sitios bien puestos, elegidos sobre la marcha o fijados antes.

**Mejoras**

| Mejora | Resultado | Antes y después, medido por mí |
|---|---|---|
| Aviso con palanca | **Aguanta, con menos ventaja** | 29 → 13 falsas (ruido 1e‑5, 440.000 pasos) y 41 → 6 (1e‑3, 500.000 pasos). Mismas detecciones (940 de 940) y ningún retraso peor |
| BIC que cobra por el número de fórmulas (EBIC) | **Aguanta** | Tras 2 experimentos elegidos: 92,5 → 96,8 % y 89,2 → 95,0 % |
| Redes: marcha atrás y contraste | **Descartada** | Su «antes» (36 falsas) es el original sin su corte. Con el corte publicado, 60 observaciones y tres grupos de semillas: 0 falsas y 480 de 480. La mejora da 3, 2 y 0 falsas. Con 30 observaciones quita falsas (19 → 6), pero pierde 4 conexiones |
| Campo con una sola ley | **Aguanta, algo menos** | Semillas nuevas, 15 fotos: 93 de 100 campos exactos (él, 99) y 10 falsos avisos de 100. Necesita que los nodos compartan ley. El 63 % de «antes» es de nodos, no de campos, y no lo he repetido |
| Aviso general con senos al azar | **Aguanta** | 32 → 40 de 40 en entrada saturada; falsos avisos 2 %. En el seno rápido, 5 de 40 |
| CUSUM recortado con colas pesadas | **Aguanta en ese caso** | Semillas nuevas: retraso 15 → 10, con 5,0 y 5,3 % de falsas. La bajada de falsas a 2,7 % no se repite. Con ruido normal va peor: 9 → 11 |

## 09: matemáticas, refutaciones, informe y PHI_RECOVERY

| Afirmación | Resultado | Prueba |
|---|---|---|
| 435 contra 500 sigue siendo un rival flojo | **Confirmado, medio** | Ejecutado con programa propio (`g09.py`): árbol 4,3574; plan fijo con parada 4,5191 y 4,5887. Ventaja del 3,6 % y del 5,0 % |
| La memoria compensa también por debajo del 20–25 % | **Confirmado, medio** | Ejecutado, semillas 77100 y 77101: al 20 % de repetición, 1,004 el programa Q22 y 0,863 el rival; sin repetición, 1,167 y 1,000 |
| PHI_RECOVERY está atrasado | **Confirmado; lo bajo a leve** | Leído: `INFORME_DE_LO_QUE_FALTA.md` no cita `bloques13`, y los 13 programas existen. Es documentación atrasada, no un error de cálculo |
| Programas con una ruta temporal rota | **Confirmado, medio; son 9, no 8** | `grep -n 'private/tmp' phi/refutar_1/*.py phi/iag_q/*.py`: 5 en refutar_1 y 4 en iag_q. El que falta, `r1_circuitos.py`, solo escribe ahí. Ejecutado: Q14 y Q25 dan FileNotFoundError |
| `monta_recovery.py` borra la carpeta antes de rehacerla | **Confirmado; lo bajo a leve** | Leído, línea 4. Es un riesgo futuro y el comentario avisa de que la carpeta la crea ese programa |

**Mejoras**

- **EBIC con pasos amplios: aguanta.** Ejecutado en 80 mundos nuevos, ruido 1e‑5: 73 → 80 de 80. Es la misma idea que la del auditor 08; no hay que contarla dos veces.
- **Comprobar fuera del rango: aguanta.** Ejecutado con semillas nuevas: ley mala detectada el 0–1,6 % dentro y el 93,5–100 % fuera. `tanh(2x)` se escapa: 2,2 %.
- **Lanzador para las rutas rotas: aguanta en Q14 y Q25.** La salida solo difiere en las líneas de tiempos. No he repetido Q04.
- **Índice al día: aguanta como documento.** Las etiquetas «sale o no la cifra» están escritas a mano en `coherencia.py`. He cotejado cuatro bloques con los resúmenes (53, 68, 88 y 133) y cuadran.

En `coherencia.py`, dos de los tres «NO» (435/500 y Q22) están fijados a mano como `False`. No salen de una comparación automática, aunque las pruebas aparte los respaldan.

## 10: Cognition Zero H65, H66 y H74

| Afirmación | Resultado | Prueba |
|---|---|---|
| El aprendizaje activo no ahorra lecturas frente a la BFS | **Confirmado, medio** | Ejecutado: lee menos en 1 de 30 mapas y en 0 de 30 rejillas; medianas 448 contra 118 y 652 contra 146 |
| Acepta «no hay camino» sin comprobar | **Confirmado, medio** | Leído: `transfer_y_lstar.py`, línea 66. Ejecutado, 3 mundos nuevos de 15×15: 3,3 % → 100 % de aciertos |
| La BFS extrapolada se queda corta entre 2,7 y 8,2 veces | **Confirmado en el sentido, no en el tamaño; leve** | Ejecutado con tiempo de CPU y menos carga (`bfs/p.cpp`, 8 semillas): entre 1,9 y 2,8 veces. Su cifra se tomó con la máquina muy cargada. Los veredictos casi no cambian |

**Mejoras**

- **H65, guardar las ramas: aguanta.** Ejecutado con 30 mundos nuevos: 18,8 % y 23,2 %; con otro generador, 18,7 % y 21,5 % (7 y 8 elementos). Guardando solo la ruta, entre 1,5 y 2,6 %. No he repetido 9 elementos. **Falta una pieza:** el archivo `h66_scan_validated.js` que piden los programas no está en `agentes/cz_h65_h66` ni en los ZIP de H65 y H66; lo suplí con el código de `h65_original.js`.
- **Cociente tolerante: aguanta solo para una excepción suelta.** Rejilla 5×5: 1.600 → 25 clases. En 50 tareas no compensa: preparar cuesta 6,9 ms y la BFS entera 0,19 ms.
- **Activo corregido: aguanta como arreglo, no como ahorro.** Lee 14.057 y la BFS 14.121.
- **Elegir el mínimo por bits y A\*: resultados negativos confirmados.** A\* tarda más en mapas (−165 %) y en rejilla (−72 %).
- **BFS medida entera: sirve como corrección**, pero conviene repetirla con tiempo de CPU.

## 11: Cognition Zero H75 a H90

| Afirmación | Resultado | Prueba |
|---|---|---|
| «Con 16 lecturas no falla ninguno» depende de poner 4 defectos por mundo | **Confirmado; lo bajo a medio** | Ejecutado: 685, 532, 414 y 226 de 1.000. La frase publicada habla de mundos y ahí es cierta; engaña si se lee por acción |
| El sondeo diagonal acepta casi cualquier dependencia | **Confirmado, medio** | Ejecutado con 100 acciones por caso: 100 % de fallo en silencio, contra 0–18 % del publicado |

**Mejoras**

- **Sondeo por matriz, gasto: aguanta.** Exceso 0 / 0 / 2,71 / 3,83 %, con todas las transiciones correctas en 120 mundos publicados y 240 nuevos.
- **Sondeo por matriz, «0 % de fallos en silencio»: no se generaliza.** Solo vale si la excepción suma una constante a una regla de una coordenada. Ejecutado con 300 acciones por caso (`t11.py`):

| Excepción (rango de los tamaños probados) | Publicado | Matriz |
|---|---:|---:|
| Doble puerta que asigna un valor | 79–87 % | 14–25 % |
| Regla de dos coordenadas con puerta en una tercera | 57–71 % | 65–74 % |
| Regla de dos coordenadas con excepción doble | 84–95 % | 75–92 % |
| Triple puerta | 94–95 % | 74–79 % |
| Puerta «una u otra» | 80–90 % | 73–86 % |

- La segunda fila importa: es el caso normal de H90 (reglas de dos coordenadas) y ahí la matriz no protege mejor. Hacen falta lecturas extra al azar y dejar escrita la hipótesis.
- **Dos vueltas para la rama h82: aguanta como mejora parcial.** 126 y 120 lecturas contra 171 y 204; una puerta, 0 % contra 18 %; sumas, 14–16 % contra 0 %.
- **Árbol binario por tramos: aguanta.** Da 4,661 exacto.

## 12: Cognition Zero H91 a H107

| Afirmación | Resultado | Prueba |
|---|---|---|
| H95: contando la biblioteca, la memoria pierde | **Confirmado; lo bajo a medio** | Ejecutado: 135,08 contra 127,87 bytes, −7,21 [−7,51; −6,91]. El README ya declara que la biblioteca cuesta 11,02 bytes y no hace la suma |
| H98: 65,9 % de programas falsos fuera del catálogo | **Confirmado, grave** | Él solo lo leyó. Ejecutado con 30 mundos nuevos de bits: 309 de 491, 62,9 %. Con 16 lecturas al azar queda 1 |
| H99: el 65,60 % depende del docente y del rival | **Confirmado en el rival, medio** | Ejecutado con 36 mundos nuevos: contando la tarea inicial, un árbol clásico sin memoria gasta menos en las tres familias (216/233, 239/270 y 202/239). Lo del docente solo lo he leído |
| H107: el 45,29 % desaparece en preguntas | **Confirmado, medio** | Ejecutado con semillas nuevas, 180 tareas: activo 3,33 preguntas, corto 5,88, azar de 20 bits 1,05. En bits el activo sigue ganando: 1.554 contra 2.033 y 3.780 |
| H99 y H91 son medias de grupos muy distintos | **Confirmado; lo bajo a leve** | Ejecutado `recalcula.py`: 81,2 / 65,4 / 47,9 % y +9,4 / +30,6. El signo no cambia en las tareas relacionadas |
| H97: la memoria ocupa casi el triple que las tablas | **Descartado** | Compara 4.296 bytes de texto JSON con 1.460 en binario. En binario son 178, según su propio programa. Añadiendo a cada tabla su representante y sus variables (11 bits, cálculo) quedan unos 680 bytes: la memoria sí ahorra |
| Partes de `frontiers.py` son comprobaciones de programa | **Confirmado; leve** | Leída la primera mitad, no ejecutada |

**Mejoras**

- **Escritura en medios bytes: aguanta.** Ejecutado: 17,00 → 11,42 bytes en relacionadas; 127,87 → 104,06 por mundo sin memoria; 135,08 → 106,76 con memoria. 800 códigos con vuelta exacta. Con esa escritura la memoria sigue perdiendo 2,70 bytes.
- **Memoria H97 en binario: aguanta, pero incompleta.** 4.296 → 178 bytes, sin las fórmulas ni los datos para volver a cada tabla.
- **Biblioteca H105: aguanta.** Ejecutado: 332 clases y 3 instrucciones que son dos encadenadas.
- **Repetición de `join_final`: no la he repetido.** Es una comprobación, no una mejora.

## Qué ayuda de verdad a PHI CORE

1. Al decidir si algo ha cambiado, descontar la inseguridad de la ley.
2. Penalizar por el número de fórmulas probadas (EBIC).
3. Comprobar fuera del rango ya visto, sabiendo que algo se puede escapar.
4. Tener siempre como rival una lista fija de experimentos bien puestos.
5. Unas lecturas al azar antes de fiarse, y la hipótesis escrita en cada certificado.
6. Comprobar un «no hay camino» antes de aceptarlo.

Nada de esto se ha probado dentro de PHI CORE. Todo es simulación.

## Lo que falta

- **07 entero:** `phi/memoria_economia` no la ha mirado nadie en esta ronda.
- No repetido por mí: `04_henon_campo.py`, la tabla grande de `07_alarmas.py`, 9 elementos en H65, la rejilla 15×15 en el cociente tolerante, `join_final`, H66‑B, y H98 en el dominio de listas.
- Leves sin comprobar: `01_cuentas.py`, PHI‑77, las macros, H82 (15 o 16 operaciones), los sensores de H90, el reloj de H66‑B, los intervalos de la bidireccional y los de H100.
- Reglas: el auditor 09 declara dos órdenes de más de 40 segundos. No he abierto `phi_core/universos` ni OneDrive, y no he tocado ningún archivo existente.
