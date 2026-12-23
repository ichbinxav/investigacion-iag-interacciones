# H83-H90, H91-H99 (rama intérpretes) y H91-H100 (h100): revisión

El criterio se escribió antes de los ensayos nuevos (`CRITERIO.txt`). `e2_condicionado.py`, `totales.py` (IC de los totales por mundo) y `e3b_lfsr.py` se añadieron después y son análisis exploratorios. Los intervalos son del 95 %, por mundo.

## Lo principal

1. **Las cifras publicadas se repiten.** No he encontrado números falsos. Sí hay rivales flojos y costes sin contar.
2. **El 65,60 % de L\* depende de dos cosas:** un docente que conoce la máquina verdadera y un L\* antiguo como rival. Contando también la tarea inicial, un aprendiz clásico sin memoria hace menos consultas que la reutilización publicada.
3. **Certificados falsos en H98:** con la verdad fuera del catálogo, el 65,9 % de las tareas acaba en un programa falso. Dieciséis lecturas al azar lo bajan al 2,6 %.
4. **Certificados falsos en L\*:** no he encontrado defensa barata general. Con "cerraduras" (acepta solo tras un patrón secreto) falla casi siempre.

## Repetición de lo publicado

| Parte | Resultado |
|---|---|
| H99 autómatas | 1.800 de 1.800 filas idénticas (sin tiempos) |
| H98 consultas activas | 1.440 de 1.440 idénticas |
| H95 estructura | 400 de 400 idénticas |
| H91-H94 secuencias | muestra: 168 de 1.120 filas, todas idénticas |
| H97 unión amplia | muestra: 56 de 280, todas idénticas; `join_final` no se repitió |
| H97 prueba exhaustiva | 10.816 parejas, 2.982 composiciones, 500 negativos: igual |
| H90 planificación | 37.742, 81.066 y 56.732 lecturas: igual |
| H87 y frontiers.py | salida idéntica |
| H90 sensores | consultas idénticas en 30 de 30 semillas con lote 1; tiempos medidos en otro procesador |

Los µs de planificación de H90 no se volvieron a cronometrar; solo se recalculó el resumen desde su CSV.

## H98: cuándo certifica algo falso (960 tareas nuevas, 645 fuera del catálogo)

Dentro del catálogo: 0 falsos en 315 (cota superior aproximada 1 %). Fuera: 65,9 % [62,7; 69,2]. Sobre todas las tareas, 44,3 %; de los programas entregados, el 57,4 % es falso.

| Lecturas extra al azar | Falsos fuera del catálogo | Falsos entre lo aceptado | Lecturas medias por tarea |
|---:|---:|---:|---:|
| 0 | 65,9 % | 57,4 % | 3,5 |
| 4 | 11,9 % | 19,6 % | 5,7 |
| 8 | 5,7 % [3,7; 7,9] | 10,5 % | 7,3 |
| 16 | 2,6 % [1,5; 3,9] | 5,1 % | 10,1 |
| 32 | 1,1 % | 2,2 % | 15,6 |

- Cumple el criterio de defensa barata (hasta 5 % con hasta 16 lecturas).
- El orden importa. Auditar por índice, como hace el código, deja 21,4 % con 16 lecturas. Elegir las entradas más diversas deja 9,0 %. Gana el azar.
- **Rival, catálogo grande** (350.000 aplicaciones, ya pagadas en la adquisición): acierta 59,5 % frente a 32,8 %. Con 16 lecturas extra, falsos entre lo aceptado: 2,6 %, con 16,6 lecturas medias.
- La defensa es estadística. Si solo difiere una entrada de 121, dieciséis lecturas casi siempre la pasan por alto. La certeza total exige leerlo todo.

## H99: L\* con rivales y sin docente omnisciente (180 mundos nuevos)

**Docente exacto, tareas con el mismo grafo.** Pertenencias medias:

| L\* en frío | Reutilización publicada | Árbol en frío (Rivest-Schapire) | Árbol + producto de grafos |
|---:|---:|---:|---:|
| 58,4 | 16,6 | 33,2 | 9,7 |

**Total por mundo (tarea inicial + 6):**

| L\* en frío | Reutilización publicada | Árbol en frío | Árbol + producto de grafos |
|---:|---:|---:|---:|
| 367,6 | 266,8 | 199,8 | 144,3 |

- La reutilización publicada gasta 33,5 % más que el árbol en frío [26,5; 40,8].
- Reutilizar sí sirve con mejor implementación: acumular el producto de los grafos vistos ahorra 27,8 % [25,4; 30,1] sobre el árbol en frío.

**Sin docente exacto.** La equivalencia se comprueba con pruebas de pertenencia.

- Con el W-método y 1 estado de margen, reutilizar cuesta 8,9 % **más** que L\* en frío. Parte se debe a que el método en frío se equivoca y para antes. En las 548 tareas donde todos acertaron, ahorra 7,2 % [5,8; 8,6]. El 65,6 % no sobrevive.
- Con 100 palabras al azar ahorra 37,3 %; con 300, 21,5 %.

**Certificados falsos, reutilización publicada, mismo grafo:**

| Comprobación | Grafos de H99 | Cerraduras de 7 a 10 letras |
|---|---:|---:|
| Docente exacto | 0 % | 0 % |
| W-método, margen 1 | 14,6 % | 100 % |
| W-método, margen 2 | 4,2 % | 100 % |
| 100 palabras al azar | 11,8 % | 62,1 % |
| 300 palabras al azar | 8,3 % | 41,2 % |

