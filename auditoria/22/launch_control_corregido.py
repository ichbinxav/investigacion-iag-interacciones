"""Prepare immutable manifests; submit each phase only through the shared resource gate.

New local preparation tool. No inference, downloads, or implicit sbatch submission.
"""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
GATE = ROOT.parents[1] / 'Leonardo_Jobs' / 'resource_gate.py'
NAMES = ('Qwen2.5-7B-Instruct', 'Mistral-7B-Instruct-v0.3', 'Qwen2.5-14B-Instruct')
METHODS = ('full','B','E','F','I','L','A','C','D','prior','crossfit','bm25_docs',
           'A_bm25','A_tfidf','A_rrf','B_bm25','B_tfidf','B_rrf','G','H','J','K')


def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def model_inventory(path):
    config = path / 'config.json'
    if not config.is_file():
        raise ValueError(f'Missing model config: {path}')
    weights = sorted(path.glob('*.safetensors'))
    if not weights or any(p.stat().st_size <= 8 for p in weights):
        raise ValueError(f'Missing/empty model weight shards: {path}')
    for index in path.glob('*.safetensors.index.json'):
        for shard in set(json.loads(index.read_text())['weight_map'].values()):
            if not (path / shard).is_file():
                raise ValueError(f'Missing model shard: {path / shard}')
    return {'path': str(path), 'config_sha256': sha(config),
            'weight_metadata': {p.name: [p.stat().st_size, p.stat().st_mtime_ns] for p in weights},
            'source_revision_sha256': sha(path / 'SOURCE_REVISION.json')
            if (path / 'SOURCE_REVISION.json').is_file() else None,
            'full_weight_integrity_verified': False}


def rows_for(models, root, run):
    pilot, full = [], []
    ll = root / 'llmlingua-2-bert-base-multilingual-cased-meetingbank'
    pr = root / 'provence-reranker-debertav3-v1'
    comparators = []
    if (ll / 'config.json').is_file() and (root / 'tiktoken_cache').is_dir():
        comparators.append(('llmlingua2', ll, (.35, .50, .65)))
    if (pr / 'config.json').is_file() and (root / 'nltk_data').is_dir():
        comparators.append(('provence', pr, (.10, .50)))
    for model in models:
        name = Path(model).name
        for phase, rows, methods, limit in [('pilot', pilot, ('full','B','E'), 8),
                                            ('full', full, METHODS, 3205)]:
            dest = run / 'results' / phase / name
            for method in methods:
                rows.append([model, method, method, limit, str(dest), '-', .4])
            for method, compressor, rates in comparators:
                for rate in rates[:1] if phase == 'pilot' else rates:
                    variant = method + '_' + str(round(100 * rate))
                    rows.append([model, method, variant, limit, str(dest), str(compressor), rate])
            rows.append([model, 'profile', 'profile', 8 if phase == 'pilot' else 64,
                         str(dest / 'profile'), '-', .4])
            if name == NAMES[0]:
                modes = ('nearest2','balanced2') if phase == 'pilot' else (
                    'nearest2','nearest3','nearest4','balanced2','balanced3','balanced4')
                for mode in modes:
                    for method in ('B',) if phase == 'pilot' else ('full','B'):
                        rows.append([model, method, f'quant_{mode}_{method}', limit,
                                     str(dest), 'quant:' + mode, .4])
                rows.append([model, 'compute', 'compute', 0, str(dest / 'compute'), '-', .4])
    return {'pilot': pilot, 'full': full}


