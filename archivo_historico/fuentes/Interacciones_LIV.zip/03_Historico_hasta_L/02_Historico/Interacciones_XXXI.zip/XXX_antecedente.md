# Interacciones XXX · Decidir, verificar y aislar averías

21 de diciembre de 2026 · Informe privado para evaluación técnica y comercial

## Qué vender hoy

Ofrecer un diagnóstico retrospectivo de coste para un banco de prueba. El cliente entrega registros completos, costes marginales, tiempos, límites de paralelismo, orden de disponibilidad de indicadores y definición de defecto. Entregamos una reproducción del proceso, políticas rivales, lista de pruebas evitables con justificación, escenarios de fallo e informe de viabilidad. El software se ejecuta en paralelo, sin intervenir en la aceptación real. Oferta inicial propuesta de 5.000 a 15.000 euros por una línea durante dos a cuatro semanas, condicionada al acceso a datos y a un presupuesto técnico. Es una propuesta comercial propia, sin evidencia de disposición a pagar.

Priorizar equipos que ya dispongan de un indicador conjunto fiable, por ejemplo un banco electrónico que pueda señalar en una sola operación si algún canal de un conjunto está fuera de tolerancia. Si entrega directamente las direcciones de todos los defectos, comparar primero con esa interfaz. Si obtener el indicador exige leer todos los canales, se pierde el fundamento del ahorro de adquisición. Si solo existe un umbral sobre la media, una anomalía puede quedar oculta. Rechazar esos pilotos para localización exacta salvo validación de una medición distinta.

## Resultado matemático de ventanas

Con n posiciones binarias, ancho w y umbral k pedimos todas las ventanas consecutivas. Sea G el peor exceso de consultas de la política de la derecha respecto al certificado mínimo retrospectivo, y R el menor exceso máximo entre todos los árboles deterministas exactos. Siempre R≤G. En XXVIII se probaron los extremos k=1,w para todo w y n. Para 1<k<w, escribir n−w=q(w+1)+r, con 0≤r≤w, y d=max(w−k,k−1).

**Resultado asistido por ordenador.** Para todo n≥w, 3≤w≤10 y todo umbral intermedio,

G = d(1+q) + min(d,max(0,r−2)).

Esto demuestra una cota alcanzable, no la igualdad R=G. La afirmación para w arbitrario sigue abierta. Los 560 juegos exactos anteriores contrastan R y G hasta n=15 con simetría en los dos últimos tamaños.

### Prueba y verificador

Por complemento basta k≤(w+1)/2. Al entrar en cada ventana se conserva la terna de máscaras de sus valores reales, lecturas ya realizadas y testigos elegidos por el certificado retrospectivo. El vector A_n guarda para cada terna el máximo exceso acumulado antes de resolver la última ventana entre prefijos de longitud n que conducen a ella. Al inicio se admiten todas las cadenas de w bits, sin consultas ni testigos. El valor real sirve solo para simular la respuesta. El algoritmo lee de derecha a izquierda hasta decidir. Contar hasta el número de testigos correctos del signo final produce la misma secuencia, porque el signo contrario nunca puede alcanzar su umbral. El certificado toma los testigos adecuados más a la derecha que falten, por el intercambio demostrado en informe.md.

Se suman las consultas y se restan los nuevos testigos. Después se descarta la posición izquierda y se introduce un bit arbitrario a la derecha. Si coinciden estados se retiene el máximo, dado que toda continuación tiene el mismo coste incremental. Ninguna decisión futura puede depender de una posición descartada. Por inducción, el máximo tras resolver la ventana es G. La transición T es idéntica en cada paso y T(A+d)=T(A)+d para cualquier traslación constante de los valores alcanzables.

cycle.cpp compara exactamente, clave por clave, dos vectores a distancia w+1. En los 20 pares no simétricos se encontró A_(t+w+1)=A_t+d, incluido el mismo soporte. El código verifica también los valores de G desde w hasta t+w. La igualdad se propaga por inducción a toda longitud posterior. La fórmula propuesta tiene el mismo incremento y periodo. No se usa un ajuste de curvas ni una comparación de huellas. cycle.csv incluye las filas ordinarias n,w,k,G,fórmula,estados y las filas cycle,n,w,k,d,estados que marcan la repetición final. Esta prueba es finita para los anchos comprobados. No se conoce una cota de cierre uniforme para el resto.

