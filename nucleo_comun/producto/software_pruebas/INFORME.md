# Compilación y pruebas de software: la información mínima

## Respuesta
- **Sí hay un mínimo con certificado, y ya se vende.** Para saber si el resultado de una prueba sigue siendo válido basta comparar lo que leyó la última vez. Si nada de eso cambió, no hace falta ejecutarla. Si cambió algo, y no se analiza el código, no se puede saber sin ejecutarla. Los dos sentidos están demostrados abajo, con sus hipótesis.
- **Nuestra idea adicional fracasó.** Repetir solo la función cambiada con entradas guardadas ahorra un 0,06 % de segundos frente a la selección por función, y cuesta casi el doble (1,96 veces) al contar el registro. El criterio previo pedía un 50 %. No hubo veredictos equivocados.
- **El ahorro grande es del método conocido.** En la misma prueba, la selección por función gastó un 87 % menos de segundos de pruebas que ejecutar todo, pero solo un 51 % menos con el sobrecoste de nuestro registro en Python. Son cambios sintéticos y no incluyen instalar ni compilar.
- **Producto:** no recomiendo entrar como otro seleccionador de pruebas. Lo único que veo defendible es un **auditor independiente** que compruebe si las pruebas saltadas y las cachés de otros son correctas. Que alguien lo pague es CONJETURA.

## 1. Qué se decide y qué información basta

| Pregunta | Qué se usa hoy | Mínimo que basta |
|---|---|---|
| ¿Sigue valiendo este resultado? | Repetirlo todo, o comparar archivos o funciones | Las lecturas de una ejecución anterior y su valor actual |
| ¿Se puede integrar? **Sí** | Todas las pruebas | Todas las que no estén ya certificadas |
| ¿Se puede integrar? **No** | Todas las pruebas | **Una** prueba que falle |
| ¿Qué binario sale? | Recompilar, o caché por huella de entradas | La huella de las entradas leídas, si la compilación es determinista |

«Lecturas» incluye archivos, intentos de abrir archivos que no existen, variables de entorno, versiones de herramientas, reloj, azar y red. Lo que no se pueda registrar o fijar no se puede certificar.

## 2. Certificados

**Modelo.** Una prueba es un programa determinista que lee posiciones del entorno, una a una; cada lectura puede depender de las anteriores. Termina con aprobado o suspenso. Un registro es la lista ordenada de (posición, valor) y el resultado.

**Teorema 1, suficiencia exacta (DEMOSTRADO; idea CONOCIDA).** Si el entorno nuevo coincide con el registro en todas sus posiciones, el resultado es el mismo.
*Demostración.* La primera posición leída no depende de nada, así que es la misma, y su valor coincide. Si las k primeras lecturas y valores coinciden, el programa está en el mismo estado y elige la misma lectura k+1, cuyo valor también coincide. Por inducción se repite toda la ejecución y su resultado. ∎

**Teorema 2, minimalidad exacta sin mirar el código (DEMOSTRADO).** Si alguna posición del registro cambió, el registro no determina el resultado: hay dos programas compatibles con él que dan respuestas opuestas.
*Demostración.* Sea i la primera lectura del registro cuyo valor cambió. Todo programa compatible llega hasta i, porque lo anterior coincide. Tras leer el valor nuevo entra en una rama que el registro no muestra. Un programa que ahí aprueba y otro que ahí suspende son ambos compatibles. ∎

*Con varios registros* de la misma prueba se unen en un árbol. El resultado queda determinado si y solo si el entorno nuevo recorre ese árbol hasta un final ya visto; la demostración es la misma, en el primer punto donde se sale del árbol. Es el caso de una caché compartida.

**Teorema 3, asimetría entre sí y no (DEMOSTRADO).** Hay m pruebas sin certificar y cualquier combinación de resultados es posible. Decir «todo aprueba» exige ejecutar las m: si falta una, su suspenso es compatible con lo visto. Decir «algo falla» exige solo una que falle. ∎ Por eso un proyecto sano, donde casi todo aprueba, no puede ahorrar parando pronto.

