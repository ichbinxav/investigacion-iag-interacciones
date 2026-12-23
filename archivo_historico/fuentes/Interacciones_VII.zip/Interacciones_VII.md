# Qué información conservar cuando las interacciones se solapan

Nota de investigación · 21 de diciembre de 2026 · Sin revisión externa

## Resultado

En una cadena de interacciones binarias de signo arbitrario, el mínimo de lecturas originales para garantizar un error ε se calcula sin explorar las 2ⁿ entradas ni los 2ⁿ conjuntos posibles. Cada variable interior participa en dos interacciones. La regla sigue certificando el mínimo con interacciones adicionales si se conoce una cota suficientemente pequeña de su efecto combinado.

La unidad de coste es una coordenada binaria elegida de antemano. Se permiten decodificadores reales arbitrarios. El emisor no puede sustituir las coordenadas por una función calculada de todas ellas. Se presupone acceso exacto a reglas o consultas del modelo. Los registros naturales por sí solos no dan ese acceso.

## 1. Teorema de los tramos impares

Sean x₀ = 1 conocido, x₁,…,xₙ signos libres y

    F(x) = c + Σᵢ wᵢ xᵢ₋₁ xᵢ .

El término c puede depender de datos de contexto siempre disponibles. Escribamos aᵢ = |wᵢ| y A = Σ aᵢ. Para una selección S que incluye gratis el índice 0, llamamos tramos cerrados a los intervalos entre dos índices consecutivos i,j de S. La cola posterior al último índice queda abierta.

**El mínimo error absoluto uniforme para la selección S es**

    E(S) = A − Σ g(i,j)
    g(i,j) = min(aᵢ₊₁,…,aⱼ) si j−i es impar, y 0 si es par.

La suma incluye solo tramos cerrados. No depende del signo de los pesos. Los signos sí importan al reconstruir la respuesta.

**Prueba.** Fijadas las lecturas, el error minimax es la mitad del rango de F en la fibra correspondiente. El punto medio lo consigue y los extremos demuestran la cota inferior. En cada tramo los productos de signos sucesivos son libres salvo por una restricción. Su producto debe ser xᵢxⱼ. Cualquier patrón con ese producto se realiza reconstruyendo los signos internos desde la izquierda. Multiplicar cada producto por el signo del peso cambia la paridad exigida al valor p = xᵢxⱼ por el producto de los signos de los pesos.

Sin restricción, los extremos son ±B, donde B es la suma de magnitudes locales. Si el máximo positivo viola la restricción, se corrige al menor coste cambiando el término de menor magnitud m. La pérdida es 2m. Análogamente para el mínimo. Con longitud impar exactamente uno de ambos extremos precisa corrección y el semirrango es B−m. El punto medio es p por m. Con longitud par ambos extremos se corrigen o ninguno. El punto medio es cero y el mayor semirrango posible es B. Si un peso es cero, la paridad se puede ajustar gratis y las mismas expresiones siguen siendo válidas.

Las lecturas de los extremos pueden fijarse sucesivamente de izquierda a derecha para realizar simultáneamente el peor caso en todos los tramos pares. En la cola no hay paridad impuesta. Como los interiores son disjuntos, las amplitudes se suman. Esto prueba la fórmula y proporciona el decodificador óptimo.

## 2. Selección óptima y algoritmo rápido

Dₖ(j) denota el ahorro máximo con k lecturas cuyo último índice es j. Se parte de D₀(0)=0 y los demás estados imposibles valen menos infinito.

    Dₖ(j) = max sobre i<j de [Dₖ₋₁(i) + g(i,j)]
    Eₖ = A − max sobre j de Dₖ(j).

La última transición divide toda solución en un prefijo óptimo y un último tramo. Por inducción la recurrencia es exacta. La primera k con Eₖ ≤ ε da el mínimo y los predecesores recuperan las posiciones.