## Detección frente a un sensor persistentemente defectuoso

Supuestos explícitos. Tres vías A, B y C pueden evaluar exactamente el mismo OR sobre cualquier subconjunto de las 128 posiciones de un bloque estable. Como máximo una vía puede responder arbitrariamente. Las otras dos son exactas. No se precisa independencia estadística. Es imprescindible excluir errores comunes. El ensayo no combina este modelo con el ruido aleatorio de XXIX.

A reconstruye el conjunto candidato P. B pregunta por el conjunto de todos los negativos candidatos si no está vacío y por separado por cada positivo candidato. Si B concuerda, al menos una de A y B es sana. Si es A, P es correcto. Si es B, la comprobación elimina cualquier falso positivo o negativo. Si B discrepa, C está sana, dado que dos vías sanas no discreparían sobre una reconstrucción exacta. C responde solo la consulta disputada. Si respalda P se aísla B y se acepta P. Si respalda B se aísla A y se reconstruye usando B. El procedimiento también funciona si A nunca consultó específicamente el grupo disputado.

La verificación limpia de B cuesta |P| más una lectura si queda algún negativo. Es mínima condicionada a este protocolo de dos vías en la rama concordante. Si A fuese arbitraria, B debe poder distinguir la eliminación de cada positivo y la adición de cualquier negativo. Una prueba solo puede aislar a un positivo y hace falta al menos una prueba negativa si queda algún negativo. Esta minimalidad no se extiende a todo protocolo imaginable.

triples.py revalida cada bloque desde cero. gains.py mantiene el diagnóstico durante cada fuente y reutiliza consultas idénticas. Tras identificar la vía sana se usa solo esa vía en los bloques siguientes. Esto exige que en toda la fuente como máximo una misma vía sea defectuosa. Si pueden aparecer averías nuevas se requiere renovar la verificación. Una vía que no responde, datos que cambian o pruebas destructivas requieren otro diseño.

## Experimentos reproducidos

Mismos 6.413 bloques de XXIX, 820.864 posiciones y 23.654 positivos. Los primeros 975 bloques son de diez fuentes y los restantes proceden de dos imágenes y dos mallas de elevación. Ventanas y localización completa son tareas distintas. Los indicadores y el tiempo del controlador no se facturan en el modelo. El selector utiliza el historial de costes de los 27 planes sobre bloques reconstruidos anteriormente, con memoria de consultas idénticas por bloque. Los costes rivales se calculan a partir de las etiquetas completas una vez recuperadas. En el ensayo se usa la tabla de verdad para reproducir los costes. No hay validación por terceros. Se reutilizan las muestras de XXIX.

| Ensayo sin fallos | Diez fuentes | Cuatro adicionales | Total |
|---|---:|---:|---:|
| Individual | 124.800 | 696.064 | 820.864 |
| XXIX | 15.959 | 44.616 | 60.575 |
| XXX sin redundancia | 15.953 | 44.022 | 59.975 |
| XXX comprobado por segunda vía | 20.634 | 69.404 | 90.038 |
| Dos vías por consulta y tercera en desacuerdo | 31.906 | 88.044 | 119.950 |

El mejor plan fijo global entre los 27, elegido a posteriori, empleó 62.305 consultas. La selección retrospectiva por bloque habría usado 53.830. XXX ahorra el 3,74 % frente al fijo global y el 0,99 % frente a XXIX. Con dos vías sanas concordantes, la verificación de XXX ahorra un 24,94 % frente a la doble lectura. Se compara número de consultas. La reducción del 92,69 % frente al barrido sin redundancia no equivale a ahorro monetario. Ya en XXIX una interfaz nativa de datos dispersos venció al método binario.

### Fallos inyectados

Por cada bloque se ensayan cuatro modelos en cada una de las tres vías. Se oculta el primer positivo, se responde siempre cero, siempre uno o se invierte la respuesta. Los 76.956 escenarios bloque-fallo recuperan exactamente las etiquetas en cada versión. No son fallos físicos observados ni muestras independientes. En la tercera vía, si A y B concuerdan, el defecto queda latente porque no se consulta C.

