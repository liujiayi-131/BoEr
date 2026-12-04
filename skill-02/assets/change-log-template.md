# 逐句修改说明模板（Change Log Template）

> 用途：把每一处修改写成第三方可独立判断“该不该改”的记录。复制以下块，逐条填写；未改动句用 `no_change` 记录。

## 单条修改块

```text
[句 #N / 定位：章节或段落]

原文 (original)：
（原文原句，逐字保留，不省略、不改写）

改后 (revised)：
（仅本句的改后句；未改动处逐字保留）

修改类型 (change_type)：
grammar | syntax | word_choice | punctuation | register | terminology | clarity | no_change

理由 (reason)：
（错在哪、依据哪条规则、为何这样改；引用具体语言事实或规则条目）

证据 (evidence)：
（原文逐字引用或定位，使第三方可回溯核验）

来源核对 (source_check)：
- 数值/单位：不变
- 引用编号/图表指向：不变
- 限定词强度：不变
- 因果/相关、否定范围、条件句、量词：不变
```

## 批量输出建议

- 每条修改一个块，按原文顺序排列。
- `change_log` 用 JSON 数组（字段见 SKILL.md 第 9 节），与可编辑润色稿分开存放。
- 全部改完后，把 `change_log`、`terminology_table`、`source_mapping`、`verification` 汇总进 `result.json`。

## 注意

- 本模板仅规定格式，不含任何正式案例内容；示例数据应标注为“示例”。
- 不新增材料之外的事实、数据、引用或结论。
