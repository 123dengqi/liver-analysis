import numpy as np
import pandas as pd

from src.config import AnalysisConfig
from src.data.cohort import child_pugh, enrich_registry


def test_child_pugh_prefers_component_sum():
    df = pd.DataFrame({
        "ctp_points_encephalopathy": [1, 1, np.nan, np.nan],
        "ctp_points_ascites": [1, 3, np.nan, np.nan],
        "ctp_points_bilirubin": [1, 2, np.nan, np.nan],
        "ctp_points_albumin": [2, 3, np.nan, np.nan],
        "ctp_points_inr": [1, 1, np.nan, np.nan],
        "ctp_score_recorded": [np.nan, 7, 11, np.nan],
        "ctp_grade_recorded": ["C", "B", np.nan, "B"],
    })
    result = child_pugh(df)
    assert result["child_pugh"].tolist() == ["A", "C", "C", "B"]
    assert result["child_pugh_grade_conflict"].tolist() == [True, True, False, False]


def test_frailty_outcome_merges_prefrail_and_frail():
    config = AnalysisConfig()
    base = {
        "patient_name": ["a", "b", "c", "d"],
        "sex": ["男", "女", "男", "女"],
        "age": [60, 61, 62, 63],
        "rfh_npt": [0, 1, 2, 6],
        "frailty_score": [2.5, 3, 14, np.nan],
        "frailty_item_medications": [0, 1, 0, 0],
        "discharge_medications": ["无", np.nan, "a片1片口服QD", "无"],
        "diagnosis": ["肝硬化", "肝硬化", "肝硬化", None],
        "meld": np.nan, "meld_na": np.nan, "meld_na_sodium_clipped": np.nan,
        "crp": [1.0, 2.0, np.nan, 0.5],
        "ctp_score_recorded": [5, 8, 12, np.nan],
        "ctp_grade_recorded": [np.nan] * 4,
        "source_row": [3, 4, 5, 6],
    }
    for column in ("ctp_points_encephalopathy", "ctp_points_ascites", "ctp_points_bilirubin", "ctp_points_albumin", "ctp_points_inr"):
        base[column] = np.nan
    enriched = enrich_registry(pd.DataFrame(base), config)
    assert enriched["frailty_status"].tolist() == ["非衰弱", "衰弱前期", "衰弱", None]
    assert enriched["frailty"].tolist() == [False, True, True, pd.NA]
    assert enriched["frailty_no_med_item"].tolist()[:2] == [True, False]
    assert enriched["high_malnutrition_risk"].tolist() == [False, False, True, True]
    assert pd.isna(enriched.loc[1, "polypharmacy"])
    assert enriched["crp_log2"].tolist()[:2] == [0.0, 1.0]
