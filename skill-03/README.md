# BoEr · 文献翻译 Skill（阅读03）

玻尔产品周赛 · 郑大分站赛参赛 Skill：**`literature-translation`**，主攻**术语表驱动的段落级双语对照翻译 + 术语一致性机械核验 + 译文自检**——同一术语在标题/摘要/正文/图注/结论中锁定同一译名（术语表被脚本真正执行），长文跨页/跨栏/跨章节不漏段、不重复、不错位，数字/单位/公式/图表编号/文献引用/否定与限定关系逐项保留并自检，每段译文回指原文并说明译法依据。

- Challenge：`product-arena-01-5a9928c1`（阅读03｜文献翻译）
- 公开链接：https://github.com/liujiayi-131/BoEr
- 评分：平台用 3 个固定案例 × 3 次重复，跑基础 Agent 与加载本 Skill 的 Agent 对照（满分 100）

## 目录

```
skill-03/
├── SKILL.md                        Skill 本体（六阶段流程、四大规则、异常处理、预算）
├── README.md                       本文件
├── GITHUB_URL.txt                  公开仓库链接（供赛事生态项使用）
├── references/                     详细规则：术语抽取锁定 / 分段 / 核验清单 / result.json schema
├── scripts/
│   ├── verify_terms.py             术语一致性机械核验（纯标准库，防注入，无副作用）
│   └── quality_report.py           译文质量自评（覆盖率/要素/术语一致率/可核验率/缺口）
├── templates/
│   ├── glossary.json               术语表模板
│   └── result.json                 result.json 骨架
├── examples/
│   └── minimal-example.md          最小调用示例（标注为示意，非官方案例）
└── docs/
    └── ROBUSTNESS.md               异常输入 / 防注入实测记录
```

## 依赖

- Python 3.7+，仅标准库（`json/sys/collections`），无第三方包、无网络依赖。
- PDF 无文字层时需要平台提供的 `pdf-render-tool` + `ocr-tool`；本 Skill 不内置 OCR。
- 运行环境工具（平台预装）：`pdf-text-tool`、`pdf-render-tool`、`ocr-tool`、`latex-compiler`、`office-renderer`、`scientific-python`。

## 调用

1. 读 `/input/case.json` 与 `/input/task.md`，确定任务边界、翻译方向与 `output_contract` 字段。
2. 读取真实材料（PDF 用 `pdf-text-tool`；无文字层用 `pdf-render-tool` + `ocr-tool`）。
3. 解析文档结构，按 `references/segmentation-rules.md` 分配稳定段号。
4. 按 `references/terminology-guidelines.md` 抽取术语、锁定译名，写入 `/app/work/glossary.json`。
5. 分段翻译（携带术语表 + 前段上下文），产出 `/app/work/bilingual_alignment.json`。
6. 运行 `python3 scripts/verify_terms.py glossary.json bilingual_alignment.json` 核验术语一致性，并按 `references/verification-checklist.md` 做关系要素自检。
7. 运行 `python3 scripts/quality_report.py result.json` 自评覆盖率/要素覆盖/术语一致率/可核验率，补齐缺口直到硬性门槛通过。
8. 按 `references/output-schema.md` 组装 `/app/output/result.json`（含 `case_id` + `output_contract` 全字段 + `quality` 指标 + 诚实状态）。

本地复现核验（不依赖平台）：

```bash
python3 scripts/verify_terms.py templates/glossary.json examples/bilingual_alignment.json
```

## 关键方法

- **术语表驱动**：术语表是执行约束而非提示建议，`verify_terms.py` 机械校验保证译名统一，译名变更全篇回填并记录。
- **段落级对齐**：稳定段号 `S<节>.<段>` 与原文一一对应，支持定位回看与逐段修改。
- **关系要素保护**：数字、单位、公式、图表编号、文献引用标记、否定与限定条件原样保留并逐项自检。
- **诚实标注**：译不准/无法判断处标 `uncertain`，未报告/冲突/缺失分别写入 `evidence`，不把推断写成事实。

## 限制

- 忠实翻译工作流，**不替代领域专家的术语审定与最终校对**；机械校验只保证"译名统一"，不评判"译名优劣"。
- 公式/表格为图片、扫描件模糊、参考文献无法解析时只做保留/标注，不臆造内容。

## 失败处理

- 见 `SKILL.md` 的"异常处理"表；预算耗尽时立即保存 `partial` 状态的 `result.json`。
- 自查：`references/verification-checklist.md`（逐项打勾）+ `scripts/verify_terms.py`（机械核验术语一致性）+ `scripts/quality_report.py`（量化完整性与可核验率）。
