# 受控词表与枚举取值

本词表约束 `assertion.relation`、`modality`、`polarity`、`confidence_basis` 与 `evidence_type` 的取值，保证导出结构可被下游程序直接解析、跨论文可比较。词表为**建议基线**，可扩展但需在 `--注` 中说明扩展词的定义；关系词选择遵从「宁可保守，不夸大」。

## 1. `relation` 受控关系词

### 1.1 事实 / 属性 / 值
- `has_property`：具有某属性（「该材料具有高导热性」）
- `has_value`：测得某数值/参数取值（「X = 3.2」）
- `is_a`：分类/类属（「Y 是一种抑制剂」）
- `exhibits`：表现出某效应/行为（「A 表现出抗炎作用」）
- `expresses`：表达某分子（基因/蛋白表达）
- `lacks`：缺乏/不具某性质（避免正向化改写）

### 1.2 关系 / 作用（方向敏感）
- `increases`：增加/升高
- `decreases`：减少/降低
- `affects`：有影响（方向不明或不打算指定方向时，最保守）
- `correlates_with`：相关（原文只报关联时，**不得**改用 `causes`）
- `causes`：导致/引起（原文明确因果措辞时才用）
- `reduces`：减少（与 `decreases` 近义，保留原文语义侧重）
- `inhibits`：抑制（机制性作用）
- `activates`：激活
- `binds_to`：结合/结合到
- `predicts`：预测（模型/指标对结局的预测关系）
- `depends_on`：依赖于

### 1.3 比较 / 等价 / 时序 / 位置
- `is_more_effective_than`：比……更有效（比较）
- `is_superior_to`：优于（性能/预后比较）
- `is_equivalent_to`：等价于
- `is_comparable_to`：与……相当
- `precedes`：先于 / `follows`：后于
- `is_part_of`：是……的组成部分
- `is_located_in`：位于

### 1.4 方法 / 操作 / 依据
- `was_measured_by`：由……测得
- `was_validated_on`：在……上验证
- `was_tested_in`：在……（体系/队列）中检验
- `uses`：使用某方法/工具
- `was_analyzed_with`：用……分析

### 1.5 状态 / 一致性
- `is_supported_by`：得到……支持
- `is_consistent_with`：与……一致
- `contradicts`：与……矛盾
- `fails_to_replicate`：未能复现

## 2. 关系词映射规则（原文措辞 → 词表）

| 原文措辞（示意） | 建议词 | 注意 |
|-|-|-|
| increase, raise, promote, up-regulate | `increases` | 保留方向 |
| decrease, lower, reduce, suppress | `decreases`/`reduces` | 需保留原限定 |
| associate with, correlate, relate | `correlates_with` | 不得升格为因果 |
| cause, lead to, result in, drive | `causes` | 仅原文明确因果时 |
| inhibit, block, antagonize | `inhibits` | 机制性关系 |
| better than, outperform, superior | `is_superior_to` | 附比较限定（效应量/显著性） |
| consists of, comprise | `is_part_of` | 部分—整体方向勿倒 |

## 3. `modality`

| 取值 | 含义 |
|-|-|
| `factual` | 原文以事实陈述（结果、数据） |
| `reported` | 转述作者/他人报告的结论（含「据报道」「此前研究认为」） |
| `hypothetical` | 假设/推测（「我们假设」「可能」） |
| `negative` | 否定性结果（未见差异、未检出） |
| `counterfactual` | 反事实/对照条件（「若无 X 则……」，少用） |
| `background` | 背景/让步从属断言 |

## 4. `polarity`

- `positive`：肯定断言
- `negative`：否定断言（包含 `lacks`/`fails_to_replicate`/「未见」等否定语义项）

## 5. `confidence_basis`

| 取值 | 含义 |
|-|-|
| `direct_quote` | `evidence.quote` 为原文逐字片段，直接承载断言 |
| `direct_paraphrase` | 忠实改写原文，未改变主体/关系/方向 |
| `inference` | 由原文显式推理一步得到的结论，必须在 `uncertainty.notes` 写推理步 |
| `reported` | 断言是原作者转述他人的观点，需在 `uncertainty` 说明转述层次 |

## 6. `evidence_type`

| 取值 | 含义 |
|-|-|
| `direct` | 片段直接陈述该断言（覆盖主体+关系+对象） |
| `indirect` | 片段只覆盖部分，需一步显式推理；`evidence.reason` 必填 |
| `assumption` | 背景假定而非原文直接证据；`evidence.reason` 必填 |

## 7. 扩展词约定

- 扩展词须用 `snake_case`，语义为「主体—关系—对象」的二元或三元谓词，方向明确。
- 在 `result.json` 的 `change_record` 或 `uncertainty` 中记录扩展词及定义。
- 同等语义优先用本词表已有词，避免近义分裂（`increases` vs `up-regulates` 选前者并保留原文限定）。