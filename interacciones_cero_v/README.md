# Interacciones Cero V · relevo para Claude

Ejecutar bash interacciones_cero_v/reproducir.sh desde la raíz de esta rama. Con --sin-pesos basta Python 3 y NumPy. Para WL7 se necesitan además SciPy, g++, AVX512VNNI y el entorno de Cero IV. No usar python -O. El guion regenera los JSON. Las pruebas se ejecutaron por componentes, con un hilo BLAS. No se usaron exámenes reservados.

## 1. Mínimo exacto para cualquier número de alarmas

Cada bloque proporciona gratuitamente número, suma S y suma de cuadrados Q exactas. Una consulta revela un valor. Hay que determinar, por posición, todas las comparaciones ≥ h. Admitimos cualquier vector real compatible, sin restricciones temporales, de signo o rejilla. El certificado no comunica información por cómo se eligieron las posiciones.

Para m ocultos, los extremos alcanzables de cada coordenada son
L,U = (S ± √((m−1)(mQ−S²)))/m. Se deduce aplicando Cauchy a las otras m−1 coordenadas, con igualdad cuando son iguales. Por simetría basta y es necesario que [L,U] quede en una sola banda cerrada a izquierda y abierta a derecha. No hace falta que se alcance cada punto intermedio. Con un oculto basta la suma. El programa compara cuadrados enteros con el signo y la desigualdad estricta correspondientes.

**Lema de intercambio.** Existe un conjunto máximo de ocultos consecutivo al ordenar por valor. Tomar cualquier conjunto factible con mínimo a y máximo b. Si falta un índice interior de valor z, considerar F(T)=S²−2ST+mT²−(m−1)Q. Sus raíces son L,U. Al sustituir x por z, cambia en

    (z−x) [2S−2T−m x−(m−2)z].

Si (m−2)z ≤ 2S−2U−m a, sustituir el extremo izquierdo. Si (m−2)z ≥ 2S−2L−m b, sustituir el derecho. En ambos casos F nueva es no negativa en los dos extremos antiguos. Al menos una opción existe porque m(b−a) ≥ 2(U−L). En efecto, promediar (v−a)(b−v) ≥ 0 acota la varianza por (b−a)²/4, luego U−L ≤ √(m−1)(b−a) y 2√(m−1) ≤ m. La media nueva pertenece a [a,b] dentro de [L,U], por lo que las raíces nuevas quedan dentro de las antiguas. La distancia entre índices extremos disminuye incluso con empates. Repetir hasta eliminar los huecos.

Revelar otro valor solo restringe las posibles continuaciones. Por esta monotonía basta avanzar dos punteros y mantener S,Q tras ordenar. Tiempo O(n log n + n log(H+1)) con H umbrales ordenados y aritmética de coste unitario. Espacio O(n). No se reivindica prioridad bibliográfica.

ventanas.py concuerda con enumeración en 12.008 multiconjuntos con sus umbrales y 1.000 pruebas aleatorias. En los 3.909 bloques ambiguos de Interacciones IX obtiene 11.093 lecturas retrospectivas, exactamente como la búsqueda por bandas reimplementada aquí (etiqueta IV). La prueba de escala agrupa artificialmente 2.049.280 valores reales en un solo bloque. El ordenamiento presupone los valores conocidos.

## 2. Adquisición sin futuro

directo.py simula tres alarmas de 7000, 8000 y 9000 con los resúmenes históricos y huecos conocidos. El oráculo solo interviene en la auditoría. IV necesita 19.423 lecturas. Priorizar el umbral más próximo necesita 19.483, el más lejano 19.461, reflejar el extremo 19.508 y actualizar el extremo derecho con la media residual 19.422. Esta última pierde dos en la primera mitad y gana tres en la segunda. Conservar IV. Las respuestas se contrastan con los registros, sin ruido añadido. No se ha medido el coste físico de construir los resúmenes.

## 3. Dependencias entre respuestas

