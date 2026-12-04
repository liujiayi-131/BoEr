# 图谱与结果 Schema（lit-kg/1.0）

`graph.json` 是唯一事实来源；`result.json` 引用它并承载 `output_contract`。

## 1. graph.json

```json
{
  "schema_version": "lit-kg/1.0",
  "case_id": "<case.json 里的 case_id / id>",
  "created_at": "<ISO8601 UTC>",
  "papers": [
    {
      "source_id": "primary",
      "doi": "10.x/...",
      "title": "...",
      "authors": ["..."],
      "license": "...",
      "source_hash": "..."
    },
    {
      "source_id": "secondary",
      "doi": "10.x/...",
      "title": "...",
      "authors": ["..."],
      "license": "...",
      "source_hash": "..."
    }
  ],
  "nodes": [],
  "edges": [],
  "alignments": [],
  "queries": [],
  "uncertainty": [],
  "change_log": []
}
```

- `papers` 的 `source_id` 必须来自 `corpus-manifest.json`（通常为 `primary`/`secondary`），与节点/边里的 `source_id` 一致。根 DOI/title/authors 只属于 primary。

### 1.1 nodes（节点 = 实体）

| 字段 | 类型 | 必填 | 说明 |
|-|-|-|-|
| `id` | string | 是 | 图内唯一，如 `E001` |
| `type` | enum | 是 | `researcher`/`material`/`method`/`task`/`metric`/`conclusion` |
| `surface` | string | 是 | 原文表面形式（逐字，含线性化公式） |
| `canonical` | string | 是 | 规范化名（对齐用，不改原义） |
| `aliases` | string[] | 否 | 同对象的别名/缩写/变体（有文本依据才列） |
| `source_id` | string | 是 | `primary`/`secondary` |
| `paragraph_id` | string | 是 | JATS 段落 ID，**非 PDF 页码** |
| `quote` | string | 是 | 逐字短引（≤300 字） |
| `section` | string | 是 | 章节；未知写 `unknown` |
| `attribution` | enum | 是 | `self`/`cited`/`unknown` |
| `evidence_strength` | enum | 是 | `direct`/`inferred`/`ambiguous` |
| `notes` | string | 否 | 角色/条件/区分依据 |

约束：`id` 唯一；`quote` 必须是 `paragraph_id` 对应原文的可定位子串（找不到即违规，须缩短或降级 `evidence_strength`）；不得出现 `page`/`pdf_page` 之类自造页码字段。

### 1.2 edges（边 = 关系）

| 字段 | 类型 | 必填 | 说明 |
|-|-|-|-|
| `id` | string | 是 | 如 `R001` |
| `type` | enum | 是 | `uses`/`compares`/`outperforms`/`supports`/`contradicts`/`mentions`/`derives_from` |
| `head` | string | 是 | 指向的节点 id（须存在于 nodes） |
| `tail` | string | 是 | 指向的节点 id（须存在于 nodes） |
| `direction` | string | 是 | 一句话说明 head→tail 语义 |
| `conditions` | string | 否 | 适用条件/限定；无写 `none` |
| `source_id` | string | 是 | 证据来源论文 |
| `paragraph_id` | string | 是 | JATS 段落 ID |
| `quote` | string | 是 | 逐字短引 |
| `attribution` | enum | 是 | `self`/`cited`/`unknown` |
| `evidence_strength` | enum | 是 | `direct`/`inferred`/`ambiguous` |
| `notes` | string | 否 | 限定/例外 |

### 1.3 alignments（跨篇对齐与冲突）

| 字段 | 类型 | 必填 | 说明 |
|-|-|-|-|
| `id` | string | 是 | 如 `A001` |
| `kind` | enum | 是 | `merge`/`distinct`/`conflict` |
| `entities` | string[] | 是 | 节点 id 列表（须存在） |
| `basis` | string | 是 | 合并/判异依据 |
| `decision` | enum | 是 | `merge`/`keep-separate` |
| `rationale` | string | 是 | 可复核理由，引用段落证据 |
| `evidence` | object[] | 否 | `{source_id, paragraph_id, quote}` |

### 1.4 queries（真实查询）

| 字段 | 类型 | 必填 | 说明 |
|-|-|-|-|
| `id` | string | 是 | 如 `Q1` |
| `query` | string | 是 | 自然语言问题 |
| `result_node_ids` | string[] | 是 | 结果子图节点（须存在） |
| `result_edge_ids` | string[] | 是 | 结果子图边（须存在） |
| `answer` | string | 是 | 用图谱元素组织的答案 |
| `evidence` | object[] | 是 | `{source_id, paragraph_id, quote}` |
| `unresolved` | string | 是 | 无法确定的部分；无写 `none` |

至少 3 条；至少一条跨篇、一条针对实体、一条针对关系/冲突/对齐。

### 1.5 uncertainty / change_log

- `uncertainty[]`：`{id, kind, description, affected_ids[], resolution}`。记录源内冲突、同名歧义、证据不足、未报告项。
- `change_log[]`：`{time, action, detail}`。增量构建时记录新增/合并/冲突处置。

## 2. result.json

```json
{
  "case_id": "<case_id>",
  "status": "success|partial|unable|refused",
  "status_reason": "...",
  "output_contract": { "...": "按 case.json.output_contract 逐字段填入" },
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

- `output_contract`：`case.json` 里的 `output_contract` 每个字段都要有对应键；字段的值取 `graph.json` 中对应内容（如 nodes/edges/queries/答案），不要留空。详细规则见 `reference/output-contract.md`。
- `status`：全部完成 `success`；部分完成 `partial`；材料缺失无法继续 `unable`；明确拒答 `refused`。原因写进 `status_reason`。
- `queries`/`uncertainty`/`change_log` 与 `graph.json` 保持一致（或直接复制），避免两份文件打架。
