# Interacciones XXXI — Diseño adaptativo de mediciones cuantitativas

21 de diciembre de 2026. Investigación interna reproducible. Los registros son reales, las consultas físicas se simulan sobre etiquetas binarias. No se ha comprobado el funcionamiento en un instrumento ni su coste marginal. No se ha certificado novedad y no se ha presentado una solicitud de patente.

## 1. Objetivo y modelo

El controlador recibe 128 posiciones, una señal auxiliar por posición, la capacidad de instrumentación y una función de lectura. El vector binario x es desconocido. Una consulta puede devolver OR de un conjunto, recuento exacto o suma exacta de pesos enteros de un conjunto. Para certificación se contempla una suma con pesos ±1. Se elige el método antes de cada bloque con el historial acumulado de bloques anteriores. Los 27 planes OR de XXX se conservan en un experto compuesto que selecciona por sus propios costes pasados. Los 39 nuevos planes incluyen recuentos, divisiones por recuentos esperados, entropía condicional bayesiana bajo independencia, momentos, codificación de grupos pequeños y programación dinámica. En cada bloque se contabilizan consultas, bits del rango de salida y participaciones de elementos, incluso los repetidos. Los bits corresponden a capacidad nominal de la salida, no a compresión realizada. El modelo ponderado necesita que el vector físico se comporte como una suma lineal exacta de indicadores binarios, con coeficientes de hasta 130 y salida entera de hasta 15 bits en 128 posiciones. No se presupone que una mezcla química o un sensor analógico ordinario cumpla estas propiedades.

## 2. Reconstrucción exacta por momentos

Si un grupo de n≤128 posiciones contiene c positivos, una primera consulta de recuento obtiene c. c=0 y c=n se resuelven sin otra lectura. Sea t=min(c,n−c), la cardinalidad de la clase minoritaria. Usamos el cuerpo finito F_131 y asignamos etiquetas distintas a_i=i+1. Se miden los momentos de la clase minoritaria S_j=Σ a_i^j módulo 131 para j=1,…,t. Cuando la clase minoritaria son los negativos, se resta el momento de los positivos del momento conocido de todo el grupo. El instrumento recibe pesos enteros a_i^j mod 131, la suma física es entera ordinaria y después hacemos la reducción modular. Newton permite obtener e_j=(1/j)Σ_{r=1}^j (−1)^(r−1)e_(j−r) S_r en F_131, con e_0=1. j es invertible porque t<131. El polinomio monico de grado t con esos coeficientes tiene exactamente las raíces de las posiciones minoritarias. Evaluarlo en las n etiquetas conocidas reconstruye la clase minoritaria para cualquier patrón binario sin error en las consultas. Se requieren t+1 consultas, incluida la cuenta inicial. Esta es una aplicación de identidades clásicas y recuperación algebraica dispersa, no un descubrimiento de las identidades.

Para grupos densos se comparan políticas de división por recuento conocido, codificación en grupos de hasta ocho bits y momentos. En la variante pack con recuento conocido se codifican hasta n−1 posiciones y se deduce la última por resta. Las codificaciones binarias usan pesos 1,2,4,…,128 (máximo de salida 255). Los algoritmos de división descartan tanto grupos nulos como grupos llenos. El caso bayesiano utiliza distribuciones Bernoulli aprendidas con suavizado y ocho intervalos de rango del indicador. Dados los recuentos de la ventana examina la entropía del recuento de cada posible prefijo bajo el modelo condicional. Si el prior está mal calibrado, la política puede consultar más, pero con recuentos exactos no cambia la respuesta.

La programación dinámica define V(n,t) como el menor coste de peor caso dentro de la familia de acciones indicada por dynamic.py. En división por j posiciones el coste es el de medir el prefijo más el máximo, sobre los recuentos compatibles, del valor de los dos hijos. También compara la recuperación por t momentos o la codificación de n−1 posiciones. Se prueban cortes 1,2,4,8,floor(n/4),floor(n/3),floor(n/2) válidos. El minimax es exacto para ese conjunto de acciones, no universal frente a todos los diseños de medición posibles. Se calculan seis tablas según tres tarifas y disponibilidad de sumas ponderadas; se combina cada tabla con dos órdenes.

## 3. Certificado diferencial mínimo

Sea z una hipótesis binaria sobre n posiciones y w_i=2z_i−1. En un conjunto Q, una medición diferencial S_Q=Σ_{i∈Q}w_i x_i satisface

