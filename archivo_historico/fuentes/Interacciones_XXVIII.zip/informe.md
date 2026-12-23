# Interacciones XXVIII · Medir para decidir y medir para localizar

Xavi Martínez Contero · Nota de investigación para revisión · 21 de diciembre de 2026

## 1. Qué se puede demostrar

Sea x una cadena binaria arbitraria de n posiciones. Se piden todas las ventanas consecutivas de ancho w, con 1 ≤ k ≤ w ≤ n. Cada respuesta indica si hay al menos k unos. Se permite elegir cualquier posición en cualquier momento, a coste unitario y sin ruido. No hay promesa sobre x. Para cada entrada, C(x) es el número mínimo de bits de x que fijan todas las respuestas frente a cualquier completación. Buscamos R = min_A max_x [Q_A(x) − C(x)] entre algoritmos deterministas exactos. No es el mínimo coste esperado.

### Certificado múltiple para cualquier k

Una ventana requiere k unos o w−k+1 ceros. Sin ninguno de los dos, completar con todo ceros o todo unos produce respuestas distintas. Con la entrada conocida, se recorren las ventanas por extremo derecho creciente y se añaden los testigos del signo requerido que falten, desde la derecha. Esto calcula C exactamente. Por inducción, tomemos un óptimo que contenga lo ya elegido. Cada testigo nuevo ausente del óptimo sustituye a uno del mismo signo que sobra respecto a la selección previa, en esa ventana y más a la izquierda. Las ventanas anteriores ya están cubiertas y toda ventana posterior que incluya el sustituido incluye su reemplazo. El intercambio conserva el tamaño. Esto también vale para familias de intervalos con demandas diferentes y coste uniforme.

### Teorema para OR y AND, todo n y w

R = (w−1) floor((n+1)/(w+1)). Lo alcanza medir de derecha a izquierda en la primera ventana pendiente. Para AND se intercambian ceros y unos.

**Cota inferior.** Situar m = floor((n+1)/(w+1)) bloques de ancho w separados por un uno, con unos en el resto. Dentro de cada bloque el adversario devuelve ceros hasta la última posición consultada, donde devuelve uno. Cada bloque es una ventana que obliga a llegar a su última consulta. Todas las ventanas son positivas, pues las que cruzan contienen un separador. Los positivos medidos bastan como certificado. Sobran al menos m(w−1) lecturas.

**Cota superior.** Numerar posiciones desde 1. Cada positivo descubierto es el más a la derecha de la primera ventana aún abierta. Tras hallarlo en p se salta al inicio p+1, y tras una ventana negativa se avanza un inicio. No queda ningún positivo conocido a la derecha de p. Por el intercambio anterior el número de positivos medidos es mínimo. Todos los ceros de ventanas negativas son obligatorios. Solo pueden sobrar ceros recién consultados en búsquedas exitosas.

Sean p₀=0 y pᵢ los positivos hallados en orden. Si no hubo ventanas negativas desde el positivo anterior, el extremo de la búsqueda i es pᵢ₋₁+w y se leen como mucho w−(pᵢ−pᵢ₋₁) ceros nuevos. Tras una negativa solo se abre una posición nueva, por lo que un éxito inmediato cuesta cero ceros y el salto desde el positivo anterior es al menos w+1. Esto incluye negativas iniciales.

Agrupemos éxitos consecutivos por parejas. En una pareja sin negativas antes ni entre ambos, el segundo positivo queda estrictamente más allá del extremo explorado por el primero, pues todo lo que había desde el primer positivo hasta ese extremo ya era cero. La suma de los dos saltos es al menos w+1 y la pareja cuesta como mucho w−1 ceros. Si hubo negativas en cualquiera de los dos tramos, un salto ya mide al menos w+1 y uno de los éxitos no cuesta ceros. Tras j parejas se alcanzó como mínimo j(w+1). Un éxito impar final exige espacio para otra ventana de ancho w desde el último positivo. Por tanto hay a lo sumo m parejas contando la incompleta. Queda probada la igualdad.

### Cotas para todo umbral y tamaño

Por complementación sea a=min(k,w−k+1), d=w−a. Se cumple

d floor((n+a)/(w+a)) ≤ R ≤ n − a floor(n/w).

Para la inferior, usar bloques de w separados por a unos. En cada bloque responder d ceros y después a unos según el orden de consulta. Cada bloque fuerza w lecturas. Una ventana que cruza el separador completo tiene a unos. Si solo toma j posiciones del separador, pierde a lo sumo j unos del bloque y recibe j. El relleno final de unos funciona igual. Basta conservar los positivos medidos. Para la superior, las ventanas disjuntas exigen al menos a pruebas cada una.

