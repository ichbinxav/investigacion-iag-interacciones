# Patrones de información sobrante que se repiten entre sistemas (23-12-2026)

## Respuesta
- **Hay doce patrones que se repiten.** Once son información sobrante; el duodécimo (estar encendido sin hacer nada) no lo es, y muchas veces es el que más gasta.
- **«Con esto basta» se puede certificar en casi todos.** «Con menos no se puede» solo sale limpio en cinco: parar antes, precisión, muestreo en el tiempo, transmitir y resumir para una pregunta fija. Siempre con la pregunta fijada y unas hipótesis escritas.
- **Los ahorros de varios patrones no se multiplican.** En la prueba, dos patrones juntos leyeron 2,2 veces lo que promete multiplicarlos (media de diez tareas; de 1,7 a 2,9). Quitan en parte lo mismo, y lo que queda es lo difícil. MEDIDO.
- **Ahorro frente a un buen rival: pequeño.** El método certificado leyó el 22,9 % de los bits, frente al 25,5 % de un recorte fijo bien ajustado: un 10 % menos. Pierde en 3 de 10 tareas, toca más píxeles y no ahorra cálculos. Cuando se añaden los avisos de cambio, empata.
- **Lo común a todos los sectores no es un algoritmo: es una auditoría.** Las mismas preguntas valen para un sensor y para una IA; el certificado y el ahorro cambian en cada caso. Que alguien la compre es CONJETURA.
- **No sale de aquí un 50 % de energía ni de dinero.** Un ejemplo publicado: suprimir más del 99 % de los mensajes de una red de sensores solo triplicó la duración de la batería, porque la radio escuchando y el mantenimiento de la red seguían gastando ([Raza y otros, 2012](https://es-static.fbk.eu/people/raza/Papers/percom12.pdf), leído en parte: resumen y apartado de costes). CONOCIDO.

## 1. El catálogo
**Basta** = certificado de suficiencia. **Menos no** = certificado de minimalidad. Las técnicas son todas CONOCIDAS; la clasificación es nuestra. «T» remite a la sección 3.

| # | Patrón | Técnica | Basta | Menos no | Dónde aparece |
|---|---|---|---|---|---|
| 1 | **Recalcular** lo que no ha cambiado | Caché, cálculo incremental | Exacto si se sabe qué cambió y de qué depende el resultado | Sin aviso de cambios hay que releer toda entrada que pueda alterar la respuesta (T2). Para el trabajo de actualizar, en general solo hay límites condicionados a conjeturas ([OMv](https://arxiv.org/abs/1511.06773), leído el resumen) | Prefijos repetidos en IA, paneles, compilación y pruebas, simulación, vídeo quieto |
| 2 | **Leer de más** cuando ya está decidido | Parar antes, saltar bloques, cotas | Exacto: lo no leído no puede cambiar la respuesta | **Sí**, por caso; a menudo sale que el mínimo ya es casi todo | Bases de datos, buscadores, votaciones de IA, evaluación de modelos, haces de antena |
| 3 | **Precisión de más** | Menos bits; empezar con pocos y refinar | Exacto con intervalos | **Sí**, si los bits se leen de mayor a menor (T3) | Sensores, última capa de una IA, vectores, simulación |
| 4 | **Verificar de más** | Prueba barata, muestreo, repartir revisiones | Exacto o con riesgo, según el fallo supuesto | A veces: con hasta f lecturas falsas, 2f+1 para recuperar un bit (T4) | Copias de seguridad, pruebas de software, sensores duplicados, laboratorio |
| 5 | **Transmitir lo previsible** | Enviar solo cambios, predicción en ambos lados, compresión | Exacto con tolerancia ε declarada | **Sí**, para mensajes constantes con tolerancia (T5). Sin pérdida, el límite es la entropía, si se conoce la distribución | Sensores, telemetría, vídeo, copias entre servidores |
| 6 | **Medir demasiado a menudo** | Esperar lo que la física permite | Exacto si hay una velocidad máxima de cambio y el sensor es exacto | **Sí**, en ese modelo | Temperatura, robots, cámaras, climatización |
| 7 | **Responder con más detalle del pedido** | Resumen suficiente: un sí/no, un contador, no la curva | Exacto si la pregunta está fijada antes | **Sí**: hacen falta tantos mensajes distintos como situaciones que el receptor deba distinguir | Alarmas, paneles, última capa de IA, control todo/nada |
| 8 | **Producir lo que nadie usa** | Eliminar o calcular solo cuando se pida | Exacto si se conocen todos los usuarios | Trivial para lo que nadie usa; descubrir todos los usos puede ser imposible | Registros, informes, columnas, código muerto, imágenes a resolución excesiva |
| 9 | **Guardar o mover repetido** | Deduplicar, comprimir, calcular junto al dato | Exacto: se puede reconstruir | Del fichero suelto, no hay forma general de calcular su descripción más corta; sí un límite medio con un modelo de probabilidad | Almacenamiento, copias, pesos de IA, redes |
| 10 | **Preguntar de uno en uno** lo que cabe en grupo | Pruebas de grupo, lotes, multiplexado | Exacto si el grupo responde bien | A veces, en familias concretas (ventanas, tramos) | Laboratorio, averías, sensores que suman, pruebas de software |
| 11 | **Recorrer ceros o imposibles** | Estructuras dispersas, descarte previo | Exacto si la cota de descarte es segura | Solo por caso y contando el índice | Vectores, simulación, colisiones de robots, vídeo |
| 12 | **Encendido sin trabajo útil** | Dormir, agrupar, dimensionar | No es información: es ocupación | No procede | Radio, servidores, luces, motores |

**Tres familias, tres riesgos.** DEDUCIDO de la tabla.
1. *Ya lo sabíamos* (1, 5, 6, 9). El riesgo es que algo cambie sin aviso.
2. *Ya está decidido* (2, 3, 4, 7, 10, 11). El riesgo es que la cota o el modelo de fallo sean falsos.
3. *Nadie lo quería* (8 y parte del 7). El riesgo es la pregunta futura que hoy no se conoce.

## 2. Qué encontraron los otros encargos
Resumen de sus informes en "../"; no he repetido sus pruebas, y son datos pequeños o sintéticos salvo que digan otra cosa. Cada fila compara con *su* rival y en *su* unidad: **no se pueden promediar.**

| Sistema | Patrones | Frente a un rival fuerte |
|---|---|---|
| Bases de datos | 2, 7 | 2,0 % menos lecturas; ni la perfección pasaría del 7,3 % |
| Buscadores de vectores | 2, 3, 11 | De 7 % menos a 3,2 veces más bytes |
| Votación de respuestas de IA | 2 | No gasta menos; gana en garantía |
| Evaluar candidatos de IA | 2 | 53 % menos evaluaciones que el mejor rival exacto; 1,6 % en otro escenario |
| Última capa de una IA en el móvil | 3, 7 | Empata |
| Climatización | 6, 7 | 4-12 % menos lecturas; energía del edificio, cero |
| Sensor con batería | 5, 6 | 2-25 % menos lecturas; como mucho 1,9 % menos de carga |
| Cámaras | 6, 7, 11 | Lee 16 veces más, pero no falla donde el rival falla |
| Haces de antena | 2 | El certificado exacto pierde en un entorno; con riesgo del 1 %, 23-45 % menos medidas |
| Almacenamiento | 4 | 27 % frente a verificar de golpe (calculado); 4-6 % si ya se revisa disco a disco |
| Telemetría, robots | 5, 7, 8 / 6, 11 | Sin medir |

**Lectura.** El patrón «ya está decidido» es el que más se repite, y también el que los buenos programas ya aprovechan. Los saltos grandes salen de **cambiar la pregunta** (patrón 7), aceptar un riesgo declarado o guardar antes un resumen, no de leer en un orden más listo.

## 3. Los certificados, con prueba
**Marco.** Hay un conjunto de mundos posibles Ω y una pregunta f. Lo observado deja compatible un subconjunto. **Basta** si y solo si f vale lo mismo en todo él: si dos mundos compatibles dan respuestas distintas, ninguna regla acierta en ambos. Todo depende de Ω: si el mundo real no está en Ω, el certificado no vale.

**T1. «No sobra ninguna» no es «es lo mínimo».** DEMOSTRADO. Sea f = x₁ o (x₂ y x₃), con entrada 1,1,1. Leer {x₂, x₃} basta, y quitando cualquiera de las dos deja de bastar. Pero leer solo {x₁} también basta. Por eso conviene vender tres niveles distintos:
- (a) *sin sobrantes*: fácil de comprobar cuando se puede comprobar la suficiencia;
- (b) *mínimo para este caso*, conociendo ya los datos: puede ser difícil de calcular;
- (c) *mejor método sin conocer los datos*: más difícil todavía. Hay casos donde ningún método se acerca al mínimo de cada caso; el campo es la [complejidad por instancia](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.ITCS.2020.56) (leído el resumen). En los k mejores de varias listas sí hay métodos óptimos por caso, salvo una constante ([Fagin y otros](https://arxiv.org/abs/cs/0204046), leído el resumen).

**T2. Recalcular: sin aviso de cambios no hay ahorro garantizado.** DEMOSTRADO (es el argumento conocido de sensibilidad). *Hipótesis:* se guardó y = f(x); las entradas pueden haber cambiado de cualquier forma; no hay avisos, versiones ni huellas; se exige certeza.
*Enunciado:* si las entradas siguen siendo x, para confirmar y hay que leer toda entrada i cuyo cambio aislado pueda alterar f.
*Prueba:* si i no se lee, el mundo x y el mundo que solo difiere en i dan lo mismo en todo lo leído, pero f distinta. ∎
En una suma son todas. *Reverso:* con un aviso fiable de qué cambió, si nada de lo que influye cambió, basta con cero lecturas. **El valor está en el aviso, y hay que pagarlo.**

**T3. Precisión: comparar con un umbral cuesta de media menos de 2 bits.** DEMOSTRADO. *Hipótesis:* x entero uniforme en 0…2^B−1, pregunta «¿x ≥ T?», bits exactos leídos del mayor al menor.
*Prueba:* tras b bits quedan 2^(B−b) valores seguidos, uno de los 2^b bloques. Sigue la duda solo si el bloque contiene valores a ambos lados de T, y eso le pasa como mucho a un bloque: probabilidad ≤ 2^(−b). El bit b+1 se lee solo si había duda tras b, así que la media es ≤ 1 + ½ + … + 2^(−(B−1)) < 2. Mientras haya duda, el bloque contiene ambas respuestas y parar no es seguro: con menos no se puede. ∎
*Límites:* (1) si los valores se agolpan junto al umbral, hacen falta casi los B bits; (2) si el aparato entrega palabras de 8, 16 o 64 bits, el ahorro desaparece aunque el teorema sea cierto.

**T4. Verificar.** DEMOSTRADO, resultados clásicos.
- Repetir el mismo cálculo determinista con los mismos datos, en una máquina sin fallos, da cero información: el resultado ya estaba fijado.
- Si hasta f lecturas de un bit pueden ser falsas, hacen falta 2f+1 para recuperarlo siempre. Con 2f, f ceros y f unos son compatibles con ambos valores. Con 2f+1 gana la mayoría.
- *Consecuencia:* «verificar de más» no existe sin decir antes **qué fallos se temen**. Una copia que parece sobrar puede ser la que protege.

**T5. Transmitir con tolerancia.** DEMOSTRADO, idea conocida. *Hipótesis:* secuencia finita, el receptor mantiene el último valor recibido, error máximo ε, y el emisor puede elegir el valor viendo el tramo (es decir, admite retraso).
*Regla:* alargar el tramo mientras máximo − mínimo ≤ 2ε; enviar el punto medio; empezar otro.
*Basta:* el punto medio dista ≤ ε de todos. *Menos no:* por inducción, el tramo j de la regla acaba tan tarde o más que el tramo j de cualquier plan válido. Si el plan empieza su tramo j no más tarde que la regla el suyo y acabara después, contendría el tramo de la regla más el punto siguiente, donde máximo − mínimo > 2ε: imposible. Luego la regla no usa más tramos. ∎
*Límites:* sin retraso, este mínimo no siempre se alcanza. Y el silencio no distingue «todo igual» de «sensor muerto»: hace falta un latido periódico.

**T6. Los ahorros no se suman ni se multiplican por sistema.** DEMOSTRADO.
- *Mismo trabajo:* si el patrón i quita el conjunto Aᵢ de unidades iguales, juntos quitan |∪Aᵢ|. El ahorro queda entre el mayor de ellos y la suma (con tope del 100 %). Con dos del 50 %, el conjunto puede ser del 50 % o del 100 %.
- *Menos lecturas y menos bits por lectura:* si sobreviven las lecturas S de N y la i cuesta bᵢ, queda (|S|/N) × (media de b en S / media de b en todas). Solo coincide con multiplicar ambos ahorros si las que sobreviven cuestan de media lo mismo que el resto. Suelen ser las dudosas, que piden más bits.
- *Factura:* si la parte recortable es una fracción p del gasto, ahorrar s en ella da p·s. **Para un 50 % del total hace falta p ≥ 50 %**, aun borrando esa parte entera.
- *Riesgo:* si cada certificado puede fallar con probabilidad δᵢ, la garantía conjunta general es la suma de los δᵢ.

## 4. Prueba pequeña
[Criterio, escrito antes](CRITERIO_PREVIO.md) · [programa](prueba.py) · [resultados](resultados.json) · [salida](salida.txt)

Imágenes de dígitos de scikit-learn: 64 píxeles de 4 bits. Diez preguntas («¿es un 0?»…), decididas por una nota lineal. «Correcto» es **decidir lo mismo que esa nota leyendo todo**, no acertar el dígito. 600 imágenes para entrenar, 600 para ajustar el rival y 597 de examen.

| Bits leídos, media de diez tareas | % de leerlo todo |
|---|---|
| Solo precisión (patrón 3) | 35,2 |
| Solo parar antes, píxeles enteros (patrón 2) | 30,0 |
| **Los dos juntos** | **22,9** |
| Multiplicar los dos ahorros (promesa falsa) | 10,9 |
| Rival: recorte fijo ajustado, sin certificado | 25,5, con 1,07 % de decisiones distintas |
| Suelo: ningún certificado puede leer menos | 12,1 |

| Con imágenes sucesivas (8, cambian 3 píxeles cada vez) | % |
|---|---|
| Solo reutilizar, pagando los avisos | 22,8 |
| Solo patrones 2 y 3 | 23,7 |
| **Los tres juntos** | **10,5** |
| Multiplicar (promesa falsa) | 5,4 |

**Criterios**
- C1, ninguna decisión distinta: **cumplido**, 0 en 41.910 comprobaciones.
- C2, como mucho la mitad de los bits: **cumplido**, pero es contra leerlo todo, un rival flojo.
- C3, menos bits que el recorte fijo en al menos 6 de 10: **cumplido por poco**, 7 de 10. Pierde en 0, 4 y 5.
- C4, multiplicar engaña: **cumplido** en 10 de 10 en ambas comparaciones. Juntos se lee entre 1,5 y 2,9 veces lo prometido.

**Lo que se pierde**
- **Si se paga por píxel y no por bit, el orden cambia.** Los dos juntos tocan 30,5 píxeles; el rival, 22,8; parar antes con píxeles enteros, 19,2. MEDIDO.
- **No ahorra cálculos.** Hace unas 58 actualizaciones de intervalo, de dos sumas cada una, frente a 64 multiplicaciones y sumas. DEDUCIDO: aquí no hay motivo para esperar menos tiempo ni energía.
- **Si el recorte fijo también usa los avisos, empata:** 10,4 % frente a 10,5 %, y nosotros ganamos solo en 4 de 10. DEDUCIDO: calculado a mano, y añadido *después* de ver los resultados.
- Los píxeles que cambian se eligieron al azar: no es vídeo real. No probé un rival adaptativo con riesgo aprendido, que podría leer menos.

**Qué es el suelo.** El certificado debe valer para cualquier valor de los bits no leídos. Cada bit leído acerca el intervalo al umbral una cantidad que se puede calcular conociendo la imagen. Se toman los que más acercan, sin exigir leer antes los bits altos del píxel; quitar una exigencia solo puede abaratar, así que es una cota inferior válida. DEMOSTRADO bajo esa hipótesis. Leemos 1,9 veces el suelo; no sé si se puede alcanzar.

**No ejecutado.** [comprueba.py](comprueba.py) comprobaría T1, T3 y T5 en casos pequeños por fuerza bruta. Esperó los 9 minutos y no llegó el turno; el programa está sin probar y "salida_comprueba.txt" está vacío. Esos teoremas descansan en su demostración escrita.

## 5. Qué producto sale
**Un auditor de información sobrante**, con las mismas ocho preguntas para cualquier cliente:
1. ¿Qué decisión se toma con este dato, y con qué tolerancia? (7)
2. ¿Quién lo usa? Si nadie, ¿se puede dejar de producir? (8)
3. ¿Cambió algo desde la última vez, y quién avisa? (1, 5, 6)
4. ¿En qué momento quedó decidido? (2, 11)
5. ¿Con cuántos bits quedó decidido, y en qué unidad se paga? (3)
6. ¿Qué fallos protege cada repetición? (4)
7. ¿Se puede guardar, mover o preguntar en grupo? (9, 10)
8. ¿Qué parte de la factura depende de eso, y cuál es solo estar encendido? (12)

**Entrega:** por cada flujo, uno de cuatro sellos: *basta*; *basta y es lo mínimo*; *basta con riesgo δ*; *no recortar*. Con las hipótesis escritas, un verificador que el cliente ejecuta y el ahorro contado una sola vez sobre su factura.

**Orden recomendado** (CONJETURA razonada): primero 7 y 8, porque cambian la pregunta; después 1 y 5, porque el aviso de cambios suele existir ya; luego 2 y 3, donde el rival es fuerte; 4 al final, porque quitar protección es lo más peligroso.

**Dónde no se puede**
- Preguntas futuras sin definir: hay que guardarlo todo o renunciar a algo.
- Cifra exacta que depende de todos los datos, sin resumen previo.
- Sin límites físicos ni estadísticos: no hay certificado para lo no medido.
- Trabajo físico: ahí se ahorra controlando mejor, no leyendo menos.
- «Mínimo absoluto de cualquier programa»: no se puede certificar en general. Solo dentro de un modelo de acceso declarado.

## 6. Abierto
- Medir en un sistema real qué fracción del gasto cae en cada patrón. Sin eso no se puede hablar del 60-70 % de los sistemas.
- Pasar el programa de comprobación cuando haya turno.
- Probar si el solape entre patrones se puede predecir con una muestra pequeña: evitaría prometer ahorros de más.
- Repetir la prueba con un rival adaptativo y con cambios reales, no al azar.
