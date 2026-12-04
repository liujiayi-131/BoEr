---
name: intro-related-work-writing
description: >
  写作08·引言与相关工作写作：学术论文"引言与相关工作"的写作、改写与核对。当任务要求依据科研材料产出或修改研究背景、相关工作、研究空白、贡献列表，或要求把方法/实验/结论压缩为可核对、不夸大适用范围的贡献条目、补充校准引用、核对贡献与正文图表一一对应时使用；核心方法是贡献表述的可核对压缩与四部分结构校验。不用于方法、实验、结果、讨论等正文其他章节，也不用于整篇综述或非学术文体。
---

# 引言与相关工作写作（写作08）

本 Skill 依据科研材料完成论文"引言与相关工作"四部分（研究背景、相关工作、研究空白、贡献），并以**贡献表述的可核对压缩**为突破点。核心承诺：四部分齐全且彼此承接；每个数字、术语、结论、引用都能回溯到材料位置；每条贡献都能在正文找到证据、不夸大适用范围；结果结构可被确定性脚本逐项复核。

## 1. 触发与不触发

**使用**：case 要求产出"引言"或"相关工作"章节或其任一子部分（研究背景 / 相关工作 / 研究空白 / 贡献列表），或要求改写、校对、结构化、双语转换这些内容，或要求核对引用与贡献。

**不使用**：只写方法、实验、结果、讨论章节；写整篇综述；非学术文本。

## 2. 输入 / 输出契约

| 项 | 约定 |
|---|---|
| 输入 | `/input/case.json`（含 `case_id`、任务说明、`output_contract` 结果字段定义）；`/input/task.md`（题面）；科研材料（PDF、图表、草稿、参考文献表，路径以 `case.json` 或 `environment/resources.yaml` 声明，或以 `/input` 下实际存在者为准） |
| 事实依据 | 直接读取真实文件，禁止按文件名/标签臆测内容；PDF 用 pdf-text-tool，版式/扫描件用 pdf-render-tool 或 ocr-tool |
| 工作目录 | `/app/work`（中间产物），最终结果与可编辑稿件写入 `/app/output` |
| 结果 | `/app/output/result.json`：`case_id` + `output_contract` 全部字段（根级 + `result` 子对象各镜像一份）+ `sections` + `contributions` + `references` + `sources` + `uncertainty` + `change_records` + `limits` + `needs_human_confirmation` + `status` |
| 稿件 | `/app/output/intro.md`（或 case 指定的 `.tex`/Office 格式），四部分齐全；Office/幻灯片/图另渲染 PDF/PNG 预览 |
| 校验 | `/app/output/verification.json`：结构、引用、贡献、来源的自动校验结果 |

`output_contract` 字段以 `case.json` 实际声明为准，不预设字段名；每个声明字段既要在根级给出，也要在 `result` 对象里镜像一份，兼容两种取值路径的评测器。缺字段、无法判断、运行失败分别说明，不混在一起。

## 3. 硬规则（每步遵守）

- **R1 事实与来源一致**：正文中每个数字、术语、结论、引用都能回溯到输入材料；不新增材料之外的事实。
- **R2 断言分级**：每条论断标强度——`fact`（有图表/数据）、`inference`（有逻辑链但需标注）、`judgment`（作者判断，标注"本文判断"）。不确定就降级。
- **R3 贡献可核对**：每条贡献必须定位到正文中具体的方法/实验/结果证据；无证据者不得写成贡献，移入待确认项。
- **R4 诚实标注**：材料不足、来源冲突、无法判断、需人工确认处显式标注，不填补猜测。

## 4. 工作流（顺序执行，每步先落盘再继续）

### 0. 读题与盘点材料

1. 读 `/input/case.json`：原样记录 `case_id`；读取任务说明、受众/文体/格式约束、材料路径、`output_contract` 的每个字段及其含义。
2. 读 `/input/task.md`（若存在）。
3. 清点 `/input` 下实际可读的材料文件，建立材料清单：`{path, sha256, role}`，写入 `/app/work/inventory.json`。材料缺失或打不开：不臆造，记 `uncertainty`，`status=partial`，并说明缺了什么、影响哪些产出。

### 1. 读材料、建证据清单

批量读取全部材料（PDF 正文、图表、表格、草稿、参考文献表），边读边建三张清单（见 §5 第 1 步）：方法清单、实验清单、结论清单，每条带**位置锚点**（`§4.2` / `Fig. 2(b)` / `Table 3` / `Eq. 5`，或"文件:+行号"）。

