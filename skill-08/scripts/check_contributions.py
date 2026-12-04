#!/usr/bin/env python3
"""确定性校验贡献—证据对照表。

用法:
    python3 check_contributions.py <contributions.json> [body.txt]

- contributions.json: {"contributions": [ {...}, ... ]}
- body.txt: 可选，成稿正文（用于"条目是否在正文出现"的启发式核对，缺失仅告警）。

退出码: 0 通过；1 有 ERROR；2 输入错误（文件缺失/JSON 非法/结构非法）。
仅用 Python 标准库。
"""
import json
import re
import sys
import unicodedata

SUPERLATIVE_PAT = re.compile(
    r"首次|首创|唯一|最优|最好|最佳|全面|领先|突破|state[- ]of[- ]the[- ]art|"
    r"first|best|only|superior|novel|unprecedented|sota",
    re.IGNORECASE,
)
ANCHOR_PAT = re.compile(
    r"(§|fig\.?|figure|table|tab\.?|eq\.?|equation|图|表|式|节|页|page|appendix|附录|"
    r"algorithm|算法|\bp\.?\d)",
    re.IGNORECASE,
)

STRENGTHS = {"fact", "inference", "judgment"}
STATUSES = {"verified", "pending"}


def _norm(s):
    s = unicodedata.normalize("NFKC", str(s))
    return re.sub(r"[\s\W_]+", "", s).lower()


def _check_item(item, index, body_text, errors, warnings):
    label = item.get("id") or f"#第{index + 1}条"

    # id
    if not isinstance(item.get("id"), str) or not re.fullmatch(r"C\d+", item["id"]):
        errors.append(f"{label}: id 必须为 C<序号>（如 C1）")
    else:
        label = item["id"]

    # required non-empty strings
    for field in ("claim", "evidence_loc", "evidence_content", "scope"):
        v = item.get(field)
        if not isinstance(v, str) or not v.strip():
            errors.append(f"{label}: 缺少非空字段 {field}")

    # strength / status enums
    if item.get("strength") not in STRENGTHS:
        errors.append(f"{label}: strength 必须是 {sorted(STRENGTHS)} 之一")
    if item.get("status") not in STATUSES:
        errors.append(f"{label}: status 必须是 {sorted(STATUSES)} 之一")
    if item.get("status") == "pending" and not str(item.get("pending_reason", "")).strip():
        errors.append(f"{label}: status=pending 时必须给非空 pending_reason")

    # evidence anchor
    ev = item.get("evidence_loc") or ""
    if ev.strip() and not ANCHOR_PAT.search(ev):
        warnings.append(f"{label}: evidence_loc 缺少可定位锚点（§/Fig/Table/Eq/图/表/式/页等）")

    # superlative must carry a comparison basis
    claim = item.get("claim") or ""
    if claim.strip() and SUPERLATIVE_PAT.search(claim):
        basis = item.get("basis")
        if not (isinstance(basis, str) and basis.strip()):
            errors.append(
                f"{label}: 使用了最高级/绝对化词，必须给非空 basis（对比基线）或降级措辞"
            )

    # cross-check against body text (heuristic)
    if body_text is not None and claim.strip():
        head = _norm(claim)[:24]
        if head and head not in _norm(body_text):
            warnings.append(f"{label}: 正文中未定位到该贡献条目（请确认已回写正文或措辞差异）")


def main(argv):
    if len(argv) < 2:
        print(__doc__, file=sys.stderr)
        return 2
    path = argv[1]
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except FileNotFoundError:
        print(f"ERROR: 文件不存在: {path}", file=sys.stderr)
        return 2
    except json.JSONDecodeError as e:
        print(f"ERROR: JSON 非法: {e}", file=sys.stderr)
        return 2

    if not isinstance(data, dict) or not isinstance(data.get("contributions"), list):
        print('ERROR: 顶层需为 {"contributions": [...]}', file=sys.stderr)
        return 2

    body_text = None
    if len(argv) >= 3:
        try:
            with open(argv[2], "r", encoding="utf-8") as f:
                body_text = f.read()
        except FileNotFoundError:
            print(f"ERROR: 正文文件不存在: {argv[2]}", file=sys.stderr)
            return 2

    errors, warnings = [], []
    seen_ids, seen_claims = set(), {}

    for i, item in enumerate(data["contributions"]):
        if not isinstance(item, dict):
            errors.append(f"#第{i + 1}条: 不是对象")
            continue
        _check_item(item, i, body_text, errors, warnings)

        cid = item.get("id")
        if isinstance(cid, str):
            if cid in seen_ids:
                errors.append(f"{cid}: id 重复")
            seen_ids.add(cid)

        claim = str(item.get("claim", ""))
        if claim.strip():
            n = _norm(claim)
            if n in seen_claims and seen_claims[n] != cid:
                errors.append(f"{cid}: 与 {seen_claims[n]} 条目内容重复（疑似拆分凑数）")
            seen_claims[n] = cid

    print(f"贡献条目数: {len(data['contributions'])}")
    print(f"ERROR: {len(errors)}")
    for e in errors:
        print(f"  [ERROR] {e}")
    print(f"WARNING: {len(warnings)}")
    for w in warnings:
        print(f"  [WARN] {w}")

    if errors:
        print("RESULT: FAIL（有 ERROR，需修正后再提交）")
        return 1
    print("RESULT: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
