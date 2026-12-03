# minimal_math 最小示例

演示 `latex-math-writing` 技能推荐的数学公式写法（**示意**，非正式案例答案）：

- `equation` 单行编号 + `\label`/`\eqref`
- `align` 多行对齐（`&` 对齐点、`\notag` 抑制编号）
- `\substack` 条件叠放、上下标分组 `x_{i}` / `u_{\mathrm{max}}`
- `siunitx` 单位（`\qty`/`\unit`）、`\mathrm{e}` 自然常数
- `amsthm` 定理/引理/定义/注 + `proof`（`\qedhere`）

## 编译

```bash
cd examples/minimal_math
latexmk -pdf main.tex
# 或使用本技能脚本：
python3 ../../scripts/compile_latex.py --dir . --main main.tex
python3 ../../scripts/check_math.py .
```

预期：编译通过，生成 `main.pdf`；`check_math.py` 报告 0 条候选问题（或仅提示可忽略项）。
