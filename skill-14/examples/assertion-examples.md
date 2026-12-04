# 20 条断言拆解示例

> 本文件全部为**教学示意**：例句是构造的通用句式，用来演示拆解规则与字段填充；**不是任何真实论文的原文，也不是正式测试案例或预先答案**。请勿将其当作可引用的事实来源。

每条例句给出「原文句子（示意）→ 拆出的断言」，标注主体（S）、关系（R）、对象（O）、保留的条件/限定（C/Q）。

## 并列

1. **「A 与 B 均降低 X」** → 拆两条：
   - `A decreases X`；`B decreases X`。（两条同用 `relation=decreases`，各自可判真假）

2. **「方法 M 提高了准确率,并降低了推理延迟（n=100）」** → 拆两条，统计限定各带：
   - `M increases accuracy`，`qualifiers=["n=100"]`
   - `M decreases latency`，`qualifiers=["n=100"]`

3. **「30/60 名受试者达到缓解，缓解率为 50%」** → **保持一条**（数字与比例同指一组受试者）：
   - `subject=受试者队列`，`relation=has_value`，`object=缓解率 50%（30/60）`，不拆成两条。

## 因果

4. **「因为 P 表达上调，所以 Q 升高」** → 拆两条：
   - `P exhibits up-regulation`（事实断言，`has_property`/`increases`，凭证据）
   - `P causes the elevation of Q`（因果断言，主语=原因 P，宾语=结果 Q）

5. **「A 通过抑制 Z 起效」** → 拆两条，机制标推断：
   - `A exhibits therapeutic effect E`（有证据时 `direct`）
   - `A inhibits Z`，若起效与抑制的因果链为推断，标 `confidence_basis=inference`。

6. **「X 与 Y 显著相关（r=0.71, p<0.01）」** → **一条**，且关系不得写成因果：
   - `X correlates_with Y`，`qualifiers=["r=0.71","p<0.01"]`；`uncertainty.notes=["原文仅报告相关，未声明因果"]`。

## 条件

7. **「若温度在 300–400 K，材料发生相变」** → 一条：
   - `S=材料`，`R=exhibits`，`O=相变`，`conditions=["temperature 300–400 K"]`。

8. **「只有在高剂量下 X 才有效」** → 一条，条件必备：
   - `X exhibits effect`，`conditions=["only at high dose"]`；**不得**写成无条件「X 有效」。

## 让步

9. **「尽管样本量有限，A 仍降低 X」** → 主判断一条 + 背景一条（若有独立证据）：
   - `A decreases X`，`conditions=["despite limited sample size"]`
   - `研究样本量有限`，`modality=background`（仅当原文有可判依据时拆出）

10. **「X 有效，但仅在高剂量下」** → 一条（「但仅」是限定，不是独立命题）：
    - `X exhibits effect`，`conditions=["only at high dose"]`。

## 比较

11. **「X 比 Y 更有效（p<0.05, n=120）」** → 一条：
    - `X is_more_effective_than Y`，`qualifiers=["p<0.05","n=120"]`。

12. **「X 优于 Y，且副作用更少」** → 拆两条：
    - `X is_superior_to Y`
    - `X has_property fewer side effects`（若副作用更少的主语确为 X）

## 嵌套/定语

13. **「该方法（已在数据集 D 上验证）提高了准确率」** → 拆两条：
    - `该方法 increases accuracy`（主）
    - `该方法 was_validated_on D`（`modality=background`）

14. **「A 是一种可抑制 Z 的化合物」** → 拆两条（定语承载可判事实）：
    - `A is_a compound`
    - `A inhibits Z`（若抑制关系有证据）

## 指代消解

15. **「它使 X 降低（它指前句的『compound A』）」** → 主体回填：
    - `compound A decreases X`；不能回填则 `subject_unambiguous=false`，不猜测。

16. **「前者优于后者（前者=方案1，后者=方案2）」** → 拆一条，主体消解：
    - `方案1 is_superior_to 方案2`。

## 量化与限定

17. **「治疗组中位生存期为 14.3 个月（95% CI 12.1–16.5）」** → 一条，限定必留：
    - `S=治疗组`，`R=has_value`，`O=中位生存期 14.3 个月`，`qualifiers=["95% CI 12.1–16.5"]`。

18. **「在小鼠模型中，B 抑制肿瘤生长」** → 一条，体系写 scope：
    - `B inhibits tumor growth`，`scope="in mouse model"`；不写成「B 抑制肿瘤生长（泛指）。

## 关系词择取

19. **「这些数据支持 X→Y 的因果解释」** → 一条，措辞保守：
    - `data is_supported_by X` 之外更稳妥地拆为 `X correlates_with Y` 并把因果解释写 `uncertainty`；不直接写 `X causes Y`。

20. **「该结果与先前研究一致」** → 一条：
    - `S=该结果`，`R=is_consistent_with`，`O=先前研究的结果`；若「该结果」能消解到具体测量值则回填。

## 使用提示

- 每条拆出后，都要能回答：**主体是谁、关系是什么、对象是什么、在什么条件下成立、证据在哪一句（第几页/段/句）**。
- 统计量（p、CI、n、效应量）与体系（in vitro/in vivo/种群）丢失的「完整」断言，是典型过宽错误。
- 关系词拿不准时选最保守词（`affects`/`correlates_with`），并在 `uncertainty` 说明原文措辞。