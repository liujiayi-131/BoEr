# 最小调用示例

> 以下输入、调用与输出均为**示意示例**，用于说明接口与完整使用流程，**不冒充任何正式案例结果**。正式案例由平台在运行时提供。

## 1. 输入

`/input/case.json`（示意）：

```json
{
  "case_id": "example-000",
  "task": "将下列摘要翻译为简体中文，输出段落级双语对照，并建立术语表。",
  "material": "/input/paper.pdf",
  "scope": "abstract",
  "source_language": "en",
  "target_language": "zh-CN",
  "output_contract": {
    "translation": "string",
    "bilingual_alignment": "array",
    "glossary": "array"
  }
}
```

材料 `paper.pdf` 的摘要（示意原文）：

> "We report a density functional theory study of the adsorption of CO₂ on a transition-metal catalyst. The results indicate that the binding energy is −0.42 eV, which is 0.15 eV lower than the previously reported value. However, the mechanism remains unclear."

## 2. 调用方式

Skill 装载后由 DeepSeek Harness 自动执行，无需手动调用；Agent 按 `SKILL.md` 的六阶段工作流运行：

1. 读 `/input/case.json` 与材料 PDF（`pdf-text-tool`）。
2. 解析段落结构，分配段号（摘要为 `S0.1`）。
3. 抽取术语并锁定译名，写入 `/app/work/glossary.json`。
4. 分段翻译（带上下文与术语表）。
5. 运行 `python3 scripts/verify_terms.py glossary.json bilingual_alignment.json` 核验术语一致性。
6. 组装 `/app/output/result.json`。

## 3. 示意输出

`/app/output/result.json`（示意，节选）：

```json
{
  "case_id": "example-000",
  "status": "success",
  "source_language": "en",
  "target_language": "zh-CN",
  "bilingual_alignment": [
    {
      "segment_id": "S0.1",
      "source_loc": {"page": 1, "para": 1, "section": "Abstract"},
      "type": "paragraph",
      "source_text": "We report a density functional theory study of the adsorption of CO₂ on a transition-metal catalyst.",
      "translation": "本文报道了对过渡金属催化剂上 CO₂ 吸附的密度泛函理论研究。",
      "translation_basis": "density functional theory 按术语表译为“密度泛函理论”；CO₂ 为化学式，保留原文；adsorption 译为“吸附”。",
      "uncertain": false
    },
    {
      "segment_id": "S0.2",
      "source_loc": {"page": 1, "para": 2, "section": "Abstract"},
      "type": "paragraph",
      "source_text": "The results indicate that the binding energy is −0.42 eV, which is 0.15 eV lower than the previously reported value. However, the mechanism remains unclear.",
      "translation": "结果表明，结合能为 −0.42 eV，比此前报道的值低 0.15 eV。然而，其机制仍不清楚。",
      "translation_basis": "binding energy 译为“结合能”；数值与单位原样保留；“However”的让步关系保留为“然而”。",
      "uncertain": false
    }
  ],
  "glossary": [
    {"source_term": "density functional theory", "target_term": "密度泛函理论", "domain": "计算化学", "variants": ["DFT"], "basis": "公认译法"},
    {"source_term": "adsorption", "target_term": "吸附", "domain": "物理化学", "basis": "公认译法"},
    {"source_term": "binding energy", "target_term": "结合能", "domain": "物理化学", "basis": "公认译法"},
    {"source_term": "transition-metal catalyst", "target_term": "过渡金属催化剂", "domain": "催化", "basis": "公认译法"}
  ],
  "verification": {
    "passed": ["术语一致性", "数字单位", "否定与限定", "指代"],
    "issues": [],
    "human_review_list": []
  },
  "output_contract": {
    "translation": "本文报道了……",
    "bilingual_alignment": ["S0.1", "S0.2"],
    "glossary": ["density functional theory", "adsorption", "binding energy", "transition-metal catalyst"]
  }
}
```

## 4. 说明

- 上述英文原文与译名均为示意，不代表任何真实论文或正式案例。
- 实际运行时以 `/input/case.json` 的 `output_contract` 为准，逐项作答。
