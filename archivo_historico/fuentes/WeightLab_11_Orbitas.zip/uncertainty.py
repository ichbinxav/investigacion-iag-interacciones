"""Mínimos sobre una rejilla finita de 16 modelos. Véase Estadistica.md."""
import json
import math
import numpy as np


TOLERANCES = (0, 0.5, 1, 2, 5)


def _pct(x):
    try:
        ans = 100.0 * math.expm1(float(x))
    except OverflowError:
        return None
    return ans if math.isfinite(ans) else None


def _ppl(x):
    try:
        return math.exp(float(x))
    except OverflowError:
        return None


def _names(values, n, prefix):
    result = ([f"{prefix}{i}" for i in range(n)] if values is None
              else [str(t) for t in values])
    if len(result) != n or len(set(result)) != n:
        raise ValueError(f"{prefix} requiere {n} nombres distintos")
    return result


def _ok(gaps, tol):
    return gaps <= 0 if tol == 0 else gaps < math.log1p(tol / 100)


def _dominates(cost, lower, upper):
    """La fila i domina la columna j con estos extremos de pérdida."""
    cheaper = cost[:, None] < cost[None, :]
    tied = cost[:, None] == cost[None, :]
    ans = (cheaper & (upper[:, None] <= lower[None, :])) | (
        tied & (upper[:, None] < lower[None, :]))
    np.fill_diagonal(ans, False)
    return ans


