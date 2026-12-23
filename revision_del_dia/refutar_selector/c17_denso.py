import gzip, json, os, glob, numpy as np, time
os.environ.update(HF_HUB_OFFLINE='1', TRANSFORMERS_OFFLINE='1', TOKENIZERS_PARALLELISM='false')
SC = "/Users/xavimartinezcontero/Library/Application Support/Claude/scratch-workspaces/ad246413-3b45-4d2e-a0b7-d16754450972/affbb7eb-a80a-41d0-b800-56ee458664fb/scratch-2026-12-22-bc9e4d/"
BANK = '/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/work/audit_interacciones/IX_Lanzar/questions.jsonl.gz'
t0 = time.time(); R = [json.loads(l) for l in gzip.open(BANK, 'rt', encoding='utf-8')]; z = np.load(SC + 'selector_contexto/rasgos.npz'); FD = z['FD']; Q = z['QD']; ini = np.r_[0, np.cumsum(np.bincount(Q))]
import torch; torch.set_num_threads(1)
from transformers import AutoTokenizer, AutoModel
MD = glob.glob(os.path.expanduser('~/.cache/huggingface/hub/models--sentence-transformers--all-MiniLM-L6-v2/snapshots/*'))[0]
tok = AutoTokenizer.from_pretrained(MD, local_files_only=True); mod = AutoModel.from_pretrained(MD, local_files_only=True).eval()
def emb(tx):
    out = []
    with torch.inference_mode():
        for a in range(0, len(tx), 32):
            x = tok(tx[a:a + 32], padding=True, truncation=True, max_length=128, return_tensors='pt'); hh = mod(**x).last_hidden_state; m = x['attention_mask'].unsqueeze(-1).to(hh.dtype)
            out.append(torch.nn.functional.normalize((hh * m).sum(1) / m.sum(1), dim=-1).numpy())
    return np.concatenate(out)
mx = [0, 0, 0]
for qi in list(np.random.default_rng(0).choice(len(R), 8, replace=False)):
    r = R[qi]; tx = [r['question']] + r['titles'] + [t + '. ' + s.strip() for t, ss in zip(r['titles'], r['sentences']) for s in ss]; E = emb(tx); eq = E[0]; nd = len(r['titles']); k = 1 + nd; dd = []; dt = E[1:1 + nd] @ eq
    for ss in r['sentences']: dd.append((E[k:k + len(ss)] @ eq).max() if ss else -1.); k += len(ss)
    dd = np.array(dd); f = FD[ini[qi]:ini[qi + 1]]; mx = [max(mx[0], np.abs(f[:, 11] - dd).max()), max(mx[1], np.abs(f[:, 12] - dd / dd.max()).max()), max(mx[2], np.abs(f[:, 14] - dt).max())]
print('8 preguntas al azar, MiniLM en CPU: diferencia maxima con rasgos.npz en dd %.1e, dn %.1e, dt %.1e | %.0f s' % (*mx, time.time() - t0))