### 2. 写研究背景

从"具体问题 + 技术约束"切入，不写"近年来受到广泛关注"式空转。结构：领域脉络（已引文献支撑）→ 具体未解决问题 → 本文位置（一句过渡）。每条背景论断绑定引用；无引用的重要性判断标"本文判断"。

### 3. 写相关工作（分组比较，禁止逐篇罗列）

选 2–3 个分组维度（问题设定 / 方法路线 / 数据与评价方式 / 适用条件），分组后在同一维度上比较。每组：共同思路一句话 → 逐篇「结论 + 适用条件 + 局限」忠实转述 → 组内/组间取舍。结尾给"工作 × 维度"比较表，只写能从材料核实的项。

### 4. 写研究空白（只能由已引文献缺口推出）

每条写成：`[哪些文献] 显示了 [什么限制/冲突] → 因此缺少 [什么] → 本文 [如何对应]`。没有已引文献支撑的空白，标"作者判断，无文献支撑"，不计为严格空白。

### 5. 写贡献（五步法，见 §5）

产出正文贡献段 + 贡献—证据对照表，二者逐条同号对应。

### 6. 核对引用与事实

逐条核对引用元数据（作者、年份、来源）；"论断—引用"一一绑定；数字/术语/结论回填到 `sources`（locator + 原文 quote）。

### 7. 组装并校验

写 `/app/output/result.json`（§7 契约）与 `/app/output/intro.md`；运行 §8 两个脚本生成 `verification.json`。校验失败项：补证据 → 降级/删除 → 重跑，直到通过或如实记入 `uncertainty`。预算将耗尽时先落 `status=partial`，再增量完善。

## 5. 贡献表述五步法（核心）

### 第 1 步 证据盘点（只从正文提取）

三张清单：方法（做了什么，对应哪节）、实验（数据/设置/基线/指标，对应哪节/图/表）、结论（关键数字与结论，对应哪图/表/式）。每条带位置锚点（`§4.2` / `Table 3` / `Fig. 2(b)`）。无锚点信息不得进入贡献。

### 第 2 步 压缩成条目

每条贡献 = 单一可证伪断言：`在[条件]下，本文[做了什么/得到什么]（证据：[锚点]）`。一条一句、一句一事；不拆分凑数、不合并含糊。

### 第 3 步 范围收缩（防夸大）

- 最高级/绝对化词（首次、唯一、最优、最好、全面、state-of-the-art、first、best、only 等）→ 仅在正文有明确对比表 + 基线集 + 指标时保留，否则改为"在[列出的基线]上、[指标]优于/达到[数值]"。
- 单一数据集/设置 → 结论只对该设置成立；未与外部比较 → 不写"优于现有方法"。
- "提升 X%"→ 改为带基线的相对表述（相对什么、指标、多少）。

### 第 4 步 证据锚定与对照表

填"贡献—证据对照表"（`# | 贡献条目 | 证据位置 | 证据内容 | 适用条件 | 强度 | 状态`）。每列非空；找不到证据 → 删除贡献、移入待确认项。

### 第 5 步 回写与自检

正文贡献段与对照表同号对应；运行 `scripts/check_contributions.py` 校验。

对照表 JSON（供脚本与 result 使用）：

```json
{"contributions": [
  {"id": "C1", "claim": "…", "evidence_loc": "§4.2 / Table 3",
   "evidence_content": "…", "scope": "数据集D、设置S",
   "strength": "fact", "status": "verified"}
]}
```

`strength` ∈ {fact, inference, judgment}；`status` ∈ {verified, pending}，pending 必带 `pending_reason`；最高级词必带 `basis`。

## 6. 各节写作要点（快速版）

- **背景**：脉络 → 具体未解决问题 → 本文位置；句句绑引用。
- **相关工作**：分组 + 同维比较 + 比较表；转述忠实（结论+条件+局限），不替他文拔高。
- **空白**：由已引文献缺口推出，每条写清来源文献与本文对应。
- **贡献**：用 §5 方法，与正文方法/实验/结论一一对应。

详细规则见 `references/section-writing-guide.md`、`references/contribution-method.md`。

## 7. result.json 契约

