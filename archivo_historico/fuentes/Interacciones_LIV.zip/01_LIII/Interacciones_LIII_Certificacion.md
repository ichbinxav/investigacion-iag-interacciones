# Control residual

La demostración y el contraejemplo completos se reproducen debajo. Una auditoría seleccionada para alinearse con el estimador tras ver la proyección invalida el cuantil beta. Es válido elegir adaptativamente el tamaño o el subespacio a partir del pasado si, condicionalmente a ese pasado para la señal fija, se genera un control fresco isotrópico en el complemento y se carga su riesgo antes de observarlo. El techo n requiere direcciones realizables y linealmente independientes. Repeticiones, pares físicos y consultas directas no están cubiertos.

## Extensión a filas no ortogonales

Sea P de m filas independientes con singular mínimo s>0. Con y=Px+e y ‖e‖₂≤η, la proyección estimada P⁺y difiere de la real en el espacio de filas en a lo sumo η/s por la descomposición singular. Si un control independiente certifica norma ≤R en el complemento, por Pitágoras el error es ≤√((η/s)²+R²). Si se pretende realizar una auditoría con el subespacio de U mediante filas B=C P+D Uᵀ, D invertible, formar D⁻¹(z−Cy). Su contaminación es ≤‖D⁻¹‖(ηz+‖C‖η) en norma dos. Sustituir ese radio por el término de ruido de las auditorías y sumar su cuadrado al adquirirlo. Para múltiples etapas se puede volver a calcular el singular mínimo de toda la matriz. Esto admite ruido correlacionado dentro de la cota, no restaura la isotropía si el subespacio físico es fijo. Si la cota probabilística de ruido falla con probabilidad γ sumar γ al presupuesto. En una región de s píxeles el RMSE se acota por √(n/s) veces el RMSE global, conservador. La diferencia de errores en dos píxeles vecinos es a lo sumo √(2n) veces el mismo RMSE por Cauchy. Estas consecuencias no son una prueba empírica de conservación de bordes.

# Interacciones LII · Certificar el error y conservar las mediciones de verificación

| Afirmación | Estado |
|---|---|
| Cota secuencial de error frente a la señal, sin distribución de escenas | Demostrada para proyecciones lineales ortonormales y controles isotrópicos independientes de lo pendiente, con ruido acotado |
| Gasto máximo de n coeficientes sin desperdiciar auditorías | Demostrado para el controlador ortogonal y coste unitario por coeficiente |
| Coincidencia exacta con una imagen completa para cualquier señal | Imposible en el modelo lineal de menos de n medidas, sin hipótesis o información adicional |
| Mantener todos los detalles por acotar el RMSE | Falso, existe contraejemplo |
| Originalidad de un teorema o derecho de patente | No establecidos |

## 1. Qué se mide

Sea x un vector real fijo de dimensión n. En cada operación se observa el producto escalar con una dirección unitaria, con error aditivo acotado en módulo por ε. La señal no cambia. Las direcciones realizadas se conocen y son ortonormales. El error incluye instrumentación, cuantización y desajustes, en las unidades de cada coeficiente. Se requiere ausencia de saturación, o una cota que también la incluya. Si la adquisición se implementa con patrones complementarios, hay que contabilizar las dos exposiciones y acumular sus errores. Para la reconstrucción principal no se admiten lecturas arbitrariamente dañadas. Una prueba aparte considera cuatro fallos solo en la auditoría.

La señal se mide en una base ortonormal de cosenos, de modo que las normas euclídeas y los errores cuadráticos medios se conservan al regresar al espacio de la imagen. Si se han realizado m lecturas en las columnas de P, el estimador de proyección es P y. Descomponer x en su parte en ese espacio y el resto w. El error en el espacio de P es la norma del ruido, como máximo √m ε, y no permite inferir cuánto queda en w. Medir todas las filas tendría error cuadrático medio en raíz (RMSE) a lo sumo ε.

