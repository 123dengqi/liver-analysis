const I18N = {
  zh: {
    page_title: "肝硬化多重用药与营养不良分析",
    skip_link: "跳到主要内容",
    brand_title: "肝硬化临床分析",
    brand_subtitle: "多重用药、营养不良风险与衰弱",
    nav_label: "页面导航",
    tab_overview: "研究概览",
    tab_comparison: "分组比较",
    tab_model: "回归模型",
    tab_quality: "数据质量",
    tab_mediation: "中介分析",
    table_4: "表 4",
    mediation_title: "共病（CCI）的中介作用",
    mediation_unit_note: "基于全部住院记录预先计算，不随“分析单元”切换。",
    mediation_primary: "主分析（A1）间接效应",
    mediation_conclusion_title: "结论",
    mediation_conclusion: "多重用药与共病无关联（a 路径不显著），经共病的间接效应接近 0，共病的中介作用不成立；共病更适合作为混杂因素调整。反向路径（共病→多重用药→结局）同样不成立。",
    mediation_method: "方法：反事实框架中介分析（g-formula，对应 R mediation 包 ACME/ADE），结局模型含暴露×中介交互项，调整年龄、性别、Child-Pugh、log2(CRP)；以患者为单位 bootstrap 1000 次，百分位法 95%CI。效应为风险差（百分点）。",
    mediation_paths_title: "路径系数（a：暴露→中介；b：中介→结局）",
    mediation_missing: "中介分析结果尚未生成。",
    dl_mediation: "中介分析结果",
    med_col_model: "模型",
    med_col_n: "n（患者）",
    med_col_te: "总效应",
    med_col_nde: "直接效应",
    med_col_nie: "间接效应",
    med_col_pm: "中介比例",
    med_col_a: "a 路径",
    med_col_b: "b 路径 OR",
    med_col_int: "交互 P",
    med_pp: "百分点",
    med_poly: "多重用药",
    med_comorb: "共病 CCI≥1",
    med_cci: "CCI（连续）",
    med_out_high_malnutrition_risk: "高营养不良风险",
    med_out_frailty: "衰弱",
    med_out_frailty_core: "衰弱（剔除服药、合并症条目）",
    med_no_crp: "，不调整CRP",
    med_diagram_note: "效应为风险差（百分点），95%CI",
    strategy_label: "分析单元",
    strategy_first: "首次住院记录",
    strategy_latest: "末次住院记录",
    strategy_all: "全部住院记录（每行独立）",
    strategy_feedback_default: "正在载入分析结果...",
    retry: "重新载入",
    eyebrow_study: "回顾性队列分析",
    headline: "多重用药与高营养不良风险及衰弱的关系",
    definitions_loading: "正在载入分析口径...",
    status_ready: "数据就绪",
    status_error: "连接异常",
    figure_1: "图 1",
    figure_1_title: "不同年龄组的用药、营养风险与衰弱",
    chart_medications: "用药数量",
    chart_polypharmacy: "多重用药率",
    chart_malnutrition: "高营养不良风险率",
    chart_frailty: "衰弱率",
    cohort_flow_eyebrow: "样本流程",
    cohort_flow_title: "队列构建与完整性",
    table_2: "表 2",
    table_2_title: "按多重用药、营养风险及衰弱分组的临床特征",
    grouping_label: "分组方式",
    segment_polypharmacy: "按多重用药分组",
    segment_malnutrition: "按营养风险分组",
    segment_frailty: "按衰弱分组",
    search_label: "筛选指标",
    search_placeholder: "例如：Child-Pugh",
    table_empty: "没有匹配的指标，请调整筛选词。",
    table_note: "连续变量为中位数（四分位距），分类变量为 n（%）。连续变量采用 Mann-Whitney U 检验，分类变量采用卡方或 Fisher 精确检验；多分类变量（CCI分组、Child-Pugh分级、病因）的P值为整体检验，标在首行。",
    table_3: "表 3",
    table_3_title: "多重用药与结局的 Logistic 回归",
    model_title: "Logistic 回归 · {outcome}",
    outcome_label: "结局",
    segment_outcome_malnutrition: "结局：高营养不良风险",
    segment_outcome_frailty: "结局：衰弱",
    primary_estimate: "主要效应估计（模型5）",
    model_explanation_title: "模型说明",
    model_explanation: "模型1~5在同一完整病例样本上逐步调整年龄、性别、CCI、Child-Pugh分级和CRP。BMI、腹水与RFH-NPT条目重叠，病因可能与评分条目混杂，均不纳入回归。",
    full_model_title: "主模型（模型5）全部变量",
    model_col_events: "事件数",
    quality_eyebrow: "数据审计",
    quality_title: "数据质量与可复核输出",
    downloads_title: "分析文件",
    downloads_note: "输出均不包含姓名，使用哈希化患者编号和原表行号。",
    dl_database: "整理后数据库",
    dl_cohort: "分析数据",
    dl_review: "药物复核表",
    dl_poly: "多重用药表",
    dl_mal: "营养风险表",
    dl_frailty: "衰弱分组表",
    dl_logistic: "回归结果",
    dl_full_model: "主模型全部变量",
    dl_comorbidity: "CCI抽取表",
    warning_summary: "解释边界与使用提示",
    warning_body: "本研究为回顾性观察性分析，回归结果表示关联而非因果。药物数量由出院带药自由文本自动解析，CCI由出院诊断关键词抽取，论文定稿前均应人工核对。CRP缺失较多，完整病例结果应与多重插补结果并列报告。",
    loading: "正在更新统计结果",
    severity_prefix: "肝硬化严重程度：",
    metric_sample: "分析样本",
    metric_polypharmacy: "多重用药",
    metric_malnutrition: "高营养不良风险",
    metric_frailty: "衰弱",
    metric_med_count: "用药数量",
    patients: "位患者",
    cases: "例",
    median_types: "中位种数",
    median_score: "中位评分",
    figure_note: "当前口径：{strategy}",
    model_note: "调整因素：{adjustment} · {variance}",
    loading_strategy: "正在载入“{strategy}”结果...",
    updated: "已更新：{strategy} · {n} 条分析记录",
    load_error: "无法载入统计结果",
    retry_hint: "，请检查服务状态后重试。",
    flow_source: "原始住院记录 · {patients} 位患者",
    flow_age: "排除年龄不合格记录 · 未满18岁 {under18}，年龄缺失 {missing}",
    flow_rfh: "排除RFH-NPT缺失记录",
    flow_med: "排除缺少出院带药记录",
    flow_included: "纳入分析 · 主模型完整病例：营养 {n} / 衰弱 {frail}",
    table_feature: "特征",
    table_overall: "总体",
    table_p: "P值",
    table_caption: "临床特征分组比较",
    model_col_model: "模型",
    model_col_term: "变量",
    model_col_or: "OR",
    model_col_ci: "95% CI",
    model_col_p: "P值",
    model_unavailable: "模型不可用",
    complete_case: "模型1~5完整病例 n={n}，事件 {events} 例。",
    forest_unavailable: "模型未能收敛，请检查数据完整性。",
    forest_axis: "多重用药的优势比（对数刻度）",
    forest_aria: "多变量Logistic回归森林图",
    chart_aria: "年龄分组柱状图",
    chart_unit_types: "种",
    quality_source: "原始记录数",
    quality_patients: "唯一患者数",
    quality_duplicates: "当前口径去除的重复记录",
    quality_missing_med: "缺少出院带药记录（已排除）",
    quality_missing_crp: "分析队列CRP缺失",
    quality_missing_child_pugh: "分析队列Child-Pugh缺失",
    quality_missing_cci: "分析队列CCI缺失（无出院诊断）",
    quality_missing_frailty: "分析队列Frailty评分缺失",
    quality_cp_conflict: "原表CTP分级与重算不一致",
    quality_red_marked: "红色标记记录（肝癌/非肝硬化）",
    quality_manual_review: "药物文本需人工复核",
    quality_conf_high: "药物解析高置信度",
    quality_conf_medium: "药物解析中置信度",
    quality_conf_low: "药物解析低置信度",
    quality_meld_mismatch: "MELD-Na公式不一致 · 已核验 {n} 条",
    quality_cci: "CCI {group}分",
  },
  en: {
    page_title: "Cirrhosis Polypharmacy & Malnutrition Analysis",
    skip_link: "Skip to main content",
    brand_title: "Cirrhosis Clinical Analysis",
    brand_subtitle: "Polypharmacy, Malnutrition Risk & Frailty",
    nav_label: "Page navigation",
    tab_overview: "Overview",
    tab_comparison: "Comparison",
    tab_model: "Regression",
    tab_quality: "Data Quality",
    tab_mediation: "Mediation",
    table_4: "Table 4",
    mediation_title: "Comorbidity (CCI) as a mediator",
    mediation_unit_note: "Precomputed on all admissions; not affected by the analysis-unit selector.",
    mediation_primary: "Primary analysis (A1) indirect effect",
    mediation_conclusion_title: "Conclusion",
    mediation_conclusion: "Polypharmacy was not associated with comorbidity (a path not significant); the indirect effect through comorbidity was close to zero, so mediation was not supported. Comorbidity is better treated as a confounder. The reverse path (comorbidity → polypharmacy → outcome) was not supported either.",
    mediation_method: "Method: counterfactual mediation analysis (g-formula, equivalent to ACME/ADE in the R mediation package) with an exposure × mediator interaction, adjusted for age, sex, Child-Pugh class and log2(CRP); patient-level cluster bootstrap (1000 resamples), percentile 95% CI. Effects are risk differences (percentage points).",
    mediation_paths_title: "Path coefficients (a: exposure → mediator; b: mediator → outcome)",
    mediation_missing: "Mediation results have not been generated.",
    dl_mediation: "Mediation results",
    med_col_model: "Model",
    med_col_n: "n (patients)",
    med_col_te: "Total effect",
    med_col_nde: "Direct effect",
    med_col_nie: "Indirect effect",
    med_col_pm: "Prop. mediated",
    med_col_a: "a path",
    med_col_b: "b path OR",
    med_col_int: "Interaction P",
    med_pp: "pp",
    med_poly: "Polypharmacy",
    med_comorb: "Comorbidity CCI≥1",
    med_cci: "CCI (continuous)",
    med_out_high_malnutrition_risk: "High malnutrition risk",
    med_out_frailty: "Frailty",
    med_out_frailty_core: "Frailty (excl. medication & comorbidity items)",
    med_no_crp: ", without CRP",
    med_diagram_note: "Risk differences (percentage points), 95% CI",
    strategy_label: "Analysis unit",
    strategy_first: "First admission",
    strategy_latest: "Latest admission",
    strategy_all: "All admissions (row-independent)",
    strategy_feedback_default: "Loading analysis results...",
    retry: "Reload",
    eyebrow_study: "Retrospective cohort study",
    headline: "Polypharmacy, High Malnutrition Risk and Frailty",
    definitions_loading: "Loading analysis definitions...",
    status_ready: "Data ready",
    status_error: "Connection error",
    figure_1: "Figure 1",
    figure_1_title: "Medications, nutrition risk and frailty by age group",
    chart_medications: "Medication count",
    chart_polypharmacy: "Polypharmacy rate",
    chart_malnutrition: "High malnutrition risk rate",
    chart_frailty: "Frailty rate",
    cohort_flow_eyebrow: "Sample flow",
    cohort_flow_title: "Cohort construction and completeness",
    table_2: "Table 2",
    table_2_title: "Clinical characteristics by polypharmacy, nutrition risk and frailty",
    grouping_label: "Grouping",
    segment_polypharmacy: "By polypharmacy",
    segment_malnutrition: "By nutrition risk",
    segment_frailty: "By frailty",
    search_label: "Filter variables",
    search_placeholder: "e.g. Child-Pugh",
    table_empty: "No matching variables. Adjust your search.",
    table_note: "Continuous variables: median (IQR); categorical: n (%). Mann-Whitney U for continuous; chi-square or Fisher's exact for categorical. Multi-level variables (CCI group, Child-Pugh class, etiology) show one omnibus P value on the first row.",
    table_3: "Table 3",
    table_3_title: "Logistic regression of polypharmacy and outcomes",
    model_title: "Logistic regression · {outcome}",
    outcome_label: "Outcome",
    segment_outcome_malnutrition: "Outcome: high malnutrition risk",
    segment_outcome_frailty: "Outcome: frailty",
    primary_estimate: "Primary effect estimate (Model 5)",
    model_explanation_title: "Model notes",
    model_explanation: "Models 1–5 share one complete-case sample and add age, sex, CCI, Child-Pugh class and CRP stepwise. BMI and ascites overlap RFH-NPT items and etiology may be confounded with score items, so they are excluded.",
    full_model_title: "Primary model (Model 5): all terms",
    model_col_events: "Events",
    quality_eyebrow: "Data audit",
    quality_title: "Data quality and reproducible outputs",
    downloads_title: "Analysis files",
    downloads_note: "Outputs exclude patient names; hashed patient IDs and source row numbers are used.",
    dl_database: "Curated database",
    dl_cohort: "Analysis data",
    dl_review: "Medication review",
    dl_poly: "Polypharmacy table",
    dl_mal: "Nutrition risk table",
    dl_frailty: "Frailty table",
    dl_logistic: "Regression results",
    dl_full_model: "Primary model terms",
    dl_comorbidity: "CCI extraction",
    warning_summary: "Interpretation limits",
    warning_body: "This is a retrospective observational study; regression results indicate association, not causation. Medication counts are parsed from free text and CCI from diagnosis keywords; both should be verified before publication. CRP is often missing, so complete-case results should be reported alongside multiple imputation.",
    loading: "Updating statistics",
    severity_prefix: "Cirrhosis severity: ",
    metric_sample: "Analysis sample",
    metric_polypharmacy: "Polypharmacy",
    metric_malnutrition: "High malnutrition risk",
    metric_frailty: "Frailty",
    metric_med_count: "Medication count",
    patients: "patients",
    cases: "cases",
    median_types: "median types",
    median_score: "median score",
    figure_note: "Current unit: {strategy}",
    model_note: "Adjusted for: {adjustment} · {variance}",
    loading_strategy: "Loading “{strategy}” results...",
    updated: "Updated: {strategy} · {n} records",
    load_error: "Failed to load statistics",
    retry_hint: ". Check the service and try again.",
    flow_source: "Source admissions · {patients} patients",
    flow_age: "Excluded age-ineligible · under 18: {under18}, missing age: {missing}",
    flow_rfh: "Excluded missing RFH-NPT",
    flow_med: "Excluded missing discharge medication record",
    flow_included: "Included · primary-model complete cases: nutrition {n} / frailty {frail}",
    table_feature: "Variable",
    table_overall: "Overall",
    table_p: "P value",
    table_caption: "Clinical characteristics by group",
    model_col_model: "Model",
    model_col_term: "Term",
    model_col_or: "OR",
    model_col_ci: "95% CI",
    model_col_p: "P value",
    model_unavailable: "Model unavailable",
    complete_case: "Models 1–5 complete cases n={n}, events {events}.",
    forest_unavailable: "Model did not converge. Check data completeness.",
    forest_axis: "Odds ratio for polypharmacy (log scale)",
    forest_aria: "Multivariable logistic regression forest plot",
    chart_aria: "Age group bar chart",
    chart_unit_types: "types",
    quality_source: "Source records",
    quality_patients: "Unique patients",
    quality_duplicates: "Duplicate records removed (current unit)",
    quality_missing_med: "Missing discharge medication record (excluded)",
    quality_missing_crp: "Missing CRP in cohort",
    quality_missing_child_pugh: "Missing Child-Pugh in cohort",
    quality_missing_cci: "Missing CCI (no discharge diagnosis)",
    quality_missing_frailty: "Missing frailty score in cohort",
    quality_cp_conflict: "Recorded CTP class differs from recalculation",
    quality_red_marked: "Red-marked records (HCC/non-cirrhosis)",
    quality_manual_review: "Medications need manual review",
    quality_conf_high: "High-confidence medication parsing",
    quality_conf_medium: "Medium-confidence medication parsing",
    quality_conf_low: "Low-confidence medication parsing",
    quality_meld_mismatch: "MELD-Na formula mismatch · checked {n}",
    quality_cci: "CCI {group}",
  },
};

