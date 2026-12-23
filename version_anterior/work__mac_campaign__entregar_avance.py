"""Publish a verified, usable handoff immediately while the original processes keep running."""
import datetime
import hashlib
import json
import subprocess
import sys
from pathlib import Path
from entregar import copy,delivery,mirror,prepare,project,read,stage

prepare()
delivery.mkdir(exist_ok=True)
target=delivery/'Avance_verificado'
if target.exists():raise FileExistsError(target)
mirror(project/'outputs',stage/'outputs')
mirror(project/'work',stage/'work')
suite=stage/'outputs/Benchmarks/Mac_Qwen'
ix=suite/'Interacciones'
def rows(path):
    with path.open('rb') as f:return {r['id']:r for l in f if l.endswith(b'\n') for r in [json.loads(l)]}
bank=rows(ix/'full.jsonl')
all_rows={m:rows(ix/(m+'.jsonl')) for m in read(ix/'config.json')['methods']}
assert len(bank)==3205 and len(all_rows)==22
lost=lambda rs:sum(bank[k]['em'] and not v['em'] for k,v in rs.items())
assert all(lost(rs)>0 for k,rs in all_rows.items() if k!='full')
e=all_rows['E']
assert set(e)==set(bank)
saving=100*(1-sum(r['input'] for r in e.values())/sum(r['input'] for r in bank.values()))
candidates=[read(p) for p in (suite/'WeightLab_barrido/dev').glob('b2.5-*/result.json')]
assert len(candidates)==32
winner=min(candidates,key=lambda r:r['raw_ppl'])
ext=read(suite/'Controles_externos/awq-dev.json')
tests=len(list((suite/'WeightLab_barrido/test').glob('*/result.json')))
dev=len(list((suite/'WeightLab_barrido/dev').glob('*/result.json')))
count=sum(map(len,all_rows.values()))
now=datetime.datetime.now().astimezone().isoformat(timespec='seconds')
text=f'''# Handoff para Claude · Interacciones AI y WeightLab

Instantánea local del {now}. Los procesos originales siguen en el Mac. La portada de la carpeta superior enlazará el cierre cuando terminen las mediciones y las verificaciones.

## Veredicto a esta hora

- **Interacciones. Objetivo descartado para las 21 políticas en Qwen2.5-0.5B-Instruct.** Cada política ya perdió al menos un acierto del contexto completo según coincidencia exacta normalizada. Hay {count:,} de 70.510 registros. El contexto completo obtuvo {sum(r['em'] for r in bank.values())} aciertos en 3.205 preguntas. E terminó con {sum(r['em'] for r in e.values())} aciertos, {lost(e)} pérdidas individuales, {sum(r['em'] and not bank[k]['em'] for k,r in e.items())} ganancias y un ahorro de entrada del {saving:.3f} %. El selector usó planes precalculados.
- **WeightLab. Objetivo sin demostrar.** Terminaron las 32 configuraciones a 2,5 bits en desarrollo. La mejor, máscara {winner['mask']}, obtuvo {winner['effective_bits']:.6f} bits por parámetro de payload y perplejidad {winner['raw_ppl']:.5f}. AWQ obtuvo {ext['raw_ppl']:.5f} en las mismas 6.144 posiciones. El barrido lleva {dev}/167 pruebas de desarrollo y {tests}/8 reservadas. En Pythia-70M el resultado local previo de 2,493972 bits empeoró el 6,2033 % frente al control de 3,92 bits. Falta el dictamen reservado de Qwen.

## Dónde está cada cosa

1. [Informe de la campaña](outputs/Benchmarks/Mac_Qwen/INFORME_LOCAL.md), [panel](outputs/Benchmarks/Mac_Qwen/panel.html) y [estados de proceso](outputs/Benchmarks/Mac_Qwen/avance.json). Los estados de esta copia tienen fecha. Los archivos originales siguen actualizándose fuera de la entrega.
2. [Interacciones](outputs/Benchmarks/Mac_Qwen/Interacciones) contiene revisión, preguntas emparejables por ID, respuestas, tokens, EM y F1. En wiki:7766 algunas respuestas incluyen el título correcto y el año, lo que penaliza la coincidencia exacta.
3. [Barrido WeightLab](outputs/Benchmarks/Mac_Qwen/WeightLab_barrido), [pilotos y checkpoints](outputs/Benchmarks/Mac_Qwen/WeightLab/pilot), [prueba de recarga](outputs/Benchmarks/Mac_Qwen/Conjunto_reparado) y [controles oficiales AWQ y GPTQ](outputs/Benchmarks/Mac_Qwen/Controles_externos). Las variantes externas son nominalmente de cuatro bits. Los archivos completos de pesos ocupan 11,83 y 7,44 bits por parámetro respectivamente.
4. [Biblioteca original](biblioteca_original) con los 46 archivos recuperados y [lista de los 22 ausentes](pendientes_biblioteca.json). [Pesos, datos y revisiones locales](work/mac_campaign), [reproducción Pythia](outputs/Benchmarks/Local_Mac) y [misión original](outputs/Reproducibility/mission_user.txt).

## Qué verificar y cómo continuar

- Desde esta carpeta, ejecuta `python3 verificar_entrega.py` para comprobar los ficheros contra el manifiesto SHA-256. Para recalcular métricas, trabaja sobre una copia. `python3 outputs/Benchmarks/Mac_Qwen/resumen.py` vuelve a emparejar los registros.
- Apple M5, 24 GB, Python 3.11.17 arm64, torch 2.15.0 con MPS, transformers 5.24.1, numpy 2.2.6 y scipy 1.17.1. El modelo completo utilizado es Qwen2.5-0.5B-Instruct. Los ensayos locales de Qwen 7B, Qwen 14B y Mistral 7B son mediciones de reconstrucción sobre muestras.
- Incidencias resueltas: conflicto de OpenMP al cargar el códec, discrepancia de recarga por orden de la transformada de Hadamard y falta de convergencia de la SVD. Los registros de los fallos están en [el primer intento](outputs/Benchmarks/Mac_Qwen/WeightLab/attempt_01_openmp) y [el historial de la SVD](outputs/Benchmarks/Mac_Qwen/WeightLab_barrido/historial_svd).
- El directorio original de ejecución es `{project}`. Comprueba los estados originales antes de iniciar otro proceso. El controlador reanuda los ensayos completados por archivo. El cierre exige los 70.510 registros, la selección en desarrollo, las evaluaciones reservadas, dos comprobaciones físicas de recarga y la comparación con AWQ y GPTQ. Cero envíos Slurm durante esta campaña local.
'''
(stage/'HANDOFF.md').write_text(text)
copy(project/'work/mac_campaign/verificar_entrega.py',stage/'verificar_entrega.py')
manifest={}
for p in sorted(stage.rglob('*')):
    if p.is_file() and p!=stage/'MANIFIESTO_SHA256.json':
        with p.open('rb') as f:digest=hashlib.file_digest(f,'sha256').hexdigest()
        manifest[str(p.relative_to(stage))]=dict(bytes=p.stat().st_size,sha256=digest)
(stage/'MANIFIESTO_SHA256.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False))
subprocess.run([sys.executable,'-B','verificar_entrega.py'],cwd=stage,check=True)
stage.rename(target)
(delivery/'HANDOFF.md').write_text('# Interacciones AI y WeightLab · Entrega para Claude\n\nAbre el [handoff con resultados verificados](Avance_verificado/HANDOFF.md). Los datos, pesos, checkpoints, código y documentos están en esa misma subcarpeta. El cierre de las campañas locales se añadirá aquí cuando terminen y pasen la verificación.\n')
print(now,count,dev,tests,saving,flush=True)
