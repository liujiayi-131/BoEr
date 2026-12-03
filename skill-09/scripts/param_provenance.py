#!/usr/bin/env python3
"""Parameter provenance helper for the writing09 (方法与实验章节写作) Skill.

Deterministic, stdlib-only, no network. It does the parts a model should not be
trusted to do by hand: material inventory with SHA-256, config/code/log parameter
candidate extraction, prose-vs-table number alignment, and result.json validation.

Subcommands:
  ingest    --input /input --output /app/output --workdir /app/work
  align     --manuscript methods_section.md --workdir /app/work [--result result.json]
  validate  --input /input --output /app/output --workdir /app/work

Exit codes: 0 = ok; 2 = usage/IO error; 3 = validation failed (validate only).
"""
from __future__ import annotations

import argparse
import configparser
import datetime as _dt
import hashlib
import json
import re
import sys
from pathlib import Path

# ---------------------------------------------------------------- utilities

CONFIG_EXTS = {".yaml", ".yml", ".json", ".toml", ".ini", ".cfg", ".conf", ".env", ".args", ".config"}
LOG_EXTS = {".log", ".out", ".err"}
CODE_EXTS = {".py", ".sh", ".ipynb"}
DATA_EXTS = {".csv", ".tsv", ".jsonl", ".npy", ".npz", ".h5", ".parquet"}
TEXT_EXTS = {".md", ".txt", ".tex", ".rst"}
PDF_EXTS = {".pdf"}

NUMBER_RE = re.compile(
    r"(?<![\w.])(?:\d+(?:\.\d+)?(?:[eE][+-]?\d+)?)(?![\w.])"
)
KV_RE = re.compile(
    r"^\s*([A-Za-z_][\w.\-]*)\s*(?:=|:)\s*(\S.*?)\s*(?:#.*)?$"
)


def utcnow() -> str:
    return _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="seconds")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def classify(path: Path) -> str:
    n = path.name.lower()
    if n in {"case.json", "task.md", "resources.yaml", "instruction.md"}:
        return "task"
    ext = path.suffix.lower()
    if ext in CONFIG_EXTS:
        return "config"
    if ext in LOG_EXTS:
        return "log"
    if ext in CODE_EXTS:
        return "code"
    if ext in DATA_EXTS:
        return "data"
    if ext in PDF_EXTS:
        return "paper"
    if ext in TEXT_EXTS:
        return "text"
    return "other"


def iter_text_lines(path: Path):
    # Read as UTF-8 text; fall back to latin-1 so we still get line anchors for
    # files with odd bytes. PDFs are skipped (they need a parser/OCR tool).
    if path.suffix.lower() in PDF_EXTS:
        return
    for enc in ("utf-8", "latin-1"):
        try:
            with open(path, "r", encoding=enc, errors="strict") as f:
                for i, line in enumerate(f, 1):
                    yield i, line.rstrip("\n")
            return
        except (UnicodeDecodeError, OSError):
            continue


def norm_number(s: str) -> str:
    """Normalize a numeric token so `1e-4` and `0.0001` compare equal."""
    try:
        return format(float(s), ".6g")
    except ValueError:
        return s


# ---------------------------------------------------------------- ingest

def extract_candidates(path: Path, label: str) -> list[dict]:
    role = classify(path)
    out = []
    if role in ("task", "data", "paper"):
        return out
    for lineno, line in iter_text_lines(path):
        if role == "config":
            m = KV_RE.match(line)
            if m:
                key, val = m.group(1), m.group(2).strip()
                out.append({"key": key, "value": val, "file": label, "line": lineno, "raw": line.strip(), "kind": "kv"})
        elif role in ("log", "code"):
            for num in NUMBER_RE.findall(line):
                out.append({"key": None, "value": num, "file": label, "line": lineno, "raw": line.strip(), "kind": "numeric"})
    return out