Si m < n y no hay información adicional, cualquier secuencia determinista de lecturas lineales sobre cero deja un vector no nulo en el núcleo de esas filas. Un múltiplo de él produce la misma secuencia y puede forzar un error arbitrariamente grande en señales no acotadas. Esto también vale para una trayectoria adaptativa fijada. En un dominio acotado se pueden usar perturbaciones pequeñas alrededor de un punto interior para descartar la identificación exacta. La aleatorización que sigue protege una señal fija elegida antes del sorteo. No funciona contra un adversario que diseñe x tras observar la base.

## 2. Cota de una auditoría

En dimensión restante d = n−m se toman r < d direcciones aleatorias ortonormales U uniformes en el complemento, por proyección de gaussianas independientes y QR. Las direcciones se eligen con independencia de w condicionada al historial, sin seleccionar después el mejor sorteo. Las observaciones de control son z = Uᵀw + η.

Para w no nulo, la fracción B = ‖Uᵀw‖² / ‖w‖² tiene ley Beta(r/2,(d−r)/2). Por invariancia ortogonal equivale a sumar los primeros r cuadrados de coordenadas de un vector uniforme en la esfera de dimensión d. Representarlo mediante una gaussiana dividida por su norma da el cociente entre una suma de r cuadrados gaussianos y esa suma más otra independiente de d−r cuadrados. La transformación al cociente y la suma en las dos densidades gamma da la ley beta indicada. Para w=0 no hace falta dividir y la cota es inmediata.

Sea b el cuantil inferior de orden α. Con probabilidad al menos 1−α vale B ≥ b. Además, ‖Uᵀw‖ ≤ ‖z‖+√r ε. Si solo se audita y se descarta el bloque, el error cuadrático en el complemento es como máximo (‖z‖+√r ε)² / b. Si se incorporan las lecturas, la energía ideal pendiente es

    ‖w‖² − ‖Uᵀw‖² = (1−B) ‖Uᵀw‖² / B.

La parte medida y la pendiente son ortogonales. Por ello, tras añadir U z a P y, la cota de RMSE es

    E = √{ [(m+r) ε² + (1−b)/b × (‖z‖+√r ε)²] / n }.

Se trata de una cota frente a x. No implica que el resultado sea igual de preciso que la adquisición completa ni que cada píxel esté dentro de E. Para una decisión sobre el máximo se requiere una prueba adicional.

## 3. Validez durante la parada

En cada instante j se elige αⱼ antes de revelar los controles nuevos. Si la suma de los presupuestos en toda trayectoria es ≤δ, la probabilidad de una sola infracción o más se acota por δ mediante esperanza condicional y unión. Para un número finito de instantes también se pueden fijar de antemano y analizar todos los prefijos, incluso si algunos no se realizan. Por tanto se puede parar en el primero que cumpla E ≤ τ. La probabilidad conjunta de parar y superar τ no excede el presupuesto. Dividir por la probabilidad de parada para una garantía condicional exigiría conocer una cota inferior de esta última. El 0,5 % aquí no es una tasa empírica por parada ni una promesa industrial.

En recycle.py se reservó 0,005/(50.000 × 4) por objeto e instante. El ensayo principal abarca 45.032 imágenes fijas. Se usó un banco aleatorio por grupo de hasta 500 imágenes, independiente de las imágenes y sin reordenarlas a partir de sus puntuaciones. No se necesita independencia entre imágenes para la unión. El razonamiento es individual por objeto sobre la secuencia de direcciones, sin condicionar a los resultados de otras imágenes del banco. Las máscaras del grupo no se pueden reutilizar para un objeto seleccionado en función de ellas. Con una base pública determinista la garantía es sobre el experimento de sorteo, no sobre todas las entradas posibles de esa base. Se emplearon números pseudoaleatorios y precisión numérica finita. No se certificó un generador físico ni la aritmética de punto flotante. En producción hay que presupuestar de nuevo el riesgo con cada campaña.

## 4. Reutilización y tope de coste

Entre auditorías se incorporan direcciones de baja frecuencia de la DCT ortogonalizadas contra todas las anteriores. Al programar los controles se proyectan nuevas gaussianas al complemento y se ortonormalizan. Se comprueba rango y ortogonalidad. Los prefijos deterministas acumulados son 160, 320, 480 y 672. Se intercalan 64 controles nuevos por etapa. Se puede parar tras 224, 448, 672 o 928 lecturas. Si no basta, se completa la base hasta 1.024. Cada nueva columna es independiente linealmente de las anteriores. Todas aportan a la reconstrucción. Nunca se solicitan más de n lecturas, y al completar la base basta ε ≤ τ. El escenario de recuento incluye todas las auditorías. Los tiempos de crear las máscaras, cargarlas, medir y verificar no tienen por qué ser iguales entre hardware y simulador.

