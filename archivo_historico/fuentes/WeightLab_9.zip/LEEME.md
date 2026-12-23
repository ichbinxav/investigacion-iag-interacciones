# WeightLab 9

Objetivo estricto: ≤2,5 bits por parámetro y <2 % de degradación de perplejidad. No se consiguió la segunda condición. Los dos candidatos finales respetan la tasa estricta bajo la contabilidad descrita en METODO.md.

- RESULTADOS.txt y stats.py contienen las métricas y el bootstrap pareado por ventana (20.000 réplicas con semilla fija).
- 1b_result.json, q/q_result.json, q/q_trust_result.json y q/q_scale_result.json contienen las pérdidas de prueba por ventana y las decisiones de desarrollo. Los logs conservan las alternativas fallidas.
- 1b_selected.npz y q/q_trust.npz son las correcciones seleccionadas. No se duplican los grandes pesos base que necesitan los lectores. Confirmar con WEIGHTS.sha256.
- fisher_exact.py y fisher_recover.py implementan el ensayo de términos cruzados del Fisher de logits. El primero conserva el cálculo original, el segundo recupera la evaluación de desarrollo desde los coeficientes que se imprimieron antes del fallo de memoria.
- q/refine.py y rate.py se conservan como prototipos. El primer intento del segundo paso de retropropagación en Qwen se interrumpió por memoria. El ensayo MILP adicional se preparó pero no ejecutó. No deben interpretarse como resultados.

Para reproducir métricas sin pesos, ejecutar python stats.py desde la raíz. Para reproducir las dos primeras ventanas de cada candidato, instalar numpy, scipy y zstandard; compilar las librerías del lector Pythia ejecutando bash setup.sh (g++ con AVX2/FMA/OpenMP). Colocar los pesos comprimidos en los nombres indicados en WEIGHTS.sha256. Ejecutar python replay9.py (Pythia), y dentro de q/ ejecutar python replay9.py (Qwen). Se incluyen índices de tokens, fragmentos de calibración y código de lectura. Para regenerar los ensayos de Pythia se necesitan también 1000_mix_states128.npz y 1000_mix_layer128.npz de WeightLab 8. Para una segunda evaluación de Qwen se necesitan los pesos E8 de WeightLab 7, no el checkpoint temporal original. Los archivos de licencias de Pythia y Qwen se incluyen.

Los antecedentes y las limitaciones de patentabilidad se explican en METODO.md. No se ha registrado ni divulgado públicamente una invención.

La reproducción independiente de dos ventanas dio una diferencia máxima de 1,98e-11 nats en Pythia y cero en Qwen.
