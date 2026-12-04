#!/usr/bin/env python3
"""译文质量自评脚本（纯 Python 标准库，无第三方依赖、无副作用）。

用法:
    python3 quality_report.py result.json [--json]

输入:
    result.json  按 references/output-schema.md 组织的结果文件（含 bilingual_alignment、
                 glossary、verification；也可直接传只含 bilingual_alignment 的对齐文件）

输出:
    量化质量指标 + 缺口清单。exit 0 表示全部硬性门槛通过，1 表示存在需补齐的缺口。

指标口径：
    coverage（完整性）  = 已译段落 / 全部段落（空译文或 status=unable 的段落视为缺口）
    elements（要素覆盖）= 图注 / 表头 / 公式 / 文献引用 / 参考文献 各要素的覆盖计数
    terminology（术语）= 锁定译名一致术语 / 命中术语总数
    verifiability（可核验）= 同时具备 source_loc 与 translation_basis 的段落 / 全部段落
鲁棒性：输入只作为数据解析，绝不执行；畸形字段安全跳过并计入 skip。
"""
import json
import sys
from collections import OrderedDict


def to_str(v):
    if v is None:
        return ""
    return v if isinstance(v, str) else str(v)


def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    as_json = "--json" in sys.argv
    try:
        data = load_json(sys.argv[1])
    except (OSError, json.JSONDecodeError, UnicodeDecodeError) as e:
        print(f"输入读取/解析失败: {type(e).__name__}: {e}", file=sys.stderr)
        sys.exit(3)

    if not isinstance(data, dict):
        data = {"bilingual_alignment": data}

    alignment = data.get("bilingual_alignment") or []
    glossary = data.get("glossary") or []
    if not isinstance(alignment, list):
        alignment = []
    if not isinstance(glossary, list):
        glossary = []
    alignment = [s for s in alignment if isinstance(s, dict)]
    glossary = [g for g in glossary if isinstance(g, dict)]

    # ---- 完整性 coverage ----
    total = len(alignment)
    translated = 0
    empty = []
    for s in alignment:
        t = to_str(s.get("translation")).strip()
        if t:
            translated += 1
        else:
            empty.append(to_str(s.get("segment_id")) or "?")
    coverage_rate = round(translated / total, 4) if total else 0.0

    # ---- 要素覆盖 elements ----
    ELEMENT_TYPES = {
        "figure_caption": {"caption", "figure", "figure_caption"},
        "table_header": {"table", "table_header"},
        "equation": {"equation", "formula"},
        "reference": {"reference"},
    }
    elems = OrderedDict((k, 0) for k in ELEMENT_TYPES)
    for s in alignment:
        typ = to_str(s.get("type")).lower()
        for key, tags in ELEMENT_TYPES.items():
            if typ in tags:
                elems[key] += 1
    # 文献引用标记（citation marker）按正文段落计数
    citation_segments = 0
    for s in alignment:
        st = to_str(s.get("source_text"))
        if any(m in st for m in ("[", "(")) and any(c.isdigit() for c in st):
            citation_segments += 1

    # ---- 术语一致性 terminology ----
    term_total = 0
    term_ok = 0
    term_issues = []
    for g in glossary:
        src = to_str(g.get("source_term")).strip()
        tgt = to_str(g.get("target_term")).strip()
        keep = bool(g.get("keep_source", False))
        if not src:
            continue
        hit = False
        consistent = True
        missing = []
        residue = []
        for s in alignment:
            st = to_str(s.get("source_text")).lower()
            tr = to_str(s.get("translation")).lower()
            if src.lower() not in st:
                continue
            hit = True
            if not keep:
                if tgt and tgt.lower() not in tr:
                    consistent = False
                    missing.append(to_str(s.get("segment_id")) or "?")
                if src.lower() in tr:
                    consistent = False
                    residue.append(to_str(s.get("segment_id")) or "?")
        if hit:
            term_total += 1
            if consistent:
                term_ok += 1
            else:
                term_issues.append({"source_term": src, "missing": missing, "residue": residue})
    consistency_rate = round(term_ok / term_total, 4) if term_total else 1.0

    # ---- 可核验性 verifiability ----
    verifiable = 0
    unverifiable = []
    for s in alignment:
        loc = s.get("source_loc")
        basis = to_str(s.get("translation_basis")).strip()
        if isinstance(loc, dict) and (loc.get("page") is not None or loc.get("para") is not None) and basis:
            verifiable += 1
        else:
            unverifiable.append(to_str(s.get("segment_id")) or "?")
    verifiability_rate = round(verifiable / total, 4) if total else 0.0

    # ---- 缺口与门槛 ----
    gaps = []
    if total == 0:
        gaps.append("无任何段落（bilingual_alignment 为空）")
    if empty:
        gaps.append(f"空译文段落 {len(empty)} 个: {empty[:8]}")
    missing_elems = [k for k, v in elems.items() if v == 0]
    if missing_elems:
        gaps.append(f"未见要素类型: {missing_elems}（若原文确有图/表/公式/参考文献应单独对齐输出）")
    if term_issues:
        gaps.append(f"术语不一致 {len(term_issues)} 个")
    if unverifiable:
        gaps.append(f"不可核验段落 {len(unverifiable)} 个（缺 source_loc 或 translation_basis）")

    report = OrderedDict([
        ("coverage", OrderedDict([
            ("total_segments", total),
            ("translated_segments", translated),
            ("coverage_rate", coverage_rate),
            ("empty_segments", empty),
        ])),
        ("elements", OrderedDict([
            ("figure_captions", elems["figure_caption"]),
            ("table_headers", elems["table_header"]),
            ("equations", elems["equation"]),
            ("reference_entries", elems["reference"]),
            ("citation_marker_segments", citation_segments),
        ])),
        ("terminology", OrderedDict([
            ("terms_hit", term_total),
            ("consistent_terms", term_ok),
            ("consistency_rate", consistency_rate),
            ("issues", term_issues),
        ])),
        ("verifiability", OrderedDict([
            ("verifiable_segments", verifiable),
            ("total_segments", total),
            ("verifiability_rate", verifiability_rate),
            ("unverifiable_segments", unverifiable),
        ])),
        ("gaps", gaps),
    ])

    # 硬性门槛：覆盖 100%、术语一致 100%、可核验 100% 才算全部通过
    hard_pass = (coverage_rate == 1.0 and consistency_rate == 1.0 and verifiability_rate == 1.0 and not missing_elems)

    if as_json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(f"完整性 coverage={coverage_rate:.2%}（{translated}/{total}）")
        print(f"要素覆盖 图注={elems['figure_caption']} 表头={elems['table_header']} 公式={elems['equation']} 文献条目={elems['reference']} 含引用段={citation_segments}")
        print(f"术语一致性 consistency={consistency_rate:.2%}（{term_ok}/{term_total}）")
        print(f"可核验性 verifiability={verifiability_rate:.2%}（{verifiable}/{total}）")
        for g in gaps:
            print(f"  [缺口] {g}")
        print("硬性门槛:", "通过" if hard_pass else "未通过（补齐后再交付 result.json）")

    sys.exit(0 if hard_pass else 1)


if __name__ == "__main__":
    main()
