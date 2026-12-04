#!/usr/bin/env python3
r"""Manuscript completeness checker（稿件完整性核对，启发式）。

在交付前核对「稿件是否写全了」，并把结果做成可复核的清单。与 validate_result.py 互补：
validate_result.py 只核对 result.json 的契约结构，本脚本核对 .tex 的内容完整性与产物非空。

用法：
  python3 check_deliverables.py --tex /app/output/main.tex \
      --case /input/case.json [--task /input/task.md] \
      [--result /app/output/result.json] [--output-dir /app/output] [--json OUT.json]

检查项（severity: error / warning / info）：
  - .tex 存在且非空（error）
  - 标题 \title/标题环境（error）
  - 作者 \author（warning）
  - 摘要 abstract（warning，任务要求时 error）
  - 关键词 keywords（warning，任务要求时 error）
  - 章节 \section 数量（warning：过少）
  - 出现 \cite 则必须有文献来源（\bibliography/\printbibliography/thebibliography）（error）
  - 出现公式环境则有 \label（warning）
  - result.json 的 artifacts 全部存在且非空（error）
  - sources / change_records 非空（warning）

Exit 0：无 error；1：存在 error。脚本只报候选，最终以材料与任务为准。
"""

import argparse
import json
import re
import sys
from pathlib import Path

SEC_RE = re.compile(r"\\(?:part|chapter|section|subsection|subsubsection)\s*[\[{]")
TITLE_RE = re.compile(r"\\title\s*[\[{]")
AUTHOR_RE = re.compile(r"\\author\s*[\[{]")
ABSTRACT_RE = re.compile(r"(\\begin\{abstract\}|\\abstract\s*[\[{]|\\section\s*\*?\s*\{[^}]*abstract|[Aa]bstract\})")
KEYWORD_RE = re.compile(r"(\\keywords?\s*[\[{]|[Kk]eywords?[:\s]|关键词)")
CITE_RE = re.compile(r"\\(?:cite|citep|citet|citeauthor|citeyear|nocite|parencite|textcite)\s*(?:\[[^\]]*\])*\s*\{")
BIB_RE = re.compile(r"(\\bibliography\s*\{|\\printbibliography|\\begin\{thebibliography\})")
LABEL_RE = re.compile(r"\\label\s*\{")
EQ_ENV_RE = re.compile(r"\\begin\{(?:equation|align|gather|multline|eqnarray)\b")


