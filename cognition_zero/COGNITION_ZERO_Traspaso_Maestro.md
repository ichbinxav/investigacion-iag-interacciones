# COGNITION ZERO e Interacciones
<a id="sec-01"></a>

## Documento maestro de traspaso científico

**Xavier M. Contero · Corte del 23 de diciembre de 2026 · Copia privada de investigación**

### Cómo continuar sin perder el contexto

Este archivo sirve como entrada a una conversación maestra. El ZIP homónimo conserva los originales, el código editable, resultados por instancia, las pruebas y cuatro historiales compactos de observaciones. Para una primera comprobación, descomprimir y ejecutar `python3 verificar_traspaso.py` desde la carpeta que contiene este documento. No hace falta conectarse a ningún servicio. Las rutas de este texto son relativas a esa carpeta. Conservar una copia intacta para comparar los resultados.

**Resultado principal reproducible.** Un sistema simbólico genera programas recursivos, diseña preguntas para intentar refutarse y aprende a distinguir estados. En el lote que costó 252.271 consultas, la versión compacta usó 83.712 y certificó las mismas 200 funciones. El resultado se refiere a un contrato determinista con siete estados alcanzables como máximo, salidas etiquetadas por origen, observaciones fieles y acceso al entorno a voluntad. En un segundo lote reservado tras ajustar el procedimiento se pasó de 256.898 a 83.960 consultas con 200 certificaciones. El sistema descubre cuántos estados necesita *dentro de ese contrato*. El contrato es información externa.

**Qué se puede defender.** Se ha implementado síntesis simbólica sin pesos neuronales entrenados ni Transformers en los núcleos de aprendizaje de COGNITION ZERO. El código de investigación sí se ha desarrollado con asistencia de modelos de IA. Hay aprendizaje, búsqueda, tablas, parámetros de diseño, memoria y simuladores. Los anexos de Interacciones AI y WeightLab sí tratan modelos neuronales. El ahorro de consultas es una propiedad distinta del ahorro en tiempo, energía, dinero y coste total de aprendizaje.

**Qué queda abierto.** No se ha demostrado una IAG, consciencia, motivación sentida, invención de una semántica ajena a todo el mecanismo anfitrión, superioridad frente a la mejor caché para cualquier carga, funcionamiento autónomo en el mundo físico o prioridad científica. La tarea pendiente de mayor valor es demostrar transferencia de procedimientos a problemas elegidos fuera del equipo con límites verificables y contabilidad completa.

### Estatus de las afirmaciones

| Marca | Lectura correcta |
|---|---|
| [D] | Deducción matemática bajo hipótesis expresas. Si interviene un ordenador se delimita qué se enumeró. No equivale a revisión científica externa. |
| [E] | Resultado de una ejecución o medición especificada. El porcentaje solo vale sobre el denominador declarado. |
| [S] | Sistema, interacción, avería, coste de adquisición o parte de la tarea simulada. Puede coexistir con datos reales y [E]. |
| [H] | Hipótesis, diseño, objetivo o conexión propuesta. |
| [R] | Resultado comunicado en una conversación o informe anterior. Si falta el material primario no se da por reproducido. |
| [X] | Contraejemplo, fallo, condición de invalidez o vía descartada en la forma ensayada. |

Se distingue la prueba de equivalencia entre dos programas conocidos, el certificado construido solo con el historial bajo una cota y la validación por ejemplos. Los tres pueden aceptar una ejecución y contestan preguntas diferentes. Los módulos que eligen un orden por frecuencia o coste estimado deben conservar una salida de abstención cuando no hay justificación suficiente.

### Índice navegable

