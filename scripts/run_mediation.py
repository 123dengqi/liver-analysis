"""共病（CCI）中介分析：输出 outputs/mediation_results.csv 与 outputs/共病中介分析结果.md。

用法：python scripts/run_mediation.py [--boot 1000]
"""
from pathlib import Path
import argparse
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from src.analysis.mediation import MediationSpec, run_mediation  # noqa: E402
from src.config import CONFIG  # noqa: E402
from src.data.cohort import enrich_registry, select_analysis_cohort  # noqa: E402
from src.data.loader import load_registry  # noqa: E402

FULL = ("age", "sex_male", "child_pugh", "crp_log2")
NO_CRP = ("age", "sex_male", "child_pugh")
OUTCOME_LABELS = {
    "high_malnutrition_risk": "高营养不良风险",
    "frailty": "衰弱",
    "frailty_core": "衰弱（剔除服药数量、合并症条目）",
}


def specs() -> list[MediationSpec]:
    out = []
    for outcome in ("high_malnutrition_risk", "frailty"):
        o = OUTCOME_LABELS[outcome]
        out += [
            MediationSpec(f"A1_{outcome}", f"A1 多重用药→共病(CCI≥1)→{o}", "polypharmacy", "comorbidity_any", outcome, FULL),
            MediationSpec(f"A2_{outcome}", f"A2 多重用药→CCI(连续)→{o}", "polypharmacy", "comorbidity_cci", outcome, FULL, "continuous"),
            MediationSpec(f"A3_{outcome}", f"A3 同A1，不调整CRP（扩大样本）→{o}", "polypharmacy", "comorbidity_any", outcome, NO_CRP),
            MediationSpec(f"B1_{outcome}", f"B1 共病(CCI≥1)→多重用药→{o}", "comorbidity_any", "polypharmacy", outcome, FULL),
            MediationSpec(f"B2_{outcome}", f"B2 同B1，不调整CRP（扩大样本）→{o}", "comorbidity_any", "polypharmacy", outcome, NO_CRP),
        ]
    o = OUTCOME_LABELS["frailty_core"]
    out += [
        MediationSpec("A4_frailty_core", f"A4 多重用药→共病(CCI≥1)→{o}", "polypharmacy", "comorbidity_any", "frailty_core", FULL),
        MediationSpec("B3_frailty_core", f"B3 共病(CCI≥1)→多重用药→{o}", "comorbidity_any", "polypharmacy", "frailty_core", FULL),
    ]
    return out


def _p(value: float, n_boot: int) -> str:
    if value is None or np.isnan(value):
        return "—"
    return f"<{1 / n_boot:.3f}" if value == 0 else f"{value:.3f}"


def _pp(value: float) -> str:
    return "<0.001" if value < 0.001 else f"{value:.3f}"


def _rd(r: dict, k: str) -> str:
    return f"{r[k] * 100:.2f} ({r[k + '_ci_low'] * 100:.2f}, {r[k + '_ci_high'] * 100:.2f})"


def _or(r: dict, k: str) -> str:
    return f"{r[k]:.2f} ({r[k + '_ci_low']:.2f}–{r[k + '_ci_high']:.2f})"


def write_report(results: list[dict], n_boot: int, path: Path) -> None:
    lines = [
        "# 共病（CCI）中介分析结果",
        "",
        f"方法：反事实框架中介分析（g-formula，等价于 R `mediation` 包的 ACME/ADE），患者层面整群 bootstrap {n_boot} 次，"
        "百分位法 95%CI。中介模型：二分类共病用 logistic、连续 CCI 用线性回归；结局模型为 logistic，纳入暴露×中介交互项。"
        "效应以风险差（百分点）表示，并给出边际 OR。比例中介 = 间接效应 / 总效应，仅在总效应显著时解释。",
        "",
        "协变量：年龄、性别、Child-Pugh 分级、log2(CRP)（A3/B2 不调整 CRP 以扩大样本）。分析单元：全部住院记录。",
        "",
        "## 路径系数（a：暴露→中介；b：中介→结局，调整暴露与协变量）",
        "",
        "| 模型 | n（患者） | 事件 | a 路径 | P | b 路径 OR | P | 交互 P |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for r in results:
        if r.get("status") != "ok":
            lines.append(f"| {r['label']} | {r['n']} | — | 模型未收敛 | | | | |")
            continue
        lines.append(
            f"| {r['label']} | {r['n']}（{r['patients']}） | {r['events']} | {r['a_scale']} {r['a_path']:.2f} "
            f"({r['a_ci_low']:.2f}–{r['a_ci_high']:.2f}) | {_pp(r['a_p'])} | {r['b_path_or']:.2f} "
            f"({r['b_ci_low']:.2f}–{r['b_ci_high']:.2f}) | {_pp(r['b_p'])} | {_pp(r['interaction_p'])} |"
        )
    lines += [
        "",
        "## 效应分解（风险差，百分点，95%CI）",
        "",
        "| 模型 | 总效应 | P | 直接效应(NDE/ADE) | P | 间接效应(NIE/ACME) | P | 比例中介 |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for r in results:
        if r.get("status") != "ok":
            continue
        pm = f"{r['pm'] * 100:.1f}% ({r['pm_ci_low'] * 100:.1f}%, {r['pm_ci_high'] * 100:.1f}%)"
        lines.append(
            f"| {r['label']} | {_rd(r, 'te')} | {_p(r['te_p'], n_boot)} | {_rd(r, 'nde')} | {_p(r['nde_p'], n_boot)} "
            f"| {_rd(r, 'nie')} | {_p(r['nie_p'], n_boot)} | {pm} |"
        )
    lines += [
        "",
        "## 效应分解（边际 OR，95%CI）",
        "",
        "| 模型 | 总效应 OR | 直接效应 OR | 间接效应 OR |",
        "|---|---|---|---|",
    ]
    for r in results:
        if r.get("status") == "ok":
            lines.append(f"| {r['label']} | {_or(r, 'or_te')} | {_or(r, 'or_nde')} | {_or(r, 'or_nie')} |")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--boot", type=int, default=1000)
    args = parser.parse_args()

    enriched = enrich_registry(load_registry(CONFIG.data_file, CONFIG.sheet_name), CONFIG)
    cohort = select_analysis_cohort(enriched, CONFIG.default_strategy, CONFIG)
    results = []
    for spec in specs():
        start = time.time()
        r = run_mediation(cohort, spec, n_boot=args.boot, seed=CONFIG.random_seed)
        results.append(r)
        print(f"{spec.label}: n={r['n']}  NIE={r.get('nie', float('nan')) * 100:.2f}pp  "
              f"PM={r.get('pm', float('nan')) * 100:.1f}%  ({time.time() - start:.0f}s)")
    out = CONFIG.output_dir
    pd.DataFrame(results).to_csv(out / "mediation_results.csv", index=False, encoding="utf-8-sig")
    write_report(results, args.boot, out / "共病中介分析结果.md")
    print(f"已输出 {out / 'mediation_results.csv'} 与 {out / '共病中介分析结果.md'}")


if __name__ == "__main__":
    main()
