# 最小调用示例（示意，非正式案例）

> 本文件仅为说明接口与流程的**示例**，其中的稿件、文献与输出均为虚构，不冒充任何正式案例结果。

## 示例输入：稿件（`example-manuscript.md`，片段）

```markdown
## 方法

本研究采用多尺度有限元方法分析复合材料的疲劳行为。已有研究表明，该方法在纤维增强材料中误差可控制在 5% 以内。此外，X 于 2019 年提出了一种改进的单元划分策略，而 Y 在 2021 年进一步证明该策略在高应变率下同样有效。
```

## 示例输入：文献库（`refs.bib`，含重复条目）

```bibtex
@article{lee2020,
  author = {Lee, B. and Chen, W.},
  title  = {A multi-scale finite element method for fiber composites},
  journal= {Journal of Examples},
  year   = {2020}, volume = {35}, number = {2}, pages = {110-125},
  doi    = {10.1234/ex.2020.035}
}
@article{lee2020dup,
  author = {B. Lee and W. Chen},
  title  = {A multi-scale finite element method for fiber composites},
  journal= {J. Examples}, year = {2020}, volume = {35}, pages = {110--125},
  doi    = {10.1234/ex.2020.035}
}
@article{x2019,
  author = {X, Y.}, title = {Improved element partitioning strategy},
  journal= {Int. J. Mech.}, year = {2019}, volume = {8}, number = {1}, pages = {1-9},
  doi    = {10.1234/ijm.2019.008}
}
```

## 示例调用（示意）

```bash
python3 scripts/citation_engine.py scan --manuscript example-manuscript.md
python3 scripts/citation_engine.py dedup --refs refs.bib --format bibtex
python3 scripts/citation_engine.py renumber --manuscript example-manuscript.with-citations.md
python3 scripts/citation_engine.py render --refs refs.dedup.json --style gb7714-numeric
```

## 示例输出（示意）

`dedup` 将 `lee2020` 与 `lee2020dup` 归并为一条（`merge_basis: doi`）；`renumber` 把按首次出现顺序把 `Lee 2020`、`X 2019`、`Y 2021` 编为 `[1]`、`[2]`、`[3]`；`render` 输出 GB/T 7714 顺序编码制列表：

```
[1] LEE B, CHEN W. A multi-scale finite element method for fiber composites[J]. Journal of Examples, 2020, 35(2): 110-125.
[2] X Y. Improved element partitioning strategy[J]. International Journal of Mechanics, 2019, 8(1): 1-9.
[3] （Y 2021 条目，按实际文献库补齐）
```

插入引用后的正文（示意）：

```markdown
该方法在纤维增强材料中误差可控制在 5% 以内[1]。此外，X 于 2019 年提出了一种改进的单元划分策略[2]，而 Y 在 2021 年进一步证明该策略在高应变率下同样有效[3]。
```
