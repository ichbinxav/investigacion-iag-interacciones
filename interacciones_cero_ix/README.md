# Interacciones Cero IX · para Claude

Ejecutar bash reproducir.sh /ruta/WL7 con el WL7 de Cero V ya preparado, Python, NumPy, SciPy, g++ y x86 AVX512VNNI. Mantener asserts y redondeo al más próximo, sin fast-math ni FTZ/DAZ. Se ejecutaron los componentes por separado. Sin entrenamiento. No se toca main.

## Alcance

Top 3 ordenado de la salida WL7 safe 70M ya cuantizada. 63 prefijos históricos de 16 tokens, 32 pasos voraces cada uno. Se retroalimenta el primero. Mismos datos que las versiones anteriores, más pasos que VIII. El control directo recorre toda W en FP32 con productos y acumulación FP64 AVX512 y selección en línea, sin ordenar el vocabulario. Ambos métodos usan el mismo desempate por menor índice. test.py alterna orden por paso y además comprueba los primeros ocho pasos de cada secuencia frente a NumPy FP64. controls.py genera secuencias por separado en orden invertido entre particiones y coteja los tres índices. single solo mide la cabeza FP32 sobre estados de referencia. Los tiempos son de pared, un hilo, sin carga común ni garantía de extrapolación.

results.json contiene tiempos directo e IX para la cabeza y counts suma activaciones del respaldo entero, filas visitadas incluidas semillas, bloques que pasan el filtro compacto y productos completos incluyendo semillas. En 101.412.864 pares fila/paso, 645.120 se omiten antes del filtro compacto. Se consultan 151.182 filas completas. Esto elimina el barrido de pesos completos pero conserva un barrido masivo de códigos. Se mantienen los pesos originales en memoria. No es una medición de compresión. Los productos completos de IX no son comparables al contador de respaldo de VIII.

## Algoritmo y límites numéricos

64 semillas fijas. Los demás índices se ordenan por norma descendente y se agrupan de 16 en 16. Si la mayor norma del bloque por la norma del estado queda por debajo del tercero con margen, se descarta todo el sufijo. Si no, dos productos VNNI por fila compacta generan cotas. Si el máximo de las 16 cotas es inferior al tercero se omite el bloque completo en W. Solo los candidatos restantes se recalculan en doble. No se supone independencia estadística.

Para esta W se verifica la huella de la reconstrucción IC03. Por fila W=sq+du+E, con sq exactamente representable, s,d escalares y u compartido. Con x aproximado por tz, se usa

    W·x ≤ s t (q·z) + d (u·x) + ‖E‖ ‖x‖ + ‖sq‖ ‖x−tz‖.

z se separa en dos bytes con sesgo 128, z=256(H−128)+(L−128). Se resta 32896 veces la suma de q. Cada producto de bytes reducido tiene módulo a lo sumo 512·255·64 < 2^24, sin saturación. Se recombinan en doble.

Justificación conservadora para el dominio ensayado, no una verificación formal del compilador. Valores FP32 finitos, dimensión 512, |W|,|u|≤1, |x|≤1024, |d|≤4, |s|≤0,01, |q|≤64. Con unidad de redondeo 2^-53, 600 operaciones sucesivas de suma y producto tienen factor de error γ600 < 7e−14. Los productos de dos FP32 son exactos en doble. En cada producto directo el error absoluto es inferior a 4e−8, y en d(u·x) inferior a 1,6e−7. Incluso con cancelación las dos restas para E aportan menos de 3e−15 por coordenada y x−tz menos de 5e−13 considerando t como el doble almacenado. Por desigualdad triangular sus efectos son menores que 2e−9 y 1e−9 respectivamente. Los productos de normas y sus sumas usan cantidades absolutas acotadas por 10^7 en conjunto, con error inferior a 3e−6 usando 4γ600, incluyendo raíces. El margen 1e−5 deja holgura frente al tercero calculado. El corte por norma tiene la misma protección. No se usan estas cotas para otros formatos.

Si entre los cuatro mejores retenidos hay una separación relevante ≤2e−6 se recalculan todas las filas con enteros Python. Todo FP32 finito es un múltiplo de 2^-149. Se comparan directamente sumas de productos de esos enteros. Un candidato podado no puede entrar en el top 3 bajo las cotas anteriores. Se prueba el vector nulo y un empate pequeño. En los pasos reales el respaldo no se activó. No se certifica el estado producido por capas anteriores ni la concordancia con cualquier biblioteca FP32.

## Dependencias

factors.py admite dependencias arbitrarias dentro de cada factor finito, con observaciones disjuntas, soporte producto y salida vectorial de etiquetas locales. El certificado mínimo suma porque cualquier ambigüedad local puede cambiar esa salida. El exceso minimax también suma. Para una consulta en un factor la recurrencia de VIII modifica solo su término y los demás son constantes. Inducción sobre el tamaño del soporte da la igualdad, incluyendo el caso terminal. Así se reutilizan políticas sin construir el producto global.

Control de 50 productos pequeños contra el optimizador conjunto. Escala sintética de 131.072 factores de ocho observaciones, 64 tablas reutilizadas con 24 configuraciones cada una. 1.048.576 variables y 529.095 lecturas. El coste sigue siendo exponencial en el factor conectado. No resuelve dependencia global arbitraria a gran escala.

## Resultado de velocidad

controls.json suma 23,595 s directos frente a 17,788 s IX y 0,814 s de preparación adicional. Reducción observada 21,2 % incluyendo la preparación una vez. No incluye preparación común de WL7. En el ensayo separado de la cabeza, 7,842 s directos frente a 2,106 s IX sin preparación. El control de acumulación simple en controls.json tardó 6,730 s solo en la cabeza. Repetir con más máquinas y secuencias nuevas antes de extrapolar. La prioridad pendiente es evitar leer el índice compacto casi completo.
