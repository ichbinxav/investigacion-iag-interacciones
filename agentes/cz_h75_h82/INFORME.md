# H75–H82: qué se sostiene y qué no

## Resumen
- Las cifras publicadas se repiten. El 68,58 % es correcto, pero solo cuenta las consultas después de haber aprendido las 4 primitivas. Contando ese aprendizaje queda en 18,12 % (ya lo dice el propio README).
- Con un rival que no practica antes y usa el mismo dato que recibe la transferencia (las acciones nuevas salen de un mismo grupo de 4 reglas), la ventaja total se invierte: 22,06 consultas el rival, 24,94 la transferencia con su aprendizaje, 30,06 el frío publicado.
- La identificación bajo demanda gana también en semillas nuevas (15,41 frente a 16,28) y está casi en el óptimo.
- En la rama h82, el sondeo publicado gasta 171 y 204 consultas donde bastan 63 y 60 con las mismas premisas.

## 1. Repetición con las semillas publicadas
| Prueba | Resultado |
|---|---|
| H81, transferencia (200 mundos) | 200/200 filas idénticas: 30,415 / 9,555 / 15,35 |
| H82, desafío (400 operaciones) | 400/400 idénticas: 5,055→4,060 y 6,190→6,225 |
| H77, invariantes | idéntico: 1.848 redirigidas, 317 evitadas, 0 violaciones |
| H80 disperso (4 políticas, 640 ejecuciones) | 636 idénticas; bajo demanda 15,444 aquí, 15,469 publicado |
| H80 denso (4 políticas, 640 ejecuciones) | 619 idénticas; bajo demanda 30,819 aquí, 30,838 publicado |
| Rama h82, stress.py | idéntico: 3.120, 880, 871, 80/80 |

Las 25 diferencias son todas de `lazy_symbolic`: empates que se rompen por el redondeo de `sum()`, distinto entre Python 3.11 y 3.12. Con suma exacta (`fsum`) coinciden 160/160 y 160/160.
No repetido: las otras ocho políticas de H80, y los tiempos de `experiment.py` y `macros.py` de la rama h82.

## 2. H81: el 68,58 %
Semillas nuevas 3100000–3100149, 300 mundos. Consultas medias acumuladas:

| Acciones nuevas | Frío publicado | Transferencia sola | Transferencia + aprendizaje | Rival conjunto (sin práctica) |
|---:|---:|---:|---:|---:|
| 1 | 5,02 | 1,61 | 17,06 | 4,76 |
| 4 | 20,20 | 6,31 | 21,77 | 16,97 |
| 6 | 30,06 | 9,48 | 24,94 | 22,06 |
| 12 | 60,15 | 18,94 | 34,40 | 32,70 |

- Transferencia sola frente a frío: 68,47 % menos [67,61; 69,31]. Con aprendizaje: 17,05 % [15,93; 18,13].
- El aprendizaje previo empieza a pagarse frente al frío a partir de la 5.ª acción. Con 4 o menos, pierde.
- Rival conjunto frente a transferencia con aprendizaje, 6 acciones: −2,88 consultas [−3,34; −2,41], un 11,55 % menos. Sigue por delante con 12 acciones (−1,70 [−2,36; −1,01]).
- A favor de la transferencia: si las primitivas ya se aprendieron por otro motivo, gasta un 57 % menos que el rival conjunto. La memoria sirve cuando su coste ya está pagado.
- De dónde sale el 68 %: la clase pasa de unas 5.900 tablas a 11,6. Solo por contar logaritmos se esperaría un ahorro del 71–73 %; se obtiene 65–71 %. Es el efecto de recibir una clase más pequeña que contiene la respuesta.
- El árbol de decisión óptimo en la clase pequeña daría 9,27 en vez de 9,48: el selector publicado casi no se puede mejorar.
- El rival conjunto ordena sus preguntas con las probabilidades del generador y solo acepta una tabla cuando es la única posible. Sus pesos se comprobaron por enumeración directa en 20 casos pequeños. Ordenar así ayuda poco por sí solo: el frío baja de 30,06 a 28,81.

## 3. H80: bajo demanda
Semillas nuevas 3200000–3200149, 300 mundos por régimen.

| Política | Disperso | Diferencia [95 %] | Denso | Diferencia [95 %] |
|---|---:|---|---:|---|
| Bajo demanda | 15,41 | | 30,86 | |
| Refinar + integrar | 16,28 | +0,87 [0,68; 1,07] | 32,19 | +1,33 [1,05; 1,62] |
| Integrado | 16,74 | +1,33 [1,12; 1,54] | 33,11 | +2,25 [1,95; 2,55] |
| Adaptativo | 16,82 | +1,42 [1,20; 1,63] | 33,39 | +2,53 [2,23; 2,84] |
| Pasivo | 17,89 | +2,49 [2,20; 2,77] | 34,23 | +3,37 [2,95; 3,78] |

- Bajo demanda certifica el 100 % de las trayectorias reservadas. En denso, refinar + integrar se queda en 98,82 % y el pasivo en 75,97 %.
- Óptimo exacto por acción (búsqueda completa con poda): binario 4,661 y ternario 2,978. La entropía publicada logra 4,661 y 3,043. En el mundo binario ya es óptima; en el ternario sobra un 2 %.
- Conclusión: sorpresa, progreso, valencia y curiosidad no aportan aquí. No queda margen que puedan ganar identificando reglas una a una.

