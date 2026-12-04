# latex-math-writing

围绕“LaTeX 写作与编译”的 Agent 技能，聚焦**数学公式**方向：多行公式对齐、编号与引用、符号与上下标、单位与变量正斜体、定理与证明环境，并保证公式含义与正文叙述一致。

## 目录结构

- `SKILL.md`：技能入口（用途、触发条件、调用方式、输入输出、异常处理、完整流程）。
- `scripts/compile_latex.py`：编译 + `.log` 解析 + 错误分类（文件:行号:根因）+ 机器可读诊断（latexmk 优先，含 bibtex/biber）。
- `scripts/check_math.py`：公式静态 lint（定界符配对、eqnarray、上下标裸叠写、重复 label、函数名拼写、手搓单位）。
- `scripts/check_refs.py`：交叉引用与参考文献核对（`\ref`/`\eqref`/`\cite` 命中、重复 label、未引用条目）。
- `scripts/validate_result.py`：`result.json` 契约校验（case_id、output_contract、status、artifacts、诚实性字段）。
- `reference/math_style.md`：数学公式排版规则速查。
- `reference/compile_errors.md`：编译错误分类与修复配方。
- `templates/result_schema.md`：`result.json` 契约与填写说明。
- `examples/minimal_math/`：可编译的最小示例（示意）。
- `examples/broken_and_fix/`：带种子错误及其修复版，演示编译-诊断-修复闭环（示意）。

## 环境依赖

- TeX 发行版（`latexmk`、`pdflatex`，可选 `xelatex`/`lualatex`/`biber`）
- Python 3（标准库即可，无第三方依赖）

## 快速验证

```bash
cd examples/minimal_math
python3 ../../scripts/compile_latex.py --dir . --main main.tex
python3 ../../scripts/check_math.py .
python3 ../../scripts/check_refs.py .
```

## 范围与限制

- 负责公式正确性、编译通过与可复核交付；不生成“正确答案”，事实与数字以材料为准。
- `check_math.py` / `check_refs.py` 为启发式 lint，可能漏报/误报，最终结论需逐项确认。
- `validate_result.py` 只做结构与契约核对，不评判内容正确性。
- 模板/期刊特有要求优先于本技能默认规则；冲突时记录取舍。