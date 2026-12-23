# Revisión del repositorio de IAG, Interacciones y WeightLab

23 de diciembre de 2026. Repositorio privado `ichbinxav/investigacion-iag-interacciones`, instantánea de `main` en el commit `e616aeeb333ec6ccff49d6ba5ee3bc674c61e84a`.

## 1. Qué he revisado y qué significa esta revisión

El repositorio contiene **6.244 archivos y 334.468.750 bytes**, sin contar el historial Git. He recuperado el contenido de **5.805 archivos de texto**: los 498 Markdown, 1.891 archivos fuente, 3.353 registros y tablas y 63 textos adicionales. Los archivos fuente representan 1.714 contenidos distintos; hay copias históricas y congeladas.

He recorrido el conjunto documental, contrastado los informes centrales con sus correcciones y refutaciones y examinado los mecanismos principales del código. La cobertura de recuperación y análisis estructural es completa para esos textos; **no equivale a una auditoría semántica línea por línea de todos los programas o a una nueva demostración de los 64 trabajos teóricos**. Las conclusiones científicas heredadas se distinguen de las comprobaciones que he realizado aquí.

He dejado sin abrir **65 archivos reservados**: los dos programas de `phi_core/universos/` y los 63 resultados parciales del examen de práctica v4 que su relevo declara todavía sin leer. La prohibición de abrir `nucleo_comun/datos_nuevos/*/examen.*` también se ha respetado; esos archivos no aparecen en esta instantánea del árbol Git. Otros **374 archivos binarios o contenedores** se han inventariado, pero no se han descomprimido ni recalculado: matrices NumPy, estados pickle, bibliotecas compiladas, ZIP, documentos binarios y otros artefactos.

**No he modificado el repositorio remoto, ejecutado modelos grandes, entrenado máquinas, lanzado trabajos en Leonardo ni pasado exámenes nuevos.** Las copias locales son material temporal de revisión. `agente_conjunto/` permanece intacto en su origen.

El CSV adjunto contiene las 6.244 rutas, sus tamaños, sus identificadores Git y el alcance aplicado a cada archivo. El paquete de revisión incluye ese inventario, este informe y las comprobaciones propias; no es una copia completa del repositorio.

## 2. Qué he comprobado personalmente

| Comprobación | Resultado | Límite |
|---|---|---|
| Integridad de los 498 documentos y 1.891 fuentes recuperados | 2.389 de 2.389 coinciden byte a byte con su identificador de blob Git | No autentica las afirmaciones que contienen |
| Análisis de sintaxis de los Python accesibles | 1.699 analizados; cero errores de sintaxis | No prueba dependencias, funcionamiento ni calidad |
| Búsqueda de dependencias de rutas temporales | 169 programas mencionan `/private/tmp` o `/mnt/data` | Una mención no demuestra por sí sola que el programa esté roto |
| Lectura estructural de registros JSON/JSONL | 1.560 JSON y 740 JSONL pasan un lector estricto; estos últimos contienen 50.110 filas | No valida estadísticamente todas las medidas |
| Interoperabilidad de registros | Cuatro archivos usan `NaN` o `Infinity`, fuera del JSON estricto | Python suele admitirlos; no es por sí mismo un error científico |
| Recuento propio del agente conjunto | 4.724/4.800 frente a 4.641/4.800 del rival principal | Recuento de datos archivados; no nueva ejecución |
| Intervalo propio, remuestreando las 60 vidas | +1,729 puntos; intervalo aproximado de 95 % [+1,229; +2,229] | Otro remuestreo de los mismos mundos |
| Detección del agente | 300/300 mundos ajenos; cero falsas alarmas en 300 normales; 11/100 excepciones raras | Cero observadas no demuestra tasa real cero |
| Fórmula de ventanas | 84 configuraciones con n ≤ 7: coinciden fórmula, regla de la derecha y óptimo minimax calculado aparte | Comprobación exhaustiva pequeña, no sustituto de la prueba general |

Las cuatro salidas no estrictamente JSON son `auditoria/24/cambio11.jsonl`, `auditoria/28/pruebas/reparto.json`, `nucleo_comun/investigacion/nucleo_alarma/simula.jsonl` y `nucleo_comun/investigacion/union_coste/resultados.json`.