```json
{
  "case_id": "<原样回填>",
  "status": "success | partial | failed",
  "output_contract": { "<原样回填 contract 字段>" },
  "result": { "<output_contract 字段镜像，评测器可能在此取值>" },
  "sections": {
    "background": "<研究背景成稿>",
    "related_work": "<相关工作成稿>",
    "gap": "<研究空白成稿>",
    "contributions": "<贡献成稿>"
  },
  "contributions": [ { "id": "C1", "claim": "…", "evidence_loc": "…", "evidence_content": "…", "scope": "…", "strength": "fact", "status": "verified" } ],
  "references": [ { "id": "ref-1", "authors": "…", "year": "…", "source": "…", "locator": "材料位置", "checked": true } ],
  "sources": [ { "claim": "…", "locator": { "file": "…", "section": "…", "quote": "…" }, "strength": "direct" } ],
  "artifacts": [ { "path": "intro.md", "kind": "markdown", "description": "成稿" } ],
  "change_records": [ { "before": "…", "after": "…", "reason": "…" } ],
  "uncertainty": [ "…" ],
  "limits": [ "…" ],
  "needs_human_confirmation": [ "…" ],
  "verification": { "contribution_check": "pass", "manuscript_check": "pass" },
  "errors": []
}
```

- `status`：`success`（契约齐全 + 校验通过）；`partial`（有缺口，`limits`/`uncertainty` 写清）；`failed`（关键材料缺失或无法完成，`errors` 写清）。
- `artifacts` 只列真实存在的文件（相对 `/app/output`）。
- `sources` 的 `quote` 必须能在材料中逐字找到；找不到就标 `missing_material`，不补造。
- 模板见 `templates/result-json-template.json`；字段以实际 `output_contract` 为准。

## 8. 依赖与校验脚本

依赖：Python 3（标准库）、pdf-text-tool / pdf-render-tool / ocr-tool、office-renderer / latex-compiler（按需）。

```bash
# 贡献条目校验（字段/枚举/锚点/最高级词 basis/重复）
python3 scripts/check_contributions.py /app/output/result.json   # 或对照表专用 JSON
# 结构与引用完整性校验（contact 字段、四部分、引用元数据、来源 locator、artifacts 存在性）
python3 scripts/check_manuscript.py /app/output/result.json /app/output/intro.md
```

两脚本均纯标准库、确定性执行；任一 ERROR → exit 非 0，结果写入 `/app/output/verification.json`。先放脚本与数据到可写目录再运行。

## 9. 异常处理

| 情形 | 处置 |
|---|---|
| 材料缺失/打不开 | 不补造；status 降级，uncertainty 记缺失项与影响，能做的照做 |
| 文献库为空 | 相关工作/引用按"无可引用材料"处理并显式标注，不编造文献 |
| 引用查不到原文 | 保留作者自述并标"未能核对原文"，不写材料外细节 |
| 引用格式未知 | 用统一默认格式，change_records 注明"格式假设，可改" |
| 语言切换 | 术语与数字不变；专名首次附原文；不确定译法标注 |
| 空白无文献依据 | 不硬造空白，标"本文判断的潜在方向" |
| 贡献无证据 | 删除并移入待确认项；不夸大 |
| 预算将耗尽 | 先写 partial 结果与已完成正文，再增量完善 |
| 输出需 Office/图 | 生成可编辑源文件 + 渲染 PDF/PNG 预览 |

## 10. 最小调用示例（示意，非正式案例）

输入（示意 `/input/case.json` 摘要）：

```json
{"case_id": "demo-1",
 "task": "依据材料起草引言与相关工作，并给出可核对贡献列表",
 "audience": "期刊论文", "language": "zh-CN",
 "output_contract": {"manuscript": "string", "result": "object"},
 "material_paths": ["/input/paper.pdf", "/input/refs.bib"]}
```

调用：按 §4 工作流执行；产出 `/app/output/intro.md`、`/app/output/result.json`、`/app/output/verification.json`。

示意输出（`result.json` 摘要，标注为示例）：

```json
{"case_id": "demo-1", "status": "success",
 "sections": {"background": "…", "related_work": "…", "gap": "…", "contributions": "…"},
 "contributions": [
   {"id": "C1", "claim": "在数据集D上，本文方法相较基线B将指标M提升X%",
    "evidence_loc": "§4.2 / Table 3", "evidence_content": "M: B=.., Ours=..",
    "scope": "数据集D、设置S", "strength": "fact", "status": "verified"}],
 "uncertainty": [], "change_records": []}
```

其余字段见 `output_contract`；本示例仅说明接口与流程。