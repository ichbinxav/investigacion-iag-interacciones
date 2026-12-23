# Laboratorios y diagnóstico: qué información basta (23-12-2026)

## Respuesta
**Se pueden hacer bastantes menos ensayos con garantía, pero eso no es ahorrar lo mismo en dinero ni en energía. Y ninguna cifra de aquí vale para pacientes: falta un estudio clínico.**

- **Cribado mezclando muestras: es donde mejor funciona.** Damos los dos certificados, exactos si el ensayo no falla: «basta» y «con menos no se puede». Con hasta 16 muestras por mezcla y una prevalencia del 1-5 %, el método adaptativo gasta un 23-27 % menos ensayos que el mejor de una, dos o tres fases. Es solo cálculo y simulación, y cuesta más rondas de espera. Si el ensayo deja escapar un 2 % y se confirma cada positivo, baja al 12-18 % y se pierden más positivos.
- **Ya no queda mucho por debajo.** Con esas mezclas de 16 y prevalencia del 2 % o más, ese método está a menos de un 8 % de un suelo demostrado. Al 0,5-1 % la distancia es del 26-33 %, y no sé si se puede cerrar.
- **Panel por pasos:** 0,69 determinaciones por persona, frente a 1,44 de la regla refleja «nada o el panel entero» (un 52 % menos). Pero pincha a **más** gente: 40,9 % frente a 36,1 %.
- **Aquí manda el pinchazo.** En cuatro análisis comunes, entre el 63 y el 95 % de la huella de carbono es la toma de muestra. Quitar una determinación del mismo tubo ahorra poco. Quitar la visita, sí.
- **Lo que no se puede prometer:** un 50 % de energía o de dinero, ni «diagnóstico certificado». Lo certificado es coincidir con el panel completo, no acertar la enfermedad.

**Qué vendería:** un auditor de reglas para el programa que ya gobierna los analizadores. Diría qué pruebas no cambian la decisión, cuántos casos faltan para demostrarlo y cuándo volver al panel completo. Lo compraría antes el fabricante de ese programa que el hospital.

## 1. Qué decide y qué usa
| Caso | Respuesta necesaria | Hoy | Mínimo que basta |
|---|---|---|---|
| Cribado de una infección rara | Quién es positivo | Una a una, o mezcla en dos fases | Un ensayo por positivo y uno por cada g negativos (demostrado abajo) |
| Panel para decidir un seguimiento | Un sí o no | Panel entero, o regla refleja | Lo que impida que la puntuación cruce el umbral |
| Resultado calculado (LDL, cocientes) | Un número | A menudo ya se calcula | Ninguna medida nueva, si se acepta la fórmula |

