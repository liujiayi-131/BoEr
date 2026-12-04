# BoEr · 文献总结与结构化笔记 Skill（阅读10）

玻尔产品周赛 · 郑大分站赛参赛 Skill：**`literature-structured-notes`**，主攻**章节对齐**方向——按论文原有章节提炼目的/方法/结果/结论，保留章节承接关系，每条关键论断回链原文页码/段落/图表，并如实标注未报告、不确定与冲突项。

- Challenge：`product-arena-06-6d8cf72b`（阅读10｜文献总结与结构化笔记）
- 公开链接：https://github.com/liujiayi-131/BoEr
- 评分：平台用 3 个固定案例 × 3 次重复，跑基础 Agent 与加载本 Skill 的 Agent 对照（满分 100，GitHub 公开链接另加 5）

## 目录

```
skill-10/
├── SKILL.md                        Skill 本体（触发条件、流程、异常处理）
├── README.md                       本文件
├── GITHUB_URL.txt                  公开仓库链接
├── scripts/
│   └── validate_result.py          机械自查脚本（字段/锚点，纯标准库）
├── templates/
│   ├── result_template.json        result.json 骨架
│   ├── chapter_template.md         章节四要素模板
│   └── note_schema.md              论文卡片/知识点字段字典
├── examples/
│   └── minimal_example.md          最小调用示例（标明示意）
└── docs/
    ├── METHOD.md                   方法与评分维度对照
    ├── ROBUSTNESS.md               失效模式与稳健性
    └── REUSE.md                    复用说明
```

## 1. 用途与适用条件

## 1. 用途与适用条件

**适用**：阅读、解析、总结一篇论文或文献；按章节提炼目的/方法/结果/结论；生成论文卡片、知识点清单；对文献内容做可复核整理。

**不适用**：需要凭空生成观点、不要求回到原文的任务；多文档综述的全局归纳（本技能以单篇论文的章节对齐为核心，多文档时需逐篇处理后再横向比较）。

**核心方法**（章节总结方向）：

1. **章节切分**：从原文提取真实标题层级，不套用通用摘要模板。
2. **逐章四要素**：每章提炼 purpose / method / results / conclusion，缺失要素显式标注 `not_reported`。
3. **承接关系**：记录相邻章节的因果与铺垫关系，保留论文论证顺序。
4. **来源锚点**：每条关键论断带 `章节｜页码｜段落/图表/公式` 与逐字引用。
5. **字段化**：论文卡片 + 知识点清单，统一字段便于检索与并排比较。

## 2. 调用步骤

1. Agent 加载本目录 `SKILL.md`（平台将其安装为 `/skills/weekly-skill`）。
2. 读取 `/input/case.json` 与 `/input/task.md`，确定 `case_id`、任务与 `output_contract`。
3. 定位并解析材料（PDF 文本提取；扫描件用渲染 + OCR）。
4. 识别章节结构 → 逐章四要素 → 承接关系 → 论文卡片/知识点 → 锚点。
5. 写 `/app/output/result.json`，按 `output_contract` 逐字段给出。
6. 自查：`python3 scripts/validate_result.py /app/output/result.json`。

## 3. 输入输出

- **输入**：`/input/case.json`（case_id、任务、output_contract、材料路径）、`/input/task.md`、材料文件（PDF 等）。
- **输出**：`/app/output/result.json`（必含 `case_id`、`status`、`result`、`evidence`、`uncertainty`、`unreported`、`conflicts`、`change_log`、`generated_files`），以及任务要求的可编辑产物与渲染预览。

`result.json` 的完整字段说明见 `templates/result_template.json`；论文卡片与知识点字段字典见 `templates/note_schema.md`；章节模板见 `templates/chapter_template.md`。

## 4. 依赖

- 运行时工具由平台 pinned 镜像提供：PDF 文本提取、渲染、OCR、scientific-python 等，本技能直接调用，不额外安装。
- `scripts/validate_result.py` 仅使用 Python 标准库，无第三方依赖。

## 5. 限制与边界

- 只做单篇论文的结构化笔记；跨篇比较需额外聚合层。
- 锚点粒度受解析质量限制：扫描件或双栏错序可能降低定位精度，此时如实标 `uncertainty`。
- 结论成立的前提条件依赖原文披露程度；原文未报告时列 `unreported`，不推断为事实。

## 6. 失败处理与自查

- 材料无法打开（加密/权限受限）：`status=refused` 或 `partial`，写清原因。
- 部分章节缺失/不可读：列 `unreported`，`status=partial` 并写明缺口。
- 自查脚本只做机械校验（字段齐全、锚点格式），不评判内容正确性；内容正确性需回到原文人工/对照核验。

## 7. 维护信息

- 版本：1.0（2026-12）
- 适用范围：中英文科研论文，单栏/双栏 PDF，含扫描件降级路径。
- 字段与模板的修改需同步更新 `templates/` 与 `SKILL.md` 中的引用。
