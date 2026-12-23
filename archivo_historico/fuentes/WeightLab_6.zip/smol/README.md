# SmolLM2-360M a un máximo de 2,5 bits por parámetro

Experimento de almacenamiento con pérdida. Se incluyen los resultados, las pérdidas emparejadas y el código, sin pesos ni textos. Las referencias de cuatro bits y BF16 se recuperaron de los ensayos congelados de la misma arquitectura y fragmento de evaluación. No se repitieron desde cero para esta comparación.

## Código y reproducción

Usar una copia de la carpeta, Python 3.12 en Linux x86-64, CPU con AVX2 y FMA y g++ compatible con OpenMP. Ejecutar dentro de una carpeta donde se permita cargar bibliotecas temporales. Las descargas de modelos y datos tienen revisiones y huellas fijadas en fetch.py, fetch.log y corpus.sha256.

```bash
python -m pip install -r requirements.txt
python fetch.py data s
python prep.py s
bash both.sh
```

Para revisar las estadísticas sin descargar pesos, ejecutar `python paired_s.py ctrl comp` con NumPy en una copia de la carpeta. Se regenera paired_s.json. Cuando faltan los archivos de tokens, los campos de su huella se dejan vacíos. Los controles de referencia se pueden recrear por separado con `python model.py s`, `python codec.py s fb make test` y `python codec.py s plain make test`. Cambios de BLAS, compilador o agrupación de ventanas pueden alterar los últimos dígitos, decisiones discretas de cuantización y huellas. El script de réplica escribe archivos de resultados en el directorio de trabajo.

## Protocolo

- Modelo completo de 361.821.120 parámetros únicos en BF16 con un único tensor compartido entre entrada y salida. Se incluyen configuración, tokenizador, metadatos, escalas FP16, 1D en BF16, todas las matrices y tablas de rANS. El código de inferencia externo y las entradas de evaluación no se cuentan. El tope es 113.069.100 bytes, equivalente a 2,5 bits por parámetro, es decir, 15,625 % de los bytes de pesos BF16.
- Los coeficientes del método se fijaron antes de medir sus pérdidas en texto. Las pruebas previas de cuatro bits ya habían empleado este mismo conjunto, por lo que la evaluación es exploratoria. Calibración con ocho ventanas de 256 tokens de WikiText-2 raw validation. Evaluación en las ventanas 64 a 95 del test, 32 contextos de 256 con reinicio de estado y 255 objetivos por contexto. Cálculo FP32 después de reconstruir cada matriz desde el contenedor grabado. No hay una prueba de velocidad de inferencia ni de reducción de RAM.
- Se asignan presupuestos por clase de matriz. A la tasa base de aproximadamente 2,34532 bits se suman 0,60 para la tabla de entrada compartida, 0,20 para atención y 0,075 para la proyección descendente de las MLP. Se ajusta la tasa base para que quepan los gastos anteriores. En cada matriz se prueba una ganancia estimada por entropía de submuestra y se reduce al sobrepasar los bytes disponibles. Esta distribución es heurística.
- En ambas variantes de 2,5 bits la matriz de realimentación E8 se calibra sobre las activaciones cuantizadas corrientes y se amortigua con 0,04 por la media de la diagonal del segundo momento. Se mantienen los mismos datos, presupuesto máximo, reglas de tasa y formato. En ctrl se cuantiza directamente la matriz original. En comp se corrige primero la matriz en coma flotante para intentar compensar perturbaciones acumuladas. No se ha hecho búsqueda de hiperparámetros ni se ha seleccionado el mejor resultado de varias ejecuciones.

## Garantía local de la compensación

Con X y Z las entradas del profesor y del modelo comprimido de una proyección, respectivamente, W sus pesos originales y E=(X−Z)Wᵀ, defínase

    H = Zᵀ Z + τ I
    τ = 0,22 media(diag(Zᵀ Z))
    D = H⁻¹ Zᵀ E

El criterio regularizado L(B)=‖E−ZB‖²_F+τ‖B‖²_F satisface

    L(0) − L(αD) = α(2−α) tr(Dᵀ H D).

La identidad se obtiene al expandir cuadrados y sustituir HD=Zᵀ E. Para τ positivo y 0≤α≤2, la mejora en esta función es no negativa. Con α=0,30 se obtiene el 51 % de la ganancia regularizada disponible en este paso continuo de ajuste para una proyección, manteniendo fijas las entradas. El códec aplica la cuantización a W+αDᵀ. Después de ese redondeo, ni el error en calibración ni la perplejidad tienen por qué mejorar. El criterio no demuestra superioridad global.

También permite identificar cuándo el error de redondeo puede anular la ganancia continua. Si Q es la matriz final y R=Qᵀ−Wᵀ−αD, para la norma inducida por H y el mismo lote de entradas se tiene

    L(0) − L(αD+R) = ‖D‖²_H − ‖R−(1−α)D‖²_H
                  ≥ ‖D‖²_H − (‖R‖_H + |1−α| ‖D‖_H)².

Con α=0,30, basta que ‖R‖_H ≤ 0,30 ‖D‖_H para garantizar que se conserva al menos la calidad de la proyección sin corrección evaluada con las entradas comprimidas. Es una condición suficiente. No se midió su cumplimiento por matriz en este ensayo. El objetivo está relacionado con regresión ridge, corrección de error acumulado y métodos de cuantización de capas, por lo que no se reivindica prioridad científica.

## Medidas

Los ficheros de prueba conservan para cada contexto la pérdida logarítmica en nats y la proporción de primeros aciertos. La perplejidad es exp(media de pérdidas). Los intervalos de los cocientes se obtienen mediante bootstrap emparejado de ocho grupos de cuatro ventanas adyacentes, 20.000 réplicas y semilla 625. Son descriptivos y no implican generalización entre semillas, dominios o modelos. Los cocientes superiores a 1 indican peor perplejidad para el primer método. Los bytes de cada contenedor se midieron directamente, con comprobación del límite. La evaluación vuelve a abrir el archivo sin cargar los pesos BF16 originales.

El código directamente reutilizado conserva la licencia adjunta. Los pesos públicos, el tokenizador y los datos de terceros conservan sus propios términos.