Σ_{i∈Q} z_i − S_Q = Σ_{i∈Q}|x_i−z_i|.

La identidad se comprueba por coordenada. Cada discrepancia contribuye exactamente uno, sin cancelación. Por tanto, si el instrumento admite una suma diferencial exacta global, una sola consulta certifica todas las posiciones de una hipótesis. Si solo admite sumas no negativas, dos recuentos separados, positivos candidatos llenos y negativos candidatos vacíos, certifican el bloque. Una medición diferencial puede exigir dos operaciones físicas; no se presume que cueste lo mismo que una prueba OR.

Con capacidad B entre 1 y n y a lo sumo e respuestas falsas, una certificación nueva que exige concordancia de todas las consultas precisa exactamente ceil(n(e+1)/B) consultas diferenciales en la rama concordante. Necesidad: si alguna posición aparece menos de e+1 veces, la hipótesis que difiere solo en esa posición puede simular todas las respuestas mediante a lo sumo e errores. Cada consulta cubre a lo sumo B posiciones. Suficiencia: distribuir e+1 copias consecutivas de cada posición circularmente entre L=ceil(n(e+1)/B) grupos. Cada posición aparece en e+1 grupos distintos porque L≥e+1; cada grupo tiene carga a lo sumo B. Usar el signo de la hipótesis en cada consulta. Toda alternativa dista al menos e+1 respuestas. La prueba es para certificación desde cero en esa rama, no para el coste total de reconstrucción ni para todas las posibles historias de evidencia. signed_test.py verifica exhaustivamente 1.999.014 combinaciones candidato-alternativa, capacidades y presupuestos para n≤8, e≤2.

La identidad de Hamming y las pruebas algebraicas tienen antecedentes conocidos. El posible aporte está en la formulación residual, el modelo de capacidades y costes y su integración con el selector. No se establece prioridad.

## 4. Banco principal

Mismos 6.413 bloques de XXX. 820.864 posiciones, 23.654 positivos, 14 fuentes (diez bancos anteriores y dos imágenes y dos mallas). Se reutilizan las muestras, no es una validación independiente. Cada estrategia reconstruye completamente cada bloque y se comprueba contra las etiquetas. La cartera se selecciona utilizando solo los costes acumulados de bloques anteriores de esa fuente. El coste de los candidatos se puede reproducir sobre el vector ya reconstruido, sin consultar físicamente de nuevo. El primer bloque usa el experto OR como desempate. El experto OR ya selecciona entre los 27 planes de XXX. No se escoge método por el coste real del bloque actual. El cálculo del prior de cada bloque usa etiquetas de los bloques anteriores. La selección retrospectiva por bloque es una referencia inalcanzable en general. Los ensayos de robustez congelan el selector limpio para aislar el procedimiento de adquisición.

| Método | Consultas |
|---|---:|
| Individual | 820.864 |
| XXX | 59.975 |
| Mejor selector con OR/recuento (tarifa 0) | 30.487 |
| Selector con recuento y pesos (tarifa 0) | 17.644 |
| Mejor plan fijo de los 40 a posteriori | 18.136 |
| Mejor plan por bloque a posteriori | 15.435 |
| Más verificación por recuentos | 25.726 |
| Más verificación diferencial en segunda vía | 24.057 |

La mejora de llamadas respecto a XXX es 70,58 %. Respecto a las 90.038 consultas verificadas de XXX, las 24.057 representan 73,28 % menos. No son comparaciones a igualdad de instrumentación. El método tiene 144.261 bits de rango y 1.398.629 participaciones frente a 59.975 y 1.155.484 en XXX. Una suma ponderada puede ser mucho más costosa y difícil. La comparación de recuento puro contra el método previo sí indica el margen bajo instrumentación cuantitativa no ponderada.

### Coste de adquisición simulado

Tarifa = coste por OR, por recuento y por ponderada, coste por bit de rango y coste por inclusión de elemento. Sin precio real, se usaron tres escenarios previamente definidos. Los valores no son euros. No se incluyen desarrollo del instrumento, programación, latencia, preparación, mantenimiento, procesamiento del controlador ni coste de señal auxiliar.