**Otro caso exacto.** Para n entre w y w+2, R=d para todo k. Los extremos ya se deducen del teorema (w=1 es trivial). Para a≥2, si C≥a+2 basta contar n. Si C=a todas las ventanas usan los mismos a testigos de igual signo en su intersección. La primera búsqueda desde la derecha encuentra a testigos comunes y termina en ≤w consultas. Si C=a+1 solo podría violarse la cota consultando las w+2 posiciones. Un certificado mixto costaría al menos w+1>a+1. Con las tres respuestas iguales, para leer todo deben leerse las w posiciones iniciales, pues la posición 1 caduca. Quedan exactamente los testigos necesarios en la primera ventana, incluido el primero. La segunda debe recuperar el perdido en la posición w+1. Para que haga falta consultar w+2 también debe salir un testigo en la posición 2. La primera ventana obliga a conservar ambos, y la tercera requiere al menos a testigos adicionales. Contradicción.

### Lo que sigue abierto

Para 1<k<w, escribimos n−w=q(w+1)+r, 0≤r≤w. La fórmula candidata es

R = d(1+q) + min(d,max(0,r−2)).

La hipótesis adicional es que la regla de la derecha alcanza R. Se ajustó a los resultados pequeños. El programa dp.cpp resuelve el juego exacto con estados ternarios. Al certificar todas las ventanas devuelve el número leído menos el mínimo C entre completaciones. Antes de certificar minimiza sobre posiciones libres el máximo de los dos hijos. La inducción sobre posiciones libres demuestra esta recurrencia para cualquier tamaño. El coste exponencial impide extrapolar su ejecución. La poda solo omite ramas que no mejoran el mínimo y conserva ambas ramas de la regla evaluada.

En exact.csv hay 442 casos con n de 2 a 13, w de 2 a n y todo k. Regla y óptimo coinciden. En stress.csv se recorren todos los vectores para 696 configuraciones hasta n=19, usando simetría por complemento. Son 94.022.316 pares configuración-entrada. El peor exceso de la regla coincide con la fórmula correspondiente en todos. Este segundo ensayo no optimiza sobre árboles rivales. Falta la demostración general.

## 2. Seis vías experimentales

Se reutilizan los diez NPZ de Interacciones XV y XXVII. En cada fichero se toma desde split hasta el final, hasta 120 bloques completos disjuntos de 128 posiciones equiespaciados en orden de archivo. Son 975 bloques, 124.800 registros y 3.707 etiquetas positivas, con umbrales de estudio. Las fuentes y etiquetas se describen en procedencia_XV.md. Algunas filas están permutadas, algunos indicadores aproximan directamente el objetivo y no todos se conocen con antelación. El coste del indicador se excluye. Cambiamos la muestra respecto a XXVII y corregimos la parada negativa anticipada para k>1. No procede comparar totales brutos de ambas ediciones.

1. **Estrategia minimax.** todos.py prueba los 16 umbrales de ancho 16 en 1.762.800 decisiones, con verificación de los testigos frente a la verdad completa. Cero discrepancias. Para k=16 bastan 8.379 consultas de la regla reciente, aunque 3.114 positivos individuales quedan sin leer.
2. **Evaluar rivales con información parcial.** Para cada uno de seis órdenes se reproduce su trayectoria mientras las respuestas consten en la memoria. Si se termina, el coste es exacto. Si falta una lectura, el prefijo más uno es cota inferior. Como cota superior se unen, por ventana, los prefijos del orden hasta encontrar en la memoria suficientes testigos de su respuesta. Un rival que llegue a leer fuera del prefijo en esa ventana ya habría visto los testigos y se habría detenido. Este argumento requiere órdenes fijos por ventana, memoria compartida y la misma regla de parada. Se verificaron los 17.550 intervalos frente al coste real. Entre los cinco rivales por bloque se certificaron exactamente 3.176 costes para k=1, 93 para k=2 y 2 para k=8. La información parcial pierde utilidad en estos últimos casos.
3. **Restricciones aprendidas.** Del tramo anterior a split se obtiene el rango de la señal auxiliar observado en positivos. Descartar lo que queda fuera habría evitado 84.741 consultas, perdiendo 8 positivos. Se rechazó como regla de seguridad. Una correlación aprendida puede orientar el orden.
4. **Certificados compartidos.** La referencia retrospectiva de la sección 1 usa las etiquetas completas. Para OR, anchos 16, 32 y 64, cada ventana larga es unión de cortas. Para k=2 y 8 se usa solo ancho 16. Cada tarea tiene su propio presupuesto.

| Umbral | Selector | Mejor fijo global de seis | Certificado mínimo | Positivos sin localizar por selector |
|---|---:|---:|---:|---:|
| 1 | 111.285 | 111.383 | 109.196 | 1.188 |
| 2 | 116.041 | 115.917 | 114.340 | 620 |
| 8 | 72.384 | 72.384 | 70.327 | 1.363 |

