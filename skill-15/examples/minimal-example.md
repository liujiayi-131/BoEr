# 最小调用示例（示意，非正式案例）

> 本节输入与输出均为**自造示意数据**，仅用于说明接口与完整流程，不冒充任何正式案例结果。正式案例由平台在运行时提供。

## 1. 假设输入

`corpus-manifest.json` 声明两篇论文，`source_id` 分别为 `primary`、`secondary`。段落文件各含若干 JATS 段落，`paragraph_id` 形如 `p1`、`p2`（示意）：

- primary 段落 `p1`：`In this work, we synthesize Cu55Pd45 nanoparticles and evaluate their CO oxidation activity.`
- primary 段落 `p2`：`The CO conversion reaches 92% at 473 K (Fig. 2).`
- secondary 段落 `s1`：`Smith et al. reported that a CuPd alloy catalyst achieved 88% CO conversion [12].`
- secondary 段落 `s2`：`Our Cu55Pd45 sample, prepared by a different protocol, shows 90% conversion under identical conditions.`

## 2. 假设 `graph.json`（片段）

```json
{
  "schema_version": "lit-kg/1.0",
  "case_id": "example-case",
  "papers": [
    {"source_id": "primary", "doi": "10.0000/EXAMPLE1", "title": "Example Paper A"},
    {"source_id": "secondary", "doi": "10.0000/EXAMPLE2", "title": "Example Paper B"}
  ],
  "nodes": [
    {"id": "E1", "type": "material", "surface": "Cu55Pd45 nanoparticles",
     "canonical": "Cu55Pd45", "source_id": "primary", "paragraph_id": "p1",
     "quote": "Cu55Pd45 nanoparticles", "section": "Methods", "attribution": "self",
     "evidence_strength": "direct"},
    {"id": "E2", "type": "task", "surface": "evaluate CO oxidation activity",
     "canonical": "CO oxidation evaluation", "source_id": "primary", "paragraph_id": "p1",
     "quote": "evaluate their CO oxidation activity", "section": "Introduction",
     "attribution": "self", "evidence_strength": "direct"},
    {"id": "E3", "type": "metric", "surface": "CO conversion reaches 92% at 473 K",
     "canonical": "CO conversion@473K", "source_id": "primary", "paragraph_id": "p2",
     "quote": "The CO conversion reaches 92% at 473 K", "section": "Results",
     "attribution": "self", "evidence_strength": "direct"},
    {"id": "E4", "type": "material", "surface": "a CuPd alloy catalyst",
     "canonical": "CuPd catalyst (Smith)", "source_id": "secondary", "paragraph_id": "s1",
     "quote": "a CuPd alloy catalyst achieved 88% CO conversion", "section": "Introduction",
     "attribution": "cited", "evidence_strength": "direct"},
    {"id": "E5", "type": "material", "surface": "Our Cu55Pd45 sample",
     "canonical": "Cu55Pd45 (secondary)", "source_id": "secondary", "paragraph_id": "s2",
     "quote": "Our Cu55Pd45 sample", "section": "Results", "attribution": "self",
     "evidence_strength": "direct"},
    {"id": "E6", "type": "metric", "surface": "90% conversion",
     "canonical": "CO conversion@secondary", "source_id": "secondary", "paragraph_id": "s2",
     "quote": "shows 90% conversion under identical conditions", "section": "Results",
     "attribution": "self", "evidence_strength": "direct"}
  ],
  "edges": [
    {"id": "R1", "type": "uses", "head": "E2", "tail": "E1", "direction": "任务使用材料",
     "source_id": "primary", "paragraph_id": "p1", "quote": "we synthesize Cu55Pd45 nanoparticles and evaluate their CO oxidation activity",
     "attribution": "self", "evidence_strength": "direct"},
    {"id": "R2", "type": "derives_from", "head": "E3", "tail": "E1", "direction": "指标来自材料",
     "source_id": "primary", "paragraph_id": "p2", "quote": "The CO conversion reaches 92% at 473 K",
     "attribution": "self", "evidence_strength": "direct"},
    {"id": "R3", "type": "compares", "head": "E5", "tail": "E4", "direction": "本文样品与他人催化剂比较",
     "source_id": "secondary", "paragraph_id": "s2",
     "quote": "Our Cu55Pd45 sample ... shows 90% conversion under identical conditions",
     "attribution": "self", "evidence_strength": "direct"}
  ],
  "alignments": [
    {"id": "A1", "kind": "distinct", "entities": ["E1", "E5"],
     "basis": "两篇分别制备的 Cu55Pd45 样品，protocol 不同",
     "decision": "keep-separate",
     "rationale": "secondary s2 明确标注 different protocol，不能视为同一物理样品"},
    {"id": "A2", "kind": "distinct", "entities": ["E1", "E4"],
     "basis": "Cu55Pd45 nanoparticles 与 CuPd alloy catalyst 成分/表述不同且无对应定义",
     "decision": "keep-separate",
     "rationale": "无缩写展开或全称对应依据，保守保持分离"}
  ],
  "queries": [
    {"id": "Q1", "query": "两篇论文里 Cu55Pd45 与 CuPd 是否为同一材料？",
     "result_node_ids": ["E1", "E4", "E5"], "result_edge_ids": ["R3"],
     "answer": "不能合并：primary 的 Cu55Pd45 nanoparticles 与 secondary 转述的 CuPd alloy catalyst 无对应依据；secondary 自制的 Cu55Pd45 sample 采用 different protocol，与 primary 样品也不是同一物理对象。",
     "evidence": [{"source_id": "secondary", "paragraph_id": "s1", "quote": "a CuPd alloy catalyst achieved 88% CO conversion [12]"},
                  {"source_id": "secondary", "paragraph_id": "s2", "quote": "Our Cu55Pd45 sample, prepared by a different protocol"}],
     "unresolved": "CuPd 是否为 Cu55Pd45 的缩写未在文本中定义"},
    {"id": "Q2", "query": "primary 论文报告的 CO 转化率是多少？",
     "result_node_ids": ["E3"], "result_edge_ids": ["R2"],
     "answer": "primary 报告 CO conversion 在 473 K 达到 92%（节点 E3）。",
     "evidence": [{"source_id": "primary", "paragraph_id": "p2", "quote": "The CO conversion reaches 92% at 473 K"}],
     "unresolved": "none"},
    {"id": "Q3", "query": "两篇论文各自报告的转化率能否直接比较？",
     "result_node_ids": ["E3", "E4", "E6"], "result_edge_ids": ["R3"],
     "answer": "不能合成一个结论：88% 是 secondary 转述他人（cited），90% 是 secondary 自报（self），92% 是 primary 自报；三者来源与样品不同，只可并列不可合并。",
     "evidence": [{"source_id": "secondary", "paragraph_id": "s1", "quote": "achieved 88% CO conversion [12]"},
                  {"source_id": "secondary", "paragraph_id": "s2", "quote": "shows 90% conversion under identical conditions"}],
     "unresolved": "不同样品的实验条件是否完全一致需逐项核对原文"}
  ],
  "uncertainty": [
    {"id": "U1", "kind": "same-name-ambiguity", "description": "CuPd 与 Cu55Pd45 是否同义未定义", "affected_ids": ["E1", "E4"], "resolution": "keep-separate，等待原文给出缩写展开"}
  ],
  "change_log": [
    {"time": "2026-12-03T00:00:00Z", "action": "seed", "detail": "示例：初始化节点与边"}
  ]
}
```

