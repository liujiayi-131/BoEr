# literature-pdf-parser（文献文档解析 Skill）

把科研 PDF 解析成可继续处理、可逐项指回原文的结构化结果，重点解决多栏阅读顺序、复杂表格、章节层级、公式与特殊字符、扫描版 OCR。

## 能力
- **排得对**：双栏/多栏按栏优先还原阅读顺序，通栏标题/图/表单独插回；页眉页脚/水印不混入正文。
- **拆得清**：识别标题/作者/单位/摘要、图表题注、脚注、参考文献、公式编号；框线表格（PyMuPDF find_tables）与无框线表格（词格聚类 + 列边界对齐）双通道，跨页续表合并为同一逻辑表。
- **核得回**：每个 block/table/section/formula 带 `page` + `bbox`，评审可指回原文。
- **抗噪声**：过滤页边竖排水印等"异常高词"；抑制作者列表/引文长句/重复可视化样本等"类表格"误判。

## 内容
- `SKILL.md`：技能本体（触发条件、流程、四个核心问题的规则、工具选择、输出约定）。
- `references/pdf_layout.py`：确定性版面提取引擎，可直接运行。
- `references/output-schema.md`：解析输出与 result.json 的字段定义。
- `references/methodology.md`：方法与失败模式。
- `examples/example_output.json`：示意输出（示例，非正式案例结果）。

## 依赖
脚本自动选择后端，按优先级：PyMuPDF（fitz）→ pdftotext（poppler-utils）→ pypdf；OCR 走 tesseract/ocr-tool。推荐 Python 3.10+，PyMuPDF >= 1.23。

安装（评估镜像内通常已具备）：
```bash
pip install pymupdf pypdf
```

## 最小调用示例
```bash
python3 references/pdf_layout.py paper.pdf --json parsed.json --pages 1-4 --render pages/
```

## 运行时约定（平台）
- 输入：`/input/case.json` + `task.md`；输出：`/app/output/result.json`。
- 详见 `SKILL.md` 的"适用条件与调用方式"。

## 限制
- pypdf 回退时无可靠坐标，阅读顺序为近似值（已记 warning）。
- 无框线表格、扫描件、乱码字体依赖渲染图 + OCR，正确率低于文本层 PDF。
- 本 Skill 按结构元素识别图表与公式，不解析其科学含义。
