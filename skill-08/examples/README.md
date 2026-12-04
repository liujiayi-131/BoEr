# 最小示例（示意，非正式案例结果）

本示例只说明接口与完整使用流程，不冒充正式案例结果；正式案例与对照由平台提供。

## 输入（示意 `/input/case.json` 摘要）

```json
{"case_id": "demo-1",
 "task": "依据材料起草引言与相关工作，并给出可核对贡献列表",
 "audience": "期刊论文", "language": "zh-CN",
 "output_contract": {"manuscript": "string", "result": "object"},
 "material_paths": ["/input/paper.pdf", "/input/refs.bib"]}
```

## 调用

Agent 按 `SKILL.md` §4 工作流执行：读输入 → 读材料建立证据清单 → 写四部分 → 核对引用与事实 → 组装 `/app/output` → 运行脚本自检。产出：

- `/app/output/intro.md`（可编辑成稿）
- `/app/output/result.json`（含 `case_id` 与 `output_contract` 字段）

## 示意输出（`result.json` 摘要）

```json
{"case_id": "demo-1", "status": "ok",
 "deliverables": ["intro.md"],
 "contributions": [
   {"id": "C1", "claim": "在数据集D上，本文方法相较基线B将指标M提升X%",
    "evidence_loc": "§4.2 / Table 3", "evidence_content": "M: B=.., Ours=..",
    "scope": "数据集D、设置S", "strength": "fact", "status": "verified"}],
 "uncertainty": [], "change_records": []}
```

## 校验演示

- `demo_contributions_ok.json`：通过 `check_contributions.py`（exit 0）。
- `demo_contributions_bad.json`：应被判为 FAIL（缺 `scope`、`pending` 缺 `pending_reason`、最高级词缺 `basis`、`evidence_loc` 无锚点）。