## 4. H82: memoria como propuesta
Semillas nuevas 3300000–3300099, 200 mundos.

| Operación real | Frío | Guiado | Mínimo posible | Transferencia ingenua |
|---|---:|---:|---:|---|
| Dentro de la clase | 5,21 | 4,195 | 3,63 | 100 % correcta, 1,63 consultas |
| Primitiva de fuera | 6,30 | 6,28 | 4,43 | 49 % falsas sin aviso |
| Composición de fuera | 4,455 | 4,63 | 3,125 | 41,5 % falsas sin aviso |

- Dentro ahorra 19,48 % [17,47; 21,42]. El aprendizaje previo (15,5 consultas) no está incluido: hacen falta unas 15 operaciones de dentro para pagarlo.
- El informe solo probó primitivas de fuera (coste +0,57 %). Con composiciones de fuera el coste sube 3,93 % [1,88; 6,04].
- "Mínimo posible" es el certificado más corto conociendo ya la respuesta. Ningún método que certifique puede bajar de ahí. El guiado queda a 0,57 consultas.
- Una mezcla bayesiana (mitad memoria, mitad clase amplia) empata con el guiado: +0,01 [−0,07; 0,09].
- Certificar frente a la clase amplia sube el coste de 1,6 a 4,2 consultas. Ese es el precio de no fiarse de la memoria.

## 5. Rama paralela h82
**Sondeo.** Premisa declarada: cada acción cambia una coordenada según su propio valor. El programa prueba el origen y varía cada coordenada por separado: m[1+d(n−1)]. Basta probar (v,v,…,v) para cada valor v: m·n consultas.

| Mundo | Publicado | Diagonal | Adaptativo | Aristas |
|---|---:|---:|---:|---:|
| 3 × 7 | 171 | 63 | 30 | 3.087 |
| 4 × 5 | 204 | 60 | 32 | 7.500 |

- Correcto en 200/200 mundos nuevos, comprobando todas las aristas.
- Prueba de que m·n es el mínimo en el peor caso para esa premisa: si un valor de una coordenada nunca se prueba con una acción, otra tabla que solo difiera en ese valor da las mismas respuestas.
- El adaptativo usa además la familia que `canonical()` ya exige (un ciclo, su inverso y un reinicio).
- Coste: el sondeo publicado repite medidas y puede detectar algunas interacciones entre coordenadas; el diagonal pierde esa redundancia. Ninguno ve una excepción en un estado no probado.

**Políticas guardadas.** Una fórmula sin memoria (el más corto de adelante, atrás o reinicio) da la misma longitud en las 4.000 tareas cronometradas. Tiempo total en µs: 448 frente a 546 (3 × 7) y 321 frente a 360 (4 × 5). Con sondeo diagonal, 322 y 225. La máquina estaba muy cargada; valen como orientación.

**H75 en C++ (modo 8).** El ahorro del 61–63 % frente al modo 1 depende del compilador y la biblioteca. Aquí (clang, 15 semillas nuevas por grupo) es del 21, 15, 26 y 16 %. La búsqueda directa sin preparar nada (modo 2) gana en total en los cuatro grupos, por 4,8 a 11,5 veces. El índice se amortizaría tras unas 380 a 1.600 consultas, no con 50.

## 6. Demostraciones revisadas
- H77: correcta. Si las hipótesis del refinador están contenidas en las del pasivo, siguen estándolo tras cada paso, así que nunca pregunta más. Exige que la regla real esté en el diccionario, respuestas sin error, reinicio libre y coste igual por consulta.
- H76, H78 y terminación de H82: correctas con las mismas premisas.
- Composición de óptimos por coordenada en la rama h82: correcta si las coordenadas son independientes.

## 7. Trampas buscadas
- Fuga de información: no encontrada. Las tareas reservadas no actualizan la memoria.
- Rival débil: sí en H81 (el frío no aprovecha que las seis acciones comparten primitivas) y en el sondeo de la rama h82.
- Costes omitidos: el titular del 68,58 % y el 19,68 % dejan fuera el aprendizaje previo. El README lo dice; el titular no.
- Semillas: no hay forma de saber cuándo se eligieron. En semillas nuevas los resultados se mantienen.
- Generalidad: el diccionario (115 y 92 reglas), la forma "dos reglas compuestas" y el reinicio libre están dados.

## 8. Para una IAG
- Útil: separar propuesta (memoria) y prueba (clase amplia); identificar solo lo que se demanda; la garantía de H77; contar el coste de aprender dentro del ahorro.
- No útil todavía: los contadores de sorpresa y valencia; el índice de estados con pocas consultas.
- Idea sin probar: guardar qué piezas comparten las tareas mientras se resuelven, como hace el rival conjunto, en vez de una fase de práctica separada.
- Falta: reglas fuera del diccionario, respuestas con ruido y mundos sin reinicio.

Novedad: sin comprobar.

## Archivos
`CRITERIO.txt` se escribió antes de medir, después de leer los informes. Programas: `rivales_h81_h82.py`, `h80_nuevas.py`, `rivales_rama_h82.py`, `h75_cpp_nuevas.py`, `arbol_optimo.py`, `comprueba_*.py`, `compara_publicado.py` (espera las carpetas temporales `src` y `rep`), `analiza.py`. Datos: `h81_*.json`, `h82_*.json`, `resultados_h81_h82.txt`.