En el ensayo de control contrast.py se repite el calendario, pero cada etapa perdida se descarta y se retoma la DCT sin ortogonalizar. Al parar aún se aprovecha el último bloque. El máximo asciende a 1.280 lecturas. El contraste cambia también las direcciones futuras. Se estiman los efectos de dos estrategias completas, sin aislar el tiempo físico de cada causa.

## 5. Fallos, calibración e hipótesis extra

En el experimento guard de replay.py se permite que f de los r controles se corrompan. No se usan en la reconstrucción. Se conservan para estimar la norma los r−f de menor módulo. Entre ellos hay al menos t=r−2f correctos. Para todos los subconjuntos de t direcciones simultáneamente se aplica el cuantil Beta(t/2,(d−t)/2) de orden α dividido por el número de subconjuntos de tamaño t. Por unión esto vale también para un subconjunto limpio elegido después de ver las averías. Se usa la norma de las r−f observaciones retenidas más √t ε para acotar la del subconjunto limpio ideal. Al no fusionar se aplica el factor 1/b. Una avería en el prefijo o en la adquisición completa no está cubierta. La simulación borró las cuatro lecturas de control de mayor módulo.

El contraste conformal de replay.py calcula en 1.000 objetos el máximo sobre cuatro etapas del cociente entre error real actualizado y estimación simple. El estadístico de orden 996 se usa para los objetos siguientes. La interpretación por rangos al nivel marginal de 99,5 % exigiría intercambiabilidad de las puntuaciones. Hay bancos aleatorios compartidos por bloques y hay transferencia entre dominios. No se reivindica esa cobertura en el ensayo. Se muestran los fallos empíricos y el coste de calibración. La elección de calendario minimiza el coste observado en esos mismos mil objetos entre los 15 subconjuntos no vacíos de cuatro etapas. No es un óptimo universal.

## 6. Picos de intensidad y límites del promedio

Con n=1.024, borrar por completo un píxel aislado de intensidad 1 sobre fondo negro da RMSE 1/32 < 0,05. Es imposible deducir su conservación a partir de esta tolerancia. En stress.py también se ponen cambios de frecuencia alta que engañan a una estimación basada solo en la última banda. Una señal elegida después de ver el banco rompe deliberadamente la independencia requerida.

Para el ensayo exploratorio peak.py, la cota E implica para cada posición |xᵢ−x̂ᵢ| ≤ √n E simultáneamente. Se declara presencia si algún límite inferior alcanza 0,90. Si no, se consultan directamente por orden descendente de x̂ᵢ los valores cuyo límite superior alcanza 0,90. Se para al encontrar un píxel positivo o al agotarse los candidatos. Bajo el evento de cobertura, el resto es necesariamente negativo. No se consume probabilidad adicional si las lecturas directas devuelven exactamente la intensidad digital original. Con error instrumental adicional habría que usar intervalos en esas lecturas y admitir indeterminación. El control protege la decisión «existe un píxel de valor al menos 0,90», no todas las ubicaciones ni la forma de la imagen. Las consultas adicionales se cobran y pueden elevar el coste por encima de n. La decisión puede ser correcta aunque la imagen reconstruida siga difuminando el pico.

## 7. Originalidad y comparación

Proyecciones aleatorias, distribución beta de la energía, ortogonalización, reparto de riesgo y validación secuencial son herramientas conocidas. [Malioutov, Sanghavi y Willsky](https://arxiv.org/abs/1003.0219) ya explotan distancia a un espacio afín en adquisición secuencial. [Ward](https://arxiv.org/abs/0803.1845) trata la validación con proyecciones independientes. El interés de este prototipo es medir el efecto de combinar límite de error, programación de filas y coste de los controles. No se ha certificado prioridad científica de esa combinación.
