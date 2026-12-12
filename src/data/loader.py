from __future__ import annotations

from pathlib import Path

import numpy as np
import openpyxl
import pandas as pd


COLUMN_MAP = {
    "姓名": "patient_name",
    "性别": "sex",
    "年龄": "age",
    "身高（m)": "height_m",
    "体重（Kg）": "weight_kg",
    "BMI": "bmi",
    "衰弱值": "frailty_index_recorded",
    "Frailty评分": "frailty_score",
    "RFH-NPT评分": "rfh_npt",
    "评分日期": "assessment_date",
    "入院时间": "admission_date",
    "出院时间": "discharge_date",
    "死亡时间": "death_date",
    "住院次数": "admission_count",
    "住院天数": "length_of_stay",
    "出院诊断": "diagnosis",
    "病毒": "etiology_viral",
    "酒精": "etiology_alcohol",
    "免疫": "etiology_autoimmune",
    "PBC/PSC/重叠": "etiology_cholestatic",
    "其他": "etiology_other",
    "腹水": "ascites_coded",
    "肝脑": "hepatic_encephalopathy_coded",
    "食管胃底静脉曲张": "varices_coded",
    "感染": "infection",
    "门脉高压": "portal_hypertension",
    "肝性脑病": "ctp_points_encephalopathy",
    "腹水.2": "ctp_points_ascites",
    "血清胆红素": "ctp_points_bilirubin",
    "白蛋白": "ctp_points_albumin",
    "INR": "ctp_points_inr",
    "CTP评分": "ctp_score_recorded",
    "评分风险.1": "ctp_grade_recorded",
    "MELD评分": "meld",
    "MELD Na": "meld_na",
    "Na": "meld_na_sodium_clipped",
    "Na.1": "sodium",
    "WBC": "wbc",
    "Hb": "hemoglobin",
    "白蛋白（g/L）": "albumin_g_l",
    "CRP": "crp_raw",
    "出院带药": "discharge_medications",
}

# Questionnaire items carry their names only in the first (group) header row.
GROUP_HEADER_MAP = {
    "15服药数量": "frailty_item_medications",
    "16合并症": "frailty_item_comorbidity",
}

NUMERIC_COLUMNS = {
    "age", "height_m", "weight_kg", "bmi", "rfh_npt", "admission_count",
    "length_of_stay", "meld", "meld_na", "wbc", "hemoglobin",
    "albumin_g_l", "meld_na_sodium_clipped", "sodium", "etiology_viral", "etiology_alcohol", "etiology_autoimmune",
    "etiology_cholestatic", "etiology_other", "infection", "portal_hypertension",
    "frailty_index_recorded", "frailty_score", "frailty_item_medications", "frailty_item_comorbidity",
    "ctp_points_encephalopathy", "ctp_points_ascites", "ctp_points_bilirubin",
    "ctp_points_albumin", "ctp_points_inr", "ctp_score_recorded",
}

DATE_COLUMNS = {"assessment_date", "admission_date", "discharge_date", "death_date"}

# The registry legend marks liver cancer / non-cirrhosis records in red.
RED_RGB = {"FFFF0000", "FFC00000"}


def _deduplicate_columns(columns: list[str]) -> list[str]:
    seen: dict[str, int] = {}
    result: list[str] = []
    for column in columns:
        count = seen.get(column, 0)
        result.append(column if count == 0 else f"{column}.{count}")
        seen[column] = count + 1
    return result


def parse_lab_value(value: object) -> float:
    """Numeric lab value; censored results such as '<0.1' are set to the detection limit."""
    if value is None or (isinstance(value, float) and np.isnan(value)):
        return np.nan
    if isinstance(value, (int, float, np.integer, np.floating)):
        return float(value)
    text = str(value).strip().replace("＜", "<").replace("＞", ">").lstrip("<>").strip()
    try:
        return float(text)
    except ValueError:
        return np.nan


def _red_marked_rows(path: Path, sheet_name: str) -> set[int]:
    workbook = openpyxl.load_workbook(path, read_only=True)
    try:
        sheet = workbook[sheet_name]
        marked: set[int] = set()
        for row_number, (cell,) in enumerate(sheet.iter_rows(min_row=3, min_col=1, max_col=1), start=3):
            if cell.value is None:
                continue
            font = cell.font.color if cell.font is not None else None
            fill = cell.fill.fgColor if cell.fill is not None and cell.fill.fill_type else None
            colors = {
                color.rgb for color in (font, fill)
                if color is not None and color.type == "rgb" and isinstance(color.rgb, str)
            }
            if colors & RED_RGB:
                marked.add(row_number)
        return marked
    finally:
        workbook.close()


def load_registry(path: Path, sheet_name: str = "汇总表") -> pd.DataFrame:
    """Load the registry whose second Excel row contains the actual field names."""
    raw = pd.read_excel(path, sheet_name=sheet_name, header=None)
    group_header = raw.iloc[0]
    field_header = raw.iloc[1]
    body = raw.iloc[2:].reset_index(drop=True)
    body.index = body.index + 3
    body.columns = _deduplicate_columns([
        str(c).strip() if pd.notna(c) else f"Unnamed: {i}" for i, c in enumerate(field_header)
    ])

    selected: dict[str, pd.Series] = {}
    for source, target in COLUMN_MAP.items():
        if source in body.columns:
            selected[target] = body[source]
    for source, target in GROUP_HEADER_MAP.items():
        matches = [i for i, value in enumerate(group_header) if str(value).strip() == source]
        if matches:
            selected[target] = body.iloc[:, matches[0]]
    df = pd.DataFrame(selected)

    df = df[df["patient_name"].notna()].copy()
    df["patient_name"] = df["patient_name"].astype(str).str.strip()
    df = df[df["patient_name"].ne("")].copy()

    for column in NUMERIC_COLUMNS.intersection(df.columns):
        df[column] = pd.to_numeric(df[column], errors="coerce")
    for column in DATE_COLUMNS.intersection(df.columns):
        df[column] = pd.to_datetime(df[column], errors="coerce")
    if "crp_raw" in df:
        df["crp"] = df["crp_raw"].map(parse_lab_value)

    df["sex"] = df["sex"].replace({1: "男", 2: "女", "1": "男", "2": "女"})
    df.loc[~df["sex"].isin(["男", "女"]), "sex"] = np.nan
    df["source_row"] = df.index
    df["red_marked"] = df["source_row"].isin(_red_marked_rows(path, sheet_name))
    return df.reset_index(drop=True)
