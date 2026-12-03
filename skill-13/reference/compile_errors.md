# 编译错误分类与修复配方

目标：把每条报错定位到 **文件:行号:根因**，先修第一个根因，再重编译取下一批。报错级联时只修根因。

日志读取要点（`-file-line-error` 模式下）：
- 错误以 `!` 或 `./file.tex:行号:` 开头；紧随的 `l.行号 ...` 是出错上下文。
- `LaTeX Warning` / `Package ... Warning` 是警告；`Overfull/Underfull \hbox` 是版式提示。
- 结尾 `Rerun to get cross-references right`、`Label(s) may have changed` 是多遍编译提示，不是错误。
- 缺文件/缺宏包是硬错误，会中断或让产物缺内容。

## 1. undefined_control_sequence（未定义命令）

日志形如 `! Undefined control sequence. ... \badcmd`。

常见根因：
1. 拼写错误：`\lamba` → `\lambda`、`\sinx` → `\sin x`。
2. 宏包未加载：`\bm` 需 `bm`；`\qty`/`\si` 需 `siunitx`；`\cref` 需 `cleveref`；`\mathbb` 需 `amssymb`（或 `amsfonts`）。
3. 自定义命令未定义或定义位置错误：`\newcommand` 必须放在使用之前；子文件缺 `\input` 共享的宏定义文件。
4. 环境命令拼错：`\begin{aling}` → `\begin{align}`。

配方：确认拼写 → `kpsewhich <宏包>.sty` 确认可加载 → 在导言区按顺序加载 → 自定义命令在使用前定义。

## 2. missing_math_delimiter / missing $（数学模式错配）

日志形如 `! Missing $ inserted.`、`! Display math should end with $$.`（旧式 `$$` 引起）、`! Extra }, or forgotten $.`

常见根因：
1. 正文用了数学命令但没进数学模式：`\alpha` 必须 `$\alpha$`。
2. `$`/`$$`/`\(...\)`/`\[...\]` 未成对。
3. 环境嵌套错乱（`align` 里再套 `equation`）。
4. `$$...$$` 与现代宏包冲突。

配方：用 `scripts/check_math.py` 找未成对定界符；把 `$$...$$` 换成 `\[...\]` 或环境；检查环境嵌套。

## 3. environment_undefined（环境未定义）

日志形如 `! LaTeX Error: Environment xxx undefined.` 或 `\begin{theorem}` 报错。

常见根因：
1. 定理/证明未声明：需要 `amsthm` + `\newtheorem{theorem}{定理}`；`proof` 环境由 `amsthm` 提供。
2. 宏包未加载：`algorithm`、`lstlisting`、`tikzpicture` 等需对应宏包。
3. 拼写错误：`\begin{theorm}`。

配方：加载 `amsthm` 并声明定理类环境；确认环境名拼写；确认宏包加载。

## 4. package_not_found / file_not_found（缺宏包/缺文件）

日志形如 `! LaTeX Error: File 'xxx.sty' not found.`、`! LaTeX Error: File 'xxx.cls' not found.`、`! LaTeX Error: File 'xxx.tex' not found.`

常见根因：
1. 宏包未安装。
2. 模板 `.cls`/`.sty`/示例文件未解压或路径不对。
3. `\include`/`\input`/`\bibliography` 文件名拼错或路径错。
4. 参考文献 `.bib` 缺失或 `.bbl` 未生成。

配方：
- `kpsewhich xxx.sty` / `kpsewhich xxx.cls` 确认是否可见；不可见时把模板文件放到工程根目录或 `TEXINPUTS` 可及处。
- 环境允许且发行版支持时 `tlmgr install xxx`；不允许则在 `result.json` 的 `limits` 记录并改用等价标准宏包。
- 检查 `\include{chap2}` 是否真存在 `chap2.tex`；`\bibliography{refs}` 是否真存在 `refs.bib`。

## 5. undefined_reference / undefined_citation（未定义引用）

日志形如 `LaTeX Warning: Reference 'eq:xxx' on page 1 undefined.`、`LaTeX Warning: Citation 'key' undefined.`，正文出现 `??`。

常见根因：
1. `\label` 缺失或拼写与 `\ref`/`\eqref` 不一致。
2. `\cite{key}` 的 key 在 `.bib` 中不存在。
3. 未跑够编译轮次（rerun），或未跑 bibtex/biber。

配方：核对 label/key → 重编译（脚本自动补轮次与 bibtex/biber）→ 直到 `??` 消失。

## 6. font_not_found（缺字体）

日志形如 `! Package fontspec Error: The font "xxx" cannot be found.`（xelatex/lualatex）或 pdflatex 下 `Font ... not found`。

配方：`fc-list | grep -i 字体名` 确认；换可用字体；无法获得时回退 pdflatex + Type1 字体路线，并在 `limits` 记录缺失。

## 7. cascade（级联假错）

一个根因（如缺 `\end{...}`、未配对括号、缺宏包）触发后续几十条错误。特征：第一条错误后大量“本不相关”的报错。

配方：**只修第一条根因**，重编译后再看剩余；不要逐条硬改。

## 8. overfull_underfull（版式溢出提示，非硬错）

`Overfull \hbox (12.3pt too wide)`：行/表格溢出。处置：改换行、调列宽、减字、`\sloppy` 局部放行（慎用）；不要用 `\resizebox` 缩放表格掩盖。
`Underfull \hbox`：行太松，多为警告。

## 9. 多遍编译（正常现象）

- `Rerun to get cross-references right`：`\ref`/`\eqref`/`\cite` 需第二遍。
- `Label(s) may have changed. Rerun to get cross-references right.`：编号变化，需第三遍。
- bibtex/biber 后需要再跑两次 LaTeX。

脚本 `compile_latex.py` 会自动处理上述轮次；手工编译时按 `latex → bibtex/biber → latex → latex` 顺序。

## 10. 常用宏包加载顺序（减少“加一个坏另一处”）

```latex
\documentclass[...]{...}
% 1. 字体与编码（xelatex: fontspec/xeCJK；pdflatex: inputenc/fontenc）
% 2. 数学核心：amsmath, amssymb, amsthm, mathtools(取代 amsmath 加载), bm
% 3. 单位：siunitx
% 4. 表格/浮动体：booktabs, longtable, multirow, graphicx
% 5. 引用：natbib 或 biblatex；hyperref 通常靠后
% 6. 交叉引用增强：cleveref 必须最后
\usepackage{mathtools,amssymb,amsthm,bm}
\usepackage{siunitx}
\usepackage{booktabs,graphicx}
\usepackage{hyperref}
\usepackage{cleveref}   % 必须最后
```

注意：`mathtools` 自动加载 `amsmath`，不要重复；`hyperref` 尽量在 `cleveref` 之前；模板自带宏包顺序冲突时以模板为准并记录。
