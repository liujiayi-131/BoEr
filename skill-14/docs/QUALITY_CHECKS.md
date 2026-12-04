# 质量检查（quality-checks）

对每条断言做五项**可复现**检查，结果写 `checks`。判定依据必须是可复述的条件，不依赖主观印象。脚本 `nanopub_engine.py lint` 提供确定性初判，最终判定由 Agent 按本节规则结合上下文确认。

## 1. `granularity_ok`（断言粒度）

判定依据：

- 断言文本含**一个**关系词且无未拆的连接结构 → 通过。
- 存在下列任一 → 不通过：
  - 用 `和/以及/并且/而且`（and, as well as, in addition）连接两个独立命题；
  - 用 `因为/因此/导致`（because, therefore, lead to）连接原因与结果而两者都是可判命题；
  - 用 `但/然而/尽管`（but, however, although）连接主判断与可独立判真的让步事实；
  - 用 `比/优于`（than, superior to）同时夹带第二个独立比较判断；
  - 一个断言含多个句号分隔的命题。
- 量化值与其分母/条件同指一组对象时**不**判为过宽。

## 2. `evidence_sufficient`（证据充分性）

判定依据：

- `evidence.quote` 覆盖 `subject + relation + object`（直接）或 `evidence.reason` 声明了显式推理步（间接）→ 通过。
- 下列任一 → 不通过：
  - `quote` 为空；
  - `quote` 不含主体，或不含关系方向；
  - `assertion.text` 与 `quote` 方向/数值矛盾；
  - `indirect`/`assumption` 却未写 `evidence.reason`。

## 3. `relation_valid`（关系合法性）

判定依据：

- `relation` 在受控词表内或已按 §7 约定扩展；未把「相关」写成「因果」；未颠倒方向 → 通过。
- 下列任一 → 不通过：
  - 原文 `associated/correlated` 却被写成 `causes`；
  - 因果方向颠倒（把结果写为主语）；
  - 非受控词且未记录定义（语义不明）；
  - `modality`/`polarity` 与原文语义冲突（原文「未见差异」写成 `positive`）。

## 4. `subject_unambiguous`（主体明确性）

判定依据：

- 主体已回填具体实体，且与证据所讨论的主体一致 → 通过。
- 下列任一 → 不通过：
  - `subject` 仍是「它/该/前者」等未消解指代；
  - 同一断言把两个实体写在一个主体位置；
  - 证据讨论的是 A，断言主体却写成 B。

## 5. `source_traceable`（来源可追溯）

判定依据：

- `provenance.paper_id` 引用有效 `paper.id`；`paper` 元数据与材料实际一致；定位字段与引用可回溯（或缺口已显式标注于 `uncertainty`/`material_gaps`）→ 通过。
- 下列任一 → 不通过：
  - `paper_id` 悬空或 `paper` 缺 `title`/`source_file`；
  - 定位字段填了**材料中无法定位**的值（疑似编造页码/图号）；
  - 来源元数据（DOI 等）写了材料中没有的值。

## 6. 高频反模式速查

| 反模式 | 检出信号 | 处置 |
|-|-|-|
| 整段塞一条 | `assertion.text` 含多个句号或并列连接词 | 拆分，`change_record` 记 `split` |
| 宽断言 | 无 `scope`/`conditions` 的强结论（「X 治愈疾病」而原文是动物实验） | 补 `scope`，或 `granularity_ok=false` + 说明 |
| 相关当因果 | `relation: causes` 而证据用 associated | 改 `correlates_with`，`uncertainty` 记「原文未声明因果」 |
| 主体混淆 | 证据主体 A，断言主体 B | 改主体或标 `subject_unambiguous=false` |
| 缺来源 | 无 `paper_id`/无定位/DOI 缺失却未标注 | 补链或标 `source_traceable=false` |
| 编造限定 | p 值/样本量无出处 | 删除并标 `material_gaps`（不保留无来源数值） |

## 7. 检查输出

- 每条 `checks` 五布尔必填。
- `quality_report` 汇总各单项通过计数与 `issues`（`{assertion_id, check, reason}`）。
- 未通过 = 诚实标注，不因此整体失败；`status` 只按任务覆盖与可回溯性如实填写。