# 字段字典（Nanopublication JSON）

本字典定义 `result.json` 中 `nanopublications[]` 的结构字段。字段可增不可减：`output_contract` 声明的字段必须全量回填；本字典字段为通用骨架，二者冲突时**以 `output_contract` 为准**，但 `case_id`、`status`、`nanopublications`、`paper` 与 `quality_report` 为本 Skill 固定产出。

## 1. 顶层

| 字段 | 类型 | 必填 | 含义与取值 |
|-|-|-|-|
| `case_id` | string | 是 | 来自 `case.json`，原样保留 |
| `status` | string | 是 | `success`（覆盖任务且可回溯）/`partial`（部分完成，须写 `limits`）/`failed`（须写原因） |
| `output_contract` | object | 是 | 逐字段回填 `case.json` 中的 `output_contract`；缺失字段写 `null` 并在 `uncertainty` 说明 |
| `paper` | object | 是 | 来源论文元数据（见 §2） |
| `nanopublications` | array | 是 | 断言条目列表（见 §3） |
| `quality_report` | object | 否 | 质量汇总（见 §4），建议保留 |
| `change_record` | array | 否 | 拆解/修正操作记录，便于复核 |
| `uncertainty` | string[] | 否 | 全局不确定项 |
| `material_gaps` | string[] | 否 | 材料缺失/不可访问说明 |
| `limits` | string | 否 | 部分完成/失败时的缺口说明 |

## 2. `paper`（来源元数据）

| 字段 | 类型 | 必填 | 说明 |
|-|-|-|-|
| `id` | string | 是 | 论文稳定标识（如 `np-paper-1`） |
| `title` | string | 是 | 实际题名 |
| `authors` | string[] | 是 | 作者姓名，按材料原样 |
| `year` | int\|null | 否 | 发表年；缺失写 `null` |
| `venue` | string\|null | 否 | 期刊/会议/预印本平台 |
| `version` | string\|null | 否 | 预印本 vN / 正式版 / 修订，用于区分同文多版本 |
| `identifiers` | object | 否 | `{"doi": "...","arxiv":"...","pmid":"..."}`；只写材料中实际出现的值，缺失写 `null` |
| `source_file` | string | 是 | 材料中的实际文件名 |

## 3. `nanopublications[]`（断言条目）

### 3.1 `assertion`

| 字段 | 类型 | 必填 | 含义 |
|-|-|-|-|
| `id` | string | 是 | 断言稳定标识，如 `a1`；全文唯一 |
| `text` | string | 是 | 单条、自洽、可判真假的断言文本；含条件与限定，指代已消解 |
| `subject` | string | 是 | 断言主体（实体、方法、化合物、现象……） |
| `relation` | string | 是 | 受控关系词，取值见 `docs/CONTROLLED_VOCAB.md` |
| `object` | string | 是 | 断言对象（属性、结果、数值、另一实体……） |
| `conditions` | string[] | 否 | 使断言成立的显式条件（剂量、温度、种群、时间窗、「仅在 C 下」） |
| `scope` | string\|null | 否 | 领域/种群/实验体系限定（`in mice`、`in vitro`、`single-center`） |
| `qualifiers` | string[] | 否 | 统计与量化限定（p 值、CI、效应量、样本量） |
| `modality` | string | 是 | `factual`/`reported`/`hypothetical`/`negative`/`counterfactual`/`background` |
| `polarity` | string | 是 | `positive`/`negative` |
| `confidence_basis` | string | 是 | `direct_quote`/`direct_paraphrase`/`inference`/`reported` |

### 3.2 `evidence`

| 字段 | 类型 | 必填 | 含义 |
|-|-|-|-|
| `quote` | string | 是 | 最小充分原文片段（覆盖主体+关系+对象） |
| `evidence_type` | string | 是 | `direct`/`indirect`/`assumption` |
| `location` | object | 是 | `{page, section, paragraph, sentence, figure, table}`，无法取得的值写 `null` |
| `reason` | string | 否 | `indirect`/`assumption` 时说明推断步，或说明为何该片段最充分 |

### 3.3 `provenance`

| 字段 | 类型 | 必填 | 含义 |
|-|-|-|-|
| `paper_id` | string | 是 | 引用 `paper.id` |
| `element` | string | 是 | 证据所在元素：`sentence`/`figure`/`table`/`formula`/`reference` |
| `locator_string` | string | 是 | 人读定位串，如 `p.3, Results, ¶2, s.1` 或 `Fig. 4B` |

### 3.4 `uncertainty` 与 `checks`

| 字段 | 类型 | 必填 | 含义 |
|-|-|-|-|
| `uncertainty.has` | bool | 是 | 该条是否有不确定项 |
| `uncertainty.notes` | string[] | 否 | 不确定项说明 |
| `checks.granularity_ok` | bool | 是 | 单关系、无未拆并列/因果/让步/比较 |
| `checks.evidence_sufficient` | bool | 是 | 证据覆盖主体与关系且方向一致 |
| `checks.relation_valid` | bool | 是 | 关系词在词表内、未夸大/倒向 |
| `checks.subject_unambiguous` | bool | 是 | 主体已消解且与证据主体一致 |
| `checks.source_traceable` | bool | 是 | 定位与来源元数据齐全或缺口已标 |

## 4. `quality_report`

| 字段 | 类型 | 含义 |
|-|-|-|
| `checked` | int | 检查条目数 |
| `passed` | int | 五项全通过条目数 |
| `granularity_ok` / `evidence_sufficient` / `relation_valid` / `subject_unambiguous` / `source_traceable` | int | 各单项通过计数 |
| `issues` | object[] | 未通过条目的 `{assertion_id, check, reason}` 清单 |

## 5. 缺失值约定

- 可空字段统一写 `null`，不写占位字符串（`"N/A"`、`""`）。
- 材料有但未提取到的字段，写 `field_missing`（字符串），并在 `uncertainty`/`material_gaps` 说明。
- 任何「未报告/无法判断」都必须显式记录，不得写成已确认事实。