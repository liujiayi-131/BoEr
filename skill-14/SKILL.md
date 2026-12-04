---
name: nanopublication-assertion-mining
description: 从科研论文中拆解单一可验证断言、绑定最小充分证据片段与来源元数据并导出可机器读取的 Nanopublication 结构时使用。触发场景：把论文结论段拆成逐条可独立判断真假的科研断言、处理复合句中的并列与因果结构、保留条件与限定范围、为每条断言关联原文证据与页码/段落位置、记录论文/作者/年份/版本/DOI 等来源元数据、对断言粒度/证据充分性/关系方向/主体明确性/来源可追溯性做可复现的质量检查。不用于整段摘要的单纯翻译或概括、不直接回答主观开放题、也不替代人工对最终结论的复核。
---

# Nanopublication 断言拆解（nanopublication-assertion-mining）

本 Skill 指导 Agent 把一篇**真实论文**中的结论性段落拆成**逐条可独立判断真假的科研断言**，为每条断言绑定**最小充分证据片段与原位定位**，并导出**可机器读取**的 Nanopublication 结构。核心突破方向是**断言拆解**：处理复合句中的并列与因果结构、保留条件与限定范围；证据绑定、来源元数据与质量检查作为配套环节，共同满足「拆得细、对得上、追得回、读得懂」。

## 1. 运行约定（Harbor / DeepSeek Harness）

- 原始输入在 `/input/case.json` 与 `/input/task.md`（或题面指定的其他路径）；**先读实际文件**，不要凭标签臆测内容。若存在 `environment/resources.yaml`，其声明的材料相对路径以该文件所在目录为准。
- 案例材料按 `case.json` 给出的路径读取。PDF 只给原文，**没有预提取的答案层**；解析用运行环境提供的 `pdf-text-tool`（文本层抽取）、`pdf-render-tool`（版面渲染）或 `ocr-tool`（扫描件），以实际文件内容为准。
- 工作目录 `/app/work`；最终产物与可编辑成品写入 `/app/output`。
- 每个案例必须产出 `/app/output/result.json`，包含 `case_id` 与 `output_contract` 声明的**全部字段**，外加诚实的状态、来源元数据、不确定性与改动记录。除 `result.json` 外可附带 `assertions.json`/`assertions.md` 等便于复核的中间产物。
- 预算：64 次模型请求、900 秒、每次响应含推理不超过 16384 token。**先落盘诚实的部分结果，再增量改进**。
- 禁止编造软件状态、科学数据、测试成绩、正式案例答案或运行日志。材料缺失、无法判断、运行失败必须分别说明。

## 2. 输入输出

**输入**（每次案例）：
1. `case.json`：`case_id`、任务要求、`output_contract`（结果字段契约，必须逐字段回填）、材料路径、目标导出格式。
2. `task.md`：题面与补充约束。
3. 论文材料（PDF / 纯文本 / 结构化 JSON 中的一种或多种；可能含图、表、公式、参考文献）。
4. 可选 `resources.yaml`：公开输入文件清单与路径解析基准。

**输出**（写入 `/app/output/`）：
1. `result.json`：结构化抽取结果（见 §8），包含 `case_id` 与 `output_contract` 全部字段。
2. 可选 `assertions.json`：同 `result.json` 中 `nanopublications` 的独立副本，便于下游程序直接解析。
3. 可选 `assertions.md`：人读版清单，每条断言附证据与定位，便于人工逐条复核。

## 3. 总流程（按序执行，可回退重做）

1. **读输入**：解析 `case.json` 提取 `case_id`、`output_contract`、材料路径；读 `task.md`；定位 `resources.yaml`（若有）。
2. **盘点材料**：列出全部材料文件；确认格式（PDF/文本/JSON）；抽取正文文本，记录每页/每段/每节的定位信息与文件来源。
3. **切分候选断言段**：识别结论性、结果性、方法有效性等**可直接判真假**的陈述句或从句簇；纯综述性、引荐性、衔接性文字单独标记，不强行拆。
4. **断言拆解**：按 §4 把候选段拆成单关系、自洽、保留条件与限定的断言。
5. **证据绑定**：按 §5 为每条断言定位最小充分证据片段与原位（页码/段落/图/表/公式）。
6. **来源元数据**：按 §6 记录论文、作者、年份、版本、DOI/标识符。
7. **质量检查**：按 §7 逐条检查粒度、证据充分性、关系方向、主体明确性、来源可追溯性。
8. **写输出**：生成 `result.json`、`assertions.json`、`assertions.md`；回填 `output_contract`。
9. **自查**：断言数、每条可独立判真假、每条可回溯原文、无材料外新增事实、异常已标注。

