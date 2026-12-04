#!/usr/bin/env python3
"""Validate a lit-kg/1.0 graph.json. Exit 0 on success, 1 on failure.

Usage:
  python3 validate_graph.py /app/output/graph.json
  python3 validate_graph.py --strict /app/output/graph.json   # also fail on weak evidence

Pure Python standard library. Prints one problem per line; no network access.
"""
import argparse
import json
import sys

NODE_TYPES = {"researcher", "material", "method", "task", "metric", "conclusion"}
EDGE_TYPES = {"uses", "compares", "outperforms", "supports", "contradicts",
              "mentions", "derives_from"}
ATTRIBUTIONS = {"self", "cited", "unknown"}
STRENGTHS = {"direct", "inferred", "ambiguous"}
ALIGN_KINDS = {"merge", "distinct", "conflict"}
ALIGN_DECISIONS = {"merge", "keep-separate"}

REQUIRED_NODE = ["id", "type", "surface", "canonical", "source_id",
                 "paragraph_id", "quote", "section", "attribution",
                 "evidence_strength"]
REQUIRED_EDGE = ["id", "type", "head", "tail", "direction", "source_id",
                 "paragraph_id", "quote", "attribution", "evidence_strength"]


def load(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def collect(g, problems, strict):
    """Return nodes, edges, papers; append problems in place."""
    if not isinstance(g, dict):
        problems.append("graph.json 顶层必须是 JSON 对象")
        return {}, [], {}
    if g.get("schema_version") != "lit-kg/1.0":
        problems.append(f"schema_version 应为 lit-kg/1.0，实际 {g.get('schema_version')!r}")

    papers = g.get("papers", [])
    if not isinstance(papers, list) or len(papers) < 1:
        problems.append("papers 必须是至少 1 篇的非空数组")
    source_ids = set()
    for i, p in enumerate(papers):
        if not isinstance(p, dict):
            problems.append(f"papers[{i}] 不是对象")
            continue
        sid = p.get("source_id")
        if not isinstance(sid, str) or not sid:
            problems.append(f"papers[{i}] 缺少非空 source_id")
        else:
            source_ids.add(sid)

    nodes = g.get("nodes", [])
    edges = g.get("edges", [])
    if not isinstance(nodes, list):
        problems.append("nodes 必须是数组")
        nodes = []
    if not isinstance(edges, list):
        problems.append("edges 必须是数组")
        edges = []
    return nodes, edges, source_ids


def validate_nodes(nodes, source_ids, problems, strict):
    ids = {}
    for i, n in enumerate(nodes):
        loc = f"nodes[{i}]"
        if not isinstance(n, dict):
            problems.append(f"{loc} 不是对象")
            continue
        for key in REQUIRED_NODE:
            if key not in n or n[key] in (None, ""):
                problems.append(f"{loc} 缺少非空字段 {key}")
        nid = n.get("id")
        if isinstance(nid, str) and nid:
            if nid in ids:
                problems.append(f"{loc} 节点 id 重复: {nid!r}（与 nodes[{ids[nid]}]）")
            ids[nid] = i
        if n.get("type") not in NODE_TYPES:
            problems.append(f"{loc} 未知节点类型 {n.get('type')!r}")
        if n.get("source_id") not in source_ids:
            problems.append(f"{loc} source_id {n.get('source_id')!r} 不在 papers 中")
        if n.get("attribution") not in ATTRIBUTIONS:
            problems.append(f"{loc} 未知 attribution {n.get('attribution')!r}")
        if n.get("evidence_strength") not in STRENGTHS:
            problems.append(f"{loc} 未知 evidence_strength {n.get('evidence_strength')!r}")
        # 禁止自造 PDF 页码字段
        for bad in ("page", "pdf_page", "page_number"):
            if bad in n:
                problems.append(f"{loc} 含禁止的自造页码字段 {bad!r}（位置应为 JATS paragraph_id）")
        if strict and n.get("evidence_strength") == "ambiguous":
            problems.append(f"{loc} strict 模式下 evidence_strength=ambiguous")
    return ids


def validate_edges(edges, node_ids, source_ids, problems, strict):
    eids = set()
    for i, e in enumerate(edges):
        loc = f"edges[{i}]"
        if not isinstance(e, dict):
            problems.append(f"{loc} 不是对象")
            continue
        for key in REQUIRED_EDGE:
            if key not in e or e[key] in (None, ""):
                problems.append(f"{loc} 缺少非空字段 {key}")
        eid = e.get("id")
        if isinstance(eid, str) and eid:
            if eid in eids:
                problems.append(f"{loc} 边 id 重复: {eid!r}")
            eids.add(eid)
        if e.get("type") not in EDGE_TYPES:
            problems.append(f"{loc} 未知边类型 {e.get('type')!r}")
        for end in ("head", "tail"):
            v = e.get(end)
            if isinstance(v, str) and v and v not in node_ids:
                problems.append(f"{loc} {end}={v!r} 引用了不存在的节点")
        if e.get("source_id") not in source_ids:
            problems.append(f"{loc} source_id {e.get('source_id')!r} 不在 papers 中")
        if e.get("attribution") not in ATTRIBUTIONS:
            problems.append(f"{loc} 未知 attribution {e.get('attribution')!r}")
        if e.get("evidence_strength") not in STRENGTHS:
            problems.append(f"{loc} 未知 evidence_strength {e.get('evidence_strength')!r}")
        if strict and e.get("evidence_strength") == "ambiguous":
            problems.append(f"{loc} strict 模式下 evidence_strength=ambiguous")


def validate_alignments(alignments, node_ids, problems):
    for i, a in enumerate(alignments):
        loc = f"alignments[{i}]"
        if not isinstance(a, dict):
            problems.append(f"{loc} 不是对象")
            continue
        if a.get("kind") not in ALIGN_KINDS:
            problems.append(f"{loc} 未知 kind {a.get('kind')!r}")
        if a.get("decision") not in ALIGN_DECISIONS:
            problems.append(f"{loc} 未知 decision {a.get('decision')!r}")
        ents = a.get("entities")
        if not isinstance(ents, list) or len(ents) < 1:
            problems.append(f"{loc} entities 必须是非空数组")
        else:
            for eid in ents:
                if eid not in node_ids:
                    problems.append(f"{loc} entities 引用了不存在的节点 {eid!r}")
        if not a.get("basis") or not a.get("rationale"):
            problems.append(f"{loc} 缺少 basis 或 rationale")


def validate_queries(queries, node_ids, edge_ids, problems):
    if not isinstance(queries, list) or len(queries) < 3:
        problems.append(f"queries 至少 3 条，实际 {len(queries) if isinstance(queries, list) else 0}")
    for i, q in enumerate(queries):
        loc = f"queries[{i}]"
        if not isinstance(q, dict):
            problems.append(f"{loc} 不是对象")
            continue
        if not q.get("query"):
            problems.append(f"{loc} 缺少 query")
        rn = q.get("result_node_ids")
        re_ = q.get("result_edge_ids")
        if not isinstance(rn, list) or not isinstance(re_, list):
            problems.append(f"{loc} result_node_ids/result_edge_ids 必须是数组")
            continue
        for nid in rn:
            if nid not in node_ids:
                problems.append(f"{loc} result_node_ids 引用了不存在的节点 {nid!r}")
        for eid in re_:
            if eid not in edge_ids:
                problems.append(f"{loc} result_edge_ids 引用了不存在的边 {eid!r}")
        if not q.get("answer"):
            problems.append(f"{loc} 缺少 answer")
        if "unresolved" not in q:
            problems.append(f"{loc} 缺少 unresolved 字段（无则写 none）")
        ev = q.get("evidence")
        if not isinstance(ev, list) or len(ev) < 1:
            problems.append(f"{loc} evidence 必须是非空数组")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("graph", help="path to graph.json")
    ap.add_argument("--strict", action="store_true", help="fail on ambiguous evidence")
    args = ap.parse_args()

    try:
        g = load(args.graph)
    except FileNotFoundError:
        print(f"FAIL: 文件不存在 {args.graph}")
        return 1
    except json.JSONDecodeError as e:
        print(f"FAIL: JSON 解析失败 {args.graph}: {e}")
        return 1

    problems = []
    nodes, edges, source_ids = collect(g, problems, args.strict)
    node_ids = validate_nodes(nodes, source_ids, problems, args.strict)
    edge_ids = set()
    for e in edges:
        if isinstance(e, dict) and isinstance(e.get("id"), str):
            edge_ids.add(e["id"])
    validate_edges(edges, node_ids, source_ids, problems, args.strict)
    validate_alignments(g.get("alignments", []), node_ids, problems)
    validate_queries(g.get("queries", []), node_ids, edge_ids, problems)

    if problems:
        print("FAIL")
        for p in problems:
            print(f"- {p}")
        return 1
    print(f"OK: {len(nodes)} nodes, {len(edges)} edges, "
          f"{len(g.get('alignments', []))} alignments, {len(g.get('queries', []))} queries")
    return 0


if __name__ == "__main__":
    sys.exit(main())
