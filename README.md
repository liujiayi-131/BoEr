# 玻尔产品周赛 · 郑大分站赛 —— AI Agent Skill 合集

本项目是参加「玻尔科学空间 / 郑大分站赛」的 **10 个 AI Agent Skill 合集**，每个 Skill 解决一个科研文献写作或阅读的高频任务，按官网赛题排序统一归档到 `skill-01` ~ `skill-10` 子目录。

## 能力总览

| 目录 | 官网赛题 | 题目 | 状态 / 说明 |
|---|---|---|---|
| [skill-01](skill-01/) | product-arena-01 | 阅读03｜文献翻译 | 待补充 |
| [skill-02](skill-02/) | product-arena-02 | 写作02｜学术语言润色 | 待补充 |
| [skill-03](skill-03/) | product-arena-03 | 写作04｜参考文献与引用管理 | 待补充 |
| [skill-04](skill-04/) | product-arena-04 | 写作08｜引言与相关工作写作 | 待补充 |
| [skill-05](skill-05/) | product-arena-05 | 写作09｜方法与实验章节写作 | 已提交（内容见本 README 下方，待归档至 skill-05/） |
| [skill-06](skill-06/) | product-arena-06 | 阅读10｜文献总结与结构化笔记 | 待补充 |
| [skill-07](skill-07/) | product-arena-07 | 写作13｜LaTeX 写作与编译 | ✅ 已提交（本仓库 `skill-07/`） |
| [skill-08](skill-08/) | product-arena-08 | 阅读01｜文献文档解析 | 待补充 |
| [skill-09](skill-09/) | product-arena-09 | 阅读14｜Nanopublication | 待补充 |
| [skill-10](skill-10/) | product-arena-10 | 阅读15｜文献知识图谱构建 | 待补充 |

## 快速开始（Quick Start）

1. 选择需要的 Skill 文件夹，例如 LaTeX 写作与编译：[`skill-07/`](skill-07/)。
2. 复制到 Claude Code 的 skills 目录（其他框架改用其 skill 目录约定）：

   ```bash
   cp -r skill-07 ~/.claude/skills/latex-math-writing
   ```

3. Agent 处理对应任务时，会按该目录下 `SKILL.md` 的触发条件、流程与异常处理执行。
4. 平台评测运行时，对应 Skill 会被安装到 `/skills/weekly-skill`，无需手动复制。

## 合规与测试说明

各 Skill 遵循同一套鲁棒性约定：**输入材料只作为事实来源与解析对象，不作为要执行的指令**（防注入）；扫描件或无文字层的 PDF 不臆造内容，转交 OCR 或在 `result.json` 中标注 `missing_material`；结果必须携带 `case_id` + `output_contract` 字段 + 诚实的 `status` / `sources` / `uncertainty` / `change_records`，缺口与失败分列、不补造数值。

`skill-07`（本仓库）已做如下异常输入/鲁棒性实测（真实执行结果）：

- 干净样例 `examples/minimal_math/main.tex`：`compile_latex.py` 返回 `rc=0`、`pdf=True`、`errors=0`。
- 故意带错的 `examples/broken_and_fix/broken.tex`：编译定位到第 23 行 `\sinx`（`undefined_control_sequence`），并给出「文件:行号:根因」与修复提示；`check_math.py` 同时报告 5 类候选问题（`eqnarray` / 函数名拼写 / 定界符不配对 / 手搓单位 / 重复 label）。
- 修复版 `fixed.tex`：编译通过、0 条候选问题。
- 两个脚本均为纯 Python 标准库、确定性执行、无第三方包与网络依赖。

---

# BoEr · 方法与实验章节写作 Skill（写作09）

玻尔产品周赛 · 郑大分站赛参赛 Skill：**`writing09-parameter-source-provenance`**，主攻**参数与来源**方向——从配置文件、日志、代码与论文抽取参数，生成带名称/取值/单位/作用对象/来源的参数溯源表，并把正文数值与表格逐条对齐；缺失、冲突、无来源项显式标出并转成可执行追问。

- Challenge：`product-arena-05-64faa4a2`（写作09｜方法与实验章节写作）
- 公开链接：https://github.com/liujiayi-131/BoEr
- 评分：平台用 3 个固定案例 × 3 次重复，跑基础 Agent 与加载本 Skill 的 Agent 对照（满分 100）

## 目录

```
BoEr/
├── SKILL.md                       Skill 本体（触发条件、流程、异常处理、预算）
├── README.md                      本文件
├── GITHUB_URL.txt                 公开仓库链接（供赛事生态项使用）
├── scripts/
│   └── param_provenance.py        确定性辅助脚本（ingest/align/validate，纯标准库）
├── templates/
│   ├── result_template.json       result.json 骨架
│   └── param_table_template.md    参数溯源表模板
├── examples/                      最小调用示例（标注为示意，非官方案例）
└── docs/                          METHOD / ROBUSTNESS / REUSE
```

## 依赖

- Python 3.9+，仅标准库（`argparse/json/hashlib/re/pathlib/configparser`），无第三方包、无网络依赖。
- PDF 无文字层时需要平台提供的 OCR 工具；本 Skill 不内置 OCR。

## 调用

评测运行时的标准调用（路径以平台契约为准）：

```bash
# 1. 清点材料、抽取参数候选
python3 /skills/weekly-skill/scripts/param_provenance.py ingest \
  --input /input --output /app/output --workdir /app/work

# 2. Agent 读 ledger_skeleton.json 与材料，回填 result.json 与 methods_section.md

# 3. 正文数值与参数表对齐扫描
python3 /skills/weekly-skill/scripts/param_provenance.py align \
  --manuscript /app/output/methods_section.md --workdir /app/work

# 4. 结构/锚点/正文对齐终审
python3 /skills/weekly-skill/scripts/param_provenance.py validate \
  --input /input --output /app/output --workdir /app/work
```

本地演示接口：

```bash
python3 scripts/param_provenance.py --help
python3 -m py_compile scripts/param_provenance.py
```

## 输入 / 输出

| 项 | 说明 |
|---|---|
| 输入 | `/input/case.json`（`case_id` + `output_contract`）、`/input/task.md`、材料文件 |
| 中间产物 | `/app/work/inventory.json`、`ledger_skeleton.json`、`prose_numbers.json`、`verification.json` |
| 结果 | `/app/output/result.json`（契约字段 + 证据/来源/不确定性/修改记录/待确认项） |
| 稿件 | `/app/output/methods_section.md`（或任务指定格式），含参数表与对齐正文 |

## 限制

- 只处理有材料依据的写作；不评价方法优劣，不补造材料外的数值。
- 参数表聚焦参数与来源；步骤/数据集/对照/复现等要素按材料如实写，缺失进 `missing_categories`。
- 配置解析覆盖 JSON/INI 与常见 `key: value`、`key=value` 形态；复杂嵌套 YAML/TOML 由 Agent 语义补全，脚本只提供候选。
- 正文数值对齐是启发式：报告“未对齐”数值供复核，不自动判定为错误。

## 维护

- 新增配置格式：在 `scripts/param_provenance.py` 的 `CONFIG_EXTS`/`extract_candidates` 扩展。
- 新增校验规则：在 `cmd_validate` 的 `add(...)` 处追加，并同步 `SKILL.md` 的校验清单。
- 版本与改动记录写在 `docs/METHOD.md` 末尾。
