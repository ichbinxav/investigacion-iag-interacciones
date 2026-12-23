"""Respuestas del modelo (Qwen 0,5B, MPS) con el contexto que manda PUENTE con UMBRAL y con FIJO, alfa = 2 %.
Mismo protocolo que politicas_contexto/runner.py: plantilla de chat, voraz, 32 tokens, lote 2. Reanudable.
Uso: gen.py N segundos_maximos"""
import gzip, json, hashlib, os, sys, time, subprocess, shutil
os.environ.update(HF_HUB_OFFLINE='1', TRANSFORMERS_OFFLINE='1', TOKENIZERS_PARALLELISM='false')
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
C = '/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/work/'
N = int(sys.argv[1]); TOPE = float(sys.argv[2]); t0 = time.time()
R = {}
for l in gzip.open(C + 'audit_interacciones/IX_Lanzar/questions.jsonl.gz', 'rt', encoding='utf-8'):
    d = json.loads(l); R[d['id']] = d
SEL = json.load(open('seleccion_puente.json'))['sel']
orden = sorted(SEL['UMBRAL'], key=lambda i: hashlib.sha256(('LXVIII-20261222-' + i).encode()).hexdigest())[:N]      # orden congelado de la campana
def contexto(s, docs): return '\n'.join(s['titles'][j] + '\n' + ''.join(s['sentences'][j]) for j in sorted(docs))
texto = lambda s, c: 'Answer the question with the shortest correct answer only.\nQuestion: ' + s['question'] + '\nContext: ' + c
def bateria():
    try: return int(subprocess.run(['pmset', '-g', 'batt'], capture_output=True, text=True).stdout.split('%')[0].split()[-1])
    except Exception: return 100
assert torch.backends.mps.is_available(); torch.set_num_threads(2)
MD = C + 'mac_campaign/model'; tok = AutoTokenizer.from_pretrained(MD, local_files_only=True, padding_side='left')
model = AutoModelForCausalLM.from_pretrained(MD, dtype=torch.bfloat16, local_files_only=True).eval().to('mps')
eos = model.generation_config.eos_token_id; stop = set(eos if isinstance(eos, list) else [eos]); b0 = bateria(); print('bateria al empezar', b0, flush=True)
for brazo in ('UMBRAL', 'FIJO'):
    f = f'gen_{brazo}.jsonl'; hechas = {json.loads(l)['id'] for l in open(f)} if os.path.exists(f) else set(); pend = [i for i in orden if i not in hechas]
    with open(f, 'a') as out, torch.inference_mode():
        for a in range(0, len(pend), 2):
            if time.time() - t0 > TOPE: print('tope de reloj'); break
            if a % 40 == 0:
                b = bateria(); lib = shutil.disk_usage('.').free / 1e6
                print(brazo, len(hechas) + a, 'de', len(orden), '| bateria', b, '| %.0f s' % (time.time() - t0), flush=True)
                if b < max(8, b0 - 5) or lib < 500: print('PARO: bateria o disco'); sys.exit(3)
            lote = [R[i] for i in pend[a:a + 2]]
            pr = [tok.apply_chat_template([dict(role='user', content=texto(s, contexto(s, SEL[brazo][s['id']])))], tokenize=False, add_generation_prompt=True) for s in lote]
            x = tok(pr, return_tensors='pt', padding=True, add_special_tokens=False).to('mps')
            g = model.generate(**x, do_sample=False, max_new_tokens=32, pad_token_id=tok.pad_token_id)
            for s, m, seq in zip(lote, x.attention_mask, g):
                ids = seq[x.input_ids.shape[1]:].tolist(); n = next((k for k, t in enumerate(ids) if t in stop), len(ids))
                out.write(json.dumps(dict(id=s['id'], answer=tok.decode(ids[:n], skip_special_tokens=True).strip(), input=int(m.sum()), output=n + (n < len(ids)), docs=SEL[brazo][s['id']])) + '\n'); out.flush()
print('TERMINADO %.0f s' % (time.time() - t0))
