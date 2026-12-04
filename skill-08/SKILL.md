---
name: intro-related-work-writing
description: >
  写作08·引言与相关工作写作：学术论文"引言与相关工作"的写作、改写与核对。当任务要求依据科研材料产出或修改研究背景、相关工作、研究空白、贡献列表，或要求把方法/实验/结论压缩为可核对、不夸大适用范围的贡献条目、补充校准引用、核对贡献与正文图表一一对应时使用；核心方法是贡献表述的可核对压缩。不用于方法、实验、结果、讨论等正文其他章节，也不用于整篇综述或非学术文体。
---

# 引言与相关工作写作（写作08）

本 Skill 指导 Agent 依据科研材料完成论文"引言与相关工作"四部分（研究背景、相关工作、研究空白、贡献），并以**贡献表述的可核对压缩**为突破点：把方法、实验和结论压缩成可逐条回到正文证据的贡献条目，保证每条贡献都有对应证据、不夸大适用范围。核心顺序：**先把正文写好，再补来源与校验**——正文质量是第一优先级。

## 1. 适用范围

**使用**：case 要求产出"引言"或"相关工作"章节或其任一子部分（研究背景 / 相关工作 / 研究空白 / 贡献列表），或要求改写、校对、结构化、双语转换这些内容，或要求核对引用与贡献。

**不使用**：只写方法、实验、结果、讨论章节；写整篇综述；非学术文本。

## 2. 运行环境与输入

- 原始输入：`/input/case.json`（含 `case_id`、任务说明、受众/文体/格式约束、材料路径、`output_contract` 结果字段）与 `/input/task.md`（题面）。科研材料（PDF、图表、草稿、参考文献表）按 case 指定的路径读取。
- **必须读取真实文件内容**，禁止根据文件名或标签臆测内容；PDF 用 pdf-text-tool，版式/扫描件用 pdf-render-tool 或 ocr-tool。
- 工作目录 `/app/work`；最终结果与可编辑稿件写入 `/app/output`。
- 预算约 64 次模型请求、900 秒、单次响应 ≤16384 token。**优先保证正文质量**，来源整理与校验放在正文之后、量力而行。

## 3. 硬规则（每步遵守）

- **R1 事实与来源一致**：正文中每个数字、术语、结论、引用都能回溯到输入材料；不新增材料之外的事实。
- **R2 断言分级**：每条论断标强度——`fact`（有图表/数据）、`inference`（有逻辑链但需标注）、`judgment`（作者判断，标"本文判断"）。不确定就降级。
- **R3 贡献可核对**：每条贡献必须定位到正文中具体的方法/实验/结果证据；无证据者不得写成贡献，移入待确认项。
- **R4 诚实标注**：材料不足、来源冲突、无法判断、需人工确认处显式标注，不填补猜测。

## 4. 工作流（顺序执行）

1. **读输入**：读 `/input/case.json`，原样记录 `case_id`，提取任务说明、受众/文体/格式约束、材料路径、`output_contract` 的每个字段名。一次读全。
2. **读材料**：批量读取全部材料（PDF 正文、图、表、草稿、参考文献表），边读边建立**证据清单**（§5 第 1 步的三张清单，每条带位置锚点）。
3. **写四部分正文**：按"研究背景 → 相关工作 → 研究空白 → 贡献"顺序成稿（§6），写进 `/app/output/intro.md`（或 case 指定格式）。这是主交付物，先保证完整、正确、可直接进入论文。
4. **补来源与引用**：把数字/术语/结论回填到来源映射；逐条核对引用元数据（作者、年份、来源）与"论断—引用"绑定（references/citation-verification.md）。
5. **组装 result.json**：按 §7 写 `/app/output/result.json`，包含四部分正文的结构化结果 + 来源 + 贡献对照 + 不确定性 + 修改记录。
6. **轻量自检**：运行 §8 的 `check_contributions.py` 校验贡献条目；失败项在正文里补证据或降级，来不及逐条修正就记入 `uncertainty`，**不循环打磨**。
7. **预算保护**：完成第 2 步后立刻写一版 `status=partial` 的 result.json 与已完成正文，再增量完善。宁可交付部分真实结果，不编造完整结果。

