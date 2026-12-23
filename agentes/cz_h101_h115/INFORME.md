# H101–H107 y H108–H115: intérpretes generados y recursivos

**En una frase:** las cifras publicadas se repiten exactamente. El ahorro del 45,29 % (H107) se debe a comparar con un rival débil: una palabra al azar de 20 bits baja a 1,02 preguntas por tarea, frente a 3,21 del método activo. La prueba ciega aguanta semillas nuevas (58/60) y aguanta quitarle una ventaja de diseño (59/60).

Criterio previo en `CRITERIO.txt`. `a2_longitudes.py` se añadió después de ver A y es exploratorio. Python 3.11 en este Mac; el original usó 3.12 en Linux.

## 1. Repetición
Ejecuté todos los programas con datos publicados (H101 completo; en H108: lab, confirm, memory_lab, robust, protected, unified, external, queue_trials, evaluate_composition, blind, separation, delayed_proof, stress, repair, demo y audit). Los JSON comparados coinciden, quitando los tiempos de reloj. Los 99 programas generados de la prueba ciega son idénticos.

| Resultado | Publicado | Repetido |
|---|---|---|
| H101, 400 máquinas | 400 exactas, 94,40 preguntas | igual |
| H102, reglas raras sin ayuda | 29/200 | igual |
| H105, testigos y biblioteca | 349 y 338 | igual |
| H107, preguntas activo / corto | 3.325 / 6.077 | igual |
| H109 activo | 550/550 certificados, 33.000/33.000 | igual |
| H111 | 120/120; con excepción lejana 0/50 y luego 50/50 con juez | igual |
| H112 | 96 certificados, 24 abstenciones | igual |
| H113 | 10.500/10.500 | igual |
| H114 | 58/80 sin docente, 80/80 con docente | igual |
| H115 prueba ciega | 68 → 99 de 100; 127.842 → 160.563 preguntas | igual |
| H115 palabra secreta | 0/40; reparadas 40/40 si alguien da la palabra | igual |

## 2. Demostraciones revisadas
- **H105.** La prueba es correcta: ninguna cadena de las 13 operaciones de H91 da una función biyectiva y no afín. Comprobé las 13 operaciones por fuerza bruta de n = 3 a 9 (los datos originales solo lo hacían con n = 3).
- **Los 51 casos «sin conclusión» quedan resueltos para ese criterio.** Recorrer cuatro copias de la máquina a la vez decide la afinidad en toda longitud. Los 51 son afines siempre: buscar palabras más largas no daría testigo. Las longitudes mínimas de los otros 349 coinciden con las publicadas. No demuestra que los 51 se puedan escribir en H91.
- **H110.** La cota C2+1 y la fórmula techo(log2 χ)+2 son correctas con respuestas de un bit y una sola ronda corrupta.
- **H115, separación de H101.** Los dos argumentos (89 por prefijo, 10 por retraso) son correctos con el contrato indicado: lectura de izquierda a derecha y salida que no se puede borrar.

## 3. Rivales añadidos

### A. Reutilización (H107): ventaja refutada en preguntas, parcial en bits
| Método, 1.014 tareas | Preguntas por tarea (IC 95 %) | Bits totales |
|---|---:|---:|
| Activo | 3,21 (3,14–3,29) | 8.623 |
| Corto (rival publicado) | 5,91 (5,82–5,99) | 11.560 |
| Azar de 20 bits | 1,02 (1,01–1,04) | 20.720 |
| La misma palabra de 40 bits para todo | 1,00 | 40.560 |

Todos aciertan 1.014/1.014. Con 100 máquinas nuevas (300 tareas): activo 2,44; azar de 20 bits, 1,09. Si se paga por bit, el activo sigue ganando: 25,4 % menos que el rival publicado. En una muestra exploratoria de 338 tareas, 8,57 bits por tarea frente a 11,31 de la mejor longitud al azar probada (8 bits).
Coste total en `reuse.py`: aprender las 100 fuentes cuesta 8.479 preguntas y reutilizarlas 1.458; aprender cada tarea en frío cuesta 71.305. Reutilizar ahorra un 86,1 % contando el aprendizaje, pero la respuesta está siempre entre las 36 opciones.

### B. Reglas raras (H102): una sola palabra larga lo arregla
Una palabra de De Bruijn de 65.551 bits contiene todos los patrones de hasta 16 bits.

| 200 máquinas | Exactas | Preguntas | Bits |
|---|---:|---:|---:|
| Original, semillas publicadas | 29 | 91,2 | 857 |
| Con De Bruijn | 200 | 245,5 | 291.700 |
| Original, semillas nuevas | 33 | 92,4 | 862 |
| Con De Bruijn | 200 | 246,5 | 282.896 |

No necesita juez, pero cuesta unas 340 veces más bits y usa que el patrón tiene como mucho 16. El tamaño se duplica por cada bit de más.

