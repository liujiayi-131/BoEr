#!/usr/bin/env python3
"""Export a lit-kg/1.0 graph.json to GraphML, Cypher and Markdown.

Usage:
  python3 export_graph.py /app/output/graph.json --out /app/output

Writes, next to the input graph:
  <stem>.graphml   GraphML (nodes + edges + attributes) for graph tools
  <stem>.cypher    Neo4j CREATE statements
  <stem>.md        human-readable tables, queries, alignments, uncertainty

Pure Python standard library; no network access.
"""
import argparse
import json
import os
import sys
import xml.etree.ElementTree as ET

NODE_ATTRS = ["type", "canonical", "surface", "source_id", "paragraph_id",
              "section", "attribution", "evidence_strength"]
EDGE_ATTRS = ["type", "direction", "conditions", "source_id", "paragraph_id",
              "attribution", "evidence_strength"]


def load(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def esc(s):
    return (s or "").replace("\\", "\\\\").replace("'", "\\'").replace('"', '\\"')


def quote_cypher(s):
    return '"' + esc(s) + '"'


def write_graphml(g, out):
    root = ET.Element("graphml", xmlns="http://graphml.graphdrawing.org/xmlns")
    for key_id, name, typ in [
        ("n_type", "type", "string"), ("n_canonical", "canonical", "string"),
        ("n_source", "source_id", "string"), ("n_para", "paragraph_id", "string"),
        ("n_attrib", "attribution", "string"), ("n_strength", "evidence_strength", "string"),
        ("e_type", "type", "string"), ("e_source", "source_id", "string"),
        ("e_para", "paragraph_id", "string"), ("e_attrib", "attribution", "string"),
        ("e_strength", "evidence_strength", "string"),
    ]:
        ET.SubElement(root, "key", id=key_id, attr_name=name, attr_type=typ, **{"for": key_id[0]})
    graph = ET.SubElement(root, "graph", id="g", edgedefault="directed")
    for n in g.get("nodes", []):
        node = ET.SubElement(graph, "node", id=str(n.get("id", "")))
        for kid, field in [("n_type", "type"), ("n_canonical", "canonical"),
                           ("n_source", "source_id"), ("n_para", "paragraph_id"),
                           ("n_attrib", "attribution"), ("n_strength", "evidence_strength")]:
            ET.SubElement(node, "data", key=kid).text = str(n.get(field, ""))
    for e in g.get("edges", []):
        edge = ET.SubElement(graph, "edge", id=str(e.get("id", "")),
                             source=str(e.get("head", "")), target=str(e.get("tail", "")))
        for kid, field in [("e_type", "type"), ("e_source", "source_id"),
                           ("e_para", "paragraph_id"), ("e_attrib", "attribution"),
                           ("e_strength", "evidence_strength")]:
            ET.SubElement(edge, "data", key=kid).text = str(e.get(field, ""))
    tree = ET.ElementTree(root)
    ET.indent(tree, space="  ")
    tree.write(out, encoding="utf-8", xml_declaration=True)


def write_cypher(g, out):
    lines = []
    for n in g.get("nodes", []):
        props = {k: n.get(k, "") for k in NODE_ATTRS}
        props["surface"] = n.get("surface", "")
        props["quote"] = n.get("quote", "")
        props = ", ".join(f"{k}: {quote_cypher(v)}" for k, v in props.items())
        lines.append(f"CREATE ({n.get('id')}:Entity {{{props}}});")
    for e in g.get("edges", []):
        props = {k: e.get(k, "") for k in EDGE_ATTRS}
        props["quote"] = e.get("quote", "")
        props = ", ".join(f"{k}: {quote_cypher(v)}" for k, v in props.items())
        lines.append(f"CREATE ({e.get('head')})-[:{e.get('type')} {{{props}}}]->({e.get('tail')});")
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def md_table(headers, rows):
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join(["---"] * len(headers)) + "|"]
    for r in rows:
        out.append("| " + " | ".join(str(c).replace("|", "\\|").replace("\n", " ") for c in r) + " |")
    return "\n".join(out)


def write_markdown(g, out):
    L = []
    L.append("# 文献知识图谱导出\n")
    L.append(f"- case_id: `{g.get('case_id', '')}`")
    L.append(f"- schema_version: `{g.get('schema_version', '')}`\n")

    L.append("## 论文\n")
    L.append(md_table(["source_id", "doi", "title"],
                      [[p.get("source_id", ""), p.get("doi", ""), p.get("title", "")]
                       for p in g.get("papers", [])]))
    L.append("")

    nodes = g.get("nodes", [])
    L.append(f"## 节点（{len(nodes)}）\n")
    L.append(md_table(["id", "type", "surface", "source", "paragraph_id",
                       "attribution", "strength", "quote"],
                      [[n.get("id", ""), n.get("type", ""), n.get("surface", ""),
                        n.get("source_id", ""), n.get("paragraph_id", ""),
                        n.get("attribution", ""), n.get("evidence_strength", ""),
                        (n.get("quote") or "")[:80]]
                       for n in nodes]))
    L.append("")

    edges = g.get("edges", [])
    L.append(f"## 边（{len(edges)}）\n")
    L.append(md_table(["id", "type", "head", "tail", "direction", "source",
                       "attribution", "strength"],
                      [[e.get("id", ""), e.get("type", ""), e.get("head", ""),
                        e.get("tail", ""), e.get("direction", ""),
                        e.get("source_id", ""), e.get("attribution", ""),
                        e.get("evidence_strength", "")]
                       for e in edges]))
    L.append("")

    aligns = g.get("alignments", [])
    L.append(f"## 对齐与冲突（{len(aligns)}）\n")
    for a in aligns:
        L.append(f"- **{a.get('id')}** [{a.get('kind')} → {a.get('decision')}] "
                 f"{', '.join(a.get('entities', []))}：{a.get('rationale', '')}")
    L.append("")

    queries = g.get("queries", [])
    L.append(f"## 查询（{len(queries)}）\n")
    for q in queries:
        L.append(f"### {q.get('id')}：{q.get('query', '')}\n")
        L.append(f"- 结果节点：{', '.join(q.get('result_node_ids', []))}")
        L.append(f"- 结果边：{', '.join(q.get('result_edge_ids', []))}")
        L.append(f"- 答案：{q.get('answer', '')}")
        L.append(f"- 未决：{q.get('unresolved', '')}")
        L.append("")

    unc = g.get("uncertainty", [])
    if unc:
        L.append(f"## 不确定性（{len(unc)}）\n")
        for u in unc:
            L.append(f"- {u.get('id', '')} [{u.get('kind', '')}] {u.get('description', '')}")
        L.append("")

    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(L))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("graph", help="path to graph.json")
    ap.add_argument("--out", default=None, help="output directory (default: dir of graph)")
    args = ap.parse_args()

    g = load(args.graph)
    stem = os.path.splitext(os.path.basename(args.graph))[0]
    outdir = args.out or os.path.dirname(os.path.abspath(args.graph))
    os.makedirs(outdir, exist_ok=True)
    write_graphml(g, os.path.join(outdir, stem + ".graphml"))
    write_cypher(g, os.path.join(outdir, stem + ".cypher"))
    write_markdown(g, os.path.join(outdir, stem + ".md"))
    print(f"exported: {os.path.join(outdir, stem + '.graphml')}")
    print(f"exported: {os.path.join(outdir, stem + '.cypher')}")
    print(f"exported: {os.path.join(outdir, stem + '.md')}")


if __name__ == "__main__":
    sys.exit(main())
