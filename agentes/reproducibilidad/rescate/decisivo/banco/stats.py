"""Comparacion emparejada por ventana y calculo de potencia.

El estadistico es la diferencia emparejada de log-perplejidad:

    d_i = NLL_candidato(ventana i) - NLL_control(ventana i)

La degradacion relativa de perplejidad es exp(media(d)) - 1, porque
PPL = exp(media de NLL) y la media de NLL es lineal en d. Emparejar por ventana
elimina la varianza entre ventanas, que es la que domina: dos modelos parecidos
tienen un sigma_d uno o dos ordenes de magnitud menor que el sigma del NLL por
ventana. Comparar dos medias sin emparejar es el error que hace imposible
resolver un 2 %.

Criterio de exito declarado: se exige que la **cota superior** del intervalo,
con correccion de Bonferroni por el numero de contrastes de la campana, quede
por debajo del umbral. No basta con que el punto estimado este por debajo.
"""
from __future__ import annotations

import math
from typing import Any, Dict, Sequence

import numpy as np

try:
    from scipy import stats as _ss
except Exception:                                 # pragma: no cover
    _ss = None


def _z(p: float) -> float:
    if _ss is not None:
        return float(_ss.norm.ppf(p))
    # Acklam, suficiente para 1e-9 de precision relativa
    return float(math.sqrt(2) * _erfinv(2 * p - 1))


def _erfinv(x: float) -> float:                   # pragma: no cover
    a = 0.147
    ln = math.log(1 - x * x)
    t = 2 / (math.pi * a) + ln / 2
    return math.copysign(math.sqrt(math.sqrt(t * t - ln / a) - t), x)


def _t(p: float, df: int) -> float:
    if _ss is not None:
        return float(_ss.t.ppf(p, df))
    return _z(p)


def _pct(logratio) -> float:
    return float((math.exp(logratio) - 1.0) * 100.0)


