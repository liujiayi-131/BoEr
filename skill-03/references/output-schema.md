# result.json 字段定义

`/app/output/result.json` 为必需产物。除以下字段外，**必须完整包含 `case.json` 中 `output_contract` 的全部字段**（逐项作答），并附 `case_id`。

```json
{
  "case_id": "string — 来自 case.json",
  "status": "success | partial | unable | refused",
  "status_reason": "string — 状态原因，异常/未完成时说明可人工接管位置",
  "source_language": "string — 实际采用的源语言",
  "target_language": "string — 实际采用的目标语言",
  "task": {
    "scope": "string — 翻译范围（全文/指定段落区间）",
    "summary": "string — 本案例完成情况一句话概述"
  },
  "bilingual_alignment": [
    {
      "segment_id": "S2.3",
      "source_loc": {"page": 4, "para": 3, "column": 2, "section": "Results"},
      "type": "paragraph | caption | table_header | equation | reference",
      "source_text": "string — 原文（可截断，但保留可定位关键句）",
      "translation": "string — 译文",
      "translation_basis": "string — 译法依据",
      "uncertain": "boolean — 是否译不准/存疑",
      "uncertainty_note": "string — 存疑说明，uncertain=true 时必填"
    }
  ],
  "glossary": [
    {
      "source_term": "string",
      "target_term": "string",
      "domain": "string",
      "variants": ["string"],
      "first_seen": "string — 段号",
      "occurrences": ["string — 段号列表"],
      "basis": "string — 公认译法/自拟锁定/保留原文",
      "keep_source": false,
      "note": "string"
    }
  ],
  "verification": {
    "passed": ["string"],
    "issues": [{"segment_id": "string", "type": "string", "detail": "string", "fixed": true}],
    "human_review_list": [{"segment_id": "string", "type": "string", "detail": "string"}]
  },
  "quality": {
    "coverage": {"total_segments": 0, "translated_segments": 0, "coverage_rate": 0.0, "empty_segments": []},
    "elements": {"figure_captions": 0, "table_headers": 0, "equations": 0, "reference_entries": 0, "citation_marker_segments": 0},
    "terminology": {"terms_hit": 0, "consistent_terms": 0, "consistency_rate": 1.0, "issues": []},
    "verifiability": {"verifiable_segments": 0, "total_segments": 0, "verifiability_rate": 0.0, "unverifiable_segments": []},
    "gaps": ["string"]
  },
  "evidence": {
    "locations": [{"segment_id": "string", "page": 4, "para": 3, "what": "string — 定位内容"}],
    "unreported": ["string — 原文未报告/未提供的项"],
    "uncertain": [{"segment_id": "string", "detail": "string"}],
    "conflicts": ["string — 材料间冲突"]
  },
  "change_records": [
    {"at": "string — 时间/步骤", "change": "string", "reason": "string"}
  ],
  "output_contract": "object — 完整复制 case.json 的 output_contract 字段并逐项作答"
}
```

## 状态取值

- `success`：硬性门槛全部通过（`quality.coverage.coverage_rate=1.0`、`quality.terminology.consistency_rate=1.0`、`quality.verifiability.verifiability_rate=1.0`、要素无缺失），且关键结论可回指原文定位。
- `partial`：部分完成，明确标注已完成范围与未完成/存疑部分；未达硬性门槛时如实使用本状态并说明原因。
- `unable`：无法判断或无法完成，说明原因（如扫描件不可识别、材料缺失）。
- `refused`：拒答及原因。

## 原则

- 无法判断不被写成事实；未报告项如实标 `unreported`。
- 每段译文可回指原文定位（`source_loc`）并说明译法依据（`translation_basis`）。
- 材料缺失、无法判断、运行失败要分别说明。
