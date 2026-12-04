# 输出 schema

## 1. 解析引擎输出（references/pdf_layout.py --json）

```json
{
  "source": "/abs/path/paper.pdf",
  "backend": "pymupdf",
  "page_count": 12,
  "title": "Attention Is All You Need",
  "authors": ["Ashish Vaswani ∗", "Noam Shazeer ∗", "…"],
  "abstract": "The dominant sequence transduction models …",
  "pages": [
    {
      "page": 1,
      "width": 612.0,
      "height": 792.0,
      "column_cuts": [306.0],
      "page_decor": ["Journal Name", "12"],
      "blocks": [
        {
          "id": "p1-b3",
          "page": 1,
          "type": "paragraph",
          "bbox": [72.0, 340.0, 260.0, 460.0],
          "text": "……",
          "span_full_width": false,
          "column": 0
        }
      ],
      "tables": [
        {
          "id": "p1-t1",
          "page": 1,
          "bbox": [72.0, 500.0, 540.0, 620.0],
          "rows": [["col1", "col2"], ["a", "b"]],
          "continuation": false,
          "borderless": false
        }
      ]
    }
  ],
  "sections": [
    {"level": 1, "number": "1", "title": "1 Introduction", "page": 1, "block_id": "p1-b1"}
  ],
  "formulas": [
    {"page": 3, "block_id": "p3-b7", "text": "E = mc²  (1)", "bbox": [300, 200, 400, 220]}
  ],
  "tables": [
    {"id": "p1-t1", "page": 1, "bbox": [72.0, 500.0, 540.0, 620.0], "rows": [["col1", "col2"], ["a", "b"]]}
  ],
  "warnings": []
}
```

- 坐标均为页内坐标，单位 pt（1pt = 1/72 in）。
- `type` ∈ {title, author, abstract, paragraph, heading, formula, figure_caption, table_caption, reference, footnote, page_decor, unreadable}。
- `column` 为栏号（0 起）；`span_full_width=true` 表示通栏。
- 顶层 `title` / `authors` / `abstract` 是首页前置部分的结构化摘要；`tables` 是全文档表格的汇总（含跨页续表，用 `continuation_of` 指回起始表）。

## 2. result.json（写入 /app/output/result.json）

```json
{
  "case_id": "来自 case.json",
  "status": "success | partial | unable | refused",
  "status_reason": "refused/unable 时必填，说明原因与可人工接管位置",
  "<output_contract 字段…>": "按 case.json 的 output_contract 逐字段填写",
  "evidence": [
    {"claim": "……结论……", "page": 3, "locator": "p3-b7", "note": "……"}
  ],
  "uncertainty": [
    {"item": "……", "reason": "未报告 | 无法判断 | 材料冲突", "locator": "p4-b2"}
  ],
  "change_log": [{"at": "…", "field": "…", "before": "…", "after": "…", "why": "…"}]
}
```

- `evidence` 的 `locator` 引用解析结果的 `id`（`p<page>-b<n>` / `p<page>-t<n>`），评审据此回到原文页码与区块。
- 未报告、无法判断、材料冲突一律进 `uncertainty`，不得写成事实。
- 部分完成时尽早落盘，随后用 `change_log` 记录增量改动。