const state = {
  data: null,
  activeTable: "polypharmacy",
  activeOutcome: "malnutrition",
  mediationOutcome: "malnutrition",
  mediation: null,
  strategy: "all",
  lang: "zh",
  activeView: "overview",
  requestId: 0,
};

const tr = (key, vars = {}) => {
  let text = I18N[state.lang]?.[key] ?? I18N.zh[key] ?? key;
  Object.entries(vars).forEach(([name, value]) => {
    text = text.replace(`{${name}}`, value);
  });
  return text;
};

const pLabel = value => value === "NA" ? "P=NA" : value.startsWith("<") ? `P${value}` : `P=${value}`;

function applyStaticI18n() {
  document.documentElement.lang = state.lang === "zh" ? "zh-CN" : "en";
  document.title = tr("page_title");
  document.querySelectorAll("[data-i18n]").forEach(el => {
    el.textContent = tr(el.dataset.i18n);
  });
  document.querySelectorAll("[data-i18n-placeholder]").forEach(el => {
    el.placeholder = tr(el.dataset.i18nPlaceholder);
  });
  document.querySelectorAll("[data-i18n-aria]").forEach(el => {
    el.setAttribute("aria-label", tr(el.dataset.i18nAria));
  });
  document.querySelectorAll(".lang-btn").forEach(btn => {
    const active = btn.dataset.lang === state.lang;
    btn.classList.toggle("active", active);
    btn.setAttribute("aria-pressed", String(active));
  });
  const strategySelect = document.querySelector("#strategy");
  [...strategySelect.options].forEach(option => {
    const key = `strategy_${option.value}`;
    if (I18N[state.lang][key]) option.textContent = tr(key);
  });
}

