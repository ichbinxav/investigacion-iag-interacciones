# Revisión de H110, H118 LAB, H120 y H118 V2

Todo lo que repetí en recuentos salió igual que lo publicado. Lo que cambia es la lectura: en tres de los cuatro bloques hay un rival clásico sin memoria que gana en parte o en todo. El criterio se escribió antes de medir (CRITERIO.txt); los dos añadidos posteriores están fechados allí. Máquina: Apple M5, sin AVX-512, compartida y con carga media de unos 40. Los tiempos son orientativos; los recuentos son exactos.

## 1. H110: recuperar matrices ocultas de 16 × 64 con conteos

**Repetición.** 432 de 432 secuencias dan las mismas consultas que replication.csv. También coinciden theorem.txt, minimax.txt y transfer.txt.

**Rival nuevo.** Una pesada clásica (Lindström, Cantor-Mills) usa 27 preguntas fijas y recupera cualquier matriz binaria de 64 columnas, sin memoria. Descifró bien 48.000 filas al azar y todas las matrices de la prueba. El control "directo" del autor usa 64, así que era débil.

Consultas medias por secuencia, 40 semillas nuevas por familia (9110000 a 9110039):

| Familia | Agente, 50 tareas | Lindström, 50 | Híbrido, 50 | Agente, 11 finales | Lindström, 11 | Híbrido, 11 |
|---|---:|---:|---:|---:|---:|---:|
| Estable | 351,0 | 1.350 | 320,6 | 55,0 | 297 | 55,0 |
| Una excepción | 383,0 | 1.350 | 352,6 | 87,1 | 297 | 87,1 |
| Dos grupos | 483,0 | 1.350 | 573,6 | 187,0 | 297 | 308,0 |
| Mezclas | 483,0 | 1.350 | 573,6 | 187,0 | 297 | 308,0 |
| Cambio de agrupación | 991,9 | 1.350 | 617,6 | 695,9 | 297 | 352,0 |
| Aleatorio | 3.200 | 1.350 | 1.350 | 704 | 297 | 297 |

- Aprender gana de verdad cuando los grupos se repiten: 999 consultas menos en el caso estable (IC95 % de 994 a 1.004).
- Aprender pierde en las tareas finales tras cambiar la agrupación: 399 consultas más (IC95 % de 395 a 403). En matrices al azar pierde siempre: 1.850 más en total.
- El híbrido (certificado de grupos y, si falla, las 27 preguntas) gastó 32 por tarea en el cambio de agrupación (no he demostrado un tope). Baja un 38 % en el cambio y un 58 % en el azar. Empeora un 19 % en dos grupos y mezclas.
- En imágenes reales el agente gastó 704, 704 y 639. Las 27 preguntas darían 297 en los tres casos, porque sirven para cualquier matriz.

**Prueba revisada.** Q₁ = C₂ + 1 y el corolario del número de colores son correctos en su modelo. También lo es que hacen falta 5 preguntas para certificar 16 grupos distintos.

**No repetido.** Los tiempos de geometry.py y blas.py. El propio autor cuenta que al añadir BLAS dejó de ganar Fourier.

## 2. H120: orden de búsqueda aprendido

**Repetición.** Recuentos idénticos: 30.824.317 (orden por suma) y 29.339.551 (aprendido), un 4,82 % menos. Con el prefijo cobrado, 30.234.144, un 1,91 % menos. El teorema de dos fallos es correcto; se repitieron sus 230 comparaciones y la tabla rounds.csv.

**Datos nuevos.** En 6.350 teselas de canales rojo y azul con la rejilla corrida 8 píxeles, el ahorro es del 4,83 %. La transferencia se mantiene. Son las mismas tres fotos, así que no es una prueba independiente del todo.

| Método | Evaluaciones publicadas | Ahorro | Evaluaciones nuevas | Ahorro |
|---|---:|---:|---:|---:|
| Orden por suma | 30.824.317 | 0 | 46.239.264 | 0 |
| Primero el mejor, sin memoria | 30.661.789 | 0,53 % | 45.953.399 | 0,62 % |
| Aprendido en otros dominios | 29.339.551 | 4,82 % | 44.004.282 | 4,83 % |
| Error estimado con signo, sin memoria | 28.602.197 | **7,21 %** | 42.609.837 | **7,85 %** |

- El rival de primero el mejor no basta: el orden aprendido le gana.
- El rival con signo sí gana. Usa solo los cuatro errores que H120 ya ha pagado: H120 guarda su tamaño y tira el signo. Este rival se añadió después de ver los tres anteriores y antes de medirlo. Preparar el orden no se cuenta en ninguno de los dos.
- En tiempo, calcular los 45 predictores enteros con bucles vectorizados, sin podar nada, tarda 23,1 ms. El orden por suma tarda 434 ms y el aprendido 1.589 ms (suma de mínimos por fuente; con medianas, 111, 664 y 1.844 ms). Ahorrar evaluaciones aquí no ahorra tiempo.
- El autor ya había visto algo parecido en H118 LAB: 146,74 ms frente a 6,77 ms con un núcleo fijo optimizado.

## 3. H118 LAB