def prepare(args):
    if not args.models or not args.run_root:
        raise ValueError('prepare requires --models STAGED_MODEL_ROOT --run-root NEW_ABSOLUTE_DIRECTORY')
    root = Path(args.models).expanduser().resolve()
    run = Path(args.run_root).expanduser().resolve()
    if run.exists():
        raise ValueError('Use a new run directory; existing experiments are preserved.')
    selected = [root / name for name in NAMES if (root / name / 'config.json').is_file()]
    if not selected:
        raise ValueError('No requested model exists locally; nothing was created or submitted.')
    inventory = {str(path): model_inventory(path) for path in selected}
    rows = rows_for([str(path) for path in selected], root, run)
    for task in rows['full']:
        asset = task[5]
        if asset != '-' and not asset.startswith('quant:'):
            inventory[asset] = model_inventory(Path(asset))
    run.mkdir(parents=True)
    (run / 'logs').mkdir()
    manifests = {}
    for stage, tasks in rows.items():
        path = run / (stage + '.tsv')
        with open(path, 'x', newline='') as stream:
            csv.writer(stream, delimiter='\t', lineterminator='\n').writerows(tasks)
        manifests[stage] = {'path': str(path), 'sha256': sha(path), 'tasks': len(tasks),
                            'wall_minutes': 10 if stage == 'pilot' else 120,
                            'maximum_gpu_hours': len(tasks) * (10 if stage == 'pilot' else 120) / 60}
    plan = {'schema': 1, 'state': 'prepared_not_submitted', 'models': inventory,
            'missing_requested_models': [name for name in NAMES if root / name not in selected],
            'data_sha256': sha(ROOT / 'questions.jsonl.gz'),
            'code_sha256': {p.name: sha(p) for p in ROOT.iterdir() if p.suffix in ('.py', '.sh')},
            'manifests': manifests,
            'maximum_total_gpu_hours': sum(v['maximum_gpu_hours'] for v in manifests.values()),
            'selector_execution_cost_known': False, 'cohort': 'historical_not_independent',
            'quantization': 'simulated_dequantized_BF16_not_WeightLab',
            'global_resource_control': str(GATE)}
    path = run / 'plan.json'
    path.write_text(json.dumps(plan, indent=2) + '\n')
    print(json.dumps({'plan': str(path), 'manifests': manifests,
                      'maximum_total_gpu_hours': plan['maximum_total_gpu_hours']}, indent=2))


def verify_plan(path):
    plan = json.loads(path.read_text())
    if sha(ROOT / 'questions.jsonl.gz') != plan['data_sha256']:
        raise ValueError('Dataset changed after preparation.')
    for name, digest in plan['code_sha256'].items():
        if sha(ROOT / name) != digest:
            raise ValueError('Source changed after preparation: ' + name)
    for entry in plan['manifests'].values():
        if sha(Path(entry['path'])) != entry['sha256']:
            raise ValueError('Task manifest changed after preparation.')
    for name, record in plan['models'].items():
        if model_inventory(Path(name)) != record:
            raise ValueError('Model metadata changed after preparation: ' + name)
    return plan


def validate_pilot_outputs(manifest):
    from evaluate import choose, load, read_lines
    all_rows = load()
    with open(manifest, newline='') as stream:
        tasks = list(csv.reader(stream, delimiter='\t'))
    for model, method, variant, count, folder, compressor, rate in tasks:
        root = Path(folder)
        if method in ('profile', 'compute'):
            file = root / ('profiles.jsonl' if method == 'profile' else 'compute.jsonl')
            records = [json.loads(line) for line in file.read_text().splitlines() if line.strip()]
            if method == 'profile':
                expected = {(r['id'], m) for r in choose(all_rows, int(count))
                            for m in ('full','A','B','C','D')}
                actual = {(r['id'], r['method']) for r in records}
                if actual != expected or len(records) != len(expected):
                    raise ValueError('Pilot profile incomplete or duplicated: ' + folder)
            elif len(records) != 144:
                raise ValueError('Pilot compute incomplete: ' + folder)
        else:
            result = root / (variant + '.jsonl')
            expected = {r['id'] for r in choose(all_rows, int(count))}
            if set(read_lines(result)) != expected:
                raise ValueError('Pilot inference incomplete: ' + str(result))
            config = json.loads((root / (variant + '.config.json')).read_text())
            if (config['model'] != model or config['method'] != method or config['limit'] != int(count)
                    or config['data'] != sha(ROOT/'questions.jsonl.gz')
                    or config['script'] != sha(ROOT/'evaluate.py')):
                raise ValueError('Pilot configuration mismatch: ' + str(result))
    return len(tasks)


def pilot_completed(job_id, task_count):
    if not str(job_id).isdigit():
        raise ValueError('A verified numeric pilot Slurm array ID is required.')
    result = subprocess.run(['sacct','-X','--noheader','--parsable2','-j',str(job_id),
                             '--format=JobID%64,State%30,ExitCode'], check=True,
                            text=True, capture_output=True)
    states = {}
    for line in result.stdout.splitlines():
        fields = line.strip().split('|')
        if len(fields) >= 3:
            states[fields[0]] = (fields[1], fields[2])
    for index in range(task_count):
        if states.get(f'{job_id}_{index}') != ('COMPLETED', '0:0'):
            raise ValueError('Pilot not COMPLETED with successful exit for every array task.')