**Qué se hace ya.** CONOCIDO:
- Mezclas de Dorfman, incluso con tamaño adaptado. En 133.816 muestras ahorraron cerca del 76 % de los ensayos frente a una a una ([Barak y otros](https://medrxiv.org/content/10.1101/2020.10.16.20213405v1.full-text); visto solo en el buscador).
- Reglas reflejas, como medir T4 libre solo si la TSH se sale ([Universidad de Míchigan](https://mlabs.umich.edu/tests/tsh-reflex-ft4-and-ft3-indicated); visto en el buscador).
- Programas intermedios con reglas y validación automática ([ejemplo](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC9577123/); visto en el buscador).

**Cuánto queda.** Una revisión estima un 20,6 % de pruebas pedidas de más, y también un 44,8 % de pruebas necesarias que **no** se piden ([Zhi y otros, 2013](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC3829815/); visto en el buscador). Un producto honesto a veces dirá «mida más».

## 2. Mezclas: los dos certificados
**Hipótesis.** n muestras; cada mezcla lleva como mucho g; el ensayo dice sin error si hay algún positivo. P es el número de positivos y N el de negativos.

**Teorema 1 (DEMOSTRADO).** Una vez conocida la verdad, el menor número de ensayos que la prueba es exactamente C = P + ⌈N/g⌉.

1. *Negativos.* Si un negativo no está en ninguna mezcla negativa, todas sus mezclas ya son positivas. Volverlo positivo no cambia ninguna respuesta, así que no está probado. Cada negativo necesita una mezcla negativa, y cada una cubre como mucho g: hacen falta al menos ⌈N/g⌉.
2. *Positivos.* Si volver negativo a un positivo no cambia nada, tampoco está probado. Cada positivo necesita una mezcla en la que sea el único positivo. Dos positivos no pueden compartirla: hacen falta al menos P, todas distintas de las anteriores.
3. *Se alcanza* probando cada positivo solo y agrupando los negativos de g en g. ∎

Comprobado por búsqueda completa en todos los casos de hasta 4 muestras y todos los topes g (MEDIDO).

**Teorema 2 (DEMOSTRADO).** Si las muestras son positivas de forma independiente con probabilidad p, cualquier método sin errores, adaptativo o no, gasta de media por muestra al menos max{ h(p), p + (1−p)/g }, con h(p) = −p·log₂p − (1−p)·log₂(1−p).

1. Al acabar, sus ensayos forman un certificado. Por el teorema 1 son al menos P + N/g; se toma la media.
2. Las respuestas sí/no identifican el resultado y forman un código sin prefijos, cuya longitud media no baja de la entropía, n·h(p) (Shannon, CONOCIDO). ∎

No reclamo novedad: son argumentos habituales en pruebas por grupos.

**Resultado, g = 16, ensayos por muestra** (cuenta exacta; el adaptativo coincide con una simulación de 100.000 muestras por fila, sin ningún resultado equivocado):

| Prevalencia | Suelo | Dos fases, óptimo | Tres fases, óptimo | Adaptativo encajado | Ahorro frente al mejor | Por encima del suelo |
|---|---|---|---|---|---|---|
| 0,1 % | 0,063 | 0,078 | 0,071 | 0,067 | 5,0 % | 5,6 % |
| 0,5 % | 0,067 | 0,139 | 0,102 | 0,085 | 16,5 % | 26,3 % |
| 1 % | 0,081 | 0,196 | 0,139 | 0,107 | 22,8 % | 32,8 % |
| 2 % | 0,141 | 0,274 | 0,209 | 0,152 | 27,1 % | 7,8 % |
| 5 % | 0,286 | 0,426 | 0,377 | 0,288 | 23,6 % | 0,6 % |
| 10 % | 0,469 | 0,594 | 0,586 | 0,473 | 19,4 % | 0,7 % |
| 20 % | 0,722 | 0,821 | 0,876 | 0,728 | 11,4 % | 0,8 % |

El método encajado es CONOCIDO: si una mezcla sale positiva, se prueba una parte de ella. No he comparado con diseños en matriz ni con otros de dos fases más finos.

**Dónde se pierde:**
- **Espera.** Hasta 5 ensayos seguidos por bloque, frente a 2 o 3 fases. En una PCR de horas, puede no compensar.
- **Prevalencia mal estimada.** Un tamaño de 15, pensado para el 0,5 %, gasta 0,60 si la real es del 5 % y 1,03 si es del 20 %: peor que una a una.
- **Ensayo que falla.** Con un ensayo que deja escapar un 2 % de los positivos (errores independientes, 150.000 muestras simuladas), todo empeora, y el suelo de arriba ya no vale:

| Prevalencia y método | Ensayos por muestra | Positivos perdidos |
|---|---|---|
| 1 %, dos fases | 0,198 | 4,7 % |
| 1 %, tres fases | 0,138 | 6,2 % |
| 1 %, adaptativo | 0,106 | 5,6 %, y cerca del 4 % de los avisos son falsos |
| 1 %, adaptativo confirmando | 0,114 | **10,1 %** |
| 5 %, dos fases | 0,419 | 4,5 % |
| 5 %, tres fases | 0,369 | 5,7 % |
| 5 %, adaptativo | 0,281 | 6,4 %, y cerca del 3 % de los avisos son falsos |
| 5 %, adaptativo confirmando | 0,324 | **8,6 %** |

  Si se confirma cada positivo, el ahorro frente a tres fases baja al 18 % y al 12 %, y se escapan más enfermos. **A igual número de positivos perdidos, el ahorro no está demostrado.** En la primera ejecución conté mal los reensayos de dos fases; está corregido y repetido.
- **Dilución.** No está en la cuenta. Hay que medirla en cada ensayo.

## 3. Panel por pasos
**Datos.** Los de diabetes de scikit-learn: 442 personas con analítica real. Ajuste 142, calibración 150, examen 150; 200 repartos de las mismas personas, así que no son 200 pruebas independientes. Decisión: si la puntuación con el panel completo pasa el umbral de seguimiento. Edad, sexo, IMC y tensión son gratis; se pagan colesterol total, HDL, triglicéridos y glucosa.

**Primer hallazgo (MEDIDO).** El LDL de estos datos es la fórmula de Friedewald (R² = 0,999999): no aporta ninguna medida. El cociente se deduce casi entero (R² = 0,958).

**Certificado de suficiencia, con riesgo.** Discrepancia con el panel completo de 5 % como mucho, con 95 % de confianza sobre la calibración. Exige pacientes futuros parecidos y elegir la regla en un orden fijado antes.

| Método, con el mismo certificado | Determinaciones | Personas pinchadas | Discrepancia real | Seguimientos perdidos |
|---|---|---|---|---|
| Panel completo | 4 | 100 % | 0 | 0 |
| Mejor panel fijo | 2,95 | 100 % | 0,9 % | no medido |
| Nada o todo (regla refleja) | 1,44 | **36,1 %** | 1,8 % | 5,5 % |
| Triglicéridos y, si hace falta, todo | 0,90 | 39,4 % | 1,7 % | 4,7 % |
| Paso a paso | **0,69** | 40,9 % | 1,8 % | 4,6 % |

- El criterio previo se cumple: 76 % menos determinaciones que el mejor panel fijo. **Pero ese rival era flojo.** El justo es la regla refleja, añadida después de ver el primer resultado: 52 % menos.
- El riesgo real pasó claramente del 5 % en 1 de 200 repartos.
- **El 5 % engaña.** Se pierde cerca del 5 % de los seguimientos, aunque la discrepancia total sea del 1,8 %. En clínica hay que certificar los falsos negativos aparte.
- **La referencia tampoco es la verdad.** Frente a la evolución real de los pacientes acierta el 82,8 %; sin analítica, el 80,2 %; diciendo siempre «no», el 75,0 %. Parte del ahorro se debe a que este panel decide poco.

**Certificado exacto por paciente (DEMOSTRADO).** Sea la puntuación una suma de términos wᵢxᵢ, con cada xᵢ dentro de un rango conocido y cualquier combinación posible.
- *Basta:* un conjunto de pruebas S decide si, y solo si, la puntuación queda al mismo lado del umbral con lo no medido en su peor extremo. Si no, los dos extremos son posibles y dan respuestas distintas.
- *Mínimo:* para demostrar un «sí», cada prueba aporta wᵢxᵢ menos su peor valor. Coger las k mayores da el total más alto posible con k pruebas; por tanto, la primera k que llega al umbral es mínima. El «no» es simétrico. ∎ Con costes desiguales es un problema de mochila y ese orden ya no sirve.

Con rangos amplios (supuestos por mí, no de un fabricante) salen **3,13 determinaciones de 4**, y el mínimo conociendo ya el resultado es 2,74 (MEDIDO). Es decir: sin aceptar riesgo, ningún método con esos rangos ahorra más de un 31,5 % de media. Con los rangos vistos en 142 personas baja a 1,92, pero el 4,5 % de los pacientes se sale de ellos y el certificado deja de valer.

**Cuántos casos hacen falta (DEMOSTRADO).** Sin ningún fallo, con 95 % de confianza: 59 para certificar un 5 %, 299 para un 1 % y 2.995 para un 0,1 %, porque (1−r)ⁿ ≤ 0,05. Si se certifican falsos negativos, cuentan solo los positivos: con prevalencia del 1 %, 299 positivos son unas 29.900 personas.

## 4. De ensayos a dinero y energía
- **Dinero (DEDUCIDO).** El paso a paso ahorra 0,75 determinaciones frente a «nada o todo», pero añade 0,048 extracciones. Solo gana si una extracción cuesta menos de unas 15,5 determinaciones, y sin contar la espera ni las rondas (0,69 frente a 0,36 por persona).
- **Huella (CONOCIDO, leído).** La toma supone el 63 % en el hemograma, 95 % en coagulación, 90 % en urea y electrolitos y 94 % en gases. La electricidad del análisis, entre 0,2 y 1,4 g de CO₂e por prueba ([MJA, 2020](https://www.mja.com.au/journal/2020/212/8/carbon-footprint-pathology-testing)).
- **Energía del analizador: no demostrado.** El consumo publicado por un [fabricante](https://www.siemens-healthineers.com/fi/about/sustainability-ehs/in-vitro-diagnostics) va por semana, no separa reposo y trabajo. Un analizador encendido sigue gastando con menos pruebas; solo bajaría apagando equipos o turnos.
- **Lo que gasta el método:** unas pocas comparaciones por paciente. El coste serio es calibrar con paneles completos y auditar. Auditar el 5 % con el panel entero sube el paso a paso de 0,69 a unas 0,86 determinaciones (DEDUCIDO).

## 5. Adaptador, aparato y cliente
- **Adaptador.** Estado: resultados ya obtenidos. Acciones: pruebas posibles, con su coste, si comparten tubo y su espera. Fallo: decisión distinta de la del panel completo, **con los falsos negativos aparte**. Para mezclas hace falta otro estado: grupos pendientes y tamaño de cada uno. El contrato actual supone repetir la acción habitual hasta el final y no contempla rondas ni lotes.
- **¿Cabe?** El cálculo sí: 16 combinaciones de pruebas y una tabla pequeña. Iría en el programa intermedio, no dentro del analizador. Las mezclas exigen además un robot que las prepare y siga cada muestra. No lo he probado en ningún equipo.
- **Quién compraría (CONJETURA).** Primero, fabricantes de programas de laboratorio y centros de cribado o bancos de sangre; después, grandes laboratorios. El hospital que cobra por prueba tiene poco motivo.
- **Permisos.** Si la regla decide sobre pacientes, lo normal es que cuente como producto sanitario. Hay que consultarlo con un especialista. Entrada más fácil: auditar en paralelo, sin tocar decisiones.

## 6. Qué falta
1. Cerrar el hueco del 26-33 % con prevalencias del 0,5-1 % y mezclas de 16.
2. Dilución y errores que se repiten en la misma muestra.
3. Un registro real con paneles completos, fechas, tubos y costes, y un certificado propio de falsos negativos.
4. Comparar con diseños en matriz y con las reglas que use el cliente.

**Repetir:** `mezclas.py`, `panel.py` y `extra.py`; salidas en `salida.txt` y `salida_extra.txt`; criterio previo y su añadido en `CRITERIO.md`. Los avisos numéricos de `panel.py` salen de la biblioteca de álgebra; todos los resultados son finitos.
