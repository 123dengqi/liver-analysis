from __future__ import annotations

import math
import warnings

import numpy as np
import pandas as pd
from scipy import stats
import statsmodels.api as sm

from src.i18n import t


def _p_text(value: float | None) -> str:
    if value is None or not np.isfinite(value):
        return "NA"
    return "<0.001" if value < 0.001 else f"{value:.3f}"


def _median_iqr(series: pd.Series) -> str:
    values = pd.to_numeric(series, errors="coerce").dropna()
    if values.empty:
        return "NA"
    q1, median, q3 = values.quantile([0.25, 0.5, 0.75])
    digits = 2 if values.abs().max() < 2 else 1
    return f"{median:.{digits}f} ({q1:.{digits}f}-{q3:.{digits}f})"


def _n_percent(series: pd.Series, predicate=None) -> str:
    valid = series.dropna()
    if valid.empty:
        return "NA"
    selected = predicate(valid) if predicate else valid.astype(bool)
    count = int(selected.sum())
    return f"{count} ({100 * count / len(valid):.1f}%)"


def _continuous_p(df: pd.DataFrame, column: str, group: str) -> float:
    groups = [g[column].dropna() for _, g in df.groupby(group, observed=True)]
    if len(groups) != 2 or min(map(len, groups), default=0) == 0:
        return np.nan
    return float(stats.mannwhitneyu(groups[0], groups[1], alternative="two-sided").pvalue)


def _categorical_p(df: pd.DataFrame, column: str, group: str) -> float:
    table = pd.crosstab(df[column], df[group])
    if table.shape[0] < 2 or table.shape[1] < 2:
        return np.nan
    if table.shape == (2, 2) and (table.to_numpy() < 5).any():
        return float(stats.fisher_exact(table.to_numpy()).pvalue)
    return float(stats.chi2_contingency(table.to_numpy(), correction=False).pvalue)


def _variable_label(label_key: str, lang: str, polypharmacy_threshold: int, malnutrition_threshold: int) -> str:
    if label_key == "var_polypharmacy":
        return t(label_key, lang, threshold=polypharmacy_threshold)
    if label_key == "var_high_malnutrition_risk":
        return t(label_key, lang, threshold=malnutrition_threshold)
    return t(label_key, lang)


_OTHER_ETIOLOGIES = ("其他", "混合病因", "未分类")

# (label key, column, kind, category levels)
TABLE_VARIABLES = [
    ("var_age", "age", "continuous", None),
    ("var_male", "sex", "category", ("男",)),
    ("var_bmi", "bmi", "continuous", None),
    ("var_medication_count", "medication_count", "continuous", None),
    ("var_polypharmacy", "polypharmacy", "binary", None),
    ("var_rfh_npt", "rfh_npt", "continuous", None),
    ("var_high_malnutrition_risk", "high_malnutrition_risk", "binary", None),
    ("var_frailty_index", "frailty_index", "continuous", None),
    ("var_frailty", "frailty", "binary", None),
    ("var_cci", "cci", "continuous", None),
    ("var_cci_0", "cci_group", "category_group", ("0",)),
    ("var_cci_1", "cci_group", "category_group", ("1",)),
    ("var_cci_2", "cci_group", "category_group", ("2",)),
    ("var_cci_3", "cci_group", "category_group", ("≥3",)),
    ("var_child_pugh_a", "child_pugh", "category_group", ("A",)),
    ("var_child_pugh_b", "child_pugh", "category_group", ("B",)),
    ("var_child_pugh_c", "child_pugh", "category_group", ("C",)),
    ("var_crp", "crp", "continuous", None),
    ("var_meld_na", "meld_na", "continuous", None),
    ("var_albumin", "albumin_g_l", "continuous", None),
    ("var_hemoglobin", "hemoglobin", "continuous", None),
    ("var_length_of_stay", "length_of_stay", "continuous", None),
    ("var_etiology_viral", "etiology", "category_group", ("病毒性",)),
    ("var_etiology_alcohol", "etiology", "category_group", ("酒精性",)),
    ("var_etiology_autoimmune", "etiology", "category_group", ("自身免疫性",)),
    ("var_etiology_cholestatic", "etiology", "category_group", ("胆汁淤积性",)),
    ("var_etiology_other", "etiology", "category_group", _OTHER_ETIOLOGIES),
    ("var_ascites", "ascites", "binary", None),
    ("var_varices", "varices", "binary", None),
    ("var_hepatic_encephalopathy", "hepatic_encephalopathy", "binary", None),
    ("var_infection", "infection", "binary", None),
    ("var_diabetes", "diabetes", "binary", None),
    ("var_hypertension", "hypertension", "binary", None),
    ("var_coronary_heart_disease", "coronary_heart_disease", "binary", None),
]


