# 鲁棒性测试：扫描件 / 无文字层 PDF 拒绝臆造

测试目标：验证对「无文字层 PDF」的处理约定——抽取不到文字时不臆造内容，转交 OCR 或标注 `missing_material`。

## 输入

`scanned_page.pdf`：仅含栅格图像、不含文字层的 PDF（模拟扫描件）。用 Matplotlib 生成随机像素图像并导出为 PDF，页面内无任何文本对象。

## 实际执行与结果

```bash
pdftotext scanned_page.pdf - | wc -c
# 输出：1（仅一个换页符 \f，无任何正文文本）
```

真实结果：`pdftotext` 提取出 1 字节（换页符），即**无文字层**。

## 处置约定（见 `SKILL.md` §1 与 §11）

- 不臆造内容：不得把空文本当作「已完成解析」，不得补造数字、结论或引用。
- 转交 OCR：运行环境提供 `ocr-tool` 时调用 OCR 重新识别。
- 无法 OCR / OCR 无结果时：`result.json` 标注 `missing_material`，`status` 写 `partial`/`failed` 并写清缺口。
