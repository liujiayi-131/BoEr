#!/usr/bin/env python3
"""确定性校验 result.json 与成稿的完整性/可核验性。

用法:
    python3 check_manuscript.py <result.json> [intro.md]

- result.json: /app/output/result.json（含 case_id、status、sections、contributions、
  references、sources、artifacts 等）。
- intro.md: 可选，成稿正文，用于校验四部分是否齐全。

退出码: 0 通过；1 有 ERROR；2 输入错误。
仅用 Python 标准库。校验结果写 <result.json 同目录>/verification.json。
"""
import json
import os
import re
import sys

SECTION_MARKERS = [
    ("background", re.compile(r"研究背景|背景|background|motivation|introduction", re.I)),
    ("related_work", re.compile(r"相关工作|related\s*work|prior\s*work|literature\s*review", re.I)),
    ("gap", re.compile(r"研究空白|空白|research\s*gap|gap|未解决|limitations?", re.I)),
    ("contributions", re.compile(r"贡献|contribution|本文工作|our\s*work", re.I)),
]

STATUSES = {"success", "ok", "partial", "failed"}
STRENGTHS = {"fact", "inference", "judgment"}
CSTATUS = {"verified", "pending"}


def nonempty(v):
    return isinstance(v, str) and bool(v.strip())


def normalize_text(s):
    return re.sub(r"\s+", "", s)


def check_result(data, manuscript_text, errors, warnings, checks):
    # case_id
    if not nonempty(data.get("case_id")):
        errors.append("缺少非空 case_id")
    else:
        checks["case_id"] = "pass"

    # status
    st = data.get("status")
    if st not in STATUSES:
        errors.append(f"status 必须为 {sorted(STATUSES)} 之一，当前: {st!r}")
    else:
        checks["status"] = "pass"

    # contract / result mirroring
    oc = data.get("output_contract")
    if oc is None:
        warnings.append("未提供 output_contract 字段（若 case 无契约可省略，但需在 limits 说明）")
    elif isinstance(oc, dict):
        res = data.get("result")
        if not isinstance(res, dict):
            warnings.append("output_contract 为对象时，建议在 result 子对象镜像同样字段")
        else:
            missing = [k for k in oc if k not in res]
            if missing:
                warnings.append(f"result 子对象缺少契约字段镜像: {missing}")
            else:
                checks["contract_mirror"] = "pass"

    # four sections
    sections = data.get("sections")
    if isinstance(sections, dict):
        for key, _ in SECTION_MARKERS:
            if key not in sections or not nonempty(sections[key]):
                if not (manuscript_text and SECTION_MARKERS[[k for k, _ in SECTION_MARKERS].index(key)][1].search(manuscript_text)):
                    errors.append(f"缺少四部分之一: {key}")
    elif manuscript_text:
        for key, pat in SECTION_MARKERS:
            if not pat.search(manuscript_text):
                errors.append(f"成稿中未定位到 {key} 部分")
    else:
        errors.append("缺少 sections 对象且未提供成稿，无法核对四部分")
    if not any(e.startswith("缺少四部分") or "未定位到" in e for e in errors):
        checks["four_sections"] = "pass"

    # contributions (light check; detailed check via check_contributions.py)
    contribs = data.get("contributions")
    if contribs is None:
        warnings.append("缺少 contributions（若任务不要求贡献列表可忽略）")
    elif not isinstance(contribs, list):
        errors.append("contributions 必须是数组")
    else:
        ids = set()
        ok = True
        for i, c in enumerate(contribs):
            if not isinstance(c, dict):
                errors.append(f"contribution #{i} 不是对象"); ok = False; continue
            cid = c.get("id")
            if not (isinstance(cid, str) and re.fullmatch(r"C\d+", cid)):
                errors.append(f"contribution #{i}: id 必须是 C<序号>")
            elif cid in ids:
                errors.append(f"contribution #{i}: id 重复 {cid}")
            if isinstance(cid, str):
                ids.add(cid)
            for f in ("claim", "evidence_loc", "evidence_content", "scope"):
                if not nonempty(c.get(f)):
                    errors.append(f"contribution #{i} ({cid}): 缺少非空 {f}")
                    ok = False
            if c.get("strength") not in STRENGTHS:
                errors.append(f"contribution #{i} ({cid}): strength 非法")
            if c.get("status") not in CSTATUS:
                errors.append(f"contribution #{i} ({cid}): status 非法")
            elif c.get("status") == "pending" and not nonempty(c.get("pending_reason")):
                errors.append(f"contribution #{i} ({cid}): pending 缺 pending_reason")
        checks["contributions"] = "pass" if ok and not any("contribution" in e for e in errors) else "fail"

    # references metadata
    refs = data.get("references")
    if refs is None:
        warnings.append("缺少 references（文献库为空时请显式写 [] 并在 limits 说明）")
    elif not isinstance(refs, list):
        errors.append("references 必须是数组")
    else:
        for i, r in enumerate(refs):
            if not isinstance(r, dict):
                errors.append(f"reference #{i} 不是对象"); continue
            for f in ("authors", "year", "source"):
                if not nonempty(str(r.get(f, ""))):
                    errors.append(f"reference #{i}: 缺少非空 {f}（作者/年份/来源为必要字段）")
        checks["references_metadata"] = "pass" if not any("reference" in e for e in errors) else "fail"

    # sources locator + quote
    sources = data.get("sources")
    if sources is None:
        warnings.append("缺少 sources（事实—来源映射）")
    elif not isinstance(sources, list):
        errors.append("sources 必须是数组")
    else:
        for i, s in enumerate(sources):
            if not isinstance(s, dict):
                errors.append(f"source #{i} 不是对象"); continue
            if not nonempty(s.get("claim")):
                errors.append(f"source #{i}: 缺少 claim")
            loc = s.get("locator")
            if isinstance(loc, dict):
                if not nonempty(str(loc.get("file", ""))) and not nonempty(str(loc.get("section", ""))):
                    errors.append(f"source #{i}: locator 缺少 file/section 定位")
                if not nonempty(str(loc.get("quote", ""))):
                    warnings.append(f"source #{i}: locator.quote 为空（建议逐字引用原文）")
            else:
                warnings.append(f"source #{i}: locator 应为 {file, section, quote} 对象")
        checks["sources"] = "pass" if not any("source" in e for e in errors) else "fail"

    # artifacts existence
    artifacts = data.get("artifacts")
    if isinstance(artifacts, list):
        base = os.path.dirname(os.path.abspath(data.get("__path__", ""))) or "."
        for i, a in enumerate(artifacts):
            if isinstance(a, dict) and nonempty(a.get("path")):
                full = os.path.join(base, a["path"])
                exists = os.path.exists(full)
                checks["artifacts"] = "pass" if exists else "fail"
                if not exists:
                    errors.append(f"artifact #{i} 文件不存在: {a['path']}")
            else:
                warnings.append(f"artifact #{i} 缺少 path")

    return checks


