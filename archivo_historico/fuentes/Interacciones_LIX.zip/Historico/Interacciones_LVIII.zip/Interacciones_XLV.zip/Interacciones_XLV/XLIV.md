# Interacciones XLIV · repositorio privado

|Afirmación|Prueba|Límite|
|---|---|---|
|El motor de sumas reduce las consultas en el banco histórico|Motor/rivals.csv y timings44.csv|No acredita ahorro en euros|
|El análisis OR da una brecha inferior al 5 % en algunos presupuestos|Teoria/Interacciones_XLIV_Teoria.pdf y xl44.py|Queda abierto para f de 1 a 13 en 128 posiciones|
|La lectura de máximos continuos admite incertidumbre acotada|Motor/noise.py|Puede abstenerse|

## Puesta en marcha
Usar Linux x86-64, GCC 14 con OpenMP, Python 3.12 y dependencias de requirements.txt. Ejecutar en una copia de trabajo porque las pruebas regeneran resultados. El fichero de teoría es autónomo. Los resultados numéricos de los tres tipos de lectura no son intercambiables.

    bash test.sh
    cd Motor
    ./bench 15 > nuevo.csv
    ./bench 1 noise > ruido.csv
    ./panel
    ./auto 10 0 0 0 0 1 10 0
    PYTHONPATH=baseline python3 prepare.py
    sha256sum -c bank.sha256
    PYTHONPATH=baseline python3 original.py count moment6 residual
    PYTHONPATH=baseline python3 profile32.py

Para AUTO se pasan en orden la tarifa base, suplemento por ponderación, suplemento por signo, participación, latencia por consulta, precio por microsegundo CPU, tarifa de comprobación que sustituye a la base y f. Usar valores no negativos. prior.txt contiene la calibración histórica. El ensayo externo original se reproduce con bash external.sh en una copia intacta con red. Verificar el hash del CSV descargado frente a external.sha256 original. continuous.py regenera load.npy desde dicho CSV. El ensayo continuo se añadió después de ver la prueba externa.

    cd Teoria
    python3 bank128.py
    python3 apply128.py
    python3 replay.py
    lean Formal.lean

Lean 4.19 es opcional, solo cubre los seis lemas de lean.log. Los 42 certificados ya están incluidos. Para generar nuevas propuestas compilar fast.cpp y six.cpp como check.cpp en test.sh, con sus nombres .so correspondientes. Ejemplos con OPENBLAS_NUM_THREADS=1 en una copia de Teoria, python3 game.py 3 3 1 2 3 4 16 y python3 six.py 3. Ejecutar después verify_game.py. El coste crece muy deprisa. La generación de propuestas de prefijo usa python3 alphabet.py 3. Los verificadores no necesitan repetir la optimización.

## Origen y alcance
Se consolidan las versiones útiles de XXXII a XLIV. No se incluye la historia íntegra ni se publica en internet. Las series históricas derivadas proceden del paquete XXXII del proyecto. Véase Motor/procedencia_XV.md para las primeras diez. Las otras cuatro se identifican por nombre de archivo sin validar su cadena original. Operaciones simuladas sobre datos previamente obtenidos. Las señales auxiliares se suponen disponibles. Revisar licencias antes de distribuir.

Electricidad alemana de Open Power System Data, 2020-10-06, DOI 10.25832/time_series/2020-10-06, ENTSO-E. Diseño en Motor/holdout.md. Los registros v1 permiten comparar con el reinicio antiguo. Para replicarlo usar kernel.hpp de v1 en una copia del motor con bench.cpp y panel.cpp. El archivo xl44.log de Motor corresponde a compilación LTO. summary.csv, report.log y prior.txt reflejan la compilación anterior sin LTO. El orden de los modos en los registros de AUTO aparece en auto.csv.