def _ess(d: np.ndarray) -> Dict[str, Any]:
    """Tamano muestral efectivo a partir de la autocorrelacion de las ventanas.

    Las ventanas se cortan de texto contiguo, asi que estan correlacionadas en
    serie. Se usa la suma de autocorrelaciones hasta el primer rezago no
    significativo (criterio de Geyer truncado), como en MCMC.
    """
    n = len(d)
    x = d - d.mean()
    var = float((x * x).sum())
    if var <= 0 or n < 8:
        return {"n": int(n), "n_efectivo": float(n), "rho1": 0.0, "rezagos_usados": 0}
    rhos = []
    for k in range(1, min(n // 4, 50) + 1):
        r = float((x[:-k] * x[k:]).sum() / var)
        if r <= 0:
            break
        rhos.append(r)
    suma = 2.0 * sum(rhos)
    n_ef = n / max(1.0 + suma, 1e-9)
    return {
        "n": int(n),
        "n_efectivo": float(min(max(n_ef, 1.0), n)),
        "rho1": float((x[:-1] * x[1:]).sum() / var),
        "rezagos_usados": len(rhos),
    }


def bootstrap_emparejado(
    d: np.ndarray, alfa: float, n_rep: int = 20000, semilla: int = 22, bloque: int = 1
) -> Dict[str, Any]:
    """Bootstrap de la media de d. `bloque` > 1 usa bloques moviles."""
    rng = np.random.default_rng(semilla)
    n = len(d)
    if bloque <= 1:
        idx = rng.integers(0, n, size=(n_rep, n))
        medias = d[idx].mean(axis=1)
    else:
        n_bloques = int(math.ceil(n / bloque))
        inicios = rng.integers(0, n - bloque + 1, size=(n_rep, n_bloques))
        offs = np.arange(bloque)
        idx = (inicios[:, :, None] + offs[None, None, :]).reshape(n_rep, -1)[:, :n]
        medias = d[idx].mean(axis=1)
    lo, hi = np.quantile(medias, [alfa / 2, 1 - alfa / 2])
    return {
        "metodo": "bootstrap emparejado por bloques moviles" if bloque > 1 else "bootstrap emparejado iid",
        "bloque": int(bloque),
        "replicas": int(n_rep),
        "semilla": int(semilla),
        "log_ratio_ic": [float(lo), float(hi)],
        "degradacion_pct_ic": [_pct(lo), _pct(hi)],
        "desviacion_tipica_bootstrap": float(medias.std(ddof=1)),
    }


def potencia(
    sigma_d: float,
    umbral_rel: float,
    alfa: float,
    potencia_objetivo: float,
    degradacion_real_rel: float = 0.0,
) -> Dict[str, Any]:
    """Ventanas necesarias para resolver `umbral_rel` con dispersion `sigma_d`.

    Formula de no-inferioridad de una media emparejada:

        n >= ( (z_{1-alfa/2} + z_{potencia}) * sigma_d / margen )^2
        margen = log(1 + umbral) - log(1 + degradacion_real)

    `alfa` entra ya corregida por Bonferroni. El mismo n sirve, por simetria de
    la formula, para **detectar** un efecto de tamano `umbral_rel` como
    distinto de cero cuando la degradacion real es nula.
    """
    margen = math.log1p(umbral_rel) - math.log1p(degradacion_real_rel)
    if margen <= 0:
        return {
            "margen_log": margen,
            "n_necesario": None,
            "nota": "la degradacion real supuesta ya alcanza o rebasa el umbral: "
                    "ninguna cantidad de ventanas hace que la cota caiga por debajo",
        }
    z = _z(1 - alfa / 2) + _z(potencia_objetivo)
    n = (z * sigma_d / margen) ** 2
    return {
        "sigma_d": float(sigma_d),
        "umbral_relativo": float(umbral_rel),
        "degradacion_real_supuesta": float(degradacion_real_rel),
        "margen_log": float(margen),
        "alfa_bilateral_corregida": float(alfa),
        "potencia_objetivo": float(potencia_objetivo),
        "z_total": float(z),
        "n_necesario": int(math.ceil(n)),
        "n_necesario_exacto": float(n),
    }


def comparar(
    nll_control: Sequence[float],
    nll_candidato: Sequence[float],
    umbral_rel: float = 0.02,
    n_contrastes: int = 1,
    alfa_familia: float = 0.05,
    potencia_objetivo: float = 0.80,
    bloque: int = None,
    n_rep: int = 20000,
    semilla: int = 22,
    tokens_por_ventana: int = None,
) -> Dict[str, Any]:
    a = np.asarray(nll_control, dtype=np.float64)
    b = np.asarray(nll_candidato, dtype=np.float64)
    if a.shape != b.shape:
        raise ValueError(
            "las dos ejecuciones no tienen el mismo numero de ventanas (%r vs %r): "
            "no se pueden emparejar" % (a.shape, b.shape)
        )
    n = len(a)
    if n < 3:
        raise ValueError("hacen falta al menos 3 ventanas")
    d = b - a

    alfa = alfa_familia / max(1, n_contrastes)
    media = float(d.mean())
    sd = float(d.std(ddof=1))
    se = sd / math.sqrt(n)
    tcrit = _t(1 - alfa / 2, n - 1)
    lo_t, hi_t = media - tcrit * se, media + tcrit * se

    ess = _ess(d)
    se_ef = sd / math.sqrt(ess["n_efectivo"])
    lo_e, hi_e = media - _z(1 - alfa / 2) * se_ef, media + _z(1 - alfa / 2) * se_ef

    if bloque is None:
        bloque = max(1, int(round(n ** (1.0 / 3.0))))
    boot_iid = bootstrap_emparejado(d, alfa, n_rep, semilla, 1)
    boot_blq = bootstrap_emparejado(d, alfa, n_rep, semilla + 1, bloque)

    cotas = {
        "t_emparejada": hi_t,
        "normal_con_n_efectivo": hi_e,
        "bootstrap_iid": boot_iid["log_ratio_ic"][1],
        "bootstrap_bloques": boot_blq["log_ratio_ic"][1],
    }
    cota_conservadora = max(cotas.values())

    sd_no_emparejado = float(math.sqrt(a.var(ddof=1) + b.var(ddof=1)))

    pot = {
        "emparejado_candidato_identico_al_control": potencia(sd, umbral_rel, alfa, potencia_objetivo, 0.0),
        "emparejado_degradacion_real_1_pct": potencia(sd, umbral_rel, alfa, potencia_objetivo, 0.01),
        "emparejado_degradacion_real_1_5_pct": potencia(sd, umbral_rel, alfa, potencia_objetivo, 0.015),
        "sin_emparejar_dos_medias": potencia(sd_no_emparejado, umbral_rel, alfa, potencia_objetivo, 0.0),
        "emparejado_corregido_por_autocorrelacion": potencia(
            sd * math.sqrt(n / ess["n_efectivo"]), umbral_rel, alfa, potencia_objetivo, 0.0
        ),
    }

    mde_log = tcrit * se
    out = {
        "n_ventanas": int(n),
        "tokens_por_ventana": tokens_por_ventana,
        "predicciones_emparejadas": None if tokens_por_ventana is None else int(n * tokens_por_ventana),
        "control": {
            "nll_medio": float(a.mean()), "ppl": float(math.exp(a.mean())),
            "sd_ventana": float(a.std(ddof=1)),
        },
        "candidato": {
            "nll_medio": float(b.mean()), "ppl": float(math.exp(b.mean())),
            "sd_ventana": float(b.std(ddof=1)),
        },
        "diferencia_emparejada": {
            "media_log_ratio": media,
            "sd": sd,
            "error_tipico": se,
            "sd_si_no_se_emparejara": sd_no_emparejado,
            "factor_de_reduccion_por_emparejar": float(sd_no_emparejado / sd) if sd > 0 else None,
            "correlacion_entre_modelos": float(np.corrcoef(a, b)[0, 1]),
        },
        "degradacion_ppl_pct": _pct(media),
        "intervalos": {
            "alfa_familia": alfa_familia,
            "n_contrastes_bonferroni": int(n_contrastes),
            "alfa_por_contraste": alfa,
            "t_emparejada": {
                "log_ratio_ic": [lo_t, hi_t], "degradacion_pct_ic": [_pct(lo_t), _pct(hi_t)],
                "gl": int(n - 1), "t_critico": float(tcrit),
            },
            "normal_con_n_efectivo": {
                "log_ratio_ic": [lo_e, hi_e], "degradacion_pct_ic": [_pct(lo_e), _pct(hi_e)],
                **ess,
            },
            "bootstrap_iid": boot_iid,
            "bootstrap_bloques": boot_blq,
        },
        "cota_superior_pct_por_metodo": {k: _pct(v) for k, v in cotas.items()},
        "veredicto": {
            "umbral_pct": umbral_rel * 100.0,
            "cota_superior_mas_conservadora_pct": _pct(cota_conservadora),
            "cumple_umbral": bool(_pct(cota_conservadora) < umbral_rel * 100.0),
            "criterio": (
                "la cota superior del intervalo corregido por Bonferroni debe quedar "
                "por debajo del umbral; el punto estimado no basta"
            ),
        },
        "resolucion_alcanzada": {
            "semianchura_ic_pct": _pct(mde_log),
            "efecto_minimo_resoluble_pct": _pct(mde_log),
            "comentario": (
                "con estas n ventanas y esta dispersion, el intervalo no distingue "
                "efectos menores que esta semianchura"
            ),
        },
        "potencia": pot,
        "advertencias": [
            "sigma_d depende del par concreto de modelos: un candidato mas agresivo "
            "produce mayor dispersion y necesita mas ventanas",
            "las ventanas de texto contiguo estan autocorrelacionadas; el bootstrap "
            "iid es optimista y el de bloques es la referencia defendible",
            "este intervalo cubre solo el error de muestreo de las ventanas; no cubre "
            "la seleccion de variantes, para la que esta la correccion de Bonferroni "
            "ni la dependencia entre documentos de una misma particion",
        ],
    }
    return out
