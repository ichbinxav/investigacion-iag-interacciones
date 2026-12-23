# Auditoría 28: WeightLab 22 unificado

23-12-2026. No se ha tocado ningún archivo existente, no se ha usado la red y no se ha enviado ningún trabajo.

## Veredicto
**El paquete es honesto en lo principal** (dice que no hay resultado en GPU ni meta cumplida) y sus cuentas salen. Pero:
- la cifra de Pythia, **+2,99 %, es la de 8 ventanas; con las 63 guardadas es +6,20 %**;
- el mecanismo de «sensibilidad» no puede comparar unas matrices con otras, que es lo que debía hacer;
- si falla una sola tarea, la campaña no puede continuar.

Los tres están corregidos en copias. El arreglo de la sensibilidad solo está probado en dos modelos mini.

## Comprobado (ejecutado)
- Las 17 huellas de `SOURCE_HASHES.json`, las de los cuatro ZIP y `CHANGES.patch`, que aplicado al original da los archivos entregados.
- 18 pruebas del códec, 8 del control de envíos y el ensayo del lanzador (9, 507 y 48 tareas; 3.343,5 GPU-h de tope).
- WL21: 6,2271 % y 5,4389 % menos error. WL19: +15,1133 % [6,76, 23,94]. Idénticos.

## Fallos

### Graves
1. **`AUDIT.md:40`, `VALIDATION.json` y `README_original.md`: +2,9930 % en Pythia.** Son las 8 primeras ventanas de las 63 que trae `WeightLab_Cancelacion.zip`. Las pérdidas coinciden exactamente.

   | Variante | 8 ventanas | 63 ventanas (IC 95 %) |
   |---|---:|---:|
   | La informada (signo elegido después, sobre esas mismas ventanas) | +2,99 % | **+6,20 %** [4,86, 7,60] |
   | La elegida de antemano | +3,43 % | **+7,09 %** [5,72, 8,53] |

   El propio ZIP ya decía 6,20 % en `LEEME.md`. «No cumple el 2 %» sigue siendo cierto, pero está el triple de lejos, no cerca. La cifra corta está copiada también en `Reports/INFORME_ESTADO.md`, `status.json` y el panel. (`pruebas/pythia63.py`)

2. **La sensibilidad no compara matrices (`run_model.py:70` y `81`).** Divide el gradiente por la media de su matriz y la activación por su mediana: borra justo la diferencia entre matrices, y el reparto acaba guiado por el tamaño de los pesos. Medido en dos modelos mini, cuantizando sus 44 matrices de una en una. Correlación de rangos, por peso, entre la prioridad y el daño real:

   | Regla | Modelo 1 | Modelo 2 |
   |---|---:|---:|
   | Sin sensibilidad | 0,15 | 0,30 |
   | Con la sensibilidad original | 0,09 | 0,25 |
   | **En unidades comunes** | **0,93** | **0,93** |

   Puede explicar que `sensitivity` saliera «indistinguible de ruido» en la campaña de 0,5B. **Aquella prueba no descarta la idea: descarta esta versión.**

### Medios
3. **Un fallo bloquea la campaña.** Con un gestor de colas falso, si falla 1 piloto de 3: `dev` se bloquea y repetir el piloto también («receipt exists»). En `dev` basta 1 tarea de 507; con un 1 % de fallos por tarea (supuesto), eso ocurre el 99,4 % de las veces. Obliga a empezar en otra carpeta y repetirlo todo. «Esto reanuda tareas completas» (`AUDIT.md:21`) no es cierto en la práctica.
4. **`summarize22.py` nunca compara con el original.** BF16 se ejecuta, pero no entra en el informe. Con datos sintéticos, un candidato un 25,6 % peor que el original sale con `statistical_pass: true` porque los controles también son un 25 % peores.
5. **`run_model.py:39-46`: las 4 primeras ventanas de calibración cuentan doble solo si la sensibilidad está activa.** El interruptor cambia dos cosas a la vez.

### Leves
6. `codec.cpp:15`: la escala se desborda si la norma de un grupo pasa de 65.504. Ya se sabía; no ocurre con pesos reales.
7. `trellis` mezcla rotación, tabla y rejilla contra un escalar flojo. También se sabía.
8. `_Float16` en C++ exige un g++ reciente y el lanzador no comprueba la versión. No probado: aquí no hay g++.

## Mejoras medidas (`corregidos/`)

| Qué | Antes | Después |
|---|---|---|
| Sensibilidad en unidades comunes y sin contar doble (`run_model.py`) | KL frente al original 0,013 a 0,062 | **24 a 51 % menos** en las 10 comparaciones, mismos bytes |
| Reintento de lo que falta, `--retry` (`launch_control.py`, `dispatch22.py`) | bloqueada tras 1 fallo | llega a test; solo se repite la tarea que falló (gestor de colas falso) |
| Lector del contenedor (`cargador22.py`) | no había en este paquete; con `codec.decode` difieren 268 de 1.347.456 pesos, por redondeo | **0 distintos**, sin usar los pesos originales |
| Comparación con BF16 (`summarize22.py`) | sin aviso | +25,6 % y aviso |
| Tope de escala (`codec.cpp`), grupos enormes | error 0,138 | 0,066; con pesos normales, bytes idénticos |
| Texto (`AUDIT.md`) | 2,99 % y reanudación | dos frases corregidas |

**Reparto corregido, con sus límites.** Dos modelos de letras de 1,3 millones de pesos entrenados aquí, 4 presupuestos más uno con `protect`; 64 ventanas de `test`. Solo probé una versión del arreglo.
- Todos los intervalos de la KL excluyen el cero.
- La pérdida real (NLL) es menos clara: baja en 9 de 10, con intervalo que excluye el cero en 6, y **sube en 1** de forma demostrada (modelo 1, 3 bits). En las 24 ventanas de desarrollo del modelo 1 salió peor en los 5 casos.
- Los modelos están poco entrenados. **No demuestra mejora en Qwen.** Datos en `pruebas/reparto.json`.
- El arreglo junta tres cambios (unidades, doble cuenta y tabla de entrada); no los he separado.
- El 0 del lector sale porque suma en el mismo orden que el códec: prueba que el contenedor está completo, no es una comprobación numérica independiente.

## Para la IAG (PHI CORE)
**Ayuda**
- La regla para repartir un presupuesto: daño esperado = gradiente² × activación² × error², **en unidades comunes**. Normalizar por pieza antes de comparar piezas anula la comparación.
- Antes de descartar un mecanismo, medir si su puntuación predice el daño real pieza a pieza. Aquí costó un minuto y cambió la conclusión.
- Reintentar solo lo que falta, partiendo de un plan congelado.

**No ayuda:** el códec, el contenedor y el lanzador. Comprimen un modelo; no aprenden ni eligen leyes.

## Falta
- Repetir el reparto corregido en Qwen 0,5B: máscaras 7 y 15 a 2,5 y 3 bits, con las ventanas de siempre. Es lo siguiente que haría.
- Probar todo en GPU, con Slurm real y con AWQ/GPTQ. Aquí el dispositivo es la CPU y la evaluación usa FP32 sobre los pesos BF16.
- Un modelo con tabla y cabeza atadas: el arreglo solo cuenta el uso como entrada.

**No mirado:** los 36 contrastes sobre Qwen 7B (faltan los fragmentos; solo leídos), `run_full.sh`, `trellis.py` y `prepare_data.py` (leídos, no ejecutados), y las inferencias de Pythia (uso las pérdidas guardadas).

**Repetir:** `pruebas/preparar.sh CARPETA_NUEVA`; al acabar dice el orden de las pruebas.
