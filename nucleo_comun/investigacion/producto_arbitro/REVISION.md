# Revisión de «Llevarlo a la práctica» (23-12-2026)

## Resultado
Los cuatro trabajos existen (ninguno es null). **Las demostraciones aguantan.** Lo que falla son datos, huecos entre teorema y uso, y cosas omitidas.

1. **Falso (datos):** Galaxy Zoo publicado no tiene «99.000 galaxias con 40 votos o más». Hay 92.960, y en desarrollo solo el 36,3 % llega a 40 (mínimo 20, mediana 38).
2. **Grave (datos y cuatro brazos):** el examen de MuSiQue ya preparado no está limpio. Sale de la parte de entrenamiento, repartida pregunta a pregunta. Simulado dentro de desarrollo, el 93,3 % de una mitad comparte alguna subpregunta con la otra. El examen real no se ha abierto.
3. **Omisión (cuatro brazos):** el antecedente publicado contiene una interacción de **−4,4 puntos** (Mistral, 2Wiki). El informe solo cita las tres casi nulas o positivas.
4. **Omisión (piloto):** su propio "plan.txt" contiene una regla que ahorra más que la recomendada, también sin cambios: 37,2 % frente a 35,4 %.
5. **Hueco (mercado):** los datos nacionales sí dicen algo sobre paquetes. Al menos el 53 % de las zonas que midieron mercurio no superó en 2024 los cortes en ninguno de ocho metales.

