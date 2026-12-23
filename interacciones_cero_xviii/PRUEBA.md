# Cero XVIII — certificados de planos, familias y transporte

## Objeto y contrato

Se ordena top-3 de productos escalares reales entre filas y consulta binary32 finitas, con ID menor en empate. XI certifica los productos completos mediante intervalos y enteros exactos de 576 bits. No se certifican las operaciones de las otras capas de la red ni se pretende una cuantización nueva de los pesos del modelo. Los códigos únicamente filtran candidatos. La matriz propia se conserva inmutable. El cálculo no ajusta parámetros a las consultas ni utiliza exámenes reservados.

Vía acelerada principal: 512 componentes, al menos 64 filas y múltiplo de 16, |w_j|,|m_j|,|u_j|≤1, |x_j|,|h|≤1024; binary32 y binary64 IEEE, redondeo al más próximo, sin FTZ/DAZ, fast-math ni reasociación. Hardware AVX512F/VNNI. Python/BLAS en binary64 estándar (una suma de 512 productos, como máximo 1024 operaciones redondeadas en ruta) para transformaciones opcionales. No hay verificación mecánica de CPU, compilador ni BLAS. universal.py ofrece referencia entera fuera del dominio rápido; en hardware no compatible debe forzarse accelerate=False.

## 1. Identidad residual y dos planos de cuatro bits

Elegidos m,u,a_i,h, sin que deban ser proyecciones exactas:

    v=x−hu
    A_i=w_i−m−a_i u
    w_i·x=h(w_i·u)+m·v+a_i(u·v)+A_i·v

Se conserva un techo O sobre m·v+max|a| |u·v|, un intervalo [L_i,H_i] para w_i·u y P_i=max(hL_i,hH_i). La escala s_i≥0 se obtiene de A_i, un código q_i en [−127,127] aproxima A_i/s_i. Sea t≥0 y z∈[−127,127]^512 la codificación de v. Cualesquiera elecciones son válidas si se certifican sus errores reales.

Escribimos n=q+128, H=n>>4, J=n&15; ambos nibbles H,J pertenecen a [0,15]. Definimos q0=16H−120, q1=J−8. Entonces **q=q0+q1** exactamente. El primer plano permite aproximar con q0; el segundo recupera q. Para cualquier código p que represente q0 o q:

    E_p=||A_i−s_i p||
    Q_p=||s_i p||
    N=||v||; e=||v−t z||
    w_i·x ≤ O+P_i+s_i t (p·z)+ E_p N + Q_p e.

Demostración: A_i·v=(s_i p)·(t z)+(A_i−s_i p)·v+(s_i p)·(v−t z). Cauchy, sin exigir independencia de errores. Ambos planos producen techos independientes. Si ambos se leen se puede usar su mínimo. El cálculo integer SIMD recupera exactamente q0·z=16(H·z)−120Σz y q·z=q0·z+J·z−8Σz. |H·z|,|J·z|≤512·15·127<2^20; |q0·z|,|q·z|≤512·127²<2^23. No hay overflow de int32 ni conversión inexacta a float32 de los productos enteros finales. La evaluación vectoriza 16 filas por bloque, almacenadas transpuestas, evitando 16 reducciones horizontales.

Se empieza comparando 64 semillas distintas, luego se descarta solo cuando un techo queda **estrictamente por debajo** del suelo certificado del tercero. El suelo usado es una cota inferior del tercero de las filas vistas; el tercero global no puede ser menor. Si se rechazan nibbles o filas, cada omitido está necesariamente por debajo de tres candidatos ya inspeccionados. Añadir candidatos nunca invalida la exclusión. Las igualdades pasan a XI.

## 2. Familias multidimensionales, sin abrir miembros

Se agrupan hasta 64 filas después de semillas. Se almacena max H_i, min L_i, max R_i, min R_i, donde R_i es el techo almacenado de ||A_i||. Además, por cuatro grupos de coordenadas g se guarda S_g=max_i ||A_ig|| (con redondeo superior).

    U_0=O+max(h max H_i,h min L_i)+max R_i N
    U_1=O+max(h max H_i,h min L_i)+Σ_g S_g N_g

Para h>0, cualquier λ≥0 y J_λ=max_i(H_i+λ R_i) da

    h H_i + N R_i ≤ h J_λ + (N−λh)R_i.

Si N−λh es positivo se sustituye R_i por su máximo; si negativo por su mínimo. Esto es riguroso porque R_i es el mismo número almacenado en el resumen y en J_λ, no la norma real. Se construyen tres J_λ (0,125;0,25;0,375). El mínimo de cinco techos sigue siendo techo, incluso con dependencias arbitrarias. No requiere abrir código ni metadatos de los miembros. En la variante de rotación también se probó una caja de ocho proyecciones con norma del resto; no fue el ganador en velocidad.