También he leído diez trazas de error de pruebas de candidatas de PHI CORE con `IndexError` al acceder a `s.C[0]`. Son incidencias históricas guardadas: no he reproducido su persistencia en la última versión.

## 3. La conclusión central

**Hay trabajo técnico real, módulos ejecutables, matemáticas con pruebas escritas, resultados por caso y una cantidad considerable de revisión interna.** No es únicamente una colección de ideas conversadas.

Pero los archivos no sostienen todavía estas afirmaciones: que exista una IAG; que la máquina invente de forma general mecanismos de aprendizaje; que Interacciones sea un optimizador universal superior a las alternativas fuertes; que WeightLab gane a EXL3 a igual tamaño; o que combinar las dos líneas ahorre dinero o energía en un servicio real.

Las piezas más defendibles son la adquisición y parada bajo condiciones explícitas, la certificación y vigilancia, determinadas reglas de memoria y reparación, el agente conjunto en sus mundos examinados y resultados acotados de compresión. **La ventaja económica de una integración propia sigue pendiente.**

## 4. Interacciones: qué existe

### Núcleo común

Existe una interfaz de adaptador con acciones, coste, transición, rasgos, condición de parada y evaluación de fallo. La versión 2 combina familias de reglas sencillas, reglas de dos rasgos y una política aprendida con árboles potenciados y evaluación hacia atrás. Exporta políticas en JSON y calcula cotas para estimar cuánto margen podría quedar.

Esto ya es una arquitectura reutilizable. Conectarla a varias aplicaciones no demuestra que su estrategia gane en ellas.

La versión 1 no superó su prueba de generalidad: empataba con controles sencillos en unas tareas y gastaba aproximadamente un 12 % más en documentos. Su vigilancia fallaba en votos.

La versión 2 mejora a la anterior en desarrollo: alrededor del 22 % en votos, 11 % en documentos y 32 % en selector en las medidas archivadas. **Frente al rival fuerte D1 sigue gastando entre un 9 y un 14 % más en documentos.** En votos y selector los resultados frente a los mejores controles no muestran una victoria uniforme. No ha pasado aún su examen reservado.

### Vigilancia

La versión 2 incluye centinelas, ráfagas de auditoría, auditoría con parada cuando el veredicto ya es seguro, alarma, retorno a la referencia y registro encadenado.

Los informes de desarrollo describen alrededor de un 94–96 % de avisos dentro del plazo cuando el riesgo se triplica. El plazo certificado propuesto puede ser largo: unos 10.962 casos en votos y 5.415 en documentos/selector, bajo los supuestos y presupuesto fijados. No debe resumirse como «avisa inmediatamente».

El auditor de la versión 2 quedó incompleto y el criterio del examen seguía en borrador. El cierre y la evaluación nueva no están hechos.

### Contexto de modelos

La política histórica E mejora el resultado agregado frente a enviar todo el contexto en Qwen 0,5B: aproximadamente +11,5 puntos y −54,7 % del coste calculado en 3.205 preguntas. Lo confirma la salida pareada archivada.

Tres matices cambian la interpretación:

1. La medida favorable depende de cómo se puntúan las respuestas; «contiene la solución» no equivale a coincidencia exacta o a un juicio humano.
2. E estropea **141 respuestas que el original acertaba**, aunque gane más de las que pierde. No cumple un límite de 1–2 % de regresiones individuales.
3. Frente a BM25 con dos documentos, en 400 preguntas gana 6 puntos de acierto y cuesta aproximadamente un 39,8 % más. No domina en las dos dimensiones.

La reconstrucción con parada y garantía conserva demasiados documentos. En MuSiQue, el ensayo archivado manda cerca del 78 % del contexto con riesgo del 5 %; recalibrar con 200 preguntas recupera seguridad enviando el 92,5 %. La parada no supera de manera demostrada al rival fijo bien calibrado en ese banco.

Las 1.488 preguntas de medida ya están usadas. El solape de párrafos necesarios entre entrenamiento y medida exige controlar componentes conectados, no limitarse a cambiar semillas. Las elecciones históricas existen; su selector ejecutable completo sigue por reconstruir y validar con preguntas nuevas.

### Galaxy Zoo

Los rivales están construidos y congelados. En desarrollo, el rival con garantía limpia más fuerte ronda **11,58 votos por galaxia**; el de 10,78 reutiliza casos para ajustar y probar riesgo y tiene una ventaja metodológica. Son dos referencias distintas.