## 1. Mercado
- **T1, T2 y T3: se sostienen.** Rehechas a mano. Son elementales.
- **Porcentajes: correctos.** 1−261/7.772 = 96,64 %, y así los demás. En el anexo oficial confirmé las zonas de mercurio, níquel, plomo, selenio y cadmio y los totales de mercurio y níquel. No cotejé cada clase por intervalo.
- **Ley: se sostiene**, leída en el BOE (anexo VII, parte D). Matiz omitido: quien ya tenía una reducción autorizada al entrar en vigor la norma quedó exento de volver a pedirla durante tres años. Parte del ahorro puede estar ya cogido.
- **Facturas: se sostienen**, leídas en TED, sin IVA. Omisión: en Taibilla los cinco lotes se estimaban en 7,52 M€ y se adjudicaron por 3,77 M€, con 3 o 4 ofertas cada uno. La estimación puede incluir prórrogas, pero apunta a un precio ya muy competido.
- **EPA: se sostiene**: mediana 39 %, 300–36.500 $ y estudio de 6.000–10.000 $.
- **Poca competencia: hueco.** Florida, por ejemplo, tiene un programa público que revisa historial y vulnerabilidad y concede exenciones ([Florida DEP](https://floridadep.gov/water/source-drinking-water/content/monitoring-reduction-program)). No es un producto, pero hace parte del trabajo. Mis búsquedas tampoco encontraron un producto europeo; eso no prueba que falte.
- **Cifra británica: sin comprobar.** El documento también me dio error.

### Añadido: cota para paquetes [DEMOSTRADO; aplicación DEDUCIDA]
**Hipótesis.** Z zonas midieron el parámetro 1. Cada resultado pertenece a una zona. K_j resultados superan el corte del parámetro j. **Enunciado.** Al menos Z − ΣK_j de esas zonas no tienen ningún exceso medido en ningún parámetro.
**Prueba.** Las zonas con exceso en j son como mucho K_j. Las que tienen alguno son como mucho ΣK_j, por la unión. Se restan. ∎ Es elemental.
**Cifras.** Antimonio 20, arsénico 1.292, cadmio 631, cobre 152, mercurio 261, níquel 352, plomo 898, selenio 32: suman 3.638. Quedan 7.772 − 3.638 = 4.134 zonas (53,2 %). Sin arsénico ni plomo, 6.324 (81,4 %).
**Límites.** Un solo año; el corte es el 50 % del límite (cadmio, 20 %); una zona puede no haber medido los ocho; no se sabe si esos metales forman un paquete de factura. Para eliminar el parámetro hace falta el 30 %, no el 50 %.

## 2. Piloto
- **T1–T6, T8 y T9: se sostienen.** T6 vale también si el método ahorra **menos** de g en cada par: bajar cualquier x_i solo puede subir el valor p.
- **T7: hueco de redacción.** El beneficio mínimo es **esperado**, no garantizado en N casos concretos.
- **Binomiales: recalculadas.** 1.200/6 aprueba el 4,51 % con riesgo del 1 % y el 96,67 % con 0,25 %. Falsa parada: 4,38 %.
- **La regla A no es la mejor sin cambios.** Tras 3 votos distintos de AAA se puede comprar el cuarto y parar con 3 a 1. "plan.txt": 3,139 votos frente a 3,231. En B ocurre igual: ventaja de 2, 2,183 votos frente a 2,237, con la misma tasa de cambios. Piden más rondas, que quizá compensen, pero había que decirlo y usarlas como rival.
- **Contradicción comercial.** El piloto suspende si «el rival sencillo ahorra lo mismo», y el modo A **es** una regla sencilla conocida: parar cuando la mayoría está decidida aparece como simple referencia en [Boyarskaya e Ipeirotis, 7.6](https://arxiv.org/html/2111.06390v4). Solo se vende el servicio.
- **El 92 % es optimista.** No incluye el criterio de plazo ni el de rival. Si el plazo tuviera potencia del 90 %, solo se garantizaría 1 − 0,08 − 0,10 = 82 %.
- **Los «44 votos»: hueco.** Los casos auditados reciben los 5 votos. Si se entrega esa respuesta, el riesgo efectivo es 0,8 × 1 % y el umbral sube a 0,44/0,008 = 55 votos. No cambia la recomendación.

## 3. Datos
- **T1, T2 y T3: se sostienen.** Comprobé el ejemplo ABA y las cotas 3α y 2α.
- **Pero T1a no se aplica del todo a Galaxy Zoo.** Pide que el número de votos no dependa de las respuestas. El reparto inicial cumplía. El catálogo publicado, no: los autores descartan a voluntarios **por lo que respondieron** («artefacto» en más de la mitad), un 11 % de los votos ([artículo](https://ar5iv.labs.arxiv.org/html/2102.08414)). En desarrollo el número de votos y la fracción de artefactos tienen correlación de rangos −0,11; las medias por tramos apenas cambian (11,4 % a 10,7 %). El sesgo parece pequeño, pero «barajar es legítimo» no queda demostrado. Sigue siendo válido para «¿coincide con los votos guardados?».
- **Recuentos:** resuelta una duda del informe. Son enteros; empatan en cabeza el 1,1 %.
- **MuSiQue: tamaños correctos**, leídos en la tabla del artículo. El reparto propuesto (aprender en entrenamiento, examinar en «dev») evita la fuga, pues los autores quitaron ese solape. Pero cambia la dificultad: 2, 3 y 4 pasos pasan de 72/22/6 % a 52/31/17 %. La garantía del núcleo, que pide casos del mismo origen, no se traslada.
- **Tamaños de riesgo: correctos.** Exactos: 2.546, 1.271 y 506; con la cuarta parte, 913, 456 y 181.
- **«El riesgo manda sobre el coste»: falso como regla general.** Con promesa del 5 % y ahorro del 5 % en documentos, el coste pide 570 y el riesgo 506; con riesgo real de una cuarta parte, 181.
- **NHANES, contadores y Serengeti: sin comprobar** más allá de lo citado. AFABench sí dice que CAE-S está entre los mejores en Diabetes.

## 4. Cuatro brazos
- **T1–T4: se sostienen.** La cota de T3 se alcanza en (0,1,1,0) y (1,0,0,1).
- **Potencias: correctas**: 87, 80 y 73 % rehechas a mano.
- **Interacción «desde 4 o 5 puntos»: hueco.** Supone discordancias del 20 % e independencia: 2,8·√(0,4/1.700) = 4,3. Con el peor caso de su propio T3 serían 2,8·√(0,8/1.700) = 6,1.
- **Antecedente mal resumido.** Tablas 5 y 7 de [2508.00305](https://arxiv.org/html/2508.00305v1), Mistral en 2Wiki: 18,89 − 12,79 − 24,98 + 14,44 = **−4,44 puntos** de F1. El artículo no da intervalos, así que no prueba una interacción; sí impide insinuar que siempre es casi cero.
- **Examen contaminado.** Las 1.707 preguntas no comparten subpreguntas entre sí, pero en la simulación el 86,3 % de ellas comparte alguna con media mitad de desarrollo. Un selector ajustado en desarrollo ya habría visto piezas del examen.
- **La muestra es más fácil que el banco.** Elegir sin solape deja 77,7/19,9/2,5 % de 2, 3 y 4 pasos, frente a 71,8/22,2/6,0 %. Las de 4 pasos caen a menos de la mitad y no se avisa.
- **El control BB mezcla dos cambios.** Si falla E no se sabe si sobran nuestros pesos o nuestro selector. Se decide sobre el paquete, no sobre cada pieza.
- **«Pierde» no es «no demuestra que no pierde».** El resumen los confunde. La última fila del informe lo corrige, pero choca con la de «Falla B: solo Interacciones». Propuesta: decidir en contra solo si el intervalo entero queda por debajo de −3.
- **Disco:** ahora hay 1,7 GB libres, no 2,2; faltarían unos 3,2. Tiempos y pico, sin comprobar.

## Qué cambiar
1. MuSiQue: repartir por **grupos conectados** o usar «dev», sin solape con entrenamiento, avisando del cambio de dificultad. No abrir el examen actual como prueba limpia. Al abrirlo, publicar el resultado por pasos.
2. Galaxy Zoo: presentar la prueba como coincidencia con votos guardados y no prometer 40 votos por caso.
3. Piloto: añadir la parada voto a voto como rival y simular también el plazo.
4. Agua: pedir en la primera factura el precio del paquete de metales. La cota conjunta justifica preguntarlo, no construirlo.

## Cálculos y límites
El primer turno no llegó en 9 minutos; el segundo intento sí, y después otro. "comprobar.py", "comprobar.txt", "galaxia.py", "galaxia.txt". Solo se usó desarrollo y no se abrió ningún examen. No repetí las simulaciones del piloto ni el miniensayo: cotejé sus programas y salidas. Los PDF consultados quedaron en carpetas temporales, no en el proyecto.
