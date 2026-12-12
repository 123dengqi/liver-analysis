"""Counterfactual (g-formula) mediation analysis with patient-level cluster bootstrap.

Effects follow VanderWeele / Imai et al. (the R ``mediation`` package ACME/ADE):
  TE  = E[Y(1, M(1))] - E[Y(0, M(0))]
  NDE = E[Y(1, M(0))] - E[Y(0, M(0))]   (natural direct effect, ADE)
  NIE = E[Y(1, M(1))] - E[Y(1, M(0))]   (natural indirect effect, ACME)
  PM  = NIE / TE
Effects are reported on the risk-difference scale (percentage points) and as marginal odds ratios.
"""
from __future__ import annotations

import warnings
from dataclasses import dataclass

import numpy as np
import pandas as pd
import statsmodels.api as sm

from src.analysis.statistics import _design, _prepare


@dataclass(frozen=True)
class MediationSpec:
    key: str
    label: str
    exposure: str
    mediator: str
    outcome: str
    covariates: tuple[str, ...]
    mediator_type: str = "binary"  # "binary" (logistic) or "continuous" (linear, normal errors)
    interaction: bool = True


_GH_NODES, _GH_WEIGHTS = np.polynomial.hermite_e.hermegauss(30)
_GH_WEIGHTS = _GH_WEIGHTS / _GH_WEIGHTS.sum()


def _expit(z: np.ndarray) -> np.ndarray:
    return 1.0 / (1.0 + np.exp(-z))


def _logit_fit(y: np.ndarray, x: np.ndarray) -> np.ndarray | None:
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            model = sm.Logit(y, x).fit(disp=False, maxiter=100)
        if not model.mle_retvals.get("converged", True) or not np.all(np.isfinite(model.params)):
            return None
        return np.asarray(model.params)
    except Exception:
        return None


def prepare_mediation_data(df: pd.DataFrame) -> pd.DataFrame:
    data = _prepare(df)
    data["comorbidity_any"] = data["cci"].ge(1).astype(float).where(data["cci"].notna())
    data["comorbidity_cci"] = data["cci"].astype(float)
    for column in ("frailty_core",):
        if column in data:
            data[column] = data[column].astype("Float64").astype(float)
    return data


class _Problem:
    """Arrays for one specification on one (possibly resampled) sample."""

    def __init__(self, sample: pd.DataFrame, spec: MediationSpec):
        self.spec = spec
        c = _design(sample, list(spec.covariates)).to_numpy()  # includes constant
        self.c = c
        self.x = sample[spec.exposure].to_numpy(float)
        self.m = sample[spec.mediator].to_numpy(float)
        self.y = sample[spec.outcome].to_numpy(float)

    def _outcome_design(self, x, m):
        cols = [self.c, x[:, None], m[:, None]]
        if self.spec.interaction:
            cols.append((x * m)[:, None])
        return np.hstack(cols)

    def fit(self):
        mx = np.hstack([self.c, self.x[:, None]])
        if self.spec.mediator_type == "binary":
            beta_m = _logit_fit(self.m, mx)
            sigma = None
        else:
            beta_m, *_ = np.linalg.lstsq(mx, self.m, rcond=None)
            resid = self.m - mx @ beta_m
            sigma = float(np.sqrt(resid @ resid / (len(resid) - mx.shape[1])))
        theta = _logit_fit(self.y, self._outcome_design(self.x, self.m))
        if beta_m is None or theta is None:
            return None
        return beta_m, sigma, theta

    def potential(self, params, x_value: float, mx_value: float) -> float:
        """Population mean of Y(x, M(x'))."""
        beta_m, sigma, theta = params
        n = len(self.y)
        x_vec = np.full(n, x_value)
        lin_m = np.hstack([self.c, np.full((n, 1), mx_value)]) @ beta_m

        def py(m):
            return _expit(self._outcome_design(x_vec, m) @ theta)

        if self.spec.mediator_type == "binary":
            p1 = _expit(lin_m)
            return float(np.mean(p1 * py(np.ones(n)) + (1 - p1) * py(np.zeros(n))))
        values = sum(w * py(lin_m + sigma * z) for z, w in zip(_GH_NODES, _GH_WEIGHTS))
        return float(np.mean(values))

    def effects(self) -> dict | None:
        params = self.fit()
        if params is None:
            return None
        p00 = self.potential(params, 0, 0)
        p10 = self.potential(params, 1, 0)
        p11 = self.potential(params, 1, 1)

        def odds(p):
            return p / (1 - p)

        te = p11 - p00
        return {
            "te": te,
            "nde": p10 - p00,
            "nie": p11 - p10,
            "pm": (p11 - p10) / te if abs(te) > 1e-9 else np.nan,
            "or_te": odds(p11) / odds(p00),
            "or_nde": odds(p10) / odds(p00),
            "or_nie": odds(p11) / odds(p10),
        }


