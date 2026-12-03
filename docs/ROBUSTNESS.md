# 适用包络与失效模式

## 适用包络（envelope）

- 材料形态：JSON/YAML/TOML/INI/`key=value` 配置、纯文本日志、Python/Shell 代码、Markdown/LaTeX 草稿、带文字层的 PDF。
- 参数形态：标量数值、字符串、布尔、简单列表；`key: value` 或 `key = value` 为主。
- 任务形态：补写方法与实验章节、整理参数表、对齐正文与配置、可复现性核查。

## 失效模式与处置

| 条件 | 症状 | 处置 |
|---|---|---|
| 材料路径缺失 | `ingest` 报 `case.json not found` 或清单为空 | 记 `uncertainty`，`status=partial`，不臆造 |
| 配置损坏 | JSON 解析抛错 | 降级为正则候选，交 Agent/作者复核 |
| 参数无来源 | 候选无定位或原文找不到 | 不写 `parameters`，进 `missing_categories` + 追问 |
| 单位缺失 | 只有数值无量纲 | `unit=null`，记 `uncertainty` |
| 同参数多值冲突 | 配置与日志取值不一致 | 全部保留、`conflict=true`、生成追问 |
| 扫描 PDF 无文字层 | `iter_text_lines` 跳过 | 用 OCR；不可用则 `failed` 说明原因 |
| 输出目录不可写 | 写文件抛 `OSError` | 报错并保留 `/app/work` 中间产物 |
| 正文含非参数数字 | `align` 报告年份/章节号未对齐 | 视为复核项，人工判定，不自动判错 |

## 稳健性设计

- 纯标准库，无第三方依赖与网络，评测环境最小可用。
- 每步先落盘（`inventory/ledger/prose_numbers/verification`），失败可复跑、可诊断。
- `validate` 的检查项独立列出，任一项不过则整体 `passed=false`，`status` 不得为 `success`。
