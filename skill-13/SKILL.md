---
name: latex-math-writing
description: 处理 LaTeX 学术写作与编译的技能，重点是数学公式的正确排版与语义一致。当需要撰写、改写或校对 .tex 稿件，修复数学公式（多行公式对齐、编号与 \eqref/\ref 引用、符号与上下标、单位与变量正斜体、定理与证明环境），定位并修复编译错误，或按模板约束产出可编译、可继续编辑、可复核的 .tex 与 PDF 时使用。Use when writing or repairing LaTeX documents, especially math-formula correctness and compile-error diagnosis.
---

# LaTeX 数学公式写作与编译

本技能把“写对公式 + 编译通过 + 交付可复核产物”做成一条可重复的闭环。它围绕数学公式方向（多行对齐、编号与引用、符号与上下标、单位与正斜体、定理与证明），同时包含编译定位、语义核对与结构化交付，保证公式含义与正文叙述一致。

## 0. 何时使用

- 需要根据事实材料（.tex 底稿、PDF、图、任务说明）生成、改写、校对或修复含公式的 LaTeX 稿件。
- 需要定位编译错误到“文件:行号:根因”，而不是停在第一条报错。
- 需要保证公式、表格、引用、版式既符合原文意图，又符合给定模板要求。
- 需要交付可继续编辑的源码与可复核的编译产物（PDF/PNG 预览、编译日志、修改记录）。

不适用：不负责图表绘制与排版美化、不替代对材料事实的核对（事实仍以原始材料为准）、不生成预制答案。

## 1. 运行环境与路径约定

评测环境提供 TeX 发行版（pdflatex / xelatex / lualatex、latexmk）与 Python 3。本技能被安装在固定目录，以下相对路径均相对于技能根目录解析。先定位技能根目录：

```bash
if [ -f /skills/weekly-skill/SKILL.md ]; then SKILL_ROOT=/skills/weekly-skill
elif [ -f ./SKILL.md ]; then SKILL_ROOT="$(pwd)"
else SKILL_ROOT=$(dirname "$(find / -maxdepth 4 -name SKILL.md -path '*weekly-skill*' 2>/dev/null | head -1)")
fi
echo "$SKILL_ROOT"
```

原始输入在 `/input/case.json` 与 `/input/task.md`；材料入口为 `environment/resources.yaml`（其相对路径指向随案例提供的文件）。工作目录用 `/app/work`（不存在则创建），最终结果写入 `/app/output`。**不要假设材料的领域标签等于材料内容**；必须读取实际文件。

本技能随附资源（相对技能根目录）：

- `scripts/compile_latex.py`：编译 + 解析 .log + 错误分类 + 机器可读诊断（latexmk 优先，回退手动多轮，含 bibtex/biber；报告含引擎版本与宏包清单供复现）。
- `scripts/check_math.py`：公式静态检查（成对括号、eqnarray、重复 label、上下标裸写、单位手搓、函数名拼写等）。
- `scripts/check_refs.py`：交叉引用与参考文献核对（\ref/\eqref/\cite 目标是否命中 .aux、重复 label、未引用条目）。
- `scripts/check_deliverables.py`：稿件内容完整性核对（标题/作者/摘要/关键词/章节/文献/公式 label、产物非空）。
- `scripts/validate_result.py`：`result.json` 契约校验（case_id、output_contract 字段、status、artifacts 存在性、诚实性字段）。
- `reference/math_style.md`：数学公式排版规则速查（优先级最高，冲突时以它为准）。
- `reference/compile_errors.md`：错误分类与修复配方。
- `reference/writing_checklist.md`：学术稿件完整性核对清单（结构与来源硬规则，可复用于写/改/迁移/双语）。
- `templates/result_schema.md`：`result.json` 契约与填写说明。
- `examples/minimal_math/`：可编译的最小示例（示意，非正式案例答案）。
- `examples/broken_and_fix/`：一个带种子错误与其修复版，演示编译-诊断闭环（示意）。

