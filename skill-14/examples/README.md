# 示例（skill-14 / Nanopublication）

本目录为**教学示意**，用于演示拆解规则与输出结构，**不是正式测试案例，也不是预先答案**。

| 文件 | 内容 |
|---|---|
| `assertion-examples.md` | 20 条拆解示例：并列/因果/条件/让步/比较/嵌套/指代消解/量化限定，逐条标注示意 |
| `example_output.md` | 最小调用示例的 `result.json` 示意输出（字段结构演示） |

运行自检：

```bash
# 校验示意输出的结构
python3 ../scripts/nanopub_engine.py validate --in example_output.md
```

> `example_output.md` 是 Markdown 展示文件；若要用脚本校验 JSON，请把其中的 JSON 代码块保存为 `result.json` 后运行 `validate --in result.json`。
