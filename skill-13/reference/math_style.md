# 数学公式排版规则速查

优先级：材料事实 > 模板/期刊要求 > 本速查 > 美观偏好。以下均为 LaTeX + `amsmath`/`amsthm`/`siunitx` 前提。

## 1. 多行公式对齐

| 需求 | 写法 |
|---|---|
| 单行、要编号 | `\begin{equation} ... \end{equation}` |
| 多行、每行编号 | `\begin{align} ... \end{align}` |
| 多行、整体一个编号 | `\begin{equation}\begin{split} ... \end{split}\end{equation}` |
| 多行、无编号 | `align*` / `gather*` / `split`（在 equation 内已不编号） |
| 定点对齐 | `alignat{n}`，n 为列对数 |

对齐点放在关系符或二元运算符前：

```latex
\begin{align}
  E &= E_k + E_p \label{eq:energy} \\
  E_k &= \frac{1}{2} m v^2 \notag \\
  E_p &= m g h \label{eq:potential}
\end{align}
```

规则：
- `&` 只在对齐点；每行一个对齐点（`align`）即可，不要到处放。
- 禁止 `eqnarray`（`=` 两侧间距过大、编号跨行有问题），一律改 `align`。
- 断行在关系符之后，续行以运算符开头；`\left...\right` 跨行时用 `\left.` / `\right.` 占位或改 `\Bigl...\Bigr`。
- 需要条件叠放：`\sum_{\substack{i=1\\i\ne j}}^N`。
- 手动编号：`\tag{(3.7)}`；常规情况交给 `align` 自动编号。

## 2. 编号与引用

```latex
\begin{equation}
  \nabla \cdot \mathbf{B} = 0 \label{eq:divb}
\end{equation}
由式~\eqref{eq:divb} 可知 ...
```

- `\label{...}` 放在环境内部、`\end{...}` 之前。
- 引用统一：公式 `\eqref{eq:...}`；定理/引理 `\ref{thm:...}`；表 `\ref{tab:...}`；图 `\ref{fig:...}`；章节 `\ref{sec:...}`。
- 装了 `cleveref` 用 `\cref{...}`（自动加“式/定理”前缀），`cleveref` 必须**最后**加载（在 `hyperref` 之后）。
- label 语义化且唯一：`eq:mass-conservation`、`thm:existence`，不要 `eq:1`。
- 多遍编译才收敛：日志出现 `Rerun to get cross-references right` 或 `Label(s) may have changed` 时再编译，直到消失。

## 3. 符号、函数与上下标

### 3.1 函数与算子（正体）

`\sin \cos \tan \cot \sec \csc \arcsin \arccos \arctan \sinh \cosh \tanh \ln \log \lg \exp \lim \limsup \liminf \sup \inf \max \min \det \gcd \deg \arg \dim \ker \hom`

- 多字母标识：`\mathrm{Re}`、`\mathrm{Im}`、`\mathrm{Pr}`、`\mathrm{Pe}`、`\mathrm{Ra}`、`\mathrm{Bi}`、`\mathrm{CFL}`。
- 特殊算子没有现成命令时：`\operatorname{Var}`、`\operatorname{Cov}`、`\DeclareMathOperator{\Var}{Var}`。

### 3.2 上下标

- 单个 token 可裸写：`x_i`、`x^2`、`\sigma_{ij}`。
- 多字符、含运算符、含逗号必须分组：`x_{i,j}`、`T_{\mathrm{ref}}`、`x^{2k+1}`、`R_{i \to j}`。
- **禁止** `x_i_j`、`x^2^k`、`x_i^2^k`（歧义）。规范写法：`x_{i_j}`、`x_{2^k}`、`x_i^{2^k}`。
- 求和/求积/极限的条件用 `\substack` 或 `\underset`：

```latex
\sum_{\substack{i=1 \\ i \neq j}}^{N} \qquad \lim_{x \to 0} \qquad \min_{u \in \mathcal{U}} J(u)
```

- 角标方向（上下标）与原文保持一致；正文说“第 $k$ 阶模态”，公式写 $u_k$，不要写成 $u^k$。

### 3.3 括号与定界符

- 自动缩放：`\left( ... \right)`、`\left[ ... \right]`、`\left\{ ... \right\}`、`\left| ... \right|`。
- 单侧定界：`\left. f \right|_{x=0}`。
- 不需要缩放的普通括号不要用 `\left\right`；固定尺寸用 `\bigl \bigr \Bigl \Bigr \biggl \biggr`。
- `\left` 与 `\right` 必须配对（可跨行用 `\left.`/`\right.` 占位）；不要漏配。

