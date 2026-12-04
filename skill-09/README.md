# BoEr · 方法与实验章节写作 Skill（写作09）

玻尔产品周赛 · 郑大分站赛参赛 Skill：**`writing09-parameter-source-provenance`**，主攻**参数与来源**方向——从配置文件、日志、代码与论文抽取参数，生成带名称/取值/单位/作用对象/来源的参数溯源表，并把正文数值与表格逐条对齐；缺失、冲突、无来源项显式标出并转成可执行追问。

- Challenge：`product-arena-05-64faa4a2`（写作09｜方法与实验章节写作）
- 公开链接：https://github.com/liujiayi-131/BoEr
- 评分：平台用 3 个固定案例 × 3 次重复，跑基础 Agent 与加载本 Skill 的 Agent 对照（满分 100）

## 目录

```
skill-09/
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
