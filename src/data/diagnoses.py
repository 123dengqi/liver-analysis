from __future__ import annotations

import re

import pandas as pd


_YES = {1, 1.0, "1", "1.0", "1？", "是", True}
_NO = {0, 0.0, "0", "0.0", "否", False}

_HYPERTENSION_EXCLUDE = ("门静脉高压", "门脉高压", "肺动脉高压")

_CHD_PATTERNS = (
    "冠心病",
    "冠状动脉性心脏病",
    "冠状动脉粥样硬化性心脏病",
    "冠状动脉心脏病",
    "冠状动脉粥样硬化",
    "冠状动脉支架",
    "冠脉支架",
    "冠状动脉搭桥",
    "冠脉搭桥",
    "心肌梗死",
    "心梗",
    "心绞痛",
    "缺血性心肌病",
    "冠状动脉缺血",
)

_CHD_EXCLUDE = ("冠状动脉肌桥", "冠脉肌桥")


def _text(value: object) -> str:
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return ""
    return str(value).strip()


def coded_binary(value: object) -> bool | None:
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return None
    if isinstance(value, str):
        text = value.strip()
        if text in _YES:
            return True
        if text in _NO:
            return False
        return None
    if value in _YES:
        return True
    if value in _NO:
        return False
    return None


def has_ascites(diagnosis: object) -> bool:
    text = _text(diagnosis)
    return "腹水" in text or "腹腔积液" in text


def has_varices(diagnosis: object) -> bool:
    return "静脉曲张" in _text(diagnosis)


def has_hepatic_encephalopathy(diagnosis: object) -> bool:
    text = _text(diagnosis)
    return "肝性脑病" in text or "肝性昏迷" in text


def has_infection(diagnosis: object) -> bool:
    text = _text(diagnosis)
    return any(token in text for token in ("感染", "肺炎", "腹膜炎", "败血症", "脓毒"))


def has_diabetes(diagnosis: object) -> bool:
    return "糖尿病" in _text(diagnosis)


def has_hypertension(diagnosis: object) -> bool:
    text = _text(diagnosis)
    for phrase in _HYPERTENSION_EXCLUDE:
        text = text.replace(phrase, "")
    return "高血压" in text


def has_coronary_heart_disease(diagnosis: object) -> bool:
    text = _text(diagnosis)
    if any(token in text for token in _CHD_EXCLUDE) and not any(token in text for token in _CHD_PATTERNS):
        return False
    cleaned = text
    for token in _CHD_EXCLUDE:
        cleaned = cleaned.replace(token, "")
    return any(token in cleaned for token in _CHD_PATTERNS)


# Charlson Comorbidity Index (Charlson 1987, Quan 2005 coding) from Chinese discharge diagnoses.
# The liver disease item is omitted because every patient has cirrhosis and severity is modelled
# separately by Child-Pugh; age points are omitted because age is a separate covariate.
_CCI_RULES: tuple[tuple[str, str, int, re.Pattern, tuple[str, ...]], ...] = (
    ("cci_myocardial_infarction", "心肌梗死", 1, re.compile(r"心肌梗死|心肌梗塞|心梗"), ()),
    ("cci_heart_failure", "充血性心力衰竭", 1,
     re.compile(r"心力衰竭|心衰|心功能不全|心功能(?:Ⅱ|Ⅲ|Ⅳ|II|III|IV|2|3|4)级"), ()),
    ("cci_peripheral_vascular", "周围血管疾病", 1,
     re.compile(r"主动脉瘤|动脉夹层|动脉(?:粥样)?硬化|下肢动脉|股动脉|锁骨下动脉斑块|肠系膜(?:上|下)?动脉狭窄|周围血管病|外周血管病|闭塞性动脉"),
     ("冠状动脉粥样硬化", "冠状动脉硬化", "脑动脉硬化", "颈动脉硬化")),
    ("cci_cerebrovascular", "脑血管疾病", 1,
     re.compile(r"脑梗|腔隙性脑|脑出血|脑基底节出血|卒中|中风|短暂性脑缺血|缺血性脑血管病|脑血管病|颈(?:内)?动脉狭窄|蛛网膜下腔出血"), ()),
    ("cci_dementia", "痴呆", 1, re.compile(r"痴呆|阿尔茨海默"), ()),
    ("cci_chronic_pulmonary", "慢性肺部疾病", 1,
     re.compile(r"慢性阻塞性肺|慢阻肺|COPD|肺气肿|慢性支气管炎|哮喘|支气管扩张|间质性肺|肺间质纤维化|肺纤维化|尘肺|肺心病", re.IGNORECASE), ()),
    ("cci_connective_tissue", "结缔组织病", 1,
     re.compile(r"红斑狼疮|狼疮|类风湿|干燥综合征|硬皮病|系统性硬化|皮肌炎|多发性肌炎|结缔组织病|风湿性多肌痛"),
     ("局限性硬皮病",)),
    ("cci_peptic_ulcer", "消化性溃疡", 1,
     re.compile(r"(?:胃|十二指肠|球部|幽门|幽门管|吻合口|消化性|消化道|胃窦|胃窦部|胃角|NSAIDs相关)溃疡", re.IGNORECASE), ()),
    ("cci_diabetes", "糖尿病（无并发症）", 1, re.compile(r"糖尿病"), ()),
    ("cci_diabetes_complicated", "糖尿病伴靶器官损害", 2,
     re.compile(r"糖尿病(?:性|伴)?[^，,、；;？?。\s]{0,4}(?:肾病|视网膜|神经|血管|足|酮症|酸中毒|高渗|白内障|眼病|多个并发症)"), ()),
    ("cci_hemiplegia", "偏瘫/截瘫", 2, re.compile(r"偏瘫|截瘫|四肢瘫|瘫痪"), ()),
    ("cci_renal", "中重度肾脏病", 2,
     re.compile(r"慢性肾(?:脏)?病|慢性肾功能不全|慢性肾衰|慢性肾功能衰竭|尿毒症|透析|肾移植|肾病综合征|慢性肾炎|膜性肾病|肾炎综合征|狼疮性肾|紫癜性肾炎|相关性肾炎|肾性贫血"), ()),
    ("cci_malignancy", "恶性肿瘤（含白血病、淋巴瘤）", 2,
     re.compile(r"恶性肿瘤|癌|肉瘤|白血病|淋巴瘤|骨髓瘤|瘤栓"),
     ("癌胚抗原", "癌前", "肿瘤标记物", "肿瘤标志物")),
    ("cci_metastatic", "转移性实体瘤", 6,
     re.compile(r"转移|继发(?:性)?恶性"), ()),
    ("cci_aids", "艾滋病", 6, re.compile(r"艾滋|获得性免疫缺陷|HIV", re.IGNORECASE), ()),
)