def _path_or(sample: pd.DataFrame, spec: MediationSpec) -> dict:
    """Conventional a-path (X->M) and b-path (M->Y | X) coefficients for the table."""
    c = _design(sample, list(spec.covariates))
    xm = c.assign(**{spec.exposure: sample[spec.exposure]})
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        if spec.mediator_type == "binary":
            a = sm.Logit(sample[spec.mediator], xm).fit(disp=False)
            a_est = np.exp(a.params[spec.exposure]); a_ci = np.exp(a.conf_int().loc[spec.exposure])
        else:
            a = sm.OLS(sample[spec.mediator], xm).fit()
            a_est = a.params[spec.exposure]; a_ci = a.conf_int().loc[spec.exposure]
        xy = xm.assign(**{spec.mediator: sample[spec.mediator]})
        b = sm.Logit(sample[spec.outcome], xy).fit(disp=False)
        xy_int = xy.assign(_int=sample[spec.exposure] * sample[spec.mediator])
        b_int = sm.Logit(sample[spec.outcome], xy_int).fit(disp=False)
    return {
        "a_path": float(a_est), "a_ci_low": float(a_ci.iloc[0]), "a_ci_high": float(a_ci.iloc[1]),
        "a_p": float(a.pvalues[spec.exposure]),
        "a_scale": "OR" if spec.mediator_type == "binary" else "β",
        "b_path_or": float(np.exp(b.params[spec.mediator])),
        "b_ci_low": float(np.exp(b.conf_int().loc[spec.mediator].iloc[0])),
        "b_ci_high": float(np.exp(b.conf_int().loc[spec.mediator].iloc[1])),
        "b_p": float(b.pvalues[spec.mediator]),
        "interaction_p": float(b_int.pvalues["_int"]),
    }


def run_mediation(
    df: pd.DataFrame,
    spec: MediationSpec,
    n_boot: int = 1000,
    seed: int = 0,
    cluster_column: str = "patient_id",
) -> dict:
    data = prepare_mediation_data(df)
    columns = list(dict.fromkeys([spec.outcome, spec.exposure, spec.mediator, *spec.covariates, cluster_column]))
    sample = data[columns].dropna().reset_index(drop=True)
    point = _Problem(sample, spec).effects()
    result = {
        "key": spec.key, "label": spec.label, "exposure": spec.exposure, "mediator": spec.mediator,
        "outcome": spec.outcome, "covariates": ", ".join(spec.covariates),
        "mediator_model": "logistic" if spec.mediator_type == "binary" else "linear",
        "interaction": spec.interaction, "n": len(sample),
        "patients": int(sample[cluster_column].nunique()), "events": int(sample[spec.outcome].sum()),
    }
    if point is None:
        return {**result, "status": "model failed"}
    result.update(_path_or(sample, spec))

    groups = sample.groupby(cluster_column).indices
    ids = np.array(list(groups))
    rng = np.random.default_rng(seed)
    draws = []
    for _ in range(n_boot):
        chosen = rng.choice(ids, size=len(ids), replace=True)
        rows = np.concatenate([groups[g] for g in chosen])
        boot = sample.iloc[rows].reset_index(drop=True)
        if boot[spec.outcome].nunique() < 2 or boot[spec.exposure].nunique() < 2:
            continue
        eff = _Problem(boot, spec).effects()
        if eff is not None:
            draws.append(eff)
    boot_df = pd.DataFrame(draws)
    result["boot_valid"] = len(boot_df)
    for name, value in point.items():
        series = boot_df[name].replace([np.inf, -np.inf], np.nan).dropna()
        low, high = np.percentile(series, [2.5, 97.5])
        null = 1.0 if name.startswith("or_") else 0.0
        if name == "pm":
            p = np.nan
        else:
            p = min(1.0, 2 * min((series <= null).mean(), (series >= null).mean()))
        result[name] = float(value)
        result[f"{name}_ci_low"] = float(low)
        result[f"{name}_ci_high"] = float(high)
        result[f"{name}_p"] = p
    result["status"] = "ok"
    return result