async function loadDashboard(strategy) {
  const requestId = ++state.requestId;
  const strategySelect = document.querySelector("#strategy");
  const loading = document.querySelector("#loading");
  const feedback = document.querySelector("#feedback");
  const retry = document.querySelector("#retry");
  state.strategy = strategy;
  strategySelect.disabled = true;
  loading.classList.remove("hidden");
  feedback.classList.remove("error");
  retry.hidden = true;
  setFeedback(tr("loading_strategy", { strategy: strategySelect.options[strategySelect.selectedIndex].text }));
  try {
    const response = await fetch(`/api/dashboard?strategy=${strategy}&lang=${state.lang}`);
    if (!response.ok) throw new Error(tr("load_error"));
    const payload = await response.json();
    if (requestId !== state.requestId) return;
    state.data = payload;
    renderAll();
    setFeedback(tr("updated", { strategy: payload.meta.strategies[strategy], n: payload.summary.n }));
    updateUrl();
  } catch (error) {
    if (requestId !== state.requestId) return;
    feedback.classList.add("error");
    retry.hidden = false;
    setFeedback(`${error.message}${tr("retry_hint")}`);
    document.querySelector("#connection-status").classList.add("error");
    document.querySelector("#connection-status").innerHTML = `<span></span> ${tr("status_error")}`;
    return;
  } finally {
    if (requestId === state.requestId) {
      strategySelect.disabled = false;
      loading.classList.add("hidden");
    }
  }
}

