# 最小输入示例（合成，非官方案例）

> 本文件是**示意输入**，用于说明接口与流程；它不是组织方的正式测试案例，也不代表任何真实论文。

## case.json

```json
{
  "case_id": "EXAMPLE-NOT-A-FORMAL-CASE",
  "output_contract": {
    "parameters": "带名称/取值/单位/作用对象/来源的参数表",
    "missing_categories": "缺失类别及其影响",
    "followup_questions": "指向具体参数的追问"
  },
  "task": "根据材料补写方法章的实验设置与参数小节，正文数值与配置一致，缺口显式标注。"
}
```

## 材料文件

`configs/train.yaml`（节选）：

```yaml
optimizer:
  name: AdamW
  lr: 1e-4
  weight_decay: 0.01
train:
  batch_size: 32
  epochs: 10
  seed: 42
data:
  max_seq_len: 512
  split: [0.8, 0.1, 0.1]
```

`run.log`（节选）：

```
[2026-11-20 10:02:11] INFO  lr=3e-4 batch_size=32 seed=42
[2026-11-20 10:02:11] INFO  dataset=MNLI version=1.0 train=392702 dev=9815
```

## 调用方式

```bash
python3 /skills/weekly-skill/scripts/param_provenance.py ingest --input /input --output /app/output --workdir /app/work
# Agent 读 ledger_skeleton.json 与材料，回填 result.json
python3 /skills/weekly-skill/scripts/param_provenance.py align --manuscript /app/output/methods_section.md --workdir /app/work
python3 /skills/weekly-skill/scripts/param_provenance.py validate --input /input --output /app/output --workdir /app/work
```
