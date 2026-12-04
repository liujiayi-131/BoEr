#!/usr/bin/env python3
"""Compile a LaTeX project and produce a machine-readable diagnosis.

Usage:
  python3 compile_latex.py --dir DIR [--main main.tex] [--engine ENGINE]
                           [--max-passes N] [--bib] [--json OUT.json] [--strict]

The script:
  1. locates the main file (argument, magic comment, or *.tex heuristic),
  2. chooses an engine (pdflatex/xelatex/lualatex),
  3. runs latexmk when available (multi-pass + bibtex/biber + rerun detection),
     otherwise falls back to a manual latex loop,
  4. parses the .log into errors and warnings with file:line where possible,
  5. classifies errors and prints a short, greppable diagnosis.

Exit code is 0 when the PDF was produced with no error-level log entries,
non-zero otherwise. Warnings do not fail the run unless --strict is set.
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# Log parsing
# ---------------------------------------------------------------------------

ERROR_LINE_RE = re.compile(r"^(?P<file>[^\s:()]+?):(?P<line>\d+):\s*(?P<msg>.*)$")
BANG_LINE_RE = re.compile(r"^!\s*(?P<msg>.*)$")
CONTEXT_LINE_RE = re.compile(r"^l\.(?P<line>\d+)\s+(?P<text>.*)$")
WARN_RE = re.compile(
    r"^(?P<kind>LaTeX Warning|Package \S+ Warning|Class \S+ Warning|.*? Warning):\s*(?P<msg>.*)$"
)
BADBOX_RE = re.compile(r"^(Overfull|Underfull)\s+(?P<what>\\hbox|\\vbox)\s*\((?P<amt>[^)]+)\).*")
RERUN_RE = re.compile(
    r"(Rerun to get cross-references right|Label\(s\) may have changed|Please rerun|There were undefined references|Citation\(s?\) [^.]*undefined)",
    re.IGNORECASE,
)

# classification: regex on the message -> (category, hint)
CLASSIFIERS = [
    (re.compile(r"Unicode character .* U\+[0-9A-F]+", re.I),
     ("unicode_character", "源码含引擎不能直接处理的 Unicode 字符。改用 xelatex/lualatex 或加载对应编码/字体宏包。")),
    (re.compile(r"Fatal error occurred|Emergency stop|no output PDF file produced", re.I),
     ("fatal", "致命错误，编译中断。取上文第一条真实报错为根因，修复后重编译。")),
    (re.compile(r"Undefined control sequence", re.I),
     ("undefined_control_sequence", "拼写错误、宏包未加载或自定义命令在使用前未定义。核对命令名，确认宏包已在导言区加载。")),
    (re.compile(r"Environment .* undefined", re.I),
     ("environment_undefined", "环境未定义：定理/证明类环境需 amsthm + \\newtheorem；其他环境需对应宏包。")),
    (re.compile(r"Missing \$ inserted|Display math should end with|Extra \}, or forgotten \$|Missing \\right|Extra \\right", re.I),
     ("missing_math_delimiter", "数学模式定界符未成对或位置错。用 check_math.py 定位未配对 $ / \\left\\right。")),
    (re.compile(r"File ['\"]?([^'\"]+\.(?:sty|cls|def|cfg|tex|bib|bst))['\"]? not found", re.I),
     ("file_not_found", "缺宏包/模板/输入文件。kpsewhich 确认，或把模板文件放到工程根目录。")),
    (re.compile(r"Font .* cannot be found|Font .* not found|The font .* cannot be found", re.I),
     ("font_not_found", "缺字体。fc-list 确认，换可用字体或回退 pdflatex。")),
    (re.compile(r"Package .* (Error|not found)|! LaTeX Error", re.I),
     ("package_error", "宏包加载/使用错误。检查宏包顺序与选项冲突。")),
    (re.compile(r"Undefined (reference|citation)|Citation .* undefined|Reference .* undefined", re.I),
     ("undefined_reference", "\\label/\\cite 键缺失或拼写不一致，或多遍编译未收敛。")),
    (re.compile(r"Too many \}|Extra \}|Missing \}|Too many \]|Extra \]|Missing \]", re.I),
     ("bracket_mismatch", "花括号/方括号不配对，多为环境或命令参数错乱。")),
    (re.compile(r"Runaway argument|Paragraph ended before|Missing \\endcsname", re.I),
     ("argument_error", "命令/环境参数未闭合或分段错误。检查 \\begin/\\end 与花括号。")),
]


def classify(msg):
    for rx, (cat, hint) in CLASSIFIERS:
        if rx.search(msg):
            return cat, hint
    return "unclassified", "读取报错上下文（l.行号 前后几行）定位根因。"


def parse_log(log_text, main_name):
    errors = []
    warnings = []
    badboxes = []
    rerun = []
    # track the file currently in play for "l.N" context lines
    current_file = main_name
    pending_error = None  # a BANG line awaiting its context line

    for raw in log_text.splitlines():
        line = raw.rstrip()
        m = ERROR_LINE_RE.match(line)
        if m:
            # file-line-error style: ./main.tex:12: message
            f = m.group("file").lstrip("./")
            if not f:
                f = current_file
            errors.append({"file": f, "line": int(m.group("line")), "message": m.group("msg").strip()})
            pending_error = None
            continue
        b = BANG_LINE_RE.match(line)
        if b:
            pending_error = {"file": current_file, "line": None, "message": b.group("msg").strip()}
            continue
        c = CONTEXT_LINE_RE.match(line)
        if c and pending_error:
            pending_error["line"] = int(c.group("line"))
            errors.append(pending_error)
            pending_error = None
            continue
        w = WARN_RE.match(line)
        if w:
            warnings.append({"message": f"{w.group('kind')}: {w.group('msg').strip()}"})
            if re.search(r"undefined", w.group("msg"), re.I):
                rerun.append(w.group("msg").strip())
            continue
        bb = BADBOX_RE.match(line)
        if bb:
            badboxes.append(line)
            continue
        if RERUN_RE.search(line):
            rerun.append(line)

    # classify
    for e in errors:
        cat, hint = classify(e["message"])
        e["category"] = cat
        e["hint"] = hint

    # dedupe (LaTeX repeats some errors)
    seen = set()
    deduped = []
    for e in errors:
        key = (e.get("file"), e.get("line"), e["message"][:80])
        if key not in seen:
            seen.add(key)
            deduped.append(e)
    return deduped, warnings, badboxes, rerun


# ---------------------------------------------------------------------------
# Engine / main-file detection
# ---------------------------------------------------------------------------

MAGIC_RE = re.compile(r"%\s*!T[eE]?X\s+program\s*=\s*([A-Za-z0-9]+)")


def detect_engine(main_text, requested):
    if requested:
        return requested
    m = MAGIC_RE.search(main_text)
    if m:
        name = m.group(1).lower()
        if name in ("xelatex", "lualatex", "pdflatex"):
            return name
    # documentclass option heuristics
    if re.search(r"\\usepackage\s*\{[^}]*fontspec", main_text) or re.search(r"\\usepackage\s*\{[^}]*xeCJK", main_text):
        return "xelatex"
    if re.search(r"\\usepackage\s*\{[^}]*fontspec", main_text):
        return "xelatex"
    return "pdflatex"


def find_main_file(project_dir, main_arg):
    if main_arg:
        p = project_dir / main_arg
        if p.exists():
            return p
        p = Path(main_arg)
        if p.exists():
            return p
        raise SystemExit(f"main file not found: {main_arg}")
    texs = sorted(project_dir.glob("*.tex"))
    if len(texs) == 1:
        return texs[0]
    for t in texs:
        if re.search(r"\\documentclass", t.read_text(encoding="utf-8", errors="replace")):
            return t
    if texs:
        return texs[0]
    raise SystemExit("no .tex file found; pass --main")


# ---------------------------------------------------------------------------
# Compile loops
# ---------------------------------------------------------------------------

def run(cmd, cwd, env):
    return subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True)


def engine_version(engine):
    """Return (version_line, full) for the TeX engine, for reproducibility records."""
    exe = shutil.which(engine)
    if not exe:
        return None, ""
    try:
        r = subprocess.run([exe, "--version"], capture_output=True, text=True, timeout=20)
        txt = (r.stdout or r.stderr or "").strip()
        first = txt.splitlines()[0] if txt else "(no version output)"
        return first, txt
    except Exception:
        return None, ""


def collect_env(log_text):
    """Extract document class + package list from the .log for build reproducibility."""
    dcls = re.findall(r"^Document Class:\s*(.+)$", log_text, flags=re.M)
    pkgs = re.findall(r"^Package:\s*([^\s]+)\s*(\S*)", log_text, flags=re.M)
    files = re.findall(r"^File:\s*([^\s]+)", log_text, flags=re.M)
    packages = sorted({f"{p}" for p, _ in pkgs})
    return {
        "document_class": dcls[0].strip() if dcls else None,
        "packages": packages,
        "file_count": len(files),
    }


def latexmk_compile(engine, main_name, project_dir, max_passes, use_bib):
    latexmk = shutil.which("latexmk")
    if not latexmk:
        return None
    cmd = [latexmk, "-interaction=nonstopmode", "-file-line-error", "-halt-on-error",
           "-synctex=1", "-pdf"]
    if engine == "xelatex":
        cmd += ["-xelatex"]
    elif engine == "lualatex":
        cmd += ["-lualatex"]
    else:
        cmd += ["-pdflatex=pdflatex"]
    cmd += [f"-e", "$max_repeat=%d" % max(3, max_passes)]
    if use_bib:
        # latexmk auto-detects bibtex vs biber via .bib/.bcf
        cmd += ["-bibtex"]
    cmd += [main_name]
    env = dict(os.environ)
    env["LC_ALL"] = "C"
    r = run(cmd, str(project_dir), env)
    log_path = project_dir / (Path(main_name).stem + ".log")
    log_text = log_path.read_text(encoding="utf-8", errors="replace") if log_path.exists() else ""
    pdf_path = project_dir / (Path(main_name).stem + ".pdf")
    return {
        "tool": "latexmk",
        "returncode": r.returncode,
        "stdout": r.stdout,
        "stderr": r.stderr,
        "log": log_text,
        "pdf": pdf_path.exists(),
    }


def manual_compile(engine, main_name, project_dir, max_passes, use_bib):
    stem = Path(main_name).stem
    env = dict(os.environ)
    env["LC_ALL"] = "C"
    aux = project_dir / (stem + ".aux")
    had_bib = False
    last = None
    for i in range(max(3, max_passes)):
        last = run([engine, "-interaction=nonstopmode", "-file-line-error",
                    "-halt-on-error", "-synctex=1", main_name],
                   str(project_dir), env)
        log_path = project_dir / (stem + ".log")
        log_text = log_path.read_text(encoding="utf-8", errors="replace") if log_path.exists() else ""
        if use_bib and not had_bib and aux.exists():
            aux_text = aux.read_text(encoding="utf-8", errors="replace")
            bcf = project_dir / (stem + ".bcf")
            bbl = project_dir / (stem + ".bbl")
            needs_bib = re.search(r"\\citation\{", aux_text) or re.search(r"\\abx@aux@cite", aux_text)
            if needs_bib and not bbl.exists():
                bib_candidates = sorted(project_dir.glob("*.bib"))
                if bib_candidates:
                    if bcf.exists():
                        # biblatex + biber（.bcf 存在时优先 biber）
                        r_bib = subprocess.run(["biber", stem], cwd=str(project_dir),
                                               env=env, capture_output=True, text=True)
                        if r_bib.returncode != 0:
                            subprocess.run(["bibtex", stem], cwd=str(project_dir),
                                           env=env, capture_output=True, text=True)
                    else:
                        subprocess.run(["bibtex", stem], cwd=str(project_dir),
                                       env=env, capture_output=True, text=True)
                    had_bib = True
        if not RERUN_RE.search(log_text) and last.returncode == 0:
            break
    log_path = project_dir / (stem + ".log")
    log_text = log_path.read_text(encoding="utf-8", errors="replace") if log_path.exists() else ""
    pdf_path = project_dir / (stem + ".pdf")
    return {
        "tool": "manual",
        "returncode": last.returncode if last else 1,
        "stdout": last.stdout if last else "",
        "stderr": last.stderr if last else "",
        "log": log_text,
        "pdf": pdf_path.exists(),
    }


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default=".")
    ap.add_argument("--main", default=None)
    ap.add_argument("--engine", default=None, choices=["pdflatex", "xelatex", "lualatex"])
    ap.add_argument("--max-passes", type=int, default=5)
    ap.add_argument("--bib", action="store_true", help="force bibtex/biber processing")
    ap.add_argument("--json", default=None)
    ap.add_argument("--strict", action="store_true", help="treat warnings as failure")
    args = ap.parse_args()

    project_dir = Path(args.dir).resolve()
    main_file = find_main_file(project_dir, args.main)
    main_text = main_file.read_text(encoding="utf-8", errors="replace")
    engine = detect_engine(main_text, args.engine)
    main_name = main_file.name

    result = latexmk_compile(engine, main_name, project_dir, args.max_passes, args.bib)
    if result is None:
        result = manual_compile(engine, main_name, project_dir, args.max_passes, args.bib)

    errors, warnings, badboxes, rerun = parse_log(result["log"], main_name)
    ver_line, ver_full = engine_version(engine)
    env_info = collect_env(result["log"])

    report = {
        "dir": str(project_dir),
        "main": main_name,
        "engine": engine,
        "engine_version": ver_line,
        "tool": result["tool"],
        "document_class": env_info["document_class"],
        "packages": env_info["packages"],
        "returncode": result["returncode"],
        "pdf_produced": result["pdf"],
        "error_count": len(errors),
        "warning_count": len(warnings),
        "errors": errors,
        "warnings": warnings[:200],
        "badboxes": badboxes[:200],
        "rerun_hints": list(dict.fromkeys(rerun)),
    }

    ok = result["pdf"] and not errors
    if args.strict and warnings:
        ok = False
    report["ok"] = ok

    # Human summary
    print(f"main={main_name} engine={engine} tool={result['tool']} rc={result['returncode']}")
    print(f"pdf={result['pdf']} errors={len(errors)} warnings={len(warnings)} badboxes={len(badboxes)}")
    for e in errors:
        loc = f"{e.get('file')}:{e.get('line')}" if e.get("line") is not None else e.get("file")
        print(f"[ERR] {loc}: {e['message'][:120]}")
        print(f"      -> {e['category']}: {e['hint']}")
    for w in warnings[:20]:
        print(f"[WARN] {w['message'][:140]}")
    for b in badboxes[:20]:
        print(f"[BOX] {b[:120]}")
    if rerun:
        print("[RERUN] " + " | ".join(rerun[:5]))

    if args.json:
        Path(args.json).write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