CCI_ITEMS: tuple[tuple[str, str, int], ...] = tuple((key, label, weight) for key, label, weight, _, _ in _CCI_RULES)


def _matches(text: str, pattern: re.Pattern, exclusions: tuple[str, ...]) -> bool:
    for phrase in exclusions:
        text = text.replace(phrase, "")
    return bool(pattern.search(text))


def charlson_index(diagnosis: object) -> dict[str, object]:
    text = _text(diagnosis)
    flags = {key: _matches(text, pattern, exclusions) for key, _, _, pattern, exclusions in _CCI_RULES}
    if flags["cci_diabetes_complicated"]:
        flags["cci_diabetes"] = False
    if flags["cci_metastatic"]:
        if not flags["cci_malignancy"]:
            flags["cci_metastatic"] = False
        else:
            flags["cci_malignancy"] = False
    score = sum(weight for key, _, weight in CCI_ITEMS if flags[key])
    evidence = "；".join(f"{label}+{weight}" for key, label, weight in CCI_ITEMS if flags[key])
    return {
        **flags,
        "cci": score if text else None,
        "cci_evidence": evidence,
    }


def resolve_binary(coded: object, diagnosis: object, parser) -> bool:
    flag = coded_binary(coded)
    if flag is not None:
        return flag
    return bool(parser(diagnosis))


def extract_clinical_flags(row: pd.Series) -> dict[str, object]:
    diagnosis = row.get("diagnosis")
    ascites = resolve_binary(row.get("ascites_coded"), diagnosis, has_ascites)
    varices = resolve_binary(row.get("varices_coded"), diagnosis, has_varices)
    encephalopathy = resolve_binary(row.get("hepatic_encephalopathy_coded"), diagnosis, has_hepatic_encephalopathy)
    infection = resolve_binary(row.get("infection"), diagnosis, has_infection)
    diabetes = has_diabetes(diagnosis)
    hypertension = has_hypertension(diagnosis)
    chd = has_coronary_heart_disease(diagnosis)
    evidence = []
    if diabetes:
        evidence.append("糖尿病")
    if hypertension:
        evidence.append("高血压")
    if chd:
        matches = [token for token in _CHD_PATTERNS if token in _text(diagnosis)]
        evidence.append("冠心病:" + "/".join(matches[:3]) if matches else "冠心病")
    return {
        "ascites": ascites,
        "varices": varices,
        "hepatic_encephalopathy": encephalopathy,
        "infection": infection,
        "diabetes": diabetes,
        "hypertension": hypertension,
        "coronary_heart_disease": chd,
        "comorbidity_evidence": "；".join(evidence),
    }
