# Entrenamiento de modelos: dónde se va la energía y cuánto se puede ahorrar

## Respuesta
- **Ahorrar el 50 % de toda la energía de entrenar no está demostrado, y parar antes no basta por sí solo.** En el caso publicado con mejor desglose (OLMo y afines), las pruebas previas son el 33 % de la energía y el entrenamiento final el 67 %. Aun eliminando todas las pruebas se ahorraría un 33 %.
- **Sí es alcanzable en una parte:** búsquedas de configuración que hoy entrenan todo hasta el final. Pero eso ya lo hacen métodos conocidos (eliminación sucesiva, Hyperband, ASHA).
- **Mi idea perdió.** Descartar por margen no mejoró a esos métodos y no cumplió el criterio previo. Ahorro adicional frente al rival habitual: **no demostrado**.
- No he medido vatios. Las cifras de la prueba son trabajo de cálculo, no energía.

## 1. En qué se va
| Dato | Fuente | Tipo |
|---|---|---|
| Desarrollo 459 MWh; entrenamientos finales 913 MWh. Solo cuenta GPU (con PUE), sin el resto del servidor | [Morrison y otros](https://arxiv.org/html/2503.05804), leído con extracción automática | CONOCIDO |
| La GPU consume más del 85 % de su máximo entrenando y cerca del 15 % al guardar copias | Mismo artículo | CONOCIDO |
| BLOOM: modelos intermedios 35,8 t de CO2; modelo final 24,7 t (433 MWh); evaluación 2,46 t | [Luccioni y otros](https://arxiv.org/abs/2211.02001), texto extraído | CONOCIDO |
| Los finales publicados fueron cerca del 9 % del gasto de I+D en cálculo de OpenAI en 2024. Es dinero estimado, no energía, y el resto no es todo desperdicio | [Epoch AI](https://epoch.ai/data-insights/openai-compute-spend), leído con extracción automática | CONOCIDO, muy incierto |
| En un centro para modelos de lenguaje, evaluar es el 92,9 % de los trabajos y el 0,8 % de los recursos. En HumanEval, solo cerca de la mitad del tiempo es cálculo en GPU | [Hu y otros](https://arxiv.org/html/2403.07648), leído con extracción automática | CONOCIDO |
| En ese centro, las GPU son unos 2/3 de la potencia del servidor | Mismo artículo | CONOCIDO |

## 2. Qué es evitable y qué se hace ya
- **Ejecuciones malas o demasiado largas: la mayor oportunidad.** CONOCIDO: en un centro de Microsoft, los trabajos cancelados o fallidos usaron cerca del 55 % del tiempo de GPU, y cerca del 75 % de los terminados estaban a un 0,1 % de su mejor pérdida con el 40 % de las épocas ([Jeon y otros](https://arxiv.org/pdf/1901.05758), texto extraído). Dos avisos: cancelar puede ser una buena decisión, y cerca del 80 % necesitó todas las épocas para llegar a su mínimo.
- **Parar antes ya es práctica conocida.** Una época para todas y seguir con las mejores dio resultados similares a métodos más complejos con un orden de magnitud menos de cálculo ([Egele y otros](https://arxiv.org/abs/2307.15422), resumen). El MIT comunicó un 80 % menos de energía en sus estudios ([noticia](https://www.ll.mit.edu/news/ai-models-are-devouring-energy-tools-reduce-consumption-are-here-if-data-centers-will-adopt), solo vista en el buscador). Ese 80 % es del entrenamiento con búsqueda, no de un entrenamiento único.
- **Datos repetidos: depende del corpus.** Quitar repeticiones semánticas permitió retirar el 50 % de LAION con poca pérdida, pero dio un 15 % de eficiencia en C4 ([SemDeDup](https://arxiv.org/pdf/2303.09540v2), visto en el buscador). No se puede trasladar el 50 % a texto ya limpio.
- **Aviso sobre los rivales flojos.** Seis métodos de entrenamiento eficiente perdieron su ventaja frente a un entrenamiento normal con el paso bien reducido hasta el final ([Kaddour y otros](https://arxiv.org/abs/2307.06440), resumen).
- **Evaluaciones: poca palanca sobre el total.** Con un 0,8 % de los recursos, ni eliminarlas llega al 1 %. Importa más donde se evalúa mucho y se entrena poco.

## 3. Matemáticas
**Límite 1, reparto (DEMOSTRADO; es la ley de Amdahl).** Sea E la energía total, f la fracción de las búsquedas, s la parte ahorrada de ellas, a la de lo demás y h el gasto del método dividido por E. El consumo nuevo es f(1−s) + (1−f)(1−a) + h, así que el ahorro es fs + (1−f)a − h. Como s ≤ 1, si a = 0 el ahorro no pasa de f. Por tanto, **sin tocar lo demás, f < 50 % hace imposible ahorrar el 50 %**.

Aplicado (DEDUCIDO; supone energía proporcional al trabajo, máquina apagada o reutilizada y que nadie podaba ya):
- Con f = 33,5 % y s = 74 % (la eliminación sucesiva de mi prueba), el total baja un 24,7 %. Para llegar al 50 %, el entrenamiento final tendría que gastar además un 38 % menos.
- Con f = 91 % (la cifra de OpenAI, leída como si fuera energía), haría falta que el 75 % de ese gasto fuese búsqueda sin podar. No hay datos que lo apoyen.
- Si la máquina liberada queda encendida y sin uso, su consumo fijo no se ahorra. Si se usa para probar más configuraciones, mejora el resultado pero no baja el consumo.

**Límite 2, no hay parada segura sin suposiciones (DEMOSTRADO).** Hipótesis: notas finales en [0, 1], curvas arbitrarias y un método determinista que solo ve lo entrenado. Supongamos que devuelve i, con nota final v < 1, y que paró j antes del final. Cambiamos solo la nota final no vista de j a 1. El método ve lo mismo y devuelve i, pero pierde 1 − v. Luego no puede garantizar una pérdida menor. *Caso pequeño:* dos curvas, A = (0,6; 0,7) y B = (0,5; ?). Parar B tras el primer paso falla si B termina en 1.

**Condición que sí basta (DEMOSTRADO).** Si se sabe que ninguna nota sube más de L por época, una configuración j con nota v en la época r acaba como mucho en v + L(T−r). Si eso es menor que la nota **final** ya conocida de otra, descartar j es seguro. El problema práctico es conocer un L pequeño y verdadero.

**Garantía estadística (DEMOSTRADO; resultado de manual).** Hipótesis: n tareas de ajuste independientes, del mismo origen que las futuras, y M políticas fijadas antes. Para cada una, el límite exacto de Clopper-Pearson al nivel δ/M falla con probabilidad ≤ δ/M. Sumando, alguno falla con probabilidad ≤ δ; fuera de ese caso, toda política aceptada cumple el riesgo α. Con cero fallos se exige (1−α)^n ≤ δ/M, es decir n ≥ ln(M/δ)/(−ln(1−α)). Para M = 18, δ = 5 % y α = 10 %: **al menos 56 tareas**. Es un coste previo que solo compensa a quien repite muchas búsquedas parecidas.

## 4. Prueba (MEDIDO, en trabajo, no en energía)
Criterio escrito antes: "CRITERIO_PREVIO.md". Dieciocho redes pequeñas por tarea, con dígitos de scikit-learn, ruido añadido y 192 ejemplos de entrenamiento. La idea descarta las que quedan lejos de la mejor; el rival conserva un número fijo.

**Resultado formal: no cumple.** Ninguna política, ni mía ni habitual, pudo certificarse con ≤ 10 % de fallos.

**Defecto de la prueba:** el equipo iba lento y el tope de tiempo la cortó en 73 tareas de 400 (36 de ajuste, 37 de examen) y 15 sintéticas. Con 36, ni cero fallos habría bastado (límite 15,1 %). Aun así, más tareas no habrían salvado la idea: su variante más segura falló en 18 de 36, algo casi imposible (unas 10⁻⁹) si su riesgo real fuera del 10 %. Como no se eligió política, no hay cociente de examen A/B ni resultado sintético.

Comparación **exploratoria**, hecha después y con las 73 tareas juntas:

| Método | Trabajo frente a entrenar todo | Pérdida media de acierto |
|---|---:|---:|
| Mi margen (0,2 desde la época 3) | 25,6 % | 2,32 puntos |
| Eliminación sucesiva, factor 4 desde la época 3 | 25,6 % | 1,69 |
| **Eliminación sucesiva, factor 2** | 26,1 % | **1,52** |
| Probar solo 6 al azar | 33,3 % | 2,12 |
| Una época y quedan 6 | 36,6 % | 1,12 |
| Probar solo 9 al azar | 50,0 % | 1,04 |
| Una época y quedan 9 | 52,7 % | 0,51 |
| Una época y queda 1 | 9,8 % | 17,31 |

- **Reducir a la mitad el trabajo cuesta aquí entre 0,5 y 1 punto; reducirlo un 74 %, 1,5 puntos.** No sale gratis.
- **Causa probable (DEDUCIDO):** el orden tras 1, 3 y 9 épocas se parece poco al final (correlación 0,30, 0,58 y 0,84). Una época aquí son solo 6 pasos, así que esto no refuta el resultado publicado de «una época».
- **El criterio de fallo era demasiado ruidoso.** Con solo 128 ejemplos de validación, la segunda mejor de la referencia ya «falla» en 29 de 73 tareas. La pérdida media es más informativa que el número de fallos.

## 5. Cuánto queda
| Situación | Ahorro defendible |
|---|---|
| Búsqueda que entrena todo hasta el final | Más del 50 % del **trabajo** de búsqueda, aceptando una pérdida pequeña. MEDIDO solo en este caso de juguete |
| Búsqueda que ya usa eliminación sucesiva o ASHA | No demostrado; mi idea fue peor |
| Un único entrenamiento final | Parar antes no da un 50 % garantizado; depende de los datos y de la calidad exigida |
| Energía total, con el reparto de Morrison | Hasta un 25 % si nadie podaba. DEDUCIDO, optimista |

**Sobre la meta del 60-70 % de los sistemas:** este caso no la apoya como afirmación general. CONJETURA: la fracción que puede llegar al 50 % es la que dedica más de la mitad de su energía a búsquedas sin podar. No he encontrado un censo que diga cuántos son.

**Recomendación:** no construir otro método de parada. Ofrecer una medición previa (qué fracción es búsqueda, si ya se poda y si la máquina liberada se apaga) y aplicar eliminación sucesiva bien ajustada donde falte.

## 6. Abierto
- Vatios reales, consumo fijo y porcentaje de equipos que aún no podan.
- Repetir con al menos 200 tareas, validación mayor y curvas reales de modelos grandes.
- Quitar datos repetidos: no lo he probado; aquí solo hay bibliografía.

Archivos: "prueba.py", "analisis.py", "resultados.json"; "exploratorio.py" y "exploratorio.json" (posteriores al resultado); "curvas.npz". Repetir "prueba.py" puede dar otro número de tareas, porque para por tiempo; cada tarea sí es repetible por su semilla.
