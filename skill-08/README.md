# intro-related-work-writing（写作08·引言与相关工作写作）

依据科研材料完成论文"引言与相关工作"章节（研究背景、相关工作、研究空白、贡献），以**贡献表述的可核对压缩**为突破点：把方法、实验、结论压缩成可逐条回到正文证据的贡献条目，保证每条贡献都有证据、不夸大适用范围。

## 能力

- **四部分齐全承接**：研究背景 → 相关工作（按问题/方法/评价维度分组比较，不逐篇罗列）→ 研究空白 → 贡献，彼此对应。
- **贡献可核对**：五步法（证据盘点 → 压缩条目 → 范围收缩 → 证据锚定 → 回写自检），每条贡献绑定「位置锚点 + 适用条件 + 证据内容」。
- **防夸大**：最高级/绝对化词（首次/最优/唯一/state-of-the-art 等）必须有明确对比基线（`basis`），否则降级措辞或脚本报错。
- **来源一致**：数字、术语、结论、引用逐条回溯到输入材料；断言分级 `fact` / `inference` / `judgment`。
- **确定性强校验**：`check_contributions.py` 纯标准库，逐条检查字段、枚举、证据锚点、重复条目与夸大口径。

## 目录结构

- `SKILL.md`：技能入口（触发条件、四条硬规则、七步工作流、贡献表述五步法、交付与异常处理、最小示例）。
- `references/contribution-method.md`：贡献表述方法详解与决策规则。
- `references/section-writing-guide.md`：背景 / 相关工作 / 空白的分节写作要点。
- `references/citation-verification.md`：引用覆盖与元数据核对规则。
- `references/error-handling.md`：异常处理决策表。
- `templates/`：证据盘点表、贡献—证据对照表、`result.json` 模板。
- `scripts/check_contributions.py`：贡献条目校验（字段/枚举/锚点/最高级词 `basis`/重复），纯 Python 标准库，有 ERROR 时 exit 非 0。
- `scripts/check_manuscript.py`：结构与引用完整性校验（契约字段、四部分、引用元数据、来源定位、`artifacts` 存在性），并把结果写入 `verification.json`，纯 Python 标准库。
- `examples/`：最小示例与演示数据（示意，非正式案例结果）。

## 环境依赖

- Python 3（`check_contributions.py` 仅用标准库，无第三方包）。
- PDF 读取按需使用 `pdf-text-tool` / `pdf-render-tool` / `ocr-tool`；Office/幻灯片渲染按需使用 `office-renderer` / `latex-compiler`。

## 快速验证

```bash
# 完整 result.json：贡献校验 + 结构/引用/来源/artifacts 完整性校验（均 exit 0）
python3 scripts/check_contributions.py examples/demo_result.json
python3 scripts/check_manuscript.py examples/demo_result.json examples/demo_section.md
# 失败用例（预期 exit 1：缺 scope、pending 缺 pending_reason、最高级词缺 basis、锚点缺失）
python3 scripts/check_contributions.py examples/demo_contributions_bad.json
```

## 运行时约定（平台）

- 输入：`/input/case.json` + `task.md`，科研材料按 case 指定路径读取（PDF 使用真实解析，不从文件名臆测内容）。
- 工作目录 `/app/work`；输出 `/app/output/result.json`（含全部 `output_contract` 字段与 `case_id`、`status`、`sources`、`contributions`、`uncertainty`、`change_records`）。

## 范围与限制

- 适用引言与相关工作章节；不用于方法、实验、结果、讨论章节，也不用于整篇综述或非学术文体。
- 找不到正文证据的「贡献」一律降级为待确认项，不写成贡献；单一数据集/设置的结论只对该设置成立。
- 没有已引文献支撑的空白标为「作者判断，无文献支撑」，不硬造研究空白。