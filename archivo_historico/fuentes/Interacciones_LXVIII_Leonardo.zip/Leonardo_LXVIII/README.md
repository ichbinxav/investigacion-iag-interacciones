# Interacciones LXVIII — Campaña Leonardo
Investigación privada de Xavier M. Contero, 22 diciembre 2026.

**Lista para trasladar y probar. No ejecutada en Leonardo todavía.** Se recuperaron los experimentos CPU LXVII, incluido el piloto real de tres preguntas binarias. Fueron 2/3 aciertos con contexto completo, 3/3 con A, B y BM25. B consumió 359 frente a 856 tokens (58,06% menos), A 401. El 7B cuantizado WeightLab se ejecutó por sus 28 capas; se restringió la respuesta a sí/no. La muestra es exploratoria. No hay prueba de ahorro industrial ni comparación con Claude o ChatGPT.

## 1. Campaña
Banco congelado de 3.205 preguntas: 2WikiMultiHopQA (2000) y HotpotQA (1205). Se mantienen las etiquetas al margen de los prompts. Se incluyen 14 políticas históricas de contexto, selección de documentos y frases, incluyendo A, B, C, D y crossfit. Los datos se habían usado históricamente; las cifras históricas no constituyen una prueba prospectiva independiente.
- A: 58,62% de ahorro de entrada, evidencia completa 3175/3205.
- B: 60,22%, 3154/3205.
- C: 63,03%, 3107/3205.
- D: 65,05%, 3086/3205.
- Crossfit 60%: 60,07%, 3154/3205.
Estas cifras usan el prompt antiguo; el programa GPU medirá nuevamente los tokens con la plantilla de cada modelo.
- Qwen2.5-7B-Instruct BF16, Mistral-7B-Instruct-v0.3 BF16, Qwen2.5-14B-Instruct BF16.
- Por modelo, 14 políticas, LLMLingua-2 oficial a tres tasas, Provence oficial a dos umbrales, 64 preguntas de perfil GPU y caché exacta.
- Con Qwen 7B, seis cuantizaciones simuladas (2, 3 y 4 bits, redondeo convencional y conservación de suma por grupos), cada una con contexto completo y B. Los pesos permanecen en BF16 dequantizado. No se reivindica reducción física de memoria ni aceleración de kernels. No corresponde a ejecutar la implementación WeightLab empaquetada.
- Compute: 144 casos con matrices en GPU y errores artificiales compensados, comparación frente al recálculo usando proyecciones conocidas.
- Certificación: calibrar una decisión de recuperar contexto sobre el 40% de las preguntas y comprobar el coste total y las pérdidas en el 60% restante. Los datos históricos siguen sin ser una prueba externa definitiva.

Son 73 tareas completas (3 modelos por 20 tareas, más 13), además de tres tareas previas de 64 preguntas. Cada tarea tiene una GPU y ocho CPU de Slurm. Configuración inicial de ocho tareas completas concurrentes y límite de dos horas cada una (hasta 146 GPU-horas solicitadas, más 1,5 de comprobación). El clúster decide la asignación efectiva. Se puede ajustar según saldo y rendimiento. Los modelos y paquetes de Python no se incluyen en el ZIP. Necesitan aproximadamente 60–70 GB para los tres modelos y los compresores.

