# WeightLab 4 · Replicación

Material de investigación privado. Los archivos de pesos son para CPU en Linux x86-64 con AVX2, FMA, g++ con C++17 y OpenMP. Python 3.12. Mantener activos los assert. Usar solo los pesos de confianza. No hay un núcleo de ejecución para GPU. El lector carga matrices en FP32 bajo demanda.

Para repetir la evaluación de los dos archivos suministrados desde la raíz descomprimida, en un entorno virtual limpio, ejecutar

```bash
python -m pip install -r prev/requirements.txt
sha256sum -c SHA256SUMS
(cd prev && bash setup.sh && source ./env.sh && python model.py 70 v4c:test v4c:extra)
python codec.py q wl4 test
python analysis4.py
python use.py --folder q
```

Para regenerar variantes desde las fuentes, ejecutar bash reproduce.sh en otra copia. Se necesitan varios GB. Los códigos de control de WeightLab 3 y de la investigación a 4 bits están incluidos como resultados guardados. La referencia de Qwen se puede regenerar con Replicacion_4bits.zip del experimento previo. El análisis compara los mismos tokens para cada modelo. El código de las dos familias reside en carpetas separadas. Los datos de entrada de Pythia son cal.npy, dev.npy, test.npy, extra.npy y freq.npy de WeightLab 3. Los scripts de datos de esa carpeta documentan su origen.

Se probaron los componentes en sesiones separadas. No se repitió todo desde cero en otro equipo. El cálculo de Qwen se reanudó desde registros íntegros al agotarse la memoria. El tiempo de codificación registrado es parcial. El script de reproducción comienza de cero. Las últimas cifras pueden variar por BLAS y redondeo.

## Prueba de la corrección entre capas

Sean X las activaciones del modelo cuantizado, A las originales, W la matriz original, V su versión E8. Definimos R = AWᵀ − XVᵀ. Se elige una dirección t del espacio de entrada mediante tres pasos de potencia sobre RᵀR y una multiplicación por XᵀR. Para h = Xt se añade a V la matriz αptᵀ. Con η positivo, el coste local regularizado para un vector z es

    J(z) = ||R − hzᵀ||²_F + η ||z||²
         = ||R||²_F − 2 zᵀRᵀh + (hᵀh + η) ||z||².

Al completar cuadrados, el mínimo para t fija es p = Rᵀh/(hᵀh + η). Así,

    J(0) − J(αp) = α(2 − α) ||Rᵀh||² / (hᵀh + η) ≥ 0 para 0 ≤ α ≤ 2.

El programa usa α = 0,65 y η = 10⁻⁶. La garantía es de calibración local en aritmética exacta antes de guardar en FP16. No prueba el óptimo de t, ni reduce necesariamente la pérdida de lenguaje. En la variante final se vuelve a cambiar el vocabulario después de ajustar el cuerpo. Esto también modifica X. La selección de códigos de vocabulario usa distorsión ponderada y bytes reales por bloque. Para cualquier λ ≥ 0, la suma de mínimos de D + λB menos λ por el presupuesto es una cota inferior del error aditivo óptimo en ese catálogo. El redondeo y las mejoras discretas no garantizan alcanzar esa cota. Se verifica el tamaño del archivo por separado.

## Criterio

Se cuentan todos los bytes de pesos y metadatos de reconstrucción. En Pythia se excluyen la configuración y el tokenizador comunes como en WeightLab 3. Qwen incorpora ambos. El tope es 8B/N ≤ 2,5. Si L es la media de la pérdida en nats, PPL = exp(L). Por monotonía, estar por debajo del 2 % equivale exactamente a L₂,₅ − L₄ < ln(1,02) ≈ 0,019803. Los intervalos remuestrean ventanas emparejadas 20 000 veces con semilla fija. Son exploratorios porque se observaron varias variantes y no existe un corpus externo reservado. Las pruebas sobre matrices miden error de pesos y no entran en la perplejidad.

Para la temperatura se ajustó un solo coeficiente β en ocho ventanas de validación distintas de la calibración. Si z son los logits centrados en el token correcto, la derivada de la pérdida de una posición es la media de z bajo softmax(βz) y la segunda derivada es su varianza, siempre no negativa. Se hizo un paso de Newton desde 1 limitado al intervalo [0,85, 1,15]. La convexidad no garantiza que un paso alcance el mínimo. Esta comprobación es opcional, sin modificar los archivos principales.

La rama de modelos grandes lee los rangos de bytes descritos en source.json y comprueba su SHA-256. El código de Pythia obtiene el orden del vocabulario de WeightLab 3 al reconstruir 70_opt.bin. En el cuerpo las correcciones usan 768 tokens de calibración. En el archivo final las escalas FP16, los vectores, los índices, las tablas y las direcciones de corrección ya están incluidos. No se usa un optimizador global para elegir el reparto cuerpo/vocabulario. La optimización es por bloques dentro del saldo disponible. La proyección de salida utiliza la dirección obtenida con 12 ventanas en la ronda previa. Pythia-160M y 410M no se volvieron a ejecutar en esta ronda.

Para validar la identidad cuadrática, ejecutar python test_bound.py. Se verificaron 600 combinaciones sintéticas con error absoluto máximo inferior a 7 × 10⁻¹³ en doble precisión. Estos casos comprueban la identidad y no sustituyen al análisis de perplejidad. Los dos conjuntos de 24 ventanas de Pythia ya se habían usado en WeightLab 3. Las referencias GPTQ guardadas usan el archivo cuantizado con escalas FP16. El control g4float de la ronda previa, sin límite físico equivalente, queda fuera de la comparación principal.
