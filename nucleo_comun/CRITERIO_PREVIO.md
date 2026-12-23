# ¿Sirve el mismo núcleo en aplicaciones distintas? Criterio escrito antes de medir (23-12-2026)

Pregunta de la misión: usar **el mismo núcleo** en dos aplicaciones y medir cuánto desarrollo propio pide cada una. No se pregunta si el método es nuevo.

## Qué es el núcleo
Un programa que no sabe nada de documentos ni de votos. Recibe de cada aplicación, por medio de un **adaptador**: qué acciones hay, cuánto cuestan, qué se observa y, solo para aprender y auditar, si parar ahora sería un fallo. Con eso aprende cuándo seguir, qué acción elegir y cuándo parar; se queda con la política más barata que supera una prueba de riesgo en casos que no usó para aprender.

## Aplicaciones
| | Documentos | Revisión humana |
|---|---|---|
| Datos | 3.205 preguntas (2Wiki y HotpotQA), diez documentos cada una | CIFAR-10H: 10.000 imágenes, 514.200 votos, en orden de identificador |
| Acción | Añadir un documento | Pedir un voto |
| Coste | Tokens añadidos | Votos |
| Referencia | Los diez documentos | Todos los votos |
| Fallo | Falta alguna frase de la evidencia anotada | La clase elegida no es la más votada por el panel entero |
| Riesgo exigido | 2 % | 1 % |

En ambas, confianza del 95 % en la promesa de riesgo.

**Reparto por huella del identificador:** mitad de desarrollo y mitad de examen. El examen no se mira hasta congelar el núcleo y los adaptadores. Los dos bancos se han usado antes en el proyecto: no son datos nuevos.

## Rivales
Se ajustan con toda la mitad de desarrollo y la misma prueba de riesgo, lo que les da ventaja.
- *Documentos:* los k primeros por BM25; BM25 con umbral relativo al mejor. Como referencia, el selector propio histórico (`prior`), entrenado aparte.
- *Votos:* k votos fijos; parar con m votos de ventaja.

## Criterios
1. **Riesgo.** En el examen, los fallos no pasan de lo prometido en ninguna de las dos. En 40 repartos al azar, se incumple como mucho en el 10 %.
2. **Ahorro frente al mejor rival sencillo.** *Gana* si el intervalo del 95 % (emparejado) queda por debajo de 1. *Empata* si gasta como mucho un 3 % más. Si no, *pierde*.
3. **Reutilización.** Con el núcleo congelado (huella SHA-256), otra persona o agente que solo lea el contrato conecta una tercera familia sin tocarlo. Cada adaptador ocupa como mucho la cuarta parte de las líneas del núcleo.
4. **Sin estructura no hay milagros.** Con votos al azar y con documentos cuya puntuación se ha barajado, mantiene el riesgo y no gasta más que la referencia.
5. **Se da cuenta de los cambios.** Con una auditoría del 5 % de los casos, si a mitad del examen los casos pasan a ser difíciles, vuelve a la referencia. Falsas alarmas en 40 órdenes sin cambio: como mucho el 5 %.

La generalidad queda **apoyada** solo si se cumplen 1, 3 y 4 y en el 2 no pierde en ninguna. Si pierde en alguna, se dice.

## Lo que no demuestra
Ahorro en dinero, tiempo ni aciertos de un modelo. Funcionar en Windows o en servidores: aquí solo hay un Mac. Tercera familia: sé de antemano que hay sensores en el proyecto, así que el contrato no se ha diseñado a ciegas.