- [Origen del programa de investigación](#sec-02)
- [Catálogo histórico H1–H65](#sec-03)
- [De la cognición humana a los primeros certificados](#sec-04)
- [H31–H66 · Qué conviene memorizar y cómo certificar una ruta](#sec-05)
- [H67–H74 · Planificar sin inversas y descubrir qué estados importan](#sec-06)
- [Rama de intérpretes de H75 a H115](#sec-07)
- [De la memoria de soluciones a las primitivas semánticas](#sec-08)
- [H108 a H115 · Aprender intérpretes de programas completos](#sec-09)
- [Ramas paralelas de COGNITION ZERO y alcance de los experimentos](#sec-10)
- [Interacciones como fundamento de las decisiones](#sec-11)
- [Autogenerador de H116 a H125](#sec-12)
- [Conexiones de investigación y criterios de transferencia](#sec-13)
- [Novedad, referencias y posibles familias de protección](#sec-14)
- [Protocolo de continuidad](#sec-15)
- [Apéndice de código reproducible](#sec-16)

### Mapa de lectura y procedencia

1. **Origen e índice H1–H65.** Reconstrucción del historial, seguida de los experimentos que sí tienen ficheros.
2. **Serie inicial H66–H74.** Recompensa, certificados, cocientes de estados, límites de la memoria acumulada y dos desarrollos H66.
3. **Rama de intérpretes.** H75–H82, H91–H99, H101–H107 y H108–H115. Los saltos corresponden a nombres reales de las carpetas.
4. **Ramas paralelas.** H75–H130 de mundos, sensores, compresión, experimentos científicos, aprendizaje y campos. H118 también designa un laboratorio independiente.
5. **Matemáticas de Interacciones.** Restricciones, medición, errores, cobertura, certificados estadísticos y sus condiciones.
6. **Autogenerador H116–H125.** Ediciones, experimentos activos, verificación, coste, aprendizaje de memoria y fallos. Las pruebas largas se reproducen dentro de este mismo documento.
7. **Conexiones, propiedad industrial, bibliografía y reanudación.** Incluye el protocolo para reproducir los artefactos, el índice de archivos y un encargo preparado para la siguiente conversación.

Para citar una hipótesis usar la tripleta **rama + número + archivo**. Por ejemplo, H118 en la serie de sensores o de experimentación científica no significa H118 de la rama nueva. Las expresiones «nuestro teorema» y «descubrimiento» identifican el trabajo interno. No acreditan originalidad mundial.

<a id="sec-02"></a>

## Origen del programa de investigación

La conversación comenzó con literatura, cortos, televisión catalana y búsquedas inmobiliarias. El cambio científico llegó al preguntar si sería posible desarrollar inteligencia general en un Mac, sin entrenar un gran modelo. Aquellos temas anteriores no aportaron pruebas de la arquitectura. Se conserva su conexión potencial con razonamiento y narración al final. No se recompilan conversaciones personales ajenas al objetivo científico ni se adjuntan datos sensibles de otros expedientes.

### Del ser humano al programa

[H] Se partió de percepción, memoria, predicción, causalidad, abstracción, generalización, imaginación, planificación, metacognición, aprendizaje, cooperación e innovación acumulativa. La hipótesis de trabajo fue que la inteligencia podría depender de identificar qué falta, proponer una representación, operar, medir, revisar y conservar lo útil. El proyecto no fechó un instante de aparición de la inteligencia humana ni estableció una causa evolutiva única.

[H] Se exploró el papel de recompensa, placer, malestar, curiosidad, supervivencia, azar inicial y restricciones de interacciones locales. Las analogías biológicas motivan diseños. No identifican una recompensa escalar con una hormona o neurotransmisor. El placer, la motivación y el aprendizaje se distinguen en la literatura citada. La propuesta de reducir toda conducta humana a supervivencia o placer quedó sin justificar. No se utiliza para explicar clínicamente conductas de autolesión, ni para definir metas de un agente.

En el laboratorio el entorno proporciona observaciones y respuestas, la memoria conserva episodios o reglas, y una señal escalar puede ordenar qué explorar. Dos expresiones conceptuales del historial son

\[
\delta_t=r_t+\gamma V(s_{t+1})-V(s_t),\qquad
R_t=\alpha U_t+\beta I_t+\gamma G_t-\lambda C_t .
\]

Aquí se separan el error de predicción temporal, la utilidad, la información, el progreso y el coste. Las letras son locales a cada fórmula. No existe una única calibración probada. Un código que utiliza coeficientes fijados por el diseñador sigue sin entrenar pesos neuronales. La regla de parada y el presupuesto han de quedar fuera del alcance de la señal de recompensa. Hay que medir la tentación de buscar novedad aleatoria que no produce conocimiento.

La hipótesis cosmológica sugería estructuras complejas acumuladas por interacciones de elementos y límites de posibilidad. Se distinguieron la probabilidad cuántica de posición \(P(X\in A)=\int_A|\psi(x)|^2\,dx\) en el modelo correspondiente, una distribución clásica condicionada y la compatibilidad lógica de mundos. Ningún experimento de este paquete deriva la cognición del Big Bang o de campos cuánticos. La traducción computable usa entidades \(\mathcal E_i=(S_i,C_i,P_i,I_i)\), estado, restricciones, probabilidades e interacciones, y transiciones \(P(S_{t+1}\mid S_t,C_t,I_t,H_t)\). Un modelo probabilístico propone dónde medir. Solo la imposibilidad demostrada autoriza a eliminar una alternativa con garantía absoluta.

<a id="sec-03"></a>

## Catálogo histórico H1–H65

Esta reconstrucción procede de los intercambios técnicos del 22 de diciembre de 2026, especialmente los bloques de las 08:28 a las 08:43 UTC, y del contraste posterior con H65. **[R] Todas las cifras de este catálogo que no reaparezcan en un ensayo documentado son antecedentes de conversación.** Los fragmentos conservados no contienen todas las semillas, denominadores ni el programa de cada prueba. Las fórmulas condicionales se justifican aquí cuando es posible. El texto es una reconstrucción técnica, no una transcripción ni una nueva validación de las cifras.

| H | Formulación y evidencia recuperada |
|---|---|
| 1 | Identificar lo desconocido. [D] Un árbol de k preguntas binarias tiene como máximo \(2^k\) hojas. Para distinguir N hipótesis son necesarias al menos \(\lceil\log_2N\rceil\) preguntas en el peor caso. Para 64 se comunicaron seis de media y 100 %. La cota no asegura particiones equilibradas en cualquier interfaz. |
| 2 | Generar operaciones por necesidad. Con suma, resta y multiplicación se recuperaron \(x^2,x+x^3,(x+1)^2,x^4-1\). Se comunicaron 4/4 y 56/56 comprobaciones. |
| 3 | Resolver hacia atrás desde el objetivo. 44,97 % menos estados y una solución óptima de diez pasos en el ejemplo. |
| 4 | Eliminar mundos incompatibles. Reducción de 64 hipótesis a una. |
| 5 | Una colisión de representación impulsa una invención. [D] Si \(R(u)=R(v)\) y \(f(u)\ne f(v)\), ninguna g determinista satisface \(g\circ R=f\). Se comunicaron 100/100 interacciones y 14,59 representaciones de media. |
| 6 | Invariancia ante renombrados y reorganizaciones. 100/100 estructuras. Transferir a disciplinas reales exige otra prueba. |
| 7 | Buscar una ecuación ejecutable corta y comprobar extrapolación, por ejemplo \(x^4-1\). Compresión de la muestra y comprensión operacional no son equivalentes. |
| 8 | Solucionadores especializados temporales. 100/100 sistemas y 1.019,09 frente a 41,39 operaciones. Quedaba por inducir el propio solucionador. |
| 9 | Conservar cuatro capacidades en una biblioteca incremental sin pesos. Persistencia entre sesiones pendiente entonces. |
| 10 | Introducir el símbolo \(M(x)=x^2\). 39,4 % de reducción estructural y 100/100 reconstrucciones. |
| 11 | Crear operadores que eliminen contradicciones. Para NAND N, XOR se expresó como \(N(N(a,N(a,b)),N(b,N(a,a)))\). Las dos ramas internas complementan \(a\land\neg b\) y \(b\land\neg a\). |
| 12 | Hallar una equivalencia estructural entre problemas mediante el invariante \(k^2x^2+y^2\). |
| 13 | Jerarquía de símbolos con reutilización de XOR. |
| 14 | Construir algoritmos a partir de propiedades. Nueve posibilidades compatibles de 256, un 96,48 % descartado. |
| 15 | Detectar insuficiencia de información. Ocho grupos indistinguibles. Si dos funciones coinciden en D y difieren en el objetivo, los datos de D no bastan para garantizarlo. |
| 16 | Elegir experimentos que dividan hipótesis. 98/98 leyes y 6,69 observaciones medias, ahorro comunicado del 14 %. |
| 17 | Comprobar \(k^2{x'}^2+{y'}^2=k^2x^2+y^2\). Falta la transformación completa para reconstruir la prueba original. |
| 18 | Reutilizar abstracciones en problemas de tres, cinco y ocho variables. |
| 19 | Geometría de restricciones inversas. 540/540 y factor comunicado 179,7. No convertir ese factor en aceleración general. |
| 20 | Seleccionar operador. 180 objetivos resolubles y 180 irresolubles, 45,26 % de ahorro comunicado. |
| 21 | Inducción con recursos finitos, \(J(P)=L(P)+L(D\mid P)+\lambda T(P)\). Deben fijarse la codificación y las unidades del tiempo. |
| 22 | Memoria versionada, \(M_{t+1}=M_t\cup\{P_{t+1}\}\). Conservar el código previo solo preserva su comportamiento con dependencias inmutables e interfaz accesible. |
| 23 | «Sueño matemático» como reorganización, compresión y verificación fuera de línea. |
| 24 | Tareas largas. \(p^n\) presupone pasos independientes con probabilidad común p o probabilidades condicionales iguales a p. Se propuso descomponer en obligaciones verificables. |
| 25 | Núcleo protegido, motor revisable y conocimientos acumulativos. |
| 26 | Analogía por preservación de composición, \(F(a\circ b)=F(a)\star F(b)\). |
| 27 | Modelos locales con objetos, relaciones, estados y leyes. |
| 28 | Comparar lenguajes por problemas resueltos frente a búsqueda, ejecución y memoria. Exigir antes una calidad mínima y unidades comunes. |
| 29 | Identificar \(f(x)=a^Tx+b\pmod2\). Hay \(2^{n+1}\) leyes. Cero y los n vectores unitarios bastan y la cota binaria exige n+1. Se reportaron 300/300 por tamaño 8, 32 y 128. |
| 30 | Detectar interacciones no representables. Errores de 0, 0, 0 y 19,33 % para órdenes uno a cuatro. 100/100 insuficiencias detectadas en la prueba descrita. |
| 31 | Defecto de representación \(D(R)=\mathbb E[1-\max_y P(Y=y\mid R)]\). Refinar permite simular la antigua decisión, luego no aumenta el riesgo óptimo de clasificación. Si cada prueba independiente detecta con probabilidad al menos \(2^{-d}\), la probabilidad de omisión tras m pruebas es a lo sumo \((1-2^{-d})^m\). |
| 32 | Transferencia con 200/200, 8,63 observaciones y ahorro comunicado del 60,8 %. |
| 33 | Analogías válidas y falsas, 100/100 comunicado. Costes de 22,00, 23,03 y 23,17. Identificar un parecido también puede costar más. |
| 34 | 4.096 elementos, 59,26 % de ahorro y 60,98 % de operaciones evitadas, 200/200. Faltan los registros primarios. |
| 35 | Conocimiento persistente \(K=(P,A,G,V,C)\), separar capacidades de estrategias y versionar las dependencias. La descomposición original completa no se conserva en el fragmento. |
| 36 | Mejorar el método de descubrimiento y abstraer solucionadores especializados. |
| 37 | Buscar un lenguaje matemático mínimo universal. Objetivo abierto. |
| 38 | Descubrir operadores inversos. Reaparece como búsqueda inversa en H65. |
| 39 | Comprimir espacios completos de programas. |
| 40 | Inventar algoritmos sin enumeración exhaustiva. |
| 41 | Descubrir cambios de representación. |
| 42 | Construir analogías sin indicar de antemano la familia matemática. |
| 43 | Causalidad autónoma. Identificar qué intervención resolvería la ambigüedad. |
| 44 | Reorganización matemática espontánea en periodos sin demanda. |
| 45 | Conservar capacidades pese a las modificaciones. |
| 46 | Construir modelos locales del mundo. |
| 47 | Mejorar de forma autónoma el descubrimiento. |
| 48 | Integración hacia inteligencia general. Meta abierta. |
| 49 | Bibliotecas temporales de alcance local. |
| 50 | Reglas inversas. Se comunicó una prueba sin protocolo primario completo en el fragmento. |
| 51 | Conceptos prospectivos. \(V(c)=G_{pasado}+G_{frontera}+G_{transferencia}-C(c)\). |
| 52 | Hallar la prueba más simple que separa hipótesis. En 300 casos se comunicaron 246 testigos mínimos y 54 indistinguibles. Longitud media 4,04 y máxima 13. |
| 53 | Inferir axiomas. 1.200/1.200 decisiones en alfabetos de tres a cinco valores. |
| 54 | Geometría semántica discreta. 400/400 estructuras reconocidas y 400/400 alteraciones rechazadas. |
| 55 | Detectar cuellos de botella compartidos entre problemas. |
| 56 | Construir un cambio de representación compatible con grupos cíclicos, \(\phi(a\star b)=\phi(a)+\phi(b)\) en el grupo de destino. |
| 57 | Jerarquía de justificación. Demostración, dominio finito exhaustivo, invariantes, datos independientes, intervención causal, garantías estadísticas e hipótesis. No es una escala universal de fuerza. |
| 58 | Transferir estrategias de descubrimiento entre tareas. |
| 59 | Sintetizar y comprobar estrategias de búsqueda. Para coste inicial B, coste previo r y nuevo s, amortizar exige \(q>B/(r-s)\) si r es mayor que s. |
| 60 | Crecimiento acumulado en distribución fija \(G_t=\mathbb E_{p\sim D}[C(p,M_0)-C(p,M_t)]\). Para una carga de T tareas el beneficio neto es la suma de ahorros menos todo el aprendizaje, adquisición y mantenimiento, con igual calidad. |
| 61 | Recuperar representaciones ocultas. 350/350 y rechazo de 350/350 alteraciones comunicado. |
| 62 | Descubrir conceptos por utilidad futura. |
| 63 | Construir mecanismos de búsqueda mediante otros mecanismos de búsqueda. |
| 64 | Demostrar ventaja intelectual sostenida frente a competidores fuertes. Pendiente en sentido general. |
| 65 | Integrar percepción, acción, memoria, razonamiento y descubrimiento sin Transformers. El paquete H65 ensayó la reutilización de rutas en un entorno concreto. |

<a id="sec-04"></a>

## De la cognición humana a los primeros certificados

### Alcance de las primeras hipótesis

[H] El punto de partida fue averiguar si un sistema de símbolos, experimentos, memoria y verificación podía aprender con pocos ejemplos en un ordenador personal, sin entrenar una red neuronal. Los archivos permiten distinguir «sin pesos neuronales» de «sin aprendizaje». El sistema sí adquiere información, por ejemplo programas, contadores, preferencias tabulares y relaciones de equivalencia. La ejecución histórica de estos experimentos corresponde a Linux. Quedaba por validar el rendimiento en el Mac previsto.

El archivo de **COGNITION-01** describe un programa funcional en doce dimensiones. La denominación «01» identifica al prototipo y no permite identificar por sí sola el texto de H1. El informe de H65 declara que ensayó un subconjunto de las 65 hipótesis. Documenta por número H31, H38, H45, H49 y H59. En estos cinco paquetes iniciales **no se conserva un catálogo íntegro de los enunciados H1–H65**. El índice temático de H1–H65 se reconstruye en otro capítulo a partir del historial de conversación. Conviene distinguir esa reconstrucción de los enunciados que figuran explícitamente en el código y los archivos originales.

| Capacidad de partida [H] | Traducción computacional | Prueba discriminante |
|---|---|---|
| Percepción | Fusionar señales y deducir el estado latente | Recuperar información parcial mejor que un control comparable |
| Memoria | Persistir episodios, reglas y procedimientos | Recuperar lo pertinente y conservar aciertos antiguos |
| Predicción | Modelar transiciones y futuros probables | Calibración en situaciones no observadas |
| Causalidad | Comparar modelos por intervenciones y contrafactuales | Distinguir causas con la misma distribución observada |
| Abstracción | Extraer fragmentos y regularidades invariantes | Mejorar frente a repetir soluciones completas |
| Generalización | Reutilizar estructuras con otras entradas o símbolos | Superar la búsqueda básica fuera del currículo |
| Imaginación | Construir y simular hipótesis alternativas | Mejorar decisiones con escenarios consistentes |
| Planificación | Buscar rutas, subobjetivos y replanteamientos | Resolver con coste acotado y acciones fallidas |
| Metacognición | Estimar incertidumbre, abstenerse y distribuir esfuerzo | Superar una política fija a igual riesgo y coste |
| Aprendizaje | Revisar hipótesis y estrategias con experiencia | Medir progreso neto y olvido al congelar la memoria |
| Cooperación | Especialistas con evidencia compartida y pruebas cruzadas | Ganar a un agente con el mismo presupuesto |
| Innovación acumulativa | Versionar bibliotecas y conservar dependencias | Construir nuevas capacidades sin degradar las anteriores |

[H] Las preguntas sobre supervivencia, placer, curiosidad, malestar, neurotransmisores, azar y emergencia de organización motivan posibles objetivos y mecanismos de exploración. El trabajo inicial ensaya abstracción y causalidad. Más adelante H66 utiliza una recompensa instrumental. Estos experimentos no miden experiencias subjetivas, conciencia, hormonas ni supervivencia. Tampoco establecen una explicación biológica única de la conducta humana ni una equivalencia matemática entre campos físicos y estados cognitivos. Una política que optimiza un coste puede mejorar la búsqueda sin proporcionar una prueba de verdad. Una pregunta científica útil es si la exploración basada en reducir incertidumbre verificable supera, a igual presupuesto, la novedad aleatoria y la explotación inmediata.

### COGNITION-01 · ¿Se transfieren los fragmentos aprendidos?

Fuentes en `inicios/h01/COGNITION_01/`. Los dos programas de experimento documentan el desarrollo y la validación. Cada tabla completa de una transformación se representa por sus imágenes. Se parte de la identidad y se compone por la derecha en el sentido de ejecución, de modo que aplicar primero \(a\) y después \(b\) produce \(i\mapsto b(a(i))\). Se proporcionan ocho operadores por dominio. En `grid49` hay traslaciones, intercambio, sumas cruzadas lineales y cuadráticas y duplicación de una coordenada, módulo 7. En `bits64` se usan seis bits, XOR con 1 o 9, rotaciones, dos cambios por desplazamiento y XOR, incremento módulo 64 e intercambio de mitades. En `trits27` hay tres dígitos módulo 3, incrementos, rotación, intercambio, sumas, producto acumulado y operación condicional. El código objetivo permanece oculto.

[S][R] Cada mundo presenta ocho motivos de longitud 2–3, 32 composiciones de dos motivos con posible operación adicional, 16 programas de longitud 4–6 que excluyen esos motivos explícitos y ocho repeticiones de retención con muestras nuevas. Se exige unicidad de la transformación dentro de las primeras 56 tareas de cada mundo. El agente recibe ocho pares para buscar y ocho para verificar. Se puntúa en los restantes 33, 48 u 11 puntos según el dominio. El agente aprende aunque una respuesta aceptada localmente pudiera fallar en los puntos ocultos. Esa distinción motivó la certificación exacta posterior.

La búsqueda por anchura elimina transformaciones repetidas. La memoria episódica se consulta de la más reciente a la más antigua. Admite 64 episodios en `replay` y 48 en las variantes con biblioteca. La biblioteca puntúa cada fragmento de longitud 2, 3 o 4 por \(\text{frecuencia}\times(\text{longitud}-1)\), retiene hasta 128 propuestas y materializa las 16 primeras. `placebo` añade fragmentos aleatorios. `hybrid` reserva al principio un cuarto del presupuesto a la búsqueda básica y después la alterna con la búsqueda ampliada, tras el posible consumo por episodios. El reparto es de diseño humano. Controlar el número de entradas no iguala los bytes ni la computación de preparación.

**Recuento de aciertos sobre todas las tareas, incluidas las abstenciones en el denominador** [S][R]. Las columnas de cada celda siguen el orden adquisición / recombinación / novedad / retención. El piloto reunió 1.008 tareas nuevas y 144 repeticiones, con 9.216 intentos. Tras observar el piloto se diseñó el híbrido. La validación usó diez semillas nuevas por dominio desde 3000, 1.680 tareas nuevas, 240 repeticiones y 19.200 intentos.

| Lote y presupuesto | Denominadores | Sin memoria | Repetición | Placebo | Biblioteca | Híbrido |
|---|---|---|---|---|---|---|
| Piloto 500 | 144/576/288/144 | 144/50/50/144 | 144/47/50/144 | 93/32/39/93 | 99/121/27/103 | — |
| Piloto 2.000 | 144/576/288/144 | 144/119/119/144 | 144/119/118/144 | 107/65/59/107 | 121/192/43/124 | — |
| Validación 500 | 240/960/480/240 | 240/81/101/240 | 240/81/98/240 | 140/71/80/140 | 179/206/41/186 | 203/173/79/205 |
| Validación 2.000 | 240/960/480/240 | 240/197/238/240 | 240/197/238/240 | 175/106/102/175 | 208/312/67/214 | 240/326/193/240 |

En recombinación más novedad, con presupuesto 2.000, el híbrido pasa de 435 a 519 aciertos sobre 1.440 frente a la búsqueda básica. Son +5,83 puntos, intervalo descriptivo por remuestreo de bloques dominio-semilla de +4,10 a +7,57. El híbrido comete 3 errores y se abstiene en 918 casos. Gana 129 recombinaciones y pierde 45 novedades. El trabajo aproximado por acierto baja de 5.374,3 a 4.289,5 operaciones contando candidatos y construcción de macros, pero el tiempo registrado sube de 7,31 a 8,95 segundos. El cronómetro de cada fila incluye el cálculo de la puntuación oculta. La novedad sigue perteneciendo a los tres lenguajes prefijados. La capacidad de formar macros puede ser perjudicial cuando desvía presupuesto de exploración.

### COGNITION-01 · Intervención causal

[D] Se comparan \(X\to Y\) e \(Y\to X\), con raíz uniforme y descendiente igual a la raíz XOR un ruido independiente \(N\sim\mathrm{Bernoulli}(p)\). Cada par diagonal tiene probabilidad \((1-p)/2\) y cada par fuera de la diagonal \(p/2\), en ambas hipótesis. Con prior equiprobable y sin pistas laterales, la observación pasiva no puede superar el 50 % de acierto **esperado**. Una intervención sobre X produce

\[
\Delta=P(Y=1\mid do(X=1))-P(Y=1\mid do(X=0))=
\begin{cases}1-2p& X\to Y,\\ 0 & Y\to X.\end{cases}
\]

El algoritmo estima \(p\) por la fracción de desacuerdos en la mitad observacional del presupuesto y dedica un cuarto a cada intervención. Decide \(X\to Y\) si \(\widehat\Delta>\max(0,(1-2\widehat p)/2)\), con desempate aleatorio. Al acercarse \(p\) a 0,5 desaparece la señal. El control pasivo desempata al azar por la simetría demostrada.

[E][S] El traspaso repitió `causality.run()` y obtuvo los seis recuentos de `causality_results.json`. En cada celda se dan aciertos pasivos / activos sobre 500 mundos, con 250 por orientación.

| Ruido | Presupuesto 32 | Presupuesto 128 |
|---|---|---|
| 0,10 | 251 / 481 | 260 / 500 |
| 0,25 | 243 / 411 | 276 / 483 |
| 0,40 | 228 / 321 | 237 / 379 |

Total de 1.495 frente a 2.575 aciertos sobre 3.000. El ensayo presupone dos variables, intervención perfecta, ruido independiente, ausencia de confusión y un generador conocido. Sigue abierta la extensión a otras estructuras causales y mediciones imperfectas.

<a id="sec-05"></a>

## H31–H66 · Qué conviene memorizar y cómo certificar una ruta

### Identificabilidad, reutilización y amortización

[D] **H31.** Una permutación arbitraria de \(n\) símbolos de la que se conocen \(k\) imágenes válidas en posiciones diferentes tiene \((n-k)!\) completaciones. Quedan exactamente \(n-k\) imágenes disponibles y cualquier biyección con los puntos pendientes es posible. Dos puntos sin observar aún permiten dos hipótesis. En una familia restringida la cuenta puede disminuir. `inicios/h65/pruebas.py` lo comprueba para \(n=5,6,7\) con \(k=n-2,n-1\).

[D] **H38, H45 y H49.** Las fuentes agrupan estos identificadores bajo un mismo argumento. Si una ruta \(p\) lleva de la identidad a \(t\) y una rama \(s\) lleva de \(z\) a \(t\), entonces ejecutar \(p\) y después \(s^{-1}\) alcanza \(z\). Se invierte el orden y se reemplaza cada paso por su inverso. La inducción sobre las inserciones mantiene rutas correctas para toda la biblioteca. Sustituir una ruta por otra más corta que produzca la misma transformación preserva la corrección. La identidad no garantiza minimalidad, ni permite extender directamente la regla a acciones irreversibles.

[D] **H59.** Sean \(B\) el coste fijo de construir, \(r\) el coste directo y \(s<r\) el coste por consulta una vez construido, enteros con \(B,r>0\) y \(s\ge0\). El óptimo retrospectivo para \(q\) usos es \(\min(qr,B+qs)\). El umbral de empate es \(B/(r-s)\). Una estrategia sin conocer la demanda paga directamente \(m=\lfloor(B-1)/(r-s)\rfloor\) veces y construye si llega la petición siguiente. Para \(q\le m\) es óptima. Si \(q>m\), paga \(B+qs+m(r-s)\), con exceso menor que \(B\), luego el coste es estrictamente inferior al doble del óptimo. La enumeración con \(B=1\ldots50\), \(r=1\ldots15\), \(s=0\ldots r-1\), \(q=1\ldots100\) dio razón máxima 1,98. Es una garantía de compra única y precios constantes. No certifica una velocidad de CPU.

### H65 · Reutilización de todas las ramas exploradas

[S][R] En `inicios/h65/`, tres permutaciones aleatorias y sus inversas generan 50 metas distintas mediante paseos de 30 o 31 pasos. Una búsqueda por anchura inversa encuentra una ruta hasta el índice preparado desde la identidad. Se reproduce la solución completa. Se comparan índice fijo, incorporación de metas, incorporación de ramas de distancia hasta dos, incorporación total (`all`) y caché estática con el tamaño final conocido (`equal`). Se congelan las entradas al terminar la tarea 39. La calibración probó profundidades 3–6 en diez semillas. La evaluación empleó 30 semillas por tamaño de la forma \(82000+101i\).

| Elementos | Profundidad all / fija calibrada | Composiciones medias all / equal | Ahorro total de all frente a equal | Ahorro en las 11 finales frente a equal |
|---|---|---|---|---|
| 7 | 3 / 4 | 1.498,43 / 1.913,77 | 21,70 % | −20,34 % |
| 8 | 4 / 4 | 3.726,27 / 4.842,77 | 23,06 % | −9,71 % |
| 9 | 4 / 5 | 9.979,10 / 13.833,03 | 27,86 % | 4,68 % |

[E] `verificar.py` volvió a confirmar calibración, igualdad de cuotas, recuentos frente a `V8.json` y 90/90 victorias totales en composiciones. Los intervalos de tiempo total frente a `equal` incluyen cero para los tres tamaños. Para nueve elementos se ejecutaron 865,63 frente a 403,90 instrucciones de solución. Con \(k\) ejecuciones por meta se añade \((k-1)L\) al recuento original, siendo \(L\) la longitud agregada. A diez usos se pierde el ahorro medio de unas 3.854 composiciones en ese ejemplo. El motor de nueve elementos se lanzó sin JIT. La generación de tareas y calibración quedan fuera del cronómetro. Los detalles figuran en `resumen.txt`, `resultados.json` y `zero.js`.

### H66-A · Composición algebraica y recompensa contextual

Se conservan **dos H66 distintos**. La rama de JavaScript en `inicios/h66/COGNITION_H66/` evalúa intersecciones entre rutas conocidas. La rama en C++ de la sección siguiente ensaya una factorización distinta, de la que parte H67.

[D] Para un grupo de permutaciones con biblioteca válida \(K\), si se encuentra \(u\in K\) con \(x=Tu\in K\), entonces \(xu^{-1}=T\). Basta concatenar la ruta de \(x\) con la inversa de la de \(u\) y verificar la ejecución. El algoritmo recorre claves y vuelve a búsqueda inversa ordinaria si no halla pareja. Si \(h\) de las \(|K|\) elecciones dieran una pareja y se muestreara uniformemente con reemplazo, la probabilidad de éxito tras \(m\) intentos independientes sería \(1-(1-h/|K|)^m\). El piloto aleatorio resultó desfavorable en general. La validación usó el recorrido en orden de construcción con límite nominal 1.024, excluyendo la identidad del bucle de parejas.

[S][R] En 90 mundos nuevos, 50 metas por mundo y seis configuraciones, hubo 990 problemas de evaluación final y 5.940 resoluciones de los problemas finales, aparte de las repeticiones cronometradas. Cada tiempo de tramo es la mediana de 21 repeticiones por configuración y mundo antes del promedio por tamaño. Tras una interrupción de memoria, la validación completa se volvió a ejecutar en lotes de diez con caché congelada compartida. Los intervalos se calcularon sobre 5.000 remuestreos emparejados por mundo.

| Tamaño | Tiempo BFS aprendido → recorrido aprendido, ms | Ahorro de tiempo e IC 95 % | Ahorro de operaciones | Recorrido estático a iguales entradas / caracteres, ms |
|---|---|---|---|---|
| 7 | 0,0766 → 0,0618 | 19,33 % [12,44, 24,56] | 6,74 % | 0,0494 / 0,0391 |
| 8 | 0,1547 → 0,1070 | 30,81 % [24,61, 35,98] | 10,76 % | 0,1018 / 0,0834 |
| 9 | 0,7315 → 0,4479 | 38,76 % [25,48, 48,73] | 14,36 % | 0,4790 / 0,3228 |

El mejor control estático por cuota de caracteres ganó en el tramo final en los tres tamaños. Contando la preparación y las 39 primeras tareas, el recorrido aprendido redujo el indicador de operaciones en 20,53 / 24,89 / 26,58 % frente al recorrido estático a iguales entradas y en 34,70 / 35,02 / 45,68 % frente a la variante con caracteres comparables. Se agregan composiciones, inversiones y pasos de comprobación. No se iguala RAM y no hay medición repetida del tiempo integral. El piloto posterior `h66.js` canceló pares inversos contiguos y redujo la carga de claves y rutas de 13.565 a 13.034, de 35.958 a 35.071 y de 170.601 a 164.601 caracteres. No superó el control fuerte. La implementación validada se llama `h66_scan_validated.js`.

[E][S] El selector de `reward.js` combina tamaño 7 u 8 y profundidad 1 o 4. Prueba tres acciones, primero una vez cada una y después con exploración aleatoria de probabilidad 0,15. Cada recompensa es \(R=-C\), con \(C\) el coste aproximado de la acción elegida. Después de incrementar el contador actualiza

\[
\delta=R-Q(c,a),\qquad Q(c,a)\gets Q(c,a)+\delta/N(c,a).
\]

Se archivaron los costes contrafactuales, pero el selector de recompensa solo vio el suyo durante los 528 entrenamientos. El coste elegido acumuló 1.671.970 operaciones en 95 / 124 / 309 selecciones de BFS, recorrido 64 y recorrido 1.024. En las 528 pruebas nuevas, BFS fijo gastó 1.594.436, recorrido 64 fijo 1.598.671, recorrido 1.024 fijo 1.594.404, selector reforzado 1.595.814, selector de información completa 1.592.941 y óptimo retrospectivo 1.591.421. El refuerzo perdió un 0,088 % frente al mejor fijo. La ventaja de aproximadamente 0,092 % de la información completa no amortiza por sí sola el cálculo de las alternativas de entrenamiento. La recompensa puede confundir dificultad y mérito. Verificar una respuesta sigue siendo una operación separada.

### H66-B · Reutilizar colisiones mediante estabilizadores

[D] Según `inicios/h66_zero/LEEME.md`, si \(P\) y \(Q\) coinciden sobre un bloque de posiciones \(B\), entonces \(P^{-1}Q\) fija cada elemento de \(B\). Una colisión de claves proyectadas proporciona por tanto un movimiento válido para el siguiente bloque. Si \(R\) coincide con la meta \(T\) sobre \(B\), la meta residual \(R^{-1}T\) fija ese bloque. Repetir y alcanzar la identidad reconstruye la meta como producto ordenado de representantes. En la primera fase en que dos descomposiciones difieren, sus imágenes del bloque son distintas y las correcciones posteriores fijan las posiciones correspondientes. Por ello los productos son distintos. Alcanzar \(n!\) productos, o \(n!/2\) si todos los generadores son pares, basta para certificar cobertura de la clase respectiva. Un recuento menor no impide haber cubierto el subgrupo generado.

Se combinan cuatro mecanismos. La cancelación de inversos comprime palabras. La indexación por bloques de dos posiciones y el tramo final de hasta cinco preparan memoria para consultas futuras. Las colisiones proporcionan movimientos residuales. Las mismas tablas sirven para otras metas del mismo mundo. Los modos 42, 32 y 51 controlan cancelación y tamaño del bloque frente a 52. Los fallos de cobertura del desarrollo motivaron el 72, que comprueba cobertura y puede pasar de 16 a 48 movimientos por fase. El 82 inspecciona además subrutas de hasta 16 pasos en las primeras 39 tareas y acepta sustituciones por otras más cortas de efecto idéntico. El 62 aplica ese aprendizaje sobre 52. Hay una caché auxiliar si falla la descomposición.

[S][R] `final.csv` conserva 100 semillas nuevas por tamaño, nueve repeticiones y 15.000 respuestas verificadas del modo 72, sin recurrir al auxiliar en 72 ni en 82. Las cachés parciales rivales se eligieron con otras 24 semillas por tamaño y por separado para tramo final y total. El cálculo incluye la ejecución de las rutas en CPU con SSSE3.

| Elementos | Tiempo final parcial → 72, µs | Ahorro final 72 | Ahorro total 72 | Ahorro final 82 | Ahorro total 82 |
|---|---|---|---|---|---|
| 7 | 0,5233 → 0,2000 | 61,78 % | 40,99 % | 60,91 % | −41,71 % |
| 8 | 1,2335 → 0,3356 | 72,79 % | 79,90 % | 70,93 % | −31,48 % |
| 9 | 7,8130 → 0,5520 | 92,94 % | 88,57 % | 92,85 % | 46,74 % |

Con nueve elementos, 72 ejecutó 305,39 movimientos finales frente a 88,05 del rival. El 72 ya funciona sin experiencia anterior y superó en promedio al 82. Repetir las mismas once preguntas 101 veces con índices precalculados favoreció a la caché completa, con medianas de 0,088 / 0,117 / 0,126 µs frente a 0,196 / 0,335 / 0,376 µs. El control escalar de `audit.csv` y `stream.csv` recorrió los mismos 3.834.360 pares mundo-estado, contados una vez. Con entradas externas contiguas el ahorro fue −62,64 / 55,14 / 74,68 %. Leyendo desde la propia tabla completa fue −95,62 / −56,95 / −6,67 %. La ubicación de los datos cambia la conclusión.

<a id="sec-06"></a>

## H67–H74 · Planificar sin inversas y descubrir qué estados importan

Las fuentes se hallan en `inicios/h74/`. El README agrupa H68 con H74 y H69 con H73. Se mantienen esas agrupaciones para evitar atribuciones más precisas de lo documentado. Los porcentajes de ahorro usan \(100(1-C_{método}/C_{control})\). Un valor negativo representa sobrecoste.

**H67. Compresión de rutas.** [D][S][R] Si dos palabras inducen exactamente la misma transformación, sustituir una por la otra dentro de cualquier contexto de composición conserva el resultado. `shorten.cpp` ensaya la sustitución de representantes del motor C++ por rutas más cortas mediante índices auxiliares de 800 o 3.000 estados. En `shorten_test.csv`, 50 semillas por tamaño y siete repeticiones además del calentamiento, el modo 42 redujo las longitudes medias de las once últimas rutas de 107,50 a 85,02, de 219,70 a 156,62 y de 304,74 a 183,04. Las medias de las medianas de tiempo total pasaron de 8,43 a 104,44, de 6,70 a 83,04 y de 25,46 a 637,55 µs. La preparación domina. No conviene activar esta versión de forma predeterminada.

**H70. Acciones irreversibles.** [D] Para una transición determinista \(f\), estados iniciales posibles \(S\) y meta \(G\),

\[
E_f(G)=\{x:f(x)\in G\},\qquad f(S)\subseteq G\iff S\subseteq E_f(G),\qquad E_{b\circ a}(G)=E_a(E_b(G)).
\]

Una preimagen \(A\) se puede eliminar si ya existe \(B\supseteq A\) alcanzada con igual o menor coste. Todo conjunto inicial cubierto por \(A\) lo está por \(B\), y las preimágenes preservan inclusión al extender las rutas. En anchura con costes unitarios los niveles anteriores no son más caros. Se implementa cobertura mediante intersección de máscaras de bits por elemento.

[S][R] `irreversible.py` generó 40 semillas, tres familias y 50 problemas por mundo. Existen 6.000 soluciones por construcción mediante paseos de 2–7 acciones. Se comprueba cada ejecución y se comparan las longitudes **agregadas** por secuencia y tramo con BFS. Se conservaron las medianas de tres repeticiones tras calentar. La caché directa incremental agrupa por origen, las inversas por meta. Al llegar al problema 40 se congela la memoria y las extensiones son temporales.

| Mundo | Expansiones con dominancia / caché directa | Tiempo total con dominancia / caché directa, ms | Tiempo del selector, ms |
|---|---|---|---|
| Rejilla de 25 estados | 2.438 / 4.965,4 | 10,120 / 9,016 | 10,125 |
| Mapa aleatorio de 24 | 5.425,8 / 10.324,8 | 24,282 / 16,314 | 23,005 |
| Reinicio de 14 | 511,05 / 551,325 | 2,104 / 1,052 | 1,106 |

**H69/H73. Selección de estrategia.** [S][R] Se calculó \(\rho=\sum_a |a(X)|/(|\mathcal A|\,|X|)\). Con \(\rho\ge0,9\) se usa caché directa, por debajo de 0,75 búsqueda inversa y en medio dominancia. Estos umbrales se eligieron tras el piloto y las tres medias de tiempo resultaron peores que la caché directa incremental. El modo 6 posterior comprueba otra regla de adquisición a demanda. Ninguno demuestra invención autónoma del selector óptimo.

**H71. Descubrimiento de equivalencia.** [D] A partir de observaciones \(o\) y de la tabla de transiciones conocida se define \(c_0(x)=o(x)\) y se recodifica la tupla

\[
c_{t+1}(x)=\operatorname{clase}\left(c_t(x),\big(c_t(a(x))\big)_{a\in\mathcal A}\right).
\]

Toda iteración que modifica la partición añade al menos una clase. Al estabilizarse, los estados de una misma clase dan la misma observación y cada acción conserva la equivalencia de sucesores. Por inducción sobre la longitud, ninguna secuencia de acciones distingue dos miembros. Si dos estados se separan en el refinamiento, una observación inmediata o una acción seguida del testigo anterior los distingue. Por ello el cociente conserva existencia y longitud mínima para objetivos observables. Esto requiere que la meta dependa de la observación.

[S][R] Los mapas de 16 estados latentes y las rejillas de 25 contienen copias permutadas con sucesores compatibles, cuatro acciones y tres colores. Python evaluó 180 mundos y la implementación C++ con adyacencia comprimida 400 nuevos. Las variantes 0 y 1 precalculan políticas en el espacio original y en clases. Las 2 y 3 resuelven por BFS a demanda en esos mismos espacios. Con factores de duplicación 4 / 16 / 64 / 256, los ahorros totales del modo 1 sobre 0 en C++ fueron 1,50 / 21,99 / 46,58 / 60,32 % en mapas y 18,87 / 30,98 / 52,75 / 64,82 % en rejillas. Para poca reutilización, BFS directa puede ganar contando preparación. Se mantiene la correspondencia física con las clases. El número de clases no mide por sí solo el tamaño de memoria.

**H68/H74. Aprendizaje acumulativo.** [D] Cada sufijo de una ruta mínima a un objetivo es mínimo desde su estado de inicio, pues reemplazarlo por otro más corto acortaría la ruta completa. Una búsqueda exhaustiva agotada certifica inalcanzabilidad. El modo 4 conserva rutas, sufijos y certificados negativos por clase y meta. El modo 5 hace lo mismo sin abstracción. El piloto omitió una condición de consulta de aciertos de caché y se descartó.

[S][R] En `learn_final.csv` hubo 320 secuencias nuevas, 16.000 instancias, nueve repeticiones por variante y congelación tras 39 problemas. El modo 4 ahorró 25,27–46,96 % en el tramo final frente a 3, con resultados totales mixtos. La caché completa original ganó al modo 4 en el tramo final. En `goal_final.csv` se probaron 160 secuencias nuevas y 8.000 problemas. El modo 6 construye una política inversa exacta por color cuando se solicita por primera vez, en las clases. El 7 usa los estados originales. En todos los mundos se conocían los tres colores antes de congelar y hubo once aciertos de caché finales.

| Duplicación | Ahorro total de 6 frente a 0 | Ahorro en las 11 finales frente a 0 | Ahorro final frente al precálculo en clases, modo 1 |
|---|---|---|---|
| Mapa ×64 | −135,06 % | 19,51 % | −2,41 % |
| Mapa ×256 | 16,96 % | 38,81 % | −3,87 % |
| Rejilla ×64 | −80,02 % | 18,18 % | −10,41 % |
| Rejilla ×256 | 13,98 % | 64,99 % | −0,24 % |

En ×256, los intervalos descriptivos del ahorro total frente a 0 son [4,48, 27,41] y [4,82, 22,46] %. La BFS directa original sigue ganando en coste integral. El resultado depende del número de tareas y del control escogido.

**H72. Transferencia.** [E][S] `transfer.py` refina la unión disjunta de los modelos fuente y destino con las mismas etiquetas observables y verifica que cada estado transferido coincide en observación y clase de todos sus sucesores. Las etiquetas físicas se permutan y se pasa de 4 a 64 copias por estado. En 100 pares equivalentes se reutilizaron las políticas aprendidas en 5.000 solicitudes. Al alterar una transición latente por par se rechazaron las 5.000 solicitudes de otros 100 pares. Las longitudes y abstenciones coincidieron con el cálculo completo. Una perturbación no observable podría ser aceptada. Las medias históricas de transferencia frente a reconstrucción fueron 5,55 / 3,52 ms en pares equivalentes y 9,19 / 3,16 ms en pares alterados. El coste de certificar destruyó la ventaja temporal.

**H72. Prueba con datos reales.** [D][E][R] En `realdata.py`, \(D_J(x,q)=\sum_{j\in J}(x_j-q_j)^2\le D(x,q)\). Si supera una cota superior obtenida con un candidato real, el punto no mejora al incumbente. Se usa tolerancia de \(10^{-10}\), orden por varianza decreciente y recálculo completo de supervivientes. Las diez particiones 70/30 de cada conjunto comprobaron el mismo índice que NumPy y la misma distancia, con tolerancia numérica, que cKDTree. El recuento excluye la comprobación final.

| Datos | Consultas por partición × dimensión | Reducción de lecturas de filtrado | Medianas en ms, denso / parcial / árbol |
|---|---|---|---|
| Dígitos | 540 × 64 | 23,04 % | 96,35 / 510,45 / 30,24 |
| Vino | 54 × 13 | 42,76 % | 0,56 / 5,49 / 0,20 |
| Variables biomédicas históricas | 171 × 30 | 42,66 % | 4,34 / 29,91 / 0,40 |

La reducción de lecturas coexistió con pérdida de velocidad en los tres casos. El ensayo usa búsqueda de vecinos sobre vectores de referencia. No evalúa decisiones clínicas.

### Reproducción y puntos de control de los primeros paquetes

[E] En el traspaso se repitieron los tres tests unitarios de COGNITION-01 y las 19.200 filas de validación coincidieron en todos los campos salvo tiempo. La causalidad coincidió íntegramente. H65 superó `pruebas.py` y `verificar.py`. En H66-A, `node test_validated.js` confirmó 576 identidades, la ejecución de todas las rutas de tres mundos, 99 soluciones finales, el límite de caracteres y la detección de una ruta corrupta. `reward.js` reconstruyó exactamente el JSON archivado. Los 120 mundos de H70 y las 200 parejas de transferencia de H72 coincidieron en todas las columnas salvo los relojes. Los tiempos históricos y los lotes C++ permanecen identificados como resultados registrados.

Para reproducir en copias de trabajo, conservar las opciones y semillas de los archivos originales. Las rutas se expresan desde la raíz del ZIP descomprimido.

| Directorio | Secuencia de comprobación o reproducción |
|---|---|
| `inicios/h01/COGNITION_01/` | `python3 -m unittest -v test_experiment.py`, `python3 experiment_v1.py --seeds 6 --budgets 500 2000 --out piloto_nuevo`, `python3 experiment.py --seeds 10 --budgets 500 2000 --seed-offset 3000 --out validacion_nueva`, `python3 causality.py --out causal_nuevo.json` |
| `inicios/h65/` | `python3 verificar.py` y `python3 pruebas.py`. Para regenerar usar `python3 run.py` y `python3 resumen.py` con Node disponible |
| `inicios/h66/COGNITION_H66/` | `node test_validated.js` y `node --expose-gc --max-old-space-size=256 reward.js > repeticion.json`. Para la validación por lotes usar los argumentos del LEEME con Node 24 |
| `inicios/h66_zero/` | `bash reproduce.sh` en Linux x86-64 con SSSE3, g++ y Python. Sobrescribe CSV |
| `inicios/h74/` | Seguir `README.md`, con g++ C++17 y SSSE3 para H67. Las pruebas Python principales usan biblioteca estándar. `realdata.py` requiere NumPy, SciPy y scikit-learn |

<a id="sec-07"></a>

## Rama de intérpretes de H75 a H115

La cuestión central es qué cambia dentro de una máquina cuando resuelve una tarea y si ese cambio permite resolver una tarea distinta. Hay tres resultados separables. **Adquirir** una regla reduce la incertidumbre sobre una operación. **Reutilizarla** puede abaratar otra adquisición. **Ampliar la expresividad** exige exhibir una función aprendida que ningún programa del lenguaje anterior pueda calcular bajo el mismo contrato. Una macro puede lograr lo segundo sin lograr lo tercero.

El recorrido documental sigue `rama_interpretes/H75/`, `rama_interpretes/H91/`, `rama_interpretes/H101/` y `rama_interpretes/H108/`. H83–H90 estudió sensores, ventanas estacionarias, soporte y umbrales. H100 combinó un selector de 30 rutinas de sensores y exploración simbólica en experimentos separados. Son antecedentes de la rama. Las numeraciones se solapan con otros trabajos de Interacciones. Los resultados de latencia de sensores no se extrapolan a los intérpretes. Cuando un informe agrupa varias hipótesis se conserva la agrupación.

[D] designa una deducción bajo premisas, [E] una observación empírica, [S] un entorno simulado, [H] una hipótesis y [R] una cifra o afirmación procedente de los informes y registros anteriores. Una prueba de corrección del modelo, una verificación exhaustiva en un universo finito y una muestra de ejecuciones de código responden a preguntas distintas. Los resultados [R] se documentan a partir de los registros locales. Su inclusión aquí no implica una réplica independiente.

### H75 y H76 · Qué se aprende y qué queda certificado

[H] Si cada acción desconocida pertenece a una familia finita de funciones, una sola observación puede determinar muchas transiciones. Se recuperan ideas de H66 sobre cocientes y coste y de H70, H71 y H74 sobre preimágenes, equivalencia y memoria. La implementación Python es independiente del motor C++ anterior.

[S][R] El mundo binario tiene cinco variables, 32 estados y 115 reglas distintas. El ternario tiene cuatro variables, 81 estados y 92 reglas. Las acciones ocultan asignaciones, incrementos, copias desplazadas, máximos, mínimos y sumas modulares. Se puede preparar cualquier estado, aplicar una acción y leer exactamente el estado siguiente. La posibilidad de reiniciar incluso después de una acción irreversible forma parte del experimento.

En el régimen denso hay ocho acciones. Tras 20 tareas cambia el conjunto más demandado, mientras la evaluación global usa las ocho desde el inicio. En el disperso solo se demandan y evalúan cuatro de las 24. Cada mundo aporta 40 secuencias formativas de dos a cinco pasos y 90 secuencias reservadas de seis a diez, 60 para el conjunto de evaluación global correspondiente y 30 para las primeras cuatro acciones. Las cinco mediciones de progreso reutilizan esas 90 tareas sin actualizar la memoria con ellas.

[D] Sea \(X\) el conjunto de estados, \(\mathcal F\) el diccionario y \(D_a\) el historial de la acción \(a\). Se mantienen

\[
V_a=\{f\in\mathcal F\mid \forall(x,y)\in D_a,\ f(x)=y\},\qquad
Y_a(x)=\{f(x)\mid f\in V_a\}.
\]

Cada observación intersecta la máscara de reglas compatibles con la de las que dan la respuesta obtenida. Si la regla verdadera pertenece a \(\mathcal F\), es estable y se mide sin error, permanece en \(V_a\) por inducción. Un conjunto \(Y_a(x)\) unitario certifica la transición. Un conjunto vacío indica incompatibilidad. Si cada paso de una trayectoria queda determinado, la trayectoria calculada es la verdadera por inducción desde el estado inicial. El auditor reconstruye las versiones enumerando tablas y comprueba las máscaras. Esta independencia de cálculo comparte la hipótesis del diccionario.

### H77 y H78 · Elegir mejor una observación y razonar con pérdidas

[D] Una pregunta en \(x\) particiona la versión \(V\) en bloques \(B_y(x)=\{f\in V\mid f(x)=y\}\) no vacíos. Es legítimo sustituirla por \(z\) si cada bloque de \(z\) está contenido en uno de \(x\). La respuesta en \(z\) determina entonces la respuesta en \(x\). La función verdadera pertenece a ambos bloques posteriores, por lo que el de \(z\) es subconjunto del de \(x\).

Para comparar trayectorias completas, supóngase que la versión del refinador está contenida en la pasiva antes de un paso. Si el pasivo ya conoce la respuesta, el refinador también. Si el pasivo mide, el refinador puede saberla o medir una vez en una partición que refine la requerida sobre su propia versión. Tras el paso se conserva la inclusión y ambos llegan al mismo estado. El caso inicial es la igualdad de versiones. Así, con tareas comunes, preparación libre, costes unitarios y sin exploración extra, el refinador nunca necesita más consultas acumuladas que el pasivo. El propio \(x\) siempre es admisible. El coste de buscar \(z\) y la optimalidad global quedan fuera de la garantía.

[E][S][R] En `H75/invariants.json` se registran 200 mundos, 8.000 tareas, 27.751 pasos y 128.000 comprobaciones de inclusión, con 1.848 consultas redirigidas y 317 evitadas. No se detectaron violaciones. Frente al pasivo, el ahorro final de `refine_entropy` fue 5,69 % en denso y 6,58 % en disperso, con intervalos descriptivos de remuestreo por mundo de 4,65 a 6,76 % y de 5,29 a 7,98 %.

[D] En una secuencia \(a_1,\ldots,a_k\) se puede certificar solo la salida mediante

\[
S_0=\{x_0\},\qquad S_{i+1}=\bigcup_{s\in S_i}\ \bigcup_{f\in V_{a_{i+1}}}\{f(s)\}.
\]

El estado real pertenece a cada \(S_i\) por inducción. Al reutilizar una acción, la unión permite escoger reglas diferentes en distintas apariciones, así que puede incluir recorridos imposibles. Si el conjunto final es unitario, toda incertidumbre intermedia es irrelevante. Por ejemplo, un borrado común a todos los caminos puede hacerlos converger. Si quedan varios valores, el procedimiento es inconcluyente.

En planificación, el grafo de transiciones determinadas está contenido en el verdadero y este en el de todas las transiciones posibles. Con coste unitario, la búsqueda en anchura da \(d_{\rm posible}\le d_{\rm real}\le d_{\rm determinado}\), admitiendo distancia infinita. Todo camino del primer grafo mencionado, el de transiciones determinadas, es factible. Si las cotas finitas coinciden, también es óptimo. Los objetivos se obtuvieron ejecutando secuencias reales y descartando coincidencias triviales con el origen. No se resuelve toda la planificación robusta.

### H79 y H80 · Recompensa, curiosidad, demanda y controles

[H] Una señal útil debería recompensar la reducción verificable de incertidumbre allí donde se espera demanda futura. En `H75/experiment.py` se aproximan sorpresa, progreso y valencia con contadores. Son definiciones computacionales elegidas por diseño. El experimento carece de medición biológica, vivencia subjetiva, mecanismo de dolor y objetivo de autopreservación.

Para una acción, sean \(n\) sus mediciones, \(d\) su demanda acumulada, \(C(V)\) el número de estados ya certificados y \(M=|X|\). La ganancia realizada es \(g=\log_2(|V|/|V'|)\), la sorpresa firmada \(\delta=g-\bar g_{\rm previa}\) y la recompensa \(r=(C(V')-C(V))/M-0,10\). La media previa parte de cero. Con distribución uniforme sobre las hipótesis supervivientes, \(p_y=|B_y|/|V|\).

\[
\mathbb E[g]=-\sum_y p_y\log_2 p_y,\qquad
G(x)=\sum_y p_y C(B_y(x))-C(V).
\]

[D] La primera igualdad se obtiene sustituyendo el tamaño del bloque posterior en \(g\). La segunda cantidad estima cobertura adicional. La uniformidad se usa al ordenar consultas. La validez del certificado solo requiere conservar la regla verdadera. El selector de cobertura calcula \(G\) para los cuatro mejores estímulos por entropía, sin garantizar el máximo entre todos.

| Política | Regla de adquisición |
|---|---|
| `full_table` y `lazy_table` | Medir toda la tabla o conservar únicamente los pares solicitados |
| `full_symbolic` y `lazy_symbolic` | Identificar por entropía todas las acciones al inicio o cada una al primer uso |
| `passive` | Preguntar solo ante una transición solicitada indeterminada |
| `random` y `novelty` | Elegir una acción sin resolver al azar o la menos medida y un estado incierto aleatorio |
| `surprise`, `progress` y `motivation` | Ordenar por valor absoluto de la última sorpresa más \(1/(1+n)\), por \((1+\sum g)/(1+n)\) o por \(d+1\), respectivamente. Elegir luego el estado por entropía |
| `entropy` y `certificate` | Maximizar la entropía o la estimación de cobertura adicional |
| `valence` | Ordenar acciones por \((\sum r+0,20)/(1+n)+0,10/\sqrt{1+n}\) y elegir el estado por entropía |
| `refine_entropy` y `refine_cert` | Restringirse a refinamientos válidos, usando entropía o cobertura, sin experimento adicional |
| `integrated` y `refine_plus` | Usar la puntuación integrada. La segunda redirige también las consultas obligatorias por refinamiento |
| `adaptive` | Ponderar la cobertura por la demanda de las últimas 32 acciones y añadir la parte positiva de la valencia media |

Si \(A\) es el número de acciones, la política integrada usa \(p=(d+2)/(\sum_a d_a+2A)\) y puntúa \(16pG/M+0,12\min(1,\max(0,\delta))+0,12/(1+n)\). Se inhibe por debajo de 0,20. La adaptativa usa \(p=(d_{32}+0,25)/(L+0,25A)\) para una ventana de longitud \(L\le32\), puntúa \(16pG/M+0,20\max(0,\bar r)\) y se inhibe por debajo de 0,35. Los coeficientes son fijos. La exploración añade como máximo una pregunta por tarea a las necesarias para resolverla.

[E][S][R] Los cinco lotes suman 920 mundos, 119.600 instancias mundo y problema y 10.640 ejecuciones mundo y política. Los tres primeros lotes, de 200 mundos cada uno, exploraron los mecanismos, el refinamiento y la demanda dispersa. En el primero, las políticas desde `random` hasta `certificate` alcanzaron 100 % de cobertura final con entre 32,30 y 35,49 consultas medias, frente a 30,84 de identificación simbólica completa. En el disperso exploratorio, novedad consumió 57,76 preguntas, sorpresa 51,47, progreso 51,83, demanda 49,91 e integración 16,67. Las columnas antiguas de resultado final repiten la cobertura paso a paso, pues H78 aún no se medía.

Los dos lotes finales usan 160 mundos cada uno, mitad de cada dominio. La tabla muestra consultas medias y porcentaje de trayectorias globales reservadas completamente determinadas al terminar 40 tareas. Una abstención reduce cobertura.

| Método | Consultas densas | Cobertura densa | Consultas dispersas | Cobertura dispersa |
|---|---|---|---|---|
| Tabla completa | 452 | 100 % | 1.356 | 100 % |
| Tabla a demanda | 97,31 | 0,53 % | 82,18 | 9,92 % |
| Simbólico completo | 30,84 | 100 % | 92,58 | 100 % |
| Simbólico a demanda | 30,84 | 100 % | 15,47 | 100 % |
| Pasivo | 34,16 | 73,30 % | 17,86 | 98,08 % |
| Refinamiento por entropía | 32,21 | 78,04 % | 16,69 | 98,27 % |
| Refinamiento por cobertura | 32,23 | 78,36 % | 16,70 | 98,27 % |
| Valencia | 33,14 | 100 % | 57,43 | 98,38 % |
| Adaptativo | 33,30 | 98,17 % | 16,63 | 100 % |
| Entropía | 32,58 | 100 % | 55,34 | 99,05 % |
| Integrado | 32,94 | 99,57 % | 16,57 | 100 % |
| Refinamiento e integración | 32,15 | 99,57 % | 16,125 | 100 % |

Al exigir solo resultado final en denso, el pasivo sube al 78,48 %, el refinamiento entrópico al 82,38 % y el integrado con refinamiento al 99,71 %. En disperso, este último ahorra 98,81 % frente a la tabla completa y 82,58 % frente al simbólico completo, pero gasta 4,24 % más que el simbólico a demanda. Ambos métodos a los que corresponde esa última comparación certifican factibilidad en el 100 % de objetivos y optimalidad en el 92,85 %. El conocimiento completo logra ambos al 100 %. La exploración anticipa cambios de demanda en algunos mundos. El control simbólico a demanda impide atribuir una ventaja general a la recompensa.

### H81 y H82 · Transferir sin excluir prematuramente alternativas

[H] Cuatro reglas aprendidas pueden reducir el espacio de búsqueda de seis acciones nuevas si cada acción compone dos de ellas. Esa forma de composición se proporciona. Se deduplican tablas de las 16 parejas posibles y se compara con todas las parejas del diccionario original y con medir las seis acciones enteras.

[E][S][R] En 200 mundos nuevos se verificaron las tablas y 12.000 secuencias nuevas, todas correctas para los tres métodos. El coste medio de las seis acciones fue 339 observaciones con tabla, 30,415 desde cero y 9,555 con transferencia. El ahorro frente al descubrimiento desde cero fue 68,58 %, con intervalo descriptivo de 67,64 a 69,53 %. Cargando únicamente a la transferencia las 15,35 consultas previas, el total de 24,905 aún ahorra 18,12 %. Los tiempos medios registrados fueron 8,264 ms desde cero y 0,425 ms reutilizando, más 0,686 ms de adquisición inicial. Se excluyó la construcción compartida del diccionario amplio. Si medir es gratis, la tabla puede ser más rápida.

[E][S][R] La prueba adversarial reveló 109 identificaciones falsas entre 200 acciones ajenas a la clase estrecha. Las otras 91 produjeron incompatibilidad detectable. Auditar cuatro estados nuevos detectó 100 de los 109 errores y ocho detectaron los 109 en esta muestra. Ninguna de esas cantidades garantiza detección universal.

[D] H82 mantiene en paralelo todas las primitivas y todas sus composiciones dobles. La memoria propone. Los experimentos discriminan propuestas o eliminan alternativas amplias si la propuesta es cierta. Cuando se agotan las propuestas se continúa con la familia amplia. Solo se acepta una tabla amplia única. Dos tablas distintas discrepan en alguna entrada, de modo que elegir una pregunta discriminativa elimina al menos una candidata. Finitud, realizabilidad amplia y respuestas fiables garantizan terminación correcta.

[E][S][R] En `H75/challenge_final.json`, 200 mundos aportaron 400 operaciones. Tanto el selector amplio desde cero como el guiado comprobaron las 400. Dentro de la clase estrecha el coste pasó de 5,055 a 4,060 consultas, un ahorro del 19,68 %. Fuera de ella pasó de 6,190 a 6,225, un aumento del 0,57 %. El aprendizaje previo común costó 15,39. La garantía se rompe si también falla la clase amplia.

<a id="sec-08"></a>

## De la memoria de soluciones a las primitivas semánticas

### H91 a H94 · Inventar vocabulario por compresión de soluciones

[H] Si varias soluciones contienen un fragmento recurrente, tratarlo como instrucción reduce la profundidad de búsqueda de programas afines. `H91/sequence.py` parte de dos universos cerrados. Las listas ternarias hasta longitud cuatro suman \(1+3+9+27+81=121\) estados. Las palabras binarias hasta longitud seis suman 127. Se conoce la semántica de 13 instrucciones por dominio.

- Las listas admiten inversión, ordenación, rotación, incremento modular, complemento, supresión del primer o del último elemento, selección de posiciones pares, eliminación de ceros, eliminación de repeticiones contiguas, máximo de prefijo, diferencia adyacente e intercalación de posiciones pares e impares.
- Las palabras binarias admiten `rev`, `flip`, `rot`, `shift`, `gray`, `prefixxor`, `paritymask`, `dropzeros`, `tail`, `init`, `swap`, `orprev` y `andprev`. El programa solo encadena instrucciones.

[D] La firma \(\sigma(P)=(P(x))_{x\in X}\) determina la función en \(X\). Si dos firmas coinciden, componer cualquiera con la misma función produce idéntica firma en ese universo. La enumeración desde la identidad puede conservar un representante por firma. Fuera de \(X\) esta sustitución puede cambiar el resultado.

[S][R] El índice inicial consume 350.000 aplicaciones por dominio, incluidas las redundantes, con 158.081 y 218.729 firmas. En cada mundo se ocultan tres motivos de longitud mínima tres dentro de ese índice. Se intercalan entre instrucciones de contexto para obtener 24 tareas formativas resolubles por el índice. El aprendiz recibe la firma completa de cada objetivo y obtiene sus propias soluciones. El generador puede cambiar determinísticamente la semilla para completar el currículo. La evaluación exige firmas nuevas y distintas, con hasta 30 objetivos por régimen y mundo. Los relacionados recombinan motivos previos, los desplazados usan motivos diferentes y los aleatorios encadenan seis instrucciones.

Se buscan fragmentos de longitud \(\ell\) entre dos y cinco presentes en al menos dos soluciones. Para \(k\) usos, la puntuación \(k(\ell-1)-\ell\) estima las instrucciones ahorradas al abreviar cada uso y pagar la definición. Se exige ganancia positiva, se deduplican firmas y se sustituyen fragmentos iterativamente hasta ocho conceptos. Es una heurística de longitud de descripción. El vocabulario admite jerarquía, pero se expande a primitivas antes de ejecutar. Por construcción, cualquier programa ampliado se traduce al lenguaje original.

[E][S][R] Se analizaron 160 mundos, 3.840 soluciones formativas y 1.120 ejecuciones de métodos, con 5,8375 macros inventadas de media. Cada índice nuevo dispone de 15.000 aplicaciones, salvo la caché grande, con 350.000. El presupuesto es por índice congelado. Se comprueba cada solución en todos los estados con un intérprete separado. La tabla indica la cobertura de 14.277 objetivos nuevos. Una búsqueda fallida es abstención.

| Vocabulario o índice | 4.771 relacionados | 4.706 desplazados | 4.800 aleatorios |
|---|---|---|---|
| Primitivas | 18,88 % | 19,06 % | 41,77 % |
| Pares estáticos | 13,62 % | 13,11 % | 27,65 % |
| Soluciones completas memorizadas | 27,19 % | 13,75 % | 26,44 % |
| Fragmentos aleatorios | 26,18 % | 15,00 % | 28,69 % |
| Macros por compresión | 71,47 % | 14,36 % | 28,67 % |
| Mitad base y mitad macros | 68,31 % | 14,94 % | 31,54 % |
| Caché grande | 51,41 % | 50,30 % | 80,96 % |

En relacionados, la ventaja de las macros frente a primitivas fue de 52,59 puntos, con intervalo descriptivo de 49,18 a 56,09. Frente a la caché grande fueron 20,06 puntos, de 15,69 a 24,10. El índice medio de macros tenía 8.908 firmas frente a 188.405 de la caché. Los costes de almacenamiento de cada firma y de adquisición compartida siguen importando. En los otros dos regímenes hay transferencia negativa frente a primitivas. Al probar diez entradas más largas por tarea resuelta, la exactitud de las macros en relacionados fue 87,32 % **condicionada al éxito previo**. Los métodos resuelven subconjuntos distintos, y la equivalencia finita admite colisiones al extrapolar.

### H95 y H96 · Descubrir separadores y escoger representación

[D] Para una función booleana \(F(A,B)\), cada asignación \(a\) determina el residuo \(F_a(b)=F(a,b)\). Existe una representación \(F(a,b)=g(h(a),b)\) con un único bit intermedio exactamente cuando hay a lo sumo dos residuos distintos. En una dirección, dos entradas con igual bit producen la misma fila. En la otra, se numeran las filas distintas con 0 y 1 y se usa \(g\) para leer la fila indicada. Si solo hay una fila, el bit puede ser constante. El argumento requiere conocer o certificar la igualdad de las filas completas.

[S][R] En `H91/structure.py` se observan las 512 entradas de cada función de nueve variables. Se eliminan variables no esenciales, se exploran subconjuntos, se seleccionan hasta dos separadores según longitud estimada y se recurre. El código resultante combina tablas locales y referencias a una biblioteca adquirida a partir de seis tablas de tres variables por mundo. Se normalizan permutaciones de argumentos y complemento de salida. La búsqueda limitada no garantiza compresión óptima.

[E][S][R] Cien mundos aportan cuatro funciones cada uno. Un decodificador separado comprueba todas las entradas. Las medias se expresan en bytes según las codificaciones implementadas. Los diagramas binarios reducidos prueban seis órdenes y cuentan cinco bytes por nodo más dos de raíz.

| Estructura | Tabla | zlib | Diagrama | Programa desde cero | Con memoria | Selector con tipo |
|---|---|---|---|---|---|---|
| Bloques aprendidos | 64 | 44,71 | 128,45 | 17 | 14,01 | 15,01 |
| Bloques nuevos | 64 | 42,92 | 118,50 | 17 | 16,19 | 17,19 |
| Bloques solapados | 64 | 33,67 | 80,45 | 19,87 | 19,86 | 20,83 |
| Aleatoria | 64 | 75 | 636,05 | 74 | 74 | 65 |

La contribución incremental de la memoria en relacionados es 17,59 % frente al programa desde cero. La biblioteca compartida cuesta otros 11,02 bytes por mundo. `representation_select.py` compara programa, tabla y zlib sin consultar la etiqueta del régimen. Añade un byte de tipo. Escoge programa en 100, 100 y 98 casos de los primeros tres grupos, zlib en los otros dos solapados y tabla en las 100 funciones aleatorias. El coste excluye el intérprete común y presupone observación completa.

### H97 · Recombinación exacta con prefijos irreversibles

[D] Dados objetivo \(T\) y prefijo \(P\), existe algún sufijo funcional \(Q\) con \(T=Q\circ P\) si y solo si

\[
P(x)=P(y)\ \Longrightarrow\ T(x)=T(y).
\]

La necesidad se obtiene aplicando \(Q\). Para la suficiencia se define \(R(P(x))=T(x)\). La implicación garantiza que elegir otro representante de la misma fibra da el mismo valor. Cualquier extensión de \(R\) fuera de la imagen de \(P\) sirve. Si \(Q\) debe pertenecer a un catálogo, se intersectan las listas de candidatos que cumplen \(Q(z)=R(z)\) para cada \(z\) de la imagen. Se empieza por las restricciones más selectivas. Una intersección vacía para cada prefijo excluye todas las parejas del catálogo. La comprobación final vuelve a componer ambas tablas.

[E][S][R] `H91/test_invariants.py` contrastó 104 elementos, 10.816 parejas, 2.982 composiciones distintas y 500 blancos negativos con enumeración exhaustiva. Hubo acuerdo total. En la primera evaluación, 60 mundos aportaron 1.796, 1.775 y 1.800 objetivos por régimen. Con 2.500 aplicaciones de generación, los catálogos base, aprendido y combinado contenían de media 1.655, 1.669 y 1.237 firmas.

| Método | Relacionados | Desplazados | Aleatorios |
|---|---|---|---|
| Recombinación base | 74,61 % | 68,62 % | 100 % |
| Recombinación aprendida | 99,44 % | 57,97 % | 88,67 % |
| Recombinación combinada | 98,61 % | 54,08 % | 86,50 % |
| Caché grande | 51,78 % | 48,90 % | 79,89 % |

El catálogo base incluye todas las funciones de longitud hasta tres. Por ello, cualquier programa de longitud seis puede dividirse en dos mitades disponibles. La mejora aprendida en relacionados fue 24,83 puntos, con intervalo de 19,82 a 29,94.

En una réplica de 40 mundos con 1.186, 1.188 y 1.200 objetivos, el presupuesto de 5.000 aplicaciones se asignó íntegro a primitivas o por mitades a primitivas y macros. La base obtuvo 84,23 %, 88,89 % y 100 %. La unión obtuvo 99,75 %, 82,07 % y 100 %. La caché grande alcanzó 49,66 %, 53,28 % y 80,92 %. El cambio de la unión frente a la base fue de +15,51 puntos en relacionados y −6,82 en desplazados. Los intervalos fueron de 11,02 a 20,44 y de −10,27 a −3,33. Los tiempos medios registrados para el lote de consultas relacionadas fueron 100,28 ms, 32,86 ms y 0,036 ms para base, unión y caché. Las matrices e índices invertidos tienen coste adicional. El alcance con pocos elementos y la rapidez de consultar respuestas precalculadas son propiedades diferentes.

### H98 · Cuánta certeza permiten las consultas parciales

[D] Para una pregunta que divide \(V\) en bloques \(B_i\), la cantidad esperada de supervivientes bajo uniformidad es \(\sum_i |B_i|^2/|V|\). Cada bloque ocurre con probabilidad proporcional a su tamaño. Minimizar la suma de cuadrados busca una partición equilibrada. Este criterio local puede diferir del óptimo para una secuencia completa de preguntas.

[E][S][R] `H91/active.py` oculta las firmas de 1.440 tareas de 60 mundos. Se unen índices base y aprendido de 5.000 aplicaciones cada uno. En 470 objetivos contenidos en la unión, los métodos desde cero, guiado y aleatorio acertaron todos con 4,02, 4,14 y 6,08 consultas medias, frente a 123,54 entradas de tabla. El método restringido a memoria acertó 422, se abstuvo en 13 y erró en 35. El guiado no mejoró el coste del selector desde cero.

Entre 970 objetivos ajenos a la unión, las parejas de identificaciones falsas y abstenciones fueron 601 y 369 desde cero, 641 y 329 con guía, 619 y 351 con memoria restringida y 415 y 555 al azar. La auditoría posterior recorre lo no medido hasta la primera discrepancia, sin sintetizar un reemplazo. En un éxito exhaustivo se paga el resto de la tabla.

[D] Si se permite una función arbitraria en un dominio con al menos dos salidas posibles y queda una entrada sin medir, se pueden construir dos funciones idénticas en todo lo observado y distintas allí. Incluso adaptando las preguntas, ambas producen el mismo historial hasta detenerse, fijando también el azar del algoritmo. Toda respuesta única será errónea en al menos un mundo. La certeza por muestras parciales depende de hipótesis justificadas o evidencia adicional.

### H99 · Estados aprendidos y transferencia de estructura dinámica

[D] En un autómata determinista de aceptación, el residuo de \(p\) asigna a cada sufijo \(w\) la respuesta a \(pw\). Si dos residuos coinciden para todos los sufijos también coinciden después de añadir una letra común, pues basta anteponerla al sufijo. Esto permite usar residuos como estados. La implementación de L* de Angluin en `H91/automata.py` aproxima la relación mediante una tabla de prefijos y sufijos. El cierre exige representante para cada extensión de un paso. La consistencia exige que filas iguales tengan extensiones iguales. Una inconsistencia añade un sufijo discriminante y un contraejemplo aporta prefijos.

El docente recorre el producto de la hipótesis y el autómata real desde sus estados iniciales. Un par con etiquetas divergentes aporta una palabra testigo. Si se agotan los pares alcanzables sin divergencia, cualquier palabra lleva por inducción a uno de esos pares y recibe la misma respuesta. Este docente conoce la máquina verdadera. La transferencia intenta conservar el grafo previo, vuelve a medir las etiquetas de sus representantes y solicita equivalencia. Si falla, L* reutiliza observaciones y contraejemplo.

[E][S][R] Se estudiaron grafos aleatorios, aritmética modular y patrones de prefijo o sufijo, 100 mundos por familia. Hubo 300 tareas iniciales y 1.800 posteriores. Ambos métodos certificaron las 1.800 y comprobaron además 50 cadenas largas por tarea y método.

| Régimen y método | Pertenencias medias | Equivalencias medias | Aristas de producto medias | Reutilizaciones directas |
|---|---|---|---|---|
| Mismo grafo, desde cero | 50,466 | 2,773 | 41,87 | No aplica |
| Mismo grafo, transferencia | 17,363 | 1,503 | 21,34 | 805 de 1.200 |
| Grafo distinto, desde cero | 56,235 | 2,927 | 45,22 | No aplica |
| Grafo distinto, transferencia | 58,038 | 3,427 | 50,61 | 46 de 600 |

La reducción en pertenencias fue 65,60 % al conservar estructura y hubo sobrecoste del 3,21 % al cambiarla. La tarea inicial consumió 50,357 pertenencias de media. Cargando ese coste solo a la transferencia para cuatro tareas relacionadas y dos desplazadas, el total medio fue 235,88 frente a 314,33, un ahorro del 24,96 %. La consulta de equivalencia exige trabajo adicional.

### H101 y H102 · Aprender una instrucción que escribe en flujo

[H] Un transductor finito con emisión variable puede convertirse en una instrucción atómica para el usuario del lenguaje. El diseño aporta estados, una transición por símbolo, emisión de una palabra posiblemente vacía y ausencia de emisión final. El aprendiz recibe alfabeto y acceso a la salida completa. Descubre estados, transiciones y emisiones. La clase de intérprete está fijada desde el principio.

[D] Sea \(F\) la salida. Se exige \(F(\epsilon)=\epsilon\) y que \(F(p)\) sea prefijo de \(F(pw)\). Así queda definida de forma única la salida residual \(D_p(w)\) mediante \(F(pw)=F(p)D_p(w)\). En `H101/learner.py` se agrupan prefijos por sus residuos sobre un conjunto de pruebas que empieza con letras individuales. La transición desde el representante \(p\) al leer \(a\) emite \(D_p(a)\) y lleva al representante de \(pa\). Si una palabra falla, se recorre sustituyendo cada prefijo extendido por su representante. Si ninguna sustitución cambiara la salida sobre el sufijo restante, por concatenación la respuesta sería correcta. En algún paso difiere y el sufijo correspondiente separa dos prefijos antes confundidos. Se incorpora y se reconstruye el modelo.

La comparación posterior de dos máquinas explora pares alcanzables. Si todos los pares emiten lo mismo para cada letra, la igualdad para toda palabra sigue por inducción. Un primer desacuerdo de emisión, tras un camino de emisiones iguales, proporciona un testigo al detenerse ahí. La ausencia de salida final es esencial para esta comprobación directa.

[E][S][R] El límite por intento fue 64 estados y 10.000 entradas. Se sondearon palabras binarias hasta longitud cuatro, 48 aleatorias de longitud 5 a 20 y consultas adaptativas. En 400 máquinas con expansión garantizada sobre `1` se obtuvieron 400 equivalencias antes de incorporar contraejemplos del juez, con 94,4025 consultas distintas de media. La referencia de un estado falló las 400. Todas exceden el lenguaje binario H91 porque ninguna primitiva previa aumenta la longitud, propiedad preservada por composición. En 200 máquinas con activación excepcional por un patrón de 8 a 16 bits, solo 29 pasaron al principio. El juez permitió reparar las otras 171. Los recuentos de entradas no incluyen la exploración del producto.

### H103 · Operaciones reales bajo alfabetos declarados

[E][R] `H101/external.json` registra modelos de 4 y 8 estados para `expandtabs` de anchos 4 y 8, uno para `html.escape`, uno para `str.casefold` y dos para `str.title`. Requirieron respectivamente 247, 391, 139, 139 y 175 consultas. Coincidieron con Python en 46.108 entradas cortas reservadas de hasta cinco caracteres y 5.000 cadenas de longitud 30 a 150. Se rechazaron inversión y conversión a minúsculas con sigma final contextual por violar la condición de prefijo. La prueba cubre las muestras y alfabetos declarados en `experiment.py`. Queda abierta la equivalencia sobre Unicode general.

### H104 y H105 · Separación sin aumentar la longitud

[E][S][R] El primer intento calculó el cierre de H91 sobre todas las palabras binarias de longitud cero a dos. Sus 2.265 firmas no separaron ninguna de 400 máquinas conservadoras de longitud. Coincidir en ese dominio reducido deja abierta la equivalencia global. Una segunda serie de 400 máquinas emite en cada paso el bit o su complemento según el estado. Se aprendieron 397 antes de recibir ayuda y tres tras corrección. La unidad inicial es la máquina generada, con posibles duplicados.

[D] Cada máquina de la segunda serie es biyectiva a longitud fija. Desde el estado inicial conocido, el bit emitido y la indicación de complementar determinan el bit de entrada. Así se calcula también el siguiente estado y se reconstruye toda la entrada.

Considérese ahora un programa secuencial H91 biyectivo sobre las palabras binarias de una longitud \(n\ge3\). Si algún prefijo acortase alguna entrada, las instrucciones restantes no podrían restaurar su longitud. Si un prefijo fundiese dos entradas, el sufijo tampoco podría distinguirlas. Cada prefijo es por tanto inyectivo del conjunto de \(2^n\) palabras en sí mismo y, por finitud, sobreyectivo. En consecuencia cada instrucción debe ser biyectiva sobre todo ese conjunto.

`tail`, `init` y `dropzeros` acortan entradas. `shift` y `paritymask` pierden bits. En `orprev` colisionan `10` y `11` seguidas de unos hasta completar la longitud. En `andprev` colisionan `00` y `01` seguidas de ceros. Las seis restantes, `rev`, `flip`, `rot`, `gray`, `prefixxor` y `swap`, permutan coordenadas, suman constantes o combinan bits mediante XOR. Son afines sobre \(\mathbb F_2\). Componer \(Ax+b\) con \(Cx+d\) produce \(CAx+Cb+d\), también afín. Toda candidata biyectiva H91 debe cumplir

\[
F(x)\oplus F(y)\oplus F(x\oplus y)\oplus F(0)=0.
\]

Basta un cuarteto infractor y la biyección para excluir programas de cualquier profundidad. Para buscar infracciones a longitud fija basta tomar \(y\) vector de base. Si todos los cambios de un bit tienen incremento constante, recorrer los bits construye \(F\) como suma de esos incrementos más \(F(0)\). La conclusión solo cubre la gramática secuencial indicada.

[E][S][R] `H101/promote.py` exploró longitudes 3 a 9. Halló 349 testigos, 128 de tres bits. Los otros 51 quedaron sin conclusión. Tras deduplicar por equivalencia global, `library.json` contiene 338 instrucciones, 335 aprendidas sin ayuda inicial. A tres bits, `p1070005` intercambia `010` y `011` y fija los otros seis valores. Para \(x=2,y=4\), las cuatro salidas son \(3,4,6,0\), cuyo XOR vale 1. La separación se establece respecto al lenguaje previo. Es posible que algunas instrucciones se expresen combinando otras de la nueva biblioteca.

### H106 y H107 · Reutilizar una biblioteca ampliada

[S][R] El simulador presenta una operación aprendida y oculta dos adaptadores que la rodean. Se prueban las 36 parejas de seis adaptadores compatibles con flujo, incluida la identidad. El producto de cada par de candidatos proporciona posibles consultas discriminativas. El control escoge la más corta con desempate lexicográfico. Interacciones minimiza la suma de cuadrados de tamaños de bloques. Ambos pueden detenerse cuando todas las alternativas supervivientes son equivalentes, aunque sigan existiendo varios nombres para la misma función.

[E][S][R] En `reuse.py`, 600 tareas con 100 fuentes expansivas nuevas consumieron 1.458 consultas activas frente a 2.526 del control. `validate.py` volvió a cargar las 338 instrucciones y verificó sus testigos. Se probaron tres objetivos por fuente, distintos entre sí y de su fuente. Ambos métodos pasaron las 1.014 equivalencias. El activo superó además 10.140 controles de longitud 20 a 80. Las consultas fueron 3.325 frente a 6.077, un 45,29 % menos. Las tareas se construyeron a partir de las operaciones disponibles. El cálculo de productos, el coste inicial de aprender la biblioteca y la velocidad de ejecución son magnitudes adicionales.

<a id="sec-09"></a>

## H108 a H115 · Aprender intérpretes de programas completos

[H] En lugar de pedir una transformación aislada, se entrega una lista de pares de instrucción opaca y argumento de texto. El sistema observa programas legales y puede ejecutar intervenciones para consultar su salida final. Debe producir `execute(program)` en Python independiente de los ejemplos y del simulador. Se diseñaron de antemano los modelos de memoria, los operadores elementales, las plantillas y la estrategia de búsqueda. Las incógnitas incluyen la aridad, las vistas necesarias, las ecuaciones de actualización, la procedencia de datos y los controladores.

### H108 · Inferir sintaxis por conservación de expresiones

[D] Si cada operación \(o\) consume \(a_o\) expresiones y produce una, un programa completo de \(N\) símbolos, con \(c_o\) apariciones por operación, satisface

\[
\sum_o c_o(1-a_o)=1,\qquad \sum_o c_o a_o=N-1.
\]

La igualdad resulta de sumar los cambios de altura desde una pila vacía hasta una expresión. La versión inicial de `induction.py` enumera aridades de cero a dos. `active_views.py` resuelve el sistema de varios programas sobre los racionales, comprueba rango y exige aridades enteras no negativas. La suma final es necesaria pero por sí sola admite consumos prematuros. En cada dirección se verifica que antes de cada paso haya al menos \(a_o\) elementos y que al terminar quede uno. Se rechaza la ambigüedad entre orientaciones. La conclusión presupone una reducción de pila con una salida por operación.

### H109 · Descubrir coordenadas observables y sintetizar ecuaciones

[H] Una continuación \(v\) define una vista \(W_v(p)=O(pv)\) en orden de reducción, donde \(O\) devuelve la salida final. Desde la continuación vacía se añaden contextos unarios con argumento vacío y se deduplican columnas observadas. Si dos historias aparentemente iguales divergen bajo la misma operación, se busca una vista que las distinga. El primer método busca por anchura concatenaciones de variables, conservando el sufijo pendiente de explicación en cada ejemplo. Hay que explicar todas las operaciones sobre todas las vistas. Se comparten respuestas mediante caché.

En el método activo se intenta cargar un símbolo diferente por posición recuperable. Las continuaciones permiten leerlos. Se usan alfabetos disjuntos para los hijos y una marca para el argumento propio. Cada salida se decodifica como secuencia de orígenes, revelando copias, omisiones y orden. El simulador facilita la observación con una operación cíclica y otras de inserción. Se permiten literales elegidos y hasta doce vistas. Dos vistas iguales en una muestra aún podrían diferir después.

[D] Sea \(T_o\) la actualización verdadera, \(\widehat T_o\) la aprendida y \(W\) la proyección a vistas. El juez de `lab.py` verifica simbólicamente, para cada nodo y variables independientes de sus hijos,

\[
W(T_o(s_1,\ldots,s_a,x))=
\widehat T_o(W(s_1),\ldots,W(s_a),x).
\]

La igualdad de palabras sobre variables se conserva al sustituir cadenas arbitrarias. En una hoja da el caso base. En cada nodo se sustituyen las igualdades de los hijos para obtener la del padre. Como la coordenada vacía da la salida, la inducción cubre todo árbol válido. Es una condición suficiente. Exigir igualdad incluso en estados inalcanzables puede rechazar modelos equivalentes sobre programas legales.

[D] Si un mismo subárbol permite recuperar \(k\) caracteres unitarios distintos mediante continuaciones con literales vacíos y solo se guardan cadenas combinables por concatenación, todo carácter recuperado debió estar almacenado como cadena unitaria. Una cadena más larga no se puede recortar. Se necesitan al menos \(k\) registros distintos bajo ausencia de constantes no vacías, codificadores, cortes y memoria auxiliar. Los testigos `witness` y `basis` documentan esta cota para los casos activos. La cota no mide bits.

[E][S][R] En 200 mundos iniciales, el ajuste obtuvo 191 certificados y 11.914 aciertos en 12.000 ensayos con 1.601,46 consultas medias. La alternativa de selección de vistas igualó el recuento y restringir a un registro solo certificó 40. La versión activa certificó los mismos 200 con 284,335 consultas medias, otros 200 nuevos con 285,57 y otros 150 de aridades máximas 3, 4 o 5 con 378,67. Sumó 33.000 aciertos en 33.000 pruebas. El primer lote sirvió para desarrollar la mejora y los protocolos de calibración difieren.

### H110 · Conexiones resistentes a una ronda vectorial corrupta

[D] Cada canal copia durante un episodio una de dos fuentes fijas conocidas. Una máscara activa cualquier subconjunto de fuentes. La respuesta contiene un bit por canal y una sola ronda puede alterarse arbitrariamente. En el grafo de pares variables, cada canal es una arista. Una máscara vota por una fuente cuando separa sus extremos. Sea \(C_2\) el mínimo número de máscaras que separan dos veces cada arista.

Con \(C_2\) máscaras, la unanimidad es fiable porque al menos uno de los dos votos es limpio. Si hay discrepancias, la única ronda corrupta separó simultáneamente todas las aristas discrepantes. Existe pues una máscara previa que las separa todas. Basta repetir cualquiera de ellas, ya que el fallo se consumió. Así bastan \(C_2+1\) rondas.

Para la cota inferior, en toda trayectoria limpia cada arista debe haber sido separada al menos dos veces. De otro modo la selección opuesta, con un fallo a lo sumo, explicaría el historial. Si el peor caso terminase en \(C_2\), en una trayectoria limpia alguna arista recibiría exactamente su segundo voto en la última ronda, por minimalidad de \(C_2\). Invertir únicamente ese voto deja dos explicaciones. Una atribuye el fallo a la última ronda y otra a la primera separación con la fuente opuesta. Las preguntas previas son idénticas aun con selección adaptativa. Se requiere otra ronda.

Con máscaras libres, los vectores binarios de activación de vértices adyacentes deben diferir en al menos dos posiciones. Borrar una coordenada deja una coloración propia, de modo que \(2^{C_2-1}\ge\chi\), donde \(\chi\) es el número cromático. Inversamente, codificar una coloración mínima en \(\lceil\log_2\chi\rceil\) bits y añadir paridad par da distancia al menos dos. El coste minimax para grafo no trivial es \(\lceil\log_2\chi\rceil+2\). Si todos los canales son fijos bastan cero rondas. La búsqueda exacta de coloración puede ser exponencial.

[E][S][R] `H108/robust/` examinó 63 grafos simples no vacíos de cuatro vértices y un caso con repeticiones y canal fijo. Recuperó 44.368 vectores alterados, 41.184 con repetición. Otras 256 capas coincidieron sobre 42.496 vectores de entrada. En `protected.py` el puerto y período se declaran. Las primeras 39 configuraciones de 50 secuencias revelan por construcción ambos candidatos y jamás aparece un tercero. En las 11 fases siguientes se recuperaron las 550 configuraciones, 378 en tres rondas y 172 en cuatro. Construir vectores costó 7.410 ejecuciones históricas y 7.040 finales. Cada capa recibió certificado y diez pruebas. La garantía cubre esa capa y el modelo de un fallo. La prueba ciega posterior no utiliza esta protección.

### H111 · Memoria indexada y recorrido inverso

[H] Si cada posición de una memoria de longitud arbitraria copia una sola fuente, basta remontar el origen de la posición requerida. `H108/indexed.py` busca instrucciones para cargar marcas y recuperar posiciones mediante continuaciones. Intenta cerrar las dependencias de los primeros registros hasta ocho. Si falta memoria, ajusta para cada operación una ley de origen \(L_o(j)\) que selecciona otra posición, el argumento corriente o vacío. Tras un prefijo finito de casos se proponen progresiones aritméticas por clase de residuos y se prefiere una descripción corta compatible con los sondeos.

El código parte de la celda observable final y recorre el programa en sentido inverso. Si encuentra el argumento o vacío, termina. Si encuentra un índice, continúa con ese índice en el paso anterior. Se presupone acceso al programa completo y una cinta inicialmente vacía. La entrada conservada y el tamaño de los índices cuentan al evaluar memoria física.

[D] Para comparar dos leyes se comprueban primero las excepciones finitas. Más allá de ambas, se toma el mínimo común múltiplo de los períodos. Sobre cada residuo de ese período común, cada ley es una sucesión afín del número de paso o una fuente especial constante. Comparar tipos y dos términos consecutivos determina origen y pendiente. La igualdad se extiende a toda la cola. Remontando una operación cada vez se conserva la procedencia hasta alcanzar el mismo literal o vacío. El juez de `memory_lab.py` conoce la ley del simulador, que ejecuta listas hacia delante. La prueba no contempla mezclar varias fuentes por celda.

[E][S][R] Hubo 120 certificados en 120 mundos normales y 7.200 aciertos. En otros 50 mundos una excepción entre las posiciones 40 y 70 quedó fuera de una ventana de 32. Se acertaron 2.992 de 3.000 programas, con **cero modelos certificados**. El rechazo del juez disparó un segundo intento programado con ventana 96, que recuperó los 50. Es un resultado asistido. Ilustra por qué una tasa alta de aciertos puede coexistir con un error estructural en cada modelo.

### H112 · Condiciones y regeneración asistida

[H] `grow.py` prueba reducción, direccionamiento y condiciones dependientes del tamaño del argumento. Cuando las intervenciones cambian la respuesta, busca un árbol con comparaciones de umbral y residuos de la longitud. Para verificar tales predicados basta comprobar la zona finita de umbrales y una clase de cada residuo del período común posterior. Más allá del último umbral las comparaciones son constantes y las pruebas modulares se repiten. Cada rama exige además igualdad de leyes de acceso.

[E][S][R] En `unified.log`, con juez de aceptación binaria disponible durante la búsqueda, se certificaron 24 mundos de expresiones, 24 normales, 24 con excepción profunda y 24 condicionados por longitud. Cada grupo alcanzó 1.440 aciertos en 1.440 programas. El coste medio respectivo fue 391, 423,46, 7.677,42 y 6.507,83 consultas. En 24 casos definidos por contenido se produjo abstención. El control de presupuesto de aquella versión permitió 25.001 observaciones ante un límite nominal de 25.000.

### H113 · Listas, cortes y excepciones de longitud

[E][R] Los adaptadores de `external.py` prepararon programas para `ElementTree.itertext` y `collections.deque`. Se registraron 1.000 coincidencias XML y 1.000 de cola sin intercambio. Al añadir una operación que intercambia las primeras dos posiciones solo si existen ambas, el modelo se abstuvo. Tras observar el fallo se incorporó por diseño `sequence_memory.py`, que busca concatenaciones y cortes de listas con distintos límites y pasos y puede añadir excepciones por longitud para tamaños pequeños.

La expresión aprendida `mem[1::-1] + mem[2:]` invierte los primeros dos elementos disponibles y conserva el resto. Para longitud cero o uno deja la lista intacta. El corte actúa sobre elementos de la memoria. Cada argumento de texto se conserva como unidad en ese intercambio. En la familia ya conocida hubo 2.000 aciertos en 2.000 programas. En 30 mundos con instrucciones renombradas y combinaciones de ocho acciones se alcanzaron 10.500 de 10.500. Son pruebas empíricas contra la biblioteca de Python, con argumentos no vacíos y adaptadores propios. La incorporación del mecanismo tras el fallo impide atribuir al aprendiz el diseño autónomo del operador de corte.

### H114 · Autómatas aprendidos dentro de instrucciones

[H] `composition.py` calibra la memoria con marcas y observa qué fuente ocupa la primera celda tras intervenir sobre el argumento. Busca dos comportamientos mediante palabras cortas. Para una instrucción con bifurcación observable se ajustan dos leyes de acceso y se transforma la observación de la fuente en una etiqueta de pertenencia. L* induce un autómata que lee los caracteres del argumento. El código emitido puede ejecutar varios de estos clasificadores en instrucciones distintas. Cada uno decide qué ley usar al remontar la posición.

[D] Si el producto de cada controlador con su referencia verifica la misma decisión para todos los argumentos admisibles, y cada ley de origen coincide en su rama, cada instrucción selecciona la misma fuente para toda posición. La inducción de H111 cubre entonces cualquier secuencia de instrucciones, incluidas combinaciones de controladores. La verificación comprueba las dos opciones localmente por instrucción. El aprendizaje presupone dos comportamientos, una diferencia distinguible en la primera celda y operaciones de calibración estables. Una tercera rama o una diferencia solo en celdas ocultas puede escapar a esta estrategia.

[E][S][R] Se recuperaron los 24 casos rechazados de H112. En 80 mundos nuevos con un controlador, las pruebas cortas dieron 58 certificados y 3.939 de 4.000 aciertos. Un docente capaz de devolver contraejemplos de equivalencia permitió llegar a 80 certificados y 4.000 aciertos. Esa intervención conoce la estructura verdadera.

### H115 · Comparación ciega, auditoría y condiciones de identificación

[S][R] `H108/autonomous.py` recibe ejemplos legales, una función de consulta y el alfabeto cuando procede. El orden de intentos está fijado. Primero prueba reducción con vistas, luego acceso por índices con anchura 32, después controladores si pudo inferir el núcleo de acceso y finalmente memoria de lista. Si ninguna propuesta supera los controles internos puede abstenerse. La caché limita el intento a 12.000 programas distintos. La cuarta ruta no fue necesaria en el lote central.

`blind.py` usa 100 semillas de 1205000 a 1205099. El aprendiz no recibe el identificador de familia, el número de controladores, las tablas privadas ni el juez. Se fijan ambas propuestas antes de la verificación posterior y se comprueba que las consultas no incluyan los programas finales. `frozen.sha256` registra tres fuentes, `autonomous.py`, `blind.py` y `composition.py`. Sus huellas no constituyen una congelación de todas las dependencias ni un registro externo de prioridad.

En los 80 escenarios de memoria lineal se permutan las instrucciones y se presentan 32 ejemplos de 8 a 16 pasos con datos unitarios. Los 50 programas finales de cada escenario tienen de 40 a 65 pasos y argumentos de 6 a 40 caracteres. Se permiten marcas de calibración fuera de `abcd`, con rama por defecto. El dominio certificado de datos en los mundos con controladores se restringe a argumentos no vacíos del alfabeto declarado. Las máquinas se eligen de modo que los dos primeros símbolos revelen ramas distintas. Esto favorece la detección. Los 60 mundos con condiciones contienen en total 120 controladores. Los 20 escenarios de árboles aportan 60 pruebas cada uno.

Ambas políticas son activas. La ampliada agrega pruebas iniciales de argumentos más largos y hasta 128 argumentos de longitud 4 a 24 en la búsqueda de contraejemplos. Los registros `blind.json`, `blind.log` y `summary.json` permiten distinguir modelos aprobados por el juez y aciertos del código generado.

| Familia de 20 mundos | Certificados cortos | Certificados ampliados | Aciertos cortos | Aciertos ampliados | Programas por política |
|---|---|---|---|---|---|
| Índices | 20 | 20 | 1.000 | 1.000 | 1.000 |
| Un controlador | 13 | 19 | 972 | 999 | 1.000 |
| Dos controladores | 9 | 20 | 947 | 1.000 | 1.000 |
| Tres controladores | 6 | 20 | 944 | 1.000 | 1.000 |
| Expresiones anidadas | 20 | 20 | 1.200 | 1.200 | 1.200 |
| Total | 68 | 99 | 5.063 | 5.199 | 5.200 |

[E][S][R] La ampliación elevó los certificados de 68 a 99 y las consultas de 127.842 a 160.563, un incremento de 25,6 %. Cada consulta ejecuta un programa completo, a veces largo. Las 5.200 ejecuciones están agrupadas por escenario y no equivalen a 5.200 aprendizajes independientes. Los 99 archivos de `blind_generated/` son instancias dentro de familias diseñadas. En `demo.log`, el caso 1205078 descartó la gramática, detectó un fallo del modelo por índices tras 499 consultas y generó controladores para C, M y N con 2.674 consultas acumuladas. Pasó el certificado y las 50 ejecuciones.

`audit.py` comprueba las tres huellas congeladas, los resúmenes de código guardados, los archivos certificados y los veredictos de ambos lotes. Vuelve a ejecutar el código en las pruebas e inspecciona la estructura de las fuentes generadas. `audit.log` registra 99 fuentes ciegas, 104 de la serie recursiva y 96 de la serie asistida. Son series diferentes. El certificado algebraico concierne al modelo abstracto cotejado con el simulador. La traducción a Python y el ejecutable cuentan con comprobaciones finitas. No se ha probado formalmente el compilador ni todos los detalles de ejecución, como límites de recursos.

### H115 · Dos pruebas de expresividad superior a H101

[D][R] Un emisor H101 que conserva el orden original de lectura y escribe fragmentos irrevocables sin salida final satisface \(F(p)\preceq F(ps)\) para todo prefijo, donde \(\preceq\) significa ser prefijo de la salida. Lo emitido al terminar de leer \(p\) sigue al comienzo de la respuesta al continuar con \(s\). En 89 de los 99 modelos certificados, `separation.json` contiene dos programas legales \(p,ps\) que violan esta propiedad. Cada pareja excluye cualquier número finito de estados bajo el mismo contrato.

En los otros diez casos, árboles en notación prefija, un programa completo carece de extensión legal. `delayed_proof.py` busca un registro que acumula una letra por repetición y permutaciones que lo trasladan a la posición requerida. En un hijo temprano se carga \(a^n\) mediante \(n\) instrucciones con argumento unitario. Un hijo posterior aporta una única \(b\) o \(c\). Los demás literales se dejan vacíos. La ecuación de la raíz impone respuestas \(ba^n\) y \(ca^n\).

Antes de leer el dato tardío no hay prefijo de salida común salvo el vacío. Por ello el emisor todavía no puede haber escrito nada. Existen infinitos valores de \(n\) y solo un número finito de estados, de modo que dos longitudes diferentes dejan el mismo estado. Completar ambas entradas con la misma continuación que elige \(b\) produciría salidas iguales, contradicción. El esquema inductivo permite toda longitud. `delayed_proof.json` conserva los diez esquemas y ejemplos. El código comprueba además \(n\) igual a 0, 1, 2, 13 y 513.

Estas pruebas exigen mantener la codificación, la dirección de lectura y el contrato del emisor. Un preprocesador que resolviera el problema, una memoria adicional o una salida revisable cambiarían la comparación. La separación cubre los 99 modelos aprobados y establece una diferencia funcional respecto a H101. Queda sin demostrar que el propio sistema pueda inventar una clase arbitraria de cómputo fuera de las representaciones ofrecidas.

### H115 · Fallo observado, excepciones adversariales y reparación

[E][S][R] En la semilla 1205091, G con argumento `acaa` devolvía `acaa` en lugar de la cadena vacía. Un contraejemplo externo permitió generar `corrected_1205091.py`. El resultado ciego permanece en 99 de 100. Una réplica adicional de 40 mundos de la distribución favorable con uno a tres controladores dio 40 certificados. En otros 40, una única palabra de 9 a 18 caracteres cambiaba la conducta. Los 40 candidatos fallaron en esa palabra.

Al entregar desde fuera un desencadenante por caso e incorporar únicamente el ejemplo, la predicción local se corrigió pero ninguno de los 40 modelos pasó equivalencia. Después de observar el fallo se añadieron inserciones, borrados, sustituciones y repeticiones alrededor del ejemplo. Pasaron los 40, con 3.695,325 consultas medias de reaprendizaje frente a 2.183,075 sin perturbaciones. El coste de descubrir la palabra secreta queda fuera. La prueba distingue corregir un punto, aprender la regla que lo explica y descubrir espontáneamente el punto adversarial. Solo las dos primeras capacidades recibieron evidencia favorable en alguna variante.

### Evidencia reproducible y límites conjuntos

[R] Las rutas siguientes son relativas a `rama_interpretes/`. Los informes locales contienen las órdenes completas con semillas. Para preservar los resultados originales conviene reproducir en una copia, con aserciones habilitadas. La ejecución registrada utilizó Python 3.12 en CPU Linux. H91 empleó además NumPy 2.3.5. No consta ejecución de estos lotes en Mac.

| Carpeta | Fuentes y registros principales |
|---|---|
| `H75/` | `experiment.py`, `test_invariants.py`, `transfer_composition.py`, `challenge.py`, `summary.csv`, `comparisons.json` y lotes finales |
| `H91/` | `sequence.py`, `structure.py`, `representation_select.py`, `join.py`, `active.py`, `automata.py`, `summary.json` y `summary.txt` |
| `H101/` | `learner.py`, `h91_domain.py`, `experiment.py`, `closure.py`, `bijective.py`, `promote.py`, `reuse.py`, `validate.py` y `library.json` |
| `H108/` | `METODO.md`, `reproduce.py`, `demo.py`, `audit.py`, `robust/README.md`, registros de aprendizaje, separación y reparación |

El ejemplo `python3 promote.py 010 p1070005` desde `H101/` debe producir `011`. Desde `H108/`, `python3 demo.py` reconstruye un caso y `python3 audit.py` revisa resultados guardados. `python3 reproduce.py` regenera archivos. Los emisores producen Python que se ejecuta en el laboratorio. El ensayo se limita a fuentes controladas y no constituye un entorno aislado para ejecutar código de procedencia arbitraria.

[E][R] Los intervalos son descriptivos, con remuestreo pareado por mundo y sin corrección por múltiples comparaciones. Las mediciones de tiempo pueden compartir carga de CPU y excluyen fases distintas según el ensayo. En particular, el número de preguntas no captura preparación de estados, coste del docente, verificación, compilación, longitud de los programas, memoria pico ni energía. Las muestras sintéticas, los adaptadores de biblioteca y los contraejemplos suministrados tienen alcances diferentes.

[H] La línea que queda abierta es una máquina capaz de detectar que su lenguaje resulta insuficiente, proponer por sí misma una nueva forma de ejecución, justificar qué añade y transferirla a tareas ajenas al generador original. Hasta H115 se documentan transferencia positiva y negativa, separaciones matemáticas respecto a lenguajes anteriores e inducción de intérpretes ejecutables en familias diseñadas. Todo ello se realizó sin entrenamiento de pesos neuronales ni transformers en el motor. Los espacios de hipótesis, las heurísticas fijas, los docentes y los verificadores contienen conocimiento aportado por diseño. Los ensayos no establecen inteligencia general, prioridad científica ni autonomía ilimitada.

<a id="sec-10"></a>

## Ramas paralelas de COGNITION ZERO y alcance de los experimentos

La numeración se reutilizó. Para localizar un resultado hacen falta **la carpeta y el número H**. Las rutas de este capítulo se entienden bajo `ramas_paralelas/`. Los informes extensos de H118 y H130 se conservan también en `fuentes/`. Los códigos [R] indican resultados del archivo histórico, [E] mediciones, [S] simulación, [D] deducción bajo los supuestos indicados y [H] hipótesis investigada. Las cifras se transcriben de los originales y no constituyen una réplica nueva.

| Carpeta | Serie local | Objeto de investigación |
|---|---|---|
| h82 | H75–H82 | Cómo compartir planes tras intervenir en mundos discretos |
| h90 | H83–H90 | Sensores, interacción entre componentes y coste de medir |
| h100 | H91–H100 | Certificación de reglas y tiempo de ejecución |
| h110 | H101–H110 | Particiones reutilizables para mediciones aditivas |
| h120 | H111–H120 | Transferencia del orden de búsqueda de predictores |
| h118_lab | H118 de laboratorio | Elección de preguntas científicas, representaciones y amortización |
| h130 | H121–H130 | Efectos, instrumentos colectivos y campos discretos |

Los H75, H91, H101, H108–H115 y H116 que se solapan con la serie central corresponden aquí a otros ensayos. En particular, H108 de h110 trata la memoria de particiones y H116 de h120 un archivo por fuente. H118 de h120 es una hipótesis sobre qué comprobar y H118 de laboratorio es otra entrega que ya utiliza herramientas de H120. Los nombres de los teoremas de Interacciones identifican resultados matemáticos cuya demostración figura en el apartado correspondiente. Que un ensayo los use, o recupere su expresión, no convierte la prueba en una deducción de la máquina.

### h82 · Del coste de agrupar estados a la reutilización de planes

**H75 [H][E][S][R].** ¿Se puede mejorar la caché completa en clases de H74? El modo 8 generado por build75.py conserva las políticas precalculadas del modo 1 y agrupa con una tabla hash abierta reutilizable y comparación exacta. Contrastó longitudes con el modo 0 y ejecutó los planes. Las 40 semillas 350000–350039 y cuatro configuraciones produjeron 160 secuencias y 8.000 tareas con objetivos repetibles. Se hicieron nueve réplicas tras calentamiento. El total incluye construcción y 50 consultas, excluye generación, lectura y destrucción final.

| Mundo | Copias | Ahorro total de 8 frente a 1 | Ahorro en tareas 40–50 |
|---|---:|---:|---:|
| Mapa | 64 | 63,16 % | −8,99 % |
| Mapa | 256 | 62,69 % | −16,13 % |
| Rejilla | 64 | 60,85 % | −38,42 % |
| Rejilla | 256 | 61,23 % | −14,02 % |

La ventaja procede de construir el índice. La búsqueda directa en estados originales, modo 2, ganó en tiempo total en los cuatro casos. En las consultas finales ambos índices ejecutaban el mismo algoritmo en tiempos muy pequeños, sensibles al orden y la localidad de memoria. Los aciertos de summary75.txt pertenecen al modo 6 heredado.

**H76, H78 y H81 [H][D][S][R].** Se observan los estados vectoriales, el alfabeto de tamaño n, las d coordenadas y las m acciones. Se puede reiniciar en cualquier estado. Se ocultan las permutaciones de símbolos y la asignación de acciones. Si cada acción cambia solo una coordenada y depende únicamente de su valor, probar el origen y variar un componente cada vez cubre cada tabla local con m[1+d(n−1)] llamadas en total. Una transición que cambia revela la coordenada. El diseño es fijo. Con tres coordenadas de siete valores se usaron 171 de 3.087 aristas y con cuatro de cinco, 204 de 7.500. El auditor recorrió todas y comprobó optimalidad mediante búsqueda global en anchura fuera del reloj. El cronómetro incluyó sondeos, inferencia, memoria y ejecución.

**H79 y H80 [D][E][S][R].** La familia suministrada tiene por coordenada dos direcciones de ciclo y un reinicio irreversible. El reinicio fija el origen y una dirección ordena símbolos. Se comparten políticas solo tras comparar las tablas recodificadas. La correspondencia que conserva cada transición conserva por inducción toda secuencia y su longitud. Bajo independencia, proyectar un plan da una cota inferior igual a la suma de mínimos locales y concatenarlos la alcanza. Los dos niveles de composición están diseñados de antemano.

Las semillas 410000–410039 por configuración dieron 4.000 tareas óptimas. Las primeras 39 por mundo modifican una coordenada del objetivo. En las once finales cambian todas y los objetivos globales son nuevos, aunque pueden repetirse subproblemas. Se congela la memoria y se permite cálculo temporal. Se barajaron modos en 15 réplicas tras calentamiento. La tabla da medias de medianas por mundo, en µs para el tramo final.

| Configuración | Recalcular | Compartir tras 5 | Tras 15 | Tras 39 | Aislada tras 39 | Completa |
|---|---:|---:|---:|---:|---:|---:|
| 3 × 7 | 113,60 | 69,47 | 37,60 | 27,64 | 42,13 | 27,43 |
| 4 × 5 | 121,40 | 61,83 | 34,95 | 32,71 | 43,55 | 32,68 |

Compartir tras 39 frente a guardar por coordenada ahorró 20,20 % y 16,31 % en total, 34,40 % y 24,89 % al final. Frente a precalcular todo, los ahorros finales de −0,77 % y −0,08 % tuvieron intervalos que incluyeron cero. El bootstrap emparejado de 3.000 remuestreos al 95 % carece de ajuste por comparaciones múltiples.

**H77 [D][E][S][R].** Para desplazamientos constantes, macros.py sintetiza los programas mínimos P desde cero sin reinicio. Si R lleva a b, para ir de u a v basta elegir el más corto entre P[(v−u) mod n] y R seguido de P[(v−b) mod n]. Todo prefijo anterior al último reinicio es prescindible. La regla de composición estaba dada. En 120 secuencias de tres coordenadas, semillas 610000–610039, 6.000 tareas y once réplicas, se ejecutó y contrastó cada plan con búsqueda inversa local. Con 97 valores, evaluar bajo demanda, compilar todas las parejas y precalcular por destino costaron respectivamente 1.287, 2.293 y 5.069 µs en total y 90,34, 87,30 y 88,91 µs al final. No hubo auditoría global aquí. Almacenar palabras explícitas puede costar espacio cuadrático.

**H82 [E][S][R].** stress.py reservó la última coordenada para los objetivos finales en 80 mundos, semillas 510000–510039, aunque sí la sondeó al principio. Tras guardar en JSON, borrar y recargar en el mismo proceso, se reprodujeron 3.120 tareas anteriores y 880 nuevas con longitud óptima. En 871 de las nuevas se reutilizó la política de la coordenada reservada y nueve exigieron cálculo local. En 80 de 80 alteraciones puntuales en (1,…,1), una transición convertida en identidad pasó inadvertida en los sondeos y rompió la predicción elegida. La auditoría completa detectó las 80. Esto acota tanto la identificación como la persistencia demostrada.

### h90 · Qué se descubre y cuánto cuesta comprobarlo

**H83–H86, H88–H90 [H][D][E][S][R].** El sensor recibe 20 bits y entrega 16 resultados de ventanas solapadas de cinco. La geometría está dada y se presupone la misma función determinista en todas. Elegir tres posiciones y un umbral de uno, dos o tres produce 30 reglas. Un par de entradas que difiere en un solo bit y cambia la salida demuestra que el bit importa. En la tabla completa, la ausencia de tal par permite eliminarlo. El menor número de unos sobre el soporte entre las entradas positivas propone un umbral. Se exige soporte de tres y coincidencia en los 32 casos. Se rechazaron 960 mutaciones de una salida. Los tres núcleos ejecutables fueron escritos a mano.

Se premió cubrir patrones aún desconocidos entre 128 candidatos, incluido uno construido para cubrir un hueco. En sensor y strong se eliminaron reglas por desacuerdo. Identificar un único candidato tomó de media 1,27 y 1,32 palabras. Certificar la tabla exigió 6,13 y 6,08, frente a 9,30 y 9,29 al azar. discover estudió la inferencia tras 39 entradas individuales. matched igualó el acceso a lotes en 90 semillas nuevas 1210000–1210089, tres por cada una de las 30 reglas. Con una entrada por problema, la cobertura activa necesitó 3,18 frente a 8,73 palabras al azar. Son costes de consulta que excluyen planificar. La comprobación independiente recorrió las 1.048.576 palabras posibles por escenario y tamaño.

Tras 39 tareas se congeló la solución. Los tiempos siguientes son µs por las once tareas nuevas juntas. Se comparó tabla global de 2 MiB, tabla compacta de 4 KiB por fragmentos de 12 bits, programa compilado y lecturas agrupadas AVX2 de ocho índices con resto escalar.

| Entradas por tarea | Global | Compacta | Programa | AVX2 | Ahorro frente al mejor rival |
|---|---:|---:|---:|---:|---:|
| 1 | 0,02792 | 0,02792 | 0,04201 | 0,02711 | −54,98 % |
| 16 | 0,08927 | 0,12321 | 0,04947 | 0,13471 | 44,58 % |
| 256 | 1,69460 | 1,69330 | 0,18226 | 2,02002 | 89,24 % |
| 4.096 | 32,49503 | 26,66826 | 2,90341 | 32,14877 | 89,11 % |

Se usaron 15 réplicas barajadas tras calentamiento, mediana por escenario y media posterior. Los 2.500 remuestreos emparejados son descriptivos y no agrupan por regla. El compilador puede vectorizar. Quedan fuera generación, preparación, aprendizaje y verificación. Una entrada aislada invierte la conclusión.

**Piloto de planificación [D][E][S][R].** Se amplió h82 a acciones que escriben i y leen i y a lo sumo otra coordenada j. Se busca un cambio con hasta dos entradas no nulas. Fijada la entrada propia, se compara poner las demás a un mismo valor frente a cero y se divide el conjunto para localizar j. Los componentes desconectados permiten concatenar óptimos por la misma cota de proyección. Se reutilizan las preimágenes de H70. Con reinicios y observación completa, 30 semillas 710000–710029 compartidas por cuatro configuraciones dieron 120 mundos, 6.000 tareas y 1.320 finales inéditas. Fueron 37.742 consultas distintas frente a 81.066 por posición, 540.330 transiciones revisadas y longitudes contrastadas con búsqueda global. Con un fallo se duplicó hasta hallar discrepancia, se desempató con una tercera lectura y se agotó el presupuesto. Se corrigieron los 120 ensayos en 56.732 lecturas. Persistieron 80 excepciones puntuales invisibles al muestreo.

| µs en 40–50 | Adquirir | Recalcular | Bajo demanda | Completa | Global | Base H82 adaptada |
|---|---:|---:|---:|---:|---:|---:|
| 3 × 7 | 12,606 | 67,453 | 24,871 | 12,679 | 11,135 | 26,170 |
| 4 × 5 | 12,553 | 60,258 | 22,642 | 12,543 | 10,987 | 27,681 |
| Parejas | 14,129 | 141,589 | 56,618 | 14,134 | 12,663 | — |
| Cadena | 14,538 | 2.106,499 | 2.113,257 | 14,374 | 13,513 | — |

La política de adquisición termina con precálculo completo. Ganó la global en los cuatro tramos finales. En cadenas el supuesto de componentes pequeños pierde utilidad.

**H87 [E][S][R].** core42.py simuló consultas OR de coste uniforme sobre bloques de 64 posiciones sin ajustar frecuencias. Se probaron 1.797 dígitos con umbral 8 y dos fotos de 4.270 bloques cada una con umbral 128 en la media RGB. Las lecturas certificadas fueron 186.691, 759.031 y 299.154 frente a 230.016, 546.560 y 546.560 con doble lectura por posición. Los ahorros fueron 18,84 %, −38,87 % y 45,27 %. Al ensayar todos los fallos previstos en los primeros 32 bloques de cada fuente y uno por bloque adicional, se repararon 24.230 casos. Los datos son reales y el instrumento es simulado.

### h100 · Dos palabras de calibración y una llamada por consulta

**H91, H93 y H94 [H][S][R].** Con un sexto control proporcionado se distinguieron 100 efectos y 100 invariancias. Fijado a cero, los dos mecanismos resultaban indistinguibles. Otras 100 excepciones aisladas en palabras no consultadas escaparon al certificado local. La posibilidad de intervenir en la variable y la estacionariedad son supuestos esenciales.

**H92, H97 y H99 [E][S][R].** frontiers.py enumera árboles AND y OR de hasta tres operaciones y guarda el menor por tabla. Hay 5, 20, 80 y 260 funciones de coste mínimo cero a tres. Renombrar por orden creciente las posiciones esenciales consolidó 365 funciones en 63 representantes y 302 variantes, comprobadas en sus 32 entradas. El selector eligió programa en las 365 funciones y tabla en 365 aleatorias, con 36.500 respuestas comprobadas. La selección mide representabilidad dentro de la gramática disponible.

**H95 y H98 [E][S][R].** Se reconstruyeron bajo el modelo de un fallo los 1.797 dígitos y 8.540 bloques fotográficos de H87. Una referencia comprobó funciones sintéticas sobre los primeros 20 bits de cada bloque. En otra prueba, una intervención en (−3,−2) separó cinco leyes de aceleración suministradas, con cien predicciones externas por ley sin ruido. Son pruebas de procesamiento y discriminación entre modelos conocidos.

**H96 [D][S][R].** Dos palabras son necesarias para certificar cualquier función local de cinco bits porque cada una ofrece como máximo 16 patrones y cambiar un patrón omitido dejaría idéntica la evidencia. Un ciclo binario de De Bruijn de orden cinco dividido con solapamiento da las palabras 828960 y 64348. Cubren exactamente una vez los 32 patrones, frente a una media aleatoria de 9,004 palabras en 1.000 simulaciones. Identificar una de solo 30 fórmulas puede requerir menos. Con un fallo transitorio total se duplica cada lectura mientras quede presupuesto y se desempata una discrepancia con una tercera. Se ensayaron 120 inversiones en las cuatro posiciones limpias de las 30 reglas, 960 mutaciones locales y una comprobación externa de cuatro métodos sobre 30 × 1.048.576 entradas. Ante una regla ajena el selector Python conserva una tabla y el microensayo C++ se detiene por aserción.

**H100 [E][S][R].** episodes.cpp usó semilla 1750000, 120 escenarios, cuatro por regla y 101 secuencias por escenario. Fueron 12.120 secuencias y 606.000 consultas por método. Las 50 entradas diferentes de cada secuencia excluyen la calibración. La respuesta anterior descodifica la entrada siguiente por XOR y obliga a encadenar llamadas escalares por puntero de función. Cada intervalo se expresa en ns completos, con coste de reloj, mediante medias de medianas por escenario.

| Disponibilidad e intervalo | Programa | Global 2 MiB | Compacta 4 KiB | Compacta 256 B | Ahorro ante mejor tabla |
|---|---:|---:|---:|---:|---:|
| Construcción, 40–50 | 42,96 | 150,02 | 54,49 | 57,83 | 21,17 % |
| Construcción, 1–50 | 204,16 | 41.886,93 | 6.324,56 | 591,29 | 65,47 % |
| Banco precalculado, 40–50 | 54,28 | 1.649,88 | 100,19 | 94,28 | 42,43 % |
| Banco precalculado, 1–50 | 232,46 | 7.491,48 | 543,09 | 409,41 | 43,22 % |

El total incluye cuatro lecturas limpias simuladas, reconstrucción y certificación, selección de una rutina ya compilada o construcción de tabla y 50 respuestas. Excluye compilar las 30 rutinas, derivar sondeos, reservar memoria reutilizable, preparar tareas, verificar externamente, la síntesis de las 365 funciones y, en el banco previo, construir las tablas. La CPU virtual fue AMD EPYC 9V74 con GCC 14.2.

- actual.cpp encadenó 11.264 llamadas con 17 repeticiones. Con entradas distintas dio 2,067 ns por llamada frente a 8,620, 2,737 y 3,551, ahorro del 24,49 %. Repitiendo once entradas dio 2,123 frente a 2,115, intervalo descriptivo de −2,94 % a 2,21 %. Con banco previo y 50 consultas repetidas, 124,24 frente a 125,87 ns, intervalo de −1,11 % a 3,98 %.
- isolated.cpp recalentó las respuestas antes de cada secuencia. Dio 47,37 frente a 89,61 ns al final y 180,88 frente a 332,09 en todo el episodio. serial.cpp con operación en línea ahorró 11,46 % en cadena continua repetida. bench.cpp reinició cada once y permitió solapamiento, con victoria de la global. pilot.cpp desactivó vectorización.
- Se usaron 2.500 remuestreos emparejados, sin agrupar por las 30 reglas ni corregir multiplicidad. La residencia en caché, la posibilidad de solapar y el patrón de repetición alteran el resultado. La exploración simbólica y el cronómetro pertenecen a prototipos distintos.

### h110 · Recuperar matrices ocultas mediante particiones

**H101–H103, H105 y H108 [H][D][S][R].** Una pregunta activa un subconjunto de 64 columnas y devuelve 16 conteos aditivos exactos de una matriz binaria desconocida. Cada tarea cambia de matriz. En la familia estable cada fila selecciona uno de 16 grupos ocultos de cuatro columnas. Se guardan máscaras y se divide cada grupo por cada fila que lo separa. Por inducción quedan juntas precisamente las columnas con idéntico historial completo, la partición más gruesa compatible. La matriz reconstruida predice cualquier conteo por aditividad. Se congelan las divisiones tras 39 problemas y se evalúan once inéditos. Se comprueba que las 50 matrices sean distintas y se exige igualdad completa.

**H106–H107 [D][R].** Para d grupos se pregunta el total y los subconjuntos que codifican los índices en ⌈log₂ d⌉ bits. Si cada resultado de una fila es cero o el total, todas sus conexiones tienen la misma etiqueta. Si además su cantidad llena el grupo, la explicación queda certificada. El total cero identifica la fila vacía. Con 16 grupos exhibidos en una matriz hacen falta 16 etiquetas distintas no nulas para impedir intercambios o cambios invisibles, de modo que cinco consultas son mínimas en ese caso. Una omisión en cuatro elementos se localiza con dos índices internos. Para un exceso se confirma el grupo mayoritario, se resta su contribución y se localiza el sobrante. Los casos restantes se subdividen compartiendo consultas entre filas y deduciendo los complementos por resta. Las cuentas intermedias exigen seguir dividiendo.

**Réplica [E][S][R].** trials.csv registra 144 secuencias iniciales y replication.csv otras 144, con 24 semillas por familia y 7.200 tareas. Se barajaron cuatro métodos en cinco réplicas tras calentamiento. Se incluye construcción, simulador, aprendizaje y certificación, se excluyen generación y auditoría externa. Las columnas de consultas cubren las once matrices finales. Los tiempos comparan agente con lectura directa en µs.

| Familia | Agente | Desde cero | Por grupos | Directa | Tiempo final | Tiempo total |
|---|---:|---:|---:|---:|---:|---:|
| Estable | 55 | 646 | 176 | 704 | 259 / 1.291 | 2.432 / 6.005 |
| Una excepción | 87,42 | 647 | 198 | 704 | 386 / 1.282 | 2.620 / 5.988 |
| Dos grupos | 187 | 681,88 | 176 | 704 | 514 / 1.350 | 2.711 / 6.145 |
| Mezclas | 187 | 687,04 | 176 | 704 | 607 / 1.569 | 2.771 / 6.169 |
| Cambio de grupos | 694,79 | 647,50 | 639,79 | 704 | 2.381 / 1.284 | 4.586 / 5.929 |
| Aleatoria | 704 | 704 | 704 | 704 | 1.582 / 1.565 | 10.554 / 7.285 |

La reparación redujo las consultas del caso con excepción desde 230,12. En el caso estable, la vía por grupos tardó 3.284 µs en todo el episodio. Con los grupos verdaderos conocidos desde el principio se podrían construir directamente las cinco mediciones. Para historiales de 0, 1, 2, 5, 15 y 39 matrices las consultas medias por matriz estable fueron 58,5, 34,936, 16,061, 5, 5 y 5. Con excepción fueron 58,436, 36,064, 18,295 y 7,936 en los tres últimos cortes. Con cambio de agrupación pasaron de 58,14 a 63,867 y sin estructura siempre fueron 64. La memoria puede encarecer el trabajo.

**H104 [E][S][R].** En 36 ensayos de un operador de 256 × 256 sobre 50 vectores, calibrar entre densa entera, dispersa CSR y FFT redondeada para simetría circular eligió 36 veces la más rápida al final. Al añadir BLAS en otros 36 casos ganó BLAS en 24 y CSR en 12. La calibración mediana costó 4.579 µs frente a 81 µs del tramo final. Comparar con multiplicación entera en estas entradas no garantiza precisión universal tras redondeo.

**H109 y H110 [E][S][R].** Con 39 matrices de origen y once de destino de 16 bloques binarizados de 64 píxeles, dígitos a foto y foto a foto usaron 704 de 704 consultas. Foto a dígitos usó 639, idéntico al arranque sin experiencia porque solo sobrevivió un grupo. El OR de XLII contó aparte 54.208, 4.224 y 18.163 lecturas de otra naturaleza. validate.py comprobó 1.024 cambios individuales y 13.984 inyecciones en grafos de ocho entradas y dos filas complementarias con doble lectura y desempate para un fallo. Los tiempos principales excluyen esta protección. theorem.py ensayó por separado pares aprendidos y plan robusto en 440 problemas finales.

### h120 · Transferir un orden de búsqueda sin cambiar al ganador

**Hipótesis [H][R].** H111 compara deriva de rendimiento por lote. H112 reemplaza la regla activa y conserva alternativas recuperables. H113 pone a prueba el prefijo como estimador de valor futuro. H114 interviene en memoria, orden y fallos. H115 combina primitivas suministradas. H116 archiva reglas y rangos por fuente. H117 transfiere un procedimiento a otra fuente con interfaz común. H118 usa discrepancia y coste para priorizar verificaciones con una meta humana. H119 cambia el procedimiento tras verificar resultados. H120 reúne ensayos separados de búsqueda, selección y monitorización. Ninguno acredita modificación arbitraria de código, persistencia ilimitada o causalidad física entre disciplinas.

**Certificado [D][E][R].** Se recortan matrices a múltiplos de 16 y se toman 4.529 teselas disjuntas de 16 × 16. Cada posición usa vecinos ya disponibles y ceros en los bordes. Se comparan nueve predictores, entre ellos MED y Paeth, y 36 medias enteras por parejas. El coste Exp-Golomb de orden cero del error e es 1 + 2⌊log₂(1 + zigzag(e))⌋. Descontado el uno constante, el resto es no negativo. Se abandona un candidato al igualar o superar con su suma parcial al mejor completo anterior, que tiene prioridad en empates. Cambiar el orden de posiciones conserva así el ganador exacto. Se contrastó cada tesela exhaustivamente.

Se cobran cuatro predictores completos. Sus contribuciones por posición, limitadas a siete, forman un contexto de 12 bits. En los orígenes se ordenan los contextos según la contribución media que ocasionan a cada otro candidato. En ausencia de contexto se usa la media de las cuatro contribuciones. Visitar antes los costes previsiblemente altos facilita el descarte. Se excluyó en cada destino todo su bloque de origen, agrupando DEM con Bathy, las tres fotografías juntas y MRI con Digits. Holdout se añadió después del piloto. Las fuentes y particiones se reutilizaron.

| Destino | Preparación | Teselas | Ahorro de evaluaciones frente a suma |
|---|---|---:|---:|
| DEM | Elevaciones de Jacksboro | 525 | 5,18 % |
| Bathy | Relieve y batimetría enteros | 35 | 1,98 % |
| MRI | Matriz 256 × 256 de dos bytes por posición | 256 | 4,20 % |
| Digits | 1.796 dígitos, cuatro por tesela | 449 | 5,16 % |
| Photo0 | Canal verde de china | 1.040 | 4,25 % |
| Photo1 | Canal verde de flower | 1.040 | 7,22 % |
| Holdout | Canal verde de grace_hopper | 1.184 | 3,80 % |

**Coste [E][S][R].** Mejoraron los 32 pares dirigidos entre bloques en la simulación. execute.cpp hizo las paradas reales con memoria agrupada. Los tiempos suman medianas de quince repeticiones por fuente sin construir la memoria ni preparar tablas.

| Orden | Evaluaciones | ms |
|---|---:|---:|
| Espacial | 36.118.895 | 177,36 |
| Suma | 30.824.317 | 155,59 |
| Aprendido por candidato | 29.339.551 | 296,71 |
| Compartido para los 41 restantes | 30.705.095 | 153,97 |
| Tablas permutadas entre candidatos | 32.009.753 | 310,90 |

El ahorro del 4,82 % en evaluaciones vino acompañado de mayor tiempo. order.csv incluye además MED, máximo y permutación de contextos. evolve.py eligió en ocho teselas una memoria anterior admisible, una combinación o suma, congelando la decisión sin cobrar la biblioteca completa. charged.py aprendió solo de las ocho iniciales por fuente y cobró 45 × 256 evaluaciones por cada una. replay.py verificó los ganadores y recuentos en C++. Las seis fuentes posteriores mejoraron entre 0,43 % y 5,02 % tras el prefijo. Al cobrarlo perdieron DEM, MRI y Bathy. Quedaron 30.234.144 evaluaciones, ahorro del 1,91 %, aún sin cobrar toda la gestión de memoria en tiempo.

**Controles [E][S][R].** En transfer.csv solo dos de veinte traslados directos de reglas de predicción superaron a MED y en ambos ganó una fórmula fija elegida retrospectivamente. Se incluyeron cabecera, reglas y relleno para reconstruir las matrices preparadas. En 23 combinaciones de online.csv la biblioteca no cambió los bytes. En 130 lotes de drift.csv hubo 43 sustituciones tras validación disjunta. Se obtuvieron 673.844 frente a 679.953 bytes con MED, con pérdidas en Bathy y dos fotos. El efecto no se puede atribuir exclusivamente a transferir.

frozen.csv, select.csv y sensitivity.csv estudian longitudes de sufijo por contexto. En 256 particiones solapadas por destino, el resumen registra −0,1182 % en DEM, −6,0133 % en MRI, cero en Bathy, 0,5339 % y 0,1965 % en las dos fotos, 0,6643 % en Holdout y 0,1794 % en dígitos. El selector local ya disponía de todas las constantes y no cambió. En bloques temporales de 32, sustituyendo vecinos por retardos y congelando sin MRI, el EEG de 800 × 4 pasó de 129.582 a 128.407 evaluaciones y la serie histórica de 1.024 valores de 42.526 a 42.714. Ambos empeoraron en tiempo. Estos ensayos carecen de interpretación médica o financiera.

monitor.py simuló rondas con fallos sobre las seis comparaciones entre los cuatro primeros predictores. Los planes H110 y H120 recuperaron las 4.529 decisiones en 17.912 y 29.904 rondas respectivamente, con presupuestos distintos de uno y dos fallos. Es una verificación independiente del ahorro de búsqueda. La nueva ejecución H130 usa su propio recuento de referencia.

### h118_lab · Preguntas generadas y coste de cambiar una regla

**Objetivos [H][E][S][R].** En H118_Objetivos_y_Rentabilidad.md el laboratorio elige qué medir con dos instrumentos humanos, profundidad minimax de un árbol adaptativo y plan fijo que distingue mundos pese a f rondas alteradas. C(r) ya calcula la cobertura mínima que observa r veces cada canal. El agente enumera expresiones de hasta seis nodos con constantes, canales, máscaras, anchura, fallos, suma, resta, producto, mínimo, máximo y C. Fusiona predicciones equivalentes sobre 36 configuraciones y conserva 2.471 vectores positivos. Elige la medición que maximiza el descarte esperado dando igual importancia inicial a los supervivientes.

Tres medidas por instrumento aislaron C(f+1)+f y C(2f+1), conocidas previamente por el investigador. En 200 órdenes aleatorios la mediana fue 19 y el rango 8–44. El azar podía elegir preguntas que ya no discriminaban. Se excluyó construir las predicciones. Sin C las mejores fórmulas fallaron en al menos 11 y 18 de 36 casos. La adaptativa coincidió en 230 casos reservados con tres o cuatro fallos. Diez consultas adicionales hasta cuatro canales mostraron que ni el coste fijo determina el adaptativo ni a la inversa, aun fijando canales, fallos, anchura máxima y C(1).

Con cuatro canales y un fallo, añadir la misma máscara binaria 7 y eliminar opciones dominadas cambió en sentidos opuestos la ventaja de poder adaptar. El programa seleccionó máscara y casos dentro de una plantilla de cambio de signo prefijada.

| Máscaras | Fijo / adaptativo inicial | Tras añadir 7 | Diferencia |
|---|---:|---:|---:|
| 3, 9, 10, 12 | 6 / 5 | 5 / 5 | 1 → 0 |
| 5, 6, 11, 12 | 5 / 5 | 5 / 4 | 0 → 1 |

**Representación [D][E][R].** Para un canal aislado y tres conectados por parejas, contar una vez cada canal daba una cota de dos sin plan que la alcanzara. Se activó una extensión disponible que permite hasta nueve apariciones. Contar dos veces el aislado y una los otros da cinco apariciones y como máximo dos por pregunta. Los testigos de tres y cinco preguntas para demandas uno y dos certifican C(r) = ⌈5r/2⌉ por composición. La primera representación resolvió 6.027 de 7.020 familias hasta cinco canales y la ampliación las 993 restantes. Se verificaron 10.767 planes. Dos triángulos independientes en seis canales necesitan cuatro preguntas para demanda uno frente a tres del redondeo único. La suma de redondeos se contrastó en diez demandas. La independencia viene dada. Sin testigo se vuelve a programación dinámica.

**Corrección y aprendizaje [D][E][R].** Entre 32 condiciones booleanas y 768 combinaciones de retirada y reposición, cinco superaron el filtro y dos empataron en coste mínimo. Se exigió actuar en toda incompatibilidad, eliminar algún error seguro y perder por canal a lo sumo tantas observaciones como errores garantizados. Bastan dos posiciones para el filtro, una para el desacuerdo y otra para la pérdida máxima. La regla elegida retira dos lecturas discrepantes en un canal común y repite la primera. La prueba general precede a la síntesis y la reposición aplazada fue una mejora manual.

En meta se generaron 13.824 programas de representación y actualización. El elegido con dos fotos distingue cuatro contextos. Si el ganador difiere de la elección, decrementa cada contador sin bajar de cero. Suma la mitad de los bits de exceso respecto al ganador, resta el mínimo y limita cada contador a 64. Sobre 208.896 valores de elevación, resonancia y batimetría consumió 1.204.482 bits de residuos, 4,65 % menos que MED. El acumulador global usó 1.203.358, ventaja de 1.124 bits. En resonancia la regla ganó por 2.450 bits. Búsqueda y control costaron 1,259 s y la ejecución 2,385 ms frente a 1,109 ms del acumulador. Se excluyen cabeceras, envío y descodificación.

**Aplicación [E][S][R].** En 140 episodios de cuatro canales, cada canal reúne ocho teselas disjuntas y compara zlib nivel 9 sobre enteros o primeras diferencias modulares de 16 bits. Se recalculó la compresión real en cada lectura por parejas. La obligación de repetirla y los fallos son simulados. Se sortearon de cero a tres fallos posibles en las once primeras rondas, algunos sin efecto observable. Hubo 404 unos en 560 bits. Las cinco políticas recuperaron las 140 respuestas completas. Se informan medianas de cinco ejecuciones barajadas.

| Política | Rondas | Ejecución en s | Con preparación en s |
|---|---:|---:|---:|
| Lista fija mínima | 1.960 | 1,722 | 1,722 |
| Lista y parada por mayoría | 1.621 | 1,454 | 1,454 |
| Cancelación inmediata | 1.270 | 1,143 | 1,388 |
| Cancelación aplazada | 1.214 | 1,084 | 1,308 |
| Mantener mundos compatibles | 1.164 | 1,012 | 1,012 |

La agenda de 16 medidas y síntesis costó una mediana de 0,227 s. Las medianas de sumas pueden diferir de las sumas de medianas. Aplazar ahorró 24,04 % frente al fijo y 10,08 % frente a la mayoría, pero costó 29,23 % más que mantener los 16 mundos y separar los aún compatibles. Este último arranca con 2 elevado al número de canales. No se cobraron preparación común, verdad de auditoría ni investigación matemática.

**Amortización [E][S][R].** Los experimentos distinguen calcular costes escalares de imprimir planes.

- series resolvió cinco de seis familias. Con 50.000 demandas distintas, la fórmula incluida su síntesis y verificación costó 4,23 ms frente a 16,17 del control incremental. En lotes cortos repetidos se invirtió el orden.
- negocio.py reincorporó las seis familias. En 60.000 costes con demandas 1–10.000 barajadas, fórmula, tabla fría y caliente tardaron 4,598, 6,724 y 2,324 ms. El ahorro ante tabla fría fue 31,61 %. Elegir por prefijo falló en 12 de 13 repeticiones y costó 6,728 ms. Con 600.000 peticiones repetitivas se obtuvieron 46,25, 14,46 y 13,58 ms.
- decidir.py cubrió 7.791.678 consultas en 24 lotes. Aprender el umbral dio mediana de 446,41 frente a 499,89 ms del umbral fijo. Ganó solo tres de siete comparaciones emparejadas y eligió igual cantidad de tablas en seis de siete.
- persistente.py repitió los lotes. Decisión local, selección de memoria compartida, construcción directa y tabla ya instalada costaron 450,33, 252,93, 234,42 y 191,32 ms. Las siete veces eligió compartir y pagó 7,90 % más que construir directamente y 32,21 % más que reutilizar. El piloto ya había pagado la construcción.
- ciclo.py exigió retrospectivamente ganar en todas las repeticiones emparejadas, al menos cinco, al mejor control por mediana. Rechazó las cuatro sustituciones y conservó mundos compatibles, umbral fijo y tabla común cuando existe. admision.json es una decisión operativa exploratoria.
- En real, guardar los nueve planos base contiguos y ensayar dos órdenes con tramos de 32, 64, 128 o 256 permitió verificar en 4.529 teselas el mismo ganador. Ocho por fuente sirvieron de prefijo y 4.473 para ejecución congelada. Con verificación rápida el selector pasó de 146,74 ms del orden por suma a 7,63 ms, ahorro de 94,80 %. El fijo optimizado de 256 tardó 6,77 ms, un sobrecoste adaptativo del 12,72 %. El orden aprendido se eligió en 31 de 77 decisiones, siempre con tramos de 256 que apenas permiten podar. Con verificación escalar exhaustiva el selector costaba 15,46 ms y el fijo 6,90. La ventaja procedía principalmente de la implementación.

### h130 · Preguntas sobre efectos y comprobación con instrumentos colectivos

**Criterio [D].** Si V contiene los mundos compatibles con todas las observaciones salvo hasta f rondas, V vacío obliga a revisar el modelo. Si V es no vacío se puede garantizar una decisión D precisamente cuando D toma un único valor sobre V. Predecir bien, decidir con certeza y reconstruir todo el estado son tres objetivos diferentes.

**H121–H125 [H][S][R].** Se reservaron 60 mecanismos anónimos de seis controles y seis sensores, veinte de válvulas, veinte de rotores y veinte de balanzas. Se separó el generador del algoritmo, con huellas y trazas pero sin registro temporal externo.

1. H121 busca conjuntos suficientes mínimos. Cada par de entradas con salidas distintas obliga a incluir algún control en que difieran. Se intersectan estas restricciones y se eliminan superconjuntos redundantes. Una auditoría enumeró las 64 máscaras en el corte de 16 lecturas.
2. H122 busca intervenciones que opongan dos explicaciones. Tras cuatro posiciones aleatorias prioriza lexicográficamente desacuerdos, huecos en explicaciones cortas, controversias sobre efectos, efectos comprobables y distancia a intervenciones anteriores.
3. H123 compara dos configuraciones que cambian en un control y crea la variable que indica si cambió el sensor. Estudia de qué contexto depende, hasta una segunda diferencia. Esa operación y profundidad estaban dadas.
4. H124 descarta explicaciones refutadas y contrasta extensiones. En 623 de las 720 intervenciones posteriores al arranque hubo 2.752 desacuerdos, 183 sobre efectos. Se probaron 1.962 combinaciones distintas de mundo, lectura, contraste y extensión. Varias preguntas compartían una medida.
5. H125 repite decisiones solo con el historial anterior. Quitar preguntas sobre efectos cambió 83 de 720 intervenciones en 37 de 60 mundos. Alterar un bit de la primera respuesta cambió las preguntas de la quinta en los 60 y la posición elegida en once.

En el mundo 7302, la intervención 15 contrastó si el efecto de la compuerta 1 sobre la presión 4 dependía solo de la 0 o de la 3. Las configuraciones 21 y 17 refutaron la primera explicación. Las 63 y 59 refutaron la segunda en la intervención 16. Sin preguntas derivadas se habrían elegido 4 y 46 sobre esos historiales. Los nombres se restituyeron después.

| Política tras 16 posiciones de 64 | Bits correctos de 17.280 ocultos | Funciones exactas de 360 | Soportes exactos de 360 |
|---|---:|---:|---:|
| Con efectos | 16.456 | 268 | 277 |
| Solo directas | 16.477 | 270 | 276 |
| Separación geométrica | 16.515 | 266 | 269 |
| Aleatoria | 16.288 | 255 | 268 |
| Recorrido de otro mundo | 16.200 | 251 | 269 |

Los bits reservados dependen del recorrido. La función completa se contrasta en las 64 posiciones. Con efectos se ganó, empató y perdió en 15, 39 y seis mundos frente al azar, y dos, 54 y cuatro frente a directas. Con 32 posiciones se recuperaron 292 funciones frente a 295 directas. La adaptación al historial queda documentada y el beneficio de añadir efectos queda abierto.

Se recuperaron 120 de 120 funciones en rotores, 91 en válvulas y 57 en balanzas. De 303 funciones con algún control prescindible se recuperó el soporte exacto en 277. De 324 explicaciones mínimas únicas en la muestra, 60 cambiaron al completar el dominio. Con datos aleatorios hubo 8.582 bits acertados y cero funciones completas. Una excepción oculta por mundo conservó las transcripciones y redujo las funciones exactas de 268 a 226.

**H126 [D][S][R].** Tras un prefijo limpio de 16 observaciones se permite contar unos por sensor en subconjuntos. El número de discrepancias entre predicción P y realidad Y es el tamaño de P más el de Y menos dos veces el de su intersección. Si es positivo se subdivide, compartiendo resultados entre canales y complementos mediante las rutinas de H120.

| Método | Consultas en 60 mundos, incluidas las 960 iniciales |
|---|---:|
| Individual | 3.840 |
| Subdividir desde cero tras el prefijo | 3.674 |
| Particionar según predicciones | 2.908 |
| Certificar y reparar tras prefijo aleatorio | 2.633 |
| Certificar y reparar con efectos | 2.454 |
| Certificar y reparar con directas | 2.453 |

Las 360 funciones quedaron exactas. Con efectos se ahorró 36,09 % frente a revelar cada posición y 6,80 % frente al prefijo aleatorio con el mismo instrumento. Internamente se tocaron 15.787 posiciones contando el prefijo. Se verificaron 780 ejecuciones, incluidas alteraciones, y 180 controles. Con hasta f errores totales se exigieron f+1 votos idénticos por conteo. Otro instrumento, OR de discrepancias en intervalos de hasta 16 mediante core42, requirió 4.207 bits adicionales a los 5.760 iniciales frente a 23.040 al revelar todo. El origen debe conocer la predicción. Se excluyen solicitudes, transmisión de la predicción y procesamiento interno.

**H126b [E][S][R].** La recuperación guiada de la condición de estrella completa partió de 273 familias de dimensiones uno a tres, 52 estadísticas, cuatro comparadores y siete umbrales. Las 1.456 expresiones dieron 196 vectores distintos. Tres referencias y seis preguntas equilibradas dejaron seis sintaxis. En dimensiones cuatro y cinco se añadieron dos referencias y dos desafíos, con costes 7 frente a 9 y 9 frente a 11. En total 13 consultas dejaron dos fórmulas equivalentes a contener un estado y todos sus vecinos de un bit. En cien semillas, dividir equilibradamente gastó 6,12 consultas adicionales de media frente a 16,64 al azar global y 6,14 al azar entre desacuerdos. La conjetura coincidió en 131.889 combinaciones cubiertas por 1.621 evaluaciones y simetrías. Al admitir cero fallos aparecieron 12.228 contraejemplos. La gramática se eligió conociendo el teorema previo.

### h130 · Órdenes, registros reales y campos

**H127–H128 [D][E][S][R].** Cuatro predictores de H120 comparados por coste e índice definen seis bits. En 56 teselas iniciales se observaron ocho configuraciones. El agente pregunta por el patrón ausente que descartaría más estados y un verificador humano implementado por enumeración de permutaciones aporta testigos o prueba imposibilidad. De 24 preguntas se refutaron 16 prohibiciones y se certificaron las dos orientaciones cíclicas de cada uno de cuatro triángulos. Quedaron 24 órdenes y se vieron 22 en prueba. Aceptar solo lo observado habría rechazado 111 de 4.473 teselas restantes. Sin ejemplos se necesitaron 32 preguntas. Un verificador que admite los 64 vectores produjo cero prohibiciones. Añadir un estado incompatible dejó 25. La inducción evaluó 430 permutaciones, frente a 24 al enumerar directamente conociendo el mecanismo.

Se elige uno de siete cortes de cuatro índices por ronda y se leen las comparaciones separadas. Un candidato se descarta al superar f rondas discrepantes. El minimax busca la menor profundidad en que algún corte resuelve todas sus ramas. Para cero, uno y dos fallos, pasar de 64 estados a 24 órdenes cambió los óptimos de 2, 4 y 7 a 2, 4 y 6. Se verificaron 24, 888 y 27.590 historias terminales. Con dos fallos el árbol compartido tiene 2.864 nodos y se descartó resolverlo en cinco rondas de forma independiente.

| Fallos permitidos / inyectados | Referencia | Parada informada | Minimax informado | Aprendido |
|---|---:|---:|---:|---:|
| 0 / 0 | 9.058 | 6.847 | 7.330 | 7.352 |
| 1 / 0 | 13.587 | 13.587 | 11.859 | 11.881 |
| 1 / 1 | 18.116 | 14.212 | 14.036 | 13.998 |
| 2 / 0 | 22.645 | 22.645 | 16.388 | 16.466 |
| 2 / 1 | 27.174 | 21.087 | 18.520 | 18.603 |
| 2 / 2 | 29.733 | 20.248 | 19.646 | 19.656 |

Los 4.529 episodios de cada fila usan costes precalculados y fallos simulados entre las primeras f+1 rondas. Se cobra al agente la referencia en las 56 teselas iniciales. Con dos errores ahorró 33,89 % frente a la referencia y 2,92 % frente a parada informada, diez rondas más que conocer los órdenes desde el inicio. Sin fallos ni protección costó 7,38 % más que la parada informada. Preparar con dos fallos costó unos 116 frente a 1,2 ms y ejecutar los seis escenarios 117 frente a 89 ms en una medición exploratoria.

De los 40 vectores excluidos, añadir por separado cualquiera de 16 que violan una prohibición eleva el óptimo a siete. Los otros 24 lo mantienen en seis individualmente pero juntos exigen siete. Entre sus 276 parejas hay 24 incompatibles, por ejemplo 8 y 18. Por simetría bastaron 15 búsquedas para 317 consultas lógicas. Con 23 parejas y tres rasgos suministrados se obtuvo una regla exacta en las 253 restantes. El coste sube si difieren en tres bits y no comparten ningún triángulo infractor. Es una clasificación finita con casos relacionados por simetría.

**H129 [E][R].** Sobre 442 registros y diez columnas anónimas sin la variable clínica objetivo se enumeraron 476.064 combinaciones de dos o tres columnas con sumas con signo, productos, cocientes, escalas enteras de uno a diez y logaritmo opcional. Se probaron cero a cuatro decimales y un umbral del 65 %. La tabla y gramática se eligieron conociendo la existencia de variables derivadas.

| Relación tras recuperar nombres | Búsqueda en 96 | Reto en 80 | Final en 266 |
|---|---:|---:|---:|
| s4 como s1 / s3 al entero | 86 | 68 | 217 |
| Mismo cociente con cero, uno o dos decimales | Aún ausente | 75 en línea | 260 |
| s5 como ln(5 × (s1 − s2 − s3)) a cuatro decimales | 96 | 79 | 263 |

Los retos 8 y 38 motivaron ampliar la precisión. La regla mixta ofrece varias posibles respuestas y retrospectivamente cubriría 79 de 80. Las primeras discrepancias llegaron en los retos 5 y 66 frente a esperanzas aleatorias de 6,23 y 40,5. El segundo caso refutó una identidad aparentemente perfecta. No hay conclusión clínica ni validación externa.

**H130 [H][D][S][R].** Un vecindario de Markov restringe distribuciones condicionadas. Una evolución discreta exige además especificar una regla de transición. El simulador entregó nueve bits anónimos de una ventana de 3 × 3. En una ley decide la mayoría del centro y los cuatro vecinos laterales. En la otra, si los cinco están activos, una diagonal superior izquierda activa apaga la salida. Tras 64 de 512 intervenciones ambas parecían usar la máscara 186. Las 448 restantes por mundo revelaron ocho excepciones en el segundo. El patrón 187 obligó a añadir la diagonal. Los patrones 186 y 187 coinciden en la cruz y producen respuestas opuestas. Ningún programa limitado a esa cruz puede ser exacto en el segundo mundo.

Para calcular el campo siguiente en una malla periódica de 25 × 25 con mayoría conocida y lecturas individuales sin ruido, sobre una entrada uniforme hacen falta **375 lecturas** si se exige corrección en cualquier entrada. Cada cruz debe tener tres puntos leídos o podrían cambiarse tres no leídos sin alterar el historial. Cada lectura cubre cinco cruces, luego se necesitan al menos 3 × 625 / 5. El buscador modular eligió las celdas donde (columna + 2 × fila) módulo 5 pertenece a {0, 1, 2}. En cada cruz los desplazamientos 0, ±1 y ±2 cubren los cinco residuos. Tres lecturas coincidentes fijan la mayoría. En caso de desacuerdo se completa lo necesario compartiendo lecturas. El argumento se extiende a lados múltiplos de cinco. La familia de calendarios fue dada y la prueba se redactó después. En una entrada uniforme el ahorro de uso es 40 % y quedan 2²⁵⁰ entradas compatibles. Si se prometiese uniformidad bastaría una lectura.

En 96 campos de 24 × 24 por ley, con 24 semillas reutilizadas por distribución y sin cobrar las 512 intervenciones de calibración, la búsqueda posterior obtuvo los siguientes resultados para mayoría.

| Entrada | Lecturas sobre 13.824 | Ahorro | Errores |
|---|---:|---:|---:|
| Activación del 10 % | 11.046 | 20,10 % | 0 |
| Activación del 50 % | 13.646 | 1,29 % | 0 |
| Activación del 90 % | 11.117 | 19,58 % | 0 |
| Bloques de 4 × 4 | 11.194 | 19,03 % | 0 |
| Total sobre 55.296 | 47.003 | 15,00 % | 0 |

El calendario midió todo en la variante diagonal. La primera política compartida había usado 53.633 lecturas en mayoría y 54.512 con diagonal, ahorrando 3,01 % y 784 lecturas respectivamente. Mantener por error la primera ley habría alterado 11.118 de 55.296 salidas. En una ventana aislada uniforme la programación dinámica da medias de 4,125 y 4,34375 lecturas. La malla comparte observaciones y esas medias no se suman directamente.

Con inversión aleatoria de salida de probabilidad dada 1/20, se reprodujeron las probabilidades exactas en 512 × 20 combinaciones por ley y la opción más probable falló en 512 realizaciones por ley. Con fallos transitorios del instrumento sobre un campo estático, results/field.csv registra para la primera política compartida 56.525 y 161.091 lecturas protegidas en mayoría y 57.404 y 163.728 con diagonal, para uno y dos fallos respectivamente, sin errores finales.

### Reproducción y frontera común

Los README de cada carpeta especifican dependencias y qué registros sobrescriben. Conviene reproducir en copias con aserciones habilitadas. h82 indica la secuencia de build75.py a macros.py. h90, h100, h110 y h120 incluyen reproduce.sh. En h118_lab se usa reproducir.sh, con la opción --todo para regenerar también los tiempos. La ruta corta verifica certificados y reabre la memoria en otro proceso para 42 pares de costes. En h130 se usa reproduce.sh y se conservan preplan.md, freeze.sha256 y las transcripciones por intervención. Los tiempos dependen del equipo. Las fuentes de datos de ejemplo se leen de las bibliotecas locales.

**Balance [H][R].** Las ramas muestran qué observaciones bastan bajo una interfaz dada, cómo una excepción obliga a refinar una representación y cuándo conservar un procedimiento deja de compensar. Los experimentos se ejecutan sin entrenar pesos neuronales ni usar Transformers. Sí emplean conteos, tablas, estadísticas y gramáticas diseñadas. La enumeración puede crecer exponencialmente. Siguen abiertos el aprendizaje de preferencias, la comparación de acciones a largo plazo, las variables ocultas, la vigilancia de cambios de ley y la transferencia sin rediseñar instrumentos. Estos resultados no establecen invención libre del lenguaje, IAG, prioridad científica, patentabilidad ni rentabilidad en producción.

<a id="sec-11"></a>

## Interacciones como fundamento de las decisiones

### Una especificación común

[D] Fijar los mundos permitidos \(S\), las preguntas \(q\in\mathcal Q\), las respuestas \(a_q(s)\), una decisión D y un coste c. El historial \(h=((q_i,y_i))_{i=1}^t\) mantiene

\[
 V_f(h)=\{s\in S:\sum_i\mathbf1[a_{q_i}(s)\ne y_i]\le f\}.
\]

La unidad de corrupción es una ronda completa. Se puede responder D con certeza si y solo si \(V_f(h)\ne\varnothing\) y \(|D(V_f(h))|=1\). Si quedan dos decisiones posibles, cualquier respuesta única falla en al menos un mundo compatible. Si solo queda una, todos los mundos admisibles la comparten. Vacío implica premisas incompatibles o violación de presupuesto. Identificar la función no requiere identificar todos los detalles internos del dispositivo.

En un juego finito sin ruido, el coste minimax satisface \(T(V)=0\) para una decisión ya fijada y, en otro caso,

\[
 T(V)=\min_{q\text{ informativa}}\big[c(q)+\max_{y:V_{q,y}\ne\varnothing}T(V_{q,y})\big].
\]

Si no existe pregunta separadora se declara imposible. Con ruido hay que guardar también las mentiras restantes por mundo. La minimización del coste medio sustituye el máximo por una esperanza bien especificada. El número de hojas solo da una cota. Las particiones alcanzables y el solapamiento de mediciones importan. En los experimentos grandes se usan heurísticas porque resolver el óptimo puede costar más que medirlo todo.

### Ventanas, umbrales, planes y fallos persistentes

Para cada ventana de w bits, el resultado es uno si la suma alcanza k. Un testigo positivo contiene k unos y uno negativo contiene \(w-k+1\) ceros. Para varias ventanas los testigos se comparten. [D] Con el vector verdadero conocido a posteriori, recorrer ventanas por extremo derecho y completar los testigos con los valores adecuados más a la derecha da un certificado mínimo de cardinalidad para costes unitarios. Si una solución usa una posición más temprana prescindible en el prefijo y deja libre otra posterior admisible, intercambiarlas mantiene el prefijo ya cubierto y no perjudica las ventanas futuras que usaban el testigo retirado. Iterar el intercambio. Los testigos de signos opuestos usan conjuntos disjuntos de posiciones. Este algoritmo retrospectivo no conoce el coste de hallar los testigos en línea.

[D/R] En XXX, \(G\) es el máximo exceso sobre ese certificado de la política que mide por la derecha y \(R\) el mejor peor exceso determinista. Siempre \(R\le G\). Para \(1<k<w\), \(n\ge w\), escribir \(n-w=q(w+1)+r\), \(0\le r\le w\) y \(d=\max(w-k,k-1)\). Para anchos de 3 a 10 se documentó

\[
 G=d(1+q)+\min(d,\max(0,r-2)).
\]

El estado dinámico lleva las máscaras de valores, medidas y testigos. La igualdad exacta de vectores completos \(A_{t+w+1}=A_t+d\) en los casos comprobados se propaga porque la transición de máximos más incrementos conmuta con sumar una constante. Se comprueba también el tramo inicial, el soporte y el mismo incremento de la fórmula. El cierre finito cubre toda n de esos anchos. Los extremos de umbral tienen tratamiento previo en XXVIII. La extensión universal de la fórmula y la igualdad con el minimax no se infieren del patrón. Las fuentes y revisiones se conservan en `fuentes/Interacciones_XX*.md` y `fuentes/Interacciones_XXX*.md`.

[R/E/S] En la reconstrucción XXX, 820.864 registros y 23.654 positivos. Se comunicaron 59.975 consultas sin redundancia, 62.305 en el mejor plan global de 27 escogido con retrospectiva y 53.830 con retrospectiva por bloque. La mejora fue 92,69 % frente al barrido y 3,74 % frente al fijo global. La comprobación cruzada usó 90.038 frente a 119.950 con doble lectura y arbitraje. Recuperación completa en 76.956 escenarios simulados con una de tres vías defectuosa. [X] Dos vías ciegas pueden concordar en lo falso. Tampoco equivale a disponer de un sensor físico que calcule una OR barata. Una interfaz dispersa nativa puede ganar.

### Adquisición lineal y control estadístico

[D/R] En LII una señal fija de dimensión n se mide en direcciones ortonormales con error por coeficiente acotado por \(\varepsilon\). Si hay menos de n medidas deterministas, dos señales separadas por un vector del núcleo de las filas observadas pueden dar la misma trayectoria. Para una auditoría aleatoria de r direcciones isotrópicas en el complemento de dimensión \(d=n-m\), con residual fijo no nulo w, la fracción de energía observada es \(B=\|U^Tw\|^2/\|w\|^2\sim\mathrm{Beta}(r/2,(d-r)/2)\) cuando \(0<r<d\). Se obtiene normalizando una gaussiana esférica y separando las dos sumas de cuadrados. Para el cuantil inferior b de riesgo \(\alpha\) y controles z, al incorporarlos a la reconstrucción,

\[
 \operatorname{RMSE}\le\sqrt{\frac{(m+r)\varepsilon^2+(1-b)(\|z\|+\sqrt r\varepsilon)^2/b}{n}} .
\]

Se usa \(B\ge b\) con probabilidad al menos \(1-\alpha\), desigualdad triangular y ortogonalidad. Repartir el riesgo entre auditorías con \(\sum_t\alpha_t\le\alpha\) da control simultáneo por unión si se cumplen las hipótesis condicionales. No protege cualquier pico puntual, un sorteo seleccionado a posteriori ni cambios durante la medición. Esta garantía difiere de una identidad algebraica. Ver `fuentes/Interacciones_LII_Teoria.md` y los desarrollos XLIX y L.

[R/X] El ZIP original de LV no apareció en el archivo histórico. El informe recuperado refiere 97,44 frente a 151,91 mediciones en 640 mapas por seis escenarios, sin errores observados en el lote. No se dispone de las trazas individuales originales de LV. No citarlo como réplica. El anexo de auditoría I–LXVII tiene un índice y una selección documentada de materiales. LXVIII y LXIX son paquetes experimentales separados. Los trabajos de recuperación de contexto y modelos de lenguaje requieren generar respuestas y comparar aciertos, además de medir los tokens que sobreviven.

### Lecturas con mentiras y familias restringidas

La versión H110 aborda un fallo de vector. H120 establece el caso de dos fallos. El teorema general posterior resuelve el presupuesto f arbitrario bajo su modelo, por lo que la frase histórica «abierto para f ≥ 3» ha quedado superada para ese modelo. La nota de la estrella trata una familia de mundos restringida. No se sustituye una hipótesis de independencia por correlación empírica.

[D] Para una ruta fija de L respuestas potencialmente acopladas, repetir cada nueva pregunta \(b+1\) veces con presupuesto residual b y cancelar conflictos da una cota superior \((f+1)L+f\). Las respuestas del mismo programa suelen estar acopladas, así que la cota inferior de canales libres no prueba la optimalidad de este coste para intérpretes. En la auditoría se altera el final y una reposición para alcanzar la cota de esta política. Las rondas de lectura de un generador almacenado y las observaciones del entorno se presupuestan por separado.

Las dos demostraciones que siguen se incorporan íntegramente a partir de las notas del proyecto. Son documentos internos fechados. La terminología, el estado y las referencias históricas se mantienen. En el anexo digital también se incluyen las versiones H110 y H120, con pruebas específicas y grafos de control.

### Interacciones · Rondas defectuosas y límite del redondeo exacto

**COGNITION ZERO · H118**  
23 de diciembre de 2026 · Nota matemática con pruebas reproducibles

Presentamos dos resultados distintos. El primero determina el coste adaptativo óptimo con cualquier presupuesto de fallos. El segundo identifica una frontera de cinco a seis canales para calcular ese coste a partir de una sola fracción. El primero tiene prueba analítica. La parte positiva del segundo usa una enumeración exhaustiva con testigos verificados por otro programa. La prioridad científica de ambos resultados queda abierta.

#### I. Modelo y resultado adaptativo

Sea un conjunto finito y no vacío de canales, cada uno con un valor verdadero fijo en un alfabeto conocido de al menos dos símbolos. Cualquier combinación de símbolos es admisible. Una ronda consulta un subconjunto permitido, cuesta una unidad y devuelve los valores de todos los canales de ese subconjunto. Las preguntas pueden repetirse. Toda coordenada pertenece a alguna pregunta permitida. Como máximo f rondas, elegidas incluso adaptativamente, pueden devolver un vector arbitrario. Se requiere exactitud para cualquier entrada y cualquier patrón de fallos. El número de rondas se minimiza en el peor caso.

Sea Cᵣ el tamaño mínimo de un multiconjunto de preguntas permitidas que cubra al menos r veces cada canal. El coste óptimo determinista adaptativo es

$$ Q_f = C_{f+1} + f. $$

En el modelo de sensores con dos extremos posibles por canal se toma como subconjunto informado el de las aristas que cruzan el corte. Se normaliza el sentido de los bits según el orden de los extremos. Los bits fuera del corte son constantes que podemos ignorar. El adversario también puede dejarlos intactos al construir la cota inferior.

#### Cota superior por cancelación

Se consulta una cobertura mínima de multiplicidad f+1. Se guardan registros individuales formados por la pregunta y la respuesta, incluso cuando varias preguntas son iguales. Comenzamos con presupuesto residual b=f.

Mientras haya dos registros A y B que den respuestas diferentes a un mismo canal compartido, retirar ambos registros, volver a formular A, guardar su respuesta nueva y reducir b en una unidad. La elección de A y B puede ser cualquiera entre los pares en conflicto.

El invariante después de cada sustitución tiene dos partes.

1. Cada canal tiene al menos b+1 observaciones conservadas. Al retirar A y B y reponer A, la lista de subconjuntos pierde exactamente una copia de B. La cobertura de cada canal decrece a lo sumo en uno, aunque A y B tengan la misma máscara.
2. Como máximo b respuestas entre las conservadas y todas las que todavía se van a recibir pueden ser incorrectas. Cada par eliminado contenía al menos un error. Los pares retirados son disjuntos como registros históricos. Hasta una respuesta de reposición puede ser incorrecta y posteriormente eliminarse en otro par.

Cuando b llega a cero no hay desacuerdos posibles. En cuanto cesan los desacuerdos cada canal tiene observaciones unánimes y al menos una verdadera, pues b+1 excede a b. Se recupera el vector exacto. Se han pagado como máximo f consultas adicionales.

#### Cota inferior por dos mundos indistinguibles

Para f=0, basta cubrir todas las coordenadas y es necesario hacerlo. Para f positivo, seguir una ejecución sin fallos de una estrategia que siempre acierta. Cada canal ha debido recibir al menos f+1 observaciones antes de terminar. En caso contrario bastaría cambiar exclusivamente ese canal y simular sus respuestas originales con hasta f fallos.

Sea t el primer instante de esa trayectoria en que todos los canales tienen f+1 observaciones o más. Se cumple t ≥ C_{f+1}. Hay un canal i que alcanza su observación f+1 exactamente en t. Considérese un segundo mundo que cambia solo i por otro símbolo. Se conserva el historial sin fallos del primer mundo hasta t−1. Desde t y durante f rondas, contando t, se responde según el segundo mundo. Si la estrategia intentara parar antes, se considera el prefijo obtenido.

Todo prefijo de ese historial es compatible con los dos mundos. El original exige a lo sumo f alteraciones a partir de t. El segundo exige a lo sumo f alteraciones anteriores a t. El historial común obliga al mismo algoritmo a escoger las mismas preguntas. No puede decidir con exactitud hasta haber superado la ronda t+f−1. Por tanto Q_f ≥ t+f ≥ C_{f+1}+f.

#### Límites

La fórmula no mide el coste computacional de encontrar la cobertura mínima. Si se usa cualquier cobertura válida de longitud L, la misma cancelación garantiza L+f rondas a lo sumo. Las preguntas deben ser repetibles y el vector verdadero debe permanecer fijo. No se suponen fallos independientes. Una avería persistente puede vulnerar el presupuesto f. Con elecciones acopladas entre canales, el argumento de cambiar solo i puede fallar. No se ha establecido prioridad bibliográfica.

#### Verificación de la estrategia adaptativa

Desde la carpeta del proyecto se ejecuta con Python 3 y las aserciones activas.

```sh
(cd auditoria && python validate_cover.py)
```

El programa calcula coberturas mínimas por programación dinámica. Por separado busca árboles minimax con estados de compatibilidad para respuestas binarias. Esa búsqueda ignora las preguntas contenidas en otras de mayor soporte porque una proyección puede simular cualquier pregunta menor, incluso bajo fallos adversarios. No usa la fórmula para decidir la profundidad. Se revisan todas las 115 familias de subconjuntos no vacíos que cubren entre uno y tres canales, con f desde cero hasta cuatro. Además se enumeran las posibles respuestas de la estrategia de cancelación para el vector verdadero cero. Invertir los bits de cualquier canal durante todo el episodio preserva los desacuerdos y los pasos del algoritmo, de modo que basta comprobar este representante binario. Cuando dos familias generan exactamente la misma cobertura inicial ordenada, comparten la ejecución exhaustiva. Las sumas de hojas están ponderadas por familia. No son realizaciones aleatorias independientes.

En total, las 575 profundidades minimax coincidieron. Las sumas por familia de las hojas normalizadas fueron 12.170.879, de ellas 10.693.635 con algún fallo en una reposición. El verificador de la máquina sintetizada ensayó además 200.782 ejecuciones de los modos de reposición inmediata y aplazada, con patrones equivalentes. Las comprobaciones finitas son controles de implementación.

##### Óptimo con lista fija

Una lista prefijada necesita y admite exactamente C₂f₊₁ rondas. Si algún canal aparece a lo sumo 2f veces, se eligen dos mundos que difieren solo en él. Se reparten sus respuestas discrepantes entre los dos mundos, dejando como máximo f discrepancias por mundo. La misma transcripción admite dos explicaciones. Con 2f+1 votos por canal la mayoría siempre es correcta.

##### Variante de reposición aplazada

Al eliminar un par, en vez de pedir A de inmediato, se guarda una solicitud pendiente de A. La cobertura de los registros reales y los pendientes juntos sigue siendo como mínimo b+1. Solo se buscan conflictos entre registros reales. Si no quedan conflictos y cada canal tiene b+1 votos reales, se termina. En otro caso se ejecuta una solicitud pendiente que cubra algún déficit. Existe por el invariante. Cada petición diferida se carga a una cancelación previa, de modo que como máximo se ejecutan f. Es lícito descartar peticiones que sobren al terminar. Este cambio de calendario lo propuso el investigador.

#### II. Hasta cinco canales basta una fracción y con seis puede fallar

Sea A la familia de subconjuntos permitidos. Su coste fraccionario para una cobertura se define por

$$
\rho^*(A)=\min\left\{\sum_{a\in A} x_a\ \middle|\ x_a\ge 0,\ \sum_{a\ni i}x_a\ge1\text{ para todo canal }i\right\}.
$$

**Resultado con verificación exhaustiva.** Para toda A que cubre entre uno y cinco canales y todo entero r ≥ 0,

$$
C_r = \left\lceil r\rho^*(A)\right\rceil, \qquad
Q_f = f+\left\lceil (f+1)\rho^*(A)\right\rceil .
$$

Las demandas son uniformes para todos los canales, se permiten repeticiones y todas las rondas cuestan lo mismo. La segunda identidad usa el modelo del apartado I.

##### Lema de certificado finito

Elegimos un multiconjunto T de canales. Sea D el máximo de apariciones de T cubiertas por una sola pregunta, con multiplicidad. Escribamos |T|/D = p/q en forma reducida. Para cada j entre 1 y q se entrega una lista de preguntas de longitud ⌈jp/q⌉ que cubre al menos j veces cada canal.

1. Cada cobertura de orden r debe aportar r|T| apariciones y cada pregunta contribuye como máximo D. Por tanto Cᵣ ≥ ⌈rp/q⌉. El mismo recuento en una cobertura fraccionaria implica ρ* ≥ p/q.
2. El plan de orden q usa p preguntas. Dividir sus multiplicidades entre q da una solución fraccionaria de coste p/q. Así ρ* = p/q.
3. Para r = kq + j con 0 ≤ j < q, concatenar k copias del plan de orden q y una del plan de orden j. Se usa el plan vacío cuando j = 0. La longitud es kp + ⌈jp/q⌉, exactamente la cota inferior.

El lema demuestra la identidad para **todos** los valores de r de una familia certificada. La búsqueda de T emplea recuentos enteros que actúan como coeficientes del certificado. No hay entrenamiento de parámetros neuronales.

##### Cobertura de casos

Si una máscara está contenida en otra permitida se puede sustituir por su superconjunto y descartar las observaciones sobrantes. Esto conserva los óptimos entero y fraccionario. Las opciones vacías son inútiles. Por tanto basta revisar todas las familias de máscaras máximas sin inclusiones mutuas que cubran todos los canales. No se agruparon etiquetas por isomorfismo.

| Canales | Familias | Planes comprobados | Certificados que usaron repeticiones en T |
|---:|---:|---:|---:|
| 1 | 1 | 1 | 0 |
| 2 | 2 | 2 | 0 |
| 3 | 9 | 10 | 0 |
| 4 | 114 | 138 | 8 |
| 5 | 6.894 | 10.616 | 985 |
| **Total** | **7.020** | **10.767** | **993** |

El generador enumera máscaras crecientes y excluye sus superconjuntos. El verificador independiente construye anticadenas por inducción en el número de canales. Separa las máscaras que contienen el último canal de las que lo omiten, borra ese canal y comprueba la ausencia de inclusiones entre ambas partes en la única dirección posible. La descomposición es única. El verificador elimina cada familia aceptada de su propio inventario, rechaza duplicados, exige que el inventario termine vacío y revisa los planes con aritmética exacta. La muestra completa está en pruebas.jsonl.gz, junto a familias.csv con costes de control para r de uno a cuatro.

Desde la carpeta del proyecto, el siguiente comando permite auditar el resultado sin repetir la búsqueda. Solo requiere la biblioteca estándar de Python.

```bash
python auditoria/verificar.py
```

##### Primer tamaño donde falla la regla

Tómense dos grupos de tres canales. En cada grupo se permite leer cualquiera de las tres parejas y ninguna pregunta cruza de un grupo al otro. Un grupo necesita al menos ⌈3r/2⌉ preguntas por recuento y alcanza esa cifra concatenando el plan de las tres parejas para cada dos coberturas y dos parejas adicionales si r es impar. Por separación,

$$
C_r=2\left\lceil 3r/2\right\rceil,\qquad \rho^*=3.
$$

Con r = 1, el redondeo único predice 3 frente a 4 necesarias. Con r = 2, son 6. Ninguna fracción α sirve en ⌈rα⌉ simultáneamente para ambos valores, pues el primero exige α > 3 y el segundo exige α ≤ 3. Con f = 2, el coste adaptativo correcto es 10 y el atajo erróneo predeciría 9. La identidad Q_f = C_{f+1} + f permanece válida. La ruptura afecta al atajo para calcular Cᵣ. Añadir canales que exijan consultas individuales extiende el contraejemplo a todo m mayor que seis.

El programa comparó redondear una vez con sumar los redondeos al componer aparatos independientes. A partir del catálogo de certificados escogió el par más pequeño en el que las predicciones discrepaban y lo comprobó por búsqueda en anchura. El diario queda en frontera.jsonl. La operación de juntar aparatos y las dos formas de redondear se definieron al diseñar la prueba.

#### Qué procede del investigador y qué procede del programa

La prueba para fallos arbitrarios se dedujo antes de programar la síntesis. El agente recuperó las dos expresiones en una gramática finita y halló una regla local equivalente entre 768 programas. Para el segundo resultado las plantillas de conteo, concatenación y composición son humanas. El programa generó los multiconjuntos, los planes y las instancias de refutación. La verificación utiliza dos programas distintos en el mismo entorno. Quedan pendientes revisión externa y búsqueda bibliográfica exhaustiva.

#### Contexto bibliográfico

El problema se relaciona con los [juegos de búsqueda con mentiras](https://doi.org/10.1137/040617510), las [cubiertas por cortes](https://arxiv.org/abs/0911.2589), las [cubiertas fraccionarias de hipergrafos](https://doi.org/10.1016/j.tcs.2023.114204) y la [propiedad de redondeo entero en coloración](https://arxiv.org/abs/1406.0757). Los antecedentes describen ingredientes y modelos afines. La búsqueda realizada no resuelve la prioridad de las dos formulaciones exactas de esta nota.

### Interacciones · ¿Cuándo permiten las restricciones ahorrar mediciones?

**Nota de investigación · 23 de diciembre de 2026**

Dos sistemas con el mismo número de estados posibles pueden requerir cantidades distintas de información para identificar su estado sin error. Esta nota caracteriza cuándo las restricciones permiten ahorrar por lo menos una consulta en el peor caso. La conclusión se refiere a mediciones binarias individuales bajo un presupuesto de errores. Su originalidad bibliográfica queda abierta.

#### Dos costes distintos para cuatro estados

Hay tres interruptores. Cada vez se consulta uno. Cada interruptor conserva su posición y hasta dos respuestas en total pueden ser falsas. Se pretende averiguar con certeza las tres posiciones. El orden de las consultas puede depender de lo observado.

| Regla conocida de antemano | Estados compatibles | Mínimo de consultas en el peor caso |
|---|---|---:|
| Se permiten todas las combinaciones | Los ocho estados | 11 |
| Como máximo uno está encendido | 000, 001, 010, 100 | 11 |
| El primero y el tercero siempre coinciden | 000, 010, 101, 111 | 8 |

En la segunda fila, si los tres están apagados, hay que descartar por separado cada uno de los tres encendidos posibles. En la tercera, el primero y el tercero son dos maneras de consultar la misma incógnita. Quedan dos incógnitas libres. La diferencia es de 3 consultas sobre 11, un 27,3 % en este ejemplo.

#### Proposición y supuestos

Sea S un conjunto conocido y no vacío de configuraciones de m bits, con m ≥ 1. La configuración verdadera está en S y permanece fija. Cada consulta revela un bit y cuesta una unidad. Se permiten repeticiones. Un adversario puede falsear a lo sumo f respuestas en total, con f entero y f ≥ 1. Sea Q(S,f) el mínimo sobre estrategias adaptativas deterministas del máximo número de consultas para identificar la configuración sin error.

Llamaremos vecino de x a cada vector que difiere de x en un único bit. La **estrella completa** de x consta de x y de sus m vecinos. En este dominio finito, su existencia en S equivale a que el número estrella de la clase sea m, según la definición de Hanneke y Yang.

**Resultado.** Sea B = (f + 1)m + f. Entonces

- Q(S,f) ≤ B para todo S.
- Q(S,f) = B si y solo si S contiene una estrella completa.
- Si no la contiene, Q(S,f) ≤ B − 1. El ahorro exacto puede ser mayor.

Por ejemplo, permitir como máximo un bit activo reduce el número de estados de 2ᵐ a m + 1 y conserva el coste máximo B. La estrella tiene por centro al vector de ceros.

#### Demostración

**1. Cota superior.** Consultar cada bit hasta acumular f + 1 respuestas iguales sobre él. El valor aceptado es verdadero porque solo se permiten f mentiras en total. Al terminar se han recibido exactamente (f + 1)m respuestas veraces y como máximo f falsas. La estrategia cuesta a lo sumo B.

**2. Si hay una estrella completa.** Sea x su centro. Seguir las respuestas veraces de x. Para cada bit i hay un vecino válido que solo difiere en i. Mientras i se haya consultado a lo sumo f veces, ese vecino puede explicar la misma secuencia de respuestas gastando una mentira en cada consulta de i. Es imposible terminar en esa situación.

Sea t la primera ronda al final de la cual cada bit ha sido consultado al menos f + 1 veces. Entonces t ≥ (f + 1)m. Sea i el último bit en alcanzar ese umbral. Justo antes de t, se le ha preguntado exactamente f veces.

Conservar las respuestas hasta t − 1. Desde t y durante f rondas, responder según el vecino que difiere en i. Para x, esas últimas rondas cuestan como máximo f mentiras. Para el vecino, las primeras t − 1 rondas cuestan exactamente f mentiras y las posteriores ninguna. El historial sigue siendo ambiguo hasta la ronda t + f − 1 incluida. Por tanto se requieren al menos t + f ≥ B consultas en alguna ejecución. Esta parte adapta el argumento de la nota de Interacciones H120 a un subconjunto de estados.

**3. Si no hay estrella completa.** Para m = 1 solo queda un estado y no hace falta consultar. Para m ≥ 2, preguntar inicialmente f veces por cada bit y conservar todas las respuestas.

- **Hay una discrepancia en un bit j.** Al menos una mentira se ha gastado en j. Elegir un bit i distinto de j. Para i bastan f votos iguales, ya que solo quedan como máximo f − 1 mentiras fuera de j. Para todos los demás, incluido j, reunir f + 1 votos iguales. Los votos iniciales cuentan. En total hacen falta como máximo (f + 1)m − 1 respuestas veraces y f falsas.
- **Todos los bloques son unánimes y el vector obtenido y pertenece a S.** El estado verdadero es y o un vecino suyo. Dos bits distintos de y requerirían 2f mentiras, y 2f > f. Falta en S al menos un vecino de y. El bit que distinguiría a ese vecino queda fijado al valor de y sin más preguntas. Sus f votos iniciales eran veraces. Completar los otros bits hasta obtener f + 1 votos iguales por bit. De nuevo el total es como máximo B − 1.
- **Todos los bloques son unánimes e y queda fuera de S.** El estado verdadero es un vecino de y. Se han gastado las f mentiras y todas las nuevas respuestas son fiables. Con m − 1 preguntas adicionales basta para localizar el bit invertido, por descarte si fuese necesario. El coste es como máximo fm + m − 1 ≤ B − 1.

Las tres ramas cubren cualquier historial posible. Queda probada la equivalencia.

#### Qué aporta a una máquina que aprende

Para cada historial, una máquina podría distinguir entre restricciones demostradas, regularidades estimadas y casos pendientes de observación. En el modelo de esta nota, solo las restricciones demostradas autorizan eliminar estados al exigir una garantía absoluta. Una regularidad estadística puede servir para decidir qué preguntar primero. Incluso una excepción muy rara puede restaurar una estrella completa.

Una pregunta científica concreta que el sistema podría formular es «¿Puede el tercer interruptor diferir del primero en alguna condición permitida?». Un solo contraejemplo verificado refuta la igualdad. Una serie finita de coincidencias por sí sola no establece una ley universal. La validación puede proceder de una especificación comprobada, de una demostración o del examen exhaustivo de un dominio finito.

Para probar transferencia entre disciplinas habría que comparar un agente que aprende y reutiliza estas restricciones con otro que aprende desde cero y con métodos de aprendizaje activo. Habría que contabilizar el coste de descubrir, validar y mantener la regla, además de las mediciones ahorradas. Este trabajo no ejecuta esa prueba de transferencia.

#### Comprobación independiente por búsqueda exhaustiva

La búsqueda calcula el coste óptimo sin usar la fórmula para decidir cuándo detenerse. Conserva cada estado aún compatible y el número de mentiras que le quedarían. Una consulta sirve con presupuesto d si ambas respuestas posibles permiten resolver el problema con d − 1 preguntas. Una rama sin candidatos es inalcanzable. La fórmula interviene únicamente después de obtener el óptimo.

Se comprobaron los 273 conjuntos no vacíos para m de 1 a 3, con f igual a 1, 2 y 3. Las 819 comparaciones coincidieron con la proposición. Para m = 3, f = 2 y cuatro estados permitidos hay 70 conjuntos. En 62 el óptimo fue 8 y en los 8 restantes fue 11. Son casos matemáticos exhaustivos de pequeño tamaño. El resultado general se apoya en la prueba anterior.

##### Código reproducible

Python 3.12, sin dependencias externas. El programa utiliza enteros para representar vectores binarios.

```python
from functools import lru_cache
from itertools import combinations
from collections import Counter

def prueba(m, f):
    @lru_cache(None)
    def gana(estado, d):
        if len(estado) <= 1:
            return True
        if d == 0:
            return False
        for i in range(m):
            for b in (0, 1):
                hijo = tuple((x, r - e) for x, r in estado
                             if (e := int(((x >> i) & 1) != b)) <= r)
                if not gana(hijo, d - 1):
                    break
            else:
                return True
        return False

    def coste(S):
        raiz = tuple((x, f) for x in S)
        d = 0
        while not gana(raiz, d):
            d += 1
        return d

    resumen = Counter()
    n = 0
    for tam in range(1, 2**m + 1):
        for S in combinations(range(2**m), tam):
            q = coste(S)
            estrella = any(all((x ^ (1 << i)) in S for i in range(m)) for x in S)
            B = (f + 1) * m + f
            assert q <= B and ((q == B) == estrella), (m, f, S, q)
            n += 1
            if (m, f, tam) == (3, 2, 4):
                resumen[q] += 1
    if resumen:
        print("Cuatro configuraciones:", sorted(resumen.items()))
        print("Como máximo uno y primero igual al tercero:",
              coste((0, 1, 2, 4)), coste((0, 2, 5, 7)))
    gana.cache_clear()
    return n

print("Casos comprobados:", sum(prueba(m, f)
      for m in (1, 2, 3) for f in (1, 2, 3)))
```

#### Alcance y antecedentes

La proposición no cubre mediciones de grupos, estados que cambian durante las consultas, costes diferentes por bit ni riesgo medio. También presupone que S es correcto. No establece una teoría de la física ni demuestra inteligencia general.

- Nota interna *Interacciones H120 · Recuperación adaptativa ante dos rondas defectuosas*, de 23 de diciembre de 2026. Allí se permiten consultas por grupos y todas las configuraciones son posibles. Aquí se restringe la consulta a una coordenada y se permite cualquier subconjunto conocido de configuraciones.
- S. Hanneke, [The Star Number and Eluder Dimension: Elementary Observations About the Dimensions of Disagreement](https://proceedings.mlr.press/v247/hanneke24a/hanneke24a.pdf), definición 2. El número estrella tiene antecedentes en aprendizaje activo. No se reivindica la invención de esta estructura.
- M. L. Littman, R. S. Sutton y S. Singh, [Predictive Representations of State](https://papers.neurips.cc/paper_files/paper/2001/file/1e4d36177d71bbb3558e43af9577d70e-Paper.pdf). Predicciones condicionadas a acciones como representación del estado.
- S. Javdani y colaboradores, [Near Optimal Bayesian Active Learning for Decision Making](https://proceedings.mlr.press/v33/javdani14.html). Selección de pruebas para llegar a una decisión común a las hipótesis restantes.
- M. Gell-Mann y J. B. Hartle, [Quantum Mechanics in the Light of Quantum Cosmology](https://arxiv.org/pdf/1803.04605), ecuación 19 y sección XII. Contexto conceptual de la pregunta sobre futuros condicionados. La demostración combinatoria no depende de la cosmología.

<a id="sec-12"></a>

## Autogenerador de H116 a H125

### Qué se intentó y qué se entregó

Esta es la continuación de **H108–H115 de intérpretes**. La siguiente correspondencia sirve como índice operativo retrospectivo de este bloque. No existía un protocolo prerregistrado que asignara individualmente estos títulos a cada número. Las cinco vías solicitadas eran separar componentes editables, descubrir memoria, inducir recursión, modificar el generador y conservar cambios solo tras verificarlos.

| Hipótesis en esta rama | Mecanismo que permite comprobarla | Dictamen |
|---|---|---|
| H116 · Encontrar un límite del lenguaje anterior | Invariante del argumento indivisible y testigo ab → ba | [D] Con la misma interfaz, H115 no produce esa salida. El nuevo lector de posiciones lo aporta el diseño. |
| H117 · Descomponer el generador | Tabla de emisiones, lentes de acceso a bloques, preguntas y grafo de estados | [E/S] Componentes separados. |
| H118 · Modificar las reglas de generación | Búsqueda sobre autómatas de Mealy que emiten x, enlace o silencio | [E/S] Cuatro modificaciones aceptadas en una secuencia. |
| H119 · Descubrir memoria | Congruencia empírica de funciones residuales y división por preguntas | [D/E/S] Número mínimo certificado en el contrato acotado. |
| H120 · Crear procedimientos recursivos | Cláusulas que emiten y abren llamadas sobre un sufijo estricto | [E/S] Induce las reglas y enlaces. El principio de recursión está en el anfitrión. |
| H121 · Reparar con un verificador externo | Comparación de pares de estados y entrega del primer ejemplo incompatible | [D/E/S] Control con información privilegiada. |
| H122 · Generar sus propias refutaciones | Cobertura de continuaciones, comparación de respuestas y corrección de fusiones | [D/E/S] No recibe ejemplos de error preparados en esta modalidad. |
| H123 · Pagar menos por la misma certeza | Identificadores compartidos, reutilización de prefijos y eliminación de preguntas redundantes | [D/E/S] 800 historiales auditables. No se probó el mínimo de consultas. |
| H124 · Ampliar la semántica y la memoria | Máquina de cinta, edición local, memoria por relaciones y composición de programas | [E/S] Separaciones respecto a lenguajes anteriores. Validación finita de transferencias. |
| H125 · Proteger, persistir y auditar | Reconstrucción del generador, cobertura bajo fallos, mínima cardinalidad y controles negativos | [D/E/S/X] Persistencia delimitada y riesgo de una cota falsa. Escape absoluto del anfitrión pendiente. |

La carpeta es `rama_interpretes/H116/`. Todos sus experimentos principales se ejecutan con Python 3.12 y biblioteca estándar, con aserciones habilitadas. La memoria aprendida consta de símbolos, transiciones, ensayos y programas serializables. La ejecución no consulta un LLM, un servicio remoto o un modelo neuronal. La implementación, las operaciones elementales, los límites y los generadores de mundos son obra del diseño del laboratorio.

### Motor y lenguaje de observación

La entrada es una palabra \(((a_1,v_1),\ldots,(a_l,v_l))\) de etiquetas y valores atómicos. Para descubrir el origen de cada emisión se utiliza \(v_i=i\) con numeración desde cero. El mundo devuelve únicamente la palabra de salida. Un programa es una matriz finita de estados y etiquetas. Cada celda es una palabra con una o más letras x y cero o más letras de estado. No hay dos referencias contiguas. El estado A es inicial. Para \(w\) sufijo y \(r_{qa}\) regla,

\[
 F_q(\varepsilon)=\varepsilon,\qquad F_q((a,v)w)=\operatorname{concat}_{t\in r_{qa}}\begin{cases}(v)&t=x,\\F_t(w)&t\ne x.\end{cases}
\]

La concatenación se hace en orden y sobre átomos. La terminación lógica proviene del descenso estricto de longitud. La expansión puede ser exponencial, por ejemplo AxA con una sola etiqueta da \(L_n=1+2L_{n-1}=2^n-1\). La regla Ax invierte, xA conserva el orden. Para convertir una cadena única en posiciones se introdujo un lector explícito. El generador aprende la operación de inversión a partir de esa interfaz. El cambio de granularidad es un aporte humano y no debe atribuirse al programa.

[H/E] A partir de una respuesta con dos posiciones marcadas, los ceros muestran las copias del elemento actual y los bloques no vacíos de unos muestran las llamadas. Una lente \((a,g)\) selecciona la porción en el hueco g entre emisiones. Una cadena de lentes recupera una función residual sin ver las variables internas del simulador. `engine.py` asigna letras a los contextos hallados por orden de encuentro, hasta 26, y reutiliza un estado si las observaciones no lo separan de uno ya presente. El límite de implementación 26 es distinto del límite de siete del certificado experimental.

### Del primer editor a la autocorrección

`amend.py` enumera tablas pequeñas de un máximo de dos estados de control. Cada entrada, según el origen observado, puede producir x, un enlace abierto o silencio. Se conservan las lecciones anteriores y se ensayan palabras cortas. Cuando dos estados se confundieron, el editor propone sufijos del primer error que detecta, intenta progresar y elimina preguntas redundantes. El generador no modifica el verificador. Los archivos G0–G4 de `out/` conservan las versiones exactas.

| Editor | Cambio | Certificados de 200 en 800000 |
|---|---|---:|
| G0 | Control restringido a identidad inferida de pruebas cortas, no es todo H115 | 0 |
| G1 | Una fila que emite x por 0 y abre llamada por 1 | 41 |
| G2 | Dos filas, ignora una repetición y vuelve al inicio | 80 |
| G3 | Se mantiene en la segunda fila durante una racha de unos | 120 |
| G4 | Ocho ensayos suplementarios de tres etiquetas, persistidos | 163 |
| Control manual | Comprimir rachas explícitamente y no añadir ensayos | 120 |
| Control exhaustivo de tres etiquetas | 27 sondas de longitud tres sobre tres etiquetas | 172 |

En el control de aceptación se pasó de 0 a 10 sobre 10, de 12 a 20 sobre 20, de 20 a 30 sobre 30 y de 30 a 42 sobre 42. Se exigió mejora estricta en total y que ningún caso previamente validado se perdiese. Una propuesta dañada reducía 42 a cero. La comprobación posterior de ese control detecta la regresión. Las etapas usaron 5.487 consultas de búsqueda y 6.500 de comparación de versiones. El verificador de esa primera puerta tuvo acceso al simulador formal. Los cuatro prefijos de validación son crecientes y se solapan.

[X] En el lote de 200, G4 acertó en 1.597/1.600 ejecuciones cortas. Fallaron formalmente 37 programas. En particular, los 40 mundos de perfiles ordinarios de cada una de tres familias se resolvieron, pero solo 38/40 con estados superficialmente iguales y 5/40 con transiciones diferidas. Las consultas de G4 sumaron 23.580. El barrido de 27 ensayos sumó 73.861. La política que adelantaba consultas no mejoró el total de G4 en ese lote. Son algoritmos con calidades distintas.

**Con ayuda explícita**, `feedback.py` recibía la entrada de desacuerdo de un profesor de equivalencia. Desde G4 hizo 28.218 consultas de salida y 237 comprobaciones de equivalencia, 37 de ellas negativas. Desde G3 fueron 11.669 y 280, con 80 negativas. Añadir solo el sufijo largo dio 11.519 y 352, con 152 negativas. Las tres rutas alcanzaron 200/200. No son menores costes comparables a la ruta sin profesor, porque una pregunta de equivalencia es un instrumento adicional de gran potencia.

**Sin contraejemplos suministrados**, `isolated.bootstrap` reaprende el emisor solo con nueve tareas de adquisición en tres tandas y 1.134 consultas contabilizadas, incluidas las repeticiones entre tandas. En cada mundo se reinicia desde ese emisor. El aprendiz recibe una función de observación, el alfabeto y un presupuesto. La exigencia de hasta siete estados está en el cierre. La construcción no recibe el número real. No se emplean los fallos del evaluador para seleccionar experimentos. Cada versión se comprueba después. Los mundos son funciones de Python locales y la separación es de interfaz y orden de ejecución, no una auditoría por un tercero ni una barrera de seguridad frente a código malicioso.

### Dos certificados del historial

La primera implementación construye una base de ensayos que discrimina los estados observados. El mínimo de observables adicionales sobre un conjunto candidato se halla por programación dinámica. Si la máscara de pares resueltos es M y la del ensayo w es B, la transición va de M a \(M\cup B\) con coste uno. Esto minimiza el número de ensayos añadidos en ese subproblema, no el coste global. En las aristas que no forman el árbol de acceso se comparan las salidas residuales para las extensiones declaradas. Una diferencia descubierta por el propio algoritmo agrega un ensayo al generador. En la ejecución inicial se observó 120/200 antes de corregir. En cada lote se corrigieron 80 y se conservaron los otros 120.

La optimización posterior emplea un principio distinto. El modelo candidato calcula qué pares de estados separarían sus propios ensayos. Busca palabras cortas y pruebas ya aprendidas, elige una prueba común cuando existe y en otro caso cubre pares aún ambiguos. Es una heurística. Un mismo prefijo de etiquetas comprueba varios caminos de llamada. Al eliminar en la respuesta las posiciones de origen posteriores se obtiene exactamente la respuesta de cualquier prefijo. Basta preguntar las palabras máximas por inclusión de prefijos.

Cuando un programa candidato predice mal una palabra que la máquina ha elegido, se baja por los bloques correspondientes. Si la llegada real y el representante dan salidas distintas se extrae el primer prefijo de la continuación que aún los separa. Si coinciden pero ambos discrepan con el modelo, se desciende al representante. Se vuelve a construir el grafo. En el caso de un solo estado con una llamada por regla se ensayan además palabras con bloques solapados para provocar antes riesgos de fusión. Cubrir subcadenas no prueba cobertura de todos los contextos. La aceptación pasa siempre por la prueba completa.

```text
emisor ← sintetizar tabla con observaciones previas
para cada entorno nuevo
    crear memoria de medidas y conjunto de discriminadores vacío
    repetir dentro del presupuesto
        programa ← inducir estados y llamadas mediante lentes
        si contradice el historial, usar la primera contradicción propia
        en otro caso generar identificadores y una cobertura de rutas
        consultar solo extensiones necesarias y compartir respuestas
        si aparece una discrepancia, aislar el sufijo y añadirlo al generador
        si se completa el cierre, guardar programa, experimentos e historial
    si no se completa, abstenerse
auditar después el historial, el número de estados y la equivalencia
```

La diferencia entre estados observacionalmente distintos y estados físicos importa. La programación de los ejemplos largos, el orden de refinamiento y la comprobación de necesidad de cada identificación se detallan en las pruebas incluidas más abajo. El método tiene parentesco con la identificación activa y las pruebas de conformidad de máquinas de estados. No se reclama haber inventado esas familias de métodos.

### Resultados exactos y costes

[E/S] Se conservaron los cuatro lotes de 200 y sus trazas. Las semillas son identificadores reproducibles. Ninguno de los 800 programas de referencia tiene la misma serialización que otro. Esto no establece independencia estadística ni ausencia de equivalencias semánticas. Las familias comparten el generador. La semilla 800000 sirvió para desarrollo, 3235101 para repetir, 13003133 fijó la cifra de referencia y se usó al optimizar, y 73002113 se reservó al terminar el ajuste.

| Semilla | Cierre anterior | Compacto | Ahorro de consultas | Certificados compactos y mínimos confirmados |
|---|---:|---:|---:|---:|
| 800000 | 250.952 | 85.552 | 65,91 % | 200/200 |
| 3235101 | 251.794 | 85.044 | 66,22 % | 200/200 |
| 13003133 | 252.271 | 83.712 | 66,82 % | 200/200 |
| 73002113 | 256.898 | 83.960 | 67,32 % | 200/200 |
| Total | 1.011.915 | 338.268 | 66,57 % | 800/800 |

El aprendizaje inicial común queda fuera de ambas columnas. Sumando 1.134 una vez al lote 13003133 se comparan 253.405 con 84.846. No se incluyen las comprobaciones retrospectivas contra la referencia, las repeticiones de desarrollo ni el diseño humano. La política sin certificar utilizó 7.734 observaciones en ese lote, pero solo 120 de sus 200 modelos iniciales eran correctos. La versión compacta no es más barata que esa política de calidad inferior. No hay evaluación económica frente a todos los métodos de identificación.

| Lote 13003133 | Anterior | Compacto | Átomos de salida compactos |
|---|---:|---:|---:|
| Una copia | 16.266 | 6.937 | 220.920 |
| Una o dos copias | 15.672 | 5.898 | 242.036 |
| Reglas anchas | 52.176 | 14.165 | 6.628.227 |
| Perfiles coincidentes | 124.680 | 39.329 | 336.225 |
| Diferencia tardía | 43.477 | 17.383 | 292.574 |
| Total | 252.271 | 83.712 | 7.719.982 |

La longitud total de entradas del lote pasó de 1.841.479 a 654.719 y la salida de 33.477.273 a 7.719.982. En los cuatro lotes se pasó de 7.386.815 a 2.633.783 símbolos de entrada y de 133.730.700 a 30.729.902 de salida. Las consultas se cuentan por programa interrogado completo. Para L símbolos de entrada, ejecución, expansión y serialización pueden costar mucho más de L operaciones. No se interpreta el ahorro como porcentaje de CPU.

[E/S] Los 200 modelos de referencia de 13003133 se redujeron a 40 con tres estados, 44 con cuatro, 43 con cinco, 43 con seis y 30 con siete. El mínimo se contrastó también por refinamiento de particiones del programa de referencia tras guardar las propuestas. En un desafío adicional de 60 máquinas con siete filas alcanzables y redundancia deliberada, se recuperaron los mínimos funcionales uno a seis, diez por tamaño. El valor real de cada una no se proporcionó al aprendiz. Ver `limits.py` y `out/limits.json`.

[D/X] Para cualquier conjunto finito de entradas hay una longitud máxima L. Una máquina que copie siempre y otra que cuente hasta L y solo después duplique un elemento coinciden en todas esas observaciones. Una técnica adaptativa determinista sigue el mismo camino mientras las respuestas coincidan. En consecuencia, una caja negra sin límite de estados ni otra restricción estructural no puede certificar equivalencia arbitraria con un historial finito. En el ejemplo ejecutado, con una etiqueta y cota 7, el historial hasta longitud ocho admite el candidato de un estado. El objetivo real tiene nueve y cambia a longitud nueve. Al permitir una cota válida de nueve se recuperan los nueve. La hipótesis de capacidad no se puede sustituir por una racha de predicciones correctas.

### Fallos, controles y trazabilidad de cambios

- [X] En dos auditorías de 200 programas, 199 por lote pasaban el primer certificado de historial aun cuando los 200 coincidían con sus referencias. En una instancia por lote cierta firma de un representante solo accedido por el árbol no se había guardado. Se exigió recopilar siempre todas las firmas al cerrar. Se añadió una consulta por lote. Los totales previos eran 250.951 y 251.793. Ver `out/prior_finite.json`.
- [X] El subconjunto mínimo para verificar no siempre reproduce el recorrido del generador. Se conservan por separado las firmas de prueba y la lista íntegra de ediciones en `trace`. El guardado del generador usa esta última.
- [X] Se descartó la semilla 9102761 por dos coincidencias con el conjunto excluido detectadas durante la adquisición. No se usa su resultado. El reemplazo 13003133 se tomó filtrando por identidad antes de evaluar.
- [E/S] En desarrollo, una primera cobertura compacta dio 87.504 consultas. Adelantar una fase corta llegó a 93.727. Una prueba sin compartir prefijos registró 103.664 consultas. Son estados exploratorios del código, con orden de preguntas distinto. Los resultados congelados reproducibles son los de la tabla. La versión final integra experiencias solapadas y recorta el sufijo discriminador al mínimo por prefijo. No se afirma que el orden final sea óptimo.
- [D/E/S] El historial compacto se comprueba contra todas sus respuestas, incluso las sobrantes. En cada episodio se alteró una salida de control y se exigió rechazo. En el cierre anterior se suprimió una palabra obligatoria. Esto detecta errores en los casos ensayados. No autentica un historial fabricado por un emisor adversario.
- [E/S] El presupuesto de dos lecturas alteradas se ensayó en la última pregunta y en su reposición. El lote de 83.712 requiere 251.536 lecturas bajo ese calendario frente a 418.560 con cinco lecturas fijas por pregunta. El total de cuatro lotes fue 1.016.404 frente a 1.691.340. Los dos fallos son por mundo entero. La prueba de `cancel.py` con errores tempranos es otro calendario, mucho más favorable.
- [E/S] La persistencia del generador se ejercitó aparte en `protection/`. En 1.000 episodios se recuperaron 125.694 bits, con 108.157 rondas frente a 169.962 del plan fijo. La comprobación exhaustiva normalizada cubrió 5.234 historiales de bloques de uno a seis bits. Tres respuestas erróneas exceden la garantía de dos. Las cifras de esta prueba no se suman al ahorro del entorno.

### De la recursión a la edición local y la memoria no local

[D] Fijadas las etiquetas, la salida de un programa recursivo de esta familia es una secuencia fija de orígenes, independiente de los valores. Por inducción, cualquier sustitución de valores aplicada a la entrada conmuta con el programa. Ordenar por valor no cumple esa condición. Con dos posiciones de etiquetas idénticas se necesitan permutaciones distintas para (1,2) y (2,1). Eliminar repeticiones tampoco es posible si al cambiar solo los valores hay que cambiar la longitud. El motor anfitrión se amplió con comparación, corte, sustitución y movimiento de cursor. La máquina sintetiza reglas dentro de esa segunda semántica. Esta distinción es esencial al evaluar «fuera del metalenguaje».

En `rewrite.py`, un programa compara ventanas de anchura k entre uno y cuatro, clasifica por igualdad, orden o condición universal y sustituye por una selección de orígenes del bloque. En cada observación de calibración \(w\mapsto y\), para la posición de salida j se intersectan las posiciones de origen compatibles \(\{i:w_i=y_j\}\). Una intersección vacía o longitudes contradictorias descartan ese generador. Tras una edición, el desplazamiento del cursor toma la forma \(c+dk\), truncando la posición inferior a cero. Si no cambia se avanza uno. El techo de ejecución es \(8(l+1)^2\) pasos. La máquina aprende el tipo de comparación y los desplazamientos por búsqueda discreta. No posee una instrucción nativa «ordena». Se suministraron cuatro tareas básicas de calibración. La existencia de una operación equivalente en el simulador no se da al ejecutor como implementación.

[E/S] En 24 funciones de referencia escritas por separado con Python, incluidas las 23 de `CASES` y un árbol implícito, el generador recursivo acertó las 128 pruebas de 16 funciones y la combinación acertó las 128 de 18. Las incorporaciones fueron ordenar valores y colapsar rachas. Se abstuvo ante giro derecho, permutación de parejas, ordenación estable por etiqueta, filtrado de marcados, concatenación de parejas vecinas y giro decidido por la última marca. Esta lista es interna al proyecto y su desempeño es empírico.

En el banco T de 21 funciones, cada programa aceptado se enfrentó a 2.170 palabras reservadas. Las palabras de prueba no se entregaron al aprendiz. Cada ajuste empieza desde el generador de cuatro lecciones o desde cero. El banco se conserva en `transfer_cases.py`.

| Condición | Tareas con todas las salidas exactas | Consultas de calibración en destino | Candidatos de generador intentados |
|---|---:|---:|---:|
| Generador local congelado | 7/21 | 11.689 | 21 |
| Generador local editable | 11/21 | 14.604 | 472 |
| Desde cero con búsqueda | 11/21 | 14.604 | 613 |

Las cuatro tareas recuperadas por la edición fueron T01 y T02, eliminar tandas de tres o cuatro iguales, T04, conservar una copia de rachas impares, y T15, cancelar bloques a,b,a con a distinto de b. No hubo ventaja de consultas frente a la búsqueda desde cero. El coste inicial de las cuatro lecciones fue de 1.244 preguntas por lección. El recuento de candidatos no es tiempo. No se demostró amortización integral.

**Otra ampliación.** En `nonlocal_rules.py` el diseñador permite observar relaciones de los valores con los anteriores y posteriores. Para cada posición se crea una firma de seis bits. Cada lado puede contener un valor menor, igual o mayor. El programa enumera subconjuntos de esos seis indicadores por cardinalidad creciente y busca una tabla de emisión binaria z. Para cada dato v de cada experimento debe cumplirse

\[
\sum_{i:w_i=v} z_{s_i\mathbin{\&}M}=\#\{j:y_j=v\}.
\]

El operador de la izquierda aplica la máscara M a la firma. Se propagan restricciones de conteo y se ramifica sobre incógnitas aún ambiguas con límite de 4.096 nodos por soporte. Se exige también reproducir el orden de salida, directamente, con inversión, ordenación aprendida o ambas. El ejecutor crea los registros seleccionados, con recorridos hacia delante o hacia atrás, y sin consultar el entorno. El soporte menor encontrado no prueba minimalidad entre todas las arquitecturas posibles.

[E/S] En el segundo banco L, 19 funciones, tres controles negativos incluidos, el sintetizador de registros encontró 16 programas. Cada uno superó 582 pruebas independientes de las 321 entradas de inducción que se usaron por tarea. Hubo casos con 256 elementos intermedios. El sintetizador local ofreció tres propuestas en este banco. Ese recuento es de propuestas, no una evaluación adicional de todas ellas. Los tres controles negativos, paridad respecto al mínimo, suma prefija y distancia al primer valor, no se aceptaron. En el banco T ya estudiado, el segundo sintetizador encontró programas para T06, T07, T08, T09, T10 y T11. En conjunto, la unión retrospectiva de ambos enfoques cubre 14 de las 21 tareas T. La unión no demuestra que un selector autónomo elija siempre el programa correcto. Los nombres, las reglas y los fallos se conservan en `out/distant_programs.json`, `out/distant_eval.json` y `out/rewrite.json`.

Un ejemplo concreto es conservar solo la primera aparición de cada valor. La regla inducida en T07 consulta si ya existe un igual a la izquierda y emite si ese indicador vale cero. En (4,1,2,3,5,4) descarta el último 4. En la familia local aprendida por observaciones de bloques de tamaño hasta cuatro, cada ventana de ese ejemplo presenta todos sus valores distintos y las respuestas de calibración sobre ventanas distintas son la identidad. No se obtiene ninguna edición aplicable. La memoria global resuelve esa limitación de la inducción local. No es una prueba contra todos los algoritmos que usen operaciones locales.

### Límite lógico de la invención autónoma

[D] Si un anfitrión fijo U ejecuta un generador G sobre un historial h y luego interpreta el resultado p, la composición completa está descrita por U, G y h. Cambiar programas, reglas o vocabulario interno puede ampliar estrictamente lo que expresa el lenguaje objeto vigente. Esa observación por sí sola no muestra una operación no realizable por la composición anfitriona. El proyecto tampoco ha probado una imposibilidad metafísica de todo descubrimiento. El criterio experimental defendible exige declarar qué estaba disponible, probar un invariante del lenguaje anterior, registrar el cambio generado y demostrar la violación del invariante en una tarea nueva manteniendo la interfaz. Aquí las extensiones del acceso a caracteres, de la máquina de cinta y de los registros relacionales fueron introducidas por los desarrolladores. Se indujeron reglas ejecutables y preguntas dentro de esas posibilidades.

[H] El siguiente experimento debería congelar un conjunto mínimo de instrucciones generales de lectura, escritura, comparación, salto y límites de recursos, sin introducir una nueva familia al ver los fallos. Un equipo independiente elegiría las tareas y custodiaría las respuestas. El sistema tendría que construir su propio compilador adicional o intérprete intermedio, verificar la semántica y volver a usarlo en otro lote. Comparar con el mismo anfitrión sin persistencia, búsqueda simbólica equivalente, caché completa, biblioteca manual y política que solo cambia el orden. Separar el coste de desarrollo humano.

### Demostraciones técnicas completas de la rama nueva

Los siguientes apartados preservan las pruebas del proyecto y las condiciones exactas de cada certificado. Las rutas cortas se interpretan desde `rama_interpretes/H116/`, salvo cuando la instrucción ya incluye H116, en cuyo caso se parte de `rama_interpretes/`.

### Separación de H115 mediante un argumento indivisible

#### Contrato y enunciado

Se toma como referencia la salida de los cuatro generadores que puede instalar `invent` en `H108/autonomous.py`. Un programa válido contiene pares de instrucción y argumento de tipo cadena. Solo se consideran ejecuciones que terminan y entregan una cadena. El programa, los argumentos auxiliares y la codificación de entrada deben desempeñar el mismo papel al comparar las dos máquinas. No se permite que un adaptador externo trocee el argumento antes de ejecutar o recorte el resultado después.

Sean \(D\) el conjunto de cadenas que figuran como argumentos en la ejecución y \(D^*\) todas sus concatenaciones finitas, incluida la cadena vacía \(\varepsilon\). **Toda salida de H115 pertenece a \(D^*\)**. Este es un límite necesario. No se afirma que todas esas concatenaciones sean alcanzables.

#### Prueba por inspección de las reglas de ejecución

- **fold**. En `induction.source`, cada registro de una hoja sólo puede contener el argumento repetido o la cadena vacía. En cada nodo se concatenan registros de sus hijos y copias enteras del argumento local. El conjunto \(D^*\) es cerrado bajo concatenación. Por inducción sobre el árbol, la salida también pertenece a ese conjunto. Invertir el recorrido recorre instrucciones en orden contrario sin cambiar los caracteres de cada argumento.
- **indexed**. En `indexed.emit`, la búsqueda de un origen puede actualizar un índice, devolver el argumento completo o devolver la cadena vacía. Por ello la salida pertenece incluso a \(D\cup\{\varepsilon\}\).
- **controller**. En `composition.guarded`, el autómata lee caracteres para elegir una de dos reglas de origen de `indexed.emit`. Ninguna transición emite el carácter leído. Subsiste la cota anterior. Lo mismo vale para las condiciones de longitud del generador auxiliar `grow.guarded_source`.
- **sequence**. En `sequence_memory.solve`, la memoria empieza vacía. Los cortes actúan sobre listas de argumentos. Las operaciones de actualización concatenan sublistas o insertan elementos completos. Los casos de longitud pequeña también escogen elementos completos. Por inducción cada celda contiene un argumento entero. La salida es la primera celda o la cadena vacía.

Los identificadores, las claves de los autómatas, los mensajes de error y los marcadores de calibración no son constantes de salida. El único literal de salida de estas plantillas es la cadena vacía. Se presupone el código producido por los generadores y datos normales de tipo cadena, sin modificaciones manuales ni objetos con métodos de Python redefinidos.

#### Testigo de separación

Con \(x\) como único argumento no vacío resulta \(D^*=\{x\}^*=\{\varepsilon,x,xx,xxx,\ldots\}\). Para \(x=ab\) con \(a\ne b\), la inversión \(ba\) no pertenece a ese conjunto. En general cualquier reordenación que cambie una palabra de longitud positiva y conserve su longitud queda excluida, pues sólo una copia tiene esa longitud.

Con argumentos auxiliares, se eligen dos símbolos distintos \(a,b\) que no aparecen en ellos. Sea \(\pi\) la operación de borrar todos los símbolos excepto \(a,b\). Como \(\pi(uv)=\pi(u)\pi(v)\), si \(x=ab\) toda salida proyectada pertenece a \((ab)^*\). Obtener una salida completa con proyección \(ba\), por ejemplo `#b.a!`, es imposible. Este razonamiento también admite literales externos fijos si **ambos símbolos están ausentes de todos los literales**. Para una palabra de símbolos distintos ausentes del resto se usa la proyección sobre esos símbolos. Si la nueva máquina introduce un símbolo ausente de todos los argumentos de H115, la imposibilidad ya se sigue del alfabeto de \(D^*\).

La prueba se refiere a la palabra completa o a su proyección completa. La subcadena `ba` sí aparece dentro de `abab`. Si otros argumentos ya contienen `b` y `a` por separado, la prueba por proyección puede dejar de funcionar. Los palíndromos por sí solos tampoco separan las clases. El resultado compara la capacidad de estas cuatro familias con un intérprete que supera el testigo en la misma interfaz. No demuestra novedad científica ni que el sistema invente sin restricciones el metalenguaje.

#### Comprobación reproducible

`python3 separation.py` verifica casos positivos y negativos de pertenencia al conjunto de concatenaciones y la proyección de un conjunto finito de entradas. El alcance para programas de longitud arbitraria proviene de la prueba anterior.

### Certificado de equivalencia de intérpretes recursivos

#### Dominio

`checker.py` usa únicamente la biblioteca estándar de Python. Cada programa tiene entre 1 y 26 estados. La fila 0 define A, la fila 1 define B, y así sucesivamente. Las filas tienen el mismo número positivo de reglas. La columna \(t\) corresponde a la etiqueta entera \(t\), empezando en cero.

Una regla es una palabra sobre `x` y las letras mayúsculas de los estados existentes. Debe contener al menos una `x` y no puede contener dos referencias seguidas. Admite copias múltiples. El estado inicial es A. Cada estado devuelve la tupla vacía si la entrada está vacía. Para una entrada no vacía, aplica la regla de la primera etiqueta. Cada `x` aporta el valor de la primera posición como un átomo. Cada letra aporta el resultado del estado indicado sobre el mismo sufijo que empieza en la posición siguiente. Las aportaciones se concatenan en el orden de la regla.

Los valores son enteros o cadenas ordinarias de Python. Incluso una cadena vacía representa un átomo de la tupla. El programa generado se compara con el programa de referencia sobre **todas las secuencias finitas** de etiquetas y valores de este contrato. El argumento de necesidad utiliza tantos valores distinguibles como posiciones precise el testigo. Si un sistema externo restringe todos los valores a un único símbolo o borra las fronteras entre átomos, la suficiencia permanece válida, pero la necesidad se debe revisar para ese sistema.

#### Procedimiento y prueba

`certificate(actual, target)` valida los dos programas, exige el mismo alfabeto de etiquetas y empieza con el par de estados iniciales. Para cada par alcanzado y cada etiqueta se coteja la secuencia de posiciones donde se emite el valor actual o se invoca otro estado. Cada pareja de invocaciones en posiciones correspondientes genera una obligación sobre el par de estados referidos. El recorrido en anchura visita cada par una sola vez. Hay como máximo 676 pares.

**Suficiencia.** Si la exploración se cierra sin discrepancias, la relación registrada en `pairs` contiene el par inicial y es estable bajo todas las llamadas correspondientes. Por inducción simultánea sobre la longitud de entrada, todos los pares relacionados producen resultados iguales. El caso vacío es inmediato. En el paso inductivo las posiciones `x` coinciden y las llamadas devuelven tuplas iguales por la hipótesis aplicada al sufijo estrictamente más corto. Su concatenación también coincide. Las reglas pueden copiar, reordenar y omitir llamadas.

**Necesidad en este formato.** En caso de discrepancia, se toma el camino al primer par incompatible, la etiqueta discrepante y una etiqueta más, por ejemplo 0. Se asigna a cada posición un valor entero distinto. En la posición discrepante cada llamada emite al menos una copia del valor siguiente, porque cada regla contiene alguna `x` y el sufijo tiene longitud uno. Se puede recuperar de la salida el patrón exacto de la regla reemplazando el valor actual por `x` y cada bloque maximal de valores del sufijo por una referencia. Esto funciona porque dos referencias nunca están juntas. Patrones incompatibles fuerzan salidas diferentes. En cada ancestro, los valores de la posición actual separan las salidas de sus llamadas. Cada llamada tiene salida no vacía y no puede emitir el valor del ancestro. Por ello una diferencia en la llamada elegida sigue siendo visible hasta la raíz. El código devuelve esta entrada en `witness_tags` y `witness_values`. El testigo distingue funciones aunque su expansión concreta supere el límite del evaluador.

La prohibición de referencias adyacentes importa. Sin ella, dos llamadas consecutivas a un estado que emite una sola copia podrían confundirse con una llamada a otro estado que emite dos copias. Por ejemplo, con una etiqueta, A = `xBB`, B = `x` y A = `xB`, B = `xx` son equivalentes pese a sus diferentes patrones iniciales. Las reglas vacías también impedirían localizar las llamadas por bloques no vacíos.

#### Resultados y límites

- `ok=True` requiere `reason='bisimulation'`. Los estados inalcanzables no afectan a la equivalencia, aunque sus reglas también se validan.
- `ok=False` y `reason='mismatch'` indican inequivalencia con testigo. Los demás rechazos señalan incompatibilidad de alfabetos, formato inválido o agotamiento del presupuesto. No se deben contar como testigos de inequivalencia.
- El presupuesto admite hasta un millón de caracteres de reglas por programa y un millón de posiciones comparadas, sumando por par y etiqueta la mayor de las dos longitudes. `evaluate` admite hasta un millón de etiquetas y valores emparejados y un millón de átomos emitidos. Lanza `ValueError` para etiquetas o valores inválidos y `OverflowError` por presupuesto. Cada llamada sobre una entrada no vacía aporta al menos un átomo. Al exceder un millón de tales llamadas, el evaluador puede interrumpir la expansión aunque todavía no se hayan emitido todos los átomos.
- El certificado requiere ambos programas formales. El acceso a una función externa de caja negra mediante ejemplos finitos, por sí solo, no permite usar esta prueba para todas las entradas. El alcance se limita a este formato. Un ejecutable generado por un compilador diferente requiere además validación de la traducción.

#### Reproducción

Ejecutar `python3 checker.py` con las aserciones habilitadas. La autoprueba contrasta la máquina iterativa con una implementación recursiva directa. Prueba los 1.296 pares ordenados de 36 máquinas de un estado, dos etiquetas y seis reglas posibles, con todas las secuencias de etiquetas de longitud hasta cuatro como control finito. En otras 500 mutaciones de máquinas de dos estados verifica 393 testigos de desacuerdo y contrasta las aceptaciones con las secuencias cortas. Incluye renombrado y redundancia de estados, símbolos y aridades inválidos, una entrada de 5.000 posiciones y un caso que obliga a parar por exceso de salida. Las pruebas finitas complementan el razonamiento inductivo.

### Cierre finito de un historial bajo cota de estados

#### Garantía condicional

`finite_audit.verify(program, bound, probes, transcript)` recibe un candidato, una cota superior \(N\) para los estados alcanzables del objetivo, ensayos adicionales y un historial de consultas. Carece de acceso al programa objetivo y al oráculo. Cada palabra de etiquetas \(w\) se consulta con los valores atómicos distintos \(0,\ldots,|w|-1\). La respuesta es la tupla de posiciones de origen, conservando orden y repeticiones.

Se supone que el historial es fiel y procede de una sola máquina determinista del contrato de `checker.py`. Toda regla emite el valor actual al menos una vez, las llamadas procesan el sufijo estricto y no hay llamadas adyacentes. La regla depende de la etiqueta y del estado, nunca del contenido del valor. El dominio de etiquetas es el mismo en ambas máquinas. La cota \(N\) debe ser verdadera y estar justificada externamente. Si el resultado es verdadero, las dos máquinas coinciden en todas las entradas finitas de ese dominio. El resultado falso incluye falta de evidencia, ambigüedad y exceder los límites, además de contradicciones.

#### Procedimiento

Sea \(A\) el alfabeto de etiquetas y \(E=\{(a,0): a\in A\}\cup\text{probes}\), con todos los ensayos no vacíos. El recorrido en anchura del candidato empieza en A, su estado inicial, procesa etiquetas en orden creciente y referencias de izquierda a derecha. Guarda el primer camino a cada estado alcanzable. Hay \(m\) representantes. Un paso \((a,g)\) registra la etiqueta y cuántas emisiones \(x\) preceden a la llamada dentro de esa regla. Un camino \(c\) tiene como palabra de acceso \(u(c)\) la sucesión de sus etiquetas, omitiendo los huecos.

Para observar el estado residual de \(c\) sobre una palabra no vacía \(w\), se lee la respuesta de \(u(c)w\). En el paso de índice \(i\), comenzando en cero, se retiene el bloque de posiciones rodeado por la emisión número \(g\) y la siguiente del origen \(i\). El hueco cero empieza al principio y el último termina al final. Los otros orígenes son mayores que \(i\). Cada llamada ocupa un solo hueco y su respuesta es no vacía cuando le queda entrada. Al acabar se resta la longitud de \(c\) a cada posición. Esta extracción permite compartir una sola consulta entre varios caminos.

Para cada representante se exige que las respuestas proyectadas de \((a,0)\) reproduzcan la forma de cada regla. Cada 0 corresponde a una emisión y cada bloque maximal de unos identifica una llamada. Esto asegura por inducción en la distancia a la raíz que los caminos del árbol de acceso existen en el objetivo. Las firmas proyectadas sobre \(E\) deben ser distintas para los \(m\) representantes y \(m\le N\).

Para cada referencia cuyo camino hijo \(c\) no sea el primer acceso al estado de destino, se compara su residual con el del representante del destino en todos los ensayos de

\[
W_{N-m}=\bigcup_{j=0}^{N-m} A^j E.
\]

También se exige que el candidato reproduzca cada respuesta completa utilizada del historial. Las respuestas sobrantes se ignoran.

#### Por qué basta

Entre los estados realmente alcanzables del objetivo se define \(P_i\) como la partición por igualdad de respuestas de origen en \(W_i\). La partición inicial tiene al menos \(m\) clases por las firmas distintas. Dos estados están juntos en \(P_{i+1}\) exactamente cuando están juntos en \(P_0\) y sus llamadas correspondientes para cada etiqueta caen en las mismas clases de \(P_i\). En efecto, \(W_{i+1}=E\cup A W_i\), las formas coinciden por \(P_0\) y los huecos permiten extraer cada llamada sin pérdida.

La sucesión es refinante. Si alguna etapa queda igual que la anterior, esa misma regla de actualización la mantiene fija para siempre. Una etapa que cambia agrega al menos una clase. Como máximo hay \(N\) clases, así que \(P_{N-m}\) ya es estable. La estabilidad da una bisimulación. Dos estados de la misma clase tienen formas idénticas y llamadas hacia las mismas clases, lo que prueba igualdad sobre toda longitud por inducción.

Se asocia cada estado candidato con la clase estable del estado real alcanzado por su representante. Las referencias del árbol llegan a la clase asignada por definición. Las demás llegan a ella por las comparaciones de \(W_{N-m}\). Las formas coinciden y las raíces están asociadas. Una segunda inducción en la longitud prueba el resultado. Como las reglas sólo copian valores completos, la igualdad de posiciones de origen implica igualdad para cualquier elección de valores.

#### Límites y comprobaciones

Para \(b\) referencias fuera del árbol, se requieren como máximo \(m|E|+2b|E|\sum_{j=0}^{N-m}|A|^j\) palabras antes de deduplicar. El coste puede ser exponencial si la cota es holgada. Una máquina fuera del contrato o con más estados de los declarados puede imitar el historial y diferir después. Tampoco se certifica la honestidad de un historial recibido. El código rechaza palabras o salidas requeridas de más de un millón de elementos y reglas de más de un millón de caracteres en total.

Ejecutar `python3 finite_audit.py` para once controles básicos, incluidos historiales incompletos, respuestas incompatibles, huecos repetidos que llaman al mismo estado y una cota insuficiente. La demostración se refiere al modelo formal y no depende de la cobertura experimental.

### Certificado por cobertura de estados

`compact_check.check(program, bound, ids, transcript)` certifica la equivalencia
para cualquier longitud y cualquier secuencia de valores **si** el historial es
fiel y la máquina observada cumple el contrato con a lo sumo `N = bound`
estados alcanzables. El historial finito por sí solo no garantiza esas premisas.

Cada estado elige su regla por la etiqueta actual. La regla emite el valor
actual (`x`) al menos una vez y puede intercalar llamadas al sufijo, como
máximo una por hueco entre emisiones o en los extremos. La entrada vacía
produce salida vacía. Las observaciones usan el índice de cada posición como
valor. Sustituir estos índices por los valores originales recupera la salida
porque las reglas solo dependen de las etiquetas.

#### Qué se comprueba

El candidato tiene m estados, todos alcanzables, con m ≤ N. Cada paso de un
camino indica una etiqueta y el número de emisiones `x` previas a la llamada.
Un recorrido en anchura por etiqueta creciente y de izquierda a derecha fija
el primer camino a cada estado, su representante. Para preguntar por un camino
solo se envían sus etiquetas seguidas del ensayo.

1. Cada representante del estado q recibe todos sus ensayos no vacíos
   `ids[q]`. Cada par de estados debe compartir algún ensayo con respuestas
   residuales distintas. Con un estado basta `(0,)`.
2. Cada arista ajena al árbol, tomada desde su representante de origen, inicia
   recorridos de 0 a N−m pasos adicionales. Cada llegada recibe todos los
   ensayos del estado candidato de destino.
3. En los representantes y en las llegadas con menos de N−m pasos adicionales,
   toda etiqueta a sin llamadas exige además el ensayo `(a, 0)`. El segundo
   símbolo haría visible cualquier llamada oculta.

Se contrasta con el candidato **cada salida completa** del historial. Una
palabra observada cubre cualquier prefijo de longitud k, pues borrar de su
salida los índices mayores o iguales a k da exactamente la salida del prefijo.
Esto se demuestra por inducción en k. Para k = 0 se borra todo. Para k positivo
se conservan las emisiones de la raíz y se aplica la misma operación en cada
llamada con k−1 posiciones. Por ello basta localizar una extensión de cada
pregunta requerida. Si varios caminos comparten etiquetas, una respuesta
global comprueba simultáneamente todos sus huecos.

#### Por qué basta

**Lectura de una llamada.** En una entrada de al menos dos símbolos, cada
`x` de la regla inicial emite 0 y cada llamada emite un bloque no vacío de
índices positivos. Como dos llamadas nunca son contiguas, los ceros y los
bloques determinan toda la forma de la regla, salvo los nombres de destino.
Seleccionar un bloque por su hueco y restar 1 a sus índices recupera la salida
del hijo. Iterar esta selección a lo largo de un camino deja la respuesta
residual al ensayo. La igualdad global fuerza estas mismas formas y respuestas
en la máquina observada.

**Cobertura.** Desde cualquier representante se ensayan todas las llegadas por
caminos de hasta N−m+1 aristas. Mientras se sigan aristas del árbol se llega a
otro representante. Tras la primera arista ajena al árbol quedan a lo sumo N−m
pasos, incluidos en el punto 2. En cada llegada de profundidad hasta N−m desde
un representante se conoce la forma de cada regla. Si hay llamadas, el ensayo
no vacío de un hijo proporciona el segundo símbolo. Si no las hay, lo hace el
punto 3. Por tanto cada paso real desde esas llegadas tiene una contraparte
candidata y viceversa.

**Identificación.** Si un estado real se alcanza por dos caminos ensayados,
debe corresponder al mismo estado candidato en ambos. En caso contrario, el
ensayo común que distingue ese par obligaría al estado real determinista a
producir dos salidas distintas. En particular, los m representantes alcanzan
m estados reales distintos.

**Cierre.** Todo estado real alcanzable está a distancia a lo sumo N−m del
conjunto de esos m estados reales. Un camino mínimo desde el conjunto no
repite vértices ni vuelve al conjunto después de salir. Así, cada estado real
tiene una llegada ensayada con todas sus formas comprobadas y cada hijo tiene
una llegada identificada, incluida la última capa. La correspondencia preserva
la raíz, las emisiones y el destino de cada llamada. Una inducción sobre la
longitud de entrada prueba la equivalencia. Además, cualquier máquina
equivalente del mismo contrato necesita al menos m estados, pues debe reproducir
los m residuos distinguibles de los representantes. El candidato es mínimo.

#### Por qué importa la cota

Con una sola etiqueta, el candidato `A → xA`, ensayo `(0,)` e historial
`(0,0) → (0,1)` queda certificado bajo N = 1. La máquina de dos estados
`A → xB`, `B → x` satisface el mismo historial, pero en longitud tres omite
el origen 2. Con N = 2 el verificador exige también longitud tres y rechaza el
historial corto. Una cota subestimada invalida la garantía.

Ejecutar `python3 -B H116/compact_check.py` desde la carpeta superior comprueba
16 casos, entre ellos prefijos, respuestas alteradas, huecos repetidos,
identificadores insuficientes y cambios de cota. Un rechazo también puede
indicar evidencia incompleta. El número de preguntas puede seguir creciendo
exponencialmente con N−m.

### Cancelación de errores en consultas de orígenes

El módulo `cancel.py` aplica la parte I de *Interacciones · Rondas defectuosas y límite del redondeo exacto*. Cada palabra es una pregunta repetible cuya respuesta verdadera es una tupla fija de índices de origen. Se permite que hasta f lecturas físicas de todo el episodio devuelvan una tupla arbitraria, incluso en las reposiciones. Los errores pueden estar correlacionados.

```python
from cancel import wrap
def origenes(w):
    return tuple(reversed(range(len(w))))
ask = wrap(origenes, f=2, seed=1)
assert ask((3, 5, 1)) == (2, 1, 0)
print(ask.stats)
```

La función `decoder(read, f)` sirve para un lector externo o pruebas adversariales. Devuelve una función protegida que solo ve las respuestas y el presupuesto inicial. La función `wrap` añade un simulador que modifica lecturas reales de `query`. Se cuentan `calls` lecturas físicas, `logical` palabras distintas, `repairs` reposiciones, `injected` errores provocados por el simulador y `fixed` lecturas del plan fijo de referencia. Con `decoder` sin simulador no se conocen las posiciones de los fallos y el campo `injected` queda en cero.

#### Coste y corrección

Si quedan b errores posibles, una palabra nueva se consulta b+1 veces. Cuando hay desacuerdo se retiran dos registros distintos que se contradicen y se solicita una sola reposición. El par contiene como mínimo una mentira, así que b decrece en uno y el número de votos conservados queda de nuevo en b+1. Las reposiciones también pueden ser falsas. Al llegar a unanimidad, hay por lo menos un voto verdadero. La respuesta se almacena para futuras repeticiones de la misma palabra. El presupuesto residual se comparte entre palabras nuevas.

Para L palabras distintas, el número total de lecturas físicas no supera (f+1)L + f, porque cada una empieza con a lo sumo f+1 lecturas y en total se hacen como máximo f reposiciones. El comparador fijo hace (2f+1)L lecturas. El coste real depende de cuándo ocurran los errores. El teorema general establece optimalidad bajo libertad de todas las asignaciones de valores a canales independientes. Aquí distintas respuestas pueden estar ligadas por un mismo programa, así que solo se invoca la cota superior. El recuento excluye el coste de sintetizar programas, el tiempo de comparación de tuplas y el coste por símbolo. Tampoco garantiza que el programa deducido a partir de las tuplas correctas sea universalmente válido.

#### Calendario del simulador

La longitud futura de la interacción es desconocida. Para asegurar exactamente f alteraciones en cualquier ejecución con al menos una palabra, `wrap` elige f posiciones distintas entre las primeras 2f lecturas de la primera palabra. Sus respuestas alteradas son idénticas entre sí y difieren de la correcta. Cada cancelación consume una respuesta alterada. La k-ésima alteración ocurre a más tardar en la lectura f+k, alcanzable tras k−1 reposiciones. En consecuencia se gastan todos los fallos al principio. Esto favorece el ahorro medido. Para L positivo, este calendario concreto cuesta L+2f lecturas. Con L cero el coste es cero. Las posiciones exactas no se comunican al aprendiz. Para una entrada sin orígenes posibles se simula la sustitución por una tupla espuria, como admite el modelo de alteración arbitraria.

#### Comprobaciones

Ejecutar `python3 cancel.py` con las aserciones habilitadas. Se probaron 150 ejecuciones directas de `wrap` con f de 0 a 4, palabras vacías, repeticiones y hasta 2.048 índices. Además se enumeraron 2.194 historiales alcanzables para tres preguntas adaptativas, presupuestos de 0 a 3 errores y dos tipos de respuesta falsa, incluida una de longitud diferente. Se incluyen 1.952 historiales con fallos en preguntas posteriores a la primera y 280 con fallos en reposiciones de la primera palabra. Ambos subconjuntos pueden solaparse. Las respuestas y la cota se comprobaron en todos los casos. En 159 historiales se alcanzó la cota. Una fuente inestable, una avería persistente o más de f fallos pueden falsear una unanimidad.

### Medición de conmutadores del generador

La función `protect(bits, seed)` simula la adquisición de una lista binaria estática. Se inyectan exactamente dos alteraciones en rondas iniciales distintas para cualquier lista no vacía, con al menos un bit medido alterado en cada ronda. El decodificador ignora dónde y cuándo se producen. Se devuelve la lista recuperada y las métricas de la simulación. La lista vacía se resuelve en cero rondas.

```python
from protection import protect, protect_wiring
bits = [0, 0, 1, 0, 1, 1]
recuperados, coste = protect(bits, seed=2312)
assert recuperados == bits
print(coste)
```

Para una fuente externa se proporciona `audit(n, read)`. La función `read(bloque, mascara)` recibe índices de bloque desde cero y devuelve un entero con las lecturas binarias en las posiciones de la máscara local. Se ignoran las posiciones fuera de la máscara. El resultado contiene el vector reconstruido, las métricas y el historial de triples con bloque, máscara y respuesta normalizada.

#### Supuestos y garantía

Implementación adaptada de `robust.py` y de la nota *Interacciones H120 · Recuperación adaptativa ante dos rondas defectuosas*. Una ronda accede a **un único bloque** de hasta seis conmutadores. Se asignan a las aristas (0,1), (1,2), (2,0), (0,3), (1,3), (2,3) de K4, en ese orden. Un bloque parcial usa el prefijo correspondiente. Se permiten todos los cortes del bloque. En cada arista separada se revela la elección entre dos fuentes, normalizada como 0 o 1. Se admite repetir preguntas. Hasta dos respuestas vectoriales de todo el episodio pueden ser arbitrarias, incluso durante la reparación.

Para un bloque, la programación dinámica minimiza el número de cortes necesarios para cubrir cada arista tres o cinco veces. Los costes de cobertura se suman por bloques porque se prohíbe consultar dos bloques en una ronda. Los bloques de uno o dos bits cuestan 3 y 5 rondas respectivamente para ambas coberturas. Los de tres a seis bits cuestan 5 y 8. Para una lista no vacía, el protocolo adaptativo tiene un peor caso de C₃ + 2 rondas y el plan fijo óptimo cuesta C₅. Las dos rondas adicionales son globales.

Después de la triple cobertura, las unanimidades son fiables. Si un corte realizado incluye todas las discrepancias, se repite una vez. Un empate tras la repetición implica que ya ocurrieron los dos fallos, por lo que repetir de nuevo basta. Si ningún corte previo cubre todas las discrepancias, los dos fallos ya se han producido. Se buscan dos cortes de la lista inicial cuya unión las contenga y se repiten ambos. Al terminar se exige que el resultado explique todo el historial salvo a lo sumo dos rondas completas.

Los campos `rounds`, `fixed_rounds`, `worst_rounds`, `repairs` y `saved_rounds` cuentan las rondas efectivas, las del plan fijo óptimo, la cota adaptativa exacta, las rondas adicionales y el ahorro respecto al plan fijo. `mismatch_rounds` comprueba la compatibilidad con el historial. El número de rondas no mide tiempo de CPU, energía ni coste físico. Si se permite leer la lista entera de una vez o se admiten otros cortes entre bloques, estas comparaciones no aplican.

#### Restricciones demostradas

Siguiendo la nota *Interacciones · ¿Cuándo permiten las restricciones ahorrar mediciones?*, `protect_wiring(source_bits, ports, seed)` permite eliminar direcciones duplicadas cuando el plano del circuito garantiza que varios puertos usan la misma dirección de fuente. Se miden una vez las direcciones distintas y después se reconstruyen todos los puertos. El modelo presupone que se pueden organizar las fuentes distintas en los bloques definidos antes. Una coincidencia de valores observados no demuestra que dos fuentes sean iguales. El resultado de la nota sobre mediciones individuales no se extrapola al modelo vectorial.

#### Reproducción

Ejecutar desde H116 con Python 3.12 y aserciones habilitadas.

```sh
python3 protection/test_audit.py > protection/results.json
```

1. Se verifican los mínimos de cobertura por enumeración independiente de multiconjuntos de cortes. Se recorren todos los 5.234 historiales alcanzables de cero, una o dos alteraciones efectivas por bloque de uno a seis bits, normalizados para una fuente de ceros. En 1.690 el segundo fallo afecta a una ronda de reparación. En cada historial se enumeran todos los vectores candidatos y se exige exactamente una solución compatible. La reducción a ceros se justifica porque invertir cualquier coordenada de la fuente y sus votos permuta los contadores de esa coordenada, conserva todos los conflictos y empates, y deja intacta la secuencia de preguntas.
2. En 1.000 simulaciones con semillas de 1.160.000 a 1.160.999 y longitudes de 1 a 256 bits se recuperaron los 125.694 bits. Se usaron 108.157 rondas frente a 169.962 del plan fijo, un 36,36 % menos bajo las restricciones indicadas. Cada episodio incluyó dos fallos reales en las respuestas adquiridas.
3. En las 64 asignaciones de seis direcciones compartidas por doce puertos se recuperaron los doce valores en cada caso. Coste agregado de 421 rondas frente a 512 del plan fijo con las mismas seis direcciones.
4. Si tres respuestas están dañadas, un bit 0 puede generar tres votos falsos a favor de 1. El ejemplo negativo muestra que el presupuesto de fallo es una hipótesis externa. Este procedimiento certifica la lectura del cableado, sin garantizar la adecuación semántica del intérprete ni la corrección del generador.

<a id="sec-13"></a>

## Conexiones de investigación y criterios de transferencia

Las conexiones siguientes son [H] salvo las pruebas identificadas explícitamente en las secciones anteriores. Distinguir reutilización del programa, reutilización de una representación y transferencia de una ley física o causal. Estas últimas requieren evidencia de intervención o una derivación dentro de cada dominio. Compartir una interfaz matemática no establece que dos disciplinas tengan el mismo mecanismo.

| Proyecto | Correspondencia propuesta | Experimento que podría refutarla |
|---|---|---|
| Interacciones y TRACE en bancos electrónicos | Una partición de estados corresponde a grupos de canales indistinguibles. Una prueba agrupada puede resolver varias decisiones. Conservar evidencia y detectar desviaciones. | Registros cronológicos por lote y banco, pruebas individuales de referencia, omisión de positivos, falsas alarmas, latencia, energía, coste de instrumentación y fallos correlacionados. Comparar con el mejor orden fijo, barrido disperso y herramienta del fabricante. |
| AQUA, desalación y sensorización industrial | Filtros de factibilidad y certificados sobre balances, consumo e incertidumbre. Elegir la siguiente medición o simulación que puede cambiar la decisión. | Separar energía ideal, energía neta, recuperación, salmuera y degradación medida. Repetir con fuentes, concentraciones y envejecimiento no usados para seleccionar candidatos. El objetivo histórico de 95 % de recuperación no se deduce de los certificados de software. |
| Baterías y detección de anomalías | Las respuestas de una medición pueden cubrir celdas, ventanas y decisiones de mantenimiento. El ruido persistente de una vía exige independencia estructural o abstención. | Congelar el detector y validar por equipo o batería no vistos. Medir desviaciones reales, antelación, coste de las consultas y calibración. Separar fallos inyectados de fallos históricos. |
| WeightLab | La sensibilidad de bloques y las interacciones cruzadas pueden ordenar la exploración de bits, cuantizaciones y correcciones. Para error E de una capa, una aproximación cuadrática incluye términos cruzados del tipo \(E_i H_{ij} E_j\). | Probar el modelo completo, incluyendo memoria auxiliar, latencia, calidad por tarea y coste de descompresión. Las aproximaciones locales no certifican la perplejidad final. Ver `fuentes/WeightLab_Interacciones_Estrategia_Maestra.md`. |
| Interacciones AI, contexto, recuperación y cachés | Elegir fragmentos que puedan cambiar una respuesta, detectar evidencia redundante o contradictoria, asignar comprobaciones adicionales a casos ambiguos. | Verificar respuestas finales en conjuntos cerrados, con igual precisión mínima y contabilizando tokens generados, preprocesamiento, caché y latencia. Una mejora de tokens por acierto no basta si aumenta la tasa de error. |
| OLFUCKTORY / GENESIS | Modelar cada medición como información parcial sobre una decisión perceptiva. Proponer un siguiente dato que separe dos explicaciones y conservar su procedencia. Conectar con representación dispersa y memoria de episodios. | Evaluación retrospectiva sobre datos autorizados con separación por estructura y fuente, controles de concentración y variación entre personas. Exigir predicción externa de descriptores y percepción. El certificado de un simulador discreto no aporta una garantía biológica. |
| Quantum Lab y límites de posibilidad | Formalizar la diferencia entre compatibilidad, probabilidad condicionada y estructura local. Representaciones de grafos, invariantes, simetrías y propagación de restricciones. | Comparar predicciones cuantitativas con modelos alternativos, declarar el espacio de estados y la dinámica. Una red simulada que favorece cierta dimensión no es una derivación de la geometría del universo. |
| Campos locales y concatenación de efectos | Si \(x_{i+1}=x_i+1\) en una cadena sin excepciones, entonces \(x_{i+j}=x_i+j\) por inducción. Un valor 90 implica 91 y 92. El problema científico es identificar vecindad, dirección, retardo, saturación y excepciones. | Distinguir actualización simultánea de secuencial, introducir bordes, retardos y contraejemplos. Un ciclo de incrementos positivos sin módulo es incompatible. Probar reglas ocultas en grafos nuevos. No atribuir a H130 una validación terminada de H131–H140. |
| Fronteras económicas y tecnología | Identificar conjuntos factibles y medidas adicionales que separan hipótesis. Reutilizar pruebas entre países o periodos con especificaciones compatibles. | Validación temporal y geográfica con cambios de régimen, selección de variables congelada y contraste frente a modelos sencillos. Una regularidad histórica no determina un límite universal. |
| CAMBRA y decisiones comerciales | Calificar proyectos, priorizar información ausente y estimar si adquirirla cambia la decisión. | Auditoría retrospectiva de expedientes con permiso, evitando usar información futura. Comparar contra no medir, revisión manual y reglas sencillas. No hay evidencia de ingresos de este mecanismo. |
| Investigación narrativa, serie TV3 y otras obras | Estados de continuidad, pistas, coartadas, condiciones de causalidad y contradicciones entre episodios. Una nueva escena puede poner a prueba varias hipótesis. | Separar consistencia factual de calidad artística. Evaluación ciega por guionistas y editores. No hubo experimento audiovisual en el núcleo científico. |

### El hilo creativo y las consultas anteriores

Como contexto de procedencia, antes del bloque de IA se preguntó por literatura antigua española comparable a *Monsieur Vénus*, *El pecado y la noche*, adaptaciones a cortos de catorce minutos y derechos. Las cinco obras de una respuesta anterior no están identificadas de forma suficiente en el registro recuperado. No se da por verificada ninguna fecha, atribución o entrada en dominio público. Se exploró una serie procedimental larga para TV3 en Barcelona que combinaría investigación, psicología, vida familiar, humor, estilismo y fotografía. Las referencias funcionales fueron CSI, Mentes criminales, Castle, Crims, El cor de la ciutat y Ventdelplà. Se habló de protagonistas jóvenes sin uniforme, Núria musulmana, una secretaria sudamericana de unos sesenta años, una fábrica que necesitaba justificación dramática y un bar de confianza. Las cantidades tentativas 10, 23, 47 y 25 suman 105, por lo que no se convierten en porcentajes cerrados. No hay base para dar por realizado un análisis de 3.000–4.000 episodios. También aparecieron ficción médica, educativa y de abogados en catalán, y búsqueda de destinos y vivienda vacacional en Latinoamérica y Brasil. Son antecedentes de conversación y posibles aplicaciones, ajenos a los resultados experimentales.

### Rentabilidad y criterios de decisión

Fijada una calidad requerida, la comparación útil es por carga de trabajo equivalente. Sean \(C_0(i)\) y \(C_1(i)\) los costes completos del episodio i y B el coste de preparación que no esté ya contado. Entonces

\[
 \Delta_T=\sum_{i=1}^{T}(C_0(i)-C_1(i))-B .
\]

Si el ahorro unitario medio estable es positivo, el umbral esperado de amortización es B dividido por ese ahorro. Si los errores cambian, añadir una restricción de calidad o una función de pérdidas fijada antes del ensayo. Registrar por separado adquisición, almacenamiento, construcción de índices, selección, pruebas fallidas, ejecución, verificación, protección, transferencia y mantenimiento. No sumar consultas y segundos como si fueran la misma unidad.

[R] La estrategia de WeightLab e Interacciones registra para LXII un ahorro de 50,80 % de tokens de entrada, 42,55 % de CPU acumulada y 99,53 % de evidencia conservada en 5.076 preguntas. El ensayo generativo era de 150 preguntas con FLAN-T5-Small. No se extrapola al modelo de 7B. Otra comparación comunicada en el proyecto con 1.600 casos contrapuso 57,0 % de aciertos con prompt largo, 88,0 % con el corto, 67,6 % sin ejemplos y 57,4 % en la cascada. El coste de 31 tokens por acierto sin ejemplos habría ganado a los 51 del corto perdiendo 20,4 puntos de exactitud. Esta segunda comparación requiere su propio registro primario. No mezclar sus denominadores ni presentar esos trabajos como resultados de un sistema sin modelos neuronales.

<a id="sec-14"></a>

## Novedad, referencias y posibles familias de protección

### Candidatos que merece la pena investigar

Este apartado es una agenda de evaluación técnica, sin dictamen de patentabilidad, libertad de operación, titularidad ni vigencia de derechos. No se tramitó una solicitud en este trabajo. Los resultados son internos y no se ha establecido prioridad internacional. En el marco europeo conviene documentar el efecto técnico verificable, el mecanismo que lo causa y la comparación con alternativas. El mero hecho de ejecutar una idea en un ordenador no resuelve el examen de una invención implementada por ordenador. Ver la guía de la OEP citada al final.

| Candidato [H] | Rasgos que delimitar | Antecedentes y prueba pendiente |
|---|---|---|
| Medición agrupada con certificación residual | Sensores físicos, repertorio de consultas permitido, reutilización de testigos, parada y aislamiento de una vía | Contrastar prueba adaptativa, diagnóstico redundante y coste real de adquisición. Un algoritmo abstracto de cobertura no delimita una realización física. |
| Cancelación adaptativa ante rondas corruptas | Tratamiento de respuestas vectoriales compartidas, reposición y presupuesto residual global | Buscar diseños repetidos, juegos con mentiras y verificación tolerante a fallos. Comparar con cobertura fija en un instrumento especificado. |
| Autocalibración de un dispositivo secuencial | Señales de origen, recorridos compartidos, identificación residual y certificado de estado mínimo con cota de hardware | Confrontar expresamente los métodos W, Wp y pruebas de conformidad de máquinas. Medir accesos físicos, almacenamiento y tiempo real del controlador. |
| Auditoría ortogonal reutilizable | Incorporación de proyecciones de verificación, ruido, riesgo secuencial, patrones físicos y presupuesto de exposición | Hay antecedentes directos de compresión secuencial y estimación independiente de error. Revisar la nota de LII y sus documentos de patente. |
| Edición verificable de generadores | Registro de versiones, prueba de no regresión, ciclo de recuperación, conjunto concreto de instrucciones y medición reducida | La síntesis, las bibliotecas de programas y la generación de contraejemplos tienen antecedentes. Falta demostrar un efecto específico frente al estado de la técnica. |

Antes de decidir una divulgación, conservar cronología, archivos, contribuciones humanas, versiones del modelo de observación y comparaciones reproducibles. Para cada candidato preparar un cuadro de elementos técnicos frente a las reivindicaciones independientes, con las diferencias verificadas. Examinar por separado novedad, actividad inventiva y libertad de operación en las jurisdicciones de interés con ayuda profesional. El documento y el ZIP son material privado. Los enlaces a documentos públicos no hacen públicamente accesibles los resultados internos.

### Bibliografía comentada y enlaces primarios

Las referencias de los informes originales se mantienen en el ZIP. Esta lista orienta la revisión sin asumir que todos los trabajos planteen el mismo problema. Una cita no acredita una comparación experimental.

**Cognición, aprendizaje y motivación**

- Schultz, Dayan y Montague (1997), [A neural substrate of prediction and reward](https://pubmed.ncbi.nlm.nih.gov/9054347/). Error de predicción de recompensa y límites de la analogía con una señal de control.
- Berridge, Robinson y Aldridge (2009), [Dissecting components of reward](https://pubmed.ncbi.nlm.nih.gov/19162544/). Distinción entre placer, incentivo y aprendizaje.
- Gottlieb y colaboradores (2013), [Information-seeking, curiosity, and attention](https://pubmed.ncbi.nlm.nih.gov/24126129/). Elección de observaciones y motivación informativa.
- Littman, Sutton y Singh (2001), [Predictive representations of state](https://papers.neurips.cc/paper_files/paper/2001/file/1e4d36177d71bbb3558e43af9577d70e-Paper.pdf). Estado caracterizado por predicciones de experimentos futuros.

**Aprendizaje activo, síntesis y comprobación**

- Angluin (1987), [Learning regular sets from queries and counterexamples](https://www.sciencedirect.com/science/article/pii/0890540187900526). Distinguir consultas de pertenencia y equivalencia. Nuestra fase con profesor debe compararse con ese tipo de interfaz.
- Chow (1978), [Testing Software Design Modeled by Finite-State Machines](https://doi.org/10.1109/TSE.1978.231496). Pruebas de conformidad con un límite del tamaño de la implementación.
- Fujiwara y colaboradores (1991), [Test Selection Based on Finite State Models](https://www.site.uottawa.ca/~bochmann/Curriculum/Pub/1991%20-%20Test%20selection%20based%20on%20finite%20state%20models.pdf). Comparador prioritario para identificadores locales y reducción de baterías de prueba. Analizar la diferencia que introducen los huecos de llamadas y las observaciones de orígenes.
- Alur y Černý (2010), [Expressiveness of streaming string transducers](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.FSTTCS.2010.1). Lenguajes de transformación de palabras. La posibilidad de copiar varias veces obliga a comprobar la clase exacta antes de invocar un teorema externo.
- Solar-Lezama y colaboradores (2006), [Combinatorial Sketching for Finite Programs](https://people.csail.mit.edu/asolar/papers/Solar-LezamaTBSS06.pdf). Síntesis inductiva guiada por contraejemplos.
- Ellis y colaboradores, [DreamCoder](https://arxiv.org/abs/2006.08381). Construcción de bibliotecas y abstracciones reutilizables con una arquitectura distinta.
- [Synthesizing Formal Semantics from Executable Interpreters](https://arxiv.org/abs/2408.14668). Antecedente directo para la inducción de semántica mediante observaciones.

**Información, cobertura y límites**

- Javdani y colaboradores (2014), [Near Optimal Bayesian Active Learning for Decision Making](https://proceedings.mlr.press/v33/javdani14.html). Resolver una decisión sin identificar el mundo completo.
- Hanneke (2024), [The Star Number and Eluder Dimension](https://proceedings.mlr.press/v247/hanneke24a.html). Estructura de discrepancias y restricciones.
- Šámal, [Cubical coloring](https://arxiv.org/abs/0911.2589). Cubrimiento mediante cortes. Pelc, [Searching games with errors](https://www.sciencedirect.com/science/article/pii/S0304397501003036). Búsquedas con respuestas falsas.
- Ward, [Compressed Sensing with Cross Validation](https://arxiv.org/abs/0803.1845), y Malioutov, Sanghavi y Willsky, [Sequential Compressed Sensing](https://users.ece.utexas.edu/~sanghavi/cs_journal_final.pdf). Estimación de error y parada.
- Waudby-Smith y Ramdas (2020), [Confidence sequences for sampling without replacement](https://proceedings.neurips.cc/paper/2020/hash/e96c7de8f6390b1e6c71556e4e0a4959-Abstract.html). Validez secuencial en población finita.

**Documentación industrial y de patente**

- OEP, [Directrices de examen G-II 3.6](https://www.epo.org/en/legal/guidelines-epc/2026/g_ii_3_6.html) y [F-IV 3.9](https://www.epo.org/en/legal/guidelines-epc/2026/f_iv_3_9.html). Programas y reivindicaciones implementadas por ordenador.
- [US12066910B2](https://patents.google.com/patent/US12066910B2/en), pruebas agrupadas con aprendizaje por refuerzo. [US6167545A](https://patents.google.com/patent/US6167545A/en), programa de pruebas autoadaptativo.
- [EP1112532B1](https://patents.google.com/patent/EP1112532B1/en), validación de sensores. [EP0916119B1](https://patents.google.com/patent/EP0916119B1/en), sistema informático con redundancia modular triple.
- La revisión original ampliada se conserva en `fuentes/Interacciones_LII_Patentes.md`. Los documentos se citan como posibles antecedentes y no como pruebas de infracción, validez, exclusividad o ausencia de protección.

<a id="sec-15"></a>

## Protocolo de continuidad

### Qué hay en el ZIP

| Ruta | Uso |
|---|---|
| `COGNITION_ZERO_Traspaso_Maestro.md` | Copia idéntica al Markdown entregado por separado. |
| `INVENTARIO.md`, `MANIFIESTO.json`, `SHA256SUMS` | Mapa de carpetas, lista individual de ficheros, tamaño e integridad. La suma no certifica el contenido científico. |
| `verificar_traspaso.py` | Auditoría local del archivo y las 800 transcripciones. Comprueba también las familias de H118 y controles del verificador. |
| `originales/` | 18 ZIP de COGNITION localizados, incluidos los tres nombres de H74 que comparten bytes. Las copias no son réplicas independientes. |
| `inicios/` | h01, h65, h66, h66_zero y h74. Dos ramas H66, separadas por procedencia. |
| `rama_interpretes/` | Directorios H75, H91, H101, H108 y H116. El último incluye la nueva investigación, su informe y datos completos. |
| `ramas_paralelas/` | h82, h90, h100, h110, h118_lab/COGNITION_ZERO_H118_LAB, h120 y h130/H130. |
| `fuentes/` | Artículos internos, teoremas, índice del proyecto Interacciones, notas de teoría, estrategia, protección industrial y costes. |
| `interacciones_anexos/` | Auditoría consolidada I–LXVII con su selección de originales, historial e índices, más los paquetes LXVIII y LXIX de Leonardo. |
| `comprobaciones/` | Salidas de la auditoría y reproducción realizadas durante el traspaso. |

El archivo recoge los materiales científicos localizados de este hilo y los paquetes paralelos identificados de COGNITION, incluidos originales y árboles descomprimidos. En Interacciones se aporta el archivo consolidado de auditoría con su índice histórico, los desarrollos matemáticos relacionados y las extensiones citadas. El consolidado no contiene cada fichero voluminoso de todas las series independientes. Su índice señala los enlaces originales y los huecos de procedencia. No se incorporan pesos de modelos, credenciales, cuentas de cálculo, repositorios privados de negocio, conversaciones clínicas ni bases externas de los otros proyectos. Los enlaces privados requieren la cuenta propietaria. Los documentos no sustituyen los datos originales de ensayos no proporcionados.

### Comprobación rápida

Necesita Python 3.12 con aserciones habilitadas. Descomprimir por completo. Desde la raíz del ZIP ejecutar

```bash
python3 -B verificar_traspaso.py
```

Para aislar el certificado compacto del lote principal, sin interrogar a la caja negra ni ejecutar la simulación del objetivo, usar

```bash
cd rama_interpretes/H116
python3 -B reduced.py history 13003133
```

El lector descomprime el historial, reconstruye las respuestas de índices codificadas en base64, comprueba los identificadores, la cobertura de accesos y la salida de cada consulta. Para comparar además con la implementación del objetivo, `reduced.py audit 13003133` realiza otra verificación y reescribe el resumen correspondiente. Hacerlo en una copia.

### Repetición integral de la rama nueva

Desde la raíz se puede ejecutar

```bash
python3 -B rama_interpretes/H116/reproduce.py
```

La rutina trabaja en una carpeta temporal. Reconstruye candidatos y los compara con los JSON archivados, repite la búsqueda con y sin profesor, los dos procedimientos de cierre, los bancos de transferencia y el control de estados redundantes. Usa hasta tres procesos de lotes concurrentes. El orden de los mensajes y los tiempos varían. La prueba ejecutada durante este traspaso reprodujo exactamente los 35 resultados JSON generados por esa rutina. Los archivos históricos de diagnóstico que solo describen versiones descartadas no se regeneran con la implementación corregida.

**Lectura del código por objetivo.** En la rama nueva, empezar por `engine.py` para la semántica y `amend.py` para la edición. `worlds.py` contiene las referencias ocultas de laboratorio. `run.py` construye la primera campaña y la puerta de validación. `checker.py` compara máquinas explícitas. `feedback.py` es el control con ayuda. `inquire.py`, `isolated.py` y `finite_audit.py` forman el cierre inicial. `compact.py`, `compact_check.py` y `reduced.py` contienen la reducción posterior. `limits.py` ensaya cota falsa y clones. `cancel.py` y `protection/` protegen observaciones y almacenamiento. `rewrite.py`, `transfer.py`, `external.py`, `transfer_cases.py`, `nonlocal_rules.py`, `distant.py` y `transfer_long.py` cubren las extensiones. En `out/` se encuentran los generadores, modelos, experimentos, comparaciones y auditorías por semilla. `freeze.sha256` representa el inventario de versiones finales en desarrollo, no un registro externo de prerregistro.

**Lotes históricos.** Las instrucciones específicas están en los README, LEEME y scripts incluidos. Algunas versiones usan Node.js, C++17, NumPy, Pillow, Matplotlib, scikit-learn y datos de ejemplo distribuidos por esas bibliotecas. H118 y H130 contienen `requirements.txt`. Los tiempos C++ dependen del compilador, CPU y configuración. Las campañas de Leonardo incluyen planificadores y rutas dependientes del entorno original. No se necesitan para el verificador central. No se lanzaron trabajos HPC ni se ejecutaron scripts de terceros al verificar este paquete. Tratar como material de confianza limitada los emisores de código y modelos recibidos de fuera. El laboratorio local no constituye un aislamiento de seguridad para programas arbitrarios.

### Prioridades para la siguiente investigación

1. **Auditar la equivalencia del certificado compacto.** Comparar su coste y condiciones frente a W/Wp y métodos de caracterización de estados sobre los mismos mundos. Buscar instancias adversas, probar o refutar cotas inferiores y medir coste de síntesis de las propias preguntas. Una reducción frente a la versión interna no demuestra liderazgo.
2. **Romper el supuesto de siete estados de forma controlada.** Documentar de dónde sale la cota. Si el fabricante garantiza memoria de b bits y hay un único control finito, justificar si \(2^b\) basta para el modelo real. Si no hay límite verificable, devolver una hipótesis con las pruebas observadas y abstenerse de una garantía universal.
3. **Construir una arquitectura de extensión menos dirigida.** Congelar el anfitrión antes de recibir las tareas, registrar cada operación que aporta una persona, separar editores de verificadores y exigir un testigo de separación en la misma interfaz. Verificar no regresión y funcionamiento después de apagar y recargar.
4. **Transferencia real.** Elegir a priori origen y destino, separar por familia y fuente, y dejar que un tercero determine los casos finales. Cobrar los errores, las consultas rechazadas y los recursos de calibración. Incluir pruebas en tareas sin estructura reutilizable.
5. **Aprendizaje económico.** Comparar con una caché completa adecuada, índices rápidos y el mejor método fijo con presupuesto equivalente. Exigir calidad no inferior antes de juzgar tiempo por acierto. Repetir con múltiples cargas y publicar también las pérdidas.
6. **Interacciones fuera del simulador.** Probar sensores, averías persistentes, deriva y costes no uniformes. En procesos no estacionarios la condición de un vector fijo puede fallar. Separar detección de cambio, localización de la causa y reparación.
7. **Preguntas científicas propias.** Medir el valor de una pregunta por cuánto modifica una decisión futura y por la posibilidad de refutarla. La generación de preguntas dentro de una gramática no acredita que el agente eligiera por sí solo el propósito de investigar.
8. **Revisión independiente y protección.** Revisar hipótesis y prioridades bibliográficas con un especialista en aprendizaje activo y pruebas de conformidad. Reunir un banco industrial trazable antes de cualquier pretensión de producto.

### Texto de inicio para la conversación maestra

> Continúa COGNITION ZERO e Interacciones a partir de este Markdown y el ZIP. Identifica cada hito por rama, número y carpeta. Ejecuta primero el verificador y explica discrepancias antes de modificar el código. Mantén separados teoremas condicionales, resultados empíricos, simulaciones e hipótesis. El objetivo es que un agente simbólico modifique su generador, invente representaciones útiles, elija experimentos y se corrija sin recibir ejemplos de error preparados. Conserva la trazabilidad y exige calidad y coste completo. El punto de comparación es la semilla 13003133, 200 programas certificados con 83.712 consultas bajo una cota justificada de siete estados. La semilla 73002113 ya ha sido utilizada y no debe reutilizarse como evaluación inédita. Diseña una prueba nueva fuera del equipo. No identifiques una ampliación manual del anfitrión con una invención autónoma.

<a id="sec-16"></a>

## Apéndice de código reproducible

Los fragmentos siguientes son copias literales de los módulos del paquete. Dependen de otros archivos del ZIP. Para ejecutar, usar los archivos y los nombres originales. El manifiesto ofrece las huellas individuales. Los informes técnicos incorporados mantienen sus convenciones de notación de origen.

### engine.py

```python
"""Pure symbolic generator. Does not import test worlds, checker or discovery.
A context is a sequence of (tag, gap) lenses. The learned generator is a Mealy
program plus a sequence of active probes. Only the closed VM can execute it.
"""
import itertools

class Stop(Exception):
    pass

def execute(model,tags,values,cap=1000000):
    """Emit values in order. Only strict suffixes on the bounded work stack."""
    if len(tags)!=len(values):
        raise Stop('length')
    out=[]
    stack=[(0,0)]
    while stack:
        state,i=stack.pop()
        if state==-1:
            if len(out)>=cap:
                raise Stop('output budget')
            out.append(values[i])
        elif i<len(tags):
            for token in reversed(model[state][tags[i]]):
                stack.append((-1,i) if token=='x' else (ord(token)-65,i+1))
    return tuple(out)

def decode(g,raw):
    """Execute the mutable instruction table. Returns a clause with open links."""
    if not g['emit']:
        raise Stop('no production')
    q=0
    s=[]
    for b in raw:
        if b not in (0,1):
            raise Stop('unknown origin')
        act,q=g['emit'][q][b]
        if act not in ('x','?','-'):
            raise Stop('unknown instruction')
        if act!='-':
            s.append(act)
    row=''.join(s)
    if 'x' not in row or '??' in row:
        raise Stop('cannot parse observations')
    return row

def hand(raw):
    return ''.join('x' if i==0 else '?' for j,i in enumerate(raw) if i==0 or j==0 or raw[j-1]!=i)

def validate(g):
    if set(g)!={'emit','probes'} or len(g['emit'])>8 or len(g['probes'])>256:
        raise Stop('invalid program')
    for row in g['emit']:
        if len(row)!=2:
            raise Stop('branch count')
        for action,t in row:
            if action not in ('x','?','-') or type(t)!=int or not (0<=t<len(g['emit'])):
                raise Stop('invalid edge')
    for w in g['probes']:
        if not (1<=len(w)<=32) or any(type(i)!=int or i<0 for i in w):
            raise Stop('invalid probe')

class Session:
    def __init__(self,n,query,budget=4096):
        self.n=n
        self.query=query
        self.cache={}
        self.budget=budget
        self.work=0
        self.lenses={}
    def ask(self,w):
        w=tuple(w)
        if w not in self.cache:
            if len(self.cache)>=self.budget:
                raise Stop('query budget')
            self.cache[w]=tuple(self.query(w))
        return self.cache[w]
    def observe(self,ctx,w):
        """Project one whole observation down a path of open links."""
        key=(ctx,w)
        if key in self.lenses:
            return self.lenses[key]
        y=self.ask(tuple(a for a,k in ctx)+w)
        for marker,(_,gap) in enumerate(ctx):
            index=0
            part=[]
            for v in y:
                if v==marker:
                    index+=1
                elif index==gap:
                    part.append(v)
                elif index>gap:
                    break
            y=part
        out=tuple(z-len(ctx) for z in y)
        self.lenses[key]=out
        return out
    def synth(self,g,override=None,lazy=True):
        """Explore the residual graph. No state labels, number of states or
        expected targets are passed. Names are assigned by first encounter."""
        validate(g)
        n=self.n
        if not g['emit'] and override is None:
            # One proper subset of the old language. Empty or identity.
            if all(self.ask(w)==tuple(range(len(w))) for w in itertools.product(range(n),repeat=2)):
                return [['xA']*n]
            raise Stop('opaque argument')
        contexts=[]
        shapes={}
        witnesses=[tuple(w) for w in g['probes'] if max(w)<n]
        def component(c,a):
            if a>=n:
                return self.observe(c,witnesses[a-n])
            key=(c,a)
            if key not in shapes:
                raw=self.observe(c,(a,0))
                self.work+=len(raw)
                shapes[key]=override(raw) if override else decode(g,raw)
            return shapes[key]
        def intern(c):
            active=list(range(len(contexts)))
            for a in range(n+len(witnesses)):
                if not active and lazy:
                    break
                x=component(c,a)
                active=[i for i in active if component(contexts[i],a)==x]
            if active:
                return chr(65+active[0])
            if len(contexts)>=26:
                raise Stop('state budget')
            contexts.append(c)
            return chr(64+len(contexts))
        intern(())
        result=[]
        for c in contexts:
            row=[]
            for a in range(n):
                clause=[]
                gap=0
                for ins in component(c,a):
                    if ins=='x':
                        clause.append('x')
                        gap+=1
                    else:
                        clause.append(intern(c+((a,gap),)))
                row.append(''.join(clause))
            result.append(row)
        return result

def summarize(s):
    return dict(queries=len(s.cache),input_items=sum(map(len,s.cache)),output_items=sum(map(len,s.cache.values())),read_ops=s.work)
```

### amend.py

```python
"""Meta-search. The editable generator g is input and output.
No gold program or independent semantic checker is imported here.
"""
from itertools import product
from engine import Stop, Session, execute, summarize
from copy import deepcopy

def initial():
    return dict(emit=[],probes=[])

def machines(limit=2):
    # Minimum number of control states first. No table of hand-written edits.
    for k in range(1,limit+1):
        pool=list(product(('x','?','-'),range(k)))
        for flat in product(pool,repeat=2*k):
            if k>1 and all(t==0 for _,t in flat[:2]):
                continue
            yield [[list(v) for v in flat[i:i+2]] for i in range(0,len(flat),2)]

def replay(model,w):
    return execute(model,w,range(len(w)),cap=20000)

def trial(s,g,words):
    try:
        p=s.synth(g)
        for w in words:
            if replay(p,w)!=s.ask(w):
                return False,w
        # Older queries from the search cannot be contradicted by the winner.
        for w,y in s.cache.items():
            if replay(p,w)!=y:
                return False,w
        return True,None
    except Stop as e:
        if str(e)=='query budget':
            raise
        return False,None

def checks(s,horizon):
    return [w for k in range(1,horizon+1) for w in product(range(s.n),repeat=k)]

def alter(old,lessons,horizon=3,cap=4096):
    """Retain old lessons and attempt structural edits from the shortest
    disagreeing words. Lexicographic objective: fit all, small, few probes."""
    sessions=[Session(n,q,cap) for n,q in lessons]
    tests=[checks(s,horizon) for s in sessions]
    attempts=0
    history=[]
    def find_error(g):
        nonlocal attempts
        attempts+=1
        for i,(s,words) in enumerate(zip(sessions,tests)):
            valid,w=trial(s,g,words)
            if not valid:
                return i,w
        return None
    def report(g,event):
        return g,dict(event=event,attempts=attempts,history=history,
                      cost=[summarize(s) for s in sessions])
    g=deepcopy(old)
    error=find_error(g)
    if error is None:
        return report(g,'no change')
    # Search for a new residual observable before replacing the program.
    if g['emit']:
        for _ in range(32):
            i,w=error
            if not w:
                break
            options=[list(w[j:]) for j in range(len(w)-1,0,-1)]
            for suffix in options:
                if suffix in g['probes']:
                    continue
                p=deepcopy(g)
                p['probes'].append(suffix)
                e=find_error(p)
                if e is None or e[0]>i or (e[0]==i and e[1] and
                                         (len(e[1]),e[1])>(len(w),w)):
                    history.append(dict(lesson=i,failed=list(w),added=suffix))
                    g,error=p,e
                    break
            else:
                break
            if error is None:
                # Delete redundant tests on the acquisition set, newest first.
                for word in list(reversed(g['probes'])):
                    p=deepcopy(g)
                    p['probes'].remove(word)
                    if find_error(p) is None:
                        g=p
                return report(g,'probe edit')
    for table in machines():
        p=dict(emit=table,probes=deepcopy(old['probes']))
        if find_error(p) is None:
            return report(p,'emitter edit')
    return report(deepcopy(old),'no fitting edit')
```

### inquire.py

```python
"""No verifier, world identifiers, reference programs or counterexamples here.
Queries accept an arbitrary chosen input and return an output. A declared
upper bound on the number of hidden states is used ONLY to bound exploration.
"""
from itertools import product,combinations
from engine import Session,Stop,summarize,decode
from copy import deepcopy

def access(p):
    reps=[()]
    edges=[]
    for i,c in enumerate(reps):
        for a,row in enumerate(p[i]):
            k=0
            for y in row:
                if y=='x':
                    k+=1
                else:
                    to=ord(y)-65
                    child=c+((a,k),)
                    if to==len(reps):
                        reps.append(child)
                    else:
                        edges.append((child,reps[to]))
    if len(reps)!=len(p):
        raise Stop('unreachable')
    return reps,edges

def basis(s,reps,E,extra):
    """Minimum subset of added observables separating representatives.
    Fixed root tests are retained. The universe consists of unresolved pairs."""
    pending=[(c,d) for c,d in combinations(reps,2)
             if all(s.observe(c,w)==s.observe(d,w) for w in E)]
    if not pending:
        return []
    choices=[]
    for w in extra:
        mask=sum(1<<j for j,(c,d) in enumerate(pending) if s.observe(c,w)!=s.observe(d,w))
        if mask:
            choices.append((w,mask))
    options={0:[]}
    for w,mask in choices:
        for old,selected in list(options.items()):
            v=old|mask
            if v not in options or len(selected)+1<len(options[v]):
                options[v]=selected+[w]
    wanted=(1<<len(pending))-1
    if wanted not in options:
        raise Stop('indistinguishable representatives')
    return options[wanted]

def find_difference(s,reps,edges,bound,E):
    """Generate an experiment by trying to refute one tentative state merge."""
    for depth in range(bound-len(reps)+1):
        for prefix in product(range(s.n),repeat=depth):
            for e in E:
                w=prefix+e
                for c,d in edges:
                    left=s.observe(c,w)
                    right=s.observe(d,w)
                    if left!=right:
                        return dict(left=c,right=d,probe=w,depth=depth,
                            left_head=left[:16],right_head=right[:16],
                            left_size=len(left),right_size=len(right))
    return None

def learn(g,n,query,bound=7,budget=60000,trim=True):
    """An autonomous episode. All counterexamples arise from s.ask."""
    s=Session(n,query,budget)
    active=deepcopy(g)
    active['probes']=[w for w in active['probes'] if max(w)<n]
    trace=[]
    mandatory=[(a,0) for a in range(n)]
    p=None
    why='bound'
    try:
        for step in range(bound+1):
            p=s.synth(active)
            if len(p)>bound:
                raise Stop('violated bound')
            reps,edges=access(p)
            extra=[tuple(w) for w in active['probes']]
            if trim:
                extra=basis(s,reps,mandatory,extra)
            hit=find_difference(s,reps,edges,bound,mandatory+extra)
            if hit is None:
                # The certificate also needs each representative signature.
                # A context may have only its spanning-tree incoming edge.
                for c in reps:
                    for w in mandatory+extra:
                        s.observe(c,w)
                return dict(model=p,status='closed',probes=extra,trace=trace,
                    edits=step,states=len(p),bound=bound,**summarize(s)),s.cache
            hit['states']=len(p)
            hit['queries']=len(s.cache)
            trace.append(hit)
            w=list(hit['probe'])
            if w in active['probes']:
                raise Stop('no progress')
            active['probes'].append(w)
    except Stop as e:
        why=str(e)
    return dict(model=p,status='abstain',reason=why,trace=trace,edits=len(trace),
                states=len(p or []),bound=bound,**summarize(s)),s.cache
```

### compact.py

```python
"""Generate distinguishing experiments from the current hypothesis, induced
residuals and a ceiling. No gold program, equivalence teacher or task type."""
from itertools import product,combinations
from functools import lru_cache
from engine import Stop,Session,execute
from inquire import access
from copy import deepcopy

class PrefixSession(Session):
    def __init__(self,n,query,budget,use=True):
        super().__init__(n,query,budget)
        self.cover={}
        self.use=use
        self.direct={}
    def ask(self,w):
        w=tuple(w)
        if w in self.cache:
            return self.cache[w]
        if self.use and w in self.cover:
            y=self.direct[self.cover[w]]
            self.cache[w]=tuple(v for v in y if v<len(w))
        else:
            if len(self.direct)>=self.budget:
                raise Stop('budget')
            self.direct[w]=self.cache[w]=tuple(self.query(w))
            for k in range(1,len(w)):
                self.cover.setdefault(w[:k],w)
        return self.cache[w]

def endpoints(row):
    gap=0
    for ch in row:
        if ch=='x':
            gap+=1
        else:
            yield gap,ord(ch)-65

def output(model,w,q=0):
    # Same interpreter but with the root chosen for testing a residual.
    if q==0:
        return execute(model,w,range(len(w)))
    return emit_from(model,w,q)

def emit_from(p,w,q):
    y=[]
    def visit(i,b):
        if i<len(w):
            for token in p[b][w[i]]:
                if token=='x':
                    y.append(i)
                else:
                    visit(i+1,ord(token)-65)
    visit(0,q)
    return tuple(y)

def refine(s,p,reps,w):
    # Find the first false state identification along a failed path.
    q=0
    while len(w)>1:
        a,t=w[0],w[1:]
        for gap,r in endpoints(p[q][a]):
            child=reps[q]+((a,gap),)
            y=s.observe(child,t)
            if y!=output(p,t,r):
                z=s.observe(reps[r],t)
                if z!=y:
                    return next(t[:k] for k in range(1,len(t)+1) if tuple(v for v in y if v<k)!=tuple(v for v in z if v<k))
                q=r
                w=t
                break
        else:
            raise Stop('no consistent child')
    raise Stop('bad local rule')

def suite(p,extra,mode='new'):
    """Synthesize experiments distinguishing each pair, in model space.
    Reuse a single test for many pairs where possible. No minimum asserted."""
    n=len(p[0]); m=len(p)
    if mode=='all':
        words=list(dict.fromkeys([(a,0) for a in range(n)]+extra))
        return [words for q in p]
    if m==1:
        return [[(0,)]]
    pairs=list(combinations(range(m),2))
    universe=(1<<len(pairs))-1
    bank={}
    for length in range(1,5):
        seq=list(product(range(n),repeat=length))
        if length==4:
            seq.extend(w for w in extra if len(w)>4)
        for w in seq:
            y=[output(p,w,q) for q in range(m)]
            mask=sum(1<<j for j,(a,b) in enumerate(pairs) if y[a]!=y[b])
            if mask:
                score=(len(w),sum(map(len,y)),w)
                if mask not in bank or bank[mask]>score:
                    bank[mask]=score
        if universe in bank:
            return [[bank[universe][-1]] for _ in range(m)]
    ids=[set() for _ in p]
    todo=universe
    while todo:
        mask=min(bank,key=lambda b:(-(b&todo).bit_count(),bank[b]))
        if not (mask&todo):
            raise Stop('model not yet separated')
        for j,(a,b) in enumerate(pairs):
            if (todo&mask)>>j&1:
                for q in (a,b):
                    ids[q].add(bank[mask][-1])
        todo&=~mask
    return [sorted(v) for v in ids]

def agenda(p,reps,edges,ids,extra_depth):
    """Deduplicate by tag word. One measurement sees all same-tag paths."""
    words=set()
    n=len(p[0])
    def need(u,q,interior):
        words.update(u+tuple(e) for e in ids[q])
        if interior:
            for a,row in enumerate(p[q]):
                if not any(t!='x' for t in row):
                    words.add(u+(a,0))
    def tags(path):
        return tuple(a for a,k in path)
    for q,r in enumerate(reps):
        need(tags(r),q,True)
    transitions=[[(a,b) for a,row in enumerate(state) for b in sorted({b for k,b in endpoints(row)})] for state in p]
    level={(tags(c),reps.index(r)) for c,r in edges}
    for depth in range(extra_depth+1):
        for u,q in level:
            need(u,q,depth<extra_depth)
        if depth<extra_depth:
            level={(u+(a,),b) for u,q in level for a,b in transitions[q]}
            if len(level)>120000:
                raise Stop('agenda budget')
    return words

def maximal(words):
    # In lexical order every nonmaximal word is immediately before an extension.
    ordered=sorted(words)
    return [w for i,w in enumerate(ordered) if i+1==len(ordered) or not ordered[i+1][:len(w)]==w]


def excursions(n,bound):
    """Cover overlapping tag blocks on a single predicted linear walk. This
    challenges a conjecture only. No completeness follows from substring cover."""
    k=max(1,min(bound-1,6))
    if n**k>1024:
        return
    a=[0]*(n*k+1)
    cyclic=[]
    def visit(t,p):
        if t>k:
            if k%p==0:
                cyclic.extend(a[1:p+1])
        else:
            a[t]=a[t-p]
            visit(t+1,p)
            for x in range(a[t-p]+1,n):
                a[t]=x
                visit(t+1,t)
    visit(1,1)
    long=cyclic+cyclic[:k]
    for i in range(0,len(cyclic),12):
        yield tuple(long[i:i+12+k])

def optimize(g,n,query,bound=7,budget=60000,prefix=True,mode='new',guesses=False,walk=False):
    """bound only sets the depth of the final proof. The constructor never
    receives the hidden size and starts from one reachable residual."""
    s=PrefixSession(n,query,budget,prefix)
    active=deepcopy(g)
    log=[]
    p=None
    ids=[]
    try:
        for i in range(26):
            p=s.synth(active)
            m=len(p)
            if m>bound:
                raise Stop('ceiling contradicted')
            reps,edges=access(p)
            # Check all experiments already paid for, before spending any more.
            failure=next((w for w,y in s.direct.items() if output(p,w)!=y),None)
            if failure is None and walk and m==1 and bound>2 and all(sum(x!='x' for x in raw)==1 for raw in p[0]):
                # Abort this optional route if an output expansion exceeds the
                # query interface. Use only lengths with bounded accepted output.
                for word in excursions(n,bound):
                    if s.ask(word)!=output(p,word):
                        failure=word
                        break
            if failure is None:
                ids=suite(p,[tuple(w) for w in active['probes']],mode)
                depth=bound-m
                # A shallow pass is an experiment for change, never a proof.
                # If used it is charged. The second pass is the complete closure.
                for d in ([min(2,depth),depth] if guesses and depth>2 else [depth]):
                    words=agenda(p,reps,edges,ids,d)
                    plan=maximal(words) if prefix else sorted(words)
                    for w in plan:
                        if s.ask(w)!=output(p,w):
                            failure=w
                            break
                    if failure:
                        break
            if failure is None:
                break
            suffix=refine(s,p,reps,failure)
            if list(suffix) in active['probes']:
                raise Stop('no new experiment')
            active['probes'].append(list(suffix))
            log.append(dict(m=m,own_input=failure,insert=suffix,queries=len(s.direct)))
        else:
            raise Stop('revision limit')
        status='ready'
    except Stop as e:
        status=str(e)
    return dict(model=p,status=status,ids=ids,trace=log,states=len(p or []),
                probes=active['probes'],queries=len(s.direct),inputs=sum(map(len,s.direct)),
                outputs=sum(map(len,s.direct.values()))),s.direct
```

### compact_check.py

```python
"""Conditional finite-state certificate using local distinguishing suffixes.

No target program, producer, search engine or oracle. See COTA.md. Validation
includes *all* supplied responses, even if a smaller transcript would suffice.
"""
from bisect import bisect_left

if __package__:
    from .finite_audit import _access, _matches, _program_size, _project
else:
    from finite_audit import _access, _matches, _program_size, _project


def check(program, bound, ids, transcript):
    """True certifies agreement given a faithful transcript and the state bound.

    ids[q] is a nonempty collection of nonempty distinguishing tag words for
    state q. transcript maps tag tuples to origin tuples. Prefixes are implicit.
    False includes malformed, incomplete or inconsistent evidence.
    """
    n = _program_size(program)
    if not n or type(bound) is not int or len(program) > bound:
        return False
    if not isinstance(transcript, dict) or not isinstance(ids, (list, tuple)):
        return False
    m = len(program)
    if len(ids) != m:
        return False
    reps, back = _access(program)
    if len(reps) != m:
        return False

    def valid(word):
        return len(word) <= 1_000_000 and all(
            type(a) is int and 0 <= a < n for a in word)

    experiments = []
    for row in ids:
        if not isinstance(row, (list, tuple)) or not row:
            return False
        if not all(isinstance(t, (list, tuple)) and t and valid(t) for t in row):
            return False
        experiments.append({tuple(t) for t in row})

    for word, answer in transcript.items():
        if not isinstance(word, tuple) or not valid(word):
            return False
        if not isinstance(answer, (list, tuple)):
            return False
        if not (_matches(program, word, answer) if word else not answer):
            return False
    keys = sorted(transcript)

    def witness(word):
        # Keys extending a prefix occupy one lexicographic interval. The
        # first possible key suffices because every full answer was checked.
        i = bisect_left(keys, word)
        if i < len(keys) and keys[i][:len(word)] == word:
            return keys[i]
        return None

    def tags(path):
        return tuple(a for a, _ in path)

    children = [[{ord(c)-65 for c in rule if c != 'x'} for rule in row]
                for row in program]

    # Project identifiers at the first access to each candidate state.
    # Measured words may be longer than the actual tests.
    signatures = []
    for q in range(m):
        path = reps[q]
        prefix = tags(path)
        sig = {}
        for t in experiments[q]:
            w = prefix + t
            key = witness(w)
            if key is None:
                return False
            raw = transcript[key]
            if key != w:
                raw = tuple(i for i in raw if i < len(w))
            sig[t] = _project(raw, path)
            if not sig[t]:
                return False
        for other in signatures:
            if not any(sig[t] != other[t] for t in sig.keys() & other.keys()):
                return False
        signatures.append(sig)
        for a, dests in enumerate(children[q]):
            if not dests and witness(prefix + (a, 0)) is None:
                return False

    # Tree edges already lead to representatives. Other edges start a
    # possibly longer walk. Equal tag prefixes and identical terminal states
    # share tests even if they were reached through different output gaps.
    index = {path: q for q, path in reps.items()}
    front = {(tags(path), index[dest]) for path, dest in back}
    remaining = bound - m
    while front:
        following = set()
        for prefix, q in front:
            for t in experiments[q]:
                if witness(prefix + t) is None:
                    return False
            if remaining:
                for a, dests in enumerate(children[q]):
                    if not dests and witness(prefix + (a, 0)) is None:
                        return False
                    for child in dests:
                        following.add((prefix + (a,), child))
        front = following
        remaining -= 1
    return True


if __name__ == '__main__':
    # xA copies every position. The one long answer covers all prefixes.
    identity = [['xA']]
    one = [[(0,)]]
    short = {(0, 0): (0, 1)}
    assert check(identity, 1, one, short)
    assert not check(identity, 2, one, short)
    assert check(identity, 2, one, {(0, 0, 0): (0, 1, 2)})
    assert not check(identity, 1, one, {(0, 0): (1, 0)})
    assert not check(identity, 1, one, {(0, 0): (0, 1), (0,): (0, 0)})
    assert not check([['x']], 1, one, {(0,): (0,)})
    assert check([['x']], 1, one, {(0, 0): (0,)})
    assert not check([['xB'], ['xB']], 2, one*2, short)
    assert not check([['x'], ['xx']], 2, one*2, short)
    # Two equal calls in distinct gaps, the second is a non-tree edge.
    branch = [['xBxB'], ['xx']]
    trace = {(0, 0, 0): (0, 1, 1, 0, 1, 1)}
    two = [[(0, 0)], [[0, 0]]]
    assert check(branch, 2, two, trace)
    assert not check(branch, 2, one*2, trace)  # both emit xx on length 1
    assert not check(branch, 2, one+two[1:], trace)  # no common identifier
    assert not check(branch, 2, two, {(0, 0, 0): (0, 1, 1, 0, 1)})
    assert not check(branch, 1, two, trace)
    assert not check([['AAx']], 1, one, short)
    assert not check(identity, 1, [[]], short)
    print('compact_check: 16 checks passed')
```

### cancel.py

```python
"""Protección de secuencias de orígenes mediante cancelación de registros.

La simulación inyecta errores. La función decoder admite datos externos
y no requiere conocer la posición ni el número real de errores.
"""
from random import Random


def decoder(read, f=2):
    """Certificar cada palabra distinta con un único presupuesto global f."""
    if type(f) is not int or f < 0:
        raise ValueError('f debe ser un entero no negativo')
    left = f
    cache = {}
    stats = dict(calls=0, logical=0, repairs=0, fixed=0, injected=0)

    def physical(w):
        stats['calls'] += 1
        return tuple(read(w))

    def ask(w):
        nonlocal left
        w = tuple(w)
        if w in cache:
            return cache[w]
        stats['logical'] += 1
        stats['fixed'] += 2*f + 1
        records = [physical(w) for _ in range(left+1)]
        while True:
            # La igualdad se comprueba sobre la secuencia completa de orígenes.
            j = next((i for i in range(1,len(records))
                      if records[i] != records[0]), None)
            if j is None:
                cache[w] = records[0]
                return records[0]
            if left <= 0:
                raise ValueError('Presupuesto de errores agotado')
            records.pop(j)
            records.pop(0)
            left -= 1
            stats['repairs'] += 1
            records.append(physical(w))
    ask.stats = stats
    return ask


def wrap(query, f=2, seed=1):
    """Simular f errores efectivos si hay alguna consulta. Una tupla por lectura."""
    if type(f) is not int or f < 0:
        raise ValueError('f debe ser un entero no negativo')
    rng = Random(seed)
    # La k-ésima alteración llega antes de que pueda agotarse el primer
    # episodio de lectura. Todas las alteraciones de una palabra coinciden.
    damaged = set(rng.sample(range(2*f), f))
    seen = 0

    def read(w):
        nonlocal seen
        y = tuple(query(w))
        bad = seen in damaged
        seen += 1
        if bad:
            ask.stats['injected'] += 1
            if len(w) > 1 and y:
                return ((y[0]+1) % len(w),) + y[1:]
            return y + (0,)
        return y

    ask = decoder(read, f)
    return ask


def _verify():
    """Pruebas deterministas con múltiples ubicaciones y respuestas falsas."""
    from itertools import combinations, product
    from collections import Counter
    counts = Counter()

    def truth(w):
        return tuple(reversed(range(len(w))))

    for f in range(5):
        for seed in range(30):
            ask = wrap(truth, f, seed)
            for w in [(), (2,), (1,0,1), (2,), tuple(range(2048))]:
                assert ask(w) == truth(w)
            assert ask.stats == dict(calls=4+2*f, logical=4, injected=f,
                                     repairs=f, fixed=4*(2*f+1))
            counts['wrap_runs'] += 1

    # Tras cada palabra se elige la siguiente según la respuesta devuelta.
    # Los patrones que ubican un fallo tras la parada se omiten.
    for f in range(4):
        L = 3
        for k in range(f+1):
            for positions in combinations(range((f+1)*L + f), k):
                for types in product((0,1), repeat=k):
                    changes = dict(zip(positions,types))
                    log = []
                    def read(w):
                        x = truth(w)
                        fault = changes.get(len(log))
                        log.append(w)
                        return x if fault is None else (x[1:]+x[:1] if fault else x+(0,))
                    ask = decoder(read, f)
                    a=(1,2)
                    b=(0,)+ask(a)
                    c=(1,)+ask(b)
                    assert ask(c)==truth(c)
                    assert ask(a)==truth(a) and ask(b)==truth(b)
                    assert ask.stats['logical']==L
                    assert ask.stats['calls']==len(log)<=(f+1)*L+f
                    assert ask.stats['repairs']<=f
                    if positions and max(positions)>=len(log):
                        continue
                    counts['traces'] += 1
                    if any(log[p]!=a for p in positions):
                        counts['late_fault'] += 1
                    if any(p>=f+1 and log[p]==a for p in positions):
                        counts['first_word_repair_fault'] += 1
                    if len(log)==(f+1)*L+f:
                        counts['bound_attained'] += 1
    assert counts['first_word_repair_fault'] and counts['late_fault']
    return dict(counts)


if __name__ == '__main__':
    print(_verify())
```

### reduced.py

```python
"""Reproducible, compressed transcripts. A separate command audits them."""
from base64 import b64encode,b64decode
from collections import Counter
import gzip,sys,json
from time import process_time
from isolated import loadbatch,bootstrap,source
from compact import optimize
from run import save,OUT,pack

def freeze(seed):
    g,_=bootstrap()
    compare=loadbatch(seed)
    start=process_time()
    with gzip.GzipFile(filename=str(OUT/f'transcript_{seed}.jsonl.gz'),mode='wb',mtime=0,compresslevel=5) as z:
        for label,i,p in compare:
            r,h=optimize(g,*source(p),walk=True)
            data=[[list(w),b64encode(bytes(y)).decode()] for w,y in h.items()]
            z.write((pack(dict(family=label,index=i,proposal=r,evidence=data))+'\n').encode())
            if i==39:print('ready',seed,label,flush=True)
    print('generation CPU, s',round(process_time()-start,4),flush=True)

def read(seed):
    with gzip.open(OUT/f'transcript_{seed}.jsonl.gz','rt') as z:
        for line in z:
            r=json.loads(line)
            yield r['family'],r['index'],r['proposal'],{tuple(w):tuple(b64decode(y)) for w,y in r['evidence']}

def history_only(seed):
    from compact_check import check
    count=0
    for f,i,r,h in read(seed):
        assert check(r['model'],7,r['ids'],h),(f,i)
        count+=1
    print(seed,'pure transcripts',count)

def minimum(p):
    # Independent minimization on the reference, after the estimates are saved.
    alive={0}; pending=[0]
    for q in pending:
        for w in p[q]:
            for v in w:
                if v!='x' and ord(v)-65 not in alive:
                    alive.add(ord(v)-65)
                    pending.append(ord(v)-65)
    labels=[0]*len(p)
    while True:
        names={}
        nxt=[]
        for row in p:
            pattern=tuple(tuple(-1 if k=='x' else labels[ord(k)-65] for k in rule) for rule in row)
            nxt.append(names.setdefault(pattern,len(names)))
        if nxt==labels:
            return len({labels[q] for q in alive})
        labels=nxt

def audit(seed):
    from compact_check import check
    from checker import certificate
    from cancel import decoder
    totals=Counter();groups={};sizes=Counter();items=[]
    start=process_time()
    for (a,j,p),(f,i,r,h) in zip(loadbatch(seed),read(seed),strict=True):
        assert (a,j)==(f,i) and r['status']=='ready'
        assert (len(h),sum(map(len,h)),sum(map(len,h.values())))==(r['queries'],r['inputs'],r['outputs'])
        # Check the data against the actual black box AFTER the tape was locked.
        oracle=source(p)[1]
        assert all(oracle(w)==y for w,y in h.items())
        ok=check(r['model'],7,r['ids'],h)
        proof=certificate(r['model'],p)
        true_size=minimum(p)
        assert ok and proof['ok'] and true_size==r['states']
        sizes[true_size]+=1
        # Last possible initial read and a replacement read of the final
        # experiment are both corrupted. Count a worst-case replay.
        logical=len(h)
        def faulty(w):
            y=h[w]
            return y+(0,) if guarded.stats['calls'] in (3*logical,3*logical+1) else y
        guarded=decoder(faulty,2)
        assert all(guarded(w)==y for w,y in h.items())
        assert guarded.stats['calls']==3*logical+2
        # A corruption is caught if a claimed observation is tampered with.
        tampered=h.copy()
        first=next(iter(h))
        tampered[first]=tampered[first]+(0,)
        assert not check(r['model'],7,r['ids'],tampered)
        stats=dict(certified=int(ok),exact=int(proof['ok']),size=int(r['states']==true_size),
            queries=logical,inputs=r['inputs'],outputs=r['outputs'],edits=len(r['trace']),
            corrected=int(bool(r['trace'])),faulty_calls=guarded.stats['calls'],
            nonadaptive=guarded.stats['fixed'])
        totals.update(stats)
        groups.setdefault(f,Counter()).update(stats)
        items.append(dict(family=f,index=i,minimum=true_size,proof=proof,**stats))
    print(seed,totals,sizes,'audit CPU',round(process_time()-start,4),flush=True)
    save(f'reduced_{seed}.json',dict(totals=totals,groups=groups,sizes=sizes,results=items))

if __name__=='__main__':
    mode,seed=sys.argv[1:]
    {'freeze':freeze,'audit':audit,'history':history_only}[mode](int(seed))
```

### reproduce.py

```python
"""Reproduce the full H116 branch in an isolated copy. No network."""
from pathlib import Path
import sys,subprocess,tempfile,shutil,json
def main():
    if not __debug__:
        raise RuntimeError('Usar Python sin -O')
    base=Path(__file__).parent.resolve()
    with tempfile.TemporaryDirectory() as tmp:
        folder=Path(tmp)/'H116'
        shutil.copytree(base,folder,ignore=shutil.ignore_patterns('out','__pycache__','*.log'))
        def call(*args):
            print('Ejecutando',*args,flush=True)
            subprocess.run([sys.executable,'-B',*map(str,args)],cwd=folder,check=True)
        for script in ('checker','compact_check','finite_audit','cancel','separation',
                       'protection/test_audit','run','feedback','transfer','distant','limits'):
            call(script+'.py')
        def batch(seed):
            for script,commands in [('isolated.py',['acquire','audit']),('reduced.py',['freeze','audit','history'])]:
                for cmd in commands:
                    call(script,cmd,seed)
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(max_workers=3) as pool:
            list(pool.map(batch,(800000,3235101,13003133,73002113)))
        checked=0
        for file in sorted((folder/'out').glob('*.json')):
            orig=base/'out'/file.name
            assert json.loads(orig.read_text())==json.loads(file.read_text()),file.name
            checked+=1
        print('Resultados JSON idénticos',checked)
if __name__=='__main__':main()
```