function setFeedback(message) {
  document.querySelector("#strategy-feedback").textContent = message;
}

function updateUrl() {
  const url = new URL(window.location.href);
  url.searchParams.set("strategy", state.strategy);
  url.searchParams.set("lang", state.lang);
  url.hash = state.activeView;
  window.history.replaceState(null, "", url);
}

function setLanguage(lang) {
  state.lang = lang === "en" ? "en" : "zh";
  applyStaticI18n();
  loadDashboard(state.strategy);
  if (state.mediation) renderMediation();
}

function renderAll() {
  const { meta, summary, age_groups } = state.data;
  document.querySelector("#definitions").textContent =
    `${meta.polypharmacy_definition} · ${meta.malnutrition_definition} · ${meta.frailty_definition} · ${tr("severity_prefix")}${meta.severity_measure} · ${meta.analysis_unit_note}`;
  document.querySelector("#connection-status").classList.remove("error");
  document.querySelector("#connection-status").innerHTML = `<span></span> ${tr("status_ready")}`;
  const metrics = [
    [tr("metric_sample"), summary.n, `${summary.unique_patients} ${tr("patients")}`, ""],
    [tr("metric_polypharmacy"), `${summary.polypharmacy_pct}%`, `${summary.polypharmacy_n} ${tr("cases")}`, ""],
    [tr("metric_malnutrition"), `${summary.malnutrition_pct}%`, `${summary.malnutrition_n} ${tr("cases")}`, "amber"],
    [tr("metric_frailty"), `${summary.frailty_pct}%`, `${summary.frailty_n}/${summary.frailty_available_n} ${tr("cases")}`, "amber"],
    [tr("metric_med_count"), summary.medication_median, tr("median_types"), ""],
  ];
  document.querySelector("#metrics").innerHTML = metrics.map(([label, value, detail, cls]) =>
    `<article class="metric ${cls}"><span class="metric-label">${label}</span><strong class="metric-value">${value}</strong><span class="metric-detail">${detail}</span></article>`
  ).join("");
  document.querySelector("#figure-note").textContent = tr("figure_note", { strategy: meta.strategies[meta.strategy] });
  document.querySelector("#p-medications").textContent = pLabel(age_groups.p_values.medications);
  document.querySelector("#p-polypharmacy").textContent = pLabel(age_groups.p_values.polypharmacy);
  document.querySelector("#p-malnutrition").textContent = pLabel(age_groups.p_values.malnutrition);
  document.querySelector("#p-frailty").textContent = pLabel(age_groups.p_values.frailty);
  renderBarChart("chart-medications", age_groups.rows, "medication_median", tr("chart_unit_types"), false);
  renderBarChart("chart-polypharmacy", age_groups.rows, "polypharmacy_pct", "%", false);
  renderBarChart("chart-malnutrition", age_groups.rows, "malnutrition_pct", "%", true);
  renderBarChart("chart-frailty", age_groups.rows, "frailty_pct", "%", true);
  renderFlow();
  renderComparison();
  renderModel();
  renderQuality();
}