def submit_phase(args):
    required = ('plan','preflight','ledger','account','max_gpu_hours')
    if any(getattr(args, name) is None for name in required):
        raise ValueError('pilot/full requires --plan --preflight --ledger --account --max-gpu-hours')
    if not GATE.is_file():
        raise ValueError('Shared Leonardo resource gate unavailable; submission disabled.')
    if not 1 <= args.parallel <= 8:
        raise ValueError('Concurrency must be between 1 and 8, including the shared campaign limit.')
    plan_path = Path(args.plan).resolve()
    plan = verify_plan(plan_path)
    record = plan['manifests'][args.stage]
    dependency = None
    if args.stage == 'full':
        previous = json.loads((plan_path.parent / 'pilot.slurm.json').read_text())
        pilot_id = previous.get('slurm_job_id')
        previous_plan = previous.get('plan', {})
        if (previous.get('campaign') != 'Interacciones' or previous.get('stage') != 'pilot'
                or previous_plan.get('research_plan_sha256') != sha(plan_path)
                or previous_plan.get('export', {}).get('IX_MANIFEST') != plan['manifests']['pilot']['path']):
            raise ValueError('Pilot receipt does not belong to this immutable experiment plan.')
        if args.pilot_job_id and str(args.pilot_job_id) != str(pilot_id):
            raise ValueError('Pilot job ID differs from the recorded shared-gate receipt.')
        if args.submit:
            count = validate_pilot_outputs(plan['manifests']['pilot']['path'])
            pilot_completed(pilot_id, count)
        dependency = 'afterok:' + str(pilot_id)
    env = dict(IX_PYTHON=os.path.abspath(sys.executable), IX_MANIFEST=record['path'],
               IX_BATCH=str(args.batch), IX_RUN_PLAN=str(plan_path), IX_CODE_ROOT=str(ROOT))
    resource_plan = dict(schema_version=1, campaign='Interacciones', stage=args.stage,
                         account=args.account, partition='boost_usr_prod', workdir=str(ROOT),
                         script=str(ROOT/'campaign_job.sh'), tasks=record['tasks'],
                         parallel=args.parallel, gpus_per_task=1, cpus_per_task=8,
                         mem_per_task_mb=120000, wall_minutes=record['wall_minutes'],
                         max_gpu_hours=args.max_gpu_hours, export=env,
                         research_plan_sha256=sha(plan_path), manifest_sha256=record['sha256'])
    if dependency:
        resource_plan['dependency'] = dependency
    resource_file = plan_path.parent / (args.stage + '.resource-plan.json')
    if resource_file.exists():
        if json.loads(resource_file.read_text()) != resource_plan:
            raise ValueError('Resource plan changed; use a new run directory.')
    else:
        with open(resource_file, 'x') as stream:
            json.dump(resource_plan, stream, indent=2)
    command = [sys.executable, str(GATE), '--plan', str(resource_file)]
    if args.submit:
        command += ['--submit','--preflight',str(Path(args.preflight).resolve()),
                    '--ledger',args.ledger,'--receipt',str(plan_path.parent/(args.stage+'.slurm.json'))]
    subprocess.run(command, cwd=ROOT, check=True)



def main():
    if sys.version_info < (3, 11):
        raise SystemExit('Python 3.11+ is required; set IX_PYTHON to the independent verified environment.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('prepare','pilot','full'), nargs='?', default='prepare')
    parser.add_argument('--models', default=os.environ.get('IX_MODELS'))
    parser.add_argument('--run-root')
    parser.add_argument('--plan')
    parser.add_argument('--preflight')
    parser.add_argument('--ledger', default=os.environ.get('WL_GLOBAL_LEDGER'))
    parser.add_argument('--account', default=os.environ.get('IX_ACCOUNT'))
    parser.add_argument('--max-gpu-hours', type=float)
    parser.add_argument('--parallel', type=int, default=1)
    parser.add_argument('--batch', type=int, default=1)
    parser.add_argument('--pilot-job-id')
    parser.add_argument('--submit', action='store_true')
    args = parser.parse_args()
    if args.batch < 1:
        parser.error('--batch must be positive')
    try:
        prepare(args) if args.stage == 'prepare' else submit_phase(args)
    except (ValueError, KeyError, OSError, subprocess.CalledProcessError) as error:
        parser.exit(2, f'Blocked: {error}\n')


if __name__ == '__main__':
    main()