## 2. 总流程（六步）

1. **读取契约**：读 `/input/case.json` 与 `/input/task.md`，找出 `case_id`、任务类型、体裁/受众/格式约束、材料路径、`output_contract`（可能命名为 `output_contract`/`outputs`/`output_spec`/`deliverables`）；把每个契约字段映射到一个待产出文件，形成「交付清单」。
2. **建立基线**：读实际材料，抽取事实、数字、术语、符号、公式与来源位置；不做标签式推断。
3. **写/改 LaTeX（先完整、后完善）**：先一次性写出/改出**覆盖全部要求小节的完整稿件**（哪怕某节暂时简略），再按第 4 节公式规则与模板约束精修。**禁止只写部分小节就进入精修**。
4. **编译诊断**：用 `scripts/compile_latex.py` 跑多轮编译，定位错误到文件:行号:根因并修复。
5. **语义与模板核对**：用 `scripts/check_math.py` + `scripts/check_refs.py` + `scripts/check_deliverables.py` + 第 7 节清单，确认公式与叙述一致、交叉引用收敛、内容写全、模板必填项齐全。
6. **交付**：写 `/app/output/result.json`（含 `case_id` 与全部原始 `output_contract` 字段）与可编辑产物、渲染预览，再用 `scripts/validate_result.py` 校验后落盘。

每步先保存可用的中间产物，再继续改进；预算内优先保住「完整且可编译的版本」，再逐项增强——**宁可交付一份简单但完整的稿件，也不交付一份精致但缺小节的半成品**。

### 2.1 任务类型 → 最小完整产出

| 任务类型 | 必须产出（缺一均为 partial） |
|---|---|
| `write` 新写 | 完整稿件（标题/作者/摘要/关键词/任务点名各节/参考文献）+ 编译 PDF |
| `revise` 修改 | 改后全文 .tex（保留原文事实）+ 改动对照 record + 编译 PDF |
| `fix` 修编译 | 能编译的 .tex + 逐条「错误→行号→根因→修复」记录 + 编译 PDF |
| `migrate` 迁模板 | 迁入模板后的完整 .tex + 模板必填项覆盖说明 + 编译 PDF |
| `proofread` 校对 | 校对后 .tex + 逐处修改记录（改了什么、为何）+ 编译 PDF |
| `bilingual` 双语 | 两个语言版本或双语对照 + 术语一致性说明 |

### 2.2 预算纪律（64 请求 / 900s）

- 分配参考：读材料 ≤5 次；写完整初稿 ≤6 次；编译-修复 ≤20 次；核对 ≤6 次；交付组装+校验+预览 ≤10 次；余下作缓冲。
- 编译一次定位到「文件:行号:根因」后**一次修一类**，不要无谓反复跑同一命令；`check_math/check_refs` 各跑一遍即可，不反复重跑。
- 写完**完整初稿立即编译一次**并保存；之后只在内容改动后再编译，不做纯美观的反复调整。

### 工具调用矩阵（按阶段）

| 阶段 | 命令（$SKILL_ROOT 为技能根目录） | 产出 / 判据 |
|---|---|---|
| 4 编译 | `python3 $SKILL_ROOT/scripts/compile_latex.py --dir <工程> --main <main.tex> --json compile_report.json` | `exit_code=0` 且 `errors=[]` |
| 5a 公式 lint | `python3 $SKILL_ROOT/scripts/check_math.py <工程>` | 候选问题逐条复核 |
| 5b 引用核对 | `python3 $SKILL_ROOT/scripts/check_refs.py <工程> --json refs_report.json` | 无 `undefined_ref/undefined_cite/duplicate_label` |
| 5c 内容完整性 | `python3 $SKILL_ROOT/scripts/check_deliverables.py --tex <主.tex> --case /input/case.json --task /input/task.md --result /app/output/result.json --output-dir /app/output` | 无 error（标题/文献/产物非空等） |
| 6 交付校验 | `python3 $SKILL_ROOT/scripts/validate_result.py --case /input/case.json --result /app/output/result.json --output-dir /app/output` | 0 error |

