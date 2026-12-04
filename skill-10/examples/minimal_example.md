# 最小调用示例

> 以下输入、调用方式与输出均为**示意**（示例数据，非正式案例结果），仅用于说明接口与完整使用流程。

## 1. 输入（示意）

`/input/case.json`（示意）：

```json
{
  "case_id": "demo-01",
  "task": "对给定论文按原有章节做总结，并生成论文卡片",
  "output_contract": {
    "chapters": "array of chapter summaries",
    "paper_card": "object"
  },
  "material": ["/input/paper.pdf"]
}
```

`/input/task.md`（示意）：与 `case.json.task` 一致的完成标准说明。

## 2. 调用方式

1. Agent 加载本 Skill（`SKILL.md`）。
2. 读取 `/input/case.json` 与 `/input/task.md`，确定 `output_contract`。
3. 提取 `/input/paper.pdf` 文本与页码，识别章节结构。
4. 逐章提炼四要素 → 保留承接关系 → 生成论文卡片 → 写锚点。
5. 写 `/app/output/result.json`，并用 `scripts/validate_result.py` 自查。

## 3. 示意输出（result.json）

```json
{
  "case_id": "demo-01",
  "status": "success",
  "status_reason": "",
  "result": {
    "chapters": [
      {
        "section_id": "1",
        "section_title": "Introduction",
        "page_start": 1,
        "page_end": 2,
        "purpose": "提出研究问题并说明动机（示例）",
        "method": "本节未报告方法",
        "results": "本节未报告结果",
        "conclusion": "明确研究缺口，引出后续方法（示例）",
        "not_reported": ["method", "results"],
        "transition": "提出研究问题，引出 Methods 章节",
        "key_claims": [
          {"claim": "示例论断", "anchor": "§1 | p1 | 第1段", "quote": "原文逐字引用片段（示例）"}
        ]
      }
    ],
    "paper_card": {
      "research_question": "示例研究问题",
      "data": "示例数据与条件",
      "methods": "示例方法",
      "key_findings": ["示例发现（数值）"],
      "conclusions": "示例结论",
      "limitations": ["示例局限"],
      "preconditions": ["示例前提"],
      "metadata": {"title": "示例论文", "year": "2026", "doi": "", "language": "en"}
    }
  },
  "evidence": [
    {"claim": "示例论断", "anchor": "§1 | p1 | 第1段", "quote": "原文逐字引用片段（示例）"}
  ],
  "uncertainty": [],
  "unreported": [],
  "conflicts": [],
  "change_log": ["首次执行（示例）"],
  "generated_files": []
}
```
