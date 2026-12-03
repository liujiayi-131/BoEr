# 最小输出示例（示意输出，非正式结果）

> 本文件是**示意输出**，用于说明 result.json 与对齐正文的形态；其中的数值来自上面的合成输入，不是任何官方案例的答案，也不冒充评测结果。

## 对齐后的正文片段（`methods_section.md`）

> 我们使用 AdamW 优化器训练，学习率设为 1e-4，权重衰减 0.01，批大小 32，训练 10 个 epoch，随机种子固定为 42。输入序列截断到 512 token。数据集 MNLI（版本 1.0）按 8:1:1 划分为训练/验证/测试集。日志中另记录 lr=3e-4，与配置文件不一致，正文暂按配置值 1e-4 陈述，待作者确认。

## result.json（关键字段）

```json
{
  "case_id": "EXAMPLE-NOT-A-FORMAL-CASE",
  "skill_id": "writing09-parameter-source-provenance",
  "status": "partial",
  "result": {
    "parameters": [
      { "name": "optimizer.lr", "value": 0.0001, "unit": null, "target": "AdamW 学习率",
        "source": "config", "locator": {"file": "configs/train.yaml", "line": 4, "section_id": "optimizer"},
        "quote": "lr: 1e-4", "strength": "direct", "conflict": true },
      { "name": "train.batch_size", "value": 32, "unit": null, "target": "训练批大小",
        "source": "config", "locator": {"file": "configs/train.yaml", "line": 8, "section_id": "train"},
        "quote": "batch_size: 32", "strength": "direct", "conflict": false },
      { "name": "data.max_seq_len", "value": 512, "unit": "token", "target": "输入截断长度",
        "source": "config", "locator": {"file": "configs/train.yaml", "line": 11, "section_id": "data"},
        "quote": "max_seq_len: 512", "strength": "direct", "conflict": false }
    ],
    "missing_categories": [
      { "category": "实验设置", "item": "硬件与软件版本未给出", "impact": "无法核对数值型结果的可复现环境" }
    ],
    "followup_questions": [
      "configs/train.yaml:4 的 lr=1e-4 与 run.log 的 lr=3e-4 冲突，最终训练采用哪个？"
    ]
  },
  "parameters": "<镜像 result.parameters>",
  "missing_categories": "<镜像 result.missing_categories>",
  "followup_questions": "<镜像 result.followup_questions>",
  "evidence": [
    { "claim": "AdamW 学习率为 1e-4", "locator": {"file": "configs/train.yaml", "line": 4, "section_id": "optimizer"},
      "quote": "lr: 1e-4", "source_id": "configs/train.yaml", "strength": "direct" }
  ],
  "sources": [ { "path": "configs/train.yaml", "sha256": "<hash>", "role": "config" } ],
  "uncertainty": [ "优化器学习率单位未在配置中声明，按无量纲记录" ],
  "changes": [ { "before": "原稿 lr=1e-3", "after": "1e-4", "type": "correction", "reason": "与配置一致" } ],
  "needs_human_confirmation": [ "训练最终采用的学习率取值（配置与日志冲突）" ]
}
```
