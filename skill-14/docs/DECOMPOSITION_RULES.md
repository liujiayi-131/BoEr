# 断言拆解规则（decomposition-rules）

目标：把一段结论性、结果性或方法有效性陈述拆成**逐条可独立判断真假**的科研断言，每条保留条件、限定与原文方向。拆解只**重新组织**原文信息，不新增、不改写事实、不颠倒因果。

## 1. 拆解总原则

1. **一个关系一条断言**：主/谓/宾单一；需要连接词串起两个可判真假的命题时，拆。
2. **条件与限定内嵌**：p 值、样本量、剂量、种群、时间窗、体系（in vitro/in vivo）跟随其断言，不丢弃。
3. **方向忠于原文**：因果不颠倒，相关不升格为因果，比较不反向。
4. **主体消解到位**：指代词回填具体实体；消解不了就标不确定，不猜。
5. **每条可回溯**：拆出后仍能在原文找到最小证据片段与位置。

## 2. 触发拆分的连接词/结构

| 结构 | 连接信号（中/英示意） | 处理 |
|-|-|-|
| 并列 | 和、与、并且、同时；and, as well as, in addition | 拆为多条 |
| 递进 | 而且、甚至；moreover, furthermore | 拆为多条 |
| 转折/让步 | 但、然而、尽管；but, however, although, while | 主判断 + 背景（见 §6） |
| 因果 | 因为、因此、导致、由于；because, therefore, lead to, due to | 事实 + 因果（见 §3） |
| 条件 | 若、当、在……条件下；if, when, under | 条件进 `conditions`，不拆开（见 §4） |
| 比较 | 比、优于、与……相比；than, compared with, superior to | 比较断言 + 限定（见 §7） |
| 嵌套/定语 | ……的、which, that（定语） | 主断言 + 背景断言（见 §8） |

## 3. 因果句

原文「因为 P，所以 Q」至少拆两条：

- `P 成立`（若 P 为独立可验证事实且有证据）：`relation` 按 P 的内容选（如 `has_value`/`increases`），`confidence_basis` 按证据。
- `P causes/increases/reduces Q`：主语 P、宾语 Q，保持方向。

细化：

- 原文「通过抑制 Z 而起效」：`A inhibits Z`（机制）+ `A exhibits E` 或 `A causes E`（效应），机制条在无法判断是否为直接证据时标 `confidence_basis: inference`。
- 原文是相关（associated/correlated/related）：只写相关关系，`uncertainty.notes` 记「原文仅报告关联，未声明因果」。
- 统计因果关系（HR/RR/OR、中介分析）：保留效应量、置信区间在 `qualifiers`；关系词用 `causes` 的仅在原文明确因果语义时。

## 4. 条件句

- 「若 C，则 X 表现 E」→ 一条：`subject=X, relation=exhibits, object=E, conditions=["C"]`。
- 「只有在 C 下 X 才 E」→ `conditions=["only when C"]`，不得降格为无条件。
- 「当温度在 300–400 K 时，材料相变为……」→ 温度进 `conditions`，`object` 是相变结果。
- 注意：条件句 ≠ 因果句。除非原文说「C 导致」，否则条件保留为条件，不写 `causes`。

## 5. 并列句

- 「A 与 B 均降低 X」→ `A decreases X` + `B decreases X`。
- 「方法 M 提高了准确率并降低了计算量」→ `M increases accuracy` + `M decreases cost`（同一主体、两个关系，拆两条）。
- 例外（保持一条）：并列项共同承载一个量化值/共同条件，拆开会切断指代。例：「30/60 例缓解，缓解率 50%」是一条。

## 6. 让步/转折句

- 「尽管 A，但 B」→ 主判断 `B`，`conditions` 加 `despite A`；若 A 是独立事实且可判真假，另拆 `A`（`modality: background`）。
- 「X 有效，但仅在高剂量下」→ 一条 `X exhibits E`，`conditions=["only at high dose"]`，「但仅」是限定不是独立命题。

## 7. 比较句

- 「X 比 Y 更有效（p<0.05, n=…）」→ `subject=X, relation=is_more_effective_than, object=Y`，统计限定进 `qualifiers`。
- 「X 与 Y 相当」→ `is_comparable_to`。
- 「X 优于 Y 且副作用更少」→ 拆：`X is_superior_to Y` + `X has_property fewer side effects`（后者主体仍是 X，若证据在）。

## 8. 嵌套从句与定语

- 「该方法（在数据集 D 上验证）提高了准确率」→
  - `该方法 increases accuracy`（主）；
  - `该方法 was_validated_on D`（背景，`modality: background`）。
- 定语从句承载可独立判真假的事实 → 拆出；只作属性修饰 → 并入 `object`/`scope`。
- 关系代词指代消解：which → 最近的名词短语；消解有歧义时标 `subject_unambiguous=false`。

## 9. 指代消解

| 指代 | 消解 |
|-|-|
| 它/其；it, its | 最近的名词短语或实体 |
| 该/上述方法、该结果；this method/result | 上文明确的方法/结果 |
| 前者/后者；the former/the latter | 上一处并列的两个实体 |
| 这项研究；our study | 本文/本研究的结论中，主体为被研究的实体，不是「本研究」 |

若回填后的主体与证据主体不一致或无法唯一确定 → `checks.subject_unambiguous=false`，`uncertainty.notes` 说明，**不猜测**。

## 10. 不允许的操作（红线）

- 不把整段摘要塞进一条断言。
- 不在无原文支持时补写数值、统计量、年份、DOI。
- 不删减 p 值/CI/样本量/「in mice」「in vitro」等限定。
- 不把「相关」写成「因果」，不颠倒因果方向。
- 不把「该研究认为/作者推测」写成无主事实。
- 不同主体的断言不合并，同主体的不同关系不压缩成一条。