def _group_values(column: str) -> list[tuple[str, ...]]:
    """All level groups of a multi-level variable, so one omnibus P value covers the block."""
    return [lv for _, col, kind, lv in TABLE_VARIABLES if col == column and kind == "category_group"]


def comparison_table(
    df: pd.DataFrame,
    group: str,
    labels: tuple[str, str],
    lang: str = "zh",
    polypharmacy_threshold: int = 5,
    malnutrition_threshold: int = 2,
) -> list[dict]:
    result: list[dict] = []
    working = df[df[group].notna()].copy()
    working[group] = working[group].astype(bool)
    reported_blocks: set[str] = set()
    for label_key, column, kind, levels in TABLE_VARIABLES:
        if column not in working or column == group:
            continue
        label = _variable_label(label_key, lang, polypharmacy_threshold, malnutrition_threshold)
        if kind == "continuous":
            overall = _median_iqr(working[column])
            values = [_median_iqr(working.loc[working[group] == flag, column]) for flag in (False, True)]
            p_text = _p_text(_continuous_p(working[[column, group]].dropna(), column, group))
        else:
            if kind == "binary":
                predicate = lambda s: s.astype(bool)
            else:
                predicate = lambda s, lv=levels: s.isin(lv)
            overall = _n_percent(working[column], predicate)
            values = [_n_percent(working.loc[working[group] == flag, column], predicate) for flag in (False, True)]
            if kind == "category_group":
                if column in reported_blocks:
                    p_text = ""
                else:
                    reported_blocks.add(column)
                    block = working[[column, group]].dropna().copy()
                    mapping = {value: "|".join(lv) for lv in _group_values(column) for value in lv}
                    block[column] = block[column].map(mapping)
                    p_text = _p_text(_categorical_p(block.dropna(), column, group))
            else:
                valid = working[[column, group]].dropna()
                p_df = pd.DataFrame({"value": predicate(valid[column]).astype(int), group: valid[group]})
                p_text = _p_text(_categorical_p(p_df, "value", group))
        result.append({
            "variable": label, "overall": overall,
            "group0": values[0], "group1": values[1],
            "group0_label": labels[0], "group1_label": labels[1],
            "p_value": p_text,
        })
    return result


def _rate(series: pd.Series) -> float | None:
    valid = series.dropna()
    return round(float(valid.astype(bool).mean() * 100), 1) if len(valid) else None


def _age_trend_p(df: pd.DataFrame, column: str) -> float:
    table = pd.crosstab(df["age_group"], df[column].dropna().astype(bool))
    return stats.chi2_contingency(table, correction=False).pvalue if table.shape[1] == 2 else np.nan


def age_group_summary(df: pd.DataFrame) -> dict:
    rows: list[dict] = []
    for label, group in df.groupby("age_group", observed=False):
        rows.append({
            "age_group": str(label),
            "n": int(len(group)),
            "medication_median": round(float(group["medication_count"].median()), 2) if len(group) else None,
            "polypharmacy_pct": _rate(group["polypharmacy"]),
            "malnutrition_pct": _rate(group["high_malnutrition_risk"]),
            "frailty_pct": _rate(group["frailty"]),
        })
    med_p = stats.kruskal(*[g["medication_count"].dropna() for _, g in df.groupby("age_group", observed=True)]).pvalue
    return {"rows": rows, "p_values": {
        "medications": _p_text(med_p),
        "polypharmacy": _p_text(_age_trend_p(df, "polypharmacy")),
        "malnutrition": _p_text(_age_trend_p(df, "high_malnutrition_risk")),
        "frailty": _p_text(_age_trend_p(df, "frailty")),
    }}