## 3.1 交付清单（对应评分点）与完成度门禁

评分项与本 Skill 产物的对应关系（写输出前逐项核对）：

| 评分点 | 交付物 | 完成度门禁 |
|-|-|-|
| 任务完成度 / 结果正确性 | `result.json` 的 `nanopublications`：单关系、方向忠于原文、条件与限定保留 | 每条断言可独立判真假 |
| 结果完整性 | `assertion{subject,relation,object,conditions,scope,qualifiers,modality,polarity,confidence_basis}` + `evidence{quote,type,reason,location}` + `provenance` + `paper` + `np_id/assertion.id/paper.id` | 无空必填字段；空值须为显式 `null` 并写原因 |
| 结果可核验性 | `evidence.location` + `locator_string` + `paper` 来源元数据 | 他人可凭定位回到原文；定位缺口已标 |
| 质量增益 / 效率增益 | `checks.*` 五项 + 确定性脚本 `validate`/`lint`/`scaffold` | `validate` 无 `errors`；未通过项写入 `uncertainty` |
| 增益可验证 | `comparison.json`（用 `templates/comparison_template.json`，见 §7.1 与 `docs/GAIN_VERIFICATION.md`） | 对照口径如实记录，基线不可得时写 `unavailable` |
| 创新证据 | `docs/INNOVATION.md` 三项判据 + `checks` 的机器可查字段 | 三项创新各对应一个可复核字段 |
| 可靠体验 | §10 异常处理 + `docs/ROBUSTNESS.md` 实测 | 异常输入不崩、不编造 |

**完成度门禁**：只有「每条断言都有非空 `subject/relation/object`、非空 `evidence.quote`、`confidence_basis`、`np_id/paper_id`、五项 `checks` 布尔值，且 `validate` 无 `errors`」时，才允许写 `status=success`；否则写 `partial` 并在 `limits` 写清缺口。`success` 是「覆盖任务且可回溯」的判语，不是「写完了」的默认值。

## 4. 核心：断言拆解（重点）

### 4.1 原子断言判据

一条合格断言 = **一个主体** + **一个关系（谓词）** + **一个对象** + **使其完整成立所需的全部条件/限定**。判据：

- **单关系**：整条只表达一个可在证据上判真假的命题。若一句话需要「和/而/但/因为/因此/当…时」连接两个独立命题，通常应拆分。
- **自洽可判**：脱离上下文也能判断真假，指代必须消解到具体实体（§4.8）。
- **保留限定**：样本量、p 值、置信区间、剂量、温度、种群、时间窗、「在小鼠中」「体外」「我们假设」等限定与条件必须并入断言，**不得静默丢弃**。断言只在所述范围内成立。
- **不改变方向**：主谓宾方向忠于原文，不颠倒因果，不把相关升格为因果。

### 4.2 并列结构（把「和/与/并且」拆开）

「A 与 B 均有效」→ 「A 有效」+「B 有效」两条。拆分后各自可独立判真假。

例外：并列项同属一个**量化值或共同条件**时保持一条，避免拆散量化对象。例：「30/60 例缓解，缓解率 50%」是一条（数字与比例同指一组受试者），不拆成两条。

### 4.3 因果结构（关系必须显式，方向不能倒）

「因为 P，所以 Q」→ 拆为：
- （a）「P 成立」（事实断言，若有独立证据）；
- （b）「P 导致/促进/增加 Q」（因果断言）。

规则：

- 因果断言的主语是**原因**，宾语是**结果**，`relation` 用 `causes/increases/decreases` 等受控词（见 `docs/CONTROLLED_VOCAB.md`）。
- 原文只报告**相关**（correlates/associated）时，不得写 `causes`；保留原文措辞对应的关系词，并在 `uncertainty` 记录「原文仅报告关联」。
- 机制性解释（「……通过抑制 X 而起效」）拆为事实断言 + 机制断言，机制作为推断时标 `confidence_basis: inference`。