def need_field(task_text, terms):
    if not task_text:
        return False
    tl = task_text.lower()
    return any(t.lower() in tl for t in terms)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tex", required=True)
    ap.add_argument("--case", default=None)
    ap.add_argument("--task", default=None)
    ap.add_argument("--result", default=None)
    ap.add_argument("--output-dir", default=None)
    ap.add_argument("--json", default=None)
    args = ap.parse_args()

    findings = []

    tex_path = Path(args.tex)
    if not tex_path.exists():
        findings.append(("error", "tex", f"稿件不存在：{tex_path}"))
        finish(findings, args)
        return 1
    try:
        tex = tex_path.read_text(encoding="utf-8", errors="replace")
    except Exception as exc:
        findings.append(("error", "tex", f"无法读取稿件：{exc}"))
        finish(findings, args)
        return 1

    if len(tex.strip()) < 100:
        findings.append(("error", "tex", f"稿件疑似为空（{len(tex.strip())} 字符），不是完整产物"))
        finish(findings, args)
        return 1

    task_text = ""
    if args.task and Path(args.task).exists():
        task_text = Path(args.task).read_text(encoding="utf-8", errors="replace")

    case = {}
    if args.case and Path(args.case).exists():
        try:
            case = json.loads(Path(args.case).read_text(encoding="utf-8"))
        except Exception:
            case = {}

    # 标题
    if not TITLE_RE.search(tex) and not re.search(r"\\maketitle", tex):
        findings.append(("error", "title", "缺少 \\title 与 \\maketitle（稿件标题缺失）"))
    # 作者
    if not AUTHOR_RE.search(tex):
        findings.append(("warning", "author", "缺少 \\author（如任务要求作者信息则为 error）"))
        if need_field(task_text, ["作者", "author"]):
            findings[-1] = ("error", "author", "任务要求作者信息但稿件缺少 \\author")
    # 摘要
    has_abs = bool(ABSTRACT_RE.search(tex))
    if not has_abs:
        findings.append(("warning", "abstract", "缺少摘要环境/摘要文字"))
        if need_field(task_text, ["摘要", "abstract"]):
            findings[-1] = ("error", "abstract", "任务要求摘要但稿件缺少 abstract")
    # 关键词
    has_kw = bool(KEYWORD_RE.search(tex))
    if not has_kw and need_field(task_text, ["关键词", "keywords?", "keyword"]):
        findings.append(("error", "keywords", "任务要求关键词但稿件缺少 keywords"))
    # 章节数量
    nsec = len(SEC_RE.findall(tex))
    if nsec == 0 and len(tex) > 400:
        findings.append(("warning", "sections", "正文较长但没有任何 \\section 结构"))
    # 引用与文献
    has_cite = bool(CITE_RE.search(tex))
    has_bib = bool(BIB_RE.search(tex))
    if has_cite and not has_bib:
        findings.append(("error", "bibliography", "正文使用 \\cite 但缺少 \\bibliography/\\printbibliography/thebibliography"))
    if has_bib and not has_cite and need_field(task_text, ["参考文献", "reference", "引用"]):
        pass  # 有文献来源即可
    # 公式 label
    n_eq = len(EQ_ENV_RE.findall(tex))
    n_lab = len(LABEL_RE.findall(tex))
    if n_eq > 0 and n_lab < n_eq:
        findings.append(("warning", "labels", f"{n_eq} 个公式环境但仅有 {n_lab} 个 \\label（编号公式应按需加 label）"))

    # result.json 产物存在性与来源
    if args.result and Path(args.result).exists():
        try:
            result = json.loads(Path(args.result).read_text(encoding="utf-8"))
        except Exception:
            result = {}
        out_dir = Path(args.output_dir) if args.output_dir else Path(args.result).parent
        arts = result.get("artifacts") if isinstance(result, dict) else []
        for a in arts if isinstance(arts, list) else []:
            if not isinstance(a, dict):
                continue
            p = a.get("path")
            if not p:
                continue
            f = out_dir / p
            if not f.exists():
                findings.append(("error", f"artifact:{p}", "产物文件不存在"))
            elif f.stat().st_size == 0:
                findings.append(("error", f"artifact:{p}", "产物文件为空"))
        if isinstance(result, dict):
            if not result.get("sources"):
                findings.append(("warning", "sources", "result.json 的 sources 为空（主张应有来源定位）"))
            if not result.get("change_records"):
                findings.append(("warning", "change_records", "result.json 的 change_records 为空（如无改动应显式说明）"))

    return finish(findings, args, nsec=nsec, n_eq=n_eq, n_lab=n_lab, has_cite=has_cite, has_bib=has_bib)


def finish(findings, args, **info):
    errors = [f for f in findings if f[0] == "error"]
    warnings = [f for f in findings if f[0] == "warning"]
    for sev, field, msg in findings:
        print(f"[{sev.upper()}] {field}: {msg}")
    extra = " | ".join(f"{k}={v}" for k, v in info.items() if v is not None)
    print(f"--- {len(errors)} error(s), {len(warnings)} warning(s)" +
          (f"（{extra}）" if extra else "") + " ---")
    print("NOTE: 启发式核对；以材料与任务为准，error 项须修复后再交付。")
    if args.json:
        Path(args.json).write_text(json.dumps({
            "error_count": len(errors), "warning_count": len(warnings),
            "findings": [{"severity": s, "field": f, "message": m} for s, f, m in findings],
        }, ensure_ascii=False, indent=2), encoding="utf-8")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())