## 5. 贡献表述五步法（核心）

**第 1 步 证据盘点**（只从正文提取，不依赖作者自述）。三张清单：

- 方法清单：本文提出/采用了什么（模型、算法、数据、流程、工具），各对应哪一节。
- 实验清单：跑了什么实验、在什么数据上、与哪些基线比较、什么指标，各对应哪一节/图/表。
- 结论清单：关键数字与结论（含条件、对比关系、误差），各对应哪一图/表/式。

每条证据必须有**位置锚点**（`§4.2`、`Table 3`、`Fig. 2(b)`、`Eq. 5`）。无锚点的信息不得进入贡献。

**第 2 步 压缩成条目**。每条贡献 = 单一可证伪断言：

> 在 **[适用范围/条件]** 下，本文 **[做了什么/得到什么]**（证据：**[位置锚点]**）。

方法型贡献写"做了什么"，结论型贡献写"得到什么"（必须带条件）。一条一句、一句一事；不拆分凑数、不合并含糊。

**第 3 步 范围收缩（防夸大）**：

- 最高级/绝对化词（首次、首创、唯一、最优、最好、全面、state-of-the-art、first、best、only 等）→ 仅在正文有明确对比表 + 基线集 + 指标时保留，否则改为"在[列出的基线]上、[指标]优于/达到[数值]"。
- 单一数据集/设置 → 结论只对该设置成立；未与外部比较 → 不写"优于现有方法"。
- "提升 X%"→ 改为带基线的相对表述。

**第 4 步 证据锚定与对照表**。填"贡献—证据对照表"（`# | 贡献条目 | 证据位置 | 证据内容 | 适用条件 | 强度 | 状态`，模板见 templates/contribution-table-template.md）。某条找不到证据 → 从贡献列表删除，移入待确认项。

**第 5 步 回写与自检**。正文贡献段与对照表逐条同号对应；运行 `check_contributions.py` 校验。

对照表 JSON（供脚本与 result 使用）：

```json
{"contributions": [
  {"id": "C1", "claim": "…", "evidence_loc": "§4.2 / Table 3",
   "evidence_content": "…", "scope": "数据集D、设置S",
   "strength": "fact", "status": "verified"}
]}
```

`strength` ∈ {fact, inference, judgment}；`status` ∈ {verified, pending}，pending 必带 `pending_reason`；最高级词必带 `basis`。

## 6. 各节写作要点

- **研究背景**：脉络 → 具体未解决问题 → 本文位置；句句绑引用；无引用的重要性判断标"本文判断"。
- **相关工作**：先分组再比较（分组维度选 2–3：问题设定 / 方法路线 / 数据与评价方式 / 适用条件），禁止按时间/作者逐篇罗列；每组"共同思路一句话 → 逐篇「结论+适用条件+局限」忠实转述 → 同维取舍"，结尾给"工作 × 维度"比较表。
- **研究空白**：只能由已引文献缺口推出（共同限制、未覆盖场景、相互冲突）；每条写清"哪些文献显示了什么限制 → 缺什么 → 本文如何对应"；无文献支撑标"作者判断，无文献支撑"。
- **贡献**：用 §5 方法产出，与正文方法/实验/结论一一对应。

详细规则见 `references/section-writing-guide.md`、`references/contribution-method.md`。

## 7. 交付物与 result.json

写入 `/app/output`：

1. **可编辑正文** `intro.md`（或 case 指定的 `.tex`/Office 格式）：四部分齐全、可直接进入论文。Office/幻灯片/图产物另渲染 PDF/PNG 预览。
2. **`result.json`**：以 `/input/case.json` 的 `output_contract` 为准，**原样保留其全部字段名**并填值；缺失字段按类型置空或 `null`，并在 `uncertainty` 说明。结构建议如下（额外字段按契约补充）：

