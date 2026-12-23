"""Banco: comprimir SOLO la tabla de vocabulario (atada) de Qwen2.5-0.5B-Instruct.

Simulacion descuantizada en bf16: no es un banco de velocidad ni de memoria empaquetada.
"""
import argparse, hashlib, json, math, sys, time
from pathlib import Path
import numpy as np
import torch

ROOT = Path("/private/tmp/claude-501/s/042050857586/scratchpad/cabeza")
sys.path.insert(0, str(ROOT / "lib"))
from codec import encode, decode  # noqa: E402
from transformers import AutoModelForCausalLM  # noqa: E402

MODEL = "/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/work/mac_campaign/model"
VOCAB, DIM = 151936, 896
NPARAM_TABLE = VOCAB * DIM
NPARAM_MODEL = 494032768
THR = 24576                      # frontera declarada: bajo < 24576 <= alto
NBANDS = 6
BAND_EDGES = [0, 24576, 49152, 73728, 98304, 122880, VOCAB]


# ---------------------------------------------------------------- asignacion
def seg_widths(n, lo, n_hi):
    """n filas: n_hi a lo+1 bits y el resto a lo, repartidas de forma uniforme (Bresenham)."""
    assert 0 <= n_hi <= n
    w = np.full(n, int(lo), dtype=np.int32)
    if n_hi > 0:
        idx = (np.arange(n_hi, dtype=np.int64) * n) // n_hi
        assert len(np.unique(idx)) == n_hi
        w[idx] = int(lo) + 1
    return w


_RANKED = None
def ranked_rows():
    """Filas ordenadas por frecuencia DESCENDENTE medida solo en la particion de calibracion."""
    global _RANKED
    if _RANKED is None:
        cnt = np.load(ROOT / "data" / "cal_counts.npy")
        assert cnt.shape == (VOCAB,)
        _RANKED = np.argsort(-cnt, kind="stable")
    return _RANKED


def build_widths(spec):
    """Segmentos exactos. Formatos admitidos por entrada:
       ["id",  ini, fin, lo, n_hi]    -> filas por indice de identificador
       ["frec", k0, k1,  lo, n_hi]    -> filas por rango de rango de frecuencia (calibracion)
       [ini, fin, media]              -> compatibilidad: media fraccionaria por Bresenham
    """
    w = np.zeros(VOCAB, dtype=np.int32)
    cov = np.zeros(VOCAB, dtype=bool)
    for e in spec:
        if isinstance(e, list) and len(e) == 5 and e[0] in ("id", "frec"):
            kind, k0, k1, lo, n_hi = e
            rows = np.arange(k0, k1) if kind == "id" else ranked_rows()[k0:k1]
            w[rows] = seg_widths(len(rows), lo, n_hi); cov[rows] = True
        else:
            ini, fin, mb = e
            lo = int(math.floor(float(mb) + 1e-9)); n = fin - ini
            n_hi = int(round(n * (float(mb) - lo)))
            w[ini:fin] = seg_widths(n, lo, n_hi); cov[ini:fin] = True
    assert cov.all(), "quedan filas sin anchura asignada"
    assert (w >= 2).all() and (w <= 6).all(), "anchura fuera de [2,6]"
    return w


