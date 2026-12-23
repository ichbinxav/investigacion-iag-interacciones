# WeightLab 22 UNIFIED — investigación privada, 22-12-2026

## Estado real
No existe sesión SSH accesible a Leonardo desde este proceso, ni GPU ni PyTorch local. No se ha enviado ningún trabajo Slurm ni demostrado la meta de 2,5 bits / +2 % PPL en 7B. El paquete permite enviar el barrido desde una sesión autenticada. No afirmar novedad, patente, ahorro energético ni superioridad global.

## Ejecutado localmente
`local_probe.json`: 36 contrastes sobre 12.288 grupos de 128 pesos (1.572.864 pesos BF16 de Qwen 7B, tres tensores parciales: cabeza, Q y V del bloque 27). Se verificaron los SHA256 de los dos fragmentos frente al registro extra.log archivado de WL20; `local_probe.py` conserva los hashes. Se muestrearon 4096 grupos por tensor, misma muestra para todos los métodos. Los datos no se redistribuyen. Se probó el decodificador independiente y el tamaño físico de los códigos. Los resultados son MSE relativo de pesos, NO PPL ni rendimiento de inferencia. `test_codec.py`: 18 configuraciones sintéticas de integridad. El trellis de cuatro estados se inspira en WL20, combina Hadamard, LUT gaussiana, Viterbi exacto y tres ajustes de escala FP16; nuevo soporte real a 2 bits. No es el QTIP oficial.

## Campaña preparada (no ejecutada en GPU)
- 32 combinaciones factoriales completas (5 interruptores: trellis vs escalar, preacondicionamiento diagonal, sensibilidad por gradiente de activación, prioridad de primeras capas y vocabulario, residual de rango 4).
- 5 presupuestos efectivos: 3,50 / 3,25 / 3,00 / 2,75 / 2,50; 160 tratamientos por familia. Configuración de 3 familias si están preparadas: Qwen2.5 7B, Mistral 7B v0.3 y Qwen2.5 14B. 480 candidatos si están las tres, más controles y pilotos. La asignación es un proxy de beneficio, no un óptimo demostrado. Temperatura elegida sobre desarrollo para todos. Corrección de bajo rango sobre activaciones BF16, no destilación KL de extremo a extremo. Entropía adaptativa y memoria auxiliar anteriores no están implementadas en esta campaña; se conservan como extensiones condicionadas por las ablaciones. No se cuenta como implementado lo no probado. No incluye un kernel GPU de inferencia comprimida. La simulación evalúa el modelo entero reconstruido en BF16 y empaqueta/contabiliza códigos, escalas, correcciones, metadatos y archivos comunes; no demuestra ahorro RAM/energía. El layout es experimental y no incluye cargador completo para serving.
- Para cada familia: controles internos 4,0/4,25 efectivos, original BF16 y AWQ/GPTQ si los checkpoints están presentes y son compatibles. 3 controles internos seleccionados por desarrollo, 2 finalistas por presupuesto. Los controles oficiales nominales no son necesariamente 4 bits efectivos. No se ejecutan implementaciones oficiales QTIP/AQLM/QuIP; añadirlas antes de proclamar SOTA.
- Selección por PPL de desarrollo, evaluación final de 128 ventanas de 256 tokens sin filtrar vocabulario, comparación emparejada y cota superior bootstrap con ajuste Bonferroni sobre candidatos y controles. No se hace selección por test en el listado automático. La confirmación externa en C4/multilingüe y razonamiento (MMLU/GSM8K/HumanEval), más serving empaquetado con latencia y energía y una nueva réplica independiente, siguen pendientes. Calibración / dev / test separados por split, sin garantía de contaminación del preentrenamiento. Los resultados del test deben quedar reservados hasta congelar candidatos.

## Lanzamiento en Leonardo
1. Copiar este ZIP a Leonardo, extraerlo en $WORK o scratch. No usar simultáneamente múltiples lanzadores en la misma carpeta.
2. Activar el entorno CUDA de Interacciones con Python, PyTorch, Transformers, Accelerate, Safetensors, NumPy, SciPy, Datasets y backends requeridos por los checkpoints AWQ/GPTQ. Verificar los modelos locales y sus revisiones, idealmente snapshots fijados. No descargar automáticamente cientos de GB. Por defecto busca $WORK/ix68_models. Los nombres esperados están en plan22.py; adaptar a tu instalación.
3. Preparar los datos en $WORK/wl22_data desde el login con Internet. `python prepare_data.py "$WORK/wl22_data" --revision COMMIT_VERIFICADO` (obtener/vincular el commit de Salesforce/wikitext antes de ejecutar; no inventar un hash). Alternativamente proporcionar cal.jsonl, dev.jsonl y test.jsonl, líneas JSON con campo text y splits disjuntos, suficientes tokens. Guardar manifest.json y hashes. No mezclar con datos de test históricos. La campaña presupone datos ingleses para WikiText, añadir una segunda evaluación externa después de seleccionar.
4. Exportar las rutas y cuenta (la cuenta es la autorizada por tu asignación Leonardo):
```
export WL_ACCOUNT=TU_PROYECTO
export WL_MODELS="$WORK/ix68_models"
export WL_DATA="$WORK/wl22_data"
export WL_OUT="$WORK/wl22_results"
export WL_PYTHON="$(command -v python)"
export WL_PARALLEL=8  # limitar según saldo y límites QoS
bash lanzar.sh
```
El lanzador envía pilotos, el barrido completo si el piloto pasa, y evaluación final dependiente. Todos los ID se escriben en logs/recibo. No relanzar si ya existe un recibo. Los jobs GPU usan 16 CPU y una GPU cada uno, límite de 6h; el piloto 90 min. Recursos estimados, no tiempos medidos. Concurrency 8 configurable; revisar saldo, límites y VRAM (14B puede requerir más que una GPU con 32 GiB; el piloto falla de forma explícita). La ejecución GPU no ha sido probada en este entorno. Si falla un tratamiento, no se imputa resultado: consultar logs; el final solo recoge los tratamientos cuyo JSON se escribió.
5. Tras finalizar `python summarize22.py "$WL_OUT"`. Dev/pilot nunca leen test.jsonl. El campo full_target en summary significa 2,5 bits con cota de PPL menor al 2 % *en ese ensayo* y con al menos un control externo oficial presente, NO validación comercial o SOTA. Si faltan controles oficiales, solo resultado interno. Si no alcanza el objetivo, no se debe cambiar la métrica ni reutilizar test para seleccionar; diseñar ronda siguiente con dev y un test nuevo. No hay promesa de convergencia.

`WL_PACK=1` antes de lanzar conserva los payloads binarios de finalistas; por defecto solo se guardan las métricas y el índice de los registros reales generados para no consumir decenas de GB. Incluir repositorio/modelos/licencias y revisión exacta al compartir. 

## Replay adicional de modelos completos pequeños, ejecutado localmente
`pythia_replay.json`: 1.024 predicciones (ocho ventanas históricas) del Pythia 70M completo, regeneradas por inferencia CPU desde los cuatro archivos reales de pesos del paquete `WeightLab_Cancelacion.zip`. No es una evaluación independiente ni un nuevo candidato WL22. PPL E8 protegido 120,8419 (3,92072 bits); mejor variante con corrección negativa 124,4587 (2,49397 bits), +2,993 % frente al control; no cumple 2 %. Para replicar extraer el archivo anterior a una carpeta aparte, copiar replay_pythia.py allí y ejecutar `bash setup.sh && OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=4 python replay_pythia.py /ruta/pythia_replay.json`. 