La tarea y el adaptador de la versión 2 están escritos. La prueba reservada sigue pendiente. Ganar al panel completo sería insuficiente: hay que compararse con esos rivales.

## 5. WeightLab: qué existe y qué no

### WL28 en 7B

El resultado de **337,3 MB se refiere a la capa de salida**, no a los siete mil millones de parámetros. Frente a una capa Q5_K calibrada de 374,7 MB ahorra unos 37,4 MB, alrededor del 10 % de esa capa y aproximadamente un 0,8 % del modelo servido en la cuenta del proyecto.

El JSON principal y las auditorías describen una razón de KL de aproximadamente **0,514 [0,500; 0,528]** frente a Q5_K calibrado en los seis idiomas de calibración. Es decir, cambia menos las distribuciones del modelo original en esa comparación. No significa automáticamente «la mitad de errores al responder».

Fuera de esos idiomas, la comparación con el Q5_K calibrado se invierte: razón de KL próxima a **1,23**. Puede aprobar otro criterio frente a Q5_K *sin calibrar*; no es una contradicción, cambia el rival.

Los comparadores y núcleos temporales de Q5_K/Q6_K son reimplementaciones propias, no una prueba completa frente al motor oficial de llama.cpp. No se ha demostrado una ventaja de velocidad de WL28 frente a Q5_K en GPU. Las diferencias de tiempo dependen del protocolo y de la carga del Mac.

### Códec de 64 estados y compensación

Hay código de cuantización, compensación guiada por activaciones, reparto e iteración, medidas de perplejidad y pruebas reservadas ya realizadas. La compensación mejora a la variante sin compensar a bytes iguales. Esto es un resultado real del proyecto, acotado al modelo y configuración medidos.

**La comparación relevante con EXL3 no está ganada.** En el examen a 3 bits el error sin corregir por tamaño puede favorecer ligeramente al nuestro, pero utiliza más bytes. La corrección aproximada a igual tamaño deja una desventaja del 11–15 % en las estimaciones principales. No hay demostración de superioridad general ni ejecución eficiente completa del formato de 64 estados en un 7B.

Los informes distinguen una vía adicional: comprimir sin pérdida archivos ya cuantizados. En el 0,5B, un códec real lleva índices GPTQ de 4 bits a unos 3,40; una estimación por partes del archivo completo pasa de unos 459 a 337 MB. Es otra operación, con otro alcance, y no demuestra inferencia directa más rápida.

### Daño conjunto

Los efectos de comprimir grupos no se suman exactamente. Las medidas guardadas muestran una caída común y una parte desigual entre grupos. Con las ventanas disponibles, modelar parejas aisladas no ha demostrado una mejora útil frente a volver a medir después de cambiar el reparto.

El optimizador aditivo ya queda muy cerca de su propio óptimo. Afinar ese optimizador no corrige que su modelo de daño sea inexacto. Los pendientes útiles son medidas conjuntas, validación independiente y coste de ejecución.

## 6. Cognition Zero, agente conjunto, Inventora y PHI CORE

Son ramas distintas y no se pueden sumar sus porcentajes como si pertenecieran a una sola máquina.

### Cognition Zero

Hay una matriz de 199 resultados incorporada a las 338 filas de Interacciones, para un total de 537. Existen códigos recuperados, reconstrucciones y revisiones con controles más fuertes.

Las piezas útiles incluyen guardar trabajo explorado, proponer con memoria y comprobar aparte, aprovechar consultas ya pagadas, detectar dependencias bajo hipótesis y reutilizar estructuras verificadas. Varias ganancias se reducen o desaparecen al contar el aprendizaje previo, cambiar el rival o introducir ruido y leyes fuera del catálogo.

No hay evidencia de aprender cualquier física desconocida. Las limitaciones más repetidas son el catálogo de mecanismos, reconocer la situación, las excepciones raras y el coste del propio aprendizaje.

### Agente conjunto

He recontado su resultado principal desde los registros: **98,4167 % frente a 96,6875 %**, una diferencia de 83 tareas de 4.800. Su detector encuentra los 300 mundos ajenos principales y no da falsas alarmas en los 300 normales.