- **Certificados.** El verificador acepta 7.020 familias, 10.767 planes y 993 con repetición. Con programación entera propia revisé 726 familias (todas las de hasta 4 canales y 600 de 5): 4.356 costes, ninguno distinto, y la fracción óptima coincide siempre. "Contar canales con repetición" equivale al problema dual de programación lineal; es una técnica conocida.
- **Agenda de preguntas.** Sale el mismo diario, con 6 mediciones. El control publicado (mediana 19) podía elegir casos que ya no distinguían nada. Un azar justo, solo con casos útiles, tiene mediana 10 y rango de 7 a 14 en 400 semillas. La ventaja real es de 10 a 6, no de 19 a 6. Ninguna de las 400 llegó a 6. Además, 6 es el mínimo posible incluso sabiendo la respuesta (3 por instrumento).
- **Sensores con fallos.** En 4.000 episodios nuevos ningún método falló. Rondas medias: lista fija 14,00; mayoría con parada 11,52; regla aplazada 8,68; mundos compatibles 8,30; mundos sin plan inicial 8,24. La regla del agente gasta 0,38 rondas más que mundos compatibles (IC95 % de 0,36 a 0,40). El autor ya la rechazó. Con muchos canales, mundos compatibles crece como 2 elevado a los canales y la regla no.

## 4. H118 V2

**Tamaños 39 y 45: confirmados.** Un programa propio, escrito desde el enunciado, minimiza el autómata (20 y 23 estados) y cierra sus transformaciones: 39 y 45. Todos los pares se separan con contextos cortos.

**Rival en sondeos.** L* clásico más el cierre del monoide, que no necesita preguntar. En vez de profesor usa 1.000 palabras al azar por comprobación:

| Sistema | algebra.py | lenguaje.py | L*, mediana y rango | Exactos |
|---|---:|---:|---:|---:|
| Campo | 6.059 | 14.783 | 895,5 (829 a 1.171) | 100/100 |
| Esquina | 8.401 | 15.359 | 907,5 (856 a 1.004) | 100/100 |

- L* necesita entre 7 y 9 veces menos sondeos que algebra.py. Con 100 palabras por comprobación acierta 79 y 94 de 100: sin auditor no hay garantía. El método del autor tampoco la da.
- algebra.py depende de su límite de 6 símbolos. Con 5 falla en "esquina" y con 6 falla en una mayoría de 7 posiciones; con 7 la resuelve (139 símbolos, 124.949 sondeos). El fallo es un error visible, no un resultado falso.
- Los 40 disparadores raros fallaron 40 de 40, como decía el autor.

**Once coberturas: confirmadas.** Con programación entera, 165 costes (r de 1 a 2q+1) y ninguno distinto. Las 77 alteraciones se rechazan. En Irregular_8B, C₁₅ = 31 y C₁₆ = 34; el redondeo daría 33. El argumento de periodicidad del verificador es correcto y cubre todo r. Las familias se eligieron por fallar, así que no dicen con qué frecuencia falla la regla.

**Caché completa: 20 de 21 en su máquina, no en esta.** Los CSV del autor dan 20/21 y 24,48 % en la carga original, y 20/21 y 16,95 % con entradas nuevas. La segunda ejecución da 20/21 y 21/21. No es azar (prueba de signos, p ≈ 0,00001). Pero:

| En esta máquina, 21 pares | Reloj, original | Reloj, nuevas | CPU, original | CPU, nuevas |
|---|---:|---:|---:|---:|
| El agente gana a la mejor caché | 7/21 | 5/21 | 0/21 | 1/21 |
| La fórmula directa gana al agente | 20/21 | 20/21 | 19/21 | 21/21 |
| La fórmula directa gana a la mejor caché | 15/21 | 16/21 | 17/21 | 20/21 |

- No se cumple el criterio (16 de 21). La ventaja publicada no se traslada a este equipo. Lo más probable es que se deba a que aquí no hay AVX-512 y el código usa la ruta escalar, pero no lo he aislado.
- Las seis familias tienen periodos 1, 2 o 4. La fórmula techo(r·p/q), con el mismo certificado y el mismo coste de preparación, tarda 3,0 ms de CPU frente a 5,5 del agente y 4,0 de la mejor caché. Aprender el lenguaje de símbolos no aporta velocidad: basta el certificado.
- En la tabla de 128 MiB el agente ganó 9/9 (cifra publicada, no repetida), pero el especialista ganó al agente en las cuatro cargas.

**Imágenes (publicado, no repetido).** 208.783 bytes frente a 206.839 del mejor control: pierde.

## 5. Qué sirve para una IAG

- **Sirve:** aprender una estructura, comprobarla barato en cada caso nuevo y tener una salida universal si falla. El híbrido de H110 lo muestra. Falta que decida cuándo usar grupos.
- **Sirve:** elegir el experimento que más teorías descarta. Baja de 10 a 6, el mínimo posible. Es selección clásica de experimentos, con las teorías dadas por una persona y la función C incluida.
- **Sirve:** exigir certificado y rechazar lo que no compensa. El laboratorio rechaza sus propias propuestas.
- **No sirve como prueba de IAG:** el orden aprendido de H120 y el lenguaje de 39 o 45 símbolos. Métodos conocidos hacen lo mismo con menos.
- **Sin comprobar:** si algo de esto es nuevo en el mundo.

## 6. Trampas buscadas

- Fuga de información: no encontré. H120 excluye el dominio entero del destino.
- Rival débil: sí, en H110 (directo de 64), en la agenda (azar con casos inútiles) y en H120 (tiempo sin vectorizar).
- Semillas: 24 seguidas por familia en H110; no hay señal de selección. Las familias irregulares sí se eligieron, y el autor lo dice.
- Costes omitidos: el 4,82 % de H120 no cobra adquirir la memoria; el autor lo dice y da el 1,91 % aparte.

## Archivos

h110_rivales, h120_rivales, h120_signo, lab_rivales, v2_monoide_lstar, v2_limite_y_coberturas y v2_cache: programa y resultado de cada prueba. v2_cache_cpu.json es la tanda con tiempo de CPU, hecha con v2_cache.py cambiando perf_counter_ns por thread_time_ns.