grupos.py admite puntuaciones afines a_i x_g + b_i con un escalar independiente por grupo en [−1,1]. Leerlo resuelve todo el grupo. Desempata el índice menor. Sea w el ganador real. Si se revela su grupo, hay que abrir además cada grupo externo cuya cota superior pueda vencer a w. Eso basta. Si se deja oculto, w debe dominar a sus hermanos en ambos extremos por linealidad. Se deben abrir todos los grupos externos que puedan vencer al mínimo de w y sus valores reales deben quedar por debajo según el desempate. Si falla, esta opción es imposible. El menor plan factible es el certificado óptimo.

En directo elegir la mayor cota superior. Parar si ya está resuelta o domina siempre dentro y fuera de su grupo. En otro caso abrir su grupo. Cada grupo perdedor abierto pudo vencer al ganador incluso fijando a este en su valor real, pues su cota superaba la del ganador. Por independencia, cualquier certificado necesita ese grupo. Solo la apertura del grupo ganador puede sobrar. Por tanto el exceso es a lo sumo uno. En 3.000 pruebas sintéticas con enumeración independiente de subconjuntos y vértices hubo 2.936 óptimos y 64 con una extra. Esto no demuestra la misma cota para sensores con momentos ni para el modelo neuronal.

No existe garantía universal por instancia con consultas individuales. Para OR de dos bits, si se consulta primero el izquierdo, la entrada (0,1) obliga a leer ambos aunque bastaba revelar el derecho. Invertir los bits cubre el otro orden. Aleatorizar tampoco garantiza acertar siempre.

## 4. WeightLab 7 safe de 70M

capas.py y capas.cpp reconstruyen las 24 matrices internas desde códigos E8 duplicados en int8, escalas y excepciones FP32. Se cotejan todos los bytes al cargar. La generación incremental usa bloques de hasta 1 MiB. Los arrays persistentes pasan de 116.746.456 bytes en IV a 60.320.448 en V frente a 281.706.496 expandidos en FP32. Se excluyen caché KV de 6.291.456 bytes, objetos, temporales y pico de carga. No es el tamaño de disco ni la memoria total. WL7 safe ya estaba cuantizado.

comparar.py verifica huellas de estados finales usados para elegir tokens y decisiones en 63 prefijos históricos de WikiText-2 de 16 tokens, 32 pasos voraces cada uno. Directa usa pesos expandidos y producto de salida acumulado en FP64. IV y V usan la prioridad de IV. Una pasada por partición con orden invertido, sin prueba ciega ni garantía de velocidad en otro equipo. Ver comparativa.json.

## 5. Menos refinamientos

escala.cpp prueba 35 escalas del vector de entrada, elige el menor residuo cuadrático del primer nivel y conserva las cotas y desempates de IV. No consulta nuevos pesos para elegir escala. refinar.py reproduce los 2.016 tokens. Primer refinamiento 36.145 → 33.461 y final 495 → 477, aunque en audit los finales suben de 235 a 237. Se sigue examinando inicialmente todo el vocabulario. El margen numérico heredado no es una demostración universal.

## 6. Compatibilidad y siguiente ejecución

lote.py conserva la aritmética por lotes de WL7, reconstruye una matriz interna a la vez y calcula la salida FP32 por 1.024 filas con desempate estable. Frente al lote original, estados idénticos y cero discrepancias de ganador en 8.064 posiciones. El control expandido coexiste durante la auditoría. Esta vía usa códigos de salida int8 y no acelera el modo incremental. Las cuatro discrepancias históricas entre lote e incremental siguen siendo una limitación entre modos.

Para Claude queda repetir sobre hardware GPU con pesos autorizados de 1B y 7B. Adaptar dimensiones y formatos antes de ejecutar, medir pico de memoria, caudal y calidad frente al modelo previo a cuantizar con datos inéditos. Aquí no se dispuso de GPU ni acceso operativo a Leonardo.