**Lo que NO se certifica**
- *Mínimo absoluto.* El teorema 2 vale para quien no analiza el código. Analizándolo se puede a veces descartar más, pero decidir en general si dos fragmentos equivalen es indecidible ([Ball 1998](https://www.cs.purdue.edu/homes/xyzhang/spring07/Papers/ball-issta98.pdf), visto en el buscador).
- *Mínimo con otro grano.* Registrar por archivo, función o línea da mínimos distintos. El teorema es relativo a lo que se registra.
- *Que el programa sea correcto.* Solo se certifica que el resultado sería el mismo que ejecutando la prueba.
- *Pruebas inestables.* Si no son deterministas, el teorema 1 no se aplica.

**Con riesgo en vez de exacto (DEDUCIDO).** Para afirmar con 95 % de confianza que se escapa como mucho 1 de cada 1.000 cambios hacen falta 2.995 cambios auditados sin ningún escape, elegidos al azar e independientes: 0,999ⁿ ≤ 0,05. Los cambios de un proyecto no son independientes, así que esto es optimista. Nuestros 30 cambios limpios solo descartan más de un 9,5 % de escapes.

## 3. Prueba

60 pruebas reales de `sympy.ntheory`, de 0,1 s o menos (19 descartadas por durar más o fallar), y 30 cambios sintéticos de una función en el examen: 15 neutros y 15 con posible fallo, de los que 9 rompieron algo. Criterio en "CRITERIO_PREVIO.md", escrito antes de medir. Funciones distintas en desarrollo y examen; examen lanzado una vez.

| Método, examen (MEDIDO) | Pruebas ejecutadas | Segundos de pruebas | Suspensos que se escapan |
|---|---:|---:|---:|
| Todo | 1.800 | 3,877 | 0 de 11 |
| Por archivo | 567 | 1,520 | 0 |
| **Por función (rival fuerte)** | 100 | 0,492 | 0 |
| Por línea, sin cobrar su registro | 50 | 0,433 | 0 |
| Nuestro corte por valores | 90 | 0,489 + 0,003 de repetición | 0 |

- **Fracaso según el criterio.** Gana en 2 cambios de 30 y pierde en 28, casi siempre por microsegundos. En desarrollo gastó un 42 % más que el rival.
- **Registro caro.** Anotar funciones multiplicó por 3,8 el tiempo de las pruebas y anotar también entradas y salidas, por 7,5. Con ello el total es 1,88 s para el rival y 3,69 s para nosotros. Por archivo no medí el registro, así que no puedo decir si el rival por función le gana en total. Una herramienta con registro nativo gastaría menos (CONJETURA).
- **Por qué falla (DEDUCIDO).** Las pruebas unitarias llaman casi directamente a la función cambiada, así que repetirla cuesta lo mismo que la prueba. En muchas otras, los datos no son valores simples que se puedan guardar.
- **Memorias intermedias.** Si no se vacían entre pruebas, 22 de las 60 pierden dependencias en el registro (MEDIDO): una prueba reutiliza lo que calculó otra y no consta que dependa de ello. En estos 30 cambios no se escapó ningún fallo por ello, pero puede ocurrir. Ejemplo: A calcula f(1) sin comprobarlo y B lo comprueba desde la memoria; se rompe f, se ejecuta solo A, y B, que falla, se salta.
- **Casos pequeños (MEDIDO).** Los teoremas 1 y 2 se cumplen en los 16.430 programas posibles que leen hasta 3 bits: 158 registros, 256 casos de suficiencia, 1.008 de minimalidad y ninguna contradicción. El ejemplo de las pruebas A y B, ejecutado, falla como se describe. Salida en "casos_pequenos.txt".

**Límites de la prueba:** un módulo pequeño, matemático y casi sin archivos ni red; cambios sintéticos; 0,18 s de pruebas en total; ordenador compartido. Una sola prueba aporta 0,213 s de los 0,492 s del rival. Los porcentajes no se trasladan a una empresa. El corte por valores supone además que la función no tiene efectos laterales; solo se comprobó en parte.

## 4. Qué se hace ya

| Qué | Dato | Origen |
|---|---|---|
| Ekstazi, por archivo | 32 % menos de tiempo total de pruebas que ejecutarlo todo; 54 % en baterías largas | CONOCIDO, [resumen leído](https://users.ece.utexas.edu/~gligoric/papers/abstracts/GligoricETAL15Ekstazi.txt) |
| testmon, por bloque de código | Reejecuta si cambia un bloque usado | CONOCIDO, [leído](https://testmon.org/blog/determining-affected-tests/) |
| Datadog | Salta una prueba si ya aprobó con los mismos archivos usados | CONOCIDO, [leído](https://docs.datadoghq.com/tests/test_impact_analysis/how_it_works/) |
| Facebook, predictivo | Mitad de coste de infraestructura; avisa de más del 99,9 % de los cambios defectuosos y del 95 % de los fallos. Ejecuta un tercio de lo que elegían las dependencias | CONOCIDO, [artículo](https://arxiv.org/abs/1810.05286) y [blog](https://engineering.fb.com/2018/11/21/developer-tools/predictive-test-selection/), leídos (del artículo, el resumen) |
| Develocity, predictivo | Cambia cobertura completa por rapidez; no declara garantía | CONOCIDO, [leído](https://docs.develocity.ai/current/using-develocity/predictive-test-selection/) |
| Bazel, Shake y similares | Cachés por huella y definición de compilación mínima | CONOCIDO, [artículo](https://www.microsoft.com/en-us/research/uploads/prod/2018/03/build-systems-a-la-carte.pdf), visto en el buscador |

**Cuánto queda.** Quien repite todo puede ahorrar mucho con lo que ya existe. Quien ya usa dependencias finas y caché tiene poco margen exacto. La mitad adicional de Facebook se obtuvo aceptando riesgo, no con un certificado exacto.

**Dinero.** GitHub cobra 0,006 dólares por minuto en Linux de 2 núcleos y redondea cada trabajo al minuto superior (CONOCIDO, [leído](https://docs.github.com/en/billing/reference/actions-runner-pricing)). Si las pruebas son el 60 % de un trabajo y se quita el 80 % de ellas, baja un 48 % del tiempo, no un 80 % (DEDUCIDO, con cifras de ejemplo). Un trabajo de 50 segundos reducido a 10 cuesta lo mismo. No he medido energía.

## 5. Adaptador y producto

**Adaptador.** Un paso en la máquina de integración que (1) registra lecturas de cada prueba o compilación, incluidas las ausencias y el entorno; (2) guarda huellas y resultado; (3) emite un recibo «saltada porque estas lecturas no cambiaron» y ejecuta el resto; (4) manda ejecutar siempre lo que use red, reloj o azar sin fijar.

**¿Cabe?** Sí en espacio: 10.000 pruebas con 500 lecturas cada una son unos 20 MB con referencias de 4 bytes, más la tabla de huellas (DEDUCIDO). El tiempo de registro es el problema y depende del lenguaje.

**Encaje con "nucleo.py".** No aporta nada al certificado exacto: aquí basta comparar huellas. Para ordenar pruebas y parar en el primer fallo tampoco sirve hoy, porque "CORRECCIONES.md" indica que con `exacto=True` se ignora `puede_parar`. Su garantía con riesgo supone casos parecidos y sin orden, y los cambios de código no lo cumplen.

**Qué compraría el cliente.** Un auditor que, sobre la herramienta que ya tenga, repita a escondidas una muestra de lo saltado, detecte lecturas no declaradas y memorias compartidas, y entregue recibos comprobables. Vende confianza, no ahorro: auditar añade gasto. Clientes posibles: empresas con cachés compartidas o software regulado (CONJETURA).

**Prueba de vida o muerte antes de construirlo:** un proyecto real, 200 cambios históricos, su herramienta actual y tiempo completo del trabajo. Si no aparece ninguna prueba saltada por error ni una lectura sin declarar, abandonar.

## 6. Abierto
- Cambios históricos reales, con compilación, instalación y varias máquinas.
- Coste del registro nativo por función frente al de archivo.
- Si el corte por valores sirve en pruebas de integración largas, donde la función cambiada es una parte pequeña. No lo he probado.
- Si alguien pagaría por el auditor.

## Archivos
"prueba.py" (experimento), "lanza.sh" (lanzamiento), "desarrollo.jsonl", "examen.jsonl", "resumen.py", "resumen.txt", "casos_pequenos.py". El primer desarrollo se cortó en el cambio 8 por un error del temporizador; se corrigió antes del examen y se conserva en "desarrollo_interrumpido.jsonl". Repetir: desde esta carpeta, `../../turno.sh ./lanza.sh`; el examen no se sobrescribe si ya existe.
