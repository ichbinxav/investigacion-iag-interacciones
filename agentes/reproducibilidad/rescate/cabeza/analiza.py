"""Analisis: tabla de puntos, codo, desglose por banda, bootstrap pareado por ventanas."""
import json, math, sys
from pathlib import Path
import numpy as np

ROOT = Path("/private/tmp/claude-501/s/042050857586/scratchpad/cabeza")
REF = "ref_bf16"


def load(files):
    res = {}
    meta = {}
    for f in files:
        d = json.loads((ROOT / "out" / f).read_text())
        meta[d["stage"]] = {"nwin": d["nwin"], "sha": d["tokens_sha256"]}
        for r in d["results"]:
            res[(r["stage"], r["name"])] = r
    return res, meta


def wsums(r):
    """Devuelve (sum_nll, n, sum_low, n_low, sum_high, n_high) por ventana."""
    pw = np.array(r["per_window"], dtype=np.float64)
    nlow, nhigh = pw[:, 3], pw[:, 4]
    n = nlow + nhigh
    slow = np.nan_to_num(pw[:, 1]) * nlow
    shigh = np.nan_to_num(pw[:, 2]) * nhigh
    return pw[:, 0] * n, n, slow, nlow, shigh, nhigh


def paired_ci(r, ref, which, B=4000, seed=7):
    """IC 95% del incremento de NLL (nats) frente a la referencia, bootstrap de ventanas."""
    a = wsums(r); b = wsums(ref)
    k = {"all": (0, 1), "low": (2, 3), "high": (4, 5)}[which]
    sa, na = a[k[0]], a[k[1]]
    sb, nb = b[k[0]], b[k[1]]
    assert np.allclose(na, nb)
    rng = np.random.default_rng(seed)
    m = len(na)
    point = sa.sum() / na.sum() - sb.sum() / nb.sum()
    idx = rng.integers(0, m, size=(B, m))
    d = (sa[idx].sum(1) / na[idx].sum(1)) - (sb[idx].sum(1) / nb[idx].sum(1))
    return point, float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))


def diff_of_diff_ci(r, ref, B=4000, seed=11):
    """IC 95% de (dNLL_alto - dNLL_bajo): prueba de la hipotesis de la cola."""
    a = wsums(r); b = wsums(ref)
    rng = np.random.default_rng(seed)
    m = len(a[1])
    def stat(i):
        dh = a[4][i].sum() / a[5][i].sum() - b[4][i].sum() / b[5][i].sum()
        dl = a[2][i].sum() / a[3][i].sum() - b[2][i].sum() / b[3][i].sum()
        return dh - dl
    point = stat(np.arange(m))
    idx = rng.integers(0, m, size=(B, m))
    d = np.array([stat(idx[j]) for j in range(B)])
    return point, float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))


def main():
    files = sys.argv[1:] or ["grid_dev.json", "grid_test.json"]
    res, meta = load([f for f in files if (ROOT / "out" / f).is_file()])
    stages = sorted({k[0] for k in res})
    print("## Metadatos\n")
    for s, m in meta.items():
        print(f"- {s}: {m['nwin']} ventanas x 512 predicciones = {m['nwin']*512:,} tokens; "
              f"SHA-256 de los tokens = `{m['sha']}`")
    for s in stages:
        ref = res[(s, REF)]
        names = [k[1] for k in res if k[0] == s and k[1] != REF]
        rows = sorted((res[(s, n)] for n in names), key=lambda r: (r["bits_per_weight"], r["mode"]))
        print(f"\n\n## Particion {s.upper()}  (referencia bf16: PPL {ref['ppl']:.4f}, "
              f"acierto {ref['acc']*100:.3f} %, NLL bajo {ref['nll_low']:.4f}, "
              f"NLL alto {ref['nll_high']:.4f})\n")
        hdr = ("| configuracion | modo | bits/peso | bytes tabla | ckpt total | ahorro ckpt | "
               "PPL | dPPL % | acierto % | dacierto pp | dNLL bajo | dNLL alto | alto-bajo | NRMSE tabla |")
        print(hdr)
        print("|" + "---|" * 14)
        for r in rows:
            dp = (r["ppl"] / ref["ppl"] - 1) * 100
            da = (r["acc"] - ref["acc"]) * 100
            dl = r["nll_low"] - ref["nll_low"]
            dh = r["nll_high"] - ref["nll_high"]
            print(f"| {r['name']} | {r['mode']} | {r['bits_per_weight']:.3f} | {r['table_bytes']:,} | "
                  f"{r['checkpoint_bytes']:,} | {(1-r['checkpoint_vs_bf16'])*100:.2f} % | "
                  f"{r['ppl']:.4f} | {dp:+.2f} | {r['acc']*100:.3f} | {da:+.3f} | "
                  f"{dl:+.4f} | {dh:+.4f} | {dh-dl:+.4f} | {r.get('nrmse_table',float('nan')):.4f} |")

        # codo con la regla declarada: dPPL < 1,0 %
        print("\n**Codo (regla declarada: dPPL < 1,0 %):**")
        for mode in ("escalar", "trellis"):
            ok = [r for r in rows if r["mode"] == mode and (r["ppl"]/ref["ppl"]-1)*100 < 1.0]
            if ok:
                best = min(ok, key=lambda r: r["bits_per_weight"])
                print(f"- {mode}: {best['name']} con {best['bits_per_weight']:.3f} bits/peso "
                      f"(dPPL {(best['ppl']/ref['ppl']-1)*100:+.2f} %)")
            else:
                print(f"- {mode}: ningun punto de la rejilla baja del 1,0 %")

        print("\n**Intervalos del 95 % (bootstrap pareado sobre ventanas, nats):**\n")
        print("| configuracion | dNLL global | dNLL bajo | dNLL alto | (alto - bajo) |")
        print("|---|---|---|---|---|")
        for r in rows:
            pa = paired_ci(r, ref, "all"); pl = paired_ci(r, ref, "low"); ph = paired_ci(r, ref, "high")
            dd = diff_of_diff_ci(r, ref)
            print(f"| {r['name']} | {pa[0]:+.4f} [{pa[1]:+.4f}, {pa[2]:+.4f}] | "
                  f"{pl[0]:+.4f} [{pl[1]:+.4f}, {pl[2]:+.4f}] | "
                  f"{ph[0]:+.4f} [{ph[1]:+.4f}, {ph[2]:+.4f}] | "
                  f"{dd[0]:+.4f} [{dd[1]:+.4f}, {dd[2]:+.4f}] |")

        print("\n**Desglose fino por banda de identificador del objetivo (dNLL en nats):**\n")
        edges = [0, 24576, 49152, 73728, 98304, 122880, 151936]
        bn = ref["band_n"]
        print("| configuracion | " + " | ".join(
            f"{edges[k]//1024}k-{edges[k+1]//1024}k (n={bn[k]:,})" for k in range(6)) + " |")
        print("|" + "---|" * 7)
        for r in rows:
            cells = []
            for k in range(6):
                if r["band_nll"][k] is None or ref["band_nll"][k] is None:
                    cells.append("-")
                else:
                    cells.append(f"{r['band_nll'][k]-ref['band_nll'][k]:+.4f}")
            print(f"| {r['name']} | " + " | ".join(cells) + " |")


if __name__ == "__main__":
    main()