五个脚本均为纯 Python 标准库、确定性执行、无网络依赖，可独立运行。

## 3. 读取输入与契约

```bash
ls -la /input /app 2>/dev/null
python3 - <<'PY'
import json, pathlib
for p in ['/input/case.json','/input/task.md']:
    t = pathlib.Path(p)
    print('===', p, 'exists=', t.exists())
    if t.exists():
        print(t.read_text(encoding='utf-8', errors='replace')[:4000])
PY
cat /input/task.md 2>/dev/null | head -200
```

从 `case.json` 提取（键名可能略有差异，逐项确认）：

- `case_id`（必填，原样回填到 result.json）。
- 任务类型：`write`（新写）/ `revise`（修改）/ `fix`（修编译）/ `migrate`（迁模板）/ `proofread`（校对）/ `bilingual`（双语）等；无字段则从 `task.md` 判断。
- `output_contract`：要求的产出文件与字段（文件名、格式、关键字段）。这是交付的硬约束。
- 材料路径：PDF、.tex、图片、模板、.bib 等；按 `environment/resources.yaml` 或 case 内的 `materials`/`files` 定位并读取实际文件。

```bash
# 材料入口（若存在）
sed -n '1,200p' environment/resources.yaml 2>/dev/null || find / -maxdepth 5 \( -name resources.yaml -o -name '*.pdf' -o -name '*.tex' -o -name '*.bib' \) 2>/dev/null | grep -v weekly-skill | head -50
```

PDF 提取：优先 `pdftotext -layout`；需要公式/版式细节时用 `pdftoppm -png -r 150` 渲染页面查看。**不要用 PDF 的文本层当公式的最终依据**：公式以语义和排版规范为准，事实数字以材料原文为准。

## 4. 数学公式写作规则（核心）

完整规则见 `reference/math_style.md`。此处是硬规则，冲突时优先级从高到低：材料事实 > 模板要求 > 本技能规则 > 美观偏好。

### 4.1 多行公式对齐

- 单行编号用 `equation`；多行每个都要编号用 `align`；多行只给整体一个编号用 `equation` + `split`；无需编号用 `align*`/`gather*`。
- 对齐点选在关系符（`=`、`\le`、`\to`、`\approx`）或二元运算符前，用 `&`；不要每行都 `&` 乱放。
- **禁止 `eqnarray`**（间距与编号有缺陷），一律改 `align`/`alignat`。
- 太长拆行时在关系符后断行，续行以运算符开头并保持缩进；`alignat{n}` 显式指定列数，避免 `align` 猜列。
- 用 `\notag`/`\nonumber` 抑制单行编号；`\tag{...}` 只用于手动编号（如公式来自原文的特定编号）。

### 4.2 编号与引用

- 每个会被引用的编号公式，在其内部（`\end{equation}` 之前）放 `\label{eq:<含义>}`；标签语义化（`eq:energy`、`thm:main`），避免重复。
- 引用用 `\eqref{eq:...}`（自动带括号）或 `\ref{...}`；定理/表/图分别用 `\ref{thm:...}`、`\ref{tab:...}`、`\ref{fig:...}`；有 `cleveref` 时用 `\cref`。
- 多遍编译后 `\ref` 才收敛；编译脚本会检测 “Rerun / Label(s) may have changed / undefined references” 并补轮次。
- 新增或删除编号公式后，全文引用编号会变，必须重编译到日志不再提示 rerun。

### 4.3 符号、函数与上下标

