import numpy as np
import pandas as pd
import pytest

from src.analysis.mediation import MediationSpec, run_mediation


def _expit(z):
    return 1 / (1 + np.exp(-z))


def _simulate(n: int, continuous: bool, seed: int = 1):
    rng = np.random.default_rng(seed)
    age = rng.normal(55, 10, n)
    x = rng.binomial(1, 0.5, n)
    grade = rng.choice(["A", "B", "C"], n)
    if continuous:
        m = 0.5 + 1.0 * x + 0.02 * (age - 55) + rng.normal(0, 1, n)
    else:
        m = rng.binomial(1, _expit(-1 + 2 * x))
    y = rng.binomial(1, _expit(-1 + 0.4 * x + 0.8 * m + 0.01 * (age - 55)))
    df = pd.DataFrame({
        "patient_id": np.arange(n), "sex": rng.choice(["男", "女"], n), "age": age,
        "polypharmacy": x.astype(bool), "child_pugh": grade, "high_malnutrition_risk": y.astype(bool),
        "cci": np.where(m > 0.5, 2, 0), "mtest": m.astype(float),
    })
    # true effects by Monte Carlo under the data-generating model
    big = 400_000
    a2 = rng.normal(55, 10, big)

    def mean_y(xv, mxv):
        if continuous:
            mm = 0.5 + 1.0 * mxv + 0.02 * (a2 - 55) + rng.normal(0, 1, big)
        else:
            mm = rng.binomial(1, _expit(-1 + 2 * mxv), big)
        return _expit(-1 + 0.4 * xv + 0.8 * mm + 0.01 * (a2 - 55)).mean()

    truth = {"nde": mean_y(1, 0) - mean_y(0, 0), "nie": mean_y(1, 1) - mean_y(1, 0)}
    return df, truth


@pytest.mark.parametrize("continuous", [False, True])
def test_mediation_recovers_known_effects(continuous):
    df, truth = _simulate(6000, continuous)
    spec = MediationSpec(
        "t", "t", "polypharmacy", "mtest", "high_malnutrition_risk", ("age", "sex_male", "child_pugh"),
        "continuous" if continuous else "binary",
    )
    r = run_mediation(df, spec, n_boot=30, seed=0)
    assert r["status"] == "ok"
    assert r["nie"] == pytest.approx(truth["nie"], abs=0.025)
    assert r["nde"] == pytest.approx(truth["nde"], abs=0.035)
    assert r["te"] == pytest.approx(r["nde"] + r["nie"])
    assert r["nie_ci_low"] > 0