| Escenario persistente por fuente | XXX con aislamiento | Doble lectura, arbitraje y aislamiento |
|---|---:|---:|
| A oculta el primer positivo | 61.590 | 61.367 |
| A siempre positiva | 63.573 | 60.022 |
| B oculta el primer positivo | 60.999 | 61.367 |
| C invertida, A y B sanas | 90.038 | 119.950 |

En el control donde A y B ocultan conjuntamente el primer positivo, los 1.673 bloques con positivos pierden uno cada uno. Sin una segunda vía sensible al defecto, la garantía es imposible. Aislar una vía evita también un problema de coste grave. Si A responde siempre uno y se reinicia la evaluación en cada bloque, la versión anterior sin aislamiento acumulaba 1.294.752 consultas.

## Competencia y propiedad industrial

NI OptimalPlus ofrece reducción adaptativa de tiempo de prueba. Advantest ACS y Teradyne Archimedes integran analítica en equipos de prueba. Keysight PathWave es una plataforma de automatización adyacente. No se ejecutó software propietario. No hay evidencia de superioridad comercial.

Ingresos de referencia, de distinto perímetro y ejercicio. Las ventas de Test & Measurement de Emerson fueron 1.732 millones de USD en 2026. Teradyne registró 3.190 millones de USD en 2025, Keysight 7.160 millones de USD en 2026 y Advantest 1.128.610 millones de yenes en el ejercicio cerrado en marzo de 2026. No son ventas de algoritmos ni una estimación del mercado accesible.

La aportación académica candidata es la prueba por periodicidad de los estados completos y la evaluación del coste de certificados cruzados. La búsqueda dirigida no establece novedad. Los antecedentes incluyen US12066910B2, EP1112532B1, EP0916119B1 y US6167545A. Conviene comparar las reivindicaciones de una realización instrumental concreta, estudiar sus familias, vigencia y países, y decidir sobre depósito antes de la divulgación. No se ha presentado solicitud ni realizado análisis de libertad de operación.

Fuentes de consulta

- https://www.ni.com/en/shop/services/education-services/customer-education-courses/exploring-optimalplus-adaptive-test-time-reduction-solution-course-overview.html
- https://ir.emerson.com/sec-filings/all-sec-filings/content/0000032604-26-000054/0000032604-26-000054.pdf
- https://www.advantest.com/en/news/2026/a81o6o0000000hgw-att/E_FR_FY2025_FN.pdf
- https://www.teradyne.com/2023/08/17/real-time-analytics/
- https://investors.teradyne.com/sec-filings/all-sec-filings/content/0001193125-26-059002/ter-20251231.htm
- https://investor.keysight.com/investor-news-and-events/financial-press-releases/press-release-details/2026/Keysight-Technologies-Reports-Fourth-Quarter-and-Fiscal-Year-2026-Results/default.aspx
- https://www.epo.org/en/legal/guidelines-epc/2026/g_ii_3_3.html
- https://www.epo.org/en/legal/epc/2020/a54.html
- https://www.epo.org/en/legal/epc/2020/a56.html
- https://patents.google.com/patent/US12066910B2/en
- https://patents.google.com/patent/EP1112532B1
- https://patents.google.com/patent/EP0916119B1/en
- https://patents.google.com/patent/US6167545A/en

## Reproducción

Usar requirements29.txt. Ejecutar python external.py para regenerar las cuatro matrices externas. A continuación python experiment.py, python triples.py, python gains.py, python rival30.py. Compilar g++ -std=c++17 -O3 -march=native cycle.cpp -o cycle y ejecutar ./cycle > cycle.csv. Terminar con python validate30.py y python report30.py. Las columnas fXY codifican X=0,1,2 para A,B,C e Y=0,1,2,3 para ocultación, cero, uno e inversión. La columna minpast representa la mejor estrategia con conocimiento retrospectivo del bloque. En triple.csv la columna double es un contador auxiliar hipotético que no interviene en la comparación, que se calcula en pairs.csv. Los documentos de las ediciones anteriores se conservan como antecedentes.
