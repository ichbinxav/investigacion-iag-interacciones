# Auditoría 12: Cognition Zero H91 a H107

**Veredicto.** Las cifras recalculadas coinciden con los datos guardados. Lo que falla es lo que se concluye de algunas. El fallo nuevo más serio está en H95: la memoria de conceptos no ahorra espacio cuando se cuenta la biblioteca. Una escritura más compacta, sin memoria, ocupa menos que la versión publicada con memoria.

El criterio se escribió antes de medir (`CRITERIO.txt`). La prueba de H97 (`memoria_h97.py`) y la de H105 con 2 pasos se añadieron después. Intervalos del 95 %, por mundo salvo que se indique.

## Fallos

### Graves
1. **H95: la memoria pierde al contar la biblioteca.** El README destaca un 17,59 % menos en tareas relacionadas y da la biblioteca aparte (11,02 bytes). Sumando las 4 tareas de cada mundo: sin memoria 127,87 bytes; con memoria y biblioteca 135,08. Pierde 7,21 [6,91; 7,51]. Harían falta unas 3,7 tareas relacionadas por mundo para empatar, y solo hay una. Prueba: `recalcula.txt`, `codec.txt`.
2. **H98, H99 y H107** (hallados por revisiones anteriores; aquí solo leídos):
   - H98 da por bueno un programa falso en el 65,9 % de las tareas fuera del catálogo.
   - El 65,60 % de H99 depende de un docente gratis que conoce la máquina y de un L* antiguo como rival.
   - El 45,29 % de H107 desaparece en preguntas frente a una palabra al azar de 20 bits, aunque se mantiene en bits.

### Medios
3. **H97 de H100: la memoria "consolidada" ocupa más que no consolidar.** `memory.json` tiene 4.296 bytes; las 365 tablas de 32 bits suman 1.460.
4. **H99: el 65,60 % es una media de familias muy distintas.** Aleatoria 81,2 %, modular 65,4 %, patrones 47,9 %. Con grafo nuevo pierde en las tres (entre 2,5 y 3,6 %).
5. **H91: la ventaja sobre el índice grande depende del dominio.** Listas +9,4 puntos [3,8; 15,2]; bits +30,6 [25,1; 36,1]. El +20,06 publicado las mezcla. En tareas desplazadas y aleatorias pierde en los dos dominios.
6. **`frontiers.py`, H91/93/94, H98 y H99:** son comprobaciones de programa, no experimentos. Las respuestas salen de las mismas reglas que el sistema ya tiene, y las aserciones exigen acertar (leído, no medido).

### Leves
7. **H97 `join.py`:** los 100,28 y 32,86 ms son por lote de unas 30 tareas de un mundo, no por consulta (`query_ns` se acumula en el bucle). Por consulta son unos 3,4 y 1,1 ms. El README no lo deja claro.
8. **H100:** los intervalos no agrupaban por regla. Corregido abajo; no cambia ninguna conclusión.

## Mejoras medidas

| Mejora | Antes | Después | Archivo |
|---|---:|---:|---|
| H95 relacionadas, sin memoria (bytes) | 17,00 | 11,42 | `codec_medios_bytes.py` |
| H95 novedosas, sin memoria | 17,00 | 11,28 | igual |
| H95 solapadas, sin memoria | 19,87 | 16,36 | igual |
| H95 aleatorias, sin memoria | 74 | 65 (la tabla sola ocupa 64) | igual |
| H95 total por mundo, sin memoria | 127,87 | 104,06 | igual |
| H95 total por mundo, memoria + biblioteca | 135,08 | 106,76 | igual |
| H97 de H100, 63 representantes (bytes) | 4.296 | 178 | `memoria_h97.py` |

- **H95:** son los mismos programas descubiertos, escritos en medios bytes. Los 800 códigos (400 funciones, con y sin memoria) se decodifican y dan las 512 entradas exactas. Sin memoria, las relacionadas ocupan 2,59 bytes menos [2,43; 2,75] que las publicadas con memoria (14,01).
- Con la escritura nueva la memoria sigue perdiendo 2,70 bytes por mundo [2,47; 2,93]. Empataría con unas 2,6 tareas relacionadas. **La idea sirve solo si el concepto se reutiliza lo bastante.**
- El formato nuevo está hecho para 9 variables y hasta 16 conceptos.
- **H97:** los 178 bytes guardan las tablas, no las fórmulas en texto que también lleva el JSON.

## Lo que aguanta
- **H105, prueba nueva.** Las 338 instrucciones casi no son redundantes. Permitiendo hasta 2 operaciones H91 en flujo delante y detrás quedan 332 clases, y solo 3 son dos de las otras encadenadas. La igualdad se comprueba en toda longitud. No descarta cadenas más largas (`biblioteca_h105.py`, `biblioteca_2pasos.txt`).
- **H97 `join_final`,** que nadie había repetido: 16 de 60 mundos, 80 de 80 filas idénticas sin contar tiempos.
- **H91 y H97:** la ventaja en tareas relacionadas frente al rival del mismo presupuesto se mantiene en los dos dominios.
- **H99, total por mundo:** el 24,96 % se repite [21,8; 28,0]. El autor carga la tarea inicial solo a su método; cargándola a los dos sería un 35,3 %. Siguen en pie los reparos del punto 2.
- **H100, agrupando por las 30 reglas:** 24,49 % [22,5; 26,6], 65,47 % [65,3; 65,7] y 43,22 % [42,6; 43,9]. Gana en las 30 reglas. Con entradas repetidas sigue en empate, como dice el autor.

## Para PHI CORE
**Ayuda**
- Cobrar la memoria: un concepto se guarda si lo que ahorra en las tareas supera lo que ocupa. En `phi_core/nucleo.py` (línea 85) puntúan los bits del modelo; no vi que se cobre el tamaño de la memoria.
- Medir el ahorro de memoria con la mejor escritura disponible. Una mala escritura infla el mérito de la memoria.
- La condición exacta de composición T = Q∘P y la búsqueda de sufijos de H97.
- Instalar operaciones nuevas solo con prueba de que no salen de las anteriores, como en H105.

**No ayuda**
- La velocidad con 30 funciones escritas a mano.
- Usar siempre el vocabulario aprendido: fuera de lo conocido resta. Hay que conservar la búsqueda base, y aun la unión pierde 6,8 puntos en tareas desplazadas.
- Contar preguntas sin poner precio a las equivalencias y a los bits.

## Lo que falta
- No ejecuté el C++ ni medí tiempos; H100 se recalculó desde `episodes.csv` y `actual.csv`. No revisé `pilot`, `final`, `serial` ni `isolated` más allá de sus resúmenes.
- No repetí `frontiers.py`, `sequence.py`, `active.py`, `automata.py`, `structure.py` ni los programas de H101 a H107. Para eso me apoyo en `agentes/cz_h90_h100` y `agentes/cz_h101_h115`.
- Quedan 44 mundos de `join_final` sin repetir.
- Todo es sintético. Novedad sin comprobar.

## Reproducir
`recalcula.py`, `codec_medios_bytes.py` (carpeta extraída de H91_H99), `biblioteca_h105.py` (carpeta H101; el 2 final son los pasos), `memoria_h97.py` (`memory.json`), `h100_grupos.py` (CSV por la entrada) y `compara_join.py`. Las salidas están en los `.txt`.
