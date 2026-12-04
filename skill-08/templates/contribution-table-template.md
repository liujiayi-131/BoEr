# 贡献—证据对照表（写作时填写，交付前自检）

| # | 贡献条目 | 证据位置 | 证据内容 | 适用条件 | 强度 | 状态 |
|---|---|---|---|---|---|---|
| C1 | 在[条件]下，本文[做了什么/得到什么] | §4.2 / Table 3 | 具体数字/结论 | 数据集/设置/范围 | fact / inference / judgment | verified / pending |

## 填写规则

- 每条贡献一条、一句一事；`证据位置` 必须能在正文定位；`证据内容` 写具体数字/结论。
- 找不到证据 → 不写进本表，移入 `result.json` 的 `uncertainty`（待确认项）。
- 含最高级词（首次/唯一/最优/最好/全面/state-of-the-art 等）时必须给出 `basis`（对比基线），否则删除或降级。

## 对应 JSON（供脚本校验与 result.json 使用）

```json
{"contributions": [
  {"id": "C1",
   "claim": "在[条件]下，本文[做了什么/得到什么]",
   "evidence_loc": "§4.2 / Table 3",
   "evidence_content": "具体数字/结论",
   "scope": "数据集/设置/范围",
   "strength": "fact",
   "status": "verified",
   "basis": "若使用了最高级词，写非空对比基线；否则省略"}
]}
```
