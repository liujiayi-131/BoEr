# 限定强度守恒词表（Hedge-Strength Lexicon）

> 用途：润色时逐条核对“论断强度是否被偷偷加强或削弱”。改前改后必须落在同一强度档；
> 跨档改动（无论加强或削弱）一律视为违规，除非原文本身有硬语法错误必须换词，且换词后强度不变。

## 0. 使用方式（守恒检查）

1. 从原文抽取每条论断（claim），连同其限定词、数据、结论动词。
2. 对照下表定档（弱 / 中 / 强 / 绝对）。
3. 润色后回查同一论断，确认仍落在同一档。
4. 若有跨档，立即改回同档措辞，并在 `change_log.reason` 记录“仅修正 X，强度未变”。
5. 守恒结果写入 `result.json.verification`（check=“限定强度守恒”，pass/fail + 逐条说明）。

## 1. 结论/主张强度分级

### 弱（推测 / 提示，不主张确立）
- 中文：可能、或许、也许、似乎、初步、提示、暗示、倾向、有待、尚需、在……中观察到（弱语境）
- 英文：`may, might, could, possibly, perhaps, seem, appear, suggest, indicate, hint, tend to, preliminarily, remain unclear, warrant further`

### 中（有证据，但非定论）
- 中文：表明、显示、发现、支持、与……一致、相关、伴随
- 英文：`show, find, demonstrate (弱语境), support, be consistent with, be associated with, correlate with`

### 强（明确确立）
- 中文：证实、证明、确立、确定、结果表明（强语境，需原文如此）
- 英文：`confirm, prove, establish, demonstrate (强语境), conclude, determine`

### 绝对（全称 / 必然）
- 中文：必然、一定、全部、所有、从不、绝不、唯一、首次（宣称“首次”仅在原文明确）
- 英文：`always, never, all, none, every, necessarily, uniquely, first-ever`

**规则**：`indicate/suggest`（弱）↛ `show/confirm`（中/强）；`show`（中）↛ `prove`（强）；`可能`↛`一定`；`初步表明`↛`证实`。反之亦然。只有“修正语法硬错误”时才允许换同档词。

## 2. 因果 vs 相关（不可互换）

- 因果（causal）：中文 `导致、引起、使、因为、由于、从而`；英文 `cause, lead to, result in, induce, due to, because, thereby`
- 相关（associational）：中文 `相关、伴随、关联、与……有关`；英文 `associate with, correlate with, be related to, be linked to, accompany`
- 交叉/混合表述保持原样：`可能因……而……` 的“可能”与“因”都保留。

## 3. 否定范围（不可扩大或缩小）

- `not all / 并非全部` ≠ `none / 全不`；`no / 没有` ≠ `few / 很少`。
- `cannot rule out / 不能排除` ≠ `confirmed / 证实`；`failed to detect / 未检测到` ≠ `absence / 不存在`。
- 双重否定与“尚未/未能”保留原有范围：`未能证明 X` ≠ `证明 X 不成立`。

## 4. 条件句与量词（不可替换）

- 条件：`if / unless / when / provided that / 若 / 除非 / 当` 保持逻辑结构。
- 量词：`all / most / many / some / few / none / 全部 / 多数 / 许多 / 一些 / 少数 / 无` 不换档；`大多数`≠`全部`，`部分`≠`大多数`，`少数`≠`没有`。

## 5. 数值/单位/统计量（逐字保留，仅格式可统一）

- 数字、小数、量级、单位、显著性（`p < 0.05`、`95% CI`）、效应量、百分比、样本量：数值不变，只允许统一书写格式（如 `3.20%`→`3.2%` 属格式统一，但需在 `source_mapping.action=normalized` 记录）。
- 单位不换算、不省略、不增补。

## 6. 引用编号与图表指向（不动）

- `[3]`、`(Smith et al., 2020)`、`图 2`、`Fig. 3`、`表 1`、`Table 2`、`式 (1)`、`Eq. (1)`：对应关系不变，不新增、不删除、不改编号。

## 7. 常见“过度润色”反例（禁止）

| 原文 | 错误改法 | 为什么错 |
|-|-|-|
| `may indicate` | `demonstrates` | 弱→强，跨档 |
| `was associated with` | `was caused by` | 相关→因果 |
| `未能证明` | `证明不能` | 否定范围改变 |
| `some patients` | `most patients` | 量词换档 |
| `3.2%` | `3.20%→3.2%` 可，但 `3.2` | 丢单位/丢数字 |
| `[3]` 之后新增 `[3,4]` | 新增引用 | 材料外事实 |
