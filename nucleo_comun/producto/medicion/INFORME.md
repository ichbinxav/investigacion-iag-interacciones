# Un núcleo en tres tamaños: chip pequeño, equipo local y nube

## Respuesta
**Sí, la parte que decide cabe en un chip de pocos KB. Lo que no cabe siempre es calcular los datos que esa parte necesita, y aprender hay que hacerlo fuera.**

- La tabla de decisión de documentos pasa de 5.888 bytes (copia literal en C) a **480 bytes**. Con la auditoría son 576 bytes de programa y 17 de RAM fija (MEDIDO, compilado para Cortex-M0+, sin placa).
- Es un 47 % menos que el mismo árbol, ya podado, escrito con «si / si no» (908 bytes), que es una forma habitual de hacerlo. Es ahorro de **memoria de programa**. No demuestra ahorro de energía ni de dinero: solo habría dinero si permitiera comprar un chip menor.
- **Una regla de un solo umbral ocupa 24 bytes y además gasta menos tokens** que la tabla: 777 frente a 872 por caso. Sus fallos en el examen son 35 de 1.632 (2,14 %), algo por encima del 2 % pedido; los de la tabla, 23 (1,41 %). Para chips conviene empezar por reglas sencillas.
- La aplicación de votos entera (contar, decidir y dar el ganador) ocupa 120 bytes y 10 de RAM.
- El producto común debería ser **un formato de política, un ejecutor diminuto y un certificado**, no el programa actual en todas partes.

## Arquitectura

| | Chip pequeño | Equipo local | Nube |
|---|---|---|---|
| Ejemplo | Sensor, luz, termostato | Cámara, pasarela, PC industrial | Servicio de IA, gran plataforma |
| Dentro | Rasgos sencillos, decisión, contador de auditoría, vuelta a la referencia | Lo mismo, más rasgos caros y registro | Lo mismo, más aprendizaje y prueba de riesgo |
| Política | Umbral o tabla de enteros | Tabla, varias a la vez | Cualquiera |
| Se calcula fuera | Aprender, elegir, certificar, pasar a enteros | Aprender; quizá reajustar | Nada |
| No cabe o no conviene | Aprender; rasgos de texto; guardar casos | Aprender con muchos casos sin parar el servicio | Decidir por red lo que el chip puede decidir solo |

Es un diseño propuesto (DEDUCIDO). Solo se ha probado la columna del chip, y sin placa: tamaño compilado para el chip y decisiones comprobadas con el mismo C en el Mac.

**Común a los tres:**
1. El contrato: acciones con coste, rasgos, parar, volver a la referencia.
2. El archivo de política: umbrales, ramas, escala de cada rasgo, versión y huella.
3. El certificado: riesgo, confianza, número de casos, origen de los datos, hipótesis y huella del archivo exacto que se instala.
4. La regla de seguridad: si falta un dato, está fuera de rango o salta la alarma, se usa la referencia.

**Se precalcula fuera.** Aprender tardó de 4 a 21 s en este Mac con las tres aplicaciones (MEDIDO en la tanda anterior) y usa Python, numpy y todos los casos. No tiene sentido en un chip.

**Lo que decide si cabe son los rasgos.** La tabla de documentos ocupa 480 bytes, pero sus rasgos necesitan los textos y la frecuencia de cada palabra. Esa aplicación es de equipo local o nube aunque la política quepa en un sensor. En cambio, contar votos, comparar con un umbral o medir una diferencia sí cabe entero.

**La auditoría necesita a alguien que sepa la verdad.** El contador cabe (96 bytes), pero para auditar hay que llegar a la referencia. En votos eso sube el coste un 70 % (dato de `CORRECCIONES.md`). Un sensor puede hacerla él mismo, midiendo al completo de vez en cuando, o mandar esos casos a la pasarela, que cuesta radio. No está medido.

## Prueba
Criterio escrito antes: [CRITERIO_PREVIO.md](CRITERIO_PREVIO.md). Programa: [exporta.py](exporta.py). Salida: [resultados.json](resultados.json). Se exportaron políticas ya congeladas, sin reajustar nada.

| Versión (Cortex-M0+, clang -Os) | Código | Tablas | Total, bytes | Decisiones distintas en examen (de 12.698) |
|---|---:|---:|---:|---:|
| Archivo JSON original | – | – | 17.062 | referencia |
| Copia literal, coma flotante | 128 | 5.760 | 5.888 * | 0 |
| Sin valores Q | 68 | 1.114 | 1.182 * | 0 |
| Además, podada | 68 | 588 | 656 * | 0 |
| **Además, enteros de 16 bits** | 60 | 420 | **480** | 2 |
| Podada, «si / si no», enteros | 908 | 0 | 908 | 2 |
| Un umbral (otra política) | 24 | 0 | 24 | 3.920 |
| Votos completo | 120 | 0 | 120 | 0 (1 de cada 10 casos comparado) |
| Auditoría | 80 | 16 | 96 | ver abajo |