| Tarifa | OR | Selector hasta recuento | Selector con pesos |
|---|---:|---:|---:|
| (1,1,1,0,0) | 59.975 | 30.487 | 17.644 |
| (1,1.3,2,0.05,0.002) | 65.284,72 | 47.242,58 | 36.901,16 |
| (1,2,5,0.1,0.01) | 77.527,34 | 71.335,46 | 70.274,74 |

Se reduce 43,48 % y 9,35 % frente a XXX en las tarifas segunda y tercera. No se demuestra una reducción real del 80 % en costes. La variante de 15 planes iniciales obtiene 18.829 consultas en la primera tarifa. Ampliar la cartera y diseñar nuevas consultas reduce ese número a 17.644. No se atribuye la mejora a un solo cambio aislado.

## 5. Robustez

Se adapta el protocolo de XXX a un certificado diferencial global. A reconstruye el vector. B mide el contraste de la hipótesis; si coincide, uno de los dos es sano y el vector es correcto. Si discrepa, C consulta el mismo contraste y arbitra: si respalda A, la hipótesis es exacta; de otro modo B es sano y reconstruye. Si la reconstrucción en A devuelve una contradicción aritmética que no puede ocurrir en el modelo exacto, se reconstruye usando B. Requiere como máximo una vía arbitrariamente averiada, otras dos exactas, y el mismo vector estable. No garantiza detectar la avería latente cuando las vías dan las mismas respuestas. No combina esta garantía con ruido ilimitado ni fallos comunes. El coste de verificar diferencialmente una hipótesis es una consulta por bloque si B admite esa operación.

Se ejecutaron 9 escenarios por bloque (cada una de tres vías oculta el primer positivo, responde como vector todo cero o todo uno), 57.717 escenarios con recuperación exacta; el fallo común de A y B deja sin identificar el primer defecto de 1.673 bloques. En ausencia de fallos, el protocolo de tres vías con contraste usa 24.057 consultas. Con A siempre positiva, 290.382. No se conserva aislamiento entre bloques en esta prueba, porque se admite cambio de vía averiada. El código distingue explícitamente consultas, rango y volumen.

Para ruido aleatorio se simula una inversión de una unidad con probabilidad 1 % independiente por consulta física, con dos o tres réplicas y mayoría, y confirmación de e+1 contrastes bajo presupuesto lógico e=2. Si el resultado no admite raíces coherentes o un contraste discrepa, se repite reduciendo el presupuesto lógico. Si hay a lo sumo e errores lógicos totales, cada reinicio consume al menos uno y una ronda final exacta reconstruye correctamente. Para e=0 se confía en decodificación exacta. La probabilidad de error de una mayoría de tres ante errores independientes y con respuestas cuantitativas acotadas es como máximo 3p²−2p³ (desempate arbitrario si tres respuestas distintas). En 64.130 repeticiones de bloque se realizaron 746.541 lecturas físicas simuladas y no hubo falsos positivos, negativos ni fallos declarados. En las mismas etiquetas se repitió diez veces el ruido, por lo que las repeticiones no son nuevos sistemas independientes. Un sensor persistentemente ciego no se corrige con mayoría; requiere una segunda modalidad sensible y contraste que represente realmente el vector. No se ensayó la combinación de ruido y sensor persistentemente arbitrario al mismo tiempo.

## 6. Comprobación adicional fuera de los 14 bancos

Se congeló el método ponderado fijo de seis momentos ordenado por indicador, ganador entre los planes fijos del banco anterior, antes de examinar dos fuentes nuevas en esta edición. Se comparó con un adaptador OR de 27 planes que acumula costes pasados, y recuento por mitades. La foto grace_hopper.jpg proviene de matplotlib.sample_data. Se recupera rojo≥245 con verde auxiliar. Se usan todos los 2.400 bloques completos de 128 píxeles. Stocks.csv de Matplotlib (serie de precios atribuida a Yahoo Finance) tiene retornos sucesivos por activo, excluyendo precios ausentes. Etiqueta = retorno absoluto mensual≥15 %, indicador = magnitud del retorno anterior. Son tareas matemáticas de recuperación, no predicción de mercado, consejo financiero ni evaluación de un sensor de bolsa. Se concatenan activos y se usan 25 bloques completos, 3.200 observaciones. Es una nueva evaluación interna, no una réplica independiente por terceros.

