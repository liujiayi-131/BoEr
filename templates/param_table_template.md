# 参数溯源表（模板）

正文中出现的每个数值都必须能回溯到下表的一行；表中没有且材料中也找不到的数值不得写入正文。

| # | 参数名 | 取值 | 单位 | 作用对象 | 来源（文件:行） | 来源类型 | 置信度 | 备注 |
|---|--------|------|------|----------|-----------------|----------|--------|------|
| 1 | `optimizer.lr` | 1e-4 | — | AdamW 学习率 | `configs/train.yaml:12` | config | direct | 与 `run.log:89` 冲突，见追问 |
| 2 | `train.batch_size` | 32 | — | 训练批大小 | `configs/train.yaml:15` | config | direct | |
| 3 | `data.max_seq_len` | 512 | token | 输入截断长度 | `src/dataset.py:34` | code | direct | |

**填表规则**

- 五元组（名称/取值/单位/作用对象/来源）缺一不可；单位缺失显式写 `—` 并在 `uncertainty` 登记，不得猜测量纲。
- 来源类型取：`config`（配置文件）/ `log`（日志）/ `code`（代码默认值）/ `paper`（论文正文）/ `author`（作者确认）/ `derived`（推导，需写推导式）。
- 置信度取：`direct`（原文直接给出）/ `derived`（由原文换算）/ `inferred`（推断，需在 `needs_human_confirmation` 登记）。
- 同一参数多处取值冲突：分多行列出，每行写各自来源，在备注标 `conflict`，不擅自取舍。
