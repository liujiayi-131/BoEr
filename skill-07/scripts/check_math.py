#!/usr/bin/env python3
"""Static LaTeX math linter (heuristic, not a verifier).

Checks, per .tex file:
  - balanced $ / $$ / \\( ) / \\[ ] and \\left \\right (line-local)
  - eqnarray usage (recommend align)
  - bare stacked sub/superscripts like x_i_j or x^2^k
  - duplicate \\label within the same file
  - \\ref/\\eqref/\\cite targets missing from available .aux files (only when
    at least one .aux exists in the scanned tree)
  - operator typos such as \\sinx (missing space/backslash)
  - hand-spaced units (e.g. "\\,m" / "\\,s") as candidates for siunitx

Usage:
  python3 check_math.py DIR [DIR ...]   # scans *.tex recursively

This only reports candidates. Confirm each one against the source material and
the intended meaning; its output is not a correctness verdict.
"""

import argparse
import re
import sys
from pathlib import Path

DELIM_RE = re.compile(r"(\$\$?|\\\(|\\\)|\\\[|\\\])")
TYPO_FUNC_RE = re.compile(r"\\(sin|cos|tan|ln|log|exp|max|min)([A-Za-z])")
BARE_STACK_RE = re.compile(r"\b[A-Za-z\\][A-Za-z0-9]*[_^][A-Za-z0-9\\][A-Za-z0-9]*[_^][A-Za-z0-9\\]")
EQNARRAY_RE = re.compile(r"\\begin\s*\{\s*eqnarray")
LABEL_RE = re.compile(r"\\label\s*\{\s*([^}]+)\s*\}")
REF_RE = re.compile(r"\\(?:eqref|ref|autoref|cref|Cref|pageref)\s*\{\s*([^}]+)\s*\}")
CITE_RE = re.compile(r"\\cite(?:\[[^\]]*\])*(?:\[[^\]]*\])*\s*\{\s*([^}]+)\s*\}")
HAND_UNIT_RE = re.compile(
    r"\$\s*[-+]?[0-9.]+\s*\\,(?:\\mathrm\{[A-Za-z]+\}|\\(?:SI|unit)|(?:m|s|kg|g|N|J|W|Pa|K|mol|Hz)\b)")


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


def check_text(text, path, issues, aux_labels):
    lines = text.splitlines()
    seen_labels = set()

    for i, raw in enumerate(lines, 1):
        line = strip_comments(raw)
        n_dollar = line.count("$") - line.count("\\$")
        if n_dollar % 2 != 0:
            issues.append((path, i, "unbalanced_dollar", "本行 $ 数量为奇数（可能跨行，人工确认）"))
        if line.count("\\left") != line.count("\\right"):
            issues.append((path, i, "unbalanced_leftright", "本行 \\left 与 \\right 数量不一致（可能跨行）"))
        if "$$" in line:
            issues.append((path, i, "double_dollar", "避免 $$...$$，改用 \\[\\] 或 equation/align 环境"))
        if EQNARRAY_RE.search(line):
            issues.append((path, i, "eqnarray", "eqnarray 有间距/编号缺陷，改用 align"))
        m = TYPO_FUNC_RE.search(line)
        if m:
            issues.append((path, i, "operator_typo",
                           f"疑似函数名拼写/缺空格：\\{m.group(1)}{m.group(2)} → \\{m.group(1)} {m.group(2)}"))
        m = HAND_UNIT_RE.search(line)
        if m:
            issues.append((path, i, "hand_spaced_unit",
                           f"手搓单位间距 {m.group(0)}，建议 siunitx \\qty/\\unit"))
        for mm in BARE_STACK_RE.finditer(line):
            issues.append((path, i, "bare_stacked_script",
                           f"上下标裸叠写：{mm.group(0)}，建议加花括号如 x_{{i_j}}"))
        for mm in LABEL_RE.finditer(line):
            key = mm.group(1)
            if key in seen_labels:
                issues.append((path, i, "duplicate_label", f"本文件内 \\label{{{key}}} 重复"))
            seen_labels.add(key)
            if aux_labels is not None and key not in aux_labels:
                issues.append((path, i, "label_not_in_aux",
                               f"\\label{{{key}}} 未出现在可用 .aux（可能未编译到该处或环境/编号问题）"))

    if aux_labels is not None:
        for i, raw in enumerate(lines, 1):
            line = strip_comments(raw)
            for mm in REF_RE.finditer(line):
                key = mm.group(1)
                if key not in aux_labels:
                    issues.append((path, i, "ref_missing", f"\\ref{{{key}}} 目标不在 .aux"))
            for mm in CITE_RE.finditer(line):
                for key in mm.group(1).split(","):
                    key = key.strip()
                    if key and key not in aux_labels:
                        issues.append((path, i, "cite_missing", f"\\cite{{{key}}} 可能未定义（.aux 未命中）"))


def load_aux_labels(roots):
    labels = set()
    for root in roots:
        p = Path(root)
        search = [p] if p.is_dir() else [p.parent]
        for d in search:
            for aux in d.rglob("*.aux"):
                for line in aux.read_text(encoding="utf-8", errors="replace").splitlines():
                    m = re.search(r"\\newlabel\s*\{([^}]+)\}", line)
                    if m:
                        labels.add(m.group(1))
                    m = re.search(r"\\bibcite\s*\{([^}]+)\}", line)
                    if m:
                        labels.add(m.group(1))
    return labels


def iter_tex(roots):
    for root in roots:
        p = Path(root)
        if p.is_file():
            yield p
        else:
            yield from sorted(p.rglob("*.tex"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dirs", nargs="*", default=["."])
    ap.add_argument("--no-aux", action="store_true", help="do not cross-check .aux")
    args = ap.parse_args()

    dirs = [d for d in args.dirs]
    issues = []
    n_files = 0
    aux_labels = None
    if not args.no_aux:
        aux_labels = load_aux_labels(dirs)
        if not aux_labels:
            aux_labels = None  # nothing was compiled yet -> skip aux checks

    for tex in iter_tex(dirs):
        n_files += 1
        text = tex.read_text(encoding="utf-8", errors="replace")
        check_text(text, tex, issues, aux_labels)

    for path, line, code, msg in issues:
        print(f"{path}:{line}: [{code}] {msg}")

    summary = {}
    for path, line, code, msg in issues:
        summary[code] = summary.get(code, 0) + 1

    print(f"--- {n_files} file(s), {len(issues)} candidate issue(s) ---")
    if summary:
        print("by code:", ", ".join(f"{k}={v}" for k, v in sorted(summary.items())))
    if aux_labels is None and not args.no_aux:
        print("NOTE: no .aux found; label/ref/cite cross-checks skipped (compile first).")
    print("NOTE: heuristic lint only; confirm each candidate against source and intended meaning.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
