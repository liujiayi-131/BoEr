# 复用说明

## 直接复用

- `SKILL.md` 可直接作为 Agent Skill 加载；`name`/`description` 已按规范书写。
- `scripts/param_provenance.py` 是独立 CLI，不依赖 Skill 上下文，可单独复用于任何“配置/日志 → 参数表 → 正文对齐 → 结果校验”场景。
- `templates/result_template.json` 与 `templates/param_table_template.md` 可套用为其他写作题的输出骨架。

## 迁移到新主题

1. 改 `SKILL.md` 的 `name`/`description` 与“何时使用”触发边界。
2. 若 `output_contract` 字段不同，无需改脚本：`validate` 会按 `case.json` 实际声明的字段检查。
3. 参数表列结构按需增删（如加“随机种子”“数据版本”），正文对齐逻辑不变。
4. 在 `docs/METHOD.md` 末尾追加版本记录，更新 `ROBUSTNESS.md` 的包络。

## 复用约束

- 不得把 `examples/` 的示意输入当作官方案例或答案使用。
- 脚本不内置 OCR、不下载模型；PDF 文字层缺失需外部 OCR 工具。
- 所有材料 SHA-256 与证据定位是复算前提，复用时应保留。
