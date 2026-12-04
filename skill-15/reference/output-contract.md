# result.json 与 output_contract

## 1. 读取 output_contract

`/input/case.json` 里通常有一个 `output_contract` 字段，可能是：

- 数组：`[{"field":"nodes","type":"array","description":"..."}, ...]`；
- 对象：`{"nodes": "array", "queries": "array", ...}`；
- 字符串列表：`["nodes","edges","queries"]`。

无论哪种形态，把每个字段名解析出来。`result.json` 必须包含**每一个**字段名，值从 `graph.json` 的对应内容填入（例如 `nodes`→`graph.nodes`、`edges`→`graph.edges`、`queries`→`graph.queries`、答案类字段→对应查询的 `answer`）。不要留空；确有缺失则在值里写 `{"missing": true, "reason": "..."}` 或空数组，并记入 `uncertainty`。

## 2. result.json 结构（lit-kg/1.0）

```json
{
  "case_id": "<必填>",
  "status": "success|partial|unable|refused",
  "status_reason": "<必填，一句话>",
  "output_contract": { "<字段>": "<值>" },
  "summary": {
    "paper_count": 2,
    "node_count": 0,
    "edge_count": 0,
    "nodes_by_type": {},
    "edges_by_type": {},
    "alignments": {"merge": 0, "distinct": 0, "conflict": 0},
    "query_count": 0
  },
  "queries": [],
  "uncertainty": [],
  "change_log": [],
  "graph_file": "graph.json"
}
```

## 3. status 取值与判定

- `success`：材料可读、图谱构建完成、≥3 查询有据、校验通过。
- `partial`：完成了一部分（如只建了节点或只覆盖一篇），其余未完成；写清完成/未完成边界。
- `unable`：材料缺失/不可解析，无法继续；写清缺什么、卡在哪。
- `refused`：明确拒答（如越权、无材料）；写清原因。

任何非 `success` 都要在 `status_reason` 与 `change_log` 说明，方便人工接管。

## 4. 回退 schema（case.json 无 output_contract 时）

按 `reference/schema.md` 的 `result.json` 结构直接输出，并额外把以下键放进顶层（作为可复用契约的默认形态）：

```json
{
  "nodes": "<graph.json 的 nodes>",
  "edges": "<graph.json 的 edges>",
  "queries": "<graph.json 的 queries>",
  "alignments": "<graph.json 的 alignments>"
}
```

同时保留 `graph_file` 指向完整 `graph.json`，避免两份内容漂移。

## 5. 与 graph.json 的一致性

- `result.json.summary` 的计数必须与 `graph.json` 实际一致（校验脚本可复算）。
- `result.json.queries`、`uncertainty`、`change_log` 从 `graph.json` 复制或引用，不另写第二版。
- 写完 `result.json` 后，运行 `python3 scripts/validate_graph.py /app/output/graph.json`，并目视确认 `result.json` 的字段名与 `output_contract` 一致。