def main(argv):
    if len(argv) < 2:
        print(__doc__, file=sys.stderr)
        return 2
    try:
        with open(argv[1], encoding="utf-8") as f:
            data = json.load(f)
    except FileNotFoundError:
        print(f"ERROR: 文件不存在: {argv[1]}", file=sys.stderr)
        return 2
    except json.JSONDecodeError as e:
        print(f"ERROR: JSON 非法: {e}", file=sys.stderr)
        return 2
    if not isinstance(data, dict):
        print("ERROR: result.json 顶层需为对象", file=sys.stderr)
        return 2
    data["__path__"] = argv[1]

    manuscript_text = None
    if len(argv) >= 3:
        try:
            with open(argv[2], encoding="utf-8") as f:
                manuscript_text = f.read()
        except FileNotFoundError:
            print(f"ERROR: 成稿不存在: {argv[2]}", file=sys.stderr)
            return 2

    errors, warnings, checks = [], [], {}
    check_result(data, manuscript_text, errors, warnings, checks)

    print(f"检查项: {len(checks)}")
    print(f"ERROR: {len(errors)}")
    for e in errors:
        print(f"  [ERROR] {e}")
    print(f"WARNING: {len(warnings)}")
    for w in warnings:
        print(f"  [WARN] {w}")

    report = {"schema_version": "verification/v1", "checks": checks,
              "errors": errors, "warnings": warnings,
              "result": "PASS" if not errors else "FAIL"}
    out = os.path.join(os.path.dirname(os.path.abspath(argv[1])), "verification.json")
    try:
        with open(out, "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        print(f"已写 {out}")
    except OSError as e:
        print(f"[WARN] 无法写 verification.json: {e}", file=sys.stderr)

    print("RESULT:", report["result"])
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))