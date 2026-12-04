# BoEr · 文献知识图谱构建 Skill（阅读15）

玻尔产品周赛 · 郑大分站赛参赛 Skill：**`literature-kg-builder`**，主攻**实体识别**方向——从论文段落文本（JATS/JSON，公式已线性化）抽取研究者/材料/方法/任务/指标/结论六类实体，每条绑定 `source_id` + `paragraph_id`（JATS 段落 ID）+ 逐字 `quote`，用 `attribution ∈ {self,cited,unknown}` 区分作者自述与他人转述，并附带最小证据约束的关系、跨篇对齐、≥3 条可回查查询与可读图谱导出。

- Challenge：`product-arena-10-760d1a0b`（阅读15｜文献知识图谱构建）
- 公开链接：https://github.com/liujiayi-131/BoEr/tree/main/skill-15
- 评分：平台用 3 个固定案例 × 3 次重复，跑基础 Agent 与加载本 Skill 的 Agent 对照（满分 100 + GitHub 链接 5 分）

## 目录结构

```
skill-15/
├── SKILL.md                        Skill 本体（触发条件、实体识别规范、流程、异常处理、预算）
├── README.md                       本文件
├── GITHUB_URL.txt                  公开仓库链接（供赛事生态项使用）
├── scripts/
│   ├── validate_graph.py           图谱结构/证据完整性校验（纯标准库，非零退出=失败）
│   └── export_graph.py             导出 GraphML / Cypher / Markdown（纯标准库）
├── reference/
│   ├── schema.md                   graph.json / result.json 完整字段与枚举
│   ├── extraction-rules.md         六类实体与关系逐类判据、attribution 判定词表、常见错误
│   └── output-contract.md          output_contract 读取/填充与回退 schema
├── templates/
│   ├── graph.schema.json           graph.json 的 JSON Schema
│   └── result_template.json        result.json 骨架（示意）
└── examples/
    └── minimal-example.md          最小调用示例（自造示意数据，已标明为示例）
```

## 依赖

- Python 3.9+，仅标准库（`json/xml/argparse/textwrap`），无第三方包、无网络依赖。
- 材料需有可读文本层；扫描件/图片型 PDF 本 Skill 不臆造内容，转交 OCR 或标注 `missing_material`。

## 快速验证

```bash
# 1. 用最小示例校验图谱结构与证据字段
python3 scripts/validate_graph.py --help

# 2. 导出可读格式（GraphML / Cypher / Markdown）
python3 scripts/export_graph.py --help
```

## 输入 / 输出

| 项 | 说明 |
|---|---|
| 输入 | `/input/case.json`（`case_id` + `output_contract`）、`/input/task.md`、两篇论文材料（`corpus-manifest.json`、`material.json`、`primary-material.json`、`secondary-material.json`、`secondary-publisher.xml`） |
| 中间产物 | `/app/work/`（构建过程临时文件） |
| 结果 | `/app/output/result.json`（契约字段 + 状态 + 摘要 + 查询 + 不确定性 + 变更记录） |
| 图谱 | `/app/output/graph.json`（唯一事实来源）、`graph.graphml`、`graph.md` |

## 限制

- 只抽取论文里真实出现的对象，不凭常识补全概念；材料没有的数值绝不推断。
- 位置用组织方 JATS 段落 ID，不是 PDF 页码；行内公式/上下标已被线性化，引用时照抄。
- 跨篇对齐「有依据才合并，依据不足保持分离」；不同论文的样品/数据集/条件/数值不合成一个结论。
- `validate_graph.py` 是结构/证据完整性校验，不判定科学正确性；最终语义结论需逐项回到原文复核。

## 维护

- 新增实体/关系类型：在 `reference/schema.md` 与 `scripts/validate_graph.py` 的枚举集合中同步。
- 新增校验规则：在 `scripts/validate_graph.py` 的 `validate_*` 函数追加，并同步 `SKILL.md` 的「工作流」校验步骤。
- 版本与改动记录见 `reference/output-contract.md` 与 `change_log` 约定。
