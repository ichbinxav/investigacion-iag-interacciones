# WeightLab · cinco pruebas de corrección funcional
**Resultado negativo para el umbral.** Frente a E8 protegido 110,14167 (3,920722 bits), se requiere menos de 112,34451. La variante elegida por desarrollo alcanza 122,29415 y el control de sesgo 122,29395. Sin evidencia de superioridad de la estructura multiescala. No se ha establecido novedad.

## Repetición
Se incluyen los dos modelos modificados de Pythia-70M y las ventanas WikiText-2. Ver NOTICE.txt y LICENSE-Pythia. Usar una copia de trabajo confiable en Linux x86-64 AVX2/FMA, GCC con OpenMP, Python 3.12, numpy 2.3.5, scipy 1.17.0, zstandard 0.25.0 y 500 MB de espacio temporal. Ejecutar bash reproduce.sh. Sobrescribe los resultados en la copia. No cargar pesos no confiables. Para revisar las tablas sin recompilar basta con python stats.py y python paired.py. La comparación no requiere los pesos originales ni Internet.
## Protocolo
Referencias congeladas de WeightLab 4. Se lee el modelo entero y se almacenan activaciones temporales de los últimos cuatro bloques normalizadas con la capa final. Los ajustes se aplican antes del vocabulario, sin modificar los pesos internos. En ejecución solo se necesita el candidato, su corrección y el código común. La referencia safe sirve de profesor en calibración. Tamaño efectivo en disco igual a ocho veces los bytes de pesos y correcciones divididos por 70 426 624. El formato se especifica externamente. No se mide velocidad ni RAM de producción.
Ocho ventanas de calibración, ocho de desarrollo, 24 test y 24 extra, cada una de 128 predicciones. Se reutilizan conjuntos de investigaciones anteriores. No es validación externa. Selección por mínimo en desarrollo calculada al resumir los datos. No hubo prerregistro. El archivo meas.txt contiene conjunto, lote, variante, bytes, cuatro pérdidas medias por ventana y aciertos. scores.txt incluye bits, perplejidad, aumento relativo porcentual frente a safe, percentiles pareados del 95 % con 20 000 réplicas y acierto porcentual. Intervalos exploratorios sin ajuste por selección, correlación entre ventanas o multiplicidad.
## Variantes
- cross combina cuatro estados normalizados con cuatro coeficientes y un sesgo por canal.
- geom aproxima la diferencia de estados con rango uno y métrica inducida por la matriz de salida del candidato.
- joint ajusta cuatro coeficientes por canal mediante regresión regularizada. Interpretación MAP con prior gaussiano condicionado al diseño. No estima toda la posterior.
- haar emplea medias de grupos contiguos de 2, 8, 32 y 128 canales y un sesgo. No representa una red cuántica.
- kl selecciona escala y peso del sesgo en nueve puntos por entropía cruzada con la distribución del profesor en 256 posiciones. Equivale a minimizar KL sobre esa rejilla.
- combo parte de joint y repite la búsqueda. El sesgo adicional se guarda en int8 con escala FP16. Se evalúa tras serializarlo.
- ab.txt y paired.txt añaden controles posteriores de sesgo, escala con sesgo y grupos permutados. paired.txt mide el cambio porcentual frente a haar. Los controles se eligieron después de observar las primeras pruebas.
## Cancelación
Para el profesor con estado g y cabezal R y el candidato con h y W, alineados por token, hW−gR=(h−g)R+h(W−R). Se centran ambos términos por vocabulario. Con u y v centrados, el cuadrado de la norma de la suma es la suma de cuadrados más 2⟨u,v⟩. El término cruzado positivo invalida la cota cuadrática sin corrección. cancel.txt registra en los cuatro primeros segmentos de cada bloque el conjunto, lote, PPL de gR, hR, gW, hW, número de productos internos positivos de 512, coseno global y media de la razón de norma real a estimación cuadrática. Prueba en las salidas, sin implementar un circuito cuántico. El resultado depende del orden de la descomposición.
## Antecedentes parciales
QEP https://arxiv.org/abs/2504.09629
ResCom https://arxiv.org/abs/2610.35955
Compensación de sesgo https://patents.google.com/patent/CN118608793A/en
Cuantización por partes https://patents.google.com/patent/US20210133278A1/en
Agrupación de operadores https://arxiv.org/abs/2111.05176
Búsqueda preliminar, sin análisis jurídico de reivindicaciones ni libertad de operación.
