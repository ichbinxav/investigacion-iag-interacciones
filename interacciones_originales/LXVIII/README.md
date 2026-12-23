# Interacciones LXVIII · Motor integrado

Desde esta carpeta ejecutar python prueba68.py sin -O. Python 3.12, scipy, numpy, matplotlib 3.10.8 y scikit-learn 1.8. Se importa el optimizador de la carpeta superior. En producción la única fuente de valores de entrada es leer. El ejemplo devuelve dos decisiones que comparten el bit 1.

```python
from motor import resolver
t = dict(n=3, umbrales=[([0,1],1),([1,2],1)])
r = resolver(t, [0,1,0].__getitem__)
print(r)
```

Cada llamada entrega salida, registro ordenado de consultas y respuestas, coste, modo y límite. El registro junto con la tarea permite reproducir las decisiones. Los costes son enteros positivos aditivos. El vector es fijo y binario. f limita las respuestas falsas en toda la llamada. No hay entrenamiento.

## Qué minimiza

* minimax_exceso minimiza el máximo de coste pagado menos certificado mínimo de la entrada, entre estrategias deterministas exactas. Límite cero implica mínimo simultáneo LXVI. El mínimo individual es en general imposible (en una alarma de dos bits, 10 y 01 requieren empezar por bits distintos).
* minimax_coste minimiza el coste total de la peor ejecución con errores. Son magnitudes distintas.
* certificado garantiza la salida bajo las hipótesis, sin cota de optimalidad. refuerzo_minimo optimiza únicamente las consultas adicionales concordantes. recuperado indica reinicio tras contradicción.

## Selección automática

1. Un umbral se resuelve en orden creciente de coste. Las ventanas consecutivas de coste uniforme y umbral intermedio se procesan por la derecha. Ver LXVII y ventanas/DEMOSTRACION.md. Con errores se repite hasta tener más testimonios iguales que errores restantes, descontando una unidad de presupuesto por pareja contradictoria eliminada. Cada pareja incluye al menos una mentira y queda fuera de las pruebas posteriores. Se reutilizan las lecturas fiables. Para otras redes grandes se ejecutan las restricciones en orden con memoria compartida y parada al alcanzar los testigos de cada umbral. Esta ruta no garantiza el óptimo global.
2. En redes sin errores grandes se unen automáticamente las reglas que comparten variables. Para componentes disjuntos, datos sin restricciones cruzadas y acciones individuales, el exceso minimax se suma. Cada certificado global se separa por componente, así que los mínimos retrospectivos se suman. Ejecutar estrategias locales óptimas da la cota superior. Para la inferior se mantiene un adversario minimax por componente que contesta solo a las preguntas de su componente. Cada uno fuerza su exceso local aunque se intercalen las acciones. Las respuestas son simultáneamente realizables por independencia estructural. Si falta una garantía local se omite la global.
3. Umbrales compartidos pequeños o catálogo explícito (tabla de bits con filas únicas y salidas hashables) usan programación dinámica. Se descartan filas solo al exceder f contradicciones. Se minimiza coste más peor continuación. Sin ruido una hoja vale menos el menor certificado entre sus filas, con ruido vale cero. Las preguntas constantes en las filas vivas no ayudan contra un adversario que siempre puede contestarlas verazmente. Los certificados mínimos se calculan cubriendo filas con salida distinta. Se enumeran hasta 64 entradas para umbrales pequeños, 8 con un error. Catálogo hasta 16 columnas, 64 filas sin errores u 8 con uno. Complejidad exponencial en estas rutas. El catálogo debe contener la entrada.
4. Para reconstrucción completa mediante consultas OR usar {'n':128,'or':lambda intervalo:1} con leer((i,j)) sobre [i,j). Bisección de XXXV y refuerzo óptimo de XXXVIII por programación lineal con comprobación residual. Una discrepancia consume al menos un error porque las respuestas iniciales son compatibles con el candidato y el refuerzo lo contradice. Se reinicia con mayoría de 2f-1 copias por consulta. Tarifa fija por intervalo. No se optimiza el árbol inicial. No cubre avería ilimitada, costes de planificación ni causa común.

## Pruebas ejecutadas

Se verificaron los registros de 1963 ejecuciones pequeñas, incluyendo invertir cada lectura posible de la ruta limpia con f=1. Se comprobó que toda entrada compatible con cada registro daba la salida devuelta. Los recuentos de mínimo simultáneo reproducen LXVI (4, 8, 40). Los 28 umbrales ponderados hasta siete variables alcanzaron el límite previsto en su peor entrada.

Datos reales almacenados, consultas simuladas. Mismos cortes y datos que LXVII. La tabla incluye lecturas para ventanas de ancho 16 y umbral 8, y en columna separada el coste de mayoría por fila con costes artificiales. Se comprueba cada respuesta con los datos completos.

|Fuente|Bits|Ventanas|Sin ruido|Coste mayoría|f=1 primera invertida|f=1 sin inversión|
|---|---:|---:|---:|---:|---:|---:|
|Relieve|138288|133128|101447|449887|102135|202894|
|China|273280|266875|162421|856277|163275|324842|
|Flower|273280|266875|162916|653680|163770|325832|
|Digits|115008|88053|89923|381791|93517|179846|

En 2995 filas se resolvieron 754931 ventanas sin discrepancias. Sin protección 516707 consultas, igual que LXVII. Invertir la primera de cada fila agota pronto el presupuesto y cuesta 522697. Proteger sin inversión cuesta 1033414. La protección puede borrar el ahorro. El mayor ensayo por componentes reunió 19168 grupos de seis bits de Digits en una sola llamada con 57504 decisiones y 95210 consultas. El límite 38336 es exceso máximo, no número de consultas. La separación en bloques de seis se fijó al definir las decisiones. Ninguna de estas medidas acredita ahorro físico, novedad científica ni superioridad sobre LXVII.