La referencia Python evalúa los pares de extremos en O(kn²). La versión C++ obtiene el valor en O(kn) y memoria O(n). Para cada j mantiene dos grupos por paridad del origen i. Para igual paridad basta el máximo previo de D. Para paridad opuesta hay que añadir el mínimo del tramo. Al avanzar, todos los mínimos anteriores se recortan por el nuevo peso absoluto. Los mínimos están ordenados de menor a mayor al aumentar i. Una pila por paridad fusiona el sufijo de mínimos iguales o superiores al peso entrante, guardando el mayor D entre los orígenes fusionados y el máximo acumulado de D más mínimo. Cada elemento entra y sale una vez por capa. La versión rápida calcula la curva, sin guardar todos los predecesores. Calcular todos los presupuestos cuesta O(n²).

## 3. Descubrimiento por consultas y límites

Bajo la promesa de una función multilineal de grado máximo dos, consultar el vector de unos, cada inversión individual y cada inversión doble recupera todas las interacciones. Si fᵢ significa invertir i y f₀ la evaluación inicial, el peso entre i y j es (f₀−fᵢ−fⱼ+fᵢⱼ)/4. Restando los pesos incidentes de (f₀−fᵢ)/2 se obtiene el término lineal. La constante se recupera por diferencia. Así se comprueba si la estructura es una cadena con término lineal inicial. En el ensayo la cadena se impuso al entrenar y el control la recuperó a partir de las salidas exactas del modelo. El código comprueba que no hay términos no adyacentes y que todos los pesos reconstruidos coinciden. No descubre una ley física de la vivienda.

Para n=96 se requieren 4.657 consultas de 2⁹⁶ posibles por modelo, una fracción de 5,88 × 10⁻²⁶. Si la cadena ya es conocida basta una consulta inicial y n inversiones de sufijos, cada una de las cuales cambia un único producto. Este último recuento es una deducción analítica.

Sin una promesa estructural, cualquier punto no consultado puede ocultar un pico de altura superior a 2ε. Una tabla constante y esa tabla modificada coinciden en todas las consultas. La primera necesita cero coordenadas y la segunda las necesita todas. Incluso para funciones cuadráticas generales el semirrango puede codificar el tamaño de un corte máximo de grafo, pues la función suma de indicadores de extremos distintos tiene mínimo cero y máximo igual al corte máximo. La cadena es una hipótesis sustantiva.

## 4. Certificado bajo interacciones omitidas

Si el sistema G añade términos de cualquier orden con |G−F| ≤ ρ en todas las entradas, entonces |Eₖ(G)−Eₖ(F)| ≤ ρ. Para cualquier selección se puede usar el mismo estimador y aplicar la desigualdad triangular en ambos sentidos. Minimizar conserva ambas desigualdades. Basta por tanto exigir

    Eₖ(F)+ρ ≤ ε < Eₖ₋₁(F)−ρ.

La suma de magnitudes de los coeficientes omitidos es una cota válida para productos de signos. Una muestra pequeña por sí sola no acredita ρ. A 15 minutos, para ε = 100 W, los errores con 77 y 76 posiciones son 96,432 y 104,817 W. Un efecto omitido acotado por 3,568 W conserva exactamente el mínimo de 77. No se ha medido esa cota en la vivienda.

## 5. Datos y resultados

