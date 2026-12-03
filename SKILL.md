---
name: writing09-parameter-source-provenance
description: 方法与实验章节写作的“参数与来源”专项 Skill：从配置文件、日志、代码与论文中抽取参数，生成带名称/取值/单位/作用对象/来源的参数溯源表，并把正文数值与表格逐条对齐；缺失、冲突、无来源的项显式标出并转成可执行的追问清单。当用户或评测输入要求撰写/补全方法与实验章节、整理实验参数、对齐正文与配置数值、或做可复现性核查时触发。
---

# 方法与实验章节写作 · 参数与来源

面向「方法与实验章节写作」的 Agent Skill，主攻**参数与来源**方向。目标不是套模板，而是建立一张**参数溯源账本**：每个进入正文的数值都能回到材料中的具体位置（文件、行、原文片段），材料里没有的数值绝不补造，冲突与缺口显式标出。

## 何时使用（触发）

- 输入给出了方法描述/实验记录材料，要求产出可复核的方法与实验章节。
- 要求把散落在配置、日志、代码、论文里的实验参数整理成结构化结果。
- 要求正文数值与配置文件/日志/代码一致，或做可复现性核查。
- 要求对材料缺失、参数无来源、版本不明、配置冲突做显式标注并转成追问。

**不触发**：纯语言润色（另用润色 Skill）、参考文献排版、与实验事实无关的格式改写、没有材料依据的内容扩写。

## 输入 / 输出契约

| 项 | 说明 |
|---|---|
| 输入 | `/input/case.json`（含 `case_id`、任务说明、`output_contract` 定义的结果字段）；`/input/task.md`（题面）；材料文件（配置、日志、代码、数据说明、论文，路径以 `case.json`/`resources.yaml` 声明或 `/input` 下实际存在者为准） |
| 工作目录 | `/app/work`（中间产物），最终结果与可编辑稿件写入 `/app/output` |
| 结果 | `/app/output/result.json`：`case_id` + `output_contract` 全部字段 + 根级 `result` 镜像 + `evidence`/`sources`/`uncertainty`/`changes`/`needs_human_confirmation` + `status` |
| 稿件 | `/app/output/methods_section.md`（或按任务指定的 `.tex`/Office 格式），内含参数表与对齐后的正文；Office/图表类产物另渲染 PDF/PNG 预览 |
| 校验 | `/app/output/verification.json`：结构、锚点、正文对齐的自动校验结果 |

`output_contract` 字段**以 `case.json` 实际声明为准**，不预设字段名；每个声明字段既要在根级给出，也要在 `result` 对象里镜像一份，兼容两种取值路径的评测器。缺字段、无法判断与运行失败要分别说明，不能混在一起。

## Workflow

按顺序执行，每步先落盘再继续，任何阶段失败都保留已产出的可诊断文件。

### 0. 读题与清点材料

1. 读 `/input/case.json`：原样记录 `case_id`；读取任务说明与 `output_contract` 的每个字段及其含义；确认要求的体裁、受众、格式。
2. 读 `/input/task.md`（若存在）：确认评分关注点与交付要求。
3. 运行 `python3 /skills/weekly-skill/scripts/param_provenance.py ingest --input /input --output /app/output --workdir /app/work`，产出 `inventory.json`（材料清单：路径、sha256、角色）与 `ledger_skeleton.json`（从配置/日志/代码抽出的参数候选）。
4. 若 `case.json` 声明的材料路径不存在，或 `/input` 下没有可读材料，**不要臆造内容**：写入 `uncertainty`，`status=partial`，并说明缺了什么、为什么影响产出。

### 1. 抽取参数，建立溯源账本

对 `ledger_skeleton.json` 里的每个参数候选，结合材料原文逐条核定，填成五元组：

| 字段 | 必填 | 要求 |
|---|---|---|
| `name` | 是 | 参数名，尽量与材料中的键名/符号一致 |
| `value` | 是 | 取值；带类型（数值/字符串/布尔/列表） |
| `unit` | 是* | 单位；无量纲写 `dimensionless`；**材料没写单位就写 `null`，不猜量纲** |
| `target` | 是 | 作用对象：该参数作用于什么（模型、优化器、数据预处理、采样、评测协议等） |
| `source` | 是 | 来源：`config` / `log` / `code` / `paper` / `author`（作者确认）/ `derived`（需在 `derivation` 里写明推导） |
| `locator` | 是 | `{file, line, section_id}` 定位；文件相对 `/input` |
| `quote` | 是 | 原文短引，必须能在材料中逐字找到 |

硬规则：
- **无来源的数值不写入 `parameters`**，转入 `missing_categories` 并生成追问。
- **单位缺失保留数值、`unit=null`**，不补量纲；影响可复现性的记入 `uncertainty`。
- **同一参数多处取值冲突**：全部保留，各带位置，标 `conflict: true`，不擅自选一个。
- 作用对象要落到具体对象，不用“实验”“系统”这类空泛词。

### 2. 生成参数表并写正文

1. 用 `templates/param_table_template.md` 的列结构生成参数表，列：参数名、取值、单位、作用对象、来源（文件:行）、置信度。
2. 撰写方法与实验章节正文（`/app/output/methods_section.md`）。写作时遵守：
   - 正文出现的**每个数值**都要在参数表里有一条来源记录；表里没有、材料里也找不到的数值不得写入正文。
   - 段落中的数值表述（单位换算、精度）与参数表一致；需要换算时在 `derivation` 写明换算关系。
   - 覆盖题面要求的六类要素：步骤、实验设置、参数、数据集与划分、对照与重复、复现与限制；本 Skill 聚焦参数，其余要素按材料如实写，缺失的进 `missing_categories`。
