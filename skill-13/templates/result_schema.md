# result.json 契约与填写说明

`/app/output/result.json` 必须是一份合法的 UTF-8 JSON 对象。硬性要求：

1. 包含 `case_id`（从 `/input/case.json` 原样回填）。
2. 包含 **原始 `output_contract` 声明的全部字段**，字段名保持原样；契约里声明的每个产物都要在 `artifacts` 中对应到实际文件路径。
3. 状态、来源、不确定性、修改记录必须诚实；只写真实发生的结果。

## 1. 从 case.json 定位契约

`output_contract` 的字段名可能不同，逐项确认后原样携带：

```python
import json
d = json.load(open('/input/case.json', encoding='utf-8'))
print(json.dumps(d, ensure_ascii=False, indent=2)[:6000])
# 可能的键：output_contract / outputs / output_spec / deliverables / expected_outputs
```

- 若契约是对象：把它的每个字段复制到 `result.json` 顶层或 `output_contract` 子对象，并在 `artifacts` 中给出产物路径。
- 若契约是数组（每个元素 `{file, format, schema}` 之类）：`result.json.outputs` 逐项对应 `{file, format, path, produced}`。

## 2. 推荐结构（键名按契约补充）

```json
{
  "case_id": "<回填>",
  "status": "success | partial | failed",
  "output_contract": { "<原样回填契约字段>" },
  "artifacts": [
    {"path": "main.tex", "kind": "tex", "description": "可编辑源码"},
    {"path": "main.pdf", "kind": "pdf", "description": "编译产物"},
    {"path": "preview-01.png", "kind": "png", "description": "第1页预览"}
  ],
  "sources": [
    {"item": "能量守恒式", "where": "material/main.tex L12", "quote": "E = E_k + E_p", "note": ""}
  ],
  "change_records": [
    {"location": "main.tex eq:energy", "before": "eqnarray", "after": "align", "reason": "对齐与编号规范"}
  ],
  "uncertainty": [],
  "limits": [],
  "compile": {
    "engine": "pdflatex",
    "engine_version": "pdfTeX 3.141592653-2.6-1.40.26 (TeX Live 2024)",
    "document_class": "article 2023/05/17",
    "packages": ["amsmath", "siunitx", "amsthm"],
    "passes": 3,
    "exit_code": 0,
    "error_count": 0,
    "warning_summary": "无硬伤；1 条 Overfull 待版式确认"
  },
  "completion": {"error_count": 0, "warning_count": 0, "checked": ["title", "abstract", "bibliography"]},
  "errors": []
}
```

## 3. 字段说明

| 字段 | 取值与要求 |
|---|---|
| `case_id` | 原样回填，不推断不重命名。 |
| `status` | `success` 全部完成且编译通过；`partial` 部分完成（`limits` 写清缺口）；`failed` 无法完成（`errors` 写清原因）。 |
| `output_contract` | 契约字段原样携带；无契约时写 `{}` 并说明。 |
| `artifacts` | 路径相对 `/app/output`；列出真实存在的文件，不要列未生成的文件。 |
| `sources` | 事实/数字/公式/引用的来源：材料文件 + 位置 + 原文片段；可逐条回溯。 |
| `change_records` | 每次修改 `{location, before, after, reason}`；未改动则空数组。 |
| `uncertainty` | 不能确定、需要人工确认的点，逐条说明。 |
| `limits` | 材料缺口、冲突、未满足的约束、环境限制，逐条说明。 |
| `compile` | 来自 `scripts/compile_latex.py` 的输出摘要（真实数值）：`engine/engine_version/document_class/packages/passes/exit_code/error_count/warning_summary`，供第三方复现。 |
| `completion` | 来自 `scripts/check_deliverables.py` 的核对结果：`error_count/warning_count/checked`，供复核完整性。 |
| `errors` | 失败时列出 `{code, message, location}`；成功时为空。 |

## 4. 状态判定

- 产物齐全 + 编译通过 + 契约字段齐全 → `success`。
- 能编译但缺契约项/缺预览/有未确认项 → `partial`，在 `limits`/`uncertainty` 写清。
- 编译失败或关键材料缺失 → `failed`，在 `errors`/`limits` 写清，不要伪造产物。

## 5. 诚实性

- 不补造数字、分数、测试成绩、运行日志或未生成的产物。
- 材料缺失写 `missing_material`；材料冲突写 `conflict`；模板不支持写 `unsupported_template`；编译失败写 `compile_failed`；预算不足写 `budget`；需人工确认写 `manual_confirm`。
- 示意输出（非正式结果）必须显式标注“示例”。

## 6. 示意输出（示例，非正式案例结果）

```json
{
  "case_id": "demo-001",
  "status": "success",
  "output_contract": {"files": ["main.tex", "main.pdf"], "format": "latex"},
  "artifacts": [
    {"path": "main.tex", "kind": "tex"},
    {"path": "main.pdf", "kind": "pdf"},
    {"path": "preview-01.png", "kind": "png"}
  ],
  "sources": [
    {"item": "能量守恒式", "where": "material/main.tex L12", "quote": "E = E_k + E_p"}
  ],
  "change_records": [
    {"location": "main.tex eq:energy", "before": "eqnarray", "after": "align", "reason": "对齐与编号规范"}
  ],
  "uncertainty": [],
  "limits": [],
  "compile": {"engine": "pdflatex", "passes": 3, "exit_code": 0, "error_count": 0, "warning_summary": "无"}
}
```

此段为**示例**，不代表任何正式案例结果。