5. **Excepciones y pruebas colectivas.** Para recuperar cada etiqueta arbitraria solo con consultas individuales, toda posición sin leer admite dos completaciones indistinguibles que difieren ahí. Hace falta leer n. En cambio, con una consulta OR exacta de grupo, un negativo descarta todo el grupo. Un positivo se divide en mitades. Si la izquierda es negativa y el padre positivo, se sabe que la derecha es positiva. Por inducción hasta los grupos unitarios se recupera exactamente el conjunto. Esto requiere que la prueba conjunta sea fiable y que se pueda volver a acceder al material. En run.py la versión sencilla consulta ambos hijos, con 29.282 consultas automáticas. Completar las alertas k=1 con grupos de ocho sobre lo desconocido costó en total 117.887 consultas. Cuando se quieren todos los eventos, es más eficiente empezar directamente por grupos en esta muestra.
6. **Selección automática.** Para alertas se minimiza la suma de las cotas superiores de bloques anteriores, por fuente y umbral. Se prueban reciente, antiguo, indicador descendente, ascendente y dos rejillas. Se verificaron 488.475 respuestas sin error, solapadas con el ensayo de la vía 1. Para localización individual localiza.py empieza por lecturas unitarias y selecciona por coste acumulado previo entre 15 planes, incluyendo tamaños 2 a 128 en orden de archivo o de indicador. Reconstruir todos los bits permite calcular exactamente los costes de los planes alternativos después de cada bloque. No se pagan lecturas adicionales por ese cálculo. El modo se fija por el objetivo y la disponibilidad de OR, nunca por una conjetura de seguridad.

| Fuente | Filas | Positivos | Consultas automáticas para localizarlos |
|---|---:|---:|---:|
| Acero | 1.152 | 41 | 261 |
| Agricultura | 15.360 | 220 | 706 |
| Aviación | 15.360 | 191 | 939 |
| Banca | 15.360 | 1.782 | 7.870 |
| Electricidad | 15.360 | 0 | 247 |
| Forestal | 15.360 | 82 | 804 |
| Inmobiliario | 12.288 | 599 | 3.096 |
| Joyería | 15.360 | 473 | 2.148 |
| Meteorología | 15.360 | 194 | 656 |
| Vino | 3.840 | 125 | 969 |
| Total | 124.800 | 3.707 | 17.696 |

Cero fallos de reconstrucción. La mejor política global fija retrospectiva empleó 17.052 consultas y la mejor fija por fuente 16.501. La mejor por bloque con información futura usó 16.072. La selección automática no domina. Una evaluación adicional con pesos exponenciales (hedge.py) tuvo coste esperado 22.297,21. Para T bloques fijados de antemano y pérdidas en [0,255] por árbol binario, el exceso esperado sobre el mejor fijo de los 15 es a lo sumo 255√(T ln(15)/2). En efecto, para pérdidas divididas por 255, aplicar el lema de Hoeffding al cambio logarítmico de la suma de pesos y comparar con el peso del ganador da ln(15)/η + Tη/8. Minimizar en η da la cota. Es para la variante aleatoria, no para el líder determinista de la tabla.

El OR se simuló con etiquetas reales completas. Se cuentan 185.898 participaciones de elementos en grupos, frente a 124.800 individuales. La reducción del 85,82 % en llamadas no prueba ahorro económico. Con coste por prueba F más V por elemento incluido y sin otros gastos, hay ventaja si 107.104 F > 61.098 V. En software que necesita obtener los bits para calcular un OR no se evita adquirirlos. No se ha ensayado ruido físico, dilución, costes de clasificación ni acceso repetido en un dispositivo.

## 3. Publicación y reproducción

La contribución candidata es el exceso aditivo determinista para todas las ventanas deslizantes, en especial el teorema OR/AND. Existen antecedentes en evaluación competitiva de umbrales (https://rutcor.rutgers.edu/Milanic.pdf), complejidad por instancia (https://arxiv.org/abs/2309.15026), evaluación estocástica (https://arxiv.org/abs/1303.0726), aprendizaje con realimentación (https://arxiv.org/abs/1502.07617) y pruebas de grupo (https://arxiv.org/abs/1902.06002). No se acredita prioridad. Antes de enviar conviene revisar la prueba con un especialista, ampliar la búsqueda bibliográfica y contrastar el método en datos externos. La conjetura debe quedar identificada como tal. Las pruebas de grupo son conocidas.

Desde el directorio descomprimido, con Python, NumPy y pandas, ejecutar python run.py, python localiza.py, python hedge.py y python todos.py. Compilar con g++ -O3 -march=native dp.cpp -o dp y ejecutar ./dp 13 13 > exact.csv. Compilar de la misma manera stress.cpp como stress y ejecutar ./stress > stress.csv. Finalmente ejecutar python audit.py. No ampliar los parámetros de dp sin revisar memoria, tamaños de tablas y límites de enteros. exact.csv contiene n,w,k,óptimo,regla. stress.csv contiene n,w,k,regla,fórmula,ejemplo en entero con bit menos significativo primero. Los índices c0… se corresponden con el orden de planes de cada script. Los archivos XXVII se conservan como antecedentes y fuente de funciones auxiliares. Las instrucciones históricas de XV se refieren a su archivo original. La validación es interna.