Es un resultado positivo en un banco artificial. Casi toda la ventaja procede de familias cuyo mecanismo ya estaba en su biblioteca. Fuera de ella el intervalo de ventaja incluye cero. La memoria no aporta una ganancia visible en las vidas cortas de ese examen: sin memoria obtiene 4.725/4.800, prácticamente lo mismo.

Con excepciones raras, detecta solo 11/100. Y cero falsas alarmas observadas en 300 casos deja un límite superior bilateral del 95 % cercano al 1,22 %; no acredita una tasa poblacional exactamente cero.

### Inventora

Existe una máquina que aprende el contenido de operaciones y las guarda como tablas reutilizables. Las reglas para guardar, disfrazar, combinar y buscar esas tablas las puso el diseñador. Esto permite aprender piezas concretas no incorporadas; no equivale a inventar nuevas formas generales de ley.

La práctica v4 tiene completas 18 trayectorias: seis vidas por cada una de tres máquinas. El examen posterior estaba parcial y sin leer; he preservado esos 63 archivos.

Las cifras de las vidas describen un 13,6 % menos de observaciones que Memoria y un 6,5 % menos que Compresor. Contando cálculo a 0,02 segundos por observación, sale un 7,6 % y un 17,6 % más cara. Con observaciones más caras cambia la rentabilidad. Por tanto, ni «siempre compensa» ni «nunca compensa» están justificados.

Antes de la prueba verdadera hay defectos del resumen y controles pendientes. Las auditorías incluyen alternativas corregidas; no deben mezclarse automáticamente con cifras de versiones anteriores.

### PHI CORE

Hay un bucle único con cuatro lenguajes: enteros, autómatas, continuo y programas. Propone, elige experimentos, comprueba, se abstiene, vigila, repara y recuerda. Es integración construida, no solo un plan.

El relevo de las 13:10 dice expresamente que **no está congelado ni examinado**. Hay arreglos aplicados, otros descartados y una base de comparación incompleta: 36/60 casos del banco base v2. Las seis candidatas existen, pero no han pasado una evaluación conjunta final ni han entrado en la máquina.

Las revisiones históricas señalan confianza indebida, reparaciones encadenadas, cambios pequeños y salidas mixtas como puntos sensibles. Algunas correcciones interactúan y empeoran otras capacidades. Hace falta repetir los controles con la versión final y los lenguajes reales antes de congelar; una tabla de una versión anterior no decide el estado de la última.

### IAG-Q y PHI histórico

Se conservan 23 programas originales de IAG-Q y documentación de las 153 iteraciones de PHI. **No se han recuperado los programas originales de PHI**. Hay reconstrucciones, incluidos los trece bloques antes pendientes, con supuestos que no siempre permiten reproducir las cifras históricas.

El valor de esas reconstrucciones es investigar la idea y sus condiciones; no reemplazan la procedencia perdida.

## 7. Las matemáticas y las 64 notas de PHI

### Interacciones

Las familias principales son evaluación de funciones booleanas, pruebas de grupo, complejidad de consultas, certificados, fallos acotados, programación lineal y entera, control de riesgo y parada secuencial.

La fórmula de ventanas para umbrales interiores es

\[
G=d(1+q)+\min(d,\max(0,r-2)),\quad d=\max(w-k,k-1),\quad n-w=q(w+1)+r.
\]

Los trabajos posteriores también estudian los bordes, con

\[
G=(w-1)\left\lfloor\frac{n+1}{w+1}\right\rfloor.
\]

Mi comprobación independiente de 84 configuraciones pequeñas no encuentra discrepancias con el óptimo minimax. Las revisiones internas apoyan la prueba general. **El criterio es exceso frente al certificado mínimo de la cadena, no ahorro medio, dinero o energía.** Leerlo todo puede quedar cerca bajo ese criterio.

Hay asimismo resultados de rondas con fallos, como la relación entre el coste adaptativo y el multirrecubrimiento correspondiente, y estudios de descubrir frente a certificar. Su aplicación exige respetar qué significa un fallo, su presupuesto y si hay averías persistentes. No debe generalizarse a errores humanos o de modelos sin justificar esas hipótesis.

El propio repositorio localiza antecedentes de partes importantes: por ejemplo, el caso extremo de ventanas se relaciona con Rivest (1977). Las posibles extensiones originales requieren una revisión especializada. **No he realizado aquí una nueva búsqueda bibliográfica y no certifico novedad.**

