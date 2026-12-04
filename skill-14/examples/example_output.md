# 示意输出（非正式案例结果）

> 本文件是**最小调用示例的示意输出**，用于展示 `result.json` 的结构与字段填充方式；**不是任何正式测试案例的结果，也不是预先答案**。所有值均为示意，`case_id` 为 `example-case-001`。

```json
{
  "case_id": "example-case-001",
  "status": "partial",
  "output_contract": {
    "assertions": ["拆分出的断言列表，每条含 evidence 与 source（示意）"],
    "note": "本文件为示意输出，非正式案例结果；字段名仅为示例。"
  },
  "paper": {
    "id": "np-paper-1",
    "title": "示例论文（示意，非真实文献）",
    "authors": ["示例作者 A", "示例作者 B"],
    "year": null,
    "venue": null,
    "version": null,
    "identifiers": { "doi": null, "arxiv": null, "pmid": null },
    "source_file": "example.pdf"
  },
  "nanopublications": [
    {
      "np_id": "np-example0000001",
      "assertion": {
        "id": "a1",
        "text": "示例化合物 A 降低指标 X（示意）",
        "subject": "示例化合物 A",
        "relation": "decreases",
        "object": "指标 X",
        "conditions": ["仅在第 5 段所述实验条件下"],
        "scope": "in vitro（示意）",
        "qualifiers": ["p<0.05（示意）", "n=60（示意）"],
        "modality": "factual",
        "polarity": "positive",
        "confidence_basis": "direct_quote"
      },
      "evidence": {
        "quote": "示例原文片段：A 显著降低 X（示意）",
        "evidence_type": "direct",
        "reason": null,
        "location": {
          "page": 3,
          "section": "Results",
          "paragraph": 2,
          "sentence": 1,
          "figure": null,
          "table": null,
          "formula": null
        }
      },
      "provenance": {
        "paper_id": "np-paper-1",
        "element": "sentence",
        "locator_string": "p.3, Results, ¶2, s.1（示意）"
      },
      "uncertainty": { "has": false, "notes": [] },
      "checks": {
        "granularity_ok": true,
        "evidence_sufficient": true,
        "relation_valid": true,
        "subject_unambiguous": true,
        "source_traceable": true
      }
    },
    {
      "np_id": "np-example0000002",
      "assertion": {
        "id": "a2",
        "text": "示例化合物 A 与指标 Y 相关（示意，原文仅报告关联）",
        "subject": "示例化合物 A",
        "relation": "correlates_with",
        "object": "指标 Y",
        "conditions": [],
        "scope": null,
        "qualifiers": ["r=0.71（示意）"],
        "modality": "factual",
        "polarity": "positive",
        "confidence_basis": "direct_quote"
      },
      "evidence": {
        "quote": "示例原文片段：A 与 Y 显著相关（示意）",
        "evidence_type": "direct",
        "reason": null,
        "location": {
          "page": 4,
          "section": "Discussion",
          "paragraph": 1,
          "sentence": 2,
          "figure": null,
          "table": null,
          "formula": null
        }
      },
      "provenance": {
        "paper_id": "np-paper-1",
        "element": "sentence",
        "locator_string": "p.4, Discussion, ¶1, s.2（示意）"
      },
      "uncertainty": { "has": true, "notes": ["原文仅报告关联，未声明因果"] },
      "checks": {
        "granularity_ok": true,
        "evidence_sufficient": true,
        "relation_valid": true,
        "subject_unambiguous": true,
        "source_traceable": true
      }
    }
  ],
  "quality_report": {
    "checked": 2,
    "passed": 2,
    "granularity_ok": 2,
    "evidence_sufficient": 2,
    "relation_valid": 2,
    "subject_unambiguous": 2,
    "source_traceable": 2,
    "issues": []
  },
  "change_record": [
    { "op": "split", "from": "示例复合句", "to": ["a1", "a2"], "reason": "并列两个独立命题" }
  ],
  "uncertainty": [],
  "material_gaps": [],
  "limits": "本文件为最小调用示例，仅演示结构与字段，非正式案例结果。"
}
```