\* Falta sumar la biblioteca de coma flotante, que este chip no trae. No la he medido. Las cifras son del objeto compilado, sin arranque, sensores, radio ni enlazado final.

**Resultado frente al criterio:**

| Criterio | ¿Cumple? |
|---|---|
| 1. Sin Q, misma decisión siempre | **No del todo.** En el examen, 0 diferencias. En 40.000 puntos al azar, la mitad pegados a propósito a los umbrales, 21 distintas, también en la copia literal. La causa es el redondeo a 32 bits: la poda con números de 64 bits da 0 distintas de otros 40.000 |
| 2. Enteros: mismo final en ≥ 99,9 % | Sí. Cambia 1 caso de 1.632; los mismos 23 fallos. Al azar, 86 de 40.000 |
| 3. Hasta 4 KB y 256 bytes de RAM | Sí: 576 bytes; 17 fijos, 26 de rasgos y unos 20 de pila por función |
| 4. Mitad que la literal y no más que «si / si no» | Sí: −92 % y −47 % |

Un chip de entrada como el STM32C011F4 tiene 16 KB de programa y 6 KB de RAM (CONOCIDO, [ficha de ST](https://www.st.com/en/microcontrollers-microprocessors/stm32c011f4.html), visto solo en el buscador). Con 576 bytes se usaría un 3,5 % del programa.

**Rival no probado.** [emlearn](https://github.com/emlearn/emlearn) ya convierte árboles a C, desde 2 KB de programa y 50 bytes de RAM según su página (leída con una herramienta que resume). Pasar un árbol a C no es nuevo. Esa página no menciona parada por coste ni certificado de riesgo; eso no prueba que nadie lo haga. No he instalado emlearn, así que no digo que lo ganemos.

## Certificados

### 1. Qué basta guardar en cada hoja — DEMOSTRADO
**Hipótesis.** En una hoja hay un valor de parar y uno por acción, sin empates. Se elige lo de menor valor entre parar y las acciones disponibles. Parar siempre está permitido, y puede estar disponible cualquier subconjunto de acciones.

**Basta** la lista ordenada de acciones mejores que parar: se toma la primera disponible y, si no hay ninguna, se para. Las peores que parar no se eligen nunca.

**Con menos no se puede.** Sean dos listas distintas e i la primera posición en que difieren. Se quita de las disponibles todo lo anterior a i, que es común, y se deja lo demás. Una lista elige su acción i; la otra, una diferente o parar. Dos listas distintas no pueden guardarse igual. ∎

Con K acciones hay Σᵢ K!/(K−i)! listas, para i de 0 a K. Con K = 2 son 5, es decir, 3 bits por hoja en vez de tres números de 32. En documentos las dos acciones están siempre o ninguna, así que bastan 3 decisiones. Es exacto, por hoja y para **ejecutar esta política**. No dice que la política sea la mejor.

### 2. Cuántas preguntas necesita el árbol — cota inferior DEMOSTRADA
**Hipótesis.** Se quiere la misma función en todo R¹³, con preguntas del tipo «¿rasgo j ≤ c?», y números exactos.

**Basta con 84** preguntas: se quitan las ya contestadas por el camino y se unen ramas idénticas. Cada paso conserva la función. El original tenía 159.

**Hacen falta al menos 70.** Un umbral (j, c) es necesario si dos hojas con decisión distinta se tocan en c y sus cajas se solapan con interior en los demás rasgos. Dentro de ese solape se elige un punto que no esté en ningún otro umbral de un árbol rival. Si el rival no pregunta (j, c), pequeños pasos a ambos lados de c siguen el mismo camino y dan la misma decisión, pero deberían ser distintas. Contradicción. El programa encuentra 70 umbrales así, y cada pregunta mira uno solo. ∎

**No está demostrado que 84 sea el mínimo:** queda entre 70 y 84, así que sobra como mucho un 17 %. Encontrar árboles óptimos es difícil en general ([Hyafil y Rivest, 1976](https://dblp.org/rec/journals/ipl/HyafilR76), visto solo en el buscador; trata de un problema cercano, no de este). Además, los rasgos reales no llenan R¹³: si solo importan los casos posibles, podría bastar con menos.

### 3. Memoria mínima para la regla de votos — exacto en casos pequeños
**Hipótesis.** Parar con ventaja 3 o al llegar a N votos, reloj externo, y cualquier orden de votos posible.

Dos recuentos pueden guardarse igual si y solo si toda continuación da la misma decisión y ganador (teorema de Myhill-Nerode, CONOCIDO). Contadas todas las posibilidades (MEDIDO por enumeración completa):

| Opciones, tope N | Máximo de recuentos posibles | Mínimo de estados |
|---|---:|---:|
| 2, 20 | 3 | 3 |
| 3, 14 | 33 | 27 |
| 4, 12 | 172 | 97 |

En el caso mayor se pasa de 8 bits a 7. **Aquí el mínimo exacto no compensa:** el código para comprimir costaría más que el bit ahorrado. El caso real, con diez opciones, no está calculado.

### 4. Auditoría con enteros — DEMOSTRADO
**Hipótesis.** Las del auditor original: con riesgo real no mayor que r, su probabilidad de falsa alarma es como mucho el 5 %. Menos de 6 millones de auditorías, para que el contador no toque fondo.

Se guarda wᵢ, suma de los logaritmos de cada apuesta en 1/256, **redondeados hacia abajo**. Por tanto wᵢ ≤ 256·ln eᵢ. Se avisa si algún wᵢ ≥ ⌈256·ln 80⌉. Entonces eᵢ ≥ 80 y la media de las cuatro es ≥ 20, que es la alarma original. Toda alarma entera coincide con una original o llega después: no aumenta las falsas. ∎

El precio es avisar más tarde. En simulación, con r = 2 %, 200 repeticiones y hasta 1.500 auditorías (MEDIDO):

| Riesgo real | Avisos, enteros / original | Mediana de auditorías, enteros / original |
|---:|---:|---:|
| 2 % | 1 / 2 | no avisa |
| 6 % | 174 / 175 | 204 / 161 |
| 10 % | 200 / 200 | 45 / 39 |

Con un 5 % de casos auditados, 204 auditorías son unos 4.000 casos. Hereda el defecto conocido de quedarse sin capital en un tramo bueno largo.

### 5. El certificado debe ser del archivo instalado
Redondear cambia decisiones, y con ello puede cambiar el riesgo. **Hay que pasar a enteros cada candidata antes de la prueba de riesgo, no después.** Así la garantía del 95 % se aplica tal cual a lo que se instala, porque la prueba no supone nada sobre cómo se hizo la candidata (DEDUCIDO).

Lo repetí así en los 708 casos de prueba, con las diez candidatas de la familia de tablas en orden, de la más segura a la más barata ([extra.py](extra.py), [extra.txt](extra.txt)). Las nueve primeras pasan y la décima suspende, igual que en la versión original. La que se instala tiene 6 fallos y un límite de riesgo del 1,93 %, por debajo del 2 % (MEDIDO). **La versión entera tiene, por tanto, su propio certificado de riesgo**, con las hipótesis del núcleo. Esta comprobación se añadió después de ver los primeros resultados.

## Hasta dónde no se llega
- **No hay cifra de energía.** Sin placa y sin medidor no se sabe. En un sensor suele importar más si se evita medir, despertar o transmitir que el tamaño de la tabla (CONJETURA para cada aparato).
- **«Lo mínimo» depende de la pregunta.** Aquí es mínimo para ejecutar una política dada. No es mínima información para resolver el problema.
- El certificado de riesgo vale si los casos futuros se parecen a los de prueba. Una política igual para miles de aparatos en sitios distintos no hereda esa garantía sola.
- Los enteros exigen fijar el rango. Un valor fuera de rango debe llevar a la referencia; el C de prueba **no** lo comprueba todavía.

## Qué haría ahora
1. Fijar el formato de política y su huella, con reglas de umbral primero.
2. Incluir en el producto el paso a enteros antes de certificar, como se ha hecho aquí.
3. Comprar una placa barata con medidor y medir una sola aplicación completa: sensor, decisión, radio y auditoría.

## Notas
- Cada decisión hace 6,5 preguntas de media y 11 como máximo (MEDIDO en 400 casos de examen).
- El disco se llenó unos minutos durante el trabajo; no borré nada ajeno y todas las pruebas acabaron. Los objetos compilados se quitaron; `exporta.py` los regenera.
- Para repetir: `../../turno.sh python exporta.py <carpeta nucleo_comun>` y después `extra.py` igual.