- Con el W-método, todos los falsos tenían más estados que hipótesis + margen, como exige el teorema clásico.
- Reutilizar no aumentó los falsos en las tareas del mismo grafo: L\* en frío da 23,1 % y 8,2 % con márgenes 1 y 2.
- **Por qué no hay defensa barata general (demostrado):** si el patrón secreto tiene m letras de un alfabeto de A y todas las respuestas son "no", leer T letras descarta como mucho T patrones. La probabilidad de no verlo es al menos 1 - T/A^m.
- Lo correcto es entregar el certificado con su condición: "vale si la máquina tiene como mucho N estados".

## H100: dos palabras de calibración

- Dos palabras son el mínimo para una regla local cualquiera: demostrado y revisado.
- Para distinguir solo las 30 reglas basta **una**: 22.284 de las 1.048.576 palabras lo consiguen (búsqueda exhaustiva).
- Las dos palabras ven cada patrón una sola vez. No hay redundancia y no pueden notar que la hipótesis falla: 100 % de certificados falsos en los tres tipos de violación probados.

| Verdad fuera de la hipótesis | 0 extra | 1 | 2 | 4 | 8 palabras extra |
|---|---:|---:|---:|---:|---:|
| Regla de 6 bits | 100 % | 10,0 % | 2,2 % | 0,25 % | 0 % |
| Una posición con otra regla | 100 % | 47,6 % | 28,0 % | 12,7 % | 4,8 % |
| Cambia con la paridad global | 100 % | 50,1 % | 27,1 % | 7,3 % | 0,7 % |

Con 4 palabras solo la primera cumple el criterio (5 %); con 8 lo cumplen las tres. Si cada posición puede tener su propia regla, el mínimo exacto es 32 palabras: cada una enseña un patrón por posición, y las 32 de `e3b_lfsr.py` bastan.

H98 de h100 (cinco leyes): una intervención acepta en falso 74 de 338 leyes lineales ajenas (21,9 %). Con dos puntos más, ninguna.

## Tiempos de sensores (Mac ARM muy cargado: valen las razones, no los ns)

- H100, entradas distintas: el programa ahorra 36,1 % frente a la mejor tabla (publicado 24,49 %).
- H100, episodio completo construyendo: 78,3 % (publicado 65,47 % en `episodes`, 72,22 % en `actual`).
- H100, episodio con tablas ya hechas y entradas reaprovechadas: **pierde** 22,3 % frente a la tabla global (publicado: empate). Con once entradas repetidas pierde 31,4 %.
- Rival nuevo, consulta vectorial válida para las 2^32 reglas: 11,25 ns frente a 2,86. El programa gana, pero solo cubre 30 reglas escritas a mano.
- H90 por lotes: -91 % (1), +26 % (16), +75 % (256) y +76 % (4.096), sin la variante AVX2. Mismo signo que lo publicado, menos ventaja.

## H90: planificación

- **Demostrado:** bajo su hipótesis hacen falta al menos n² consultas por acción, porque cada par de valores sin ver admite otra regla. El método gasta entre 0,7 % y 11,1 % más que esa cota: es casi óptimo. "La mitad que uno a uno" se queda corto como descripción.
- Con dependencia de tres coordenadas, avisó en 80 de 100 mundos y falló en silencio en 20. Con 4 estados extra al azar por acción quedan 6; con 16, ninguno (cota superior aproximada 3 %).
- La tabla global sigue ganando en tiempo, como ya decía el autor.

## H91-H97: vocabulario inventado y recombinación

Rival sin memoria: búsqueda bidireccional con prefijos de hasta 4 instrucciones y sufijos de hasta 3. 480 tareas nuevas por régimen.

| Régimen | Bidireccional fría | Unión con memoria | Diferencia |
|---|---:|---:|---:|
| Relacionado | 100 % | 99,79 % | +0,21 [0,00; 0,62] |
| Desplazado | 100 % | 76,46 % | +23,54 [11,67; 36,46] |
| Aleatorio | 100 % | 100 % | 0 |

- El 100 % es obligado: las tareas tienen 6 o 7 instrucciones y 4 + 3 = 7. El rival usa esa longitud máxima.
- Compila unas 16.000 aplicaciones una vez por dominio. La memoria usa 5.000 por mundo y necesita antes un índice de 350.000.
- A favor de la memoria: 2,4 ms por consulta relacionada frente a 14,0, con programas distintos.

## Qué sirve para una IAG

**Sirve:** condición exacta de composición T = Q∘P; descubrir dependencias cerca del mínimo; reutilizar grafos de estados acumulando su producto; unas pocas lecturas al azar antes de confiar; certificados con su hipótesis escrita.

**No sirve como prueba de IAG:** rapidez con 30 funciones escritas a mano; vocabulario inventado, que aquí no resuelve más que la búsqueda bidireccional; ahorro de L\* con docente que ya conoce la respuesta.

## Sin comprobar

- Novedad de cualquiera de estas ideas. L\*, Rivest-Schapire, W-método y De Bruijn son conocidos.
- Tiempos en la máquina x86 original y la variante AVX2.
- Mundos reales: todo es sintético, salvo dígitos y fotos usados como bits.
- El resto de mundos de secuencias y uniones, y `join_final`.
