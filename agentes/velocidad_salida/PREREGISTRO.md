# Velocidad y memoria de la salida WL28 · criterios escritos ANTES de medir

23-12-2026. Ningun tiempo de estos tres formatos se ha tomado todavia.

**Que se compara.** `mix_337.bin` (337,3 MB; 33.292 filas Q6_K, el resto Q4_K) contra Q5_K (374,7 MB) y Q6_K (447,1 MB).
Los tres usan las mismas funciones por fila, escritas aqui. Q5_K y Q6_K son **reimplementacion nuestra, no llama.cpp**: mismos bytes por bloque, nucleos de calculo propios.
Rival fuerte: Q5_K y Q6_K sin tabla de desplazamientos (no la necesitan) y con el mismo esfuerzo de optimizacion.

**Valores de Q5_K y Q6_K.** El peso original no esta en el disco y no se permite descargar. Se cuantizan los pesos descodificados de `mix_337`. Sirven para tiempo y memoria, no para calidad.

**Puerta previa (C0).** Con 16 estados reales del examen: error absoluto maximo del logit <= 0,002 frente al descodificador de referencia (Lector congelado para mix; `formatos.py` para Q5_K y Q6_K) y misma primera palabra en las 16. Si un formato falla, no se mide.

**Diseno.** CPU con 2 hilos y GPU; 1 y 16 entradas; en cada proceso los tres formatos cargados a la vez, orden rotado y alternado por ronda; 5 series (procesos) por dispositivo. Tiempo de pared por llamada completa. Se guarda la carga del sistema en cada ronda.
Se publica mediana, p10-p90, minimo y razon emparejada por ronda. Intervalo 95 %: remuestreo de series y, dentro, de rondas (semilla 20261223).
Repeticion: si la razon mix/Q5_K de las series se dispersa mas de 0,10 (max-min) en una condicion, se hacen 3 series mas y se publican **todas**.

**Criterios**
- C1 (principal): mix/Q5_K con limite superior <= 1,05 en las cuatro condiciones (CPU/GPU x 1/16) = "no es mas lento". Mas rapido solo si el limite superior < 1. Mas lento si el inferior > 1.
- C2: mix/Q6_K con limite superior < 1 en las cuatro.
- C3: memoria residente medida, tablas incluidas: al menos 35 MB menos que Q5_K y 105 MB menos que Q6_K en CPU y en GPU.

**Variantes.** En GPU la version principal de mix hace dos pasadas (filas Q4_K y filas Q6_K). La version con un `if` por fila se publica como secundaria (`mix_rama`).
En CPU la principal usa la entrada en f32 (exacta). La secundaria redondea la entrada a int8 por bloque de 256, al estilo de llama.cpp; su puerta es coincidir con la referencia aplicada a la misma entrada redondeada, y se publica cuanto se aparta de la exacta.

**Prediccion escrita.** GPU con 1 entrada: domina el ancho de banda, mix/Q5_K cerca de 0,90. CPU: cerca de 1. Duda: Q6_K puede ser mas rapido por peso que Q5_K porque no lleva minimos.

**Anotacion durante la ejecucion (05:45).** La primera serie de CPU (24 rondas) se corto a medias por durar mas de 2 minutos: la maquina tenia carga 48 sobre 10 nucleos. No se corto por el resultado. Sus lineas estan en `tiempos_cpu_serie1_cortada.jsonl` y no entran en el analisis. Las series de CPU pasan a 6 rondas (una vuelta completa de rotacion) y las de GPU a 24. Criterios sin cambios.

**Ampliacion A POSTERIORI (05:49), decidida tras ver que C1 falla en GPU con 1 entrada (mix/Q5_K = 1,39).** Escrita antes de medirla.
1. Nucleo v2 de GPU: las filas empiezan en multiplo de 4, asi que Q4_K y Q5_K pueden leer de 4 en 4 bytes alineados, y Q6_K de 2 en 2. La v1 leia byte a byte. El cambio se aplica a los tres formatos y se mide con la misma pauta (5 series, 24 rondas, misma puerta C0, mismos criterios). La v1 sigue siendo el resultado preregistrado; la v2 se publica como exploratoria, salga como salga.
2. Memoria de GPU sin torch: torch reserva un bloque de 1 GiB y tapa la diferencia entre formatos. Se mide aparte con un programa Metal minimo que reserva un bufer del tamano justo. C3 se juzga con lo preregistrado.

**Ampliacion A POSTERIORI 2 (05:58).** En el programa Metal de memoria, los tiempos sueltos de GPU de los tres formatos salieron mucho mas juntos que con torch. Sospecha: torch compila sin matematica rapida. Se mide aparte (`tiempo_metal.m`): mismo nucleo v2, reloj de la propia GPU, opciones "segura" y "rapida", misma puerta C0, 5 series de 24 rondas con orden rotado y alterno, y 3 mas si la dispersion pasa de 0,10. Exploratorio: no cambia el veredicto de C1-C3.

**Ampliacion A POSTERIORI 3 (05:59).** Tras 2 series, la sospecha de la matematica rapida no se sostiene: la razon sigue en 1,34. Queda otra diferencia: el programa de memoria repetia el mismo formato seguido y aqui se alternan. Se anade el modo "seguidas": en cada ronda se ejecuta cada formato 5 veces y se guarda la quinta. Mismas 5 series. Exploratorio. El modo alterno se parece mas al uso real, donde entre dos salidas pasan 28 capas.

**Ampliacion A POSTERIORI 4 (06:01).** Repetir seguido tampoco reproduce los tiempos juntos del programa de memoria. Ultima comprobacion: un proceso por formato, solo ese formato cargado, 40 pasadas de 1 entrada, 5 procesos por formato alternados (`aislado.jsonl`). Exploratorio.
