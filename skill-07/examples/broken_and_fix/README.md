# broken_and_fix 示例

演示本技能的“编译 → 定位 → 修复 → 复验”闭环（**示意**，非正式案例）。

`broken.tex` 种子错误：

| 位置 | 错误 | 分类 | 修复 |
|---|---|---|---|
| eqnarray 环境 | 间距/编号缺陷 | 版式规范 | 改 `align` |
| `\sinx` | Undefined control sequence | undefined_control_sequence | `\sin x` |
| `$E = mc^2` 未闭合 | Missing $ | missing_math_delimiter | 补 `$` |
| `3.0\,\mathrm{m}` | 手搓单位 | 版式规范 | `\qty{3.0}{\metre}` |
| 定理与公式共用 `eq:ke` label | label 语义混乱 | 命名规范 | 定理改 `thm:energy` |

## 复现诊断

```bash
cd examples/broken_and_fix
python3 ../../scripts/compile_latex.py --dir . --main broken.tex --json broken_report.json
python3 ../../scripts/check_math.py .
# 修复后：
python3 ../../scripts/compile_latex.py --dir . --main fixed.tex --json fixed_report.json
python3 ../../scripts/check_math.py .
```

预期：`broken.tex` 报错并给出 `文件:行号:分类` 与修复提示；`fixed.tex` 编译通过、0 条硬错。