### 4.4 条件句（条件进 `conditions`，不是独立断言）

「若 C，则 X 表现 E」→ 一条断言：`subject=X`，`relation=exhibits`，`object=E`，`conditions=["C"]`。条件不是因果论断，除非原文明确声明 C 是原因。

「只有在 C 下 X 才有效」→ 条件必须保留（`conditions=["only when C"]`），不能改成无条件的「X 有效」。

### 4.5 让步句（主句为断言，让步从属为背景）

「尽管 A，但 B」→ 主判断 B（`conditions` 记「despite A」）；若 A 本身是独立事实且有证据，则另拆一条背景断言，`modality` 标 `conceded/background`。

### 4.6 比较结构（比较关系 + 统计限定）

「X 比 Y 更有效（p<0.05）」→ `subject=X`，`relation=is_more_effective_than`，`object=Y`，统计信息（p 值、效应量、95% CI、样本量）写入 `conditions` 或 `qualifiers`，不得省略。

### 4.7 嵌套从句与定语（拆出背景断言）

「该方法（在数据集 D 上验证）提高了准确率」→
- （a）「该方法提高准确率」（主断言）；
- （b）「该方法在 D 上得到验证」（背景断言）。
定语从句若承载可独立判真的事实即拆出；反之并入限定。

### 4.8 指代消解

「它/该结果/前者/后者/上述方法」必须回填具体实体（方法名、化合物、细胞系、数值等）。无法唯一确定时，标 `checks.subject_unambiguous=false` 并在 `uncertainty` 说明，**不猜测主体**。

### 4.9 粒度判据（防止整段塞一条）

典型反模式与处置：

| 反模式 | 判定 | 处置 |
|-|-|-|
| 整段摘要塞进一条 `assertion.text` | 含多个关系词或句号分隔多命题 | 逐句/逐从句拆 |
| 「研究表明 X、Y、Z……」 | 三个并列结论 | 拆三条 |
| 「X 有效，且副作用低」 | 两个不同主体—关系对 | 拆两条 |
| 隐性全称「X 治愈疾病」 | 原文限「在小鼠中」却未保留 | 补 `scope`，或标 `assertion_overbroad` |

确定性初判可用 `scripts/nanopub_engine.py lint`（见 §9）。

## 5. 证据绑定与定位

- **最小充分片段**：能同时覆盖 `subject + relation + object` 的最短原文引文，优先整句或完整从句；不要把关系词切开。
- **直接 vs 间接**：证据片段直接陈述该断言 → `evidence_type: direct`；只覆盖部分或需一步显式推理 → `indirect`，并在 `uncertainty` 写明推理步；背景假定 → `assumption`。
- **原文位置**：记录页码、章节、段落、句序、图/表/公式编号中**能实际取得**的字段；缺字段标 `field_missing` 而非编造页码。
- **解析依赖**：文本层直取用 `pdf-text-tool`；扫描件走 `ocr-tool`，并在 `uncertainty` 说明 OCR 置信度；版面（双栏、表格跨页）用 `pdf-render-tool` 核对定位。
- 找不到支撑片段 → `checks.evidence_sufficient=false`，`uncertainty` 写「未定位到支撑」，**不编造证据**。详见 `docs/EVIDENCE_BINDING.md`。

## 6. 来源元数据

每条断言可回溯的最小链路：`assertion → evidence.quote → evidence.location → paper`。`paper` 记录：

- `title`、`authors`、`year`、`venue`、`version`（预印本/正式版/修订）；
- `identifiers`：DOI（可取得时）、arXiv、PMID、数据集 DOI 等；缺的标 `null`，不编造；
- `source_file`：材料中的实际文件名。

DOI 只写实际出现在材料中的值；无法取得时留 `null` 并在 `uncertainty` 说明。规范化与去重规则见 `docs/CONTROLLED_VOCAB.md` 与 `scripts/nanopub_engine.py normalize`。

## 7. 质量检查（可复现判定依据）

每条断言按下列五项检查，结果写入 `checks`，判据可复现（详见 `docs/QUALITY_CHECKS.md`）：