function renderBarChart(target, rows, key, suffix, alternate) {
  const width = 360, height = 235, left = 42, right = 12, top = 18, bottom = 40;
  const values = rows.map(row => Number(row[key] || 0));
  const maxValue = suffix === "%" ? 100 : Math.max(8, Math.ceil(Math.max(...values) / 2) * 2);
  const plotHeight = height - top - bottom;
  const plotWidth = width - left - right;
  const slot = plotWidth / rows.length;
  const grid = [0, .25, .5, .75, 1].map(ratio => {
    const y = top + plotHeight * (1 - ratio);
    return `<line class="grid" x1="${left}" y1="${y}" x2="${width-right}" y2="${y}"/><text class="axis-label" x="${left-7}" y="${y+4}" text-anchor="end">${Math.round(maxValue*ratio)}</text>`;
  }).join("");
  const bars = rows.map((row, index) => {
    const value = values[index];
    const barHeight = maxValue ? value / maxValue * plotHeight : 0;
    const x = left + index * slot + slot * .22;
    const y = top + plotHeight - barHeight;
    return `<rect class="bar ${alternate ? "alt" : ""}" x="${x}" y="${y}" width="${slot*.56}" height="${barHeight}" rx="2"><title>${row.age_group}: ${value}${suffix} (n=${row.n})</title></rect><text class="value-label" x="${x+slot*.28}" y="${Math.max(12,y-7)}" text-anchor="middle">${value}${suffix}</text><text class="axis-label" x="${x+slot*.28}" y="${height-16}" text-anchor="middle">${row.age_group}</text>`;
  }).join("");
  document.querySelector(`#${target}`).innerHTML = `<svg viewBox="0 0 ${width} ${height}" role="img" aria-label="${tr("chart_aria")}">${grid}${bars}</svg>`;
}

function renderFlow() {
  const q = state.data.quality, s = state.data.summary;
  const items = [
    [q.source_records, tr("flow_source", { patients: q.source_patients })],
    [q.excluded_age_ineligible, tr("flow_age", { under18: q.under_18, missing: q.missing_age })],
    [q.missing_rfh_npt, tr("flow_rfh")],
    [q.missing_medication_record, tr("flow_med")],
    [s.n, tr("flow_included", { n: s.complete_case_n, frail: s.frailty_complete_case_n })],
  ];
  document.querySelector("#cohort-flow").innerHTML = items.map(([value, label]) =>
    `<div class="flow-item"><strong>${value}</strong><span>${label}</span></div>`
  ).join("");
}

function renderComparison() {
  const sourceRows = state.data[`${state.activeTable}_table`];
  const query = document.querySelector("#table-search").value.trim().toLowerCase();
  const rows = sourceRows.filter(row => row.variable.toLowerCase().includes(query));
  const first = sourceRows[0];
  const table = document.querySelector("#comparison-table");
  const empty = document.querySelector("#table-empty");
  table.hidden = rows.length === 0;
  empty.hidden = rows.length !== 0;
  table.innerHTML = `<caption class="sr-only">${tr("table_caption")}</caption><thead><tr><th scope="col">${tr("table_feature")}</th><th scope="col">${tr("table_overall")}</th><th scope="col">${first.group0_label}</th><th scope="col">${first.group1_label}</th><th scope="col">${tr("table_p")}</th></tr></thead><tbody>${rows.map(row => `<tr><td>${row.variable}</td><td>${row.overall}</td><td>${row.group0}</td><td>${row.group1}</td><td class="${isSignificant(row.p_value) ? "significant" : ""}">${row.p_value}</td></tr>`).join("")}</tbody>`;
}