## 3. Transporte entre consultas (sin aprendizaje)

Cada familia conserva U anterior, una cota sobre max_i w_i·x_old; esta puede obtenerse por el certificado colectivo, por un máximo de los techos individuales de los planos, o por el mínimo de ambos. No se exige consultar exactamente cada fila para guardar U.

Para cualquier α>0, Δ=x−α x_old:

    w_i·x = α w_i·x_old + m·Δ + a_i(u·Δ)+A_i·Δ
    ≤ α U + m·Δ + max|a| |u·Δ| + Σ_g S_g ||Δ_g||.

Se elige α=h/h_old en binary64 cuando cae en [1/2,2]; no tiene que ser una razón exacta, la identidad vale para el α almacenado. Si el signo cambia o sale del intervalo no se reutiliza el certificado. Se transporta de forma transitiva hacia la consulta actual, renovándolo con los techos de planos si se abre la familia, y se intersecta con el techo estático. El historial contiene únicamente una consulta previa y cotas válidas para esa consulta, no parámetros entrenados. La implementación temporal solo activa el transporte en coordenadas originales, factor 1, sin error adicional de rotación. Un objeto temporal se usa secuencialmente (no concurrentemente). Se cuentan familias descartadas adicionalmente por transporte.

Caso exacto adicional: vector nulo implica IDs [0,1,2], antes de construir el índice. Dos consultas que son múltiplos **positivos** de un mismo vector conservan todo el orden. Para binary32 se representa cada componente como entero por 2^-149; dividir por el MCD de módulos preservando signo produce una clave proyectiva exacta. La misma clave permite devolver la respuesta previa sin consultar ningún peso. No se aplica para múltiplos negativos.

## 4. Reducción dimensional condicionada

En las variantes dinámicas se reordenan bloques de coordenadas según la consulta; en fino.cpp se usan 32 bloques de 16 y cuatro etapas de 128. Si I son las coordenadas abiertas, se tiene

    p·z ≤ Σ_{j∈I} p_j z_j + sqrt(Σ_{j∉I} p_j²) sqrt(Σ_{j∉I} z_j²).

Los sumandos cuadrados de los códigos int8 son enteros, y Σ p_j²≤512·127²<2^24, exactamente representable en float32. Se restan las sumas de bloques abiertos de un total integer; la cola es no negativa. Maximizar la energía de z abierta a cardinalidad fija selecciona las mayores |z_j| (argumento de intercambio: sustituir un |z| menor seleccionado por uno mayor no seleccionado nunca disminuye energía). Para grupos iguales se aplica el mismo argumento a sumas de cuadrados. Esto minimiza la norma residual del **vector de consulta** para esa cardinalidad, no demuestra el mínimo número de lecturas para resolver un ranking arbitrario. La ordenación alternativa ponderada por energía de los pesos se ensayó también. Por coste de memoria/CPU estos motores no son la selección por defecto.

Rotación opcional: B binary32 elegido por descomposición espectral de W, sin entrenamiento sobre estados; δ=||I−BB^T||_F acotado y exigido ≤0,001. No suponemos ortogonalidad exacta. Entonces ||B||₂≤sqrt(1+δ) y

    |w·x − (B^T w)·(B^T x)| ≤ δ ||w|| ||x||.

La conversión de los productos binary64 a binary32 añade error de cada vector como máximo sqrt(512)·2^-23·sqrt(1+δ) veces su norma (más subnormales). Una cota más ajustada por norma: cada coordenada es un producto escalar de binary32, con error de suma ≤γ_512 ||w|| ||B_j||; el redondeo final tiene error ≤2^-24 times |(B^T w)_j| más error diminuto. Sumando en norma, el error de transformación es ≤(2^-24+sqrt(512)·γ_512) sqrt(1+δ)||w|| + allowance subnormal, por lo que ambos productos y su término cruzado quedan holgadamente por debajo de 2^-17 ||w|| ||x||. δ se calcula con padding 2^-29, suficiente porque los productos de dos binary32 son exactos, se comprueba suma de cuadrados de cada fila ≤2, por lo que su norma cuadrada real es <2,001, y el error de cada suma <2^-43·2,001; 512 veces esa cota es <2^-29. La base está construida por eigensolver simétrico; el chequeo de defecto y rango finito es el contrato, no la calidad de la selección de base.

Se escala W transformada por potencia de dos f para que |W'|≤1, y se compara con el suelo original dividido por f, exacto en binary64 en su rango. Se añade extra=(δ+2^-17) max||w|| ||x||/f más un margen absoluto 2^-100/f para subnormales. Los productos completos se calculan siempre con W y x originales. Si algún límite rápido falla se recurre a entero en universal.py.