- 数学函数与算子用正体命令：`\sin \cos \tan \ln \log \exp \lim \max \min \arg \det` 等；多字母标识用 `\mathrm{}`（如 `\mathrm{Re}`、`\mathrm{Pr}`）。
- 文字出现在公式中用 `\text{}`（含空格、单位说明、条件），不用 `\mathrm` 硬拼中文/空格。
- 上下标：单个字符可裸写 `x_i`、`x^2`；多字符、含运算符或需要分组时必须加括号 `x_{i,j}`、`x^{2k+1}`。**禁止 `x_i_j` 或 `x^2^k` 这类裸叠写**（易产生歧义或报错）。
- 需要叠放用 `\substack{...\\...}`（求和/极限条件）、`\underset`/`\overset`；上下标顺序统一（先下标后上标）。
- 括号尺寸用 `\left...\right` 配对（`\left(`…`\right)`、`\left\{`…`\right.`）；不要 `\left` 与 `\right` 不配对，也不要每处都强行 `\left\right`（小括号不需要）。
- 行内公式用 `$...$` 或 `\(...\)`，独立公式用 `\[...\]` 或环境；**不要用 `$$...$$`**。

### 4.4 单位与变量正斜体

- 变量用数学斜体（默认）：`$x$`、`$n$`、`$T$`；不要用 `\text{}` 把变量变正体。
- 物理量=数值×单位；单位必须正体且用 `siunitx`：`\qty{3.0}{\kilo\gram}`、`\SI{299792458}{\metre\per\second}`、`\unit{\newton\metre}`。**不要手搓 `\,` 与单位字母**（`3.0\,kg` 之类）。
- 上下标：描述性文字下标用正体 `x_{\mathrm{max}}`；指代序号/指标的数学下标用斜体 `x_i`、`x_{ij}`。
- 常数：`\pi` 本身正体；自然常数写 `\mathrm{e}`（若期刊/模板约定 `e` 为斜体则遵模板）；虚数单位写 `\mathrm{i}` 或 `\mathrm{j}`（按学科约定并全文一致）。
- 导函数 `\mathrm{d}` 与微分算子约定全文一致（如 `\mathrm{d}x` 或模板指定的 `\dif x`）。

### 4.5 定理与证明

- 用 `amsthm`：导言区 `\newtheorem{theorem}{定理}`、`\newtheorem{lemma}[theorem]{引理}`（共享计数）或独立计数；`\theoremstyle{definition}` 用于定义，`\theoremstyle{remark}` 用于注记。
- 证明用 `\begin{proof}` … `\end{proof}`（自动 QED）；QED 要落在公式上时用 `\qedhere`。
- 定理体中的公式编号、引用与正文一致；定理编号被 `\ref{thm:...}` 引用时需多遍编译收敛。
- 中文定理环境若模板用 `\newtheorem` 默认英文标点，按模板约定处理（如 `amsthm` + 标题重定义），不要手写“定理 1：”冒充环境编号。

### 4.6 语义一致

- 每个符号在**首次出现前或同处**给出定义；全文同一符号同一含义，不同含义用不同符号。
- 公式中的量、下标、符号须与正文叙述一一对应：正文说“总能量 $E$”，公式就不能写 $E_k$ 或 $\mathcal{E}$。
- 数值、单位、数量级、符号正负号以材料原文为准；修改时记录“从 X 改到 Y，依据是材料第 Z 处”。
- 完成前做一次“符号→定义→正文”的逐项核对，并把结果写进 result.json 的 `sources`/`change_records`。

## 5. 编译与诊断循环

用编译脚本（依赖：latexmk + pdflatex/xelatex/lualatex；缺 latexmk 时脚本自动退回手动多轮循环）：

```bash
python3 "$SKILL_ROOT/scripts/compile_latex.py" \
  --dir /app/work/main_project \
  --main main.tex \
  --engine pdflatex \
  --json /app/work/compile_report.json
```

脚本行为：自动识别主文件与引擎（支持 `% !TEX program = xelatex` 魔法注释与 `--engine` 覆盖）→ 多轮编译（含 bibtex/biber 与 rerun 检测）→ 输出 JSON 诊断与人类可读摘要。

