# 格式转换与字段补齐

## 1. 字段映射（BibTeX / RIS / EndNote / CNKI → 通用规范记录）

通用记录字段：`authors, title, title_zh, journal/book, year, volume, issue, pages, doi, publisher, type, language, url, access_date`。

| 通用字段 | BibTeX | RIS | EndNote | CNKI 导出 |
|-|-|-|-|-|
| authors | `author`（`and` 分隔） | `AU` | `%A` | `作者` |
| title | `title` | `TI` | `%T` | `题名` |
| title_zh | — | — | — | `中文题名` 或题名 |
| journal/book | `journal` / `booktitle` / `book` | `JO` / `T2` / `JF` | `%J` / `%B` | `刊名` / `来源` |
| year | `year` | `PY` | `%D` | `年份` |
| volume | `volume` | `VL` | `%V` | `卷` |
| issue | `number` | `IS` | `%N` | `期` |
| pages | `pages` | `SP`/`EP` | `%P` | `页码` |
| doi | `doi` | `DO` | `%R` | `DOI` |
| publisher | `publisher` | `PB` | `%I` | `出版者` |
| type | `@article` 等 | `TY` | `%0` | `文献类型` |

解析时保留原始字段名，归一化后写入 `canonical`，**不要丢弃来源字段**（写入 `source_fields`）。

## 2. 文献类型标识映射（GB/T 7714）

| 类型 | GB/T 标识 | BibTeX | RIS TY |
|-|-|-|-|
| 期刊论文 | `[J]` | `@article` | `JOUR` |
| 专著 | `[M]` | `@book` | `BOOK` |
| 会议论文 | `[C]` | `@inproceedings` / `@conference` | `CONF` / `CPAPER` |
| 学位论文 | `[D]` | `@phdthesis` / `@mastersthesis` | `THES` |
| 报告 | `[R]` | `@techreport` | `RPRT` |
| 专利 | `[P]` | `@patent`（非标准） | `PAT` |
| 标准 | `[S]` | `@standard`（非标准） | `STAND` |
| 电子资源 | `[EB/OL]` | `@misc` + `url` | `ELEC` / `WEB` |

## 3. GB/T 7714—2015 渲染规则

- 期刊：`作者. 题名[J]. 刊名, 年, 卷(期): 页.`
- 专著：`作者. 书名[M]. 出版地: 出版者, 年: 页.`
- 会议：`作者. 题名[C]//会议录名. 出版地: 出版者, 年: 页.`
- 学位论文：`作者. 题名[D]. 城市: 学校, 年.`
- 电子资源：`作者. 题名[EB/OL]. (发布日期)[引用日期]. URL.`（引用日期必填）
- 缺卷/期/页时：缺项位置留空或用 `()` 占位并在 `field_missing` 标注，**不编造**。

## 4. APA 7 渲染规则

- 作者：最多 20 位；21 位及以上列前 19 位 + `…` + 末位。名缩写，姓全写。
- 期刊：`Author, A. A., & Author, B. B. (Year). Title. Journal, Vol(Issue), pages. https://doi.org/xxx`
- 专著：`Author, A. A. (Year). Title of book (edition). Publisher.`
- 无 DOI 时若为开放获取可给 URL，否则省略 URL。

## 5. 转换与补齐检查清单

- [ ] DOI 保留且格式为 `10.xxxx/yyyy`（无 `doi:`、无前缀歧义）。
- [ ] 卷期页三者关系自洽（页码不越卷）。
- [ ] 作者名格式统一（中文全名、英文姓全写+名缩写）。
- [ ] 中文条目标点全角、英文条目标点半角。
- [ ] 缺字段已标注，未编造。

确定性渲染用 `scripts/citation_engine.py render`，复杂条目人工复核。
