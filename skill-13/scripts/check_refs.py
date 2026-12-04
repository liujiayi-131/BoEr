#!/usr/bin/env python3
r"""LaTeX 交叉引用与参考文献核对（启发式 lint，非 verifier）。

输入：若干 .tex（以及同目录下的 .aux / .bib）。
输出：
  - undefined_refs： \ref/\eqref/\autoref/\cref/\pageref 指向 .aux 中不存在的 label
  - undefined_cites： \cite 族指向 .aux 中不存在的引用键
  - duplicate_labels： 同一 \label 键出现多次（跨项目文件）
  - unused_labels： .aux 中有定义但正文从未引用的 label（提示，非错误）
  - uncited_entries： .bib 中存在但正文从未 \cite 的条目（提示，非错误）

用法：
  python3 check_refs.py DIR [DIR ...] [--json OUT.json]

本脚本只报告候选问题，最终结论需结合材料与编译结果人工/Agent 复核。
Exit code 恒为 0（作为 lint；如需作为门禁可用 --strict 使 undefined 项导致非 0）。
"""

import argparse
import json
import re
import sys
from pathlib import Path

LABEL_RE = re.compile(r"\\label\s*\{\s*([^}]+)\s*\}")
REF_RE = re.compile(r"\\(?:eqref|ref|autoref|cref|Cref|pageref|vref|Vref|nameref)\s*\{\s*([^},]+?)\s*\}")
CITE_RE = re.compile(r"\\(?:cite|citep|citet|citealp|citealt|citeauthor|citeyear|nocite)\s*(?:\[[^\]]*\])*\s*\{\s*([^}]+?)\s*\}")
NEWLABEL_RE = re.compile(r"\\newlabel\s*\{([^}]+)\}")
BIBCITE_RE = re.compile(r"\\bibcite\s*\{([^}]+)\}")
BIB_ENTRY_RE = re.compile(r"@[A-Za-z]+\s*\{([^,\s]+)\s*,")


def strip_comments(line):
    out = []
    i = 0
    while i < len(line):
        c = line[i]
        if c == "\\":
            out.append(c)
            if i + 1 < len(line):
                out.append(line[i + 1])
                i += 2
                continue
        elif c == "%":
            break
        else:
            out.append(c)
        i += 1
    return "".join(out)


def iter_tex(roots):
    for r in roots:
        p = Path(r)
        if p.is_file():
            yield p
        else:
            yield from sorted(p.rglob("*.tex"))


def load_aux(roots):
    """Return (labels, citekeys) union over .aux files under roots."""
    labels, cites = set(), set()
    for r in roots:
        p = Path(r)
        search = [p] if p.is_dir() else [p.parent]
        for d in search:
            for aux in d.rglob("*.aux"):
                txt = aux.read_text(encoding="utf-8", errors="replace")
                labels.update(NEWLABEL_RE.findall(txt))
                cites.update(BIBCITE_RE.findall(txt))
    return labels, cites


def load_bib(roots):
    keys = set()
    for r in roots:
        p = Path(r)
        search = [p] if p.is_dir() else [p.parent]
        for d in search:
            for bib in d.rglob("*.bib"):
                txt = bib.read_text(encoding="utf-8", errors="replace")
                keys.update(BIB_ENTRY_RE.findall(txt))
    return keys


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dirs", nargs="*", default=["."])
    ap.add_argument("--json", default=None)
    ap.add_argument("--strict", action="store_true",
                    help="undefined refs/cites 导致非 0 退出")
    args = ap.parse_args()

    aux_labels, aux_cites = load_aux(args.dirs)
    bib_keys = load_bib(args.dirs)

    label_locs = []      # (file, line, key)
    ref_locs = []        # (file, line, key)
    cite_locs = []       # (file, line, key)
    for tex in iter_tex(args.dirs):
        for i, raw in enumerate(tex.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            line = strip_comments(raw)
            for m in LABEL_RE.finditer(line):
                label_locs.append((str(tex), i, m.group(1)))
            for m in REF_RE.finditer(line):
                for k in m.group(1).split(","):
                    k = k.strip()
                    if k:
                        ref_locs.append((str(tex), i, k))
            for m in CITE_RE.finditer(line):
                for k in m.group(1).split(","):
                    k = k.strip()
                    if k:
                        cite_locs.append((str(tex), i, k))

    issues = []

    # duplicate labels
    seen = {}
    for f, i, k in label_locs:
        if k in seen:
            issues.append(("duplicate_label", f, i, f"\\label{{{k}}} 重复：此前在 {seen[k]}"))
        else:
            seen[k] = f"{f}:{i}"

    # undefined refs
    for f, i, k in ref_locs:
        if aux_labels and k not in aux_labels:
            issues.append(("undefined_ref", f, i, f"\\ref{{{k}}} 目标不在 .aux（可能未编译到该处/拼写不一致）"))

    # undefined cites
    for f, i, k in cite_locs:
        if aux_cites and k not in aux_cites:
            issues.append(("undefined_cite", f, i, f"\\cite{{{k}}} 未命中 .aux（可能 .bib 缺条目或未跑 bibtex/biber）"))

    # info: labels never referenced, bib entries never cited
    infos = []
    if aux_labels:
        referenced = {k for _, _, k in ref_locs}
        for k in sorted(aux_labels):
            if "@" in k:  # cleveref/hyperref 内部标签，跳过
                continue
            if k not in referenced:
                infos.append(("unused_label", "", 0, f"label {k} 在 .aux 有定义但正文未引用"))
    if bib_keys:
        cited = {k for _, _, k in cite_locs}
        for k in sorted(bib_keys):
            if k not in cited:
                infos.append(("uncited_entry", "", 0, f".bib 条目 {k} 未被 \\cite 引用"))

    for code, f, i, msg in issues:
        loc = f"{f}:{i}" if i else f
        print(f"{loc}: [{code}] {msg}")
    for code, f, i, msg in infos:
        print(f"[info][{code}] {msg}")

    hard = [x for x in issues if x[0] in ("undefined_ref", "undefined_cite", "duplicate_label")]
    report = {
        "aux_labels": len(aux_labels),
        "aux_cites": len(aux_cites),
        "bib_entries": len(bib_keys),
        "issue_count": len(issues),
        "issues": [{"code": c, "file": f, "line": i, "message": m} for c, f, i, m in issues],
        "infos": [{"code": c, "message": m} for c, f, i, m in infos],
    }
    if args.json:
        Path(args.json).write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"--- aux_labels={len(aux_labels)} aux_cites={len(aux_cites)} bib={len(bib_keys)}; "
          f"{len(issues)} candidate issue(s), {len(infos)} info(s) ---")
    if not aux_labels:
        print("NOTE: 未找到 .aux；先运行 compile_latex.py 再核对引用。")
    if args.strict and hard:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())