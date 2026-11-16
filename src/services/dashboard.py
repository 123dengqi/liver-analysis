from __future__ import annotations

import json

import pandas as pd

from src.analysis.statistics import age_group_summary, comparison_table, logistic_results, summary_metrics
from src.config import AnalysisConfig
from src.data.cohort import enrich_registry, select_analysis_cohort
from src.data.diagnoses import CCI_ITEMS
from src.data.loader import load_registry
from src.i18n import normalize_lang, t


ETIOLOGY_CODES = {"病毒性": 1, "酒精性": 2, "自身免疫性": 3, "胆汁淤积性": 4, "其他": 5, "混合病因": 6, "未分类": 9}
MODEL_COLUMNS = ["polypharmacy", "age", "sex", "cci", "child_pugh", "crp_log2"]


def _binary(series: pd.Series) -> pd.Series:
    return series.astype("boolean").astype("Int64")


class DashboardService:
    def __init__(self, config: AnalysisConfig):
        self.config = config
        self.raw = load_registry(config.data_file, config.sheet_name)
        self.enriched = enrich_registry(self.raw, config)
        self._cache: dict[str, dict] = {}

    def _models(self, cohort: pd.DataFrame, lang: str) -> dict:
        return {
            key: logistic_results(
                cohort,
                outcome_key=key,
                cluster_by_patient=False,
                lang=lang,
                polypharmacy_threshold=self.config.polypharmacy_threshold,
                imputations=self.config.imputations,
                seed=self.config.random_seed,
            )
            for key in ("malnutrition", "frailty")
        }

    def build(self, strategy: str = "all", lang: str = "zh") -> dict:
        lang = normalize_lang(lang)
        cache_key = f"{strategy}:{lang}"
        if cache_key in self._cache:
            return self._cache[cache_key]
        cohort = select_analysis_cohort(self.enriched, strategy, self.config)
        threshold = self.config.polypharmacy_threshold
        mal_threshold = self.config.malnutrition_threshold
        table_kwargs = {"lang": lang, "polypharmacy_threshold": threshold, "malnutrition_threshold": mal_threshold}
        payload = {
            "meta": {
                "lang": lang,
                "strategy": strategy,
                "strategies": {
                    "first": t("strategy_first", lang),
                    "latest": t("strategy_latest", lang),
                    "all": t("strategy_all", lang),
                },
                "polypharmacy_definition": t("polypharmacy_definition", lang, threshold=threshold),
                "malnutrition_definition": t("malnutrition_definition", lang, threshold=mal_threshold),
                "frailty_definition": t("frailty_definition", lang, cutoff=self.config.frailty_prefrail_cutoff),
                "severity_measure": t("severity_measure", lang),
                "analysis_unit_note": t("analysis_unit_note", lang),
            },
            "summary": summary_metrics(cohort),
            "age_groups": age_group_summary(cohort),
            "polypharmacy_table": comparison_table(
                cohort, "polypharmacy", (t("group_no_polypharmacy", lang), t("group_polypharmacy", lang)), **table_kwargs,
            ),
            "malnutrition_table": comparison_table(
                cohort, "high_malnutrition_risk", (t("group_low_risk", lang), t("group_high_risk", lang)), **table_kwargs,
            ),
            "frailty_table": comparison_table(
                cohort, "frailty", (t("group_not_frail", lang), t("group_frail", lang)), **table_kwargs,
            ),
            "models": self._models(cohort, lang),
            "quality": self.quality_summary(cohort),
        }
        self._cache[cache_key] = payload
        return payload

    def quality_summary(self, cohort: pd.DataFrame) -> dict:
        enriched = self.enriched
        adults = enriched[enriched["is_adult"]]
        with_rfh = adults[adults["rfh_npt"].notna()]
        confidence = cohort["medication_parse_confidence"].value_counts().to_dict()
        formula_checked = cohort["meld_na_formula_match"].notna().sum() if "meld_na_formula_match" in cohort else 0
        formula_mismatch = int((cohort["meld_na_formula_match"] == False).sum()) if "meld_na_formula_match" in cohort else 0
        return {
            "source_records": int(len(enriched)),
            "source_patients": int(enriched["patient_id"].nunique()),
            "excluded_age_ineligible": int((~enriched["is_adult"]).sum()),
            "under_18": int(enriched["age"].lt(self.config.adult_age).sum()),
            "missing_age": int(enriched["age"].isna().sum()),
            "missing_rfh_npt": int(adults["rfh_npt"].isna().sum()),
            "missing_medication_record": int(with_rfh["polypharmacy"].isna().sum()),
            "duplicate_records_removed": int(with_rfh["polypharmacy"].notna().sum() - len(cohort)),
            "medication_parse_confidence": {str(k): int(v) for k, v in confidence.items()},
            "manual_review_n": int(cohort["medication_parse_confidence"].ne("high").sum()),
            "meld_na_formula_checked": int(formula_checked),
            "meld_na_formula_mismatch": formula_mismatch,
            "missing_crp": int(cohort["crp"].isna().sum()),
            "missing_child_pugh": int(cohort["child_pugh"].isna().sum()),
            "missing_cci": int(cohort["cci"].isna().sum()),
            "missing_frailty": int(cohort["frailty"].isna().sum()),
            "child_pugh_grade_conflict": int(cohort["child_pugh_grade_conflict"].sum()),
            "red_marked_n": int(cohort["red_marked"].sum()),
            "cci_distribution": {str(k): int(v) for k, v in cohort["cci_group"].value_counts().sort_index().items()},
            "ascites_n": int(cohort["ascites"].sum()),
            "hepatic_encephalopathy_n": int(cohort["hepatic_encephalopathy"].sum()),
            "diabetes_n": int(cohort["diabetes"].sum()),
            "hypertension_n": int(cohort["hypertension"].sum()),
        }

    def _database(self, cohort: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
        e = self.enriched.copy()
        included = e["source_row"].isin(cohort["source_row"])
        reason = pd.Series("", index=e.index)
        reason[e["polypharmacy"].isna()] = "缺少出院带药记录"
        reason[e["rfh_npt"].isna()] = "RFH-NPT缺失"
        reason[~e["is_adult"]] = "未满18岁或年龄缺失"
        reason[included] = ""
        complete_mal = e[["high_malnutrition_risk", *MODEL_COLUMNS]].notna().all(axis=1) & included
        complete_frail = e[["frailty", *MODEL_COLUMNS]].notna().all(axis=1) & included
        columns: list[tuple[str, pd.Series, str]] = [
            ("患者编号", e["patient_id"], "姓名SHA-256哈希前8位，用于识别同一患者的重复住院"),
            ("原表行号", e["source_row"], "对应原始Excel“汇总表”的行号，可回查原始记录"),
            ("入院日期", e["admission_date"].dt.date, "原表入院时间"),
            ("年龄", e["age"], "岁；回归协变量"),
            ("性别（1=男，0=女）", e["sex"].map({"男": 1, "女": 0}).astype("Int64"), "回归协变量"),
            ("BMI", e["bmi"], "kg/m²；仅基线描述，不纳入回归（RFH-NPT已含相关条目）"),
            ("病因", e["etiology"], "仅基线描述，不纳入回归"),
            ("病因编码", e["etiology"].map(ETIOLOGY_CODES).astype("Int64"), "1病毒性 2酒精性 3自身免疫性 4胆汁淤积性 5其他 6混合 9未分类"),
            ("出院用药种数", e["medication_count"].astype("Int64"), "出院带药自由文本解析的不同药名数；无带药记录为空"),
            ("多重用药（1=≥5种，0=<5种）", _binary(e["polypharmacy"]), "核心暴露"),
            ("药物解析置信度", e["medication_parse_confidence"], "high/medium/low；medium、low需人工复核"),
            ("RFH-NPT评分", e["rfh_npt"], "原表"),
            ("高营养不良风险（1=RFH-NPT≥2，0=0~1分）", _binary(e["high_malnutrition_risk"]), "结局①"),
            ("Frailty评分", e["frailty_score"], "原表衰弱指数原始总分"),
            ("衰弱指数", e["frailty_index"].round(4), "Frailty评分/36"),
            ("衰弱状态（0=非衰弱，1=衰弱前期，2=衰弱）", e["frailty_status"].map({"非衰弱": 0, "衰弱前期": 1, "衰弱": 2}).astype("Int64"),
             "衰弱指数<0.07非衰弱；0.07~0.38衰弱前期；>0.38衰弱（界值同课题组GDF-15文稿）"),
            ("衰弱结局（1=衰弱前期或衰弱，0=非衰弱）", _binary(e["frailty"]), "结局②"),
            ("衰弱结局_剔除服药数量条目", _binary(e["frailty_no_med_item"]), "敏感性分析：(Frailty评分−第15项服药数量)/35≥0.07"),
            ("CCI", e["cci"].astype("Int64"), "Charlson合并症指数，由出院诊断抽取；不含肝病条目、未加年龄分；回归协变量"),
            ("CCI分组", e["cci_group"], "0 / 1 / 2 / ≥3"),
            *[(f"CCI_{label}（{weight}分）", _binary(e[key]), "1=出院诊断提示该条目") for key, label, weight in CCI_ITEMS],
            ("CCI依据", e["cci_evidence"], "命中的CCI条目及分值，便于人工复核"),
            ("Child-Pugh评分", e["child_pugh_score"].astype("Int64"), "肝性脑病、腹水、胆红素、白蛋白、INR五项计分之和；缺项时用原表CTP评分"),
            ("Child-Pugh分级", e["child_pugh"], "A=5~6分，B=7~9分，C=10~15分；回归协变量（以A级为参照）"),
            ("Child-Pugh分级编码（1=A，2=B，3=C）", e["child_pugh"].map({"A": 1, "B": 2, "C": 3}).astype("Int64"), "SPSS中作分类变量，A级为参照"),
            ("原表CTP分级与重算不一致（1=是）", e["child_pugh_grade_conflict"].astype(int), "以重算结果为准，建议复核"),
            ("CRP", e["crp"], "原表CRP；“<0.1”等按检测下限计"),
            ("log2(CRP)", e["crp_log2"].round(4), "回归协变量，OR表示CRP每升高1倍"),
            ("MELD-Na", e["meld_na"], "仅描述"),
            ("腹水（1=有）", _binary(e["ascites"]), "仅描述，不纳入回归"),
            ("肝性脑病（1=有）", _binary(e["hepatic_encephalopathy"]), "仅描述"),
            ("糖尿病（1=有）", _binary(e["diabetes"]), "仅描述（已计入CCI）"),
            ("高血压（1=有）", _binary(e["hypertension"]), "仅描述"),
            ("红色标记（1=肝癌/非肝硬化）", e["red_marked"].astype(int), "原表姓名单元格红色字体或红色填充"),
            ("纳入分析（1=是）", included.astype(int), "成年、RFH-NPT非缺失、有出院带药记录"),
            ("排除原因", reason, ""),
            ("营养模型完整病例（1=是）", complete_mal.astype(int), "模型5（主模型）所用样本"),
            ("衰弱模型完整病例（1=是）", complete_frail.astype(int), "模型5（主模型）所用样本"),
        ]
        database = pd.DataFrame({name: series.values for name, series, _ in columns})
        dictionary = pd.DataFrame([{"变量": name, "说明": note} for name, _, note in columns])
        return database, dictionary

    def _regression_frame(self, models: dict, key: str) -> pd.DataFrame:
        rows = []
        for outcome, result in models.items():
            for row in result[key]:
                rows.append({"结局": result["outcome_label"], **row})
        return pd.DataFrame(rows)

    def export_outputs(self) -> None:
        output_dir = self.config.output_dir
        output_dir.mkdir(parents=True, exist_ok=True)
        for strategy in ("first", "latest", "all"):
            payload = self.build(strategy, lang="zh")
            with (output_dir / f"dashboard_{strategy}.json").open("w", encoding="utf-8") as handle:
                json.dump(payload, handle, ensure_ascii=False, indent=2)

        cohort = select_analysis_cohort(self.enriched, "all", self.config)
        anonymous_columns = [
            "patient_id", "source_row", "sex", "age", "bmi", "rfh_npt", "high_malnutrition_risk",
            "frailty_score", "frailty_index", "frailty_status", "frailty", "frailty_no_med_item",
            "medication_count", "polypharmacy", "medication_names", "medication_parse_confidence",
            "medication_review_reason", "etiology", "cci", "child_pugh_score", "child_pugh", "crp", "crp_log2",
            "meld_na", "albumin_g_l", "hemoglobin", "length_of_stay", "admission_date",
            "ascites", "varices", "hepatic_encephalopathy", "infection",
            "diabetes", "hypertension", "coronary_heart_disease", "red_marked",
        ]
        cohort[anonymous_columns].to_csv(output_dir / "analysis_cohort_anonymized.csv", index=False, encoding="utf-8-sig")
        review_columns = [
            "patient_id", "source_row", "discharge_medications", "medication_count",
            "medication_names", "medication_parse_confidence", "medication_review_reason",
        ]
        cohort.loc[cohort["medication_parse_confidence"].ne("high"), review_columns].to_csv(
            output_dir / "medication_manual_review.csv", index=False, encoding="utf-8-sig"
        )
        comorbidity_columns = [
            "patient_id", "source_row", "diagnosis", "cci", "cci_evidence",
            *[key for key, _, _ in CCI_ITEMS],
            "ascites", "varices", "hepatic_encephalopathy", "infection",
            "diabetes", "hypertension", "coronary_heart_disease",
        ]
        cohort[comorbidity_columns].to_csv(output_dir / "comorbidity_extraction.csv", index=False, encoding="utf-8-sig")

        payload = self.build("all", lang="zh")
        for name in ("polypharmacy", "malnutrition", "frailty"):
            pd.DataFrame(payload[f"{name}_table"]).to_csv(
                output_dir / f"table_{name}.csv", index=False, encoding="utf-8-sig"
            )
        models = payload["models"]
        regression = pd.concat(
            [self._regression_frame(models, "nested"), self._regression_frame(models, "sensitivity")], ignore_index=True,
        )
        regression.to_csv(output_dir / "logistic_regression.csv", index=False, encoding="utf-8-sig")
        full_terms = self._regression_frame(models, "full_terms")
        full_terms.to_csv(output_dir / "logistic_full_model.csv", index=False, encoding="utf-8-sig")

        database, dictionary = self._database(cohort)
        with pd.ExcelWriter(output_dir / "整理后数据库.xlsx", engine="openpyxl") as writer:
            sheets = {
                "分析数据库": database,
                "变量说明": dictionary,
                "回归结果_多重用药OR": regression,
                "回归结果_主模型全部变量": full_terms,
            }
            for sheet_name, frame in sheets.items():
                frame.to_excel(writer, sheet_name=sheet_name, index=False)
                sheet = writer.sheets[sheet_name]
                sheet.freeze_panes = "C2" if sheet_name == "分析数据库" else "A2"
                for idx, column in enumerate(frame.columns, start=1):
                    width = max(len(str(column)), *(len(str(v)) for v in frame[column].head(200))) if len(frame) else len(str(column))
                    sheet.column_dimensions[sheet.cell(1, idx).column_letter].width = min(max(8, width * 1.6), 60)

        self._write_report(payload, output_dir)

    def _write_report(self, payload: dict, output_dir) -> None:
        summary, quality, models = payload["summary"], payload["quality"], payload["models"]

        def fmt(row: dict) -> str:
            return f"OR={row['or']}，95%CI {row['ci_low']}–{row['ci_high']}，P={row['p_value']}（n={row['n']}，事件{row['events']}）"

        lines = [
            "# 主分析摘要",
            "",
            "分析单元：每条住院记录均作为独立分析个体（全部住院记录口径）。",
            "",
            "## 样本",
            "",
            f"- 原始记录 {quality['source_records']} 条（{quality['source_patients']} 位患者）；"
            f"排除未满18岁/年龄缺失 {quality['excluded_age_ineligible']} 条、RFH-NPT缺失 {quality['missing_rfh_npt']} 条、"
            f"缺少出院带药记录 {quality['missing_medication_record']} 条。",
            f"- 纳入 {summary['n']} 条住院记录（{summary['unique_patients']} 位患者）。",
            f"- 多重用药（≥{self.config.polypharmacy_threshold}种）：{summary['polypharmacy_n']}例（{summary['polypharmacy_pct']}%）。",
            f"- 高营养不良风险（RFH-NPT≥{self.config.malnutrition_threshold}）：{summary['malnutrition_n']}例（{summary['malnutrition_pct']}%）。",
            f"- 衰弱（衰弱指数≥{self.config.frailty_prefrail_cutoff}，含衰弱前期）：{summary['frailty_n']}/{summary['frailty_available_n']}例（{summary['frailty_pct']}%）。",
            f"- Child-Pugh A/B/C：{summary['child_pugh']['A']}/{summary['child_pugh']['B']}/{summary['child_pugh']['C']}；"
            f"CCI中位数 {summary['cci_median']}；CRP有记录 {summary['crp_available_n']} 例（缺失 {quality['missing_crp']} 例）。",
            "",
            "## 模型设定",
            "",
            "- 主模型（模型5）：多重用药 + 年龄 + 性别 + CCI + Child-Pugh分级（A为参照）+ log2(CRP)。",
            "- BMI、腹水与RFH-NPT条目重叠，不纳入；病因仅在基线表描述，不纳入。",
            "- 模型1~5在同一完整病例样本上拟合，OR变化只反映逐步调整的影响。",
            "",
        ]
        for result in models.values():
            lines.extend([f"## 结局：{result['outcome_label']}", ""])
            lines.extend(f"- {row['model']}：{fmt(row)}" for row in result["nested"])
            lines.extend(f"- {row['model']}：{fmt(row)}" for row in result["sensitivity"])
            lines.append("")
        lines.extend([
            "## 解读提示",
            "",
            f"- CRP缺失 {quality['missing_crp']} 例，完整病例仅为CRP有记录的子样本；有CRP者Child-Pugh B/C级比例和营养不良风险更高，"
            "并非随机缺失。多重插补结果利用了全部病例，应与完整病例结果并列报告。",
            f"- 衰弱指数包含“15服药数量”与“16合并症”条目，与暴露和CCI存在部分重叠；已用剔除服药条目的衰弱指数做敏感性分析。",
            f"- 红色标记（肝癌/非肝硬化）记录 {quality['red_marked_n']} 条仍在主分析中，敏感性分析已将其排除。",
            f"- 原表CTP分级与五项重算结果不一致 {quality['child_pugh_grade_conflict']} 条，以重算结果为准。",
            "- CCI由出院诊断文本按关键词抽取，见 comorbidity_extraction.csv 与 整理后数据库.xlsx 的“CCI依据”列，论文定稿前应人工复核。",
            "- 本分析为观察性研究，结果表示关联而非因果。药物自由文本的中低置信度记录应人工复核。",
        ])
        (output_dir / "主分析摘要.md").write_text("\n".join(lines), encoding="utf-8")
