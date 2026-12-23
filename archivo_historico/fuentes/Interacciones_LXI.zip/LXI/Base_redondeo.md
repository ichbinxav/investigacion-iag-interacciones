# C · Discrepancia de la familia completa de subconjuntos y cuantización con extremos recortados

Borrador confidencial. El objetivo es acotar simultáneamente todas las sumas con pesos entre cero y uno. Adjuntar Teoria.md como segunda parte independiente sobre localización. Las 78 lecturas no se deducen de reemplazar cinco niveles por cuatro.

## Teorema de redondeo

Para n coordenadas con paso común H, sin recorte y con ambos vecinos disponibles, el peor error inevitable al redondear óptimamente para todas las máscaras es

    H D(n), con D(n) = floor((n+1)^2/4)/(n+1).

La norma del error e es max(P,N), donde P suma los excesos y N suma los defectos en valor absoluto. En efecto cada máscara da una suma entre −N y P, y las selecciones de índices positivos y negativos alcanzan los extremos. Esto cubre cualquier conjunto de filas en [0,1]^n como cota, con igualdad para la familia completa. No se suponen amplitudes independientes. Para pesos en [0,B] se multiplica por B. Para [−1,1] el peor error es P+N, por elección de signos. Ahí el redondeo al más próximo es óptimo y el peor caso es nH/2. Ejemplo de cambio de objetivo con fracciones 0,4 y 0,4, paso uno. Redondear una arriba reduce la primera norma de 0,8 a 0,6 pero eleva el error absoluto total de 0,8 a 1.

Escalar a H=1. Redondear fuera de los vecinos nunca mejora, pues acercarse al vecino del mismo lado solo disminuye una deuda. Sean p1≥...≥pn las partes fraccionarias de los valores con signo. Para exactamente r redondeos hacia arriba elegir los primeros r minimiza simultáneamente P y N por intercambio. Basta explorar n+1 prefijos en O(n log n) con sumas acumuladas.

Sea r el primer prefijo en que N≤D(n). Si r=0 hemos terminado. En otro caso N anterior >D(n). Si P nuevo también superase D(n), se tendría simultáneamente r(1−p_r)>D(n) y (n+1−r)p_r>D(n). Imposible porque D(n)≥r(n+1−r)/(n+1). Para igualdad escoger r que maximiza el producto y todas las fracciones r/(n+1). Con menos de r ascensos el defecto alcanza al menos D(n) y con r o más lo hace el exceso. Queda demostrada la constante exacta. La misma cota superior vale con pasos heterogéneos ≤H usando fracciones relativas. También se puede ver como medio error L1 tras añadir la coordenada compensadora −Σe, pues 2 max(P,N)=Σ|e|+|Σe|.

## Extensión con recorte

Con t coordenadas forzadas a extremos, de excesos y defectos totales a y b, y n libres, la cota exacta sobre las fracciones restantes para paso H es el máximo de a, b y

    ((n+1−r)a + rb + r(n+1−r)H)/(n+1),  1≤r≤n.

Se prueba con el mismo cruce sustituyendo D por la cota, restando a al presupuesto de exceso y b al de defecto. Para la necesidad, si el término máximo supera a y b, elegir todas las fracciones (a−b+rH)/((n+1)H). Está en (0,1) precisamente por esas dos desigualdades. El exceso con r ascensos iguala al defecto con r−1 y cualquier otra decisión empeora uno de ellos. Si domina a o b, basta elegir las demás coordenadas en nodos. Para n=0 solo quedan los extremos. En una cuadrícula finita las coordenadas externas no ganan alejándose más de su extremo.

## Diseño óptimo en el intervalo de LVIII

Para L niveles por signo dentro de [80,120] con signo conocido, sea e el mayor hueco exterior. Con 15 valores iguales en ese extremo el error es al menos 15e. El mayor salto interior H es al menos (40−2e)/(L−1). Con 15 puntos a mitad de ese salto la cota inferior es 4H. Esta prueba admite nodos interiores no uniformes. El mínimo del máximo de ambas rectas ocurre cuando 15e=4H, es decir e=160/(15(L−1)+8).

Se logra con separación uniforme y ese recorte. Para t exteriores, a+b≤te. Con n=15−t, por simetría basta colocar todo el presupuesto en a y comprobar para r=1..n

    (n+1−r)(4t/15+r) ≤ 4(n+1).

Se adjunta comprobación entera de los 120 casos. Así el radio óptimo es 2400/(15(L−1)+8). Incluye hasta 15 entradas añadiendo coordenadas sin error o extendiendo y restringiendo máscaras.

| Niveles por signo | Mejor radio | ¿Radio menor que 38? |
|---|---:|---|
|2|104,348|No|
|3|63,158|No|
|4|45,283|No|
|5|35,294|Sí|

El umbral estricto 38 deja espacio para dos errores de lectura de 1 antes del semiancho 40 de anticoncentración. La rejilla anterior de LVIII (e=2,H=9) tiene radio exacto 36, también suficiente. LVII con ocho niveles usaba la cota independiente 15×2,5=37,5. Pasar de ocho a cinco reduce los vectores de amplitudes de soporte y signos fijos por un factor (8/5)^15≈1153. La unión sobre falsos testigos se abarata. No es una aceleración medida ni descarta que cuatro niveles funcionen con máscaras restringidas, codebooks no cartesianos o una prueba distinta.

## Transferencia y antecedentes

joint.py comprueba 1715 clases por permutación en dimensiones 1–7 en una malla y predice con pesos redondeados por columna, conservando las posiciones aprendidas y sin empaquetar bits. transfer.py añade cinco entrenamientos, mismas imágenes. No son cinco corpus. Los pesos con activaciones negativas no tienen la garantía para sumas positivas. El ajuste fit es descenso coordenado local del error de capa en 128 imágenes de entrenamiento. No implementa AdaRound ni DiscQuant.

El problema es discrepancia lineal para una familia concreta. [Li y Nikolov](https://arxiv.org/abs/2008.00044) contextualizan esa noción. [Cont y Heidari](https://arxiv.org/abs/1501.00014) tratan redondeo con restricción entera. Aquí el total se elige para controlar ambas deudas. No se reclama el orden de restos como invención. Redondeo dependiente con marginales prefijados plantea otro objetivo, al igual que sumar vectores en orden con control de prefijos. No usamos Spencer, Banaszczyk ni Steinitz como justificación de la constante. [AdaRound](https://proceedings.mlr.press/v119/nagel20a) y [DiscQuant](https://arxiv.org/abs/2501.06417) impiden atribuirnos el concepto de redondeo neuronal adaptado o guiado por discrepancia. [WO2026059647A1](https://patents.google.com/patent/WO2026059647A1/en) es un antecedente de adaptación de redondeo para redes. No consta una búsqueda exhaustiva de radios de recubrimiento ni de reivindicaciones. La posible contribución es la caracterización con recorte y su conexión con el presupuesto de certificación. Revisar con expertos en discrepancia como Aleksandar Nikolov antes de considerar envío a Discrete Mathematics. No hay revisión ni contacto. Borrador y código asistidos por IA.