function isSignificant(p) { return Boolean(p) && (p.startsWith("<") || (!Number.isNaN(Number(p)) && Number(p) < .05)); }

function modelRows(rows, withModel, dividerAt = -1) {
  return rows.map((row, index) => `<tr class="${index === dividerAt ? "row-divider" : ""}">${withModel ? `<td>${row.model}</td>` : ""}<td>${row.term}</td><td>${row.or}</td><td>${row.ci_low}-${row.ci_high}</td><td class="${isSignificant(row.p_value) ? "significant" : ""}">${row.p_value}</td><td>${row.n}</td><td>${row.events}</td></tr>`).join("");
}

function renderModel() {
  const model = state.data.models[state.activeOutcome];
  const head = withModel => `<thead><tr>${withModel ? `<th>${tr("model_col_model")}</th>` : ""}<th>${tr("model_col_term")}</th><th>${tr("model_col_or")}</th><th>${tr("model_col_ci")}</th><th>${tr("model_col_p")}</th><th>n</th><th>${tr("model_col_events")}</th></tr></thead>`;
  const rows = [...model.nested, ...model.sensitivity];
  document.querySelector("#model-title").textContent = tr("model_title", { outcome: model.outcome_label });
  document.querySelector("#model-table").innerHTML = `${head(true)}<tbody>${modelRows(rows, true, model.nested.length)}</tbody>`;
  document.querySelector("#full-model-table").innerHTML = `${head(false)}<tbody>${modelRows(model.full_terms, false)}</tbody>`;
  const primary = model.primary;
  document.querySelector("#primary-estimate").innerHTML = primary
    ? `<span class="estimate">OR ${primary.or}</span><span class="estimate-ci">95% CI ${primary.ci_low}-${primary.ci_high} · ${pLabel(primary.p_value)}</span>`
    : `<span class="estimate">${tr("model_unavailable")}</span>`;
  document.querySelector("#complete-case-note").textContent = tr("complete_case", { n: model.primary_n, events: model.primary_events });
  document.querySelector("#model-note").textContent = tr("model_note", {
    adjustment: model.adjustment,
    variance: model.variance_estimator,
  });
  renderForest(rows.map(row => ({ ...row, term: row.model })));
}

function renderForest(rows) {
  const target = document.querySelector("#forest-plot");
  if (!rows.length) { target.textContent = tr("forest_unavailable"); return; }
  const width = 900, rowHeight = 40, top = 42, bottom = 45, left = 400, right = 130;
  const height = top + bottom + rows.length * rowHeight;
  const minLog = Math.log(.25), maxLog = Math.log(8);
  const x = value => left + (Math.log(Math.max(.25, Math.min(8, value))) - minLog) / (maxLog-minLog) * (width-left-right);
  const ticks = [.25,.5,1,2,4,8].map(tick => `<line class="grid" x1="${x(tick)}" y1="${top-10}" x2="${x(tick)}" y2="${height-bottom}"/><text x="${x(tick)}" y="${height-16}" text-anchor="middle">${tick}</text>`).join("");
  const marks = rows.map((row, i) => {
    const y = top + i*rowHeight + 14;
    return `<text x="4" y="${y+4}">${row.term}</text><line class="ci" x1="${x(row.ci_low)}" y1="${y}" x2="${x(row.ci_high)}" y2="${y}"/><line class="ci" x1="${x(row.ci_low)}" y1="${y-5}" x2="${x(row.ci_low)}" y2="${y+5}"/><line class="ci" x1="${x(row.ci_high)}" y1="${y-5}" x2="${x(row.ci_high)}" y2="${y+5}"/><circle class="point" cx="${x(row.or)}" cy="${y}" r="5"><title>OR ${row.or} (95% CI ${row.ci_low}-${row.ci_high})</title></circle><text x="${width-5}" y="${y+4}" text-anchor="end">${row.or} (${row.ci_low}-${row.ci_high})</text>`;
  }).join("");
  target.innerHTML = `<svg viewBox="0 0 ${width} ${height}" role="img" aria-label="${tr("forest_aria")}">${ticks}<line class="null" x1="${x(1)}" y1="${top-10}" x2="${x(1)}" y2="${height-bottom}"/>${marks}<text x="${(left+width-right)/2}" y="${height-1}" text-anchor="middle">${tr("forest_axis")}</text></svg>`;
}

