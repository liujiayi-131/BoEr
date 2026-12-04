# 复用说明（REUSE）

本 Skill 的各组件均可单独复用于他人稿件与学科，无需改动即可迁移到其他学科 / 语域的润色场景。

## 可直接复用的资源

| 资源 | 路径 | 复用方式 |
|-|-|-|
| 限定强度守恒词表 | `references/hedge-strength-lexicon.md` | 复制到任意润色/审校流程，作为“改动前后同档”的检查基准 |
| 语域与风格规则 | `references/register-style-guide.md` | 按目标体裁取用对应小节；新增学科惯例时在对应小节补充 |
| 术语治理规则 | `references/terminology-governance.md` | 用第 1 节字段建自己的术语表；用第 4 节做全篇一致性回扫 |
| 逐句修改说明模板 | `assets/change-log-template.md` | 复制到稿件审校，作为逐条修改记录格式 |
| 结果自检脚本 | `scripts/validate_result.py` | `python3 validate_result.py --result result.json` 做结构与数值守恒校验 |

## 迁移到新学科 / 新语域

1. 把 `SKILL.md` 中的目标语域（第 8 节）与 `references/register-style-guide.md` 对应小节，替换为该学科的投稿惯例。
2. 在 `references/hedge-strength-lexicon.md` 追加该学科的惯用限定词与强度分档。
3. 术语表按学科惯例建；不预设字段名，`output_contract` 以输入 `case.json` 实际声明为准。

## 依赖与许可

- 纯文本规则 + Python 标准库脚本，无第三方包、无网络依赖、无凭据文件。
- 术语表 / 风格规则 / 模板可自由复制到自己的稿件与学科。
