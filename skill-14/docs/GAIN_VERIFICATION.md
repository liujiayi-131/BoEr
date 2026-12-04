# 增益可验证（基线 vs Skill 对照）

评分项「使用增益」要求证明：**相同论文材料、相同工具权限下，加载本 Skill 后相比基础 Agent 改善了断言质量与证据质量**。对照由平台固定案例 + 固定白板完成；本 Skill 在产物侧额外提供一份**可复核的对照记录**，把增益落实到可数指标，避免只靠文字自述。

## 1. 对照口径

| 维度 | 基线（未加载 Skill 的典型表现） | Skill 输出 |
|---|---|---|
| 断言粒度 | 整段/整句塞一条 | 单关系、条件与限定保留，逐条可判真假 |
| 证据绑定 | 无或整段引文 | 最小充分片段 + 直接/间接/假定三分类 |
| 来源可回溯 | 无定位/无来源元数据 | `locator_string` + `paper` 元数据 + 标识符 |
| 可机器读 | 自由文本 | `result.json` 固定 schema，`validate` 通过 |

## 2. 落地方式

1. Agent 按 `SKILL.md` 完成 `result.json` 后，用 `templates/comparison_template.json` 生成 `comparison.json`。
2. 对每个固定案例记录：
   - `baseline.naive_output`：该段若不拆解、不绑证据，基础 Agent 的典型单条输出（**照白板口径如实写**，不虚构具体答案）。
   - `skill_output`：本 Skill 实际产出的 `assertion_count`、`evidence_bound`、`location_traced`、`quality_checks_passed`。
3. 用 `scripts/nanopub_engine.py gain --comparison comparison.json` 计算 `gain.assertion_granularity_delta`、`evidence_binding_delta`、`traceability_delta`（若实现该子命令）；未实现时按模板手填 `gain.notes`。

## 3. 诚实边界

- `comparison.json` 是**对照记录**，不是正式案例答案；正式案例、白板与测评结果由平台提供。
- 无法取得基线时，`baseline.naive_output` 写 `"unavailable"`，`gain.notes` 写「基线由平台白板提供」，**不编造对照数字**。
- 增益只声明「本 Skill 拆得更细 / 证据绑定与定位可机器校验」，不声明「本 Skill 的结论更正确」——后者由平台固定案例评分判定。