def encode_table(orig_f32, widths, trellis):
    """Codifica la tabla por fila con las anchuras dadas. Devuelve (recon, bytes_reales)."""
    recon = np.empty_like(orig_f32)
    total = 0
    for b in sorted(set(int(x) for x in widths.tolist())):
        rows = np.nonzero(widths == b)[0]
        chunk = np.ascontiguousarray(orig_f32[rows])
        y, buf = encode(chunk.reshape(-1), b, trellis, 3)
        exp = len(rows) * (DIM // 128) * (16 * b + 2)
        assert buf.nbytes == exp, (buf.nbytes, exp)
        # verificacion de ida y vuelta en una muestra: el decodificador debe reproducir y
        ns = min(64, buf.shape[0])
        d = decode(buf[:ns], b, trellis).reshape(-1)
        assert np.abs(d - y[: ns * 128]).max() < 1e-4, "fallo de ida y vuelta del codec"
        recon[rows] = y.reshape(len(rows), DIM)
        total += buf.nbytes
    return recon, total


# ---------------------------------------------------------------- evaluacion
def load_windows(split, nwin, L=512):
    a = np.load(ROOT / "data" / f"{split}_full.npy")
    need = nwin * (L + 1)
    assert a.size >= need, (split, a.size, need)
    ids = a[:need].reshape(nwin, L + 1)
    return torch.tensor(ids), hashlib.sha256(ids.tobytes()).hexdigest()


@torch.no_grad()
def evaluate(m, windows, device="mps"):
    nll_sum = 0.0
    hit = 0
    ntok = 0
    band_nll = np.zeros(NBANDS)
    band_hit = np.zeros(NBANDS)
    band_n = np.zeros(NBANDS, dtype=np.int64)
    per_window = []           # [nll_media_global, nll_media_bajo, nll_media_alto, n_bajo, n_alto]
    t0 = time.monotonic()
    for ids in windows:
        ids = ids.to(device)
        lg = m(ids[None, :-1], use_cache=False).logits[0].float()
        lab = ids[1:]
        l = torch.nn.functional.cross_entropy(lg, lab, reduction="none")
        h = (lg.argmax(-1) == lab)
        l_c = l.cpu().numpy().astype(np.float64)
        h_c = h.cpu().numpy()
        lab_c = lab.cpu().numpy()
        nll_sum += l_c.sum(); hit += int(h_c.sum()); ntok += l_c.size
        bidx = np.searchsorted(BAND_EDGES, lab_c, side="right") - 1
        for k in range(NBANDS):
            msk = bidx == k
            if msk.any():
                band_nll[k] += l_c[msk].sum(); band_hit[k] += int(h_c[msk].sum()); band_n[k] += int(msk.sum())
        low = lab_c < THR
        per_window.append([
            float(l_c.mean()),
            float(l_c[low].mean()) if low.any() else float("nan"),
            float(l_c[~low].mean()) if (~low).any() else float("nan"),
            int(low.sum()), int((~low).sum()),
        ])
    nlow = int(band_n[0]); nhigh = int(band_n[1:].sum())
    out = {
        "ntok": ntok, "nll": nll_sum / ntok, "ppl": math.exp(nll_sum / ntok),
        "acc": hit / ntok,
        "nll_low": band_nll[0] / nlow, "acc_low": band_hit[0] / nlow, "n_low": nlow,
        "nll_high": band_nll[1:].sum() / nhigh, "acc_high": band_hit[1:].sum() / nhigh, "n_high": nhigh,
        "ppl_low": math.exp(band_nll[0] / nlow), "ppl_high": math.exp(band_nll[1:].sum() / nhigh),
        "band_nll": [band_nll[k] / band_n[k] if band_n[k] else None for k in range(NBANDS)],
        "band_acc": [band_hit[k] / band_n[k] if band_n[k] else None for k in range(NBANDS)],
        "band_n": band_n.tolist(),
        "per_window": per_window,
        "eval_seconds": time.monotonic() - t0,
    }
    return out


# ---------------------------------------------------------------- principal
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", choices=["dev", "test"], required=True)
    ap.add_argument("--nwin", type=int, required=True)
    ap.add_argument("--configs", required=True, help="fichero json con la lista de configuraciones")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    torch.set_grad_enabled(False)
    torch.manual_seed(22)
    cfgs = json.loads(Path(a.configs).read_text())
    outdir = ROOT / "out"; outdir.mkdir(exist_ok=True)
    outfile = outdir / a.out
    done = {}
    if outfile.is_file():
        done = {r["name"]: r for r in json.loads(outfile.read_text())["results"]}

    windows, sha = load_windows(a.stage, a.nwin)
    print(f"[{a.stage}] ventanas={a.nwin} tokens={a.nwin*512} sha256={sha}", flush=True)

    m = AutoModelForCausalLM.from_pretrained(MODEL, local_files_only=True,
                                             trust_remote_code=False, dtype=torch.bfloat16).eval()
    m.config.use_cache = False
    W = m.get_input_embeddings().weight
    assert tuple(W.shape) == (VOCAB, DIM) and m.lm_head.weight.data_ptr() == W.data_ptr()
    orig_bf16 = W.detach().clone()
    orig_f32 = np.ascontiguousarray(orig_bf16.float().cpu().numpy())
    m.to("mps")

    results = []
    for cfg in cfgs:
        name = cfg["name"]
        if name in done:
            results.append(done[name]); print(f"  (ya hecho) {name}", flush=True); continue
        t0 = time.monotonic()
        if cfg.get("reference"):
            W.data.copy_(orig_bf16.to(W.device))
            nbytes = NPARAM_TABLE * 2; bpw = 16.0; enc_s = 0.0
            widths_desc = "bf16 intacto"
        else:
            widths = build_widths(cfg["spec"])
            recon, nbytes = encode_table(orig_f32, widths, cfg["trellis"])
            enc_s = time.monotonic() - t0
            W.data.copy_(torch.from_numpy(recon).to(device=W.device, dtype=torch.bfloat16))
            bpw = nbytes * 8 / NPARAM_TABLE
            u, c = np.unique(widths, return_counts=True)
            widths_desc = {int(k): int(v) for k, v in zip(u, c)}
            # error de reconstruccion de la propia tabla
            err = recon - orig_f32
            cfg_err = {
                "nrmse_table": float(np.linalg.norm(err) / np.linalg.norm(orig_f32)),
                "nrmse_low": float(np.linalg.norm(err[:THR]) / np.linalg.norm(orig_f32[:THR])),
                "nrmse_high": float(np.linalg.norm(err[THR:]) / np.linalg.norm(orig_f32[THR:])),
            }
            del recon, err
        ev = evaluate(m, windows)
        body_bytes = (NPARAM_MODEL - NPARAM_TABLE) * 2
        r = {"name": name, "stage": a.stage, "nwin": a.nwin, "tokens_sha256": sha,
             "mode": "referencia" if cfg.get("reference") else ("trellis" if cfg["trellis"] else "escalar"),
             "target_bits": cfg.get("target_bits"), "spec": cfg.get("spec"),
             "widths_hist": widths_desc,
             "table_bytes": int(nbytes), "bits_per_weight": bpw,
             "checkpoint_bytes": int(body_bytes + nbytes),
             "checkpoint_vs_bf16": (body_bytes + nbytes) / (NPARAM_MODEL * 2),
             "encode_seconds": enc_s}
        if not cfg.get("reference"):
            r.update(cfg_err)
        r.update(ev)
        results.append(r)
        print(f"  {name:22s} bpw={bpw:6.3f} bytes={nbytes:>11,d} ppl={ev['ppl']:.5f} "
              f"acc={ev['acc']:.5f} nll_bajo={ev['nll_low']:.5f} nll_alto={ev['nll_high']:.5f} "
              f"({enc_s:.0f}s enc, {ev['eval_seconds']:.0f}s eval)", flush=True)
        outfile.write_text(json.dumps({"stage": a.stage, "nwin": a.nwin, "tokens_sha256": sha,
                                       "results": results}, indent=1))
    print("escrito", outfile, flush=True)


if __name__ == "__main__":
    main()
