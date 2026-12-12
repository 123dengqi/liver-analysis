from __future__ import annotations

import hashlib

import numpy as np
import pandas as pd

from src.config import AnalysisConfig
from src.data.diagnoses import charlson_index, extract_clinical_flags
from src.data.medications import parse_medications


CTP_COMPONENTS = [
    "ctp_points_encephalopathy", "ctp_points_ascites", "ctp_points_bilirubin",
    "ctp_points_albumin", "ctp_points_inr",
]


def _primary_etiology(row: pd.Series) -> str:
    flags = [
        ("病毒性", row.get("etiology_viral")),
        ("酒精性", row.get("etiology_alcohol")),
        ("自身免疫性", row.get("etiology_autoimmune")),
        ("胆汁淤积性", row.get("etiology_cholestatic")),
        ("其他", row.get("etiology_other")),
    ]
    active = [label for label, value in flags if pd.notna(value) and value == 1]
    if len(active) == 1:
        return active[0]
    if len(active) > 1:
        return "混合病因"
    return "未分类"


def _patient_id(name: str) -> str:
    return "P-" + hashlib.sha256(name.encode("utf-8")).hexdigest()[:8].upper()


def _grade_from_score(score: pd.Series) -> pd.Series:
    return pd.cut(score, bins=[4, 6, 9, 15], labels=["A", "B", "C"]).astype(object)


def child_pugh(df: pd.DataFrame) -> pd.DataFrame:
    """Child-Pugh grade: component sum first, then the recorded score, then the recorded grade."""
    components = df[CTP_COMPONENTS].where(df[CTP_COMPONENTS].isin([1, 2, 3]))
    component_score = components.sum(axis=1, min_count=len(CTP_COMPONENTS))
    recorded_score = df["ctp_score_recorded"].where(df["ctp_score_recorded"].between(5, 15))
    recorded_grade = df["ctp_grade_recorded"].astype(str).str.strip().str.upper()
    recorded_grade = recorded_grade.where(recorded_grade.isin(["A", "B", "C"]))

    score = component_score.fillna(recorded_score)
    grade = _grade_from_score(score)
    source = pd.Series(np.where(component_score.notna(), "components", np.where(recorded_score.notna(), "recorded_score", "")), index=df.index)
    missing = grade.isna() & recorded_grade.notna()
    grade = grade.where(~missing, recorded_grade)
    source = source.where(~missing, "recorded_grade")
    source = source.where(grade.notna(), "missing")
    return pd.DataFrame({
        "child_pugh_score": score,
        "child_pugh": grade,
        "child_pugh_source": source,
        "child_pugh_grade_conflict": (recorded_grade.notna() & grade.notna() & recorded_grade.ne(grade)),
    })


