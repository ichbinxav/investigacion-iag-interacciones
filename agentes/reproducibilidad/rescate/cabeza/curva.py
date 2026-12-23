"""Traza la curva tamano/calidad y el desglose por banda de identificador."""
import json, math
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path("/private/tmp/claude-501/s/042050857586/scratchpad/cabeza")
NT = 151936 * 896


def get(stage, fn):
    d = json.loads((ROOT / "out" / fn).read_text())
    return {r["name"]: r for r in d["results"]}


gd = get("dev", "grid_dev.json")
gt = get("test", "grid_test.json")
pd_ = get("dev", "prot_dev.json") if (ROOT / "out" / "prot_dev.json").is_file() else {}
pt = get("test", "prot_test.json") if (ROOT / "out" / "prot_test.json").is_file() else {}

fig, axes = plt.subplots(2, 2, figsize=(13.5, 9.5))
COL = {"escalar": "#C8553D", "trellis": "#1D3557"}

# ---- (a) curva PPL vs bits, dev y test
for ax, grid, lab in ((axes[0, 0], gt, "prueba (test)"), (axes[0, 1], gd, "desarrollo (dev)")):
    ref = grid["ref_bf16"]
    for mode in ("escalar", "trellis"):
        pts = sorted([r for r in grid.values() if r["mode"] == mode], key=lambda r: r["bits_per_weight"])
        x = [r["bits_per_weight"] for r in pts]
        y = [(r["ppl"] / ref["ppl"] - 1) * 100 for r in pts]
        ax.plot(x, y, "o-", color=COL[mode], label=mode, lw=2, ms=6)
        for r, xi, yi in zip(pts, x, y):
            if yi > 1.0 or r["bits_per_weight"] < 3.5:
                ax.annotate(f"{yi:+.1f}%", (xi, yi), textcoords="offset points",
                            xytext=(6, 4), fontsize=7, color=COL[mode])
    ax.axhline(1.0, color="grey", ls="--", lw=1)
    ax.axhline(0.0, color="black", lw=.8)
    ax.text(5.6, 1.15, "umbral declarado +1,0 %", fontsize=7, color="grey", ha="right")
    ax.set_yscale("symlog", linthresh=1)
    ax.set_xlabel("bits por peso de la tabla (incluye escala FP16 por grupo de 128)")
    ax.set_ylabel("incremento de perplejidad frente a bf16 (%)")
    ax.set_title(f"(a) Curva tamano/calidad — particion de {lab}\nsolo embed_tokens comprimido, cuerpo intacto en bf16")
    ax.legend(title="modo del codec"); ax.grid(alpha=.25)

# ---- (b) dano por banda: dNLL bajo vs alto (test, trellis)
ax = axes[1, 0]
ref = gt["ref_bf16"]
for mode in ("escalar", "trellis"):
    pts = sorted([r for r in gt.values() if r["mode"] == mode], key=lambda r: r["bits_per_weight"])
    x = [r["bits_per_weight"] for r in pts]
    ax.plot(x, [r["nll_low"] - ref["nll_low"] for r in pts], "o-", color=COL[mode],
            label=f"{mode} — id bajo (<24576)", lw=2, ms=5)
    ax.plot(x, [r["nll_high"] - ref["nll_high"] for r in pts], "s--", color=COL[mode],
            label=f"{mode} — id alto (>=24576)", lw=2, ms=5, alpha=.65)
ax.set_yscale("symlog", linthresh=.01)
ax.axhline(0, color="black", lw=.8)
ax.set_xlabel("bits por peso de la tabla")
ax.set_ylabel("incremento de NLL (nats)")
ax.set_title("(b) Dano por tipo de token objetivo — particion de prueba")
ax.legend(fontsize=8); ax.grid(alpha=.25)

# ---- (c) variantes de proteccion a bytes identicos
ax = axes[1, 1]
if pt:
    ref2 = pt["ref_bf16"]
    order = ["prot_cola_frec", "prot_cola_id", "uniforme_3", "prot_cabeza_id",
             "prot_cabeza_id_fuerte", "prot_cabeza_frec"]
    order = [o for o in order if o in pt]
    v = [(pt[o]["ppl"] / ref2["ppl"] - 1) * 100 for o in order]
    cols = ["#C8553D" if "cola" in o else ("#588157" if "cabeza" in o else "#555") for o in order]
    ax.barh(range(len(order)), v, color=cols)
    ax.set_yticks(range(len(order)))
    ax.set_yticklabels([o.replace("prot_", "").replace("_", " ") for o in order], fontsize=9)
    for i, (o, val) in enumerate(zip(order, v)):
        ax.text(val, i, f" {val:+.2f} %", va="center", fontsize=8)
    ax.axvline(0, color="black", lw=.8)
    ax.set_xlabel("incremento de perplejidad frente a bf16 (%)")
    ax.set_title("(c) Mismo presupuesto exacto (53.177.600 bytes, 3,125 bits/peso)\n"
                 "rojo = mas bits a la cola rara; verde = mas bits a la cabeza frecuente")
    ax.grid(alpha=.25, axis="x")
else:
    ax.text(.5, .5, "variantes de proteccion pendientes", ha="center")
    ax.axis("off")

fig.suptitle("Banco de pruebas: comprimir SOLO la tabla de vocabulario de Qwen2.5-0.5B-Instruct (atada, 27,56 % del modelo)",
             fontsize=12)
fig.tight_layout(rect=(0, 0, 1, .97))
fig.savefig(ROOT / "out" / "curva.png", dpi=150)
print("escrito", ROOT / "out" / "curva.png")