- 只有 `exit_code=0` 且 `errors=[]` 才算通过；`warnings` 单独列出并分类处置（Overfull/Underfull 是版式提示，Undefined references/citations 是硬伤）。
- 报错按“文件:行号:消息”读，追到**第一个**未解决根因，再修下一处；一次修一类，避免“加一个宏包坏另一处”。
- 错误分类与配方见 `reference/compile_errors.md`：`undefined_control_sequence`（拼写/缺宏包/缺 `\newcommand`）、`missing_math_delimiter`、`environment_undefined`、`package_not_found`、`file_not_found`、`undefined_reference`、`undefined_citation`、`font_not_found`、`cascade`（上游报错引起的后续假错）。
- 改完必须重编译到日志无 “Rerun / Label(s) may have changed” 为止；交叉引用/参考文献多遍编译是正常现象，不是错误。

模板适配：先读模板的 `\documentclass`、必填字段、宏包加载顺序与示例文档；把内容迁入模板而不是把模板宏包硬塞进旧稿；缺 `.cls`/`.sty`/字体时按 `reference/compile_errors.md` 的“缺文件/缺字体”处置，并如实写进 `result.json` 的 `limits`。

## 6. 语义与模板核对

```bash
python3 "$SKILL_ROOT/scripts/check_math.py" /app/work/main_project 2>&1 | head -80
python3 "$SKILL_ROOT/scripts/check_refs.py" /app/work/main_project --json /app/work/refs_report.json
```

两个脚本都是**静态 lint**，只报告候选问题，不代替人工确认。逐条核对：

1. 每个编号公式是否有 label，引用是否用 `\eqref`/`\ref`，label 是否唯一。
2. `$`/`\(\)`/`\[\]`/`\left\right` 是否成对；是否存在 `eqnarray`。
3. 上下标是否裸叠写；函数名是否正体；单位是否走 `siunitx`；变量/描述性下标正斜体是否正确。
4. 定理/证明环境是否用 `amsthm` 且编号被正确引用。
5. `check_refs.py` 报告的 `undefined_ref`/`undefined_cite` 必须清零：先跑 `compile_latex.py` 到 rerun 提示消失，再核对；仍不命中的是 label/key 拼写或 .bib 缺条目。
6. `check_deliverables.py` 无 error：标题/要点名的章节/文献来源/产物非空齐全（error 项必须补齐，不能带病交付）。
7. 公式符号与正文叙述逐项一致（符号定义、下标含义、数值、单位、正负号）。
8. **内容来源硬规则**：正文每个数字、术语、公式、论断、引用都能回溯到材料；找不到依据的段落**删除或显式标「待确认」写入 `uncertainty`**，不用通用模板文字填充（genuinely-derived）。
9. 模板必填项（作者、单位、摘要、关键词、致谢、基金、参考文献格式、章节结构）逐项覆盖。

完整清单见 `reference/writing_checklist.md`（结构必填 / 来源 / 公式 / 表格 / 引用 / 双语迁移 / 交付闭环七组）。

## 7. 交付与 result.json

产物写入 `/app/output`，并附渲染预览：

- 可编辑源码：`.tex`、`.bib`、模板所需的 `.cls/.sty` 之外的内容文件。
- 编译产物：`.pdf`（必须真实编译得到，不是占位）。
- 预览：对每个重要页面/公式生成 PNG（`pdftoppm -png -r 150`）供检查。
- 编译日志与诊断：保留 `.log` 与 `compile_report.json`（便于复核）。

`result.json`（UTF-8，JSON）必须包含：