Fuente de datos de [Hébrail y Bérard, UCI](https://doi.org/10.24432/C58K54), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Se convirtió la potencia activa de kW a vatios enteros y se marcaron ausencias con −1. Archivo original de 2.075.259 minutos. Se procesó el fichero completo para preparar y evaluar. Para ajustar, se eligieron con semilla fija 57 bloques de 1.440 minutos en el primer 80 %, 82.080 filas candidatas. Se usaron 72.916 ventanas válidas y se reservaron 398.839 instantes posteriores. Se excluyeron ventanas con ausencias en el intervalo común de 96 minutos anteriores a 60 posteriores. Las ventanas se solapan y no representan ensayos independientes.

La entrada actual de potencia ya está disponible y se mantiene aparte. Cada bit indica si la potencia superó 1 kW en uno de los 96 minutos anteriores. Se ajustaron por separado tres modelos de variación futura con regresión ridge de penalización 100, término inicial y productos consecutivos, redondeados a 10⁻⁶ kW. Se certifica cada función redondeada en todo el cubo. Las listas óptimas dependen del horizonte. No se certifica una misma selección óptima conjunta para los tres.

| Horizonte | Mínimo a 100 W | Cota modelo, W | Con una menos, W | Mayor cambio en prueba, W | Error medio completo, W | Reducido, W | Última lectura, W |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1 min | 66 | 95,302 | 100,762 | 76,776 | 82,36 | 100,91 | 71,45 |
| 15 min | 77 | 96,432 | 104,817 | 70,862 | 393,60 | 392,79 | 378,13 |
| 60 min | 75 | 95,817 | 102,599 | 71,513 | 603,45 | 597,49 | 585,39 |

A error cero se requieren las 96 posiciones. En una segunda prueba exploratoria se añadió como referencia la mediana del cambio por intervalo de 50 W de potencia actual, con al menos diez ejemplos. Se reutilizó el periodo de prueba. A 60 minutos la referencia sola obtuvo 514,02 W de error absoluto medio, el modelo ampliado 551,20 W y su reducción 551,12 W. No se justifica desplegar el predictor ampliado con esta evidencia. Eliminar posiciones temporales no elimina contadores físicos.

## 6. Validación y escala

Se enumeraron entradas y selecciones en 160 cadenas pequeñas. Coincidieron los óptimos y el error del decodificador para todos los presupuestos. Se cotejaron 103 curvas completas entre los dos algoritmos, incluidas las tres reales. En 80 pruebas adicionales de nueve variables se añadieron conexiones entre posiciones a distancia dos. En 654 de los 720 presupuestos estudiados se pudo emitir un certificado para el umbral construido como Eₖ+ρ. Todos coincidieron con la búsqueda exhaustiva. Son umbrales diseñados para comprobar la fórmula.

En C++ con pesos absolutos sintéticos de 1 a 1.000, el umbral fue el 20 % del error sin lecturas, truncado. Para 1.000, 10.000 y 30.000 posiciones se necesitaron 695, 6.971 y 20.839. La última curva tardó 20,26 segundos en este entorno. El cronómetro incluye el cálculo de las curvas y excluye la generación de pesos, la recuperación por consultas y la formación del modelo. El caso grande usa pesos conocidos. No representa 30.000 sensores reales.

## 7. Originalidad y reproducción

La recuperación de grafos ponderados por consultas es anterior, véase [Choi, 2013](https://proceedings.mlr.press/v30/Choi13.pdf). Hay antecedentes en [selección de sensores con error de peor caso](https://david-kempe.com/publications/SensorSelection.pdf), [cadenas de Ising frustradas](https://doi.org/10.1088/0022-3719/15/8/015) y [partición optimizada por extremos de segmentos](https://arxiv.org/abs/2207.00768). La búsqueda exploratoria del 21 de diciembre de 2026 no establece prioridad. La contribución candidata es la identidad de los tramos impares para el error uniforme de lectura parcial, su decodificador y el cálculo de toda la curva mediante dos pilas. Debe compararse con resultados equivalentes bajo otras formulaciones y someterse a revisión externa antes de reivindicar novedad.

Desde la carpeta del ZIP, con Python 3.12 y NumPy 2.3.5, ejecutar en orden

    python3 estudio.py
    python3 segunda.py
    python3 robustez.py
    g++ -O3 -std=c++17 pila.cpp -o pila
    python3 validar.py

La tabla tratada potencia.npy está incluida. Si falta, estudio.py recupera el original en el directorio superior y verifica su huella. Los JSON incluyen pesos, márgenes y posiciones seleccionadas. Las unidades enteras del cálculo equivalen a 0,001 W. Los tiempos dependen de la máquina. Las operaciones usan enteros de 64 bits dentro del rango de los experimentos. Ningún resultado ha sido enviado a una revista.
