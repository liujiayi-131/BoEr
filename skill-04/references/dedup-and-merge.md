# 文献去重与条目归并

## 1. 去重键（按优先级）

1. **DOI 键**：`doi.lower().strip()`；去除 URL 前缀（`https://doi.org/`、`doi:`）。DOI 相同必为同一文献。
2. **题名键**：归一化题名——转小写、全角→半角、去标点（`. , : ; - _ /` 与引号）、去多余空白、去冠词（英文前导 `a/an/the`）。中英文题名需语义判断：英文题名与其中文译名无法纯字符串归一，需核对作者+年份+卷期页。
3. **作者-年键**：第一作者姓氏（中文取姓，英文取姓小写）+ 年份 + 题名归一化前 6 词/字。用于无 DOI 或 DOI 缺失时。

## 2. 归并判据

| 情形 | 判定 | 处理 |
|-|-|-|
| DOI 相同 | 同一文献 | 合并为一条，保留最完整字段 |
| 题名键相同 + 第一作者一致 | 同一文献 | 合并，`merge_basis: title+author` |
| 预印本 vs 正式版（题名同、作者同、DOI 同或卷期页补全） | 同一文献的版本关系 | 合并，正式版为准，`merged_from` 记录预印本 |
| 中英文题名（同一文献两种语言） | 同一文献 | 合并，保留双语题名，`merge_basis: bilingual_title` |
| 期刊版 vs 会议版（内容实质相同、作者/年一致） | 可能同一 | 合并为一条并标注会议信息，或保留两条并在 `uncertainty` 说明 |
| 同名/同姓作者，不同年 | 不同文献 | 保留两条 |
| 同作者同年，不同题名 | 不同文献 | 保留两条 |
| 同题名不同版本内容有实质差异 | 不同文献 | 保留两条，`uncertainty` 说明差异 |

## 3. 合并产物

合并后每条记录保留：

```json
{
  "reference_id": "r7",
  "canonical": { "title": "...", "authors": "...", "year": "...", "doi": "...", "journal": "...", "volume": "...", "issue": "...", "pages": "...", "type": "J" },
  "merged_from": ["原始条目 bib 第 3 行", "原始条目 ris 第 12 行"],
  "merge_basis": "doi",
  "source_fields": { "title_en": "...", "title_zh": "...", "publisher": "..." }
}
```

## 4. 防误合并检查

- 同名不同人：核验第二作者、机构、领域是否一致；不确定则保留两条。
- 同年同题名片段：用完整题名键而非前 6 词；前 6 词相同但后文不同是不同文献。
- 数据缺字段：字段不足时标 `uncertainty`，交人工确认，不自动合并。

## 5. 使用脚本

```bash
python3 scripts/citation_engine.py dedup --refs refs.bib --format bibtex
python3 scripts/citation_engine.py dedup --refs refs.ris --format ris
```

输出 JSON 数组：每元素含 `reference_id`、`canonical`、`merged_from`、`merge_basis`。脚本只做确定性分组，不执行语义级强制合并；语义判据由 Agent 按本表复核。