### D. Prueba ciega (H115)
| 60 mundos nuevos, 1–3 controladores | Certificados (IC 95 %) | Aciertos | Preguntas |
|---|---:|---:|---:|
| D1 misma distribución, original | 58 (88,6–99,1 %) | 2.998/3.000 | 2.260 |
| D1 Rivest-Schapire | 58 | 2.998 | 2.100 (−6,4 %; IC −7,8 a −5,0) |
| D1 Rivest-Schapire + 300 pruebas | 60 (94,0–100 %) | 3.000 | 2.697 (+19,1 %) |
| D2 sin ventaja de diseño, original | 59 (91,1–99,7 %) | 2.997/3.000 | 2.360 |
| D2 Rivest-Schapire | 59 | 2.997 | 2.103 (−9,3 %; IC −11,4 a −7,3) |
| D2 Rivest-Schapire + 300 pruebas | 59 | 2.997 | 2.695 (+14,7 %) |

Los porcentajes son la media de los cambios por mundo.
- Mi hipótesis de que D2 bajaría mucho queda **refutada**. Quitar que «a» y «b» caigan siempre en ramas distintas casi no afecta.
- El L* clásico moderno iguala los certificados con algo menos de preguntas. Pocas más: casi todo el gasto es calibrar la memoria y revisar todas las instrucciones.
- **D3, la rama no toca la primera celda (20 mundos):** se abstiene en 16 y entrega modelo en 4. Dos de esos cuatro fallan en los programas finales, sin aviso. No descubre la rama en ninguno.
- **D5, los aciertos engañan:** en los mundos publicados, responder siempre vacío acierta 484, 396, 408 y 392 de cada 1.000 (0, 1, 2 y 3 controladores). Un modelo que ignora los controladores acierta 794, 661 y 616. Hay que mirar modelos certificados, no aciertos.

### E. Palabra secreta: se puede buscar sin docente si es corta
Preguntando de una en una, q preguntas aciertan una palabra al azar de longitud k con probabilidad máxima q/4^k. Con unas 551 preguntas y k = 9 es un 0,21 %: el 0/40 era inevitable con ese modo de preguntar.
Un programa admite muchos argumentos a la vez. Probando 16.384 por programa y partiendo por la mitad:

| Longitud | Mundos | Halladas y reparadas | Preguntas de búsqueda | Pasos de programa |
|---|---:|---:|---:|---:|
| 9 | 10 | 10 | 15–30 | 65.594–557.174 |
| 10 | 6 | 6 | 47–74 | 1.114.298–1.999.142 |

Ventajas que le di: conoce la longitud y la instrucción sospechosa, y esta es «quitar la primera celda». Buscar en las 9 instrucciones costaría hasta unas 9 veces más. El trabajo sigue creciendo como 4^k; con k = 18 no es viable.

### F. Conexiones con un fallo (H110)
El teorema limita la respuesta a un bit, pero el laboratorio deja escribir marcas distintas. Con marcas bastan dos rondas y una tercera si discrepan.

| 3.300 configuraciones nuevas | Correctas | Rondas medias | Máximo | Ejecuciones |
|---|---:|---:|---:|---:|
| Plan de bits | 3.300 | 2,84 | 4 | 38.658 |
| Marcas distintas | 3.300 | 2,55 | 3 | 34.134 |

Además no necesita las 39 configuraciones previas (47.424 ejecuciones aquí; 7.410 en el ensayo publicado). El teorema sigue bien; no era la mejor herramienta para ese simulador.

## 4. Trampas buscadas
- **Fuga de información:** no encontré ninguna en la prueba ciega. El juez se usa después y se comprueba que las preguntas no incluyen los programas finales.
- **Rival débil:** sí, en H107 (palabras cortas) y en H101 (la referencia de un estado falla 400/400 por construcción).
- **Contabilidad:** una «pregunta» puede ser un programa largo. En D1 el original usa 2.260 preguntas y 267.935 pasos por mundo. A, B y E muestran que contar preguntas o pasos cambia quién gana.
- **Generalidad:** los simuladores usan las mismas familias que el aprendiz sabe representar. Los informes del autor lo reconocen. El certificado necesita ver el simulador por dentro.
- **Congelación:** las huellas cubren 3 archivos, no todas las dependencias.

## 5. Para una IAG
**Útil:** aprender una instrucción por preguntas y guardarla como programa exacto; elegir entre varias formas de intérprete; abstenerse (16/20 en D3); buscar contraejemplos y generalizar la reparación desde uno.
**No demostrado:** inventar una forma de cómputo que el diseñador no haya puesto; saber cuándo se equivoca sin juez; funcionar con programas ajenos.
**Siguiente paso sugerido (idea):** medir siempre preguntas y pasos, y usar palabras largas y pruebas en grupo para revisar instrucciones, que es donde se va el gasto.

Novedad: sin comprobar.

## Archivos
`a_reutilizacion.py`, `a2_longitudes.py`, `b_raras.py`, `c_afines.py`, `d_ciega.py`, `resumen_d.py`, `e_secreta.py`, `f_marcas.py`, sus `.json` y `repeticion_h108.txt`.
