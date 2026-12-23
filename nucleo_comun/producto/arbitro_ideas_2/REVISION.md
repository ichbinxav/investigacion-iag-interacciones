# Revisión severa de seis trabajos (23-12-2026)

## Conclusión
**Casi todas las demostraciones aguantan. Lo que falla es el alcance que se les da, sobre todo al decir «con menos no se puede».** Ningún trabajo demuestra un ahorro útil frente a un buen rival, y ninguno apoya la meta del 50 % en el 60-70 % de los sistemas.

Los seis trabajos recibidos traen resultado: no hay ningún null en esta tanda. Leí los seis INFORME.md enteros, sus programas y sus salidas. No repetí sus pruebas; hice cálculos propios en `contra.py` (unos 2 s, criterio escrito antes, salida en `salida.txt`).

**Lo que hay que corregir antes de usarlo:**

1. **lotes: su mínimo no es el mínimo del problema.** Para sumas de prefijos de 8 datos, de una en una, la cota exige 36 lecturas. Con un acumulador bastan 8 y todas las respuestas son exactas.
2. **incremental: el teorema 2 exige guardar todas las evaluaciones.** Con una sola guardada, que es lo que eligió su ajuste de la regla cruzada, hice 1.000 evaluaciones donde bastan 2; la cota decía 8 como mucho.
3. **prediccion: es falso que con azar no haya tope seguro.** En 3 casos, una mezcla al azar respeta siempre el mismo tope y pierde 0,667 en su peor media; la mejor regla sin azar pierde 1.
4. **dificultad: los gemelos no se pueden «encontrar» sin más.** Las coincidencias salen sobre todo de las lecturas frecuentes. En mi ejemplo dan contradicción 0,515 cuando la real es 0,05, y declaran imposible una cascada que cuesta 0,19.
5. **parada: el certificado de mínimo y el buen método no van juntos.** O se leen entre un 11 % y un 69 % más, o la cota queda casi vacía.

## 1. parada
**Se sostiene**
- Teorema 1 y L ≤ OPT ≤ Q ≤ M·L, paso a paso. Hace falta que H2 sea coherente en el tiempo: lo alcanzable pasando por un valor intermedio ha de ser alcanzable desde el principio. El cambio máximo por paso lo cumple; conviene escribirlo.
- El factor sin azar. El autor no lo midió con una señal real. Lo hice yo: 3 y 4 lecturas por fase con n = 3 y 4, frente a 1 del óptimo.
- El teorema 4 y los contraejemplos de sensores ligados y ruido.

**Hueco: el auditor «recorte máximo 1−L/Q».** Es una cota superior válida, pero dice poco:

| Política | Lecturas (errática, K=1) | L/Q | Lo que diría el auditor |
|---|---:|---:|---|
| Con cota | 2.682 | 0,21 | «quizá sobre el 79 %» |
| Libre | 1.583 | 0,03 | «quizá sobre el 97 %» |
| Mezcla β=3 (otras semillas) | 1.681 | 0,05 | «quizá sobre el 95 %» |

El informe no da la columna L de la mezcla; está en `mixto.json` (0,05 a 0,12). La mezcla empata en lecturas **perdiendo casi todo el certificado de mínimo**.

