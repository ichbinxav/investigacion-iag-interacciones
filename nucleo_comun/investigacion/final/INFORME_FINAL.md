# Informe final (23-12-2026)

## En breve

- **Las 24 preguntas tienen respuesta, pero no todas las dudas están resueltas.** Lo que falta ya no es teoría: son mediciones y una decisión tuya.
- **Hay matemáticas demostradas y útiles, pero no podemos afirmar que sean nuevas.** La mejor candidata es la fórmula de ventanas. Todavía no tiene un uso práctico con ahorro medido.
- **No está demostrado que unir Interacciones y WeightLab ahorre dinero, tiempo o energía.** Solo se ha hecho un ensayo de 18 preguntas, que no decide nada.
- **Recomiendo parar la teoría y hacer una sola prueba conjunta**, después de que decidas qué cuenta como «fallo».

**Cómo leerlo**
- DEMOSTRADO: hay una prueba matemática.
- MEDIDO: sale de datos o programas.
- DEDUCIDO: es una cuenta a partir de lo anterior.
- CONJETURA: parece cierto, sin prueba.
- CONOCIDO: ya estaba publicado.
- **[R]**: se corrigió al final y nadie lo ha vuelto a revisar.

Todas las revisiones las han hecho agentes de IA; ninguna, una persona ajena. Para este informe no he hecho cálculos nuevos.

## 1. Qué se ha demostrado

1. **Ventanas.** Se buscan tramos seguidos con suficientes «unos», leyendo lo menos posible. Hay una fórmula exacta para el peor desperdicio, también en los casos extremos, y ningún método sin azar lo mejora. Un programa nuevo coincidió en 86 de 86 casos pequeños.
   - *Límite:* mide el peor caso. En él, leerlo todo ya puede quedar cerca del óptimo, así que no acredita ahorro.
2. **Azar.** Leer con azar mejora siempre algo el peor caso en cadenas largas, pero el desperdicio baja como mucho a la mitad.
3. **Descubrir cuesta más que comprobar.** Con 128 posiciones y tolerando dos fallos, el sobrecoste mínimo frente a quien ya sabe la respuesta es del 14,02 % (con ayuda de cálculo exacto).
4. **Aprender sin apartar casi la mitad de los casos.** Se puede, si se usa al azar la mezcla de reglas aprendidas y no solo la última. Es una versión de un método conocido.
5. **Riesgo de una cadena de mejoras.** Los riesgos medidos por separado no se pueden sumar. Con los mismos casos y la misma confianza, medir la cadena final contra el original nunca da peor garantía que sumar las de los pasos.
6. **Alarma de cambios.** Hay un detector con falsas alarmas acotadas. La garantía exige que el riesgo no pase de lo prometido en ningún momento bueno.
7. **Idiomas.** Probar un modelo comprimido en unos idiomas no permite garantizar otro. La prueba formal supone tablas de entrada y salida separadas; el modelo de 0,5B las comparte. **[R]**

## 2. Qué se ha medido

| Tema | Resultado | Lo que hay que decir siempre al lado |
|---|---|---|
| Votos | 3,40 votos por caso: 69 % menos que 11 fijos y 51 % menos que 7 | Lo logra una regla ya conocida. No incluye auditoría |
| Votos, contando auditoría | Entre el 17 y el 42 % menos que 7 votos fijos sin auditar (DEDUCIDO) | El «92 %» compara con un panel de 51 votos; no debe usarse solo |
| Contexto, método estricto | 34,7 % menos de texto que leerlo todo, si se cumple el riesgo en cada tipo de pregunta **[R]** | Es desarrollo, sin confirmar. El 46,5 % solo vale para la mezcla |
| Contexto, mirando todos los documentos | 56,6 % menos con la misma exigencia **[R]** | Conviene si mirar es barato, por ejemplo en local |
| WL28 | Capa de salida un 10 % menor que Q5_K; el modelo servido, solo un 0,8 % | Q5_K es una reimplementación propia. En ruso WL28 se desvía más |
| Reparto de bits | La mejora real fue el 72–76 % de la prevista | Un solo modelo. Los daños no se suman |
| Comprimir sin pérdida | Archivo GPTQ un 26,6 % menor | Sumado por partes, en el 0,5B. Unas tres cuartas partes salen del vocabulario |
| Leer menos pesos | 40 % menos de bits con referencia de 16 bits, 15 % con 8 y 0 % con 4 | Simulado; sin medir tiempo ni energía |

El núcleo común, en su examen, empató con reglas sencillas en votos y en documentos con selector, y perdió un 12 % en documentos sin selector.

## 3. Qué ha resultado falso o se retira