```json
{
  "case_id": "取自 /input/case.json",
  "status": "ok | partial | failed",
  "sections": {
    "background": "研究背景成稿",
    "related_work": "相关工作成稿",
    "gap": "研究空白成稿",
    "contributions": "贡献成稿"
  },
  "contributions": [ { "id": "C1", "claim": "…", "evidence_loc": "…", "evidence_content": "…", "scope": "…", "strength": "fact", "status": "verified" } ],
  "sources": [ { "claim": "数字/术语/结论", "where": "材料位置", "quote": "原文片段" } ],
  "uncertainty": [ "缺口/冲突/待确认项" ],
  "change_records": [ { "before": "…", "after": "…", "reason": "…" } ],
  "deliverables": [ "intro.md" ]
}
```

若评测器可能从 `result` 子对象取值，可把 `output_contract` 字段在 `result` 里再镜像一份；不确定时两个位置都写，成本很低。模板见 templates/result-json-template.json（以实际契约为准）。

## 8. 依赖与脚本

- 运行时依赖：Python 3（标准库）、pdf-text-tool / pdf-render-tool / ocr-tool、office-renderer / latex-compiler（按需）。
- 确定性校验脚本 `scripts/check_contributions.py`（标准库，无第三方依赖）：

```bash
python3 scripts/check_contributions.py <result.json 或对照表 JSON>
```

校验：贡献条目必填字段、`strength`/`status` 取值、`evidence_loc` 锚点、最高级词需 `basis`、重复条目、id 唯一。有 ERROR 时 exit 非 0。运行一次即可，剩余问题记 `uncertainty`。

## 9. 异常处理

| 情形 | 处置 |
|---|---|
| 材料缺失/打不开 | 不补造；status 降级，uncertainty 记缺失项与影响，能做的照做 |
| 文献库为空 | 相关工作/引用按"无可引用材料"处理并显式标注，不编造文献 |
| 引用查不到原文 | 保留作者自述并标"未能核对原文"，不写材料外细节 |
| 引用格式未知 | 用统一默认格式，change_records 注明"格式假设，可改" |
| 语言切换 | 术语与数字不变；专名首次附原文；不确定译法标注 |
| 空白无文献依据 | 不硬造空白，标"本文判断的潜在方向" |
| 贡献无证据 | 从贡献列表删除，移入待确认项；不夸大 |
| 预算将耗尽 | 先写 partial 结果与已完成正文，再增量完善 |
| 输出需 Office/图 | 生成可编辑源文件 + 渲染 PDF/PNG 预览 |

## 10. 最小调用示例（示意，非正式案例）

**输入**（示意 `/input/case.json` 摘要）：

```json
{"case_id": "demo-1",
 "task": "依据材料起草引言与相关工作，并给出可核对贡献列表",
 "audience": "期刊论文", "language": "zh-CN",
 "output_contract": {"manuscript": "string", "result": "object"},
 "material_paths": ["/input/paper.pdf", "/input/refs.bib"]}
```

**调用**：Agent 按 §4 工作流执行，产出 `/app/output/intro.md` 与 `/app/output/result.json`。

**示意输出**（标注为示例，非正式案例结果）：

```json
{"case_id": "demo-1", "status": "ok",
 "sections": {"background": "…", "related_work": "…", "gap": "…", "contributions": "…"},
 "contributions": [
   {"id": "C1", "claim": "在数据集D上，本文方法相较基线B将指标M提升X%",
    "evidence_loc": "§4.2 / Table 3", "evidence_content": "M: B=.., Ours=..",
    "scope": "数据集D、设置S", "strength": "fact", "status": "verified"}],
 "uncertainty": [], "change_records": []}
```

其余字段见 `output_contract`；本示例仅说明接口与流程。