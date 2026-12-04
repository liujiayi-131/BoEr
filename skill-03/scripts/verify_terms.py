#!/usr/bin/env python3
"""术语一致性机械核验脚本（Python 标准库，无第三方依赖）。

用法:
    python3 verify_terms.py glossary.json bilingual_alignment.json [--json]

输入:
    glossary.json            术语表（模板见 templates/glossary.json）
    bilingual_alignment.json 段落级双语对齐（result.json 的 bilingual_alignment 字段，
                             或单独导出的对齐文件）

输出:
    每术语的命中统计与不一致位置清单。exit code 0 表示未发现不一致，1 表示存在不一致。

机械核验只负责"锁定译名是否统一出现/是否出现源语残留"，不评判译名优劣。
鲁棒性约定：
    - 输入只作为数据处理，绝不执行（无 eval/exec/shell/网络），注入文本一律按普通字符串匹配；
    - 畸形条目（None、非字符串字段、缺失字段）被安全跳过并计入 skip 统计，不崩溃；
    - 编码错误、JSON 解析失败等以非零退出码 + 明确 stderr 报告，不吞错。
"""
import json
import sys
from collections import OrderedDict


def to_str(v):
    """把任意值安全转成字符串；None 与空值返回空串。"""
    if v is None:
        return ""
    if isinstance(v, str):
        return v
    return str(v)


def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def iter_items(data, key=None):
    """把顶层数据规约为条目列表；None/非列表/非 dict 安全返回 []。"""
    if isinstance(data, dict) and key and key in data:
        data = data[key]
    if not isinstance(data, list):
        return []
    return [x for x in data if isinstance(x, dict)]


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(2)

    glossary_path = sys.argv[1]
    align_path = sys.argv[2]
    as_json = "--json" in sys.argv

    try:
        glossary_raw = load_json(glossary_path)
        align_raw = load_json(align_path)
    except (OSError, json.JSONDecodeError, UnicodeDecodeError) as e:
        print(f"输入读取/解析失败: {type(e).__name__}: {e}", file=sys.stderr)
        sys.exit(3)

    glossary = iter_items(glossary_raw)
    alignment = iter_items(align_raw, "bilingual_alignment")

    skipped = 0
    results = []
    for entry in glossary:
        src = to_str(entry.get("source_term")).strip()
        tgt = to_str(entry.get("target_term")).strip()
        keep_source = bool(entry.get("keep_source", False))

        variants = entry.get("variants")
        if not isinstance(variants, list):
            variants = []
        terms = [t for t in [src] + [to_str(v).strip() for v in variants] if t]

        if not terms:
            skipped += 1
            continue

        occ_segments = []      # 源语命中的段落
        missing_target = []    # 命中源语但译文未出现锁定译名
        residue = []           # 译文中出现源语残留（keep_source=false 时）
        for seg in alignment:
            sid = to_str(seg.get("segment_id")).strip() or "?"
            source_text = to_str(seg.get("source_text")).lower()
            translation = to_str(seg.get("translation")).lower()
            if not any(t.lower() in source_text for t in terms):
                continue
            occ_segments.append(sid)
            if not keep_source:
                if tgt and tgt.lower() not in translation:
                    missing_target.append(sid)
                # 源语残留：源语形式完整出现在译文中（简单启发式）
                for t in terms:
                    if t.lower() in translation:
                        residue.append((sid, t))
                        break

        inconsistent = bool(missing_target or residue)
        results.append(OrderedDict([
            ("source_term", src),
            ("target_term", tgt),
            ("occurrences", len(occ_segments)),
            ("missing_target_segments", missing_target),
            ("source_residue_segments", [r[0] for r in residue]),
            ("inconsistent", inconsistent),
        ]))

    summary = {
        "total_terms": len(results),
        "skipped_entries": skipped,
        "inconsistent_terms": sum(1 for r in results if r["inconsistent"]),
        "terms": results,
    }

    if as_json:
        print(json.dumps(summary, ensure_ascii=False, indent=2))
    else:
        print(f"术语总数: {summary['total_terms']}（跳过畸形条目 {skipped}）")
        print(f"不一致术语数: {summary['inconsistent_terms']}")
        for r in results:
            flag = "  [不一致]" if r["inconsistent"] else "  [一致]"
            print(f"{r['source_term']} -> {r['target_term']}  命中 {r['occurrences']} 段{flag}")
            if r["missing_target_segments"]:
                print(f"    译文缺锁定译名: {r['missing_target_segments']}")
            if r["source_residue_segments"]:
                print(f"    译文出现源语残留: {r['source_residue_segments']}")

    sys.exit(1 if summary["inconsistent_terms"] else 0)


if __name__ == "__main__":
    main()
