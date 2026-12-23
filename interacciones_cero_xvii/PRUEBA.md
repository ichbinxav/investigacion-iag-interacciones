# Cero XVII: certificados exactos y límites

**Objeto:** ordenar los tres mayores productos escalares reales entre filas y un estado binary32 finito; gana el ID menor en empate. Un estado de una red ya calculado es una entrada, no se certifica el resto de la inferencia. No se aprende de consultas ni se modifican los pesos. El eje histórico se hereda de XV/XVI; la base se calcula solo a partir de W. Un índice necesita una construcción, que se cobra.

## 1. Dominancia algebraica

Si una fila es combinación convexa de un conjunto de otras filas, al menos una de estas tiene producto escalar no menor para cualquier x. Para top-k hace falta k testigos distintos. Si existen k conjuntos disjuntos, cada uno certifica la misma combinación convexa y todos sus IDs son menores al de la candidata, hay k filas que la preceden, incluso en empate. Se implementa el caso verificable de pares simétricos con pesos 1/2: 2w_i=w_j+w_l. No se propone que encontrar los conjuntos sea gratis ni que existan siempre. Los enteros de dominancia.py representan floats como múltiplos de 2^-149; la igualdad se comprueba sin tolerancia.

## 2. Familias de dependencias lineales

Si w_i=b+t_i d en una familia, su orden por producto escalar coincide con el de t_i si d·x>0, el orden opuesto si d·x<0, y el de ID si es cero. Por tanto basta retener la unión de los k primeros, los k últimos (orden inverso de t, desempate por menor ID) y los k menores ID. Cada eliminado queda detrás de k candidatos retenidos de su propia familia, incluso al unir familias. Tamaño ≤3k. Se obtiene una dirección primitiva mediante máximo común divisor exacto de diferencias con un ancla. Se usa una proyección en dos coordenadas únicamente para reunir posibles familias: una recta común nunca cae en cubos distintos. Si el cubo es pequeño se conserva íntegro; los grandes se verifican en todas las coordenadas. Esto no enumera todas las rectas posibles ni todos los politopos.

Más generalmente, rango afín r implica que existen c_i y una matriz B de r columnas tales que w_i=b+B c_i. Entonces w_i·x=b·x+c_i·(B^T x), de modo que basta r información lineal para obtener todos los rankings, siempre que las operaciones sean exactas. Recíprocamente, para conservar **todas las diferencias** w_i·x−w_0·x mediante una representación lineal de dimensión r, el núcleo del mapa debe estar en el núcleo de la matriz de diferencias; por rango-nulidad, r no puede ser menor que el rango de esa matriz. Esta cota no es una cota sobre cualquier algoritmo que solo devuelva top-3.

Se escala W por 2^149 y se calcula un rango modular sobre el primo 65521. Un menor no nulo módulo p es un entero no nulo, de modo que un rango modular de 512 prueba que el rango afín sobre Q es 512 (no solo una SVD aproximada). No hay proyección lineal fija a dimensión <512 que conserve todas las diferencias de este cabezal.

## 3. Factorización residual y certificado colectivo

Se eligen m,u,a_i,B,C_i y h. No es necesario que B sea ortogonal ni que h o a sean proyecciones exactas. Definimos las cantidades reales:

    v=x−hu, y=B^T v
    E_i=w_i−m−a_i u−B C_i
    w_i·x=h(w_i·u)+m·v+a_i(u·v)+C_i·y+E_i·v

Cada fila tiene tres grupos de coeficientes g, de tamaños 256,128,128. Sea R_ig una cota de ||C_ig||, e_ig de ||C_ig−s_ig q_ig||, N_g de ||y_g||, d_g de ||y_g−t_g z_g||. Las escalas son positivas, y los códigos enteros en [−127,127]. Una cota de cualquier grupo todavía cerrado es R_ig N_g. Un grupo abierto satisface, por identidad y Cauchy,

    C_ig·y_g ≤ s_ig t_g (q_ig·z_g) + e_ig N_g + (R_ig+e_ig)d_g.

El error de reconstrucción se cubre por ||E_i|| ||v||. El término m·v+a_i(u·v) se acota superiormente por O=m·v+max|a| |u·v| (con margen numérico). La proyección de la fila tiene intervalo [L_i,H_i]. Sea P_i=max(hL_i,hH_i). El techo inicial es O+P_i+||E_i||||v||+Σ_g R_ig N_g. Al abrir cada grupo se sustituye su sumando por el techo más informado. Cada techo es válido de manera independiente, aunque no sea monótono. Para un grupo de hasta 64 filas se almacena max H, min L, max ||E|| y max R_g. Sustituir en el techo inicial cubre simultáneamente todos los integrantes, sin leer sus metadatos ni códigos. Si el techo < suelo del tercero se descarta la familia o fila; en empate se conserva. El suelo procede de top.hpp de XI, comparación por intervalos y enteros exactos en caso de solapamiento. Inducción: las filas rechazadas nunca entran en el top-3 final. No se presupone que los residuos de grupos sean independientes; Cauchy es válido incluso con dependencias adversas.