| Fuente | Posiciones | Positivos | OR | Recuento | Momentos | Con contraste |
|---|---:|---:|---:|---:|---:|---:|
| Grace Hopper | 307.200 | 13.312 | 28.442 | 14.123 | 8.916 | 11.316 |
| Series de precios | 3.200 | 357 | 1.628 | 1.067 | 434 | 459 |
| Total | 310.400 | 13.669 | 30.070 | 15.190 | 9.350 | 11.775 |

No se perdieron positivos. Se repite el límite de que las lecturas agrupadas son simuladas. El banco principal y la comprobación adicional totalizan 1.131.264 posiciones y 37.323 positivos.

## 7. Fórmula de ventanas anterior

Se hereda la demostración para k=1,w y la certificación retrospectiva exacta. Se verifica la periodicidad de los estados completos de la estrategia reciente para w=11 y k=2,3,4,5,6. La igualdad A_68=A_56+(11−k), clave por clave, permite por inducción extender los resultados a cualquier longitud n≥11. La simetría cubre los otros k. Por tanto se amplía de w≤10 a w≤11 el resultado sobre el exceso de la estrategia, no sobre su optimalidad minimax entre todos los árboles. La demostración para todo ancho y umbral continúa abierta. Compilar cycle11.cpp con g++ -std=c++17 -O3 y ejecutar. cycle11.csv conserva los estados y resultados agregados.

## 8. Originalidad y propiedad industrial

Las pruebas colectivas cuantitativas, el diseño bayesiano, la recuperación dispersa, Newton, códigos algebraicos y redundancia son antecedentes. La revisión de patentes de esta edición encontró solicitudes de pooled testing con compressed sensing (US20220036974A1, US20240257917A1), multiplexación de señales dispersas (US9197805B2) y software testing mediante group testing (US11061811). No se acredita novedad ni libertad de operación. La contribución candidata es el control conjunto de recuentos y momentos, verificación diferencial de hipótesis con capacidad limitada y adaptación a los costes y las capacidades de un instrumento concreto. Antes de divulgar o patentar hace falta comparación de reivindicaciones con un profesional, realización física y evaluación técnica independiente. No se ha patentado ni publicado.

Referencias de esta edición:
- https://www.sciencedirect.com/science/article/pii/S0165168418303669 — adaptive Bayesian group testing.
- https://arxiv.org/abs/1911.02764 — noisy adaptive group testing.
- https://eprint.iacr.org/2023/1012 — arithmetic sketching y sumas de potencias.
- https://eprints.whiterose.ac.uk/id/eprint/151615/ — survey group testing.
- https://arxiv.org/abs/2609.38489 — límites de quantitative group testing.
- https://patents.google.com/patent/US9197805B2/en
- https://patents.justia.com/patent/20220036974
- https://patents.justia.com/patent/11061811
- https://matplotlib.org/3.10.1/gallery/showcase/stock_prices.html

## 9. Reproducción y uso

Python 3.12 y requirements29.txt. Ejecutar python bench.py, python improve.py, python bayes.py, python dynamic.py, python select31.py, python robust31.py, python signed_test.py, python holdout.py, python controller.py, python audit31.py. external.py puede regenerar los cuatro bancos espaciales antiguos; se incluyen datos reducidos de los bancos anteriores. Los cuatro CSV de planes forman una tabla con 256.520 filas. Los CSV de selección y robustez son salidas de prueba. gain.csv es el historial de XXX para la comparación. Los fijos y el selector usan el mismo banco, con resultados del bloque posterior solo para evaluar. Para la prueba matemática compilar cycle11.cpp como se indicó. controller.py contiene una API de adquisición sin etiquetas completas de entrada; se probó en 139 bloques. La función resolve(x,read,verify_read=None,arbitrate_read=None) acepta indicadores auxiliares, callbacks y devuelve el vector como máscara de bits y métricas. El método read(indices,kind,weights) devuelve la lectura 0=OR,1=recuento,2=suma ponderada,3=contraste firmado. Sin callbacks redundantes solo se garantiza exactitud en el modelo de lecturas exactas. El controlador repite políticas con su resultado reconstruido para aprender, por lo cual una reconstrucción errónea fuera de las hipótesis puede contaminar el aprendizaje. El coste de cálculo y la latencia no se han incluido en el modelo. El producto requiere validar la interfaz física, su resolución, linealidad, estabilidad, coste total y detección de fallos comunes.

Los documentos anteriores se conservan para continuidad. La edición XXXI no acredita ahorro monetario físico, superioridad frente a productos comerciales ni descubrimiento de una ley universal.
