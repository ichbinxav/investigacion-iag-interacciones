# Cero XI · Dependencias y prueba del mínimo

## Pregunta y resultado

Queremos reconstruir todos los bits de una entrada compatible con restricciones públicas. Leer una coordenada cuesta una consulta. Para esta tarea se puede calcular el exceso máximo de una política de lectura sobre **todas** las entradas permitidas sin recorrerlas una a una. También se puede calcular el certificado mínimo de un registro concreto después de reconstruirlo.

La política de prefijo de esta carpeta lee una coordenada solo si el prefijo ya conocido admite ambos valores. Obtiene siempre la palabra correcta cuando el soporte es válido. En algunos sistemas se puede demostrar que cada consulta es indispensable para alcanzar el mínimo de esa entrada. En otros la política se excede. El cálculo del exceso máximo es exacto para ese orden fijo. Buscar una política óptima entre todos los órdenes es otro problema.

## Restricciones admitidas

Un autómata determinista por capas recibe un bit por capa. Cada estado tiene una transición por 0 y otra por 1. Se puede prohibir un arco y especificar los estados finales aceptados. Cualquier relación finita binaria admite esta representación, por ejemplo, mediante un árbol de prefijos. El parámetro crítico es el número máximo **w** de estados en una capa. Puede crecer exponencialmente cuando las restricciones no permiten compartir estados. Tampoco se presupone que cualquier sistema ofrezca automáticamente sus restricciones o la representación compacta.

## Algoritmo y demostración

Se eliminan hacia atrás los estados que ya no pueden llegar a un final. En la lectura, si solo un bit lleva a un estado viable, ese bit está determinado. Si los dos son viables, se consulta. Así cada bit de la respuesta es correcto por inducción. Es óptimo cuando es obligatorio emitir cada bit antes de pasar al siguiente y no se permiten consultas adelantadas. Para comparar con un mínimo más exigente, permitimos al certificado conocer la entrada completa y elegir cualquier subconjunto de posiciones.

Para una palabra x, sea P(x) el coste de lectura de prefijo y C(x) el tamaño mínimo de un conjunto de posiciones cuyos valores distinguen x de todas las demás palabras permitidas. Las posiciones elegidas no se interpretan como otro canal informativo.

Mantenemos el estado real p y el conjunto R de estados de prefijos distintos del verdadero que concuerdan con lo ya revelado por el certificado. Al principio R está vacío. Se ensayan los bits reales viables, o solo el bit conocido cuando se audita una palabra concreta.

- Si se revela el bit b, cada rival de R avanza solo por b.
- Si se oculta, los rivales avanzan por ambos arcos y se añade la posible desviación desde p por el bit opuesto a b.

Se descartan estados inviables. Si algún rival llega al estado real, comparte todas sus continuaciones y queda para siempre indistinguible. Esa rama se rechaza. Si en el último paso queda un rival viable, el certificado es insuficiente. La máscara de rivales basta porque solo importa si existe al menos una desviación. Cuando revelar y ocultar llevan al mismo conjunto se conserva ocultar, que cuesta menos.

La puntuación de cada transición es el coste de la política de prefijo (0 o 1) menos el indicador de revelación del certificado. Se guarda la puntuación máxima por pareja (p,R). El futuro depende únicamente de esa pareja y de la capa. Se obtiene

    máximo sobre x y certificados válidos S de [ P(x) − |S| ]
      = máximo sobre x de [ P(x) − C(x) ].

Con x fijada se obtiene P(x) − C(x), de donde se recupera C(x). Con x libre, un resultado cero certifica el mínimo por instancia en todo el soporte. Esta garantía puede ser costosa de calcular y se puede separar de la lectura en línea.

Hay como máximo w·2^(w−1) parejas por capa. Con operaciones sobre máscaras de w bits de coste unitario y transiciones calculadas recorriendo los estados, el tiempo es O(n·w²·2^w) y se conservan dos capas de puntuaciones. Además se almacenan las tablas y las máscaras de viabilidad. Para anchura fija el tiempo es lineal en longitud n. En Python las máscaras de anchura grande cuestan más de una operación elemental.

## Resultados

Se contrastó contra enumeración exhaustiva de palabras y subconjuntos en 250 soportes pequeños, 2.770 palabras. Coincidieron todas las respuestas, mínimos y peores excesos. En 87 soportes se demostró mínimo para toda entrada.

| Sistema | Bits reconstruidos | Lecturas | Mínimo de la entrada | Peor exceso del prefijo en todo el soporte |
|---|---:|---:|---:|---:|
| Paridad global par | 1.048.576 | 1.048.575 | 1.048.575 | 0 |
| Paridad par y prohibición de dos unos seguidos | 131.072 | 87.336 | 65.511 | 43.692 |
| Pares de dato y paridad acumulada | 1.048.576 | 524.288 | 524.288 | 0 |
| Electricidad IX con ventanas OR públicas | 2.049.280 | 171.482 | 167.866 | 31.896 |

Las tres primeras pruebas son sintéticas. La tercera conecta cada dato con todos los controles posteriores. Admite 2^524288 entradas. La primera ilustra que mínimo y ahorro elevado son propiedades distintas.

## Electricidad con grupos solapados

Se usa potencia.npy de Interacciones IX, registros válidos en orden, descartando huecos. La tarea específica es reconstruir cada alarma de valor ≥ 3000. Como hipótesis de instrumentación simulada, el origen transmite un bit OR por ventana de ocho posiciones, con avance de cuatro. Dos ventanas consecutivas comparten un grupo de cuatro bits. El estado guarda el OR del grupo anterior y el OR del prefijo del grupo actual. Al cerrar un grupo se impone el resumen correspondiente. La entrada real solo se utiliza en el emisor de los resúmenes, en las lecturas explícitas y para auditar el resultado.

Se reprodujeron las 125.828 alarmas positivas y las negativas sin errores. El emisor transmitiría 512.319 bits de resúmenes y 171.482 bits de respuesta. Los 683.801 bits suman un 66,63 % menos que enviar todas las alarmas sin comprimir. Se excluyen peticiones, protocolo, latencia, captación y cálculo local. No se midió un ahorro físico de sensores. El exceso observado fue de 3.616 lecturas.

Un segundo cálculo independiente comprueba C(x) para estos OR. Cada ventana negativa obliga a cero todos sus bits. Cada cero restante es imprescindible porque se puede cambiar a uno sin alterar los resúmenes. Cada uno que nunca es el único positivo de una ventana es imprescindible porque se puede cambiar a cero. Revelando esos bits se conocen todos los ceros y cada uno restante se deduce de su ventana testigo. Esto también vale para hiperaristas OR de forma arbitraria.

## Reproducción

Desde esta carpeta con Python 3, NumPy y sin desactivar las aserciones

    python ensayos.py
    python electricidad.py

Los JSON incluyen tiempos de pared de cada fase, en una pasada, sin comparar velocidad entre máquinas. El segundo script admite como argumento una ruta alternativa a Interacciones_IX.zip. La consulta en línea cuenta solo accesos a coordenadas. Las verificaciones posteriores reutilizan la respuesta reconstruida.