- **«Todo está resuelto y comprobado».** No: casi todo lo marcado [R] sigue sin segunda revisión.
- **«Basta con que el acierto total no baje».** El selector E acierta más en conjunto (41,6 % frente a 30,1 %), pero estropea 141 de 3.205 respuestas que antes estaban bien (4,4 %). No cumple un límite del 1 ni del 2 % de fallos añadidos.
- **«A EXL3 solo le queda un 3 % de margen».** Eso valía para un caso ideal. Tampoco hay prueba de que podamos ganarle: hoy no se le gana.
- **«Se puede acertar la palabra sin leer todas las capas, con garantía».** No se certificó ninguno de 768 casos con el método probado. No descarta otros.
- **«0,2 % más de conversaciones con WL28».** Con 24 GB caben las mismas: 209 y 209, según una cuenta de memoria.
- **«Con 700 casos nos va mejor que con 1.100».** La diferencia cabe en el error.
- **«El error de los pesos dice qué compresión es mejor».** No basta: ese orden puede contradecir la calidad real. **[R]**
- **«3,21 bits con riesgo de 1 entre 1.000 por decisión».** Para una tabla ya fijada solo se sabe, con un 95 % de confianza, que falla menos del 2 %.
- **«La fórmula de ventanas es totalmente original».** Rivest publicó en 1977 el caso «todos unos», con la misma regla de lectura.

## 4. Rumbo que recomiendo

**Pasar de «inventar un motor» a «medir y garantizar el ahorro», usando el mejor método disponible aunque no sea nuestro.**

Por qué:
- Las reglas sencillas empatan o ganan a nuestro núcleo.
- La parte más sólida es saber medir el ahorro sin engañarse: riesgo, auditoría y comparación con el rival correcto.
- Nadie ha medido aún la cadena completa ni una factura real. Más teoría no lo sustituye.

**Qué cambiaría esta recomendación:** que lo propio supere con claridad a GPTQ más una regla sencilla. Si no lo hace, lo defendible es un servicio de medición y garantía con métodos conocidos, no un motor propio.

**Qué dejaría en segundo plano:** afinar la rejilla o el reparto de bits, saltarse capas y ampliar la teoría de ventanas. Lo de EXL3 queda abierto con prioridad baja, mirando a los textos de calibración.

## 5. Las 24 preguntas

### Teoría de Interacciones
1. **¿Qué pasa en los bordes de la fórmula de ventanas?** Hay fórmula exacta: (w−1)·⌊(n+1)/(w+1)⌋, con n posiciones y ventanas de ancho w. La regla de leer desde la derecha sigue siendo la mejor sin azar.
2. **¿Ayuda el azar?** Poco: baja como mucho a la mitad el peor desperdicio. Que la regla actual sea la mejor de media está demostrado solo si n ≤ w+1 o w = 2; el resto es conjetura.
3. **¿Y con ruido o costes distintos?** Con errores independientes de tasa conocida hay un método por fases con garantía. Protege de casos malos, pero en cadenas al azar gastó entre 2 y 3 veces más. Si releer repite el mismo error, no hay garantía general.
4. **¿Cuánto más cuesta descubrir que comprobar?** Con 128 posiciones, prometer un 5 % de sobrecoste frente a quien ya sabe la respuesta es imposible hasta 7 fallos tolerados y posible desde 22. Entre 8 y 21 no se sabe.

### Núcleo común
5. **¿Se puede garantizar con menos datos?** Sí. Con riesgo del 2 % y ningún fallo observado bastan 217 casos en vez de 452 si se acierta con la familia de reglas; si no, entre 344 y 412.
6. **¿Se puede arreglar la alarma?** Sí, en simulación avisa cuando el riesgo se duplica o triplica. Puede tardar miles de casos y no se ha probado con datos reales ni se ha integrado en la versión 1.
7. **¿Cuánto se podría ahorrar como máximo?** Sobre la regla sencilla de referencia, hasta un 52 % en votos, un 38 % en documentos con selector y un 71 % sin él. Son techos aproximados, no promesas. **[R]**
8. **¿Cómo auditar más barato?** Parando cada auditoría cuando el resultado ya es seguro y variando el ritmo. Solo lo primero reduce a la mitad los votos por auditoría.

### WeightLab
9. **¿Cómo repartir los bits?** El reparto se calcula bien, pero los daños interactúan. Hay que medir el conjunto elegido y volver a medir los grupos.
10. **¿Hay un mínimo de bits?** Para un modelo concreto no se puede demostrar mirando solo sus pesos. Parece haber margen en la calibración; no se sabe cuánto es aprovechable.
11. **¿Se puede comprimir más sin perder nada?** Sí en GPTQ: 15 % en los índices y 26,6 % en el archivo. En los índices de EXL3, casi nada en las pruebas con datos simulados.
12. **¿Se puede garantizar la calidad?** Solo en los idiomas probados. Para que 29 pasen a la vez con un 90 % de probabilidad hacen falta 243 documentos por idioma si hay un 0,25 % de documentos malos, y 515 si hay un 1 %. **[R]**

### Unir las dos líneas
13. **¿Por qué el núcleo gasta más contexto?** Sobre todo porque no sabe cuándo parar. Se puede recortar buena parte, pero falta confirmarlo con preguntas nuevas.
14. **¿Se pueden leer menos pesos?** Sí, proponiendo varias palabras y comprobándolas juntas, una técnica conocida. No compensa con la referencia de 4 bits probada.
15. **¿Cómo se combinan los riesgos?** Midiendo la cadena final contra el sistema original. Si no se puede, se suman los riesgos medidos dentro de la cadena, nunca los aislados.
16. **¿Cuándo compensa una mejora?** Cuando supera a la mejor alternativa sencilla que cumple la calidad, después de descontar fallos, auditoría y desarrollo. Las cifras en dólares usan precios supuestos.

