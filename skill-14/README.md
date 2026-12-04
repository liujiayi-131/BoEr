# nanopublication-assertion-mining（skill-14）

面向科研论文的 **Nanopublication 断言拆解** Skill。把结论性段落拆成逐条可判断真假的科研断言，绑定最小充分证据片段与文章来源，导出可机器读取的结构。核心突破方向为**断言拆解**（并列与因果结构、条件与限定保留），辅以证据绑定、来源元数据与质量检查。

对应赛题：`product-arena-09-0e8befd4`（阅读14｜Nanopublication）。

## 目录结构

```
SKILL.md                      本 Skill 的操作说明（入口）
README.md                     本文件：用法与资源说明
GITHUB_URL.txt                公开仓库链接
docs/
  FIELD_DICTIONARY.md         字段字典（result.json 字段定义）
  CONTROLLED_VOCAB.md         受控关系词表与枚举取值
  DECOMPOSITION_RULES.md      断言拆解逐类规则
  EVIDENCE_BINDING.md         证据最小充分性与定位方法
  QUALITY_CHECKS.md           五项质量检查的可复现判定依据
  ROBUSTNESS.md               异常输入实测（防注入、拒绝异常/缺字段、缺定位不补造）
  INNOVATION.md               三项创新点、机器可查字段与方法边界
  GAIN_VERIFICATION.md        基线 vs Skill 对照口径与诚实边界
scripts/
  nanopub_engine.py           确定性校验/ID/规范化/粒度初判/骨架生成/增益计算（标准库）
templates/
  result_template.json        result.json 模板
  comparison_template.json    comparison.json 对照模板
examples/
  README.md                   示例说明（教学示意，非正式案例）
  assertion-examples.md       20 条拆解示例（教学示意）
  case_set.md                 10 题拆解自测题集（教学示意）
  example_output.md           示意输出（非正式案例结果）
```

## 运行方式

无第三方依赖，运行环境需 Python 3（标准库）。Skill 的执行主体是 Agent（按 `SKILL.md` 规则调用材料解析与抽取）；`scripts/nanopub_engine.py` 是**确定性辅助**，用于自检：

```bash
# 由 case.json 的 output_contract 生成 result.json 骨架
python3 scripts/nanopub_engine.py scaffold --case /input/case.json --out /app/output/result.json
# 回填后做确定性校验与初判
python3 scripts/nanopub_engine.py validate --in /app/output/result.json
python3 scripts/nanopub_engine.py lint --in /app/output/result.json
python3 scripts/nanopub_engine.py normalize --in /app/output/result.json
python3 scripts/nanopub_engine.py genid --count 5
# 对照增益
python3 scripts/nanopub_engine.py gain --comparison /app/output/comparison.json
```

运行时约定（Harbor / DeepSeek Harness，详见 `SKILL.md` §1）：

- 输入：`/input/case.json`（含 `case_id`、`output_contract`、材料路径）与 `/input/task.md`；材料相对路径以 `resources.yaml` 所在目录为准。
- 输出：`/app/output/result.json`（含 `case_id`、`output_contract` 全部字段、`nanopublications`、`paper`、`quality_report` 等）；可选 `assertions.json`/`assertions.md`。
- 预算：64 次模型请求、900 秒、每响应含推理 ≤16384 token；先落盘诚实部分结果再增量改进。

## 适用范围与限制

- 适用于中英文科技论文中**可直接判真假的结论性/结果性陈述**；纯思辨、纲领性论述拆解价值有限。
- 受控词表与拆解/校验规则是确定性、可复用方法；主体消解、关系词择取、证据最小性判断是启发式，需人工复核。
- 证据与来源只取案例提供的原文材料，不引入外部检索结果；缺失值写 `null` 或标注 `field_missing`，不编造。
- 本 Skill 不内置文献数据库，不替人工对论文结论做背书。

## 与题面要求的对应

- 拆得细：`docs/DECOMPOSITION_RULES.md` + SKILL.md §4 单关系/条件保留判据 + 20 例教学拆解。
- 对得上：`docs/EVIDENCE_BINDING.md` 最小充分证据片段与直接/间接/假定三分类。
- 追得回：`docs/CONTROLLED_VOCAB.md`/`docs/FIELD_DICTIONARY.md` 的 `paper`/`provenance`/`locator_string` 链路。
- 读得懂：`templates/result_template.json` 固定 schema，`scripts/nanopub_engine.py validate` 可机器校验。
