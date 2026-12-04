# 复用说明

## 直接复用

- `SKILL.md` 可直接作为 Agent Skill 加载；`name`/`description` 已按规范书写。
- `scripts/validate_result.py` 是独立 CLI，不依赖 Skill 上下文，可单独复用于任何「结构化结果 → 字段/锚点机械校验」场景。
- `templates/result_template.json`、`templates/chapter_template.md`、`templates/note_schema.md` 可套用为其他阅读/解析题的输出骨架。

## 迁移到新主题

1. 改 `SKILL.md` 的 `name`/`description` 与「何时使用」触发边界。
2. 若 `output_contract` 字段不同，无需改脚本：校验只要求 `case_id` + `status` + `result` + `evidence` 信封，`result` 内部按 `case.json` 实际声明字段填充。
3. 论文卡片/知识点字段按需增删（如加「数据集版本」「消融条件」），章节四要素与锚点格式不变。
4. 在 `docs/METHOD.md` 末尾追加版本记录，更新 `ROBUSTNESS.md` 的包络。

## 复用约束

- 不得把 `examples/` 的示意输入当作官方案例或答案使用。
- 脚本不内置 OCR、不下载模型；PDF 文字层缺失需外部 OCR 工具。
- 所有锚点（章节｜页码｜段落/图表）与逐字 `quote` 是复算前提，复用时应保留，否则结果不可核验。
