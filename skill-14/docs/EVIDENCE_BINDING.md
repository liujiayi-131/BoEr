# 证据绑定与定位（evidence-binding）

每条断言必须绑定**最小充分**的原文证据片段与**可核验的定位**。证据只来自案例提供的原文材料，不引入材料外内容。

## 1. 最小充分片段

- 足够：片段同时覆盖断言的 `subject + relation + object`（或能显式推出三者）。
- 最短：在「足够」前提下取最短原文区间，优先完整句 / 完整从句；不要把关系词生硬切开。
- 引文忠实：`evidence.quote` 为逐字引用时，须与原文一致（含大小写、标点、上下标按可读方式转写并说明）。

判据顺序：
1. 找到直接承载断言的那一句 → 引整句或承载断言的最小完整从句。
2. 若断言跨两句组成，选承载主体与关系的句子为主证据，其余在 `reason` 说明。
3. 图/表/公式承载的数据断言：引图注/表头/公式编号 + 对应数据短语，`element` 写 `figure`/`table`/`formula`。

## 2. 直接 vs 间接 vs 假定

| `evidence_type` | 判定 | 要求 |
|-|-|-|
| `direct` | 片段直接陈述该断言 | 覆盖主体+关系+对象 |
| `indirect` | 片段只覆盖部分，需一步显式推理 | `evidence.reason` 写推理步 |
| `assumption` | 背景假定，非原文直接证据 | `evidence.reason` 必填，`uncertainty.notes` 标注 |

直接/间接的判别以**是否改变断言方向或新增材料外信息**为界：只要需补原文没写的成分（如由「抑制 Z」推出「通过抑制 Z 起效」并新增「起效」指向），即为 `indirect`，推理步必须写。

## 3. 定位字段

`evidence.location`：

| 字段 | 含义 | 缺失处理 |
|-|-|-|
| `page` | 页码（以材料页码为准） | `null` 或 `field_missing` |
| `section` | 章节标题（Introduction/Methods/Results…） | `null` |
| `paragraph` | 该章节内段落序 | `null` |
| `sentence` | 该段落内句序 | `null` |
| `figure` | 图编号（Fig. 3B） | `null` |
| `table` | 表编号（Table 2） | `null` |
| `formula` | 公式编号（Eq. 4） | `null` |

定位以**能实际取得**为准；拿不到页码就写 `null`，不猜。`provenance.locator_string` 用定位字段拼出人读串。

## 4. PDF 与扫描件

- **文本层 PDF**：用 `pdf-text-tool` 抽取并按页/段保留定位；断言证据直接从抽取文本选取。
- **版面复杂（双栏、跨页表）**：用 `pdf-render-tool` 核对段落归属，避免双栏拼接错位。
- **扫描件无反文本层**：用 `ocr-tool`；证据片段标 `evidence_type` 不变，但在 `uncertainty.notes` 写「OCR 识别，置信度有限」，关键数字/符号复核后再写，拿不准标 `uncertain`。
- PDF 只有原文、**没有预提取答案层**：不得假设标签即内容，必须读实际文件。

## 5. 找不到支撑片段

- 断言来自正文但无直接证据 → `checks.evidence_sufficient=false`，`uncertainty.notes` 写「未定位到支撑片段」。
- 若断言其实是从多段隐含的结论 → 要么拆分到有证据的单条，要么标 `confidence_basis: inference` 并写推理链。
- **不编造证据、不编造页码、不引用材料外的来源。**

## 6. 冲突处理

- 断言与证据方向/数值不一致 → 保留证据原样，`uncertainty.notes` 写「断言与证据冲突」，`checks.relation_valid=false` 或 `evidence_sufficient=false`，不强行改证据或删断言。

## 7. 每条的复核自问

1. 他人能否凭 `locator_string` 回到原文同一位置？——不能，则补定位或标缺口。
2. `quote` 是否真的说出 `subject + relation + object`？——没有，则换证据或标 `indirect`。
3. 是否新增了原文没有的成分？——有，则降为 `indirect` 并写推理步。
4. 页码/图号是否来自实际材料？——不是，则写 `null` 并标 `material_gaps`。