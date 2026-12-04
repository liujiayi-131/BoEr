# 译文核验自检清单

翻译完成后，逐段执行以下自检；问题项计入 `verification.issues`，需人工确认项计入 `verification.human_review_list`。

## 1. 术语一致性

- [ ] 标题、摘要、正文、图注、结论中同一术语使用同一锁定译名。
- [ ] 缩写与全称绑定，全篇统一（首现处给出全称，其后统一缩写）。
- [ ] 运行 `scripts/verify_terms.py`，无"锁定译名未出现 / 出现异名变体 / 源语残留"的不一致项。

## 2. 数字、单位与符号

- [ ] 数值与原文一致（不四舍五入、不换算单位、不增删小数位）。
- [ ] 单位与数量级一致（如 `µm`、`nM`、`keV`、`10⁻³`）；需换算时明确标注换算依据，否则原样保留。
- [ ] 正负号、百分号、上下标、区间（`±`、`–`）与原意一致。

## 3. 公式与编号

- [ ] 公式保持原式（LaTeX 原样保留），编号 `Eq(n)` 与原文一致。
- [ ] 变量符号、希腊字母、上下标不混淆。
- [ ] 图表编号 `Fig. n` / `Table n` 与原文一致，题注与表头完整翻译。

## 4. 文献引用标记

- [ ] `[n]` / `(作者, 年)` 等引用标记原样保留，编号不变。
- [ ] 参考文献条目按原文保留（作者、题名、期刊、卷期页不增删），无法解析的条目标注。

## 5. 否定与限定关系

- [ ] 否定词（not/no/never/without）未被遗漏或误译成肯定。
- [ ] 限定词（only/unless/except/at least/up to/predominantly/mostly）如实保留，范围不放大不缩小。
- [ ] 条件、因果、让步（because/although/despite/however/thus/therefore）关系未颠倒或减弱。

## 6. 指代关系

- [ ] 代词（this/these/it/they/其/该/前者/后者）的指代对象明确；歧义处还原为具体对象或加注。
- [ ] 跨句、跨段指代在翻译后仍指向同一对象。

## 7. 完整性与对齐

- [ ] 段号与原文一一对应：不漏段、不重复、不错位。
- [ ] 图表题注、表头、公式、文献引用单独对齐，编号一致。

## 8. 诚实标注

- [ ] 译不准、无法判断、OCR 模糊处标 `uncertain: true` 并写明原因。
- [ ] 未报告/材料缺失/冲突处写入 `evidence`，不写成事实。
- [ ] `status` 与实际完成度一致（`success`/`partial`/`unable`/`refused`）。

## 输出格式

```json
{
  "verification": {
    "passed": ["术语一致性", "数字单位", "公式编号"],
    "issues": [
      {"segment_id": "S2.3", "type": "term_inconsistent", "detail": "…", "fixed": true}
    ],
    "human_review_list": [
      {"segment_id": "S4.1", "type": "formula_image", "detail": "公式为图片，译文按图重建，待人工核验"}
    ]
  }
}
```
