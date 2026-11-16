from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


@dataclass(frozen=True)
class AnalysisConfig:
    data_file: Path = ROOT / "2022.10.14.营养评分数据统计.xlsx"
    sheet_name: str = "汇总表"
    polypharmacy_threshold: int = 5
    malnutrition_threshold: int = 2
    # Frailty index = Frailty评分 / 36; cut-offs follow the group's GDF-15 manuscript.
    frailty_index_items: int = 36
    frailty_prefrail_cutoff: float = 0.07
    frailty_frail_cutoff: float = 0.38
    adult_age: int = 18
    default_strategy: str = "all"
    imputations: int = 20
    random_seed: int = 20261116
    output_dir: Path = ROOT / "outputs"


CONFIG = AnalysisConfig()