**Otros reparos**
- La mezcla se comparó con el rival libre sin ajustar y solo con K = 1 y 4. Llamarlo «mejor rival ajustado» en el resumen es incorrecto para ese dato.
- Todo es sintético.
- Falta un antecedente directo: el examen secuencial de sistemas «K de n» ([Halpern, 1974](https://ideas.repec.org/a/inm/oropre/v22y1974i6p1267-1271.html), [Max-Throughput](https://arxiv.org/pdf/1109.3401); vistos solo en el buscador). Es el caso de un instante, no el continuo.

## 2. lotes
**Se sostiene**
- T1 y T2 dentro de sus hipótesis, T3, T4 y las reducciones de T5. Las huellas de los programas coinciden con las tomadas antes del examen.
- El resultado negativo: no cumple el 3 % en dos familias, y la caché gana en las ocho filas.

**Falso como mínimo del problema.** El informe dice que sin H1 las cotas valen «para este plan, no para el problema», y da a entender que con H1 valen para el problema. No es así. Las sumas de prefijos cumplen H1 y aun así se reutiliza **el resultado parcial**, no el bloque. H3 lo excluye por decreto. Lo mismo ocurre con consultas repetidas y con ventanas que se restan y suman. Es práctica habitual en datos continuos ([panorama](https://arxiv.org/pdf/2001.05667), visto solo en el buscador). Por tanto:
- «el ahorro nunca pasa de 1−1/B» solo vale si se prohíbe reutilizar resultados parciales;
- falta ese rival en ventanas y prefijos, justo donde el método parece mejor.

**Otros reparos**
- La garantía de emparejar empeora con B. Con B = 8 permite leer 4 veces el óptimo; no ayuda a un comprador.
- La cota deja un hueco del 57 % en temas: ahí no certifica casi nada.

## 3. incremental
**Se sostiene**
- Teorema 1: suficiente, y necesario **si solo se sabe L**. Teoremas 3 y 4.
- El resultado negativo: ahorra entre un 5 % y un 8 % en una condición y pierde en las otras cuatro.
- LipCache existe y dice lo que se cita (leí el [resumen](https://arxiv.org/abs/2608.13144)).

**Hueco: teorema 2.** La prueba usa que cada evaluación nueva cae fuera de **todas** las bolas anteriores. Eso exige memoria sin límite, y el enunciado no lo pide; las hipótesis comunes hablan de k guardadas. Contraejemplo: dos puntos, 0 y 10, visitados por turnos, con radio |x−5|. Una evaluación guardada: 1.000 en 1.000 pasos. Dos: 2. Además:
- no cubre el método medido, que guardó 1 o 2;
- comprobar contra todas las guardadas cuesta, y ese gasto no está en la cota;
- con 64 dimensiones y α = 1/2 la cota es 3⁶⁴: no informa de nada.

**Hueco: «no se puede certificar más» en los dígitos.** Allí también se conocen los prototipos. Ejemplo en una recta: prototipos en 1 y 3, evaluación en 0. Si la entrada va a −10, el teorema 1 no certifica (margen 2 frente a 20), pero la frontera está en 2 y la respuesta sigue valiendo. El mínimo es para una función opaca, no para ese experimento.

**Dato falso, menor.** «Cuesta entre un 19 y un 53 % más»: el mínimo es un **17 %** (20,346 frente a 17,384).

**Pruebas.** Se pasó de tiempo y falta una condición; lo declara.

## 4. prediccion
**Se sostiene**
- El monedero, el retraso mínimo y la frontera sin azar.
- La cuenta del 50 % más el coste y el límite del certificado mínimo.
- El fracaso en votos reales, bien contado.

**Falso: «con azar se puede perder menos en promedio, pero sin tope seguro».** Está en el resumen entregado; el informe lo afirma de reglas como Hedge, y ahí es cierto. Contraejemplo: L = g = 0,5, ε = 0,25, 3 casos. Hay 36 reglas sin azar que respetan el tope en toda secuencia; la mejor pierde 1,0 en su peor caso. Una mezcla de esas mismas reglas, **todas con tope**, baja a 0,667 de media frente a secuencias fijadas de antemano. Merece la pena estudiarla: es mejor producto que el monedero.

**Hueco: «el mejor equilibrio» suena mejor de lo que es.** Con comprobación al 20 % y ε = 1 %, la frontera permite perder el 95 % del ahorro posible. En la secuencia contraria, intentarlo siempre ahorra el 75 % y el monedero pierde el 1 %. El «69,5 %» solo vale con aciertos estables.

**Redacción.** «69,5 % de coste frente al método habitual» es en realidad **69,5 % de ahorro**.

## 5. dificultad
**Se sostiene**
- La fórmula de A(ε), los teoremas 2 y 3 y el factor e.
- La horquilla 0,2047-0,2195: el sentido del redondeo del programa es correcto. No la recalculé.
- La fuga por la varianza está corregida.

**Hueco: «si, y solo si».** Vale solo para cascadas obligadas a pagar la primera etapa. Con dos respuestas, una lectura inútil, c = 0,1 y ε = 0,26: A = 0,52 < 0,556, luego «imposible»; contestar a ciegas el 52 % de las veces cuesta 0,48. Con riesgos del 1 % el efecto es pequeño, pero el enunciado exacto debe decirlo.

**Falso, menor.** La tabla dice «imposible» sin reutilizar con c = 50 % o más. Con c = 50 % y todos los casos cerrados, el coste es justo 50 %. Contradice su propia fórmula 1/2 + c.

**Hueco: gemelos (teorema 5).** La desigualdad es cierta si se toma un caso al azar **y después** otro con la misma lectura. El informe permite «encontrar» gemelos. Al buscar coincidencias, los casos con lectura única desaparecen y el certificado miente (punto 4 de arriba). La base es conocida: el desacuerdo entre dos etiquetas con la misma lectura es el argumento de [Cover y Hart, 1967](https://Www.Gwern.net/doc/ai/nn/retrieval/1967-cover.pdf) (visto en el buscador). El informe no lo cita.

**Rival en dígitos.** En 6 de los 10 repartos la primera etapa ya lee 24 píxeles, los mismos que el fijo ganador: ahí la cascada **no podía** ganarle. El 67,5 % del rival incluye tres repartos contados al 100 %. El 58,1 % de ahorro no es mérito demostrado de la cascada.

## 6. imposible: el más sólido
**Se sostiene**
- Teorema 1, los totales exactos y el teorema 3.
- Teorema 2, también con falsas alarmas, que el autor no había comprobado: 162 casos con programa lineal, diferencia máxima 1,3·10⁻¹⁵.

**Reparos**
- «Al menos 7 lecturas» supone pocas falsas alarmas. Sigue siendo 7 con un 5 %, pero baja a 6 con un 10 %.
- «El muestreo ya es óptimo» se refiere a lecturas medias cuando todo es normal y la huella puede caer en cualquier sitio.
- «Ningún método» cuenta lecturas de un dato. Un contador o un sensor que resume queda fuera; el informe lo dice.
- La ley √δ es un cálculo numérico, no un teorema.
- La novedad del teorema 2 sigue sin comprobar: una búsqueda propia no aclaró nada.
- Que más de la mitad de los casos sean de «último dato» no se ha medido en ningún sistema real.

## «Basta» frente a «es lo mínimo»
| Trabajo | Basta | Con menos no se puede |
|---|---|---|
| parada | Exacto, con cota física cierta | Válido, normalmente flojo |
| lotes | Exacto | Solo sin reutilizar resultados parciales |
| incremental | Exacto, con L cierto | Solo para una función opaca de la que se sabe L |
| prediccion | Lo pone la comprobación | Solo reglas sin azar, en el peor caso |
| dificultad | Con riesgo, si los casos futuros se parecen | Solo etapas fijas; con datos, gemelos bien tomados |
| imposible | No lo busca | Exacto en sus familias, por lecturas sueltas |

## Qué salvaría para el producto
1. **Las preguntas de «imposible»** como filtro previo: decir no antes de vender.
2. **El tope de gasto de «prediccion»**, explorando la versión con azar.
3. **La caducidad de «parada»**, solo con una cota física defendible, vendida como «basta».
4. De lotes e incremental, usar lo conocido (caché, resultados parciales, poda). No hay ventaja propia demostrada.

## Sin comprobar
No repetí sus simulaciones ni sus tiempos. No leí artículos completos, así que no confirmo las razones SONET, el teorema 3.1 de SGLang ni las demás citas. No hay medidas de energía, dinero ni tiempo total en ninguno.