function renderQuality() {
  const q = state.data.quality;
  const confidence = q.medication_parse_confidence;
  const items = [
    [q.source_records, tr("quality_source"), ""],
    [q.source_patients, tr("quality_patients"), ""],
    [q.duplicate_records_removed, tr("quality_duplicates"), ""],
    [q.missing_medication_record, tr("quality_missing_med"), q.missing_medication_record ? "warn" : ""],
    [q.missing_crp, tr("quality_missing_crp"), q.missing_crp ? "warn" : ""],
    [q.missing_child_pugh, tr("quality_missing_child_pugh"), q.missing_child_pugh ? "warn" : ""],
    [q.missing_cci, tr("quality_missing_cci"), q.missing_cci ? "warn" : ""],
    [q.missing_frailty, tr("quality_missing_frailty"), q.missing_frailty ? "warn" : ""],
    [q.child_pugh_grade_conflict, tr("quality_cp_conflict"), q.child_pugh_grade_conflict ? "warn" : ""],
    [q.red_marked_n, tr("quality_red_marked"), q.red_marked_n ? "warn" : ""],
    [q.manual_review_n, tr("quality_manual_review"), q.manual_review_n ? "warn" : ""],
    [confidence.high || 0, tr("quality_conf_high"), ""],
    [confidence.medium || 0, tr("quality_conf_medium"), confidence.medium ? "warn" : ""],
    [confidence.low || 0, tr("quality_conf_low"), confidence.low ? "warn" : ""],
    [q.meld_na_formula_mismatch, tr("quality_meld_mismatch", { n: q.meld_na_formula_checked }), q.meld_na_formula_mismatch ? "warn" : ""],
    ...Object.entries(q.cci_distribution || {}).map(([group, n]) => [n, tr("quality_cci", { group }), ""]),
  ];
  document.querySelector("#quality-grid").innerHTML = items.map(([value, label, cls]) =>
    `<div class="quality-item ${cls}"><strong>${value}</strong><span>${label}</span></div>`
  ).join("");
}

document.querySelectorAll(".tab").forEach(button => button.addEventListener("click", () => {
  activateView(button.dataset.target, true);
}));
function activateSegment(selector, button) {
  document.querySelectorAll(selector).forEach(el => {
    el.classList.remove("active");
    el.setAttribute("aria-selected", "false");
  });
  button.classList.add("active");
  button.setAttribute("aria-selected", "true");
}
document.querySelectorAll(".segment[data-table]").forEach(button => button.addEventListener("click", () => {
  activateSegment(".segment[data-table]", button);
  state.activeTable = button.dataset.table;
  renderComparison();
}));
document.querySelectorAll(".segment[data-outcome]").forEach(button => button.addEventListener("click", () => {
  activateSegment(".segment[data-outcome]", button);
  state.activeOutcome = button.dataset.outcome;
  if (state.data) renderModel();
}));
const MED_OUTCOMES = { malnutrition: ["high_malnutrition_risk"], frailty: ["frailty", "frailty_core"] };

async function loadMediation() {
  try {
    const response = await fetch("/api/mediation");
    if (!response.ok) throw new Error(String(response.status));
    state.mediation = (await response.json()).rows;
  } catch (error) {
    state.mediation = [];
  }
  renderMediation();
}

function medLabel(row) {
  const varName = name => name === "polypharmacy" ? tr("med_poly") : name === "comorbidity_cci" ? tr("med_cci") : tr("med_comorb");
  const code = row.key.split("_")[0];
  const noCrp = row.covariates.includes("crp_log2") ? "" : tr("med_no_crp");
  return `${code} ${varName(row.exposure)} → ${varName(row.mediator)} → ${tr(`med_out_${row.outcome}`)}${noCrp}`;
}

const fmtP = p => p === null || p === undefined ? "—" : p < .001 ? "<0.001" : Number(p).toFixed(3);
const pct = v => (v * 100).toFixed(2);
const rdCell = (row, k) => `${pct(row[k])} (${pct(row[`${k}_ci_low`])}, ${pct(row[`${k}_ci_high`])})<br><small>${pLabel(fmtP(row[`${k}_p`]))}</small>`;

function renderMediation() {
  const rows = (state.mediation || []).filter(row => row.status === "ok" && MED_OUTCOMES[state.mediationOutcome].includes(row.outcome));
  const empty = document.querySelector("#mediation-empty");
  empty.hidden = rows.length > 0;
  const effectHead = `<thead><tr><th>${tr("med_col_model")}</th><th>${tr("med_col_n")}</th><th>${tr("med_col_te")}</th><th>${tr("med_col_nde")}</th><th>${tr("med_col_nie")}</th><th>${tr("med_col_pm")}</th></tr></thead>`;
  document.querySelector("#mediation-table").innerHTML = rows.length ? `${effectHead}<tbody>${rows.map(row => `<tr>
    <td>${medLabel(row)}</td><td>${row.n} (${row.patients})</td>
    <td>${rdCell(row, "te")}</td><td>${rdCell(row, "nde")}</td><td class="${row.nie_p < .05 ? "significant" : ""}">${rdCell(row, "nie")}</td>
    <td>${(row.pm * 100).toFixed(1)}%</td></tr>`).join("")}</tbody>` : "";
  const pathHead = `<thead><tr><th>${tr("med_col_model")}</th><th>${tr("med_col_a")}</th><th>P</th><th>${tr("med_col_b")}</th><th>P</th><th>${tr("med_col_int")}</th></tr></thead>`;
  document.querySelector("#mediation-path-table").innerHTML = rows.length ? `${pathHead}<tbody>${rows.map(row => `<tr>
    <td>${medLabel(row)}</td>
    <td>${row.a_scale} ${row.a_path.toFixed(2)} (${row.a_ci_low.toFixed(2)}–${row.a_ci_high.toFixed(2)})</td><td>${fmtP(row.a_p)}</td>
    <td>${row.b_path_or.toFixed(2)} (${row.b_ci_low.toFixed(2)}–${row.b_ci_high.toFixed(2)})</td><td>${fmtP(row.b_p)}</td>
    <td>${fmtP(row.interaction_p)}</td></tr>`).join("")}</tbody>` : "";

  const primary = rows.find(row => row.key.startsWith("A1_"));
  document.querySelector("#mediation-primary").innerHTML = primary
    ? `<span class="estimate">${pct(primary.nie)} ${tr("med_pp")}</span><span class="estimate-ci">95% CI ${pct(primary.nie_ci_low)}, ${pct(primary.nie_ci_high)} · ${pLabel(fmtP(primary.nie_p))} · ${tr("med_col_pm")} ${(primary.pm * 100).toFixed(1)}%</span>`
    : "";
  renderMediationDiagram(primary);
}

