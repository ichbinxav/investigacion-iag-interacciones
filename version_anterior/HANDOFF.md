# Handoff para Claude · Interacciones AI y WeightLab

Instantánea local del 2026-12-22T04:11:08+01:00. Los procesos originales siguen en el Mac. La portada de la carpeta superior enlazará el cierre cuando terminen las mediciones y las verificaciones.

## Veredicto a esta hora

- **Interacciones. Objetivo descartado para las 21 políticas en Qwen2.5-0.5B-Instruct.** Cada política ya perdió al menos un acierto del contexto completo según coincidencia exacta normalizada. Hay 6,760 de 70.510 registros. El contexto completo obtuvo 116 aciertos en 3.205 preguntas. E terminó con 123 aciertos, 70 pérdidas individuales, 77 ganancias y un ahorro de entrada del 59.119 %. El selector usó planes precalculados.
- **WeightLab. Objetivo sin demostrar.** Terminaron las 32 configuraciones a 2,5 bits en desarrollo. La mejor, máscara 15, obtuvo 2.499865 bits por parámetro de payload y perplejidad 77.45049. AWQ obtuvo 20.52785 en las mismas 6.144 posiciones. El barrido lleva 65/167 pruebas de desarrollo y 0/8 reservadas. En Pythia-70M el resultado local previo de 2,493972 bits empeoró el 6,2033 % frente al control de 3,92 bits. Falta el dictamen reservado de Qwen.

## Dónde está cada cosa

1. [Informe de la campaña](outputs/Benchmarks/Mac_Qwen/INFORME_LOCAL.md), [panel](outputs/Benchmarks/Mac_Qwen/panel.html) y [estados de proceso](outputs/Benchmarks/Mac_Qwen/avance.json). Los estados de esta copia tienen fecha. Los archivos originales siguen actualizándose fuera de la entrega.
2. [Interacciones](outputs/Benchmarks/Mac_Qwen/Interacciones) contiene revisión, preguntas emparejables por ID, respuestas, tokens, EM y F1. En wiki:7766 algunas respuestas incluyen el título correcto y el año, lo que penaliza la coincidencia exacta.
3. [Barrido WeightLab](outputs/Benchmarks/Mac_Qwen/WeightLab_barrido), [pilotos y checkpoints](outputs/Benchmarks/Mac_Qwen/WeightLab/pilot), [prueba de recarga](outputs/Benchmarks/Mac_Qwen/Conjunto_reparado) y [controles oficiales AWQ y GPTQ](outputs/Benchmarks/Mac_Qwen/Controles_externos). Las variantes externas son nominalmente de cuatro bits. Los archivos completos de pesos ocupan 11,83 y 7,44 bits por parámetro respectivamente.
4. [Biblioteca original](biblioteca_original) con los 46 archivos recuperados y [lista de los 22 ausentes](pendientes_biblioteca.json). [Pesos, datos y revisiones locales](work/mac_campaign), [reproducción Pythia](outputs/Benchmarks/Local_Mac) y [misión original](outputs/Reproducibility/mission_user.txt).

## Qué verificar y cómo continuar

- Desde esta carpeta, ejecuta `python3 verificar_entrega.py` para comprobar los ficheros contra el manifiesto SHA-256. Para recalcular métricas, trabaja sobre una copia. `python3 outputs/Benchmarks/Mac_Qwen/resumen.py` vuelve a emparejar los registros.
- Apple M5, 24 GB, Python 3.11.17 arm64, torch 2.15.0 con MPS, transformers 5.24.1, numpy 2.2.6 y scipy 1.17.1. El modelo completo utilizado es Qwen2.5-0.5B-Instruct. Los ensayos locales de Qwen 7B, Qwen 14B y Mistral 7B son mediciones de reconstrucción sobre muestras.
- Incidencias resueltas: conflicto de OpenMP al cargar el códec, discrepancia de recarga por orden de la transformada de Hadamard y falta de convergencia de la SVD. Los registros de los fallos están en [el primer intento](outputs/Benchmarks/Mac_Qwen/WeightLab/attempt_01_openmp) y [el historial de la SVD](outputs/Benchmarks/Mac_Qwen/WeightLab_barrido/historial_svd).
- El directorio original de ejecución es `/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a`. Comprueba los estados originales antes de iniciar otro proceso. El controlador reanuda los ensayos completados por archivo. El cierre exige los 70.510 registros, la selección en desarrollo, las evaluaciones reservadas, dos comprobaciones físicas de recarga y la comparación con AWQ y GPTQ. Cero envíos Slurm durante esta campaña local.
