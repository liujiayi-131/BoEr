# 断言拆解题集（自测用）

> 本文件为**教学自测题集**：例句是构造的通用句式，用来检验拆解规则是否掌握；**不是任何真实论文原文，也不是正式测试案例或预先答案**。每题给出「例句 → 期望拆法（要点）」，用于本地自检或给他人复用。

## 题 1（并列，应拆两条）
例句：**「A 与 B 均降低 X」**
期望：`A decreases X` + `B decreases X`，两条各自可判真假。

## 题 2（并列量化，保持一条）
例句：**「30/60 例缓解，缓解率 50%」**
期望：一条 `subject=受试者队列, relation=has_value, object=缓解率 50%（30/60）`，不拆（数字与比例同指一组）。

## 题 3（因果，拆事实 + 因果）
例句：**「因为 P 上调，所以 Q 升高」**
期望：`P exhibits up-regulation` + `P causes the elevation of Q`（主语=原因 P）。

## 题 4（相关不得写因果）
例句：**「X 与 Y 显著相关（r=0.71, p<0.01）」**
期望：一条 `X correlates_with Y`，`qualifiers=["r=0.71","p<0.01"]`；`uncertainty` 写「原文仅报告关联」。

## 题 5（条件内嵌）
例句：**「只有在高剂量下 X 才有效」**
期望：一条 `X exhibits effect`，`conditions=["only at high dose"]`；不得写成无条件。

## 题 6（让步，主判断 + 背景）
例句：**「尽管样本量有限，A 仍降低 X」**
期望：主判断 `A decreases X`（`conditions=["despite limited sample size"]`）；若「样本量有限」有独立证据，另拆 `modality=background`。

## 题 7（比较 + 统计限定）
例句：**「X 比 Y 更有效（p<0.05, n=120）」**
期望：一条 `X is_more_effective_than Y`，`qualifiers=["p<0.05","n=120"]`。

## 题 8（嵌套定语，拆主断言 + 背景）
例句：**「该方法（已在数据集 D 上验证）提高了准确率」**
期望：`该方法 increases accuracy` + `该方法 was_validated_on D`（`modality=background`）。

## 题 9（指代消解）
例句：**「它使 X 降低（它指前句的 compound A）」**
期望：主体回填 `compound A decreases X`；无法唯一确定则 `subject_unambiguous=false`，不猜测。

## 题 10（关系词保守映射）
例句：**「这些数据支持 X→Y 的因果解释」**
期望：不直接写 `X causes Y`；用 `correlates_with` 并把因果解释写进 `uncertainty`。

## 自测方式

对每题写出 `subject / relation / object / conditions / qualifiers`，再与上方要点对照；也可把结果写入 `result.json` 后运行：

```bash
python3 scripts/nanopub_engine.py validate --in result.json
python3 scripts/nanopub_engine.py lint --in result.json
```