### Dudas pendientes
17. **¿Qué preguntas quedan?** De 52 reunidas, 22 tienen respuesta completa, 1 provisional y 6 en parte. Quedan 23 abiertas.
18. **¿Qué cifras se pueden contar?** Las de la sección 2, siempre con su rival y su límite. No se puede decir que ganamos a EXL3 o llama.cpp, ni que ahorramos energía o dinero.
19. **¿Hay algo nuevo?** No podemos certificarlo. Frase defendible: «Extendemos a cualquier umbral el análisis de Rivest, midiendo el exceso sobre el certificado; no hemos encontrado antes esta fórmula».
20. **¿Se han recuperado XXXIII y XLIII?** Los originales, no. XXXIII está casi reconstruida y su resultado es malo: gasta 5,05 veces más lecturas que XXX. Lo de XLIII sigue siendo conjetura.

### Llevarlo a la práctica
21. **¿Qué mercado?** Operadores de agua que pagan análisis externos, como primera opción para preguntar. No hay cliente ni ahorro demostrado.
22. **¿Qué piloto?** Pedir 3 votos y, si no coinciden, 2 más. Hacen falta unos 27 pares de lotes (5.400 casos) si también se juzga el plazo, con una variación supuesta del 20 %. **[R]**
23. **¿Con qué datos?** Empezar por Galaxy Zoo y seguir con MuSiQue. Antes hay que medir en la parte de desarrollo cuánto se podría ahorrar.
24. **¿Cabe probar juntas las dos líneas en este equipo?** Parece que sí, con un modelo de 1.5B, pero falta espacio y la forma de ahorrarlo no se ha probado. Tampoco hay un selector fijado, así que hoy no puede empezar.

## 6. Dudas que siguen abiertas

**Deciden el proyecto**
- ¿Funciona la cadena completa, incluida la reducción de revisiones?
- ¿Cuánto dinero, tiempo y energía ahorra por respuesta correcta?
- ¿Queda margen para ganar en Galaxy Zoo y MuSiQue?
- ¿Se confirman con datos nuevos el método de contexto, la regla de votos de dos señales y la alarma?
- ¿Pagaría alguien por esto?

**De teoría, sin urgencia**
- ¿Es la regla de ventanas la mejor de media en todos los casos?
- ¿Se puede prometer el 5 % de sobrecoste entre 8 y 21 fallos?
- ¿Cuál es el valor exacto con azar en cadenas largas?
- ¿Se puede acotar cuánto interactúan los daños al comprimir?
- ¿Es nueva la fórmula de ventanas?

**Sin repetir o sin comprobar**
- La tabla de ahorro del azar (9,8–13 %) y las simulaciones de alarmas y del piloto.
- Unos avisos de desbordamiento en una simulación secundaria de ruido.
- La enumeración de las 26 filas Walsh.
- Que los votos lleguen en orden al azar.

La versión 2 del núcleo está en desarrollo aparte. No he evaluado sus resultados y no cuentan aquí.

## 7. Los tres pasos siguientes

1. **Fijar las reglas antes de medir.** Tú decides qué es un «fallo».
   - *Mi propuesta:* limitar las respuestas que el original acertaba y el nuevo sistema estropea, y publicar además las que gana y el balance. Prometerlo por cada grupo reconocible, no solo de media.
   - También hay que elegir un selector y dejarlo congelado, y dar un solo uso a la parte «dev» de MuSiQue, que ahora tiene dos.
2. **Medir cuánto se puede ahorrar, solo en desarrollo.** En Galaxy Zoo y MuSiQue. Si el techo no llega al 5 %, no se abre ese examen.
3. **Hacer una prueba conjunta única.** Comparar el original, cada línea sola, las dos juntas y GPTQ con una regla sencilla; añadir GPTQ con nuestro selector para saber qué pieza aporta. Publicar aciertos ganados, perdidos y balance, además de tiempo, memoria y coste donde se puedan medir de verdad.
   - Esta prueba no cubre el ahorro en revisión, que necesitará la suya.

**Sin programar nada, en paralelo:** pedir una factura de agua desglosada y enseñar la fórmula de ventanas a un especialista, citando a Rivest (1977).

## Dónde está el detalle

En la carpeta "nucleo_comun/investigacion":
- "critica/CRITICA.md": contradicciones entre áreas. Prevalece sobre los cierres cuando no coinciden.
- "ventanas_cierre/CIERRE.md", "nucleo_cierre/CIERRE.md", "compresion_cierre/CIERRE.md", "union_cierre/CIERRE.md", "dudas_cierre/CIERRE.md" y "producto_cierre/CIERRE.md": demostraciones, cifras y límites de cada área.