OUTCOMES = {
    "malnutrition": "high_malnutrition_risk",
    "frailty": "frailty",
}

PRIMARY_COVARIATES = ["polypharmacy", "age", "sex_male", "cci", "child_pugh", "crp_log2"]

NESTED_SPECS = [
    ("model_unadjusted", ["polypharmacy"]),
    ("model_age_sex", ["polypharmacy", "age", "sex_male"]),
    ("model_cci", ["polypharmacy", "age", "sex_male", "cci"]),
    ("model_child_pugh", ["polypharmacy", "age", "sex_male", "cci", "child_pugh"]),
    ("model_primary", PRIMARY_COVARIATES),
]

TERM_KEYS = {
    "polypharmacy": "term_polypharmacy",
    "age": "term_age",
    "sex_male": "term_sex_male",
    "cci": "term_cci",
    "child_pugh_B": "term_child_pugh_b",
    "child_pugh_C": "term_child_pugh_c",
    "crp_log2": "term_crp_log2",
}


def _prepare(data: pd.DataFrame) -> pd.DataFrame:
    prepared = data.copy()
    prepared["sex_male"] = prepared["sex"].map({"男": 1.0, "女": 0.0})
    prepared["polypharmacy"] = prepared["polypharmacy"].astype("Float64").astype(float)
    prepared["child_pugh"] = pd.Categorical(prepared["child_pugh"], categories=["A", "B", "C"])
    for outcome in ("high_malnutrition_risk", "frailty", "frailty_no_med_item"):
        if outcome in prepared:
            prepared[outcome] = prepared[outcome].astype("Float64").astype(float)
    return prepared