## 3. 调用方式

```bash
# 1) 校验图谱结构与证据字段
python3 scripts/validate_graph.py graph.json

# 2) 导出可读格式（GraphML / Cypher / Markdown）
python3 scripts/export_graph.py graph.json --out /app/output

# 3) 将 output_contract 字段 + 摘要 + 查询写入 /app/output/result.json
```

## 4. 示意输出

`validate_graph.py`（示意）：

```
OK: 6 nodes, 3 edges, 2 alignments, 3 queries
```

`export_graph.py`（示意）：

```
exported: /app/output/graph.graphml
exported: /app/output/graph.cypher
exported: /app/output/graph.md
```

`result.json`（示意片段）：

```json
{
  "case_id": "example-case",
  "status": "success",
  "status_reason": "示例：两篇示意文本完成节点/边/对齐/查询",
  "summary": {"paper_count": 2, "node_count": 6, "edge_count": 3,
              "nodes_by_type": {"material": 3, "task": 1, "metric": 2},
              "edges_by_type": {"uses": 1, "derives_from": 1, "compares": 1},
              "alignments": {"merge": 0, "distinct": 2, "conflict": 0},
              "query_count": 3},
  "queries": ["…"],
  "uncertainty": ["…"],
  "change_log": ["…"],
  "graph_file": "graph.json"
}
```