## 5. Márgenes aritméticos

Las siguientes cotas se refieren a planos.cpp y temporal.cpp, núcleo final. Unidad u64=2^-53, γ_512<2^-43 para suma de 512 productos exactos, γ_1024<2^-42 para cuadrados y suma. a es binary32 y |a|≤1024, r y v tienen módulos ≤1026 y 2048 respectivamente.

- w·u es suma de productos binary32 exactos en binary64, error <2^-30; extremos L/H se redondean hacia fuera en binary32.
- Cada componente de A o v se calcula con productos exactos y dos restas como máximo; error <2^-40. Para cada norma se usa sqrt de suma de cuadrados, factor 1+2^-40 y padding 2^-24, mayor que sqrt(512)·2^-40. Esto cubre también restas del residuo cuantizado y raíz. Los productos de escala binary32 por código int8 son exactos en binary64. Se redondea techo hacia arriba.
- O se calcula sobre v aproximado: error de m·v y u·v <2^-18 cada uno (suma absoluta ≤2^20, γ_1024<2^-42 más 512 errores de componentes). Se añaden los márgenes antes de formar O. El error escalar subsiguiente se incluye en el margen final.
- Los productos/ sumas en los techos finales FP32 no superan 64 operaciones redondeadas por ruta y no desbordan en el dominio. El factor 2^-17 excede γ_64 de binary32 (<2^-17), y mag es una cota de la suma de módulos de términos: incluye |O|, |h| max|H,L|, maxR N, maxE N, maxQ e y 2·512·127² |t| maxs, más 1. Se usa 2^-17(mag+extra)+2^-20+extra añadido al techo. Los máximos de metadatos se obtienen durante construcción. El padding absoluto cubre subnormales; el cast de suelo exacto a FP32 se redondea abajo. Los techos de familia en FP64 comparten margen, y los J_λ tienen padding 2^-30 antes del cast. No hay margen calibrado con aciertos.
- Para transporte α∈[1/2,2], |Δ|≤3072 y error de cada componente binary64 <2^-38. Los mismos paddings de O/norma cubren errores del cálculo de Δ con α almacenado. Se añade 2^-40 veces suma de módulos de los términos transportados, más 1 dentro del factor, superior al error de las escasas sumas y productos binary64.
- GEMV de control: una suma de 512 productos en FP32, máximo 1024 redondeos por ruta, γ_1024<2^-13. ||w|| ||x|| acota suma de módulos por Cauchy. e=max||w|| ||x|| 2^-13 + 2^-100 (redondeo superior). Si puntuación aproximada+e < tercero aproximado−e, no puede entrar en top-3. Se resuelve exactamente el resto. Se presupone BLAS FP32 conforme al contrato, no TensorFloat ni aritmética de menor precisión.

## 6. Selección certificada de vía y coste

Un bloque tiene 16 filas; leer el segundo plano cuesta 16·256=4096 bytes de código. Si solo sobreviven 1 o 2, comparar exactamente esas filas cuesta 2048 o 4096 bytes de pesos y evita leer el segundo plano. Modo 0 elige la vía que limita los bytes de la siguiente operación por esa desigualdad; no afirma menor latencia ni menor coste global a posteriori. Modo 1 siempre refina el segundo plano si es necesario; fue más rápido en el piloto. La regla es independiente de entrenamiento.

Si se conocen costes FIJOS de construir B, consulta directa d e indexada c<d, para Q consultas la elección óptima entre los dos métodos es min(Qd,B+Qc). Si Q es desconocido, alquilar durante floor(B/(d−c)) consultas y construir después garantiza coste total ≤2 veces el óptimo: con Q menor al umbral conviene alquilar, con Q mayor el competidor paga B+Qc y el algoritmo paga como máximo B+Qc+B. investment_threshold implementa esa regla; el coste de reloj real es variable y no se presume conocido. LazyExactRank permite ejecutar umbral y evita construir en consultas nulas. No se ha medido como parte de la generación principal.

## 7. Límite universal

No existe garantía de sublinealidad sobre entradas arbitrarias sin índice o restricciones. Basta una consulta x=e_j, todas las filas vistas con componente j=0 y una fila no inspeccionada: puede tener componente 1 sin cambiar observaciones; el ganador cambia. Un resumen certificado evita lecturas posteriores, pero se debe obtener de alguna fuente y tiene coste. Si se exige conservar todas las diferencias lineales, XVII certificó rango 512 de esta matriz; no hay reducción lineal fija exacta por debajo de ese rango. Ni el transporte ni planos contradicen esos límites. En dominios estructurados se logra descartar familias enteras; en WeightLab el primer plano sigue abriendo casi todas las filas. El mínimo absoluto global, la velocidad universal y dependencias sin ninguna estructura siguen sin demostrarse.