- `granularity_ok`：单关系、无未拆并列/因果/让步/比较。
- `evidence_sufficient`：证据片段含主体与关系，方向一致。
- `relation_valid`：关系词在受控词表内，未把相关写成因果、未倒向。
- `subject_unambiguous`：主体已消解且与证据主体一致。
- `source_traceable`：定位与来源元数据齐全或缺口已标。

`quality_report` 汇总计数（通过/未通过条数、未通过项清单）。未通过项是**诚实标注**，不影响 `status` 本身；`status` 只按「是否覆盖题目要求且能回到材料定位」如实填 `success/partial/failed`。

### 7.1 增益可验证（基线 vs Skill 对照）

写 `result.json` 后，用 `templates/comparison_template.json` 生成 `comparison.json`，记录每个固定案例的基线口径（未加载 Skill 的典型表现）与本 Skill 输出，再用 `scripts/nanopub_engine.py gain --comparison comparison.json` 计算 `assertion_granularity_delta`、`evidence_binding_delta`、`traceability_delta`。口径与诚实边界见 `docs/GAIN_VERIFICATION.md`；基线不可得写 `unavailable`，不编造对照数字。对照由平台固定白板提供，`comparison.json` 只是可复核的产物侧记录。

## 8. result.json 结构

`result.json` 必须包含 `output_contract` 声明的全部字段（字段可增不可减）；下面是通用骨架，`nanopublications` 为本题核心结构：

```json
{
  "case_id": "<来自 case.json>",
  "status": "success | partial | failed",
  "output_contract": { "<逐字段回填 output_contract 的约定值>" },
  "paper": {
    "id": "np-paper-1",
    "title": "……", "authors": ["……"], "year": 2026, "venue": "……",
    "version": "……", "identifiers": { "doi": "……", "arxiv": null, "pmid": null },
    "source_file": "……"
  },
  "nanopublications": [
    {
      "np_id": "urn:uuid:……",
      "assertion": {
        "id": "a1", "text": "在<条件>下，<subject> <relation> <object>",
        "subject": "……", "relation": "causes", "object": "……",
        "conditions": ["……"], "scope": "……", "qualifiers": ["……"],
        "modality": "factual", "polarity": "positive", "confidence_basis": "direct_quote"
      },
      "evidence": {
        "quote": "……", "evidence_type": "direct",
        "location": { "page": 3, "section": "Results", "paragraph": 2, "sentence": 1, "figure": null, "table": null }
      },
      "provenance": { "paper_id": "np-paper-1", "element": "sentence", "locator_string": "p.3, Results, ¶2, s.1" },
      "uncertainty": { "has": false, "notes": [] },
      "checks": {
        "granularity_ok": true, "evidence_sufficient": true,
        "relation_valid": true, "subject_unambiguous": true, "source_traceable": true
      }
    }
  ],
  "quality_report": { "checked": 0, "passed": 0, "issues": [] },
  "change_record": [ { "op": "split", "from": "……", "to": ["a1", "a2"], "reason": "并列两个独立命题" } ],
  "uncertainty": [], "material_gaps": [], "limits": "……"
}
```

字段定义（`subject/relation/object/conditions/scope/qualifiers/modality/polarity/confidence_basis/evidence_type/…`）与取值见 `docs/FIELD_DICTIONARY.md` 与 `docs/CONTROLLED_VOCAB.md`。Schema 模板见 `templates/result_template.json`。

## 9. 脚本与资源

- `scripts/nanopub_engine.py`：标准库实现，子命令：
  - `validate --in result.json`：校验必填字段、`np_id`/`assertion.id` 唯一性、关系词在词表内、枚举值合法、无空证据；
  - `genid --prefix np --count N`：生成稳定 `np_id`（与主体无关的确定性 ID）；
  - `normalize --in result.json`：DOI 小写去空白、来源元数据补齐/显式置空；
  - `lint --in result.json`：粒度与质量启发式初判（并列/因果连接词计数、宽断言、缺限定、缺定位），输出建议清单，不改变数据；
  - `scaffold --case case.json --out result.json`：从 `case.json` 的 `output_contract` 生成 `result.json` 骨架（回填键、paper/quality_report 占位），避免漏字段；
  - `gain --comparison comparison.json`：计算对照的断言粒度/证据绑定/可回溯三项 delta。
  运行方式：`python3 scripts/nanopub_engine.py <subcommand> --help`。
