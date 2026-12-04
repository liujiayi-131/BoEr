# BoEr · 学术语言润色 Skill（写作02）

玻尔产品周赛 · 郑大分站赛参赛 Skill：**`academic-language-polish`**，主攻**最小编辑 + 语义守恒 + 逐句可核验**——把已存在的学术文本润色成正确、地道、术语统一、语域贴合的成稿，交付“润色后完整文本 + 逐句修改说明 + 术语表 + 来源/修改记录 + 自检结果”，并保证限定词强度、数据单位、引用编号、图表指向、因果/相关、否定范围、条件句与量词在润色前后不变。

- Challenge：`product-arena-02-7051d92d`（写作02｜学术语言润色）
- 公开链接：https://github.com/liujiayi-131/BoEr
- 评分：平台用 3 个固定案例 × 3 次重复，跑基础 Agent 与加载本 Skill 的 Agent 对照（满分 100）

## 目录

```
skill-02/
├── SKILL.md                       Skill 本体（触发条件、工作流、语义守恒、异常处理、预算）
├── README.md                      本文件
├── GITHUB_URL.txt                 公开仓库链接（供赛事生态项使用）
├── references/
│   ├── register-style-guide.md    语域与风格规则（期刊/学位/基金/审稿回复/摘要 + 中式英语）
│   ├── terminology-governance.md  术语治理（术语表建立、全篇回扫、双语对齐）
│   └── hedge-strength-lexicon.md  限定强度守恒词表（弱/中/强/绝对分档 + 因果/否定/量词）
├── assets/
│   └── change-log-template.md     逐句修改说明模板（原文—改文—类型—理由—证据）
├── scripts/
│   └── validate_result.py         确定性结果校验脚本（纯标准库，见下）
├── examples/                      最小调用示例（标注为示意，非官方案例）
└── docs/                          METHOD / ROBUSTNESS / REUSE
```

## 依赖

- 本 Skill 为纯文本规则 Skill，运行时由 Agent（DeepSeek Harness）加载执行，无第三方包依赖。
- `scripts/validate_result.py` 为确定性自检脚本，仅用 Python 3.8+ 标准库（`argparse/json/re/pathlib`），无第三方包、无网络依赖。
- 材料为扫描件或无文字层 PDF 时，需平台提供的 OCR 工具；本 Skill 不内置 OCR，而是标注 `missing_material` 拒绝臆造。

## 调用

评测运行时的标准调用（路径以平台契约为准）：

```bash
# 1. Agent 读 /input/case.json 与 task.md，按 SKILL.md 工作流逐句最小编辑
# 2. 写 /app/output/result.json（case_id + output_contract 字段）与可编辑稿件
# 3. 自检（本地确定性校验，可选）
python3 /skills/weekly-skill/scripts/validate_result.py \
  --result /app/output/result.json --original /input/材料原文
```

`output_contract` 字段以 `case.json` 实际声明为准，不预设字段名；缺字段、无法判断与运行失败分别说明。
