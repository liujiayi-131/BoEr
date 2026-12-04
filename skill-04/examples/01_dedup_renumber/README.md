# 功能测试：去重 + 编号重排 + GB/T 7714 渲染

测试目标：验证 `citation_engine.py` 的去重键、顺序编码制重排与文献渲染为**确定性**结果。

## 输入

- `refs.bib`：3 条 BibTeX 记录，其中 `lee2020` 与 `lee2020dup` 为同一文献（DOI 相同、题名大小写与字段写法不同）。
- `ms.txt`：含乱序引用标记 `[2]`、`[5]`、`[3]`、`[2,5,7]` 的稿件片段。

## 实际执行与结果

```bash
python3 ../../scripts/citation_engine.py dedup --refs refs.bib --format bibtex > refs.dedup.json
python3 ../../scripts/citation_engine.py renumber --manuscript ms.txt > renumber.json
python3 ../../scripts/citation_engine.py render --refs refs.dedup.json --style gb7714-numeric > references.txt
```

真实输出（已保存为 `refs.dedup.json`、`renumber.json`、`references.txt`）：

- `dedup`：3 条归并为 2 组；`r1` 合并 `lee2020` + `lee2020dup`（`member_count=2`，`merge_basis=doi`），`r2` 保留 `x2019`。
- `renumber`：正文标记按首次出现顺序重排为 `[1]`、`[2]`、`[3]`、`[1-2,4]`，`old_to_new = {"2":1,"5":2,"3":3,"7":4}`。
- `render`：输出 GB/T 7714 顺序编码制文献表：
  `[1] LEE B, CHEN W. A multi-scale finite element method for fiber composites[J]. Journal of Examples, 2020, 35(2): 110-125.`
  `[2] X Y. Improved element partitioning strategy[J]. Int. J. Mech., 2019, 8(1): 1-9.`
