# Qué existe ya de las ideas de PHI

23 de diciembre de 2026.

## En corto

- **Cada pieza de la línea propia de PHI ya está publicada.** Varias tienen teoría y garantías que PHI no tiene.
- **No he encontrado un sistema que las junte todas** con certificado por diferencias, coste total contado y vuelta atrás. Eso no prueba que sea nuevo: solo que mi búsqueda no lo encontró.
- **El trabajo más cercano es ALDER (septiembre de 2026).** Propone leyes, elige el experimento donde los candidatos discrepan, verifica con datos ocultos, repara y se abstiene. Usa un modelo de lenguaje para proponer.
- **Hay una patente vigente de IBM** sobre elegir experimentos para distinguir modelos simbólicos. Toca de lleno la posible línea de propiedad intelectual.
- **Lo simbólico puro sigue lejos de «general».** En ARC-AGI-2, el mejor resultado sin redes que encontré es 13,3 % (público). Los ganadores de 2026 llegan al 91,3 % (privado).

## Cómo he leído las fuentes

Las páginas las lee una herramienta que las resume, así que no son citas literales.

- **[P]** página, entera o en gran parte.
- **[R]** solo el resumen o ficha oficial.
- **[B]** solo lo que muestra el buscador.

## Idea por idea

| Idea | Qué está hecho | Hueco que veo |
|---|---|---|
| **(a)** Adquisición diferencial certificada, coste total, reparación reversible | [Robot científico, 2004](https://ideas.repec.org/a/nat/nature/v427y2004i6971d10.1038_nature02236.html) [R]: elige el experimento de menor coste esperado; 3 veces más barato que «el más barato primero» y 100 que al azar. [ALDER, 2026](https://arxiv.org/html/2609.33728) [P]. [Puerta estadística para cambios, 2025](https://arxiv.org/html/2510.10232v1) [P]: acepta un cambio solo con ventaja pareada certificada y reparte el error entre rondas. [Configuración de algoritmos con garantía](https://ar5iv.labs.arxiv.org/html/1807.00755) [B] | No encontré todo junto. La puerta estadística no describe deshacer un cambio ya aceptado ni suma el coste. ALDER no declara garantías |
| **(b)** Experimentos para distinguir ecuaciones | Teoría desde 1965–1975 ([diseño T-óptimo](https://arxiv.org/pdf/0908.1912) [B]). [EC2](https://arxiv.org/abs/1010.3091) [R]: garantía con ruido y costes distintos; avisa de que la búsqueda voraz simple puede ir muy mal con ruido. [Regresión simbólica por comité](https://arxiv.org/html/2305.10379v3) [P]. [SINDy activo](https://arxiv.org/html/2606.12182v1) [P]. [Bucle con control óptimo](https://arxiv.org/html/2603.00709) [P]. [Patente US11657194B2](https://patents.google.com/patent/US11657194B2/en) [P] | Poco sobre avisar *antes* de que dentro del rango permitido no se pueden distinguir |
| **(c)** Descartar por cotas de diferencias | [Hoeffding races, 1993](https://papers.neurips.cc/paper/1993/hash/02a32ad2669e6fe298e607fe7cc0e1a0-Abstract.html) [B]. [Mejor brazo con covarianza](https://ar5iv.labs.arxiv.org/html/2306.02630) [P]: elimina por la varianza de la diferencia. [Pairwise max regret](https://www.cs.toronto.edu/~cebly/Papers/BPPS-aij06.pdf) [B]: la cota L_ij del documento es, a mi entender, su caso con coeficientes acotados. [NRA de Fagin](https://www.cs.ubc.ca/~laks/cpsc504/fagin-jcss03.pdf) [B] | Casi ninguno. Falta contar el coste de decidir |
| **(d)** Macros aprendidas | [Stitch](https://ar5iv.labs.arxiv.org/html/2211.16605) [P]: 3–4 órdenes de magnitud más rápido que DreamCoder y con la mejor abstracción garantizada si termina (con una pequeña salvedad). [LILO](https://arxiv.org/html/2310.19791v4), [LAPS](https://arxiv.org/abs/2106.11053), [babble](https://ar5iv.labs.arxiv.org/html/2212.04596) [B]. Que demasiadas macros agranden y empeoren la búsqueda ya es conocido ([Coles y Smith, JAIR 28](https://www.cs.cmu.edu/afs/cs/project/jair/pub/volume28/coles07a-html/node13.html) [P]; el buscador lo remonta al «utility problem» de Minton, 1988 [B]) | Stitch no mide si la biblioteca acelera la búsqueda posterior. Medir el coste total sigue siendo útil |
| **(e)** Detectar cambio y reparar | [abrupt-SINDy, 2018](https://ar5iv.labs.arxiv.org/html/1803.00894) [P]: ajusta, quita y añade pocos términos; con 25 puntos gana a rehacer el modelo. [SINDy en línea](https://arxiv.org/abs/2301.07863) [R]. [Bandidos con base segura y detector](https://ar5iv.labs.arxiv.org/html/2205.13689) [P]. [Reparación en planificación](https://drops.dagstuhl.de/entities/document/10.4230/OASIcs.DX.2026.5) [B] | abrupt-SINDy no mide falsas alarmas y deja la biblioteca de modelos antiguos como trabajo futuro |
| **(f)** Variables ocultas con retardo | [Regresión con variables ocultas](https://arxiv.org/abs/2002.02250) [R]. [Codificador más modelo simbólico](https://arxiv.org/abs/2107.10879) [R]. [Retardos desconocidos](https://arxiv.org/html/2407.19640v2) [P]: sin ruido y con todo observado. [LPCMCI](https://arxiv.org/pdf/2007.01884) [B]: causalidad con ocultas, sin identificarlas del todo | Ocultas *y* retardo desconocido a la vez, con tasa de acierto y abstención: no lo encontré |
| **(g)** Circuitos CNOT óptimos | [Tamaños exactos](https://ar5iv.labs.arxiv.org/html/2503.01467) [P]: grupo completo hasta n = 7 (1,6·10¹⁴ matrices). [Síntesis óptima y A*](https://arxiv.org/html/2503.14660v1) [P]: base de datos hasta n = 7 y A* hasta 32, con código; [publicado en Quantum, 2026](https://quantum-journal.org/papers/q-2026-09-21-2212/) [R] | Ninguno a la escala de PHI |
| **(h)** «General» sin redes | Ver tabla siguiente | Enorme. No hay ninguno general |

### Qué han logrado los sistemas sin redes

| Sistema | Resultado | Matiz |
|---|---|---|
| [MADIL](https://arxiv.org/html/2505.01081v1) (compresión, ARC-1) [P] | 32,1 % entrenamiento, 15,1 % evaluación, 7,0 % privado | La caída muestra piezas hechas a medida |
| Búsqueda de Kaggle 2020 (ARC-1) | 20,6 % | Cifra citada en el artículo de MADIL |
| [AlexNot](https://zeli.app/story/50699057) (ARC-2) [P, fuente secundaria] | 13,33 % público, 30 s de CPU por tarea | Sus autores estiman un 6,9 % en el semiprivado [B] y piden híbridos |
| [Ganadores ARC 2026](https://arcprize.org/competitions/2026) [P] | 91,3 % en ARC-2; 72,6 % en ARC-3 | No clasificados como simbólicos puros |
| [MC-AIXI](https://ar5iv.labs.arxiv.org/html/0909.0801) [P] | Casi óptimo en juegos pequeños | 5 millones de ciclos para el póker de Kuhn |
| [ONA (NARS) y Q-learning](https://ar5iv.labs.arxiv.org/html/2304.03291) [P] | Parecidos en 7 tareas pequeñas | Rival tabular; sin tablas de cifras |

## Mis comprobaciones

Programa: [comprobar_antecedentes.py](comprobar_antecedentes.py). Salidas: [circuitos](resultado_circuitos.json), [seno](resultado_seno.json), [cotas](resultado_cotas.json).

### Circuitos: exacto

| Cifra del documento | Mi cuenta | Lectura |
|---|---|---|
| 579 XOR óptimos en 168 matrices | 579 | Exacto |
| 812 XOR de Gauss | 812 si un intercambio cuesta 3 XOR | Exacto, pero es un Gauss flojo |
| (no aparece) | 684 si el pivote se arregla con 1 XOR | El ahorro baja de 28,7 % a 15,4 % |
| 241.920 transiciones | 20.160 × 12 | Exacto |
| 52.277 estados en 8 bits | 1 + 56 + 1.904 + 50.316 | Exacto: son *todas* las matrices a distancia 3 o menos, y ninguna más |
| 210 y 9.300 estados proyectados | 15·14 y 10·31·30 | Pares de filas o columnas distintas: tabla de patrones clásica |

Ojo con los 8 bits. Uniendo dos mapas de radio 3 solo se llega a distancia 6. Al menos el 94 % de las matrices de 8 × 8 necesita 11 puertas o más. Las «40 distancias óptimas» serían de circuitos cortos, salvo que hubiera una búsqueda más larga que el documento no describe.

### Seno frente a cúbica: coherente

Los parámetros son míos: amplitud 0,2, ruido 0,01, 5 % de error por lado. La tabla da los experimentos necesarios.

| Entrada permitida | Diseño óptimo | Azar uniforme | Solo extremos |
|---|---|---|---|
| hasta ±1 | 108.444 | 285.716 | nunca |
| hasta ±2 | 137 | 353 | nunca |
| hasta ±3 | 4 | 10 | nunca |

Con entradas pasivas (normal de desviación 0,3) harían falta unos 600.000.

- **Es cierto** que son casi indistinguibles cerca de cero.
- **Lo que más ayuda es ampliar el rango.** Elegir bien los puntos divide los experimentos entre unas 2,6, comparado con el azar en ese mismo rango.
- **Trampa:** medir solo en los extremos no separa nunca, porque la cúbica reajusta sus coeficientes. Hay que reajustar a todos los rivales antes de medir su desacuerdo.

### Poda por diferencias: coherente

256 estrategias, 400 problemas, 12 casos con datos míos. Son medianas del caso con más señal.

| Método | Consultas | Tiempo de decidir |
|---|---|---|
| Hacerlo todo | 400 | 0,1 ms |
| Cotas separadas (rival flojo) | 400 | 8 ms |
| Diferencias, orden fijo | 354 | no medido |
| Diferencias, orden adaptativo | 324,5 | 588 ms |
| Cota inferior para cualquier método que certifique | 290,5 | — |

- Las diferencias sí ganan a las cotas separadas, como dice el documento.
- El orden adaptativo queda a un 12 % de esa cota inferior: hay poco más que rascar.
- Con mi código, sin optimizar, solo compensa si cada consulta cuesta más de unos 8 ms (13 ms con menos señal).
- El documento comunica 221 de 400. No puedo comprobarlo: faltan sus datos.

## Qué aprovecharía para el agente

1. **Preguntar donde los candidatos discrepan, después de reajustarlos todos.** Condición: que la verdad esté entre los candidatos y el ruido sea conocido.
2. **Calcular antes cuántas preguntas harían falta.** Si salen miles, decir «aquí no se puede saber» en vez de elegir.
3. **Verificador con datos que quien propone no ve, y derecho a abstenerse**, como en ALDER.
4. **Reparar poco a poco:** primero coeficientes, luego quitar, luego añadir. Guardar siempre la versión anterior.
5. **Aceptar cambios solo con ventaja pareada** y con un límite de error repartido entre todas las rondas.
6. **Podar por diferencias solo si preguntar es caro.**

## Límites

- El buscador cubre sobre todo inglés y EE. UU. Hice solo dos búsquedas de patentes. No es un estudio legal.
- Las cifras de los artículos son de sus autores. No las he repetido.
- Algunas no cuadran entre artículos: ALDER atribuye a [LLM-ACES](https://huggingface.co/papers/2606.25039) un 24,6 % de acierto, y sus autores declaran 46,2 % y 52,4 %. Las condiciones pueden ser distintas.
- La vigencia de la patente es la que muestra Google Patents, que la da como suposición.