### PHI: 64 notas, refutaciones y unión

Existe mucho más que el resumen histórico: economía de invención, memoria, reconocimiento bajo transformaciones, excepción rara, variable oculta, reparación, composición, analogía, representación, reutilización, causalidad y límites de certificación, entre otros temas.

Hay 64 notas numeradas y 14 refutaciones por bloques, además de `UNION.md` y su refutación. Son propuestas y resultados bajo modelos precisos; no una teoría universal ya integrada en el núcleo.

Las refutaciones preservan bastantes argumentos principales, pero recortan novedad, utilidad o conexión con la máquina. También contienen correcciones y contraejemplos. En particular, la refutación de UNION explica que su «cierre» no certifica que una ley sea verdadera y que partes de la cadena no se deducen unas de otras tal como se presentaban.

Lo aprovechable es un catálogo de mecanismos y preguntas comprobables. El paso de una nota a una mejora del agente requiere implementación, ablación y datos nuevos. Ese paso está incompleto.

## 8. Aplicaciones y producto

El repositorio explora votos y revisión, contexto, compresión, búsqueda vectorial, bases de datos, sensores, vídeo, climatización, redes, almacenamiento, mantenimiento, robots, pruebas de software, telemetría y otros sectores.

El patrón común es valioso: fijar una decisión, encontrar qué información basta, parar cuando procede y vigilar cuándo dejan de valer las condiciones. Pero los estudios también muestran límites:

- Menos lecturas no implica menos tiempo: decidir qué leer puede costar más que leer.
- Menos bits no implica menos energía total: importa qué parte del consumo se modifica.
- Una garantía de fidelidad al modelo no demuestra corrección frente al mundo real.
- Ganar a hacerlo todo no basta si ya existe una regla económica conocida.
- Una garantía de la mezcla no se convierte automáticamente en una garantía por idioma o tipo de pregunta.
- Los riesgos de atajos probados aisladamente no se suman sin condiciones; la cadena completa debe medirse.

Hay prototipos de certificados y verificadores independientes. Un formato común y verificable parece una pieza reutilizable; no garantiza que haya un algoritmo con ventaja propia en cada sector.

Los mapas comerciales proponen mercados diferentes según lo que optimizan. No hay un cliente, factura o ahorro económico suficiente para elegir uno como ganador. No he convertido esas propuestas en recomendaciones de mercado verificadas ni contactado con nadie.

## 9. Qué documentos prevalecen

El problema documental recurrente es conservar una conclusión antigua junto a la corrección que la limita.

| Pregunta | Lecturas que deben acompañar al original |
|---|---|
| Auditoría general | `auditoria/AUDITORIA_TOTAL.md`, después `REVISION_FINAL.md`, las siete comprobaciones y `CONTRADICCIONES.md` |
| Patrimonio de Interacciones | `nucleo_comun/patrimonio/PATRIMONIO.md` y `REVISION.md` |
| Investigación aplicada | Cierres de `nucleo_comun/investigacion/`, después `critica/CRITICA.md` e `final/INFORME_FINAL.md` |
| Núcleo v2 | Su `RELEVO.md`, informes de aprender/vigilar y criterio todavía en borrador |
| PHI CORE | `RELEVO.md`, `QUE_PUSIMOS.md`, `pruebas/REVISION_NUCLEO.md` y código exacto de la última copia |
| PHI teórico | Cada nota y su refutación; para UNION, también `UNION_refutacion.md` |
| WeightLab | Auditoría del experimento concreto y su comprobación; distinguir tensor, modelo, tamaño, calidad y tiempo |

Una corrección propuesta en una carpeta de auditoría no debe darse por aplicada al programa principal sin comprobarlo. Una auditoría puede ser corregida por una comprobación posterior. La fecha, la huella y el alcance importan más que el título «final».

## 10. Estado de las pruebas pendientes