def analyze(nll, controls, budgets=None, *, model_names=None, control_names=None,
            groups=None, weights=None, reps=20000, seed=20261220, alpha=0.05, bound=None):
    """Devuelve un diccionario JSON sin NaN. NLL medias por ventana alineada.

    nll tiene forma (m,n), controls (k,n), budgets (m,) en bytes o bpw.
    groups etiqueta grupos completos. weights pondera ventanas (p. ej., por
    tokens). bound opcional acota a priori |NLL candidato - NLL control|.
    Se requieren al menos dos unidades de remuestreo.
    """
    x = np.asarray(nll, dtype=np.float64)
    y = np.asarray(controls, dtype=np.float64)
    if x.ndim != 2 or x.shape[0] < 1 or y.ndim != 2 or not len(y) or y.shape[1] != x.shape[1]:
        raise ValueError("Se requieren arreglos [m,n] y [k,n] con k>=1")
    if not np.isfinite(x).all() or not np.isfinite(y).all():
        raise ValueError("Las pérdidas deben ser finitas")
    m, n = x.shape
    k = len(y)
    names = _names(model_names, m, "modelo")
    refs = _names(control_names, k, "control")
    cost = np.asarray(np.arange(1, m+1) if budgets is None else budgets, dtype=np.float64)
    if cost.shape != (m,) or not np.isfinite(cost).all() or (cost < 0).any():
        raise ValueError("Presupuestos no negativos y finitos de longitud m")
    if not 0 < alpha < 0.5 or not isinstance(reps, (int, np.integer)) or reps < 2:
        raise ValueError("Se requiere 0<alpha<0.5 y reps entero >=2")
    if bound is not None and (not math.isfinite(bound) or bound < 0):
        raise ValueError("bound debe ser un límite previo no negativo")
    w = np.ones(n) if weights is None else np.asarray(weights, dtype=float)
    if w.shape != (n,) or not np.isfinite(w).all() or (w <= 0).any():
        raise ValueError("Indique un peso positivo finito para cada ventana")
    if groups is None:
        group_ids = np.arange(n)
    else:
        labels = list(groups)
        if len(labels) != n:
            raise ValueError("Se necesita una etiqueta por ventana")
        lookup = {}
        group_ids = np.array([lookup.setdefault(label, len(lookup)) for label in labels])
    G = len(np.unique(group_ids))
    if G < 2:
        raise ValueError("Se requieren al menos dos grupos, sin dividir textos para inflar n")
    w = w / w.sum()
    mass = np.bincount(group_ids, weights=w, minlength=G)
    if not np.isfinite(mass).all() or (mass <= 0).any():
        raise ValueError("Pesos fuera de rango")
    # Primero restar por ventana para conservar las diferencias emparejadas.
    raw = x[:, None, :] - y[None, :, :]
    if bound is not None and np.max(np.abs(raw)) > bound:
        raise ValueError("El límite previo no cubre las diferencias observadas")
    per_group = np.zeros((G, m, k))
    np.add.at(per_group, group_ids, np.moveaxis(raw, -1, 0) * w[:, None, None])
    per_group /= mass[:, None, None]
    gap = np.einsum("g,gij->ij", mass, per_group)
    constant = np.ptp(per_group, axis=0) == 0
    gap[constant] = per_group[0, constant]
    score = x @ w
    ref_score = y @ w
    best = int(np.argmin(ref_score))
    worst = gap.max(axis=1)
    # Contrastes relativos al mismo control con menos NLL media, nunca por token.
    order = np.lexsort((np.arange(m), score, cost))
    def info(i):
        return dict(index=int(i), name=names[i], budget=float(cost[i]))
    def winner(diffs, tol):
        ok = _ok(np.asarray(diffs), tol)
        return next((info(i) for i in order if ok[i]), None)
    def frontier(dom):
        return [info(i) for i in order if not dom[:, i].any()]
    # El compromiso conserva las escalas de la rejilla completa al filtrar.
    def normalized(vec):
        extent = np.ptp(vec)
        return (vec-vec.min())/extent if extent > 0 else np.zeros_like(vec)
    cn, ln = normalized(cost), normalized(score)
    def compromise(mask=None, beta=.5):
        eligible = order if mask is None else order[mask[order]]
        if not len(eligible):
            return None
        square = 2*beta*cn**2 + 2*(1-beta)*ln**2
        i = eligible[np.argmin(square[eligible])]
        return dict(**info(i), distance=math.sqrt(square[i]),
                    nll=float(score[i]), ppl=_ppl(score[i]))
    def weight_ranges():
        # Intervalos cerrados de optimalidad débil antes de desempatar.
        intercept, slope = ln**2, cn**2-ln**2
        ranges = []
        for i in order:
            low, high = 0., 1.
            for j in range(m):
                lhs, rhs = slope[i]-slope[j], intercept[j]-intercept[i]
                if lhs > 0:
                    high = min(high, rhs/lhs)
                elif lhs < 0:
                    low = max(low, rhs/lhs)
                elif rhs < 0:
                    high = -1.
            if low <= high:
                ranges.append(dict(**info(i), beta=[float(low),float(high)]))
        return ranges

    centered = (per_group - gap) * mass[:, None, None]
    se = np.sqrt(G / (G-1) * np.sum(centered**2, axis=0))
    scale = np.where(se > 0, se, 1.0)
    # Cada réplica usa los mismos grupos para todos los modelos y controles.
    rng = np.random.default_rng(seed)
    err = np.empty((reps, m, k))
    boot_best = np.zeros(k, dtype=np.int64)
    group_ref = np.zeros((G, k))
    np.add.at(group_ref, group_ids, y.T * w[:, None])
    block = min(512, max(1, 2_000_000 // G))
    for j in range(0, reps, block):
        count = rng.multinomial(G, np.full(G, 1/G), size=min(block, reps-j))
        scaled = count / (count @ mass)[:, None]
        err[j:j+len(count)] = (scaled @ centered.reshape(G, -1)).reshape(-1, m, k)
        boot_best += np.bincount(np.argmin(scaled @ group_ref, axis=1), minlength=k)
    def q(v, p):
        return np.quantile(v, p, axis=0, method="higher")
    # El signo es importante. Para una cota superior se remuestrea estimado - réplica.
    stat = err/scale
    crit = max(0., float(q((-stat).max(axis=(1, 2)), 1-alpha)))
    crit2 = float(q(np.abs(stat).max(axis=(1, 2)), 1-alpha))
    additive = max(0., float(q((-err).max(axis=(1, 2)), 1-alpha)))
    del stat
    upper = gap + crit*se
    lo, hi = gap - crit2*se, gap + crit2*se
    single_upper = gap + q(-err, 1-alpha)
    single_lo = gap - q(err, 1-alpha/2)
    single_hi = gap + q(-err, 1-alpha/2)
    lo_all, hi_all = lo.max(1), hi.max(1)
    up_all = upper.max(1)
    # Condicionado a que las masas sean fijas y los grupos independientes.
    radius = None if bound is None else float(bound * math.sqrt(
        2*float(mass @ mass)*math.log(m*k/alpha)))
    # Retirar un grupo completo. Se vuelve a seleccionar la referencia global.
    loo = (gap - centered/(1-mass)[:, None, None]).max(2)
    boot_all = (gap + err).max(2)
    # Regla artificial que elige el mejor control de cada ventana por separado.
    oracle = (x - y.min(axis=0)) @ w

    def summary(d, u, l, h):
        return dict(gap_nats=float(d), pct=_pct(d),
                    upper_nats=float(u), upper_pct=_pct(u),
                    simultaneous_ci_nats=[float(l), float(h)],
                    simultaneous_ci_pct=[_pct(l), _pct(h)])
    candidates = []
    for i in range(m):
        contrasts = {}
        for j, ref in enumerate(refs):
            pair = summary(gap[i,j], upper[i,j], lo[i,j], hi[i,j])
            pair.update(se_nats=float(se[i,j]), degenerate=bool(se[i,j] == 0),
                        pointwise_ci_pct=[_pct(single_lo[i,j]), _pct(single_hi[i,j])],
                        pointwise_upper_pct=_pct(single_upper[i,j]),
                        group_wins=int((per_group[:,i,j] < 0).sum()))
            contrasts[ref] = pair
        cmp = summary(worst[i], up_all[i], lo_all[i], hi_all[i])
        cmp.update(max_upper_control=refs[int(np.argmax(upper[i]))],
                   leave_one_out_pct=[_pct(loo[:,i].min()), _pct(loo[:,i].max())],
                   additive_upper_pct=_pct(worst[i]+additive),
                   per_window_oracle_pct=_pct(oracle[i]))
        if radius is not None:
            cmp.update(finite_upper_nats=float(worst[i]+radius),
                       finite_upper_pct=_pct(worst[i]+radius))
        candidates.append(dict(**info(i), nll=float(score[i]), ppl=_ppl(score[i]),
                               vs_best=contrasts[refs[best]], vs_all=cmp,
                               vs_controls=contrasts))
    minima = {}
    for tol in TOLERANCES:
        lower_choice = winner(lo_all, tol)
        upper_choice = winner(hi_all, tol)
        identified = upper_choice is not None and (
            lower_choice is not None and lower_choice["budget"] == upper_choice["budget"])
        possible = _ok(boot_all[:, order], tol)
        idx = np.where(possible.any(1), order[possible.argmax(1)], m)
        freq = np.bincount(idx, minlength=m+1)
        result = dict(point=winner(worst, tol), simultaneous=winner(up_all, tol),
                      compromise_point=compromise(_ok(worst, tol)),
                      compromise_simultaneous=compromise(_ok(up_all, tol)),
                      vs_best_simultaneous=winner(upper[:, best], tol),
                      by_control={r:dict(point=winner(gap[:,j], tol),
                                         simultaneous=winner(upper[:,j], tol))
                                  for j,r in enumerate(refs)},
                      interval=dict(possible=lower_choice, sufficient=upper_choice,
                                    identified=identified, all_excluded=lower_choice is None),
                      sensitivity=dict(additive=winner(worst+additive, tol),
                                       per_window_oracle=winner(oracle, tol),
                                       worst_leave_one_out=winner(loo.max(0), tol),
                                       leave_one_out=[winner(row, tol) for row in loo],
                                       bootstrap_winner_counts=[int(v) for v in freq[:m]],
                                       bootstrap_no_winner=int(freq[m])))
        if radius is not None:
            result["finite"] = winner(worst+radius, tol)
        minima[str(tol)] = result
    pareto = dict(point=frontier(_dominates(cost, score, score)),
                  lowest_nll=compromise(beta=0.),
                  compromise=compromise(), weight_ranges=weight_ranges(),
                  sensitivity={str(beta):compromise(beta=beta)
                               for beta in (.25, .5, .75)},
                  possible=frontier(_dominates(cost, lo_all, hi_all)),
                  certain=frontier(_dominates(cost, hi_all, lo_all)))
    control_rows = [dict(index=j, name=ref, nll=float(ref_score[j]), ppl=_ppl(ref_score[j]),
                         bootstrap_best_count=int(boot_best[j])) for j,ref in enumerate(refs)]
    warnings = ["El bootstrap es aproximado y depende de la unidad de remuestreo."]
    if G < 20:
        warnings.append("Pocos grupos para inferir sobre otras muestras.")
    if constant.any():
        warnings.append("Hay contrastes sin variación observada. El bootstrap no estima sus colas.")
    if budgets is None:
        warnings.append("Sin costes físicos, budget indica la fila desde 1.")
    result = dict(settings=dict(windows=n, groups=G, group_index=group_ids.tolist(),
                               mass=mass.tolist(), effective_groups=float(1/(mass@mass)),
                               reps=int(reps), seed=int(seed), alpha=float(alpha),
                               tolerance_pct=list(TOLERANCES), contrasts=m*k,
                               critical_one_sided=crit, critical_two_sided=crit2,
                               additive_radius_nats=additive,
                               bound=None if bound is None else float(bound),
                               finite_radius_nats=radius), warnings=warnings,
                  best_global=control_rows[best], controls=control_rows,
                  candidates=candidates, minima=minima, pareto=pareto)
    json.dumps(result, allow_nan=False)
    return result


def _test():
    # Conjunto no monótono y presupuestos desordenados.
    rng = np.random.default_rng(20261220)
    n = 12
    b = np.array([4, 1, 3, 2] + list(range(5, 17)))
    y = np.vstack([np.full(n, 3.), 3.04 + .15*(-1.)**np.arange(n)])
    x = 3 + np.array([-.05, .09, .04, .015]+[.20]*12)[:, None] + rng.normal(0, .002, (16, n))
    r = analyze(x, y, b, control_names=["a", "b"], reps=1000, bound=.5)
    assert r["best_global"]["name"] == "a"
    assert r["minima"]["2"]["point"]["budget"] == 2
    assert r["minima"]["0"]["point"]["budget"] == 4
    assert [v["budget"] for v in r["pareto"]["point"]] == [1, 2, 4]
    assert r["pareto"]["lowest_nll"]["budget"] == 4
    assert r["minima"]["2"]["compromise_point"]["budget"] in [2, 4]
    assert r["pareto"]["compromise"] == r["pareto"]["sensitivity"]["0.5"]
    assert any(v["index"] == r["pareto"]["compromise"]["index"]
               and v["beta"][0] <= .5 <= v["beta"][1]
               for v in r["pareto"]["weight_ranges"])
    # El máximo sobre controles se toma después del promedio.
    assert r["candidates"][3]["vs_all"]["pct"] < 2
    assert r["candidates"][3]["vs_all"]["per_window_oracle_pct"] > 2
    assert r["minima"]["2"]["finite"] is None
    assert r["minima"]["2"]["simultaneous"] is None or (
        r["minima"]["2"]["simultaneous"]["budget"] >= 2)
    for i, row in enumerate(r["candidates"]):
        np.testing.assert_allclose(row["vs_all"]["gap_nats"], x[i].mean()-y.mean(1).min())
        np.testing.assert_allclose(row["vs_all"]["pct"], row["vs_best"]["pct"])
        for j, ref in enumerate(("a", "b")):
            np.testing.assert_allclose(row["vs_controls"][ref]["se_nats"],
                                       (x[i]-y[j]).std(ddof=1)/math.sqrt(n))
    # Agregar de antemano pares contiguos equivale a remuestrear esos grupos.
    wt = np.arange(1, n+1)
    means = lambda a: (a*wt).reshape(len(a), -1, 2).sum(2)/wt.reshape(-1, 2).sum(1)
    s = analyze(x, y, b, weights=wt, groups=np.arange(n)//2, reps=500)
    t = analyze(means(x), means(y), b, weights=wt.reshape(-1, 2).sum(1), reps=500)
    for a, c in zip(s["candidates"], t["candidates"]):
        np.testing.assert_allclose(a["vs_all"]["upper_nats"], c["vs_all"]["upper_nats"])
    # Los márgenes positivos son estrictos, cero admite igualdad. Misma tarifa duplicada.
    z = np.full((16,4), 1.)
    z[0] = math.log1p(.02)
    z[1:3] = 0
    u = analyze(z, np.zeros((1,4)), [1,2,2]+list(range(3,16)), reps=100)
    assert u["minima"]["2"]["point"]["index"] == 1
    assert u["minima"]["0"]["simultaneous"]["budget"] == 2
    assert len(u["pareto"]["point"]) == 3
    assert not _ok(math.log1p(.005), .5) and _ok(0., 0)
    assert u["minima"]["0"]["interval"]["identified"]
    assert u["minima"]["0"]["sensitivity"]["bootstrap_no_winner"] == 0
    v = analyze(np.ones((16, 3)), np.zeros((2, 3)), b, reps=100)
    assert v["pareto"]["compromise"]["budget"] == 1
    assert v["minima"]["5"]["point"] is None
    assert v["minima"]["5"]["interval"]["all_excluded"]
    assert v["minima"]["5"]["compromise_point"] is None
    print("OK. Comparaciones emparejadas, intervalos simultáneos, agrupación, mínimos y Pareto.")


if __name__ == "__main__":
    _test()