3. 写完后运行 `python3 /skills/weekly-skill/scripts/param_provenance.py align --input /input --workdir /app/work --manuscript /app/output/methods_section.md`，得到 `prose_numbers.json`（正文数值与参数表的对齐结果）。凡被标为“未对齐”的数值，逐条复核：有据则补表，无据则从正文删除或改写成显式占位。

### 3. 盘点缺口、冲突与追问

- `missing_categories`：按六类要素逐类盘点，写明**缺失的具体内容**与其对可复现性的影响，不用“信息不全”这类空话。
- `uncertainty`：未命中、缺字段、单位缺失、相互冲突、版本不明、扫描件无文字层等，逐条写，不删不猜。
- `needs_human_confirmation`：需要作者确认的事项，每条对应一个具体参数/事实。
- `followup_questions`：把缺口转成**指向具体参数**的问题（例：“`optimizer.lr` 在 `config.yaml:12` 为 1e-4，在 `run.log:89` 为 3e-4，最终训练采用哪个？”），不问“请补充实验细节”这类泛问题。

### 4. 落盘 result.json 并校验

1. 组装 `result.json`（结构见 `templates/result_template.json`）：
   - 根级写 `case_id`、`status`、`generated_at`、`skill_id`；
   - `output_contract` 的每个字段在根级与 `result` 中各给一份；
   - `evidence` 每条含 `claim` + `locator` + `quote` + `strength`（`direct`/`derived`/`inferred`）；
   - `sources` 每条含 `path`、`sha256`、`role`；
   - `uncertainty`、`changes`（含 `before/after/type/reason`）、`needs_human_confirmation` 如实填。
2. 运行 `python3 /skills/weekly-skill/scripts/param_provenance.py validate --input /input --output /app/output --workdir /app/work`，产出 `verification.json`。
3. 校验规则（任一不满足，`status` 不得为 `success`）：
   - `result.json` 是合法 JSON，`case_id` 与 `case.json` 一致；
   - `output_contract` 每个字段在根级与 `result` 中都存在且有值；
   - 每条 `evidence` 有 `locator` 且 `quote` 能在材料中找到；
   - 正文数值与参数表已对齐，无“未对齐且未解释”的数值。

### 5. 状态与收尾

- `status` 取 `success`（全部契约字段有据、校验全过）/ `partial`（部分产出、有缺口或校验未过）/ `failed`（无法解析或运行失败）。**不预设 success**。
- 可编辑稿件（Office/slide/diagram）除源文件外，另渲染真实 PDF/PNG 预览到 `/app/output` 供检查。
- 每次运行把 `inventory.json`、`ledger_skeleton.json`、`prose_numbers.json`、`verification.json` 一并保留在 `/app/output` 或 `/app/work`，作为可复核证据。

## 异常处理（Failure modes）

| 条件 | 处置 | status |
|---|---|---|
| 材料文件缺失/路径不对 | `uncertainty` 记缺失，说明影响；不臆造 | `partial`/`failed` |
| 配置无法解析（损坏 JSON/YAML/TOML） | 记录解析错误，降级为正则提取候选，交给人工复核 | `partial` |
| 参数无来源 | 不写入 `parameters`，进 `missing_categories` + 追问 | `partial` |
| 单位缺失 | 保留数值、`unit=null`，记 `uncertainty` | `partial` |
| 同一参数多处取值冲突 | 全部保留、`conflict: true`、生成追问 | `partial` |
| PDF 无文字层/扫描件 | 用可用 OCR 工具；不可用时标 `failed` 说明原因，不猜内容 | `partial`/`failed` |
| 输出目录不可写 | 报具体错误并保留 `/app/work` 中间产物 | `failed` |
| 时间/预算将尽 | 先写一份诚实的最小 `result.json`（`status=partial`），再增量改进 | — |

## 预算意识

单次运行预算：**64 次模型请求 / 900 秒 / 单响应 16384 tokens（含推理）**。策略：
- 优先让脚本做确定性工作（清单、哈希、配置解析、对齐扫描），减少模型往返；
- 先产出骨架与最小可交付稿，再逐项增强；
- 材料很长时按需读取（`references`/分块），不把整卷塞进上下文；
- 任何阶段失败都保留中间产物，供复跑与诊断。

## 校验清单（提交前自检）

1. `result.json` 存在且为合法 JSON，`case_id` 与输入一致。
2. `output_contract` 每个字段在根级与 `result` 中都有值。
3. 每条 `evidence` 带 `locator` 与可逐字回查的 `quote`。
4. `parameters` 每行五元组齐全，缺单位显式 `null`，冲突显式标注。
5. 正文数值已与参数表对齐，无无据数值。
6. `missing_categories`/`followup_questions` 指向具体参数，非空话。
7. `python3 -m py_compile scripts/param_provenance.py` 通过。
8. `verification.json` 的检查项逐条为 `pass`，否则 `status` 不得为 `success`。

## 最小示例

见 `examples/`：`example_input.md` 给出一组最小输入材料（标注为合成示例，非官方案例），`example_output.md` 给出对应的参数表、对齐正文与 `result.json` 关键字段（标注为示意输出）。运行 `scripts/param_provenance.py` 的调用方式见 `README.md`。
