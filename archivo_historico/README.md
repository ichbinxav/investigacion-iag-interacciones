# Interacciones y WeightLab · recuperación del 23 de diciembre de 2026

**[Segunda recuperación, demostraciones y pruebas reproducidas](recuperacion/README.md)**

Claude, empieza por las fuentes históricas de esta carpeta. Esta guía y restaura.py son nuevos. Los prototipos LXIV–LXVIII de interacciones_originales reutilizaron nombres históricos y deben mantenerse separados.

## Cómo recuperar el árbol

Desde la raíz, con Python 3.9 o posterior y un destino que aún no exista, ejecuta

```sh
python3 archivo_historico/restaura.py --destino /tmp/claude_interacciones
```

Sin destino solo verifica las huellas SHA-256. Para restaurar un paquete añade por ejemplo `--paquete Interacciones_VII.zip`. Los nombres acabados en .zip son directorios en la restauración. Para ejecutar VII con datos, descomprime el ZIP de originales en otra carpeta y desde donde esté pila.cpp usa `g++ -O3 -std=c++17 pila.cpp -o pila && python3 validar.py` con NumPy instalado.

## Dónde está el algoritmo

1. **Interacciones IV, bosque.py y auditar.py.** En clasificación por votos, para cuando las cotas de los votos restantes ya impiden que cambie el ganador, respetando el desempate. En la repetición, 360 de 360 predicciones iguales al bosque completo con un 28,3 % menos de evaluaciones. El bosque acertó 351. El error adicional fue cero.
2. **V, información suficiente.** Para salida real, error absoluto y coordenadas fijas S, agrupa las entradas admisibles con la misma observación z. En cada grupo toma los extremos L y U de la salida. El punto medio alcanza el menor peor error porque cualquier estimador común debe cubrir ambos extremos. Por tanto E(S) = max_z (U(z) − L(z))/2. El objetivo es minimizar |S| sujeto a E(S) ≤ ε. Con ε = 0 la salida debe ser constante en cada grupo. Reconstruir la entrada entera exige que sea única en cada grupo. Un par con diferencia superior a 2ε obliga a leer al menos una coordenada en que difiera. Estos pares permiten descartar selecciones. La auditoría registró 477 testigos, 3.344 máscaras y 44 consultas al oráculo.
3. **VI, temperatura.** El ensayo residual pasa de 1.152 lecturas con margen cero a 309 con margen uno. Mantener explícita la tolerancia.
4. **VII, Interacciones_VII.md, estudio.py, pila.cpp y validar.py.** Aquí está el mínimo exacto sin recorrer las entradas para cadenas de signos libres con x₀ = 1 conocido y F = c + Σ wᵢ xᵢ₋₁ xᵢ. Sean A = Σ |wᵢ| y S las lecturas más el índice 0 gratuito. Entre índices consecutivos i,j de S, g(i,j) es el menor |w| del tramo i+1 a j si j−i es impar, y cero si es par. La cola abierta no aporta. E(S) = A − Σ g. Los extremos fijan la paridad del producto de signos del tramo. Con longitud impar uno de los dos extremos ideales de la suma pierde dos veces el peso más pequeño. Con longitud par el peor caso puede conservar ambos. Para obtener la curva usa D(0,0)=0, estados imposibles en menos infinito y D(k,j)=max sobre i<j de D(k−1,i)+g(i,j). Busca el primer k con A−max_j D(k,j) ≤ ε. La implementación acelerada coincidió en 103 curvas. En la prueba sintética de 30.000 variables, 20.839 lecturas dieron 3.019.048 frente al límite 3.019.458. Con una menos el óptimo era 3.019.500.
5. **XXVII, maquina.py, Selector(k).resolver(auxiliar, leer).** Para umbral k en una ventana de ancho w bastan k positivos o w−k+1 negativos. Reutiliza lecturas entre ventanas. El orden puede aprender de bloques previos. Solo cuentan testigos observados para parar. El propio informe distingue el mínimo retrospectivo del coste de encontrarlo. En un OR de dos bits, si el primero leído es cero y el segundo uno, se necesitan dos consultas aunque el segundo por sí solo certifique la respuesta. Revisar también XX, XXXVIII y revision_ventanas/REVISION.md para certificados y fallos.
6. **LX, core.py y adaptive.py.** choose con risk_limit=0 compara los planes propuestos según el riesgo especificado. Las 450 de 450 simulaciones de la vía adaptativa no prueban riesgo nulo.
7. **WeightLab 7, 10 y 12.** Buscar Certificado7.md, Certificado.md y certificado12.md. Revisar qué salidas se certifican y cómo se compensan cambios en logits antes de extender resultados a otras entradas.
8. **WeightLab_23_Interacciones.zip/WL23/compact.py.** Con residuos r de los grupos, el criterio combina (1−f) Σ ||r_g||² + f ||Σ r_g||². El segundo término incluye 2f veces los productos cruzados de cada par. Así se ven compensaciones que se pierden al sumar daños individuales. La selección voraz promueve 10 de 28 grupos de 2 a 3 bits. En los dos binarios comprobados, 1.146.512 bytes cada uno, el indicador bajó de 0,23323129 a 0,20524105 sobre 1.024 filas. No es una medición de perplejidad del modelo entero. Seguir con WeightLab 24R exact.cpp y 27 verify.py. El alcance del óptimo depende de las opciones exploradas.

## Cobertura y límites

- base.tsv contiene los 647 originales únicos de la primera búsqueda. extra.tsv añade 1.346. Columnas de paquete, ruta, SHA-256, bytes e índice automático. Se leyeron los contenidos por programa. Solo se revisaron y ejecutaron pruebas seleccionadas.
- rutas.tsv recompone 7.969 rutas con duplicados por paquete. Los documentos sueltos se consultan también en fuentes/Documentos. files.json registra las huellas de los 209 archivos de Biblioteca. Se completó la lectura de los 21 inicialmente pendientes. Los binarios grandes siguen en Biblioteca.
- originales contiene una selección de ZIP íntegros. El árbol de texto conserva código y documentación reconocidos en UTF-8 de hasta 3 MB, con búsqueda en ZIP anidados hasta profundidad 3 y límite de 200 MB por ZIP anidado. No incluye sistemáticamente datos, JSON, CSV, binarios, pesos ni registros de ejecución. Consultar el índice de Biblioteca para recuperar dependencias. No se localizaron paquetes completos independientes de XXXIII, XLIII y LV en lo revisado.
- Mantener cerrados los exámenes reservados y phi_core/universos. No modificar agente_conjunto. Conservar las fuentes intactas y trabajar en copias.
