---
name: reading01-literature-pdf-parser
description: "阅读01·文献文档解析：解析科研文献 PDF，还原多栏阅读顺序、复杂表格、章节层级、公式与特殊字符，并把每段文字与每张表格指回原文页码与区块。用户或任务要求提取、阅读、翻译、问答、核验或结构化科研论文 PDF 时使用；输入为 /input/case.json 与 task.md 指定的材料与 output_contract。"
---

# 文献文档解析（Literature PDF Parser）

把一份科研 PDF 解析成**可继续处理、可逐项指回原文**的结构化结果，而不是"看起来像全文"的一段文本。本技能围绕四个目标工作：**提得全、排得对、拆得清、核得回**。

## 适用条件与调用方式

- 输入边界：先读 `/input/case.json` 与 `task.md`。`case.json` 给出 `case_id`、材料（PDF 等）路径、输入约束与 `output_contract`（需要返回的字段名）；`task.md` 给出本次要完成的动作（提取 / 翻译 / 问答 / 核验 / 知识结构化）。
- 材料是事实依据：直接读取实际 PDF 文件，不依据文件名或标签猜内容。PDF 没有预提取好的答案层，必须真实解析。
- 工作目录 `/app/work`，最终结果与可编辑产物写 `/app/output`，其中 `result.json` 必须包含 `case_id` 与 `output_contract` 的全部字段。

## 总体流程（按顺序执行）

1. **盘点（inventory）**：读 `case.json`、`task.md`；定位 PDF 路径；确定页数、是否文本型还是扫描型、页尺寸、是否加密。
2. **版面提取（layout extraction）**：运行 `python3 references/pdf_layout.py <pdf> --json <out.json>` 做带坐标的逐词提取（自动选 PyMuPDF → pdftotext -bbox → pypdf），得到每页的 word/line/block 及边界框。仅当某页几乎无文字层时，才对该页渲染图片并走 OCR（`ocr-tool` 或 tesseract），并明确标注该页为 OCR 页。
3. **结构重建（structure reconstruction）**：按下文规则重建阅读顺序、区分正文与页眉页脚、切分章节、拆表格、保留公式符号。
4. **作答与回证（answer & evidence）**：依据结构化内容完成 `task.md` 要求的动作；每个关键结论标注页码、区块、表格或公式编号。
5. **写结果（write results）**：把结构化解析结果与作答写入 `/app/output/result.json`（含 `case_id`、`output_contract` 各字段、`status`、`evidence`、`uncertainty`、`change_log`）。

## 四个核心问题的处理规则

### 1. 提得全（完整性）
- 正文、图表题注、脚注、参考文献逐字提取，不漏行、不丢段。
- 页眉、页脚、页码单独归类为 `page_decor`，**不混入正文流**；正文段落里不出现页码数字。
- 分页符、分栏符保留为块边界，跨页段落用 `continuation` 标记，不在页间硬接成错误句子。
- 提取量核对：正文块数、表格数、图题注数、公式编号数与页面渲染图目测一致；明显缺失时不补齐，记为 `unreadable` / `truncated`。

### 2. 排得对（阅读顺序）
- 双栏/多栏页面按**栏优先**顺序输出：整页先左上到右下逐栏读，一栏内自上而下；栏的 x 跨度由 `pdf_layout.py` 的列聚类给出。
- 跨栏元素（通栏标题、跨栏表格、跨栏图）判定为 `span_full_width`，插入到其顶部 y 坐标对应的正文位置。
- 单栏页直接按 y、再按 x 排序；页内混合栏（上半单栏、下半双栏）分区块处理。
- 相邻段落不得拼成一句：块之间保留换行/空行语义。

### 3. 拆得清（结构）
- **章节层级**：按字号/加粗/编号（如 "1 Introduction"、"2.1 Method"、"Abstract"、"References"）识别标题，保留多级编号，输出为嵌套 `sections`。
- **前置部分**：首页的标题、作者与单位、摘要分别归为 `title` / `author` / `abstract` 块，并汇总到顶层字段；标题之前的许可声明/页眉归 `page_decor`。
- **表格**：用 `pdf_layout.py` 的表格检测（表格框线优先，无框线时用词格聚类 + 左边界对齐），输出行列、合并单元格归属与多层表头；作者列表、引文长句、重复可视化样本等"类表格"会抑制为正文；跨页续表用 `continuation`/`continuation_of` 标记并合并为同一逻辑表。
- **公式与特殊字符**：公式独立成块，保留编号（如 "(1)"、"(2.3)"）；上下标、希腊字母、∑/±/×/° 等符号按原样保留，不展开、不猜测；识别不清的符号标注 `glyph_uncertain`，不猜成别的字符。
- **水印过滤**：页边竖排水印等"异常高词"（词高 > 3×页内中位词高）先行剔除，避免污染按 y 聚行。

### 4. 核得回（可核验）
- 每个 `block`、每张 `table`、每条 `section` 都带 `page`、`bbox`（x0,y0,x1,y1，页内坐标）、可选 `reading_index`。
- 读不出的部分如实标注：`status: unreadable`（含原因：无文字层/乱码/低分辨率/加密），而不是靠猜补齐。
- `evidence` 数组对每个结论给出 `page` + `block_id`（或 `table_id`/`section_id`），评审能据此回到原文。

## 工具选择

| 情况 | 工具 |
|---|---|
| 文本型 PDF 逐词+坐标 | `python3 references/pdf_layout.py <pdf> --json <out.json>` |
| 需要看版式/核对 | 渲染页图为 PNG（pdftoppm 或 `pdf-render-tool`），用 `read_image` 检查 |
| 扫描页 / 无文字层 | 先渲染 300dpi 图片，再走 `ocr-tool` 或 tesseract，标注为 OCR |
| 表格/公式复杂 | 先跑 `pdf_layout.py`，再用渲染图人工核对行列与符号 |

## 输出约定（result.json 骨架）

见 [references/output-schema.md](references/output-schema.md)。必须包含：`case_id`、`output_contract` 各字段、`status`（success/partial/unable/refused + 原因）、`evidence`（页码+区块定位）、`uncertainty`（未报告/无法判断/材料冲突）、`change_log`。

## 异常与诚实边界

- 加密 PDF、无文字层扫描件、图片型表格、乱码字体、页码错乱：识别并写明处置方式；无法处置时返回 `status: unable` 并说明原因与可人工接管的位置。
- 材料冲突、任务要求超出材料范围、某个字段材料未报告：写 `uncertainty`，不把"无法判断"写成事实。
- 部分完成也要尽早落盘 `/app/output/result.json`，再增量改进；改过哪些字段记入 `change_log`。

## 参考文件

- [references/pdf_layout.py](references/pdf_layout.py)：确定性版面提取引擎（脚本，可直接运行）。
- [references/output-schema.md](references/output-schema.md)：结构化输出与 result.json 的字段定义和示例。
- [references/methodology.md](references/methodology.md)：多栏顺序、表格、公式、OCR 的详细方法与失败模式。
- [examples/example_output.json](examples/example_output.json)：示意输出（仅示例，不冒充正式案例结果）。