def cmd_ingest(args) -> int:
    inp = Path(args.input)
    out = Path(args.output)
    work = Path(args.workdir)
    work.mkdir(parents=True, exist_ok=True)

    case_path = inp / "case.json"
    if not case_path.exists():
        print(f"error: {case_path} not found", file=sys.stderr)
        return 2
    case = json.loads(case_path.read_text(encoding="utf-8"))
    case_id = case.get("case_id")
    contract = case.get("output_contract") or {}

    inventory = []
    candidates = []
    for p in sorted(inp.rglob("*")):
        if not p.is_file() or p.name.startswith("."):
            continue
        if ".git" in p.parts or "__pycache__" in p.parts:
            continue
        rel = str(p.relative_to(inp))
        role = classify(p)
        try:
            digest = sha256_file(p)
        except OSError as e:
            digest = ""
            print(f"warn: cannot hash {rel}: {e}", file=sys.stderr)
        inventory.append({"path": rel, "sha256": digest, "role": role, "bytes": p.stat().st_size})
        candidates.extend(extract_candidates(p, rel))

    (work / "inventory.json").write_text(
        json.dumps({"case_id": case_id, "generated_at": utcnow(), "files": inventory}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    (work / "ledger_skeleton.json").write_text(
        json.dumps({"case_id": case_id, "output_contract": contract, "candidates": candidates}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    (work / "case.json").write_text(json.dumps(case, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"status": "ok", "files": len(inventory), "candidates": len(candidates), "case_id": case_id}, ensure_ascii=False))
    return 0


# ---------------------------------------------------------------- align

def load_parameter_values(result_path: Path) -> tuple[set, list]:
    """Return (normalized value set, raw string set) from result.json parameters."""
    norm, raw = set(), set()
    if not result_path.exists():
        return norm, raw
    try:
        data = json.loads(result_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return norm, raw
    params = data.get("parameters") or data.get("result", {}).get("parameters") or []
    for p in params:
        v = p.get("value")
        if isinstance(v, (int, float)):
            s = str(v)
            norm.add(norm_number(s)); raw.add(s)
        elif isinstance(v, str):
            norm.add(norm_number(v)); raw.add(v)
        elif isinstance(v, list):
            for x in v:
                s = str(x); norm.add(norm_number(s)); raw.add(s)
    return norm, raw


def cmd_align(args) -> int:
    manuscript = Path(args.manuscript)
    work = Path(args.workdir)
    result_path = Path(args.result) if args.result else work.parent / "output" / "result.json"
    if not manuscript.exists():
        print(f"error: {manuscript} not found", file=sys.stderr)
        return 2
    norm, raw = load_parameter_values(result_path)
    text = manuscript.read_text(encoding="utf-8", errors="replace")
    found = []
    for m in NUMBER_RE.finditer(text):
        tok = m.group(0)
        found.append({"number": tok, "aligned": (norm_number(tok) in norm) or (tok in raw)})
    unaligned = [f for f in found if not f["aligned"]]
    report = {
        "manuscript": str(manuscript),
        "numbers_total": len(found),
        "numbers_unaligned": len(unaligned),
        "unaligned": unaligned,
    }
    (work / "prose_numbers.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False))
    return 0


# ---------------------------------------------------------------- validate

def find_quote(texts: dict[str, str], quote: str) -> bool:
    q = quote.strip()
    if not q:
        return False
    return any(q in t for t in texts.values())


def cmd_validate(args) -> int:
    inp = Path(args.input)
    out = Path(args.output)
    work = Path(args.workdir)
    case = json.loads((inp / "case.json").read_text(encoding="utf-8"))
    contract = case.get("output_contract") or {}
    case_id = case.get("case_id")

    result_path = out / "result.json"
    checks = []
    failed = False

    if not result_path.exists():
        print(f"error: {result_path} not found", file=sys.stderr)
        return 3

    try:
        data = json.loads(result_path.read_text(encoding="utf-8"))
        checks.append({"check": "result.json_valid_json", "pass": True, "detail": ""})
    except (OSError, json.JSONDecodeError) as e:
        (work / "verification.json").write_text(json.dumps([{"check": "result.json_valid_json", "pass": False, "detail": str(e)}], ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps({"passed": False, "checks": [{"check": "result.json_valid_json", "pass": False}]}, ensure_ascii=False))
        return 3

    def add(name, ok, detail=""):
        checks.append({"check": name, "pass": bool(ok), "detail": detail})

    add("case_id_matches", data.get("case_id") == case_id, f"got {data.get('case_id')!r} want {case_id!r}")

    result_obj = data.get("result") or {}
    for field in contract:
        ok = (field in data) and (field in result_obj)
        add(f"contract_field_{field}", ok, "missing" if not ok else "ok")

    # material texts for quote verification
    texts = {}
    for p in inp.rglob("*"):
        if p.is_file() and classify(p) not in ("task", "data"):
            rel = str(p.relative_to(inp))
            texts[rel] = "".join(line + "\n" for _i, line in iter_text_lines(p))

    evidence = data.get("evidence") or []
    ok_ev = True
    for i, ev in enumerate(evidence):
        loc = ev.get("locator") or {}
        quote = ev.get("quote") or ""
        found = find_quote(texts, quote)
        if not found:
            ok_ev = False
            add(f"evidence_{i}_quote_found", False, f"quote not found: {quote[:60]!r}")
    add("evidence_quotes_verifiable", ok_ev, f"{len(evidence)} evidence items")

    params = data.get("parameters") or result_obj.get("parameters") or []
    missing_fields = 0
    for p in params:
        for f in ("name", "value", "target", "source", "locator"):
            if f not in p or p[f] in (None, ""):
                missing_fields += 1
    add("parameters_five_tuple_complete", missing_fields == 0, f"{missing_fields} missing fields across {len(params)} params")

    unsourced = [p.get("name") for p in params if not p.get("source")]
    add("parameters_all_sourced", len(unsourced) == 0, f"unsourced: {unsourced}")

    passed = all(c["pass"] for c in checks)
    report = {"passed": passed, "generated_at": utcnow(), "checks": checks}
    (work / "verification.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    (out / "verification.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False))
    return 0 if passed else 3


# ---------------------------------------------------------------- main

def main() -> int:
    ap = argparse.ArgumentParser(prog="param_provenance", description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("ingest", help="inventory materials and extract parameter candidates")
    p.add_argument("--input", default="/input")
    p.add_argument("--output", default="/app/output")
    p.add_argument("--workdir", default="/app/work")
    p.set_defaults(func=cmd_ingest)

    p = sub.add_parser("align", help="cross-check manuscript numbers against parameter table")
    p.add_argument("--manuscript", required=True)
    p.add_argument("--workdir", default="/app/work")
    p.add_argument("--result", default=None)
    p.set_defaults(func=cmd_align)

    p = sub.add_parser("validate", help="validate result.json against contract and evidence")
    p.add_argument("--input", default="/input")
    p.add_argument("--output", default="/app/output")
    p.add_argument("--workdir", default="/app/work")
    p.set_defaults(func=cmd_validate)

    args = ap.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
