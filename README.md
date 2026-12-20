# Yucheng Skills

[中文](#中文) · [English](#english)

## 中文

这里收录了我在工作和生活中使用的 AI 技能。每个技能都可以单独安装，按需选用。

### 技能目录

| 技能 | 用途 | 使用指南 |
| --- | --- | --- |
| [X Trend](skills/x-trend/) | 追踪 X 上的中英文热点，用交互式词云和列表浏览话题 | [示例与数据说明](docs/x-trend.md) |
| [Stock Radar](skills/stock-radar/) | 查看美股成交量和涨跌幅榜，用相对成交量（RVOL）筛选放量股，对照 X 上的讨论 | [示例与数据说明](docs/stock-radar.md) |

### 快速开始

1. 选择一个技能，查看使用指南，确认需要哪些工具、密钥或账号权限。
2. 下载仓库，或运行 `git clone https://github.com/Yucheng-Ren/Yucheng-skills.git`。
3. 在支持自定义技能的客户端中安装对应的 `skills/<技能名>/` 文件夹。保留文件夹内的脚本和资源，以便技能按相对路径加载它们。
4. 在客户端中选中技能，试试下面的提问。

**X Trend**

`@x-trend 过去 24 小时，中文圈和英文圈都在讨论哪些 AI 话题？`

**Stock Radar**

`@stock-radar 最近一个交易日，美股成交量前 20 名里，哪些股票的成交量达到此前 20 日均量的两倍？`

### 仓库结构

- [skills/](skills/) 存放各技能的 `SKILL.md`、脚本和资源。
- [docs/](docs/) 存放各技能的使用指南，包含调用示例、输出说明和已知限制。

### 许可证

[MIT](LICENSE)

---

## English

These are the AI skills I use at work and in everyday life. Each skill can be installed independently.

### Skills

| Skill | What it does | Guide |
| --- | --- | --- |
| [X Trend](skills/x-trend/) | Explore trending topics across Chinese and English posts on X with an interactive word cloud and list. | [Examples and data notes (Chinese)](docs/x-trend.md) |
| [Stock Radar](skills/stock-radar/) | Review US volume leaders, gainers and losers. Use relative volume (RVOL) to spot unusual trading activity and compare it with discussion on X. | [Examples and data notes (Chinese)](docs/stock-radar.md) |

### Quick start

1. Choose a skill and check its guide for required tools, API keys and account permissions.
2. Download the repository or run `git clone https://github.com/Yucheng-Ren/Yucheng-skills.git`.
3. Install the entire `skills/<skill-name>/` folder in a client that supports custom skills. Keep the scripts and assets in place so the skill can load them using relative paths.
4. Select the skill in your client and try one of these prompts.

**X Trend**

`@x-trend Which AI topics have people been discussing in both Chinese and English on X over the past 24 hours?`

**Stock Radar**

`@stock-radar Among the 20 most actively traded US stocks last session, which traded at least twice their average volume over the previous 20 sessions?`

### Repository layout

- [skills/](skills/) contains each skill’s `SKILL.md`, scripts and assets.
- [docs/](docs/) contains guides with example prompts, output descriptions and known limitations.

### License

[MIT](LICENSE)
