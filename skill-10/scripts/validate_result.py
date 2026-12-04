#!/usr/bin/env python3
r"""机械校验 /app/output/result.json 的结构与锚点格式。

只做可机器判定的检查，不评判内容质量：
  - 文件存在且是合法 JSON 对象
  - 必备字段 case_id / status / result
  - status 取值合法，非 success 时有 status_reason
  - evidence 每条都有 claim 与 anchor
  - anchor 至少含页码(p\d+)、章节号(§\d+ 或数字编号)、图表(Fig/Table/式 等)之一

用法：
  python3 validate_result.py [path]
默认校验 /app/output/result.json。
"""
import json
import os
import re
import sys


def fail(msg):
    print("FAIL:", msg)
    return 1


def main(path="/app/output/result.json"):
    if not os.path.exists(path):
        return fail("missing %s" % path)
    try:
        with open(path, encoding="utf-8") as f:
            d = json.load(f)
    except Exception as e:
        return fail("not valid JSON: %s" % e)

    errs = 0
    warns = 0
    if not isinstance(d, dict):
        return fail("root must be a JSON object")

    for key in ("case_id", "status", "result"):
        if key not in d:
            print("FAIL: missing required field:", key)
            errs += 1

    status = d.get("status")
    if status not in ("success", "partial", "unable", "refused"):
        print("FAIL: bad status value:", status)
        errs += 1
    if status != "success" and not d.get("status_reason"):
        print("FAIL: non-success status needs status_reason")
        errs += 1

    evidence = d.get("evidence") or []
    if not isinstance(evidence, list):
        print("FAIL: evidence must be a list")
        errs += 1
        evidence = []

    anchor_pat = re.compile(
        r"(p\.?\s?\d+|\u00a7\s?\d+|\bFig(?:ure)?\.?\s?\d+|\bTable\s?\d+|\bEq(?:uation)?\.?\s?\d+|[\u4e00-\u9fff]?\u7ae0?\u8282?\s*\d+)",
        re.I,
    )
    for e in evidence:
        if not isinstance(e, dict):
            print("FAIL: evidence item must be object")
            errs += 1
            continue
        if not e.get("claim"):
            print("FAIL: evidence missing claim")
            errs += 1
        anchor = str(e.get("anchor", ""))
        if not anchor:
            print("FAIL: evidence missing anchor:", str(e.get("claim", ""))[:40])
            errs += 1
        elif not anchor_pat.search(anchor):
            print("WARN: anchor may be weak (no page/section/figure marker):", anchor)
            warns += 1
        if not e.get("quote"):
            print("WARN: evidence missing verbatim quote:", str(e.get("claim", ""))[:40])
            warns += 1

    print("checked: %d evidence items, %d errors, %d warnings" % (len(evidence), errs, warns))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "/app/output/result.json"))
