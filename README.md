# 肝硬化患者多重用药与营养不良风险分析

本项目读取 `2022.10.14.营养评分数据统计.xlsx` 的“汇总表”，复现参考论文的主要分析结构，结局为高营养不良风险与衰弱。

## 分析口径

- 多重用药：出院带药中不同药物种类 `≥5`；无出院带药记录视为暴露缺失。
- 结局①高营养不良风险：`RFH-NPT≥2` 记为1，0~1分记为0。
- 结局②衰弱：衰弱指数（Frailty评分/36）`≥0.07`，即衰弱前期与衰弱合并记为1，非衰弱记为0。
- 肝硬化严重程度：Child-Pugh 分级（A/B/C），由五项CTP计分重算。
- 基础慢病负荷：Charlson 合并症指数（CCI），由出院诊断抽取，不含肝病条目、不加年龄分。
- 慢性炎症：CRP，以 log2(CRP) 进入模型。
- 主模型（模型5）：多重用药 + 年龄 + 性别 + CCI + Child-Pugh分级 + log2(CRP)。BMI、腹水与RFH-NPT条目重叠，病因仅作基线描述，均不纳入回归。
- 模型1~5在同一完整病例样本上逐步调整；敏感性分析包括CRP多重插补、不调整CRP、排除红色标记记录（肝癌/非肝硬化）以及剔除“服药数量”条目的衰弱指数。
- 主分析单元：全部住院记录（每行独立）；前端可切换首次或末次记录。
- 连续变量报告中位数（四分位距），采用 Mann-Whitney U 检验；分类变量报告 n（%），采用卡方或 Fisher 精确检验。

药物数量来自自由文本自动解析，CCI 来自出院诊断关键词抽取。`outputs/medication_manual_review.csv` 与 `outputs/comorbidity_extraction.csv` 应在论文定稿前人工复核。项目没有对姓名进行前端展示，导出的分析数据使用不可逆哈希患者编号。

当前数据缺少统一、可靠的末次随访日期，因此未把 Kaplan-Meier/Cox 生存分析作为主结果。仅有死亡日期不足以正确处理存活者的删失时间。

## 目录

```text
src/
  analysis/       统计检验、基线表、Logistic 回归
  data/           Excel 读取、队列构建、药物解析
  services/       分析编排及文件导出
  app.py          Flask 路由
static/           前端样式与原生 SVG 图表
templates/        页面模板
scripts/          离线分析入口
tests/            自动化测试
outputs/          自动生成的匿名化结果
run.py            Web 启动入口
```

## 运行

```powershell
python -m pip install -r requirements.txt
python scripts/run_analysis.py
python run.py
```

浏览器访问 `http://127.0.0.1:5000`。

## 输出

- `整理后数据库.xlsx`：全部1208条记录的整理后数据库（0/1编码、纳入/排除标记、完整病例标记），含变量说明与回归结果页，可直接导入SPSS。
- `analysis_cohort_anonymized.csv`：匿名化主分析队列。
- `medication_manual_review.csv`：需人工核对的出院带药解析。
- `comorbidity_extraction.csv`：CCI 各条目抽取结果及依据。
- `table_polypharmacy.csv` / `table_malnutrition.csv` / `table_frailty.csv`：按多重用药、营养风险、衰弱分组的论文式表格。
- `logistic_regression.csv`：两个结局的模型1~5及敏感性分析中多重用药的OR。
- `logistic_full_model.csv`：主模型（模型5）全部变量的OR。
- `dashboard_first/latest/all.json`：三种分析单元口径的完整前端数据。
- `主分析摘要.md`：可直接核对的中文结果与统计解释。
- `共病中介分析结果.md` / `mediation_results.csv`：共病（CCI）中介分析（`python scripts/run_mediation.py`），说明见 `docs/共病中介分析说明.md`。