def enrich_registry(df: pd.DataFrame, config: AnalysisConfig) -> pd.DataFrame:
    enriched = df.copy()
    parsed = enriched["discharge_medications"].apply(parse_medications)
    has_medication_record = enriched["discharge_medications"].notna()
    enriched["medication_count"] = parsed.map(lambda x: x.count).where(has_medication_record)
    enriched["medication_names"] = parsed.map(lambda x: " | ".join(x.names))
    enriched["medication_parse_confidence"] = parsed.map(lambda x: x.confidence)
    enriched["medication_review_reason"] = parsed.map(lambda x: x.review_reason)
    enriched["polypharmacy"] = (enriched["medication_count"] >= config.polypharmacy_threshold).astype("boolean")
    enriched.loc[~has_medication_record, "polypharmacy"] = pd.NA

    enriched["high_malnutrition_risk"] = (enriched["rfh_npt"] >= config.malnutrition_threshold).astype("boolean")
    enriched.loc[enriched["rfh_npt"].isna(), "high_malnutrition_risk"] = pd.NA

    score = enriched["frailty_score"].where(enriched["frailty_score"].between(0, config.frailty_index_items))
    enriched["frailty_index"] = score / config.frailty_index_items
    fi = enriched["frailty_index"]
    enriched["frailty_status"] = np.select(
        [fi.isna(), fi < config.frailty_prefrail_cutoff, fi <= config.frailty_frail_cutoff],
        [None, "非衰弱", "衰弱前期"], default="衰弱",
    )
    enriched["frailty"] = enriched["frailty_index"].ge(config.frailty_prefrail_cutoff).astype("boolean")
    enriched.loc[enriched["frailty_index"].isna(), "frailty"] = pd.NA
    item = enriched["frailty_item_medications"].where(enriched["frailty_item_medications"].isin([0, 0.5, 1]))
    enriched["frailty_index_no_med_item"] = (score - item) / (config.frailty_index_items - 1)
    enriched["frailty_no_med_item"] = enriched["frailty_index_no_med_item"].ge(config.frailty_prefrail_cutoff).astype("boolean")
    enriched.loc[enriched["frailty_index_no_med_item"].isna(), "frailty_no_med_item"] = pd.NA
    # Items 15 (medications) and 16 (comorbidity) overlap with the exposure and the comorbidity mediator.
    if "frailty_item_comorbidity" in enriched:
        # Item 16 is a comorbidity count (0-7 points), so the points are removed while the /36 denominator is kept:
        # a conservative index that can only reclassify records towards non-frail.
        comorb = enriched["frailty_item_comorbidity"].where(enriched["frailty_item_comorbidity"].between(0, 10))
        enriched["frailty_index_core"] = (score - item - comorb) / config.frailty_index_items
        enriched["frailty_core"] = enriched["frailty_index_core"].ge(config.frailty_prefrail_cutoff).astype("boolean")
        enriched.loc[enriched["frailty_index_core"].isna(), "frailty_core"] = pd.NA

    enriched = pd.concat([enriched, child_pugh(enriched)], axis=1)
    enriched["crp_log2"] = np.log2(enriched["crp"].where(enriched["crp"] > 0))

    enriched["etiology"] = enriched.apply(_primary_etiology, axis=1)
    flags = enriched.apply(extract_clinical_flags, axis=1, result_type="expand")
    for column in flags.columns:
        enriched[column] = flags[column]
    cci = enriched["diagnosis"].apply(charlson_index).apply(pd.Series)
    for column in cci.columns:
        enriched[column] = cci[column]
    enriched["cci"] = pd.to_numeric(enriched["cci"], errors="coerce")
    enriched["cci_group"] = pd.cut(enriched["cci"], bins=[-1, 0, 1, 2, np.inf], labels=["0", "1", "2", "≥3"]).astype(object)

    enriched["patient_id"] = enriched["patient_name"].map(_patient_id)
    enriched["age_group"] = pd.cut(
        enriched["age"], bins=[0, 49, 59, 69, np.inf],
        labels=["<50", "50-59", "60-69", "≥70"], right=True,
    )
    enriched["is_adult"] = enriched["age"].ge(config.adult_age)
    enriched["meld_na_valid"] = enriched["meld_na"].between(0, 60, inclusive="both")
    if {"meld", "meld_na", "meld_na_sodium_clipped"}.issubset(enriched.columns):
        enriched["meld_na_recalculated"] = enriched["meld"] + 1.59 * (135 - enriched["meld_na_sodium_clipped"])
        enriched["meld_na_formula_match"] = (
            enriched["meld_na"] - enriched["meld_na_recalculated"]
        ).abs().le(0.02).astype("boolean")
        missing = enriched[["meld", "meld_na", "meld_na_sodium_clipped"]].isna().any(axis=1)
        enriched.loc[missing, "meld_na_formula_match"] = pd.NA
    return enriched


def select_analysis_cohort(df: pd.DataFrame, strategy: str, config: AnalysisConfig) -> pd.DataFrame:
    eligible = df[df["is_adult"] & df["rfh_npt"].notna() & df["polypharmacy"].notna()].copy()
    eligible = eligible.sort_values(["patient_name", "admission_date", "source_row"], na_position="last")
    if strategy == "first":
        eligible = eligible.drop_duplicates("patient_name", keep="first")
    elif strategy == "latest":
        eligible = eligible.drop_duplicates("patient_name", keep="last")
    elif strategy != "all":
        raise ValueError(f"Unsupported cohort strategy: {strategy}")
    return eligible.reset_index(drop=True)