- `case_id`：原样回填。
- **原始 `output_contract` 中的全部字段**：按其字段名原样携带（如 `output_contract` 里声明了 `files`/`format`/`schema`，result.json 中要能逐项对应到实际产物路径）。
- `status`：`success`（全部完成且编译通过）/ `partial`（部分完成，需写清缺口）/ `failed`（无法完成，写清原因）。
- `artifacts`：产物清单 `[{path, kind, description}]`，路径相对 `/app/output`。
- `sources`：事实/数字/公式/引用的来源定位（材料文件 + 位置/页码 + 原文片段），可逐条回溯。
- `change_records`：每次修改的 `{location, before, after, reason}`；无修改则写空数组并说明“未改动”。
- `uncertainty` / `limits`：材料缺口、冲突、需人工确认项、未能满足的约束，逐条说明。
- `compile`：`{engine, engine_version, passes, exit_code, error_count, warning_summary, packages, document_class}`（来自编译脚本，供复现）。
- `completion`：`check_deliverables.py` 的核对结果（error/warning 数），供复核完整性。

填写模板与字段说明见 `templates/result_schema.md`。**只写真实发生的结果**；未完成的字段如实标 `null`/`"未完成"` 并在 `limits` 说明，不补造数字、分数或运行日志。示意输出见 `templates/result_schema.md` 末尾（明确标注为示例）。

落盘前先过内容完整性、再过契约校验（两者都 0 error 才算交付）：

```bash
python3 "$SKILL_ROOT/scripts/check_deliverables.py" \
  --tex /app/output/main.tex --case /input/case.json --task /input/task.md \
  --result /app/output/result.json --output-dir /app/output

python3 "$SKILL_ROOT/scripts/validate_result.py" \
  --case /input/case.json \
  --result /app/output/result.json \
  --output-dir /app/output
```

`check_deliverables.py` 报 error（缺标题、正文用 `\cite` 却无文献来源、产物为空/缺失）必须补齐；`validate_result.py` 报 error（缺 `case_id`、缺 `output_contract` 字段、`status` 非法、`artifacts` 指向不存在的文件）必须修复后重写。不要提交一份自己都校验不过的 `result.json`。

## 8. 异常处理

| 现象 | 处置 |
|---|---|
| 缺宏包/`.sty` | 先确认是否模板自带文件未拷入；再查 TeX 发行版是否已装（`kpsewhich xxx.sty`）；可用 `tlmgr` 安装且环境允许时安装，否则改用等价标准宏包并在 `limits` 记录。 |
| 缺字体 | `kpsewhich 字体.ttf` / `fc-list` 确认；换可用字体或回退 pdflatex+Type1 路线；记录缺失项。 |
| 模板 `.cls` 缺失 | 检查模板压缩包是否解压完整、是否放对目录；无法获得时明确写“模板类文件缺失，无法满足模板版式”，不伪造 `.cls`。 |
| 报错级联 | 只修第一个根因；修完重编译再取下一批，不要按 50 条错误逐条硬改。 |
| “Rerun / Label(s) may have changed” | 正常，继续编译到消失；不要当错误终止。 |
| 权限不足/只读 | 换到 `/app/work` 或 `/tmp` 可写目录；保留原始文件只读不改。 |
| 预算将尽 | 优先保存“已能编译的版本 + 诚实 result.json”，把未完成项写入 `limits`，再继续增强。 |

任何失败都要在 `result.json` 中如实区分：`missing_material`（材料缺失）/ `conflict`（材料冲突）/ `unsupported_template`（模板不支持）/ `compile_failed`（编译失败）/ `budget`（预算不足）/ `manual_confirm`（需人工确认）。

## 9. 自查清单（提交前逐项过）

