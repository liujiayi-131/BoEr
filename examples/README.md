# 示例说明

本目录是 Skill 的**最小调用示例**，用于说明输入形态、调用方式与示意输出。

- `example_input.md`：一组合成输入（`case.json` + 配置/日志片段），标注为**示意输入**。
- `example_output.md`：对应的参数表、对齐正文片段与 `result.json` 关键字段，标注为**示意输出**。

两者都**不是**组织方正式测试案例，也不冒充正式答案或评测成绩。正式案例与对照结果由平台在评测时提供。

本地复算（不依赖平台，仅演示接口）：

```bash
cd /skills/weekly-skill
python3 scripts/param_provenance.py --help
python3 -m py_compile scripts/param_provenance.py
```
