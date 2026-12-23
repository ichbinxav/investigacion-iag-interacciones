# Redondeo conjunto y certificado de soporte

x fijo antes de sortear A, 256 posiciones, s≤15 no nulas, módulo [80,120]. Las 100 filas de A tienen bits iid justos. Ruido total ≤1 por suma válida y hasta cuatro respuestas arbitrarias. Sin saturación de sumas válidas. Aceptar cualquier z con ≤15 entradas no nulas de módulo 82,91,100,109,118 y discrepancia |Az−y|≤38,5 en al menos 96 filas. La cuadrícula se aplica también con signo negativo.

## Existencia

Saturar al extremo de la rejilla las t coordenadas exteriores a sus intervalos. Cada una aporta a lo sumo 2 en su dirección. En las n=s−t restantes emplear coordenadas con signo, entre nodos consecutivos distantes 9, con fracciones ordenadas p1≥...≥pn. Probar redondear las primeras r hacia arriba y las demás hacia abajo. En r=0 el exceso total del redondeo sobre x es como mucho 2t≤30. En r=n el defecto total es como mucho 2t. Escoger el primer r con defecto ≤37,5. Si r>0 y el exceso también superara 37,5, con a y b contribuciones exteriores al exceso y defecto, se tendría

    9r(1−pr) > 37,5−a
    9(n−r+1)pr > 37,5−b

La segunda desigualdad procede del defecto en r−1. Sumando tras dividir por los respectivos factores de tamaño se requiere (37,5−a)/r + (37,5−b)/(n−r+1) < 9. Su mínimo para a+b≤2t se alcanza asignando todo el error exterior a uno de los lados. Por simetría y n≤15−t basta comprobar los 120 pares t=0..14, r=1..15−t. El mínimo es 9,375. Contradicción. Si r=0 o n=0 la conclusión es inmediata. En un valor exacto de la rejilla basta conservarlo, ya que las fracciones cero nunca hacen falta para bajar el defecto. Cualquier suma de subconjunto queda por tanto entre −37,5 y 37,5 de su valor real y el ruido añade como máximo 1. Existe un testigo aun con cuatro fallos.

## Exclusión probabilística de soportes falsos

Un testigo erróneo comparte q posiciones, tiene w nuevas y r signos invertidos en las comunes. h=s−q+w+r coordenadas de la diferencia tienen módulo ≥80. Para soportes diferentes s−q+w>0. En al menos 92 filas se requiere |A(x−z)|≤39,5. Fijar los otros bits y complementar los de coeficientes negativos. El intervalo de longitud 79 solo contiene una anticadena de subconjuntos, ya que añadir un elemento aumenta la suma al menos 80. Contando cadenas de prefijos de permutaciones se obtiene la probabilidad máxima p=C(h,floor(h/2))/2^h por fila. Independencia y unión sobre candidatos dan la cota

    max_s Σ C(s,q) C(256−s,w) C(q,r) 5^q 10^w Σ_{i=0}^8 C(m,i) (1−p)^i p^(m−i).

Los índices cubren q=0..s, w=0..15−q, r=0..q y excluyen el soporte correcto. sense.bound usa enteros con denominador 2^(30m). A 100 filas da 0,0005837210474, a 99 da 0,001075116443. El segundo número no demuestra imposibilidad. El evento cubre todos los candidatos, incluso si se probaron muchos sobre el mismo A. Es riesgo incondicional de emitir soporte equivocado para cada señal fija. No asegura signos, amplitudes, tiempo ni ausencia de abstenciones del buscador rápido. El testigo siempre existe, pero una enumeración total aún puede resultar prohibitiva. El modelo presupone una comprobación exacta o márgenes que incluyan el redondeo.

## Descubrir y verificar

Una vez conocido z se comprueba en O(mk) sumas. Para ordenar dos motores con coste de propuesta c1,c2 y éxito p1,p2, coste fijo por intento incluida comprobación y continuación idéntica cuando ambos fallan, la diferencia esperada entre órdenes es c1 p2−c2 p1. Por tanto se prioriza mayor éxito por unidad de coste. No hace falta independencia para este intercambio si las propuestas no cambian de resultado según el orden. Para más etapas reevaluar condicionado al historial. Esto no demuestra optimalidad global de la cascada ni de la búsqueda. Es una consecuencia elemental de coste esperado.

Los dos archivos originales XLIV y XLV acompañan esta entrega. audit/replay.txt reproduce exactamente math45.log con los tres JSON. Para el escenario d=21 el cálculo da 5,11875 % en f=13 y 4,786115 % en f=14. Son límites del análisis histórico, no mediciones de una brecha exacta ni del canal de sumas de LVIII. Formal.lean demuestra la extensión de constancia condicionada a monotonía, cola y coincidencia de extremos. No se recompiló Lean ni se recertificaron todos los certificados numéricos de los que depende la reducción.
