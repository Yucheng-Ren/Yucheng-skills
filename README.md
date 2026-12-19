# Yucheng Skills

这里收录我在工作和生活中使用的 AI 技能。每个技能都可以单独安装，按需选用。

## 技能目录

| 技能 | 用途 | 使用指南 |
| --- | --- | --- |
| [X Trend](skills/x-trend/) | 追踪中英文 X 热点，生成交互式报告 | [示例与数据说明](docs/x-trend.md) |
| [Stock Radar](skills/stock-radar/) | 查看美股成交量、涨跌幅榜、相对成交量和 X 讨论 | [示例与数据说明](docs/stock-radar.md) |

## 快速开始

1. 从上表选择技能，查看使用指南，确认需要哪些工具或账号权限。
2. 下载仓库，或运行 `git clone https://github.com/Yucheng-Ren/Yucheng-skills.git`。
3. 在支持自定义技能的客户端中安装对应的 `skills/<技能名>/` 文件夹。保留文件夹内的脚本和资源，以便技能按相对路径加载它们。
4. 在客户端选中已安装的技能，参考使用指南中的示例发起任务。

## 仓库结构

- [skills/](skills/) 存放各技能的 `SKILL.md`、脚本和资源。
- [docs/](docs/) 存放按技能命名的使用指南，包含调用示例、输出说明和已知限制。

## 许可证

[MIT](LICENSE)