## 2. Conexión y preparación
En la terminal Mac, con certificado SSH CINECA válido (consultar https://docs.hpc.cineca.it/general/access.html):
```bash
ssh TU_USUARIO@login.leonardo.cineca.it
```
Desde otra terminal del Mac, tras descargar este ZIP, usar SCP a tu espacio autorizado. Sustituye el usuario y el nombre de archivo local cuando proceda:
```bash
scp ~/Downloads/Interacciones_LXVIII_Leonardo.zip TU_USUARIO@login.leonardo.cineca.it:~/
```
En Leonardo:
```bash
cd "$WORK"
unzip -n ~/Interacciones_LXVIII_Leonardo.zip
cd Leonardo_LXVIII
bash preflight.sh
sha256sum -c MANIFEST.sha256
```
Si WORK no corresponde a la asignación autorizada, elegir la carpeta de trabajo de esa asignación. Confirmar el proyecto, espacio, módulos y saldo. No ejecutar modelos en nodos de login. Partición Booster documentada: https://docs.hpc.cineca.it/hpc/leonardo.html.

Preparar un entorno Python que tenga PyTorch con CUDA compatible con los nodos y las dependencias de requirements-gpu.txt. No instalar paquetes sobre el entorno de OLFUCKTORY ni sobrescribirlo. No es posible fijar módulos exactos sin ver module avail. Preparar las descargas oficiales en una máquina y ubicación que permitan conexión a Hugging Face. Por ejemplo, con el entorno ya preparado:
```bash
python stage_models.py "$WORK/ix68_models" --all-models --with-provence
```
Este paso de red descarga snapshots, registra revisiones y prepara los tokenizadores. Si Leonardo no permite descargas, preparar externamente y transferir. Los trabajos de evaluación usan pesos locales, con el modo offline de Hugging Face. Provence requiere código oficial personalizado y recursos NLTK; la copia oficial se verifica estáticamente antes de cargarla, sin que ello equivalga a un aislamiento completo. Se usa solo para investigación comparativa bajo su licencia; su redistribución o uso comercial exige revisar condiciones.

## 3. Lanzar todo
Una vez disponibles las rutas reales:
```bash
export IX_ACCOUNT="CUENTA_AUTORIZADA"
export IX_PYTHON="/ruta/absoluta/al/python"
export IX_MODELS="$WORK/ix68_models"
export IX_PARALLEL=8
export IX_WALL=02:00:00
export IX_BATCH=8
bash submit_all.sh
```
La orden genera dos manifiestos, lanza tres comprobaciones preliminares y deja en cola las 73 tareas completas con dependencia de éxito de la comprobación. Los fallos de comparadores particulares no cancelan los demás trabajos. Cada método escribe en un archivo distinto. No lanzar dos trabajos sobre el mismo archivo de resultados. Si expira el tiempo, relanzar exclusivamente las tareas incompletas con el mismo manifiesto y configuración. Los archivos JSONL se guardan por lotes y se pueden reanudar; las medidas perfil y Compute se guardan por separado y requieren nueva carpeta si se interrumpen.
```bash
squeue -u "$USER"
ls logs/
python report_campaign.py campaign-FECHA.tsv
python optimize_gpu.py results/full/Qwen2.5-7B-Instruct
```
El manifiesto exacto aparece en el recibo de submit_all.sh. El informe indica cuántas tareas tienen todas sus filas. No contar tareas parciales como completadas.

## 4. Mediciones y límites
- EM normalizado, F1, aciertos ganados y perdidos por pareja. Tokens de entrada y salida y tiempo de ejecución por lote, coste adicional de compresión, pico de memoria asignada.
- Las selecciones de Interacciones están precalculadas en este banco; el tiempo de renderizado registrado no mide entrenamiento ni coste real de seleccionar documentos nuevos. Para estimar ahorro neto de producción hay que incorporar ese coste y también recuperación, caché y errores. La comparación de tiempo no es una factura.
- Regla de aceptación calibrada y simulación exacta de facturación por tokens de las dos llamadas si recuperamos contexto. Garantía estadística marginal condicionada a intercambiabilidad, política fija y calibración independiente. No garantiza cero regresiones individuales futuras.
- La prueba de caché separada mide bytes de KV, prefill frío y reutilización controlada del 75% del prefijo idéntico. No supone una tasa real de acierto de caché.
- Telemetría de potencia/memoria/utilización cada segundo cuando se identifica la GPU asignada. No mide la energía de todo el centro de datos; no extrapolar. Las optimizaciones de GPU no se han ejecutado aún. Se verificaron datos, sintaxis, lógica de coste y pruebas unitarias en CPU.
- Riesgo de incompatibilidad del entorno real de GPU, módulos, versiones y código de terceros; preflight y comprobación previos. El objetivo >60% de ahorro y cero pérdidas se comprueba, no se presupone.

## 5. Fuentes
- https://huggingface.co/datasets/framolfese/2WikiMultihopQA
- https://huggingface.co/datasets/hotpotqa/hotpot_qa
- https://huggingface.co/Qwen/Qwen2.5-7B-Instruct
- https://huggingface.co/Qwen/Qwen2.5-14B-Instruct
- https://huggingface.co/mistralai/Mistral-7B-Instruct-v0.3
- https://github.com/microsoft/LLMLingua
- https://huggingface.co/naver/provence-reranker-debertav3-v1
- Histórico interno Interacciones LXII–LXVII. El CSV del piloto conserva puntuaciones, respuestas, preguntas y cantidades.
