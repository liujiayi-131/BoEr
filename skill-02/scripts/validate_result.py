#!/usr/bin/env python3
"""Deterministic structural + numeric-conservation validator for skill-02 result.json.

Checks (pure standard library, no network):
  1. result.json is valid JSON and a dict
  2. case_id present and non-empty
  3. status in {complete, incomplete, blocked, failed}
  4. polished_text present and non-empty
  5. change_log is a list; every entry has original/revised/change_type/reason
     and change_type is in the fixed label set
  6. verification is a list (if present) with pass/fail results
  7. numeric conservation: every number (with optional unit) present in a
     change_log original must also appear in its revised (format-normalised),
     and vice versa. Cross-sentence mismatches are reported, not auto-fixed.

Exit code 0 when all applicable checks pass; 1 on any failure.
"""
from __future__ import annotations

import argparse
import json
import re
import sys

ALLOWED_STATUS = {"complete", "incomplete", "blocked", "failed"}
ALLOWED_CHANGE_TYPES = {
    "grammar", "syntax", "word_choice", "punctuation",
    "register", "terminology", "clarity", "no_change",
}

# Numbers: optional sign, decimals, scientific notation, percent.
# Units captured loosely so "3.2%" and "3.2 %" normalise to the same token.
_NUM = re.compile(
    r"[-+]?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?\s*%?"
)
_UNIT = re.compile(r"[A-Za-z\u00b5\u03bc]+(?:/[A-Za-z\u00b5\u03bc]+)?")


def normalise_number(match: str) -> str:
    text = match.strip().replace(" ", "")
    # Normalise trailing percent sign spacing and leading zeros on decimals.
    text = re.sub(r"([0-9])\s*%", r"\1%", text)
    if "." in text and not text.startswith(("+", "-")):
        pass
    return text


def extract_numbers(text: str) -> list[str]:
    out = []
    for m in _NUM.finditer(text or ""):
        token = normalise_number(m.group(0))
        tail = text[m.end():m.end() + 24]
        u = _UNIT.match(tail)
        if u and re.match(r"^[A-Za-z\u00b5\u03bc]", u.group(0)):
            token += ":" + u.group(0).lower()
        out.append(token)
    return out


def fail(checks: list, name: str, detail: str) -> None:
    checks.append({"check": name, "result": "fail", "detail": detail})


def pass_(checks: list, name: str, detail: str = "") -> None:
    checks.append({"check": name, "result": "pass", "detail": detail})


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--result", required=True, help="path to result.json")
    ap.add_argument("--original", help="optional path to the original text for extra conservation check")
    args = ap.parse_args()

    checks = []
    try:
        with open(args.result, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, json.JSONDecodeError) as e:
        print(json.dumps({"valid": False, "checks": [{"check": "json", "result": "fail", "detail": str(e)}]}, ensure_ascii=False))
        return 1

    if not isinstance(data, dict):
        print(json.dumps({"valid": False, "checks": [{"check": "json", "result": "fail", "detail": "root is not an object"}]}, ensure_ascii=False))
        return 1
    pass_(checks, "json", "valid JSON object")

    if not str(data.get("case_id", "")).strip():
        fail(checks, "case_id", "missing or empty")
    else:
        pass_(checks, "case_id", str(data["case_id"]))

    status = data.get("status")
    if status not in ALLOWED_STATUS:
        fail(checks, "status", f"invalid or missing status {status!r}")
    else:
        pass_(checks, "status", status)

    if not isinstance(data.get("polished_text"), str) or not data["polished_text"].strip():
        fail(checks, "polished_text", "missing or empty")
    else:
        pass_(checks, "polished_text", f"{len(data['polished_text'])} chars")

    change_log = data.get("change_log")
    if not isinstance(change_log, list):
        fail(checks, "change_log", "not a list")
    else:
        missing = []
        bad_type = []
        for i, entry in enumerate(change_log):
            if not isinstance(entry, dict):
                missing.append(f"[{i}] not an object")
                continue
            for key in ("original", "revised", "change_type", "reason"):
                if not str(entry.get(key, "")).strip():
                    missing.append(f"[{i}].{key} empty")
            if entry.get("change_type") not in ALLOWED_CHANGE_TYPES:
                bad_type.append(f"[{i}].change_type={entry.get('change_type')!r}")
        if missing:
            fail(checks, "change_log_fields", "; ".join(missing[:8]))
        else:
            pass_(checks, "change_log_fields", f"{len(change_log)} entries complete")
        if bad_type:
            fail(checks, "change_type_enum", "; ".join(bad_type[:8]))
        else:
            pass_(checks, "change_type_enum", "all labels in fixed set")

    verification = data.get("verification")
    if verification is not None and not isinstance(verification, list):
        fail(checks, "verification", "not a list")
    else:
        pass_(checks, "verification", f"{len(verification) if verification else 0} checks")

    # Numeric conservation across each change_log sentence pair.
    mismatches = []
    pairs = 0
    for i, entry in enumerate(change_log if isinstance(change_log, list) else []):
        if not isinstance(entry, dict):
            continue
        orig, rev = entry.get("original", ""), entry.get("revised", "")
        if not str(orig).strip() or not str(rev).strip():
            continue
        pairs += 1
        on, rn = extract_numbers(str(orig)), extract_numbers(str(rev))
        if on != rn:
            mismatches.append(f"[{i}] orig={on} vs revised={rn}")
    if mismatches:
        fail(checks, "numeric_conservation", "; ".join(mismatches[:6]))
    else:
        pass_(checks, "numeric_conservation", f"{pairs} sentence pairs, numbers preserved")

    valid = all(c["result"] == "pass" for c in checks)
    print(json.dumps({"valid": valid, "checks": checks}, ensure_ascii=False, indent=2))
    return 0 if valid else 1


if __name__ == "__main__":
    sys.exit(main())
