#!/usr/bin/env python3
"""Validate result.json against the case's output_contract.

Checks (each with severity error / warning / info):
  - result.json exists and is a valid JSON object
  - case_id present and matches the case
  - every original output_contract field is carried over
  - status is a known value (success / partial / failed)
  - artifacts list exists and each file actually exists under the output dir
  - honesty fields (sources / change_records / uncertainty / limits) present
  - compile block carries engine / exit_code / error_count where available

Usage:
  python3 validate_result.py --case /input/case.json \
      --result /app/output/result.json --output-dir /app/output [--json OUT.json]
"""

import argparse
import json
import sys
from pathlib import Path

KNOWN_STATUS = {"success", "partial", "failed"}
HONESTY_KEYS = ["sources", "change_records", "uncertainty", "limits"]


def find_contract(case):
    for key in ("output_contract", "outputs", "output_spec", "deliverables", "expected_outputs"):
        if key in case and case[key]:
            return key, case[key]
    return None, None


def check_contract_fields(case, result, findings):
    """The contract may be a dict, a list of {file/format/...}, or a list of strs."""
    key, contract = find_contract(case)
    if contract is None:
        findings.append(("warning", "output_contract", "case.json 未声明 output_contract；无法逐字段核对"))
        return
    if isinstance(contract, dict):
        # result must either carry the field at root or inside its own output_contract
        root = result
        nested = result.get(key) if isinstance(result.get(key), dict) else {}
        for field in contract:
            if field in root or field in nested:
                continue
            findings.append(("error", f"output_contract.{field}", f"result.json 缺少契约字段：{field}"))
    elif isinstance(contract, list):
        for i, item in enumerate(contract):
            if isinstance(item, str):
                if item not in result and not any(item in (a or {}) for a in result.get("artifacts", []) if isinstance(a, dict)):
                    findings.append(("warning", f"output_contract[{i}]", f"契约产物 {item!r} 未在 result.json 中显式出现"))
            elif isinstance(item, dict):
                name = item.get("file") or item.get("name") or item.get("key")
                if name and name not in result and not any(name == (a or {}).get("path") or name == (a or {}).get("file") for a in result.get("artifacts", []) if isinstance(a, dict)):
                    findings.append(("error", f"output_contract[{i}]", f"契约产物 {name!r} 未在 result.json / artifacts 中对应"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--case", required=True)
    ap.add_argument("--result", required=True)
    ap.add_argument("--output-dir", default=None)
    ap.add_argument("--json", default=None)
    args = ap.parse_args()

    findings = []

    case_path = Path(args.case)
    result_path = Path(args.result)
    if not result_path.exists():
        findings.append(("error", "result.json", f"文件不存在：{result_path}"))
        return print_summary(findings, args)

    try:
        result = json.loads(result_path.read_text(encoding="utf-8"))
    except Exception as exc:
        findings.append(("error", "result.json", f"不是合法 JSON：{exc}"))
        print_summary(findings, args)
        return 1
    if not isinstance(result, dict):
        findings.append(("error", "result.json", "根节点必须是 JSON 对象"))
        print_summary(findings, args)
        return 1

    case = {}
    if Path(case_path).exists():
        try:
            case = json.loads(case_path.read_text(encoding="utf-8"))
        except Exception as exc:
            findings.append(("warning", "case.json", f"case.json 无法解析：{exc}"))
    else:
        findings.append(("warning", "case.json", f"case.json 不存在：{case_path}（跳过 case_id 与契约核对）"))

    # case_id
    if isinstance(case, dict) and case.get("case_id"):
        if result.get("case_id") != case["case_id"]:
            findings.append(("error", "case_id", f"result.case_id={result.get('case_id')!r} 与 case={case['case_id']!r} 不一致"))
    elif not result.get("case_id"):
        findings.append(("warning", "case_id", "result.json 缺少 case_id"))

    # contract fields
    if isinstance(case, dict):
        check_contract_fields(case, result, findings)

    # status
    status = result.get("status")
    if status not in KNOWN_STATUS:
        findings.append(("error", "status", f"status={status!r}，应取 success/partial/failed 之一"))

    # artifacts
    artifacts = result.get("artifacts")
    if not isinstance(artifacts, list) or not artifacts:
        findings.append(("warning", "artifacts", "缺少非空 artifacts 列表"))
    else:
        out_dir = Path(args.output_dir) if args.output_dir else result_path.parent
        for a in artifacts:
            if not isinstance(a, dict):
                continue
            p = a.get("path")
            if not p:
                findings.append(("warning", "artifacts", "artifacts 项缺少 path"))
                continue
            if not (out_dir / p).exists():
                findings.append(("error", "artifacts", f"产物文件不存在：{p}"))

    # honesty fields
    for k in HONESTY_KEYS:
        if k not in result:
            findings.append(("warning", k, f"缺少诚实性字段 {k}（无内容也应显式写空数组/说明）"))

    # compile
    compile_ = result.get("compile")
    if compile_ is None:
        findings.append(("info", "compile", "缺少 compile 编译摘要（建议包含 engine/passes/exit_code/error_count）"))
    else:
        if compile_.get("error_count", 0):
            findings.append(("warning", "compile", f"compile.error_count={compile_.get('error_count')} > 0"))

    return print_summary(findings, args)


def print_summary(findings, args):
    errors = [f for f in findings if f[0] == "error"]
    warnings = [f for f in findings if f[0] == "warning"]
    for sev, field, msg in findings:
        print(f"[{sev.upper()}] {field}: {msg}")
    print(f"--- {len(errors)} error(s), {len(warnings)} warning(s), "
          f"{len(findings) - len(errors) - len(warnings)} info(s) ---")
    if args.json:
        Path(args.json).write_text(json.dumps(
            {"error_count": len(errors), "warning_count": len(warnings),
             "findings": [{"severity": s, "field": f, "message": m} for s, f, m in findings]},
            ensure_ascii=False, indent=2), encoding="utf-8")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())