function renderMediationDiagram(row) {
  const target = document.querySelector("#mediation-diagram");
  if (!row) { target.innerHTML = ""; return; }
  const box = (x, y, text) => `<rect x="${x - 110}" y="${y - 26}" width="220" height="52" rx="8" class="med-box"/><text x="${x}" y="${y + 5}" text-anchor="middle" class="med-box-text">${text}</text>`;
  const arrow = (x1, y1, x2, y2) => `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" class="med-arrow" marker-end="url(#med-head)"/>`;
  const ci = (lo, hi) => `${lo.toFixed(2)}–${hi.toFixed(2)}`;
  target.innerHTML = `<svg viewBox="0 0 900 330" role="img" aria-label="${tr("mediation_title")}">
    <defs><marker id="med-head" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" class="med-head"/></marker></defs>
    ${box(150, 250, tr("med_poly"))}${box(450, 70, tr("med_comorb"))}${box(750, 250, tr(`med_out_${row.outcome}`))}
    ${arrow(200, 222, 395, 100)}${arrow(505, 100, 700, 222)}${arrow(262, 250, 636, 250)}
    <text x="250" y="140" text-anchor="middle" class="med-label">a: OR ${row.a_path.toFixed(2)} (${ci(row.a_ci_low, row.a_ci_high)}), ${pLabel(fmtP(row.a_p))}</text>
    <text x="650" y="140" text-anchor="middle" class="med-label">b: OR ${row.b_path_or.toFixed(2)} (${ci(row.b_ci_low, row.b_ci_high)}), ${pLabel(fmtP(row.b_p))}</text>
    <text x="450" y="238" text-anchor="middle" class="med-label">${tr("med_col_nde")} ${pct(row.nde)} (${pct(row.nde_ci_low)}, ${pct(row.nde_ci_high)})</text>
    <text x="450" y="285" text-anchor="middle" class="med-label">${tr("med_col_nie")} ${pct(row.nie)} (${pct(row.nie_ci_low)}, ${pct(row.nie_ci_high)}) · ${tr("med_col_pm")} ${(row.pm * 100).toFixed(1)}%</text>
    <text x="450" y="318" text-anchor="middle" class="med-note">${tr("med_diagram_note")} · n=${row.n}</text>
  </svg>`;
}

document.querySelectorAll(".segment[data-med-outcome]").forEach(button => button.addEventListener("click", () => {
  activateSegment(".segment[data-med-outcome]", button);
  state.mediationOutcome = button.dataset.medOutcome;
  renderMediation();
}));
document.querySelectorAll(".lang-btn").forEach(button => button.addEventListener("click", () => {
  if (button.dataset.lang !== state.lang) setLanguage(button.dataset.lang);
}));
document.querySelector("#table-search").addEventListener("input", renderComparison);
document.querySelector("#strategy").addEventListener("change", event => loadDashboard(event.target.value));
document.querySelector("#retry").addEventListener("click", () => loadDashboard(state.strategy));

function activateView(target, focusTab = false) {
  const validTarget = ["overview", "comparison", "model", "mediation", "quality"].includes(target) ? target : "overview";
  state.activeView = validTarget;
  document.querySelectorAll(".tab").forEach(el => {
    const active = el.dataset.target === validTarget;
    el.classList.toggle("active", active);
    el.setAttribute("aria-selected", String(active));
    el.tabIndex = active ? 0 : -1;
    if (active && focusTab) el.focus();
  });
  document.querySelectorAll(".view").forEach(el => el.classList.toggle("active", el.id === validTarget));
  updateUrl();
}

document.querySelector(".tabs").addEventListener("keydown", event => {
  if (!["ArrowLeft", "ArrowRight", "Home", "End"].includes(event.key)) return;
  const tabs = [...document.querySelectorAll(".tab")];
  const current = tabs.findIndex(tab => tab.dataset.target === state.activeView);
  let next = current;
  if (event.key === "ArrowLeft") next = (current - 1 + tabs.length) % tabs.length;
  if (event.key === "ArrowRight") next = (current + 1) % tabs.length;
  if (event.key === "Home") next = 0;
  if (event.key === "End") next = tabs.length - 1;
  event.preventDefault();
  activateView(tabs[next].dataset.target, true);
});

const initialParams = new URLSearchParams(window.location.search);
const initialStrategy = ["first", "latest", "all"].includes(initialParams.get("strategy")) ? initialParams.get("strategy") : "all";
const initialLang = initialParams.get("lang") === "en" ? "en" : "zh";
const initialView = window.location.hash.replace("#", "") || "overview";
state.lang = initialLang;
state.strategy = initialStrategy;
document.querySelector("#strategy").value = initialStrategy;
applyStaticI18n();
activateView(initialView);
loadDashboard(initialStrategy);
loadMediation();