### 3.4 行内与行间

- 行内：`$E = mc^2$` 或 `\(E = mc^2\)`。
- 独立：`\[ ... \]` 或 `equation`/`align` 环境。
- **不要用 `$$ ... $$`**。

## 4. 单位与正斜体

### 4.1 斜体 vs 正体

| 对象 | 字体 | 例子 |
|---|---|---|
| 标量/变量 | 数学斜体（默认） | `$x$`、`$n$`、`$T$`、`$\alpha$` |
| 矢量/张量 | 按模板：`\mathbf`/`\bm`/`\vec` | `$\mathbf{B}$`、`$\bm{u}$` |
| 函数/算子 | 正体 | `$\sin$`、`$\ln$`、`$\exp$` |
| 多字母标识 | 正体 `\mathrm` | `$\mathrm{Re}$` |
| 单位 | 正体，用 `siunitx` | `\qty{3.0}{\metre}` |
| 描述性下标 | 正体 `\mathrm` | `x_{\mathrm{max}}`、`T_{\mathrm{ref}}` |
| 序号/指标下标 | 斜体 | `x_i`、`x_{ij}`、`u_k` |
| 常数 `\pi`、`\mathrm{e}`、`\mathrm{i}` | 正体（模板另有约定则遵模板） | `$\mathrm{e}^{-\lambda t}$` |

### 4.2 siunitx

```latex
\usepackage{siunitx}
\qty{3.0}{\kilo\gram}            % 数值+单位
\qty{1.2e-3}{\metre}             % 科学计数
\unit{\newton\metre}             % 纯单位
\num{0.15}                       % 纯数值
\SI{25}{\degreeCelsius}          % 旧式（新版本推荐 \qty）
```

- 禁止手搓 `3.0\,kg`、`$m\,s^{-1}$`、`$10^{-3}m$`；单位间距、负幂、上下标交给 siunitx。
- 复合单位：`\unit{\kilo\gram\per\metre\cubed}`、`\unit{\joule\per\mole\per\kelvin}`。
- 数字与单位之间不要自己插 `\,`。

## 5. 定理与证明

```latex
\usepackage{amsthm}
\newtheorem{theorem}{定理}[section]          % 按节编号
\newtheorem{lemma}[theorem]{引理}            % 与定理共享计数
\newtheorem{proposition}[theorem]{命题}
\theoremstyle{definition}
\newtheorem{definition}{定义}[section]
\theoremstyle{remark}
\newtheorem{remark}{注}[section]

\begin{theorem}\label{thm:energy}
  对孤立系统，总能量守恒。
\end{theorem}
\begin{proof}
  由式~\eqref{eq:energy} 与 \eqref{eq:potential} 相加即得。
\end{proof}
```

- 引理/命题/推论常与定理共享计数：`[theorem]` 可选参数。
- `\theoremstyle{plain}`（默认，斜体正文）、`definition`（正体）、`remark`（正体，首行缩进不同）。
- 证明自动 QED；公式结尾的 QED 用 `\qedhere`：`... \qedhere \end{proof}`。
- 中文环境如需“定理 1.1”且标点正确，模板已配置时直接用；未配置时在导言区按模板改 `\newtheorem` 样式，不要手写编号。

## 6. 语义一致核对表

1. 符号首现即定义；一个符号一个含义。
2. 公式符号与正文逐字对应（含大小写、上下标、正斜体）。
3. 数值、单位、数量级、正负号与材料原文一致。
4. 编号公式被正文引用处语义正确（“式(3)” 指的就是那个公式）。
5. 定理/引理编号与引用一致，多遍编译后无 `??`。
6. 不新增材料外的事实；新增必须标注并进入 `sources`。

## 7. 常见反例 → 正例

| 反例 | 正例 | 原因 |
|---|---|---|
| `eqnarray` | `align` | 间距与编号缺陷 |
| `$$x$$` | `\[x\]` 或环境 | 行距/编号控制差 |
| `x_i_j` | `x_{i_j}` | 裸叠写歧义 |
| `3.0\,kg` | `\qty{3.0}{\kilo\gram}` | 单位应正体、间距交给 siunitx |
| `$e^{-\lambda t}$` | `$\mathrm{e}^{-\lambda t}$` | 自然常数正体 |
| `$max(x)$` | `$\max(x)$` | 算子正体且命名空间正确 |
| `\left(x\right)`（普通小括号） | `(x)` | 过度缩放影响行高 |
| `x_{max}` | `x_{\mathrm{max}}` | 描述性下标正体 |