- `docs/FIELD_DICTIONARY.md`：字段字典（字段名、类型、含义、取值、示例）。
- `docs/CONTROLLED_VOCAB.md`：受控关系词表与枚举取值、关系词映射规则。
- `docs/DECOMPOSITION_RULES.md`：断言拆解逐类规则与边例。
- `docs/EVIDENCE_BINDING.md`：证据最小充分性、直接/间接判据、定位方法、扫描件处置。
- `docs/QUALITY_CHECKS.md`：五项检查的可复现判定依据与反模式。
- `docs/ROBUSTNESS.md`：异常输入实测（异常 JSON 拒绝、防注入、缺定位不补造）。
- `docs/INNOVATION.md`：三项创新点、机器可查字段与方法边界。
- `docs/GAIN_VERIFICATION.md`：基线 vs Skill 对照口径与诚实边界。
- `templates/result_template.json`：`result.json` 模板。
- `templates/comparison_template.json`：`comparison.json` 对照模板。
- `examples/assertion-examples.md`：**20 条拆解示例**（教学用，逐条标注为示意、非正式案例）。
- `examples/case_set.md`：**10 题拆解自测题集**（教学示意，非正式案例）。
- `examples/example_output.md`：**示意输出**（标注为示例，非正式案例结果）。

## 10. 异常处理与失败降级

| 异常 | 处置 |
|-|-|
| 扫描版无文本层 | 走 `ocr-tool`；OCR 失败则标 `partial/failed`，保留已得部分，写 `material_gaps` |
| 原文无法访问 | 标 `material_gaps`，不编造内容，`status` 如实降级 |
| 断言找不到支撑片段 | `checks.evidence_sufficient=false`，`uncertainty` 说明，不补造证据 |
| 断言与证据冲突 | 保留两者并写 `uncertainty`：「证据与断言方向不一致」，不强行删改 |
| 主体指代不唯一 | 标 `subject_unambiguous=false`，不猜测 |
| 关系词无语境把握 | 用最保守措辞（如 `affects` 而非 `causes`），写 `uncertainty` |
| `output_contract` 字段缺失/语义不明 | 按骨架合理回填并写 `limits`，缺失字段写 `null`/`unknown` 并说明 |
| 预算/时间不足 | 先落盘已得断言与 `result.json`（`status: partial`），写清 `limits` |

## 11. 最小调用示例

输入（示意）：`case.json` 指定一份论文 PDF 与 `output_contract`（要求返回 `assertions` 及每条的 `evidence`/`source`）；论文含一段「We found that A reduced X and increased Y, because it inhibited Z (p<0.01, n=60).」

调用（示意）：

```bash
# 1) 由 output_contract 生成 result.json 骨架（不漏字段）
python3 scripts/nanopub_engine.py scaffold --case /input/case.json --out /app/output/result.json
# 2) 抽取正文文本并按页/段定位
#    （运行环境内用 pdf-text-tool；此处只列本 Skill 自带脚本）
# 3) 拆解并回填 result.json 后做确定性校验与初判
python3 scripts/nanopub_engine.py validate --in /app/output/result.json
python3 scripts/nanopub_engine.py lint --in /app/output/result.json
# 4) 生成对照记录并计算增益
python3 scripts/nanopub_engine.py gain --comparison /app/output/comparison.json
```

示意输出（**仅示例，非正式案例结果**）：`validate` 报告字段/ID/词表/枚举全部通过；`lint` 对原文例句建议拆出「A 降低 X」「A 增加 Y」「A 抑制 Z（机制推断）」三条，并把 `p<0.01, n=60` 保留在 `qualifiers`。完整示意见 `examples/assertion-examples.md` 与 `examples/example_output.md`。

## 12. 适用范围与限制

- 适用于中英文科技论文/综述中**可直接判真假的结论性、结果性陈述**；对纯思辨、纲领性或高度依赖上下文的论述，拆解价值有限，应如实标注。
- 受控词表与拆解规则是**确定性可复用**的方法；主体消解、关系词择取、证据最小充分性判断是启发式，需 Agent 结合上下文复核，不替代人工审校。
- 本 Skill 不内置文献检索数据库；证据取自案例提供的原文材料，来源元数据只记录材料中实际出现的值。
- 输出是**可复核的结构化记录**，不是对论文结论的背书或新科学主张。