def _design(model_data: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    x = model_data[columns]
    if "child_pugh" in columns:
        x = pd.get_dummies(x, columns=["child_pugh"], drop_first=True, dtype=float)
    x = x.astype(float)
    x = x.loc[:, x.ne(0).any(axis=0) | ~x.columns.str.startswith("child_pugh_")]
    return sm.add_constant(x, has_constant="add")


def _fit(y: pd.Series, x: pd.DataFrame, clusters: pd.Series | None = None):
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            fit_kwargs = {"disp": False, "maxiter": 200}
            if clusters is not None:
                fit_kwargs.update({"cov_type": "cluster", "cov_kwds": {"groups": clusters}})
            return sm.Logit(y, x).fit(**fit_kwargs)
    except Exception:
        return None


def _complete(data: pd.DataFrame, outcome: str, columns: list[str], cluster_column: str | None) -> pd.DataFrame:
    selected = [outcome, *columns] + ([cluster_column] if cluster_column else [])
    return data[list(dict.fromkeys(selected))].dropna()


def _fit_on(sample: pd.DataFrame, outcome: str, columns: list[str], cluster_column: str | None):
    clusters = sample[cluster_column] if cluster_column else None
    return _fit(sample[outcome].astype(int), _design(sample, columns), clusters)


def _estimate(name: str, term: str, label: str, log_or: float, low: float, high: float, p: float, n: int, events: int) -> dict:
    return {
        "model": name,
        "term": label,
        "term_key": term,
        "or": round(math.exp(log_or), 3),
        "ci_low": round(math.exp(low), 3),
        "ci_high": round(math.exp(high), 3),
        "p_value": _p_text(p),
        "n": int(n),
        "events": int(events),
    }


def _term_label(term: str, lang: str, polypharmacy_threshold: int) -> str:
    key = TERM_KEYS.get(term)
    return t(key, lang, threshold=polypharmacy_threshold) if key else term


def _row_from_model(model, term: str, name: str, lang: str, threshold: int, events: int) -> dict | None:
    if model is None or term not in model.params.index:
        return None
    ci = model.conf_int()
    return _estimate(
        name, term, _term_label(term, lang, threshold), float(model.params[term]),
        float(ci.loc[term, 0]), float(ci.loc[term, 1]), float(model.pvalues[term]), model.nobs, events,
    )


def _impute_and_pool(
    data: pd.DataFrame,
    outcome: str,
    columns: list[str],
    imputations: int,
    seed: int,
    cluster_column: str | None,
) -> tuple[pd.DataFrame | None, int, int]:
    """Multiple imputation of log2 CRP (Bayesian linear regression draws) pooled by Rubin's rules."""
    others = [c for c in columns if c != "crp_log2"]
    base = data[list(dict.fromkeys([outcome, *others, "crp_log2"] + ([cluster_column] if cluster_column else [])))]
    base = base.dropna(subset=[outcome, *others] + ([cluster_column] if cluster_column else []))
    observed = base["crp_log2"].notna()
    if observed.sum() < 30 or observed.all():
        return None, len(base), int(base[outcome].sum())
    predictors = _design(base, [outcome, *others])
    x_obs, y_obs = predictors[observed].to_numpy(), base.loc[observed, "crp_log2"].to_numpy()
    x_mis = predictors[~observed].to_numpy()
    xtx_inv = np.linalg.pinv(x_obs.T @ x_obs)
    beta_hat = xtx_inv @ x_obs.T @ y_obs
    resid_df = len(y_obs) - x_obs.shape[1]
    ssr = float(((y_obs - x_obs @ beta_hat) ** 2).sum())
    rng = np.random.default_rng(seed)

    estimates, variances = [], []
    for _ in range(imputations):
        sigma2 = ssr / rng.chisquare(resid_df)
        beta = rng.multivariate_normal(beta_hat, sigma2 * xtx_inv)
        completed = base.copy()
        completed.loc[~observed, "crp_log2"] = x_mis @ beta + rng.normal(0, math.sqrt(sigma2), size=len(x_mis))
        model = _fit_on(completed, outcome, columns, cluster_column)
        if model is None:
            continue
        estimates.append(model.params)
        variances.append(pd.Series(np.diag(model.cov_params()), index=model.params.index))
    if len(estimates) < 2:
        return None, len(base), int(base[outcome].sum())
    q = pd.DataFrame(estimates)
    u_bar = pd.DataFrame(variances).mean()
    b = q.var(ddof=1)
    m = len(estimates)
    total = u_bar + (1 + 1 / m) * b
    ratio = ((1 + 1 / m) * b / u_bar).replace(0, np.nan)
    dof = (m - 1) * (1 + 1 / ratio) ** 2
    dof = dof.fillna(np.inf)
    se = np.sqrt(total)
    crit = stats.t.ppf(0.975, dof)
    pooled = pd.DataFrame({
        "coef": q.mean(),
        "low": q.mean() - crit * se,
        "high": q.mean() + crit * se,
        "p": 2 * stats.t.sf(np.abs(q.mean() / se), dof),
    })
    return pooled, len(base), int(base[outcome].sum())


def logistic_results(
    df: pd.DataFrame,
    outcome_key: str = "malnutrition",
    cluster_by_patient: bool = False,
    lang: str = "zh",
    polypharmacy_threshold: int = 5,
    imputations: int = 20,
    seed: int = 0,
) -> dict:
    outcome = OUTCOMES[outcome_key]
    data = _prepare(df)
    cluster_column = "patient_id" if cluster_by_patient else None
    threshold = polypharmacy_threshold

    sample = _complete(data, outcome, PRIMARY_COVARIATES, cluster_column)
    events = int(sample[outcome].sum())
    nested_rows: list[dict] = []
    primary_model = None
    for key, columns in NESTED_SPECS:
        model = _fit_on(sample, outcome, columns, cluster_column)
        if key == "model_primary":
            primary_model = model
        row = _row_from_model(model, "polypharmacy", t(key, lang), lang, threshold, events)
        if row:
            nested_rows.append(row)

    full_terms: list[dict] = []
    if primary_model is not None:
        for term in primary_model.params.index:
            if term == "const":
                continue
            row = _row_from_model(primary_model, term, t("model_primary", lang), lang, threshold, events)
            if row:
                full_terms.append(row)

    sensitivity: list[dict] = []

    def add_imputed(subset: pd.DataFrame, name: str) -> None:
        pooled, mi_n, mi_events = _impute_and_pool(subset, outcome, PRIMARY_COVARIATES, imputations, seed, cluster_column)
        if pooled is not None and "polypharmacy" in pooled.index:
            r = pooled.loc["polypharmacy"]
            sensitivity.append(_estimate(
                name, "polypharmacy", _term_label("polypharmacy", lang, threshold),
                r["coef"], r["low"], r["high"], r["p"], mi_n, mi_events,
            ))

    add_imputed(data, t("sens_multiple_imputation", lang, m=imputations))
    # Red-marked records have no CRP, so this exclusion is only informative after imputation.
    if "red_marked" in data:
        add_imputed(data[~data["red_marked"].astype(bool)], t("sens_exclude_red", lang, m=imputations))
    no_crp = [c for c in PRIMARY_COVARIATES if c != "crp_log2"]
    no_crp_sample = _complete(data, outcome, no_crp, cluster_column)
    row = _row_from_model(
        _fit_on(no_crp_sample, outcome, no_crp, cluster_column), "polypharmacy",
        t("sens_without_crp", lang), lang, threshold, int(no_crp_sample[outcome].sum()),
    )
    if row:
        sensitivity.append(row)
    if outcome_key == "frailty" and "frailty_no_med_item" in data:
        alt = _complete(data, "frailty_no_med_item", PRIMARY_COVARIATES, cluster_column)
        row = _row_from_model(
            _fit_on(alt, "frailty_no_med_item", PRIMARY_COVARIATES, cluster_column), "polypharmacy",
            t("sens_frailty_no_med_item", lang), lang, threshold, int(alt["frailty_no_med_item"].sum()),
        )
        if row:
            sensitivity.append(row)

    primary_row = next((row for row in nested_rows if row["model"] == t("model_primary", lang)), None)
    return {
        "outcome": outcome_key,
        "outcome_label": t(f"outcome_{outcome_key}", lang),
        "nested": nested_rows,
        "sensitivity": sensitivity,
        "full_terms": full_terms,
        "primary": primary_row,
        "primary_n": int(len(sample)),
        "primary_events": events,
        "adjustment": t("adjustment_factors", lang),
        "variance_estimator": t("variance_cluster", lang) if cluster_by_patient else t("variance_standard", lang),
        "status": "ok" if primary_model is not None else t("model_status_failed", lang),
    }


def summary_metrics(df: pd.DataFrame) -> dict:
    exposed = df["polypharmacy"].dropna().astype(bool)
    malnutrition = df["high_malnutrition_risk"].dropna().astype(bool)
    frailty = df["frailty"].dropna().astype(bool)
    child_pugh = df["child_pugh"].value_counts()
    return {
        "n": int(len(df)),
        "unique_patients": int(df["patient_id"].nunique()),
        "polypharmacy_n": int(exposed.sum()),
        "polypharmacy_pct": round(float(exposed.mean() * 100), 1),
        "malnutrition_n": int(malnutrition.sum()),
        "malnutrition_pct": round(float(malnutrition.mean() * 100), 1),
        "frailty_n": int(frailty.sum()),
        "frailty_pct": round(float(frailty.mean() * 100), 1) if len(frailty) else None,
        "frailty_available_n": int(len(frailty)),
        "medication_median": round(float(df["medication_count"].median()), 1),
        "cci_median": round(float(df["cci"].median()), 1),
        "child_pugh": {grade: int(child_pugh.get(grade, 0)) for grade in ("A", "B", "C")},
        "crp_available_n": int(df["crp"].notna().sum()),
        "complete_case_n": int(df[["high_malnutrition_risk", "polypharmacy", "age", "sex", "cci", "child_pugh", "crp_log2"]].dropna().shape[0]),
        "frailty_complete_case_n": int(df[["frailty", "polypharmacy", "age", "sex", "cci", "child_pugh", "crp_log2"]].dropna().shape[0]),
    }