| Trabajo | Estado documentado | Lo que falta antes de utilizar un examen nuevo |
|---|---|---|
| Selector histórico | Elecciones conservadas; programa completo no recuperado | Reconstrucción ejecutable, reglas fijadas y reparto sin solapes relevantes |
| Núcleo v2 | Aprender y vigilar construidos, desarrollo positivo parcial | Terminar auditor/cierre, desarrollo Galaxy Zoo, criterio y huellas |
| Inventora | Vidas completas y examen de práctica parcial | Resumen correcto, controles, completar según el protocolo y comparar coste total |
| PHI CORE | Máquina sin congelar, correcciones y candidatas parciales | Base v2 completa, revisión conjunta, controles de regresión, congelación |
| WeightLab | Resultados de capa y 0,5B; no victoria con EXL3 | Comparación justa y ejecución útil; 7B completo si está justificado |
| Cadena Interacciones + WeightLab | Ensayo diminuto, no concluyente | Fijar selector, definición de fallo, controles y medir la cadena completa |

La decisión de calidad que atraviesa varias pruebas es si se limita el **balance neto**, las **respuestas antes correctas que se estropean**, o ambos. Hoy hay protocolos que usan criterios diferentes. Debe quedar decidido antes de medir, no al ver qué versión gana.

## 11. Qué haría con lo encontrado

Dentro del alcance del relevo, la secuencia más defendible es:

1. Conservar esta instantánea e identificar qué correcciones están realmente integradas.
2. Reconstruir un selector ejecutable y comprobar sus elecciones históricas como desarrollo.
3. Fijar calidad, coste completo y grupos de evaluación; asignar cada reserva una sola vez.
4. Medir margen y controles en desarrollo antes de gastar exámenes.
5. Terminar los preparativos de núcleo v2, Inventora y PHI CORE en sus líneas responsables.
6. Pasar las pruebas una vez y publicar victorias y derrotas.

No hace falta multiplicar nuevas hipótesis para completar estos pasos. Tampoco hace falta concluir que todo lo existente carece de valor: hay módulos y límites útiles, pero su integración y ventaja todavía deben ganarse con las pruebas previstas.

## 12. Fuentes y archivos de esta revisión

Todos los hechos del estado del proyecto proceden de la instantánea indicada; las cifras marcadas como comprobaciones propias se obtuvieron en esta revisión. No son resultados de una auditoría externa humana.

Entradas principales:

- [Objetivos](https://github.com/ichbinxav/investigacion-iag-interacciones/blob/e616aeeb333ec6ccff49d6ba5ee3bc674c61e84a/OBJETIVOS.md).
- [Revisión final de la auditoría](https://github.com/ichbinxav/investigacion-iag-interacciones/blob/e616aeeb333ec6ccff49d6ba5ee3bc674c61e84a/auditoria/REVISION_FINAL.md).
- [Resultado del agente](https://github.com/ichbinxav/investigacion-iag-interacciones/blob/e616aeeb333ec6ccff49d6ba5ee3bc674c61e84a/agente_conjunto/RESULTADO.md).
- [Relevo del núcleo v2](https://github.com/ichbinxav/investigacion-iag-interacciones/blob/e616aeeb333ec6ccff49d6ba5ee3bc674c61e84a/nucleo_comun/v2/RELEVO.md).
- [Relevo de PHI CORE](https://github.com/ichbinxav/investigacion-iag-interacciones/blob/e616aeeb333ec6ccff49d6ba5ee3bc674c61e84a/phi_core/RELEVO.md).
- [Relevo de la Inventora](https://github.com/ichbinxav/investigacion-iag-interacciones/blob/e616aeeb333ec6ccff49d6ba5ee3bc674c61e84a/automejora/RELEVO.md).
- [Crítica de las áreas aplicadas](https://github.com/ichbinxav/investigacion-iag-interacciones/blob/e616aeeb333ec6ccff49d6ba5ee3bc674c61e84a/nucleo_comun/investigacion/critica/CRITICA.md).
- [Patrimonio](https://github.com/ichbinxav/investigacion-iag-interacciones/blob/e616aeeb333ec6ccff49d6ba5ee3bc674c61e84a/nucleo_comun/patrimonio/PATRIMONIO.md).

El paquete de revisión contiene:

- Este informe.
- `Cobertura_revision_2026-12-23.csv`: inventario completo con alcance por ruta.
- `Comprobaciones_revision_2026-12-23.json`: integridad, sintaxis y rutas temporales.
- `Recuentos_revision_2026-12-23.json`: recuento del agente y estadísticas estructurales.
- `review_checks.py` y `window_check_results.json`: comprobación independiente de ventanas.

**No contiene los originales binarios, pesos, conjuntos reservados ni una copia íntegra del repositorio.**
