# Cuánta información importa para la atención

## Proposición 1 · Clases de equivalencia

Para n claves de d coordenadas y atención sobre las mismas n posiciones, dos matrices producen las mismas probabilidades para toda consulta en un conjunto Q si y solo si las diferencias entre sus filas, proyectadas sobre span(Q), son constantes entre posiciones. En efecto, el logaritmo del cociente de probabilidades i y j es el producto interno de la consulta con la diferencia de claves, dividido por √d. Igualarlos equivale a ortogonalidad frente a Q. Recíprocamente una traslación común de los logits se cancela al normalizar.

Si Q genera todo el espacio y los códigos pertenecen a {0,…,L−1}, hay exactamente [Lⁿ−(L−1)ⁿ]ᵈ clases. Restar el mínimo por columna deja una matriz canónica en la misma rejilla. Cada columna admisible debe contener algún cero. Por conteo y enumeración se necesitan y bastan ⌈d log₂[Lⁿ−(L−1)ⁿ]⌉ bits de longitud fija en el peor caso, sin coste del decodificador común. Con n=1 bastan cero. Para n grande y L fijo el ahorro por elemento tiende a cero. Si se añaden nuevas claves sin aplicar la misma traslación, la equivalencia deja de valer. Para una máscara variable se necesitan comparaciones entre posiciones visibles simultáneamente.

## Proposición 2 · Actualización discreta exacta

Fijados una consulta, una coordenada, escalas y demás contribuciones bᵢ, sea p la atención original estrictamente positiva. Elegimos un código kᵢ en {0,…,L−1} por posición. La contribución al logit es α kᵢ y cᵢ es el código de partida. Para λ≥0 minimizamos

F(k) = log Σᵢ exp(bᵢ+αkᵢ) − Σᵢ pᵢ(bᵢ+αkᵢ) + λ Σᵢ(kᵢ−cᵢ)².

Salvo constante es KL(p || softmax(b+αk)) penalizada. Si α=0 sirve c. Si α<0, invertir los niveles de k y c añade una constante común y permite usar |α|.

**Demostración.** Para S>0, log S = min sobre r>0 de rS−log r−1. La derivada se anula en 1/S y la función es estrictamente convexa. Los mínimos conjuntos sobre r y el conjunto finito de códigos conmutan. Fijado r, el problema se separa. El incremento de coste de j a j+1 en i vale

r exp(bᵢ+αj) expm1(α) − gᵢⱼ, con gᵢⱼ = α pᵢ − λ[2(j−cᵢ)+1].

Es creciente en j. Solo se activan incrementos con g positivo. Al disminuir log r desde infinito se cruza cada umbral

log gᵢⱼ − bᵢ − αj − log expm1(α).

Por tanto, basta ordenar en sentido descendente e inspeccionar los prefijos de esa lista, incluido el vacío. En caso de empate, en el r óptimo cualquier minimizador separado también minimiza el objetivo conjunto. Al volver a minimizar r su valor no puede mejorar el óptimo global. El orden estable es suficiente. La variación de F respecto de cero para un prefijo A es

log1p[Σ en A softmax(b)ᵢ exp(αj) expm1(α)] − Σ en A gᵢⱼ.

La búsqueda cuesta O(nL log(nL)) y O(nL) memoria por coordenada. Cada barrido completo no aumenta el objetivo penalizado para esa consulta. No garantiza el óptimo simultáneo, ni transferencia a otras consultas. La identidad variacional es conocida. La prioridad científica del algoritmo de umbrales sigue abierta. Se probaron 150 casos de cinco posiciones, incluidos empates y signos opuestos, con enumeración completa y discrepancia máxima 4,45·10⁻¹⁶ o menor. El código usa doble precisión, no garantiza estabilidad para logits arbitrariamente extremos. En producción conviene acumular en dominio logarítmico y detectar escalas nulas.

**Contraejemplo de transferencia.** Con dos claves (0,0) y (0,1), una consulta (1,0) tolera reemplazar ambas por cero. La consulta (0,t) pierde su preferencia por la segunda. Si t crece, la KL hacia la uniforme tiende a log 2. Tampoco una mejor KL implica siempre menor error de salida para valores dados. Con tres valores (0,0,1) se puede alterar únicamente el reparto entre los dos primeros sin cambiar la salida.

## Alcance funcional

Para un conjunto finito de comportamientos con distancia métrica y distorsión máxima ε, cualquier subconjunto separado por más de 2ε exige al menos log₂ de su cardinal en bits fijos por modelo en el peor caso, por desigualdad triangular. Una cobertura de radio ε da el límite superior por enumeración de centros permitidos. Se puede usar distancia de variación total máxima entre distribuciones y añadir activaciones normalizadas con pesos no negativos. KL y perplejidad por sí solas no son métricas. El resultado depende del dominio y del decodificador. No demuestra una barrera universal de 1 bit.

Para salidas lineales Y=WX sobre entradas de rango r, con base ortonormal U del espacio generado por sus columnas, WUUᵀX=WX. A igual precisión por escalar, almacenar WU y U ahorra escalares si r(m+d)<md para W de m×d. Es una cuenta en aritmética exacta, sujeta al coste de redondeo y bases, sin garantía fuera del espacio observado. Si X tiene rango completo, desaparece esta vía exacta. Para aproximaciones sucesivas con errores locales δⱼ y constantes Lipschitz Lⱼ en las regiones recorridas, la recurrencia eⱼ≤δⱼ+Lⱼeⱼ₋₁ da e_final≤Σⱼ δⱼ∏_{k>j} Lₖ, donde el producto abarca solo las capas posteriores a j. No se estimaron estas constantes para Pythia.

La asignación de vocabulario minimiza un sustituto separable Σ nᵢsᵢ2^(−2bᵢ) bajo Σ nᵢbᵢ≤B. Convexidad y multiplicador común dan bᵢ=clip(½log₂sᵢ+C). Los sᵢ son heurísticos. No hay demostración de que la pérdida neuronal siga esa curva. El comportamiento de los bloques anulados ilustra la discontinuidad de los formatos reales.
