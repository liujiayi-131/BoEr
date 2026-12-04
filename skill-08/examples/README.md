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

Agent 按 `SKILL.md` §4 工作流执行：读输入与盘点 → 读材料建证据清单 → 写四部分 → 核对引用与事实 → 组装 `/app/output` → 运行校验脚本。产出：

- `/app/output/intro.md`（四部分成稿）
- `/app/output/result.json`（含 `case_id` + `output_contract` 字段 + sections/contributions/references/sources）
- `/app/output/verification.json`（自动校验结果）

## 校验

```bash
python3 scripts/check_contributions.py examples/demo_result.json     # exit 0，RESULT PASS
python3 scripts/check_manuscript.py examples/demo_result.json examples/demo_section.md   # exit 0，RESULT PASS
python3 scripts/check_contributions.py examples/demo_contributions_bad.json  # 预期 exit 1（缺 scope、pending 缺原因、最高级词缺 basis、锚点缺失）
```

## 演示文件

- `demo_result.json`：结构完整的 `result.json` 示意（通过两个校验脚本）。
- `demo_section.md`：四部分成稿示意。
- `demo_contributions_ok.json` / `demo_contributions_bad.json`：贡献对照表通过/失败用例。