## 4. Contrato numérico de la aceleración

Supuestos: binary64 redondeo al más próximo; sin FTZ/DAZ, sin fast-math; BLAS suma productos en binary64 con a lo sumo 1024 operaciones redondeadas en la ruta de cada contribución (FMA es admisible), norma euclídea por cuadrados/suma/raíz, finitud, sin desbordamientos. No se verifica formalmente la biblioteca subyacente ni la CPU. El motor restringe |W|,|u|≤1, |a|≤32, |C|≤4, |B|≤2, |x|,|h|≤1024; ||E|| certificado ≤1. m es binary32 y |m|≤1. La matriz propia es inmutable. La validez no depende de la precisión del eigensolver: se usan B y C almacenados, y se verifica su residuo. Se aplica γ_1024<2^-42 y γ_512<2^-43 (unidad 2^-53). Los productos exactos de dos binary32 solo necesitan la segunda cota de suma.

- R y C B^T en reconstrucción: los productos de dos binary32 son exactos en binary64; suma absoluta ≤512·4·2=4096. El error de la suma más las restas es <2^-30 por componente. Para E se añade 32·2^-30 (32>sqrt(512)) a la norma expandida.
- W·u: error ≤512·2^-43<2^-30. Se usan extremos con nextafter hacia fuera.
- v=x−hu: producto exacto, |v|≤2048, error por componente ≤2^-41. El margen de norma 32·2^-30 lo excede. y=B^T v: error ≤2^21·2^-42 + 512·2·2^-41 <2^-18 por componente. Se añade 16·2^-17 a las normas por grupo para cubrir y, la representación de t*z y su resta. Para el término O, el error de m·v y u·v con v redondeado es <2^-18 cada uno (cota de suma absoluta 2^20 y error de v ≤512·2^-41). Se añade ese margen a |u·v| antes de multiplicar por max|a| y al término m·v. La aritmética escalar restante se cubre en el margen final.
- Norma: la expansión relativa 1+2^-40 supera γ de la suma de cuadrados y de raíz. Se añade un mínimo normal de binary64 y se redondea hacia fuera. Los q*s con escala binary32 son exactos en binary64; se añade 2^-40 a la norma del error para cubrir las restas.
- El acumulador VNNI no saturado suma productos de int8 por uint8. |suma|≤256·127·255<2^23. Se resta 128·Σ q para recuperar q·z. Entero exacto, sin overflow.
- Cotas de los operandos finales: ||v||<2^16, |h H|<2^20, |O|<2^26, |y_j|≤2^21+1, N_g,d_g<2^26, R_g≤65, e_g≤129, |s|≤0,032, |t|<2^15. El valor absoluto de cada grupo abierto, sumando módulos por separado, es <2^35/2; la suma de módulos de todos los grupos más el término común es <2^36 (usando la cota más ajustada s·|q·z|·t<2^32 y (65+129)·2^26<2^34 por grupo; para e_g puede usarse e_g≤1 ya que el redondeo al int8 con escala max/127 deja error ≤0,017 por coord, incluso tras el mínimo 2^-120). Cada camino por las operaciones escalares del techo usa menos de 64 operaciones; error <γ_64·2^36<0,00049. El margen 0,001 añadido al término inicial domina ese error, incluyendo el redondeo de la propia suma del margen. El margen no fue calibrado por las respuestas del modelo.

Fuera del dominio, universal.py usa la referencia entera de X para binary32 finitos de cualquier dimensión. No promete aceleración en ese modo. Sin contrato de BLAS/hardware no se afirma exactitud universal de la vía rápida. Los dominios de XI y XVII son distintos.

## 5. Qué no puede prometerse

Si una entrada arbitraria no inspeccionada puede cambiar y altera el resultado sin cambiar ninguna observación obtenida, un algoritmo que se detenga no puede distinguir las dos entradas. Ejemplo: máximo de una lista sin restricciones, valores no observados sin cota. El adversario puede colocar el ganador en la última posición. Los certificados colectivos cambian las observaciones disponibles, pero construirlos también cuesta. No se deduce mínimo absoluto universal, aceleración universal ni acceso sublineal sin estructura o resumen. En esta prueba hay rango completo y la poda colectiva real es débil; la reducción progresiva es útil pero no convierte el cabezal en un sistema de rango bajo exacto.