- [ ] 读的是实际材料，不是标签或文件名假设。
- [ ] 稿件**覆盖全部要求小节**：标题/作者/摘要/关键词（按任务）+ 任务点名各节 + 参考文献，无缺失。（无材料依据的段落已删除或标「待确认」）
- [ ] 每个编号公式有唯一 label，引用用 `\eqref`/`\ref`。
- [ ] 无 `eqnarray`、无裸叠写上下标、无未配对 `\left\right`。
- [ ] 函数名正体、单位走 `siunitx`、变量斜体、描述性下标正体。
- [ ] 定理/证明用 `amsthm`，编号被正确引用。
- [ ] 至少一次从零完整编译成功，日志无 rerun/undefined 硬伤。
- [ ] `check_refs.py` 无 `undefined_ref`/`undefined_cite`/`duplicate_label`。
- [ ] `check_deliverables.py` 无 error（标题/章节/文献来源/产物非空）。
- [ ] 每个数字/术语/论断/引用可回溯到材料来源（`sources` 逐条给文件+位置+原文片段）。
- [ ] 符号与正文叙述逐项一致；数值/单位/正负号与材料一致。
- [ ] `result.json` 含 `case_id` 与全部原始 `output_contract` 字段，状态/来源/不确定性/修改记录如实。
- [ ] `validate_result.py` 返回 0 error（contract/case_id/status/artifacts 全部通过）。
- [ ] 可编辑 .tex 与真实 PDF/PNG 预览均交付，未完成项已在 `limits` 说明。

## 10. 最小调用示例（示意，非正式案例）

一个完整的“修公式 + 编译 + 交付”最小流程（输入为示意，输出为示意）：

```text
输入 case.json（示意）:
{"case_id":"demo-001","task":"fix_math","output_contract":{"files":["main.tex","main.pdf"],"format":"latex"}}
task.md（示意）: 修复 main.tex 中多行公式对齐与 \eqref 引用，编译通过并交付。

执行:
1. 读 /input/case.json、/input/task.md、材料 main.tex。
2. 把 eqnarray 改为 align，补 \label{eq:demo}，单位改 siunitx。
3. python3 $SKILL_ROOT/scripts/compile_latex.py --dir /app/work/demo --main main.tex --json /app/work/compile_report.json
4. python3 $SKILL_ROOT/scripts/check_math.py /app/work/demo
5. python3 $SKILL_ROOT/scripts/check_refs.py /app/work/demo --json /app/work/refs_report.json
6. cp main.tex main.pdf main.log /app/output/; pdftoppm -png -r 150 /app/output/main.pdf /app/output/preview
7. 写 /app/output/result.json（含 case_id、files、status=success、sources、change_records、compile）。
8. python3 $SKILL_ROOT/scripts/validate_result.py --case /input/case.json --result /app/output/result.json --output-dir /app/output

示意输出 result.json:
{"case_id":"demo-001","files":["main.tex","main.pdf"],"status":"success",
 "artifacts":[{"path":"main.tex","kind":"tex"},{"path":"main.pdf","kind":"pdf"}],
 "sources":[{"item":"能量守恒式","where":"材料 main.tex L12","quote":"E_k = ..."}],
 "change_records":[{"location":"main.tex eq:demo","before":"eqnarray","after":"align","reason":"对齐与编号规范"}],
 "uncertainty":[],"limits":[],"compile":{"engine":"pdflatex","passes":3,"exit_code":0,"error_count":0,"warning_summary":"无"}}
```

以上为**示意**，不冒充正式案例结果。正式案例由平台提供，按第 2–9 节实际执行。

## 11. 边界与限制

- 本技能负责 LaTeX 公式正确性、编译通过与可复核交付；不负责生成“正确答案”，事实与数字始终以材料为准。
- `check_math.py` / `check_refs.py` / `check_deliverables.py` 是启发式 lint，可能有漏报/误报；最终结论必须人工（或 Agent 逐项）确认。
- `validate_result.py` 只做 result.json 的结构与契约核对，不评判内容正确性；内容仍以材料与模板为准。
- 模板/期刊特有要求优先于本技能默认规则；冲突时在 `change_records`/`limits` 记录取舍。
- 不保证在任意非标准 TeX 发行版或私有宏包环境可编译；环境差异如实写入 `limits`。
