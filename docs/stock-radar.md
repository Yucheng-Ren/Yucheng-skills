# Stock Radar 美股收盘雷达

安装 [stock-radar](../skills/stock-radar/) 后，可以直接问：

- 「今天美股成交量前 20 里，哪些股票放量超过两倍？结合中英文 X 原帖看看大家在讨论什么。」
- 「只看最新收盘的成交量、涨幅和跌幅榜，跳过历史行情和 X。」

## 中英双语 / Chinese and English

每份报告都可用顶部的「中文 / English」切换语言。默认跟随本次提问的主要语言，也可以明确指定。切换语言时保留搜索、排序和展开的股票详情。禁用 JavaScript 的预览仍可切换语言和排序。

- 「找出美股异常放量的股票」默认显示中文。
- “Which US stocks traded at unusually high volume?” opens in English.

命令行可用 `--lang zh` 或 `--lang en` 指定默认语言，优先于 `--prompt`。仅提供 `--prompt` 时，脚本忽略网址、代码片段和股票标签，根据剩余内容是否包含汉字判断。两者都省略时默认中文。

新建 X 样本时请提供双语摘要，例如 `"summary": {"zh": "交易者关注成交量。", "en": "Traders focused on volume."}`。旧文件中的单语摘要按原文显示。

## 配置与运行

需要 Python 3.10+，只用标准库。到 [Alpha Vantage](https://www.alphavantage.co/support/#api-key) 申请密钥，在运行环境的密钥设置中保存为 `ALPHAVANTAGE_API_KEY`。无需 Treg。不要把密钥写入仓库或聊天记录。

从仓库根目录运行，输出目录可自行替换。

```bash
python3 skills/stock-radar/scripts/radar.py --out /tmp/stock-radar
```

生成按行情日期命名的 HTML 和 JSON。网页可离线切换榜单、搜索代码、按列排序。各榜默认按成交股数从高到低排列，点击列名切换排序，再点一次反向。代码从 A 到 Z 起排，数值从大到小起排，缺失值始终置底。禁用脚本时也可按列排序。点击代码查看讨论和 X 搜索入口。脚本负责行情与渲染，X 样本由运行技能的助手检索整理，可搭配 [X Trend](x-trend.md)。单独运行脚本不会抓取 X。按 [输入格式](../skills/stock-radar/SKILL.md) 整理样本后，可复用快照，无需再次请求行情。

```bash
python3 skills/stock-radar/scripts/radar.py --snapshot /tmp/stock-radar/Stock-Radar-YYYY-MM-DD.json --social social.json --out /tmp/stock-radar
```

## 怎么读

- [官方接口](https://www.alphavantage.co/documentation/#top-gainers-losers) 默认提供最近一次日终更新，每榜最多 20 个标的，可能包含 ETF 和低价股。休市或尚未更新时看页面上的数据时间。
- 默认最多请求 21 次。免费额度按账户共享，见[当前限额](https://www.alphavantage.co/support/)。只查榜单用 `--history 0`，一次请求。用 `--history 5` 仅补成交量榜前五名。历史接口报错会停止补充并保留榜单。
- RVOL = 当日成交股数 ÷ 此前 20 个交易日的平均成交股数。未复权，拆股可能影响比较。历史不足或均量为零时显示 —。放量榜只筛选已覆盖标的。
- X 样本数仅统计附有原帖的样本，缺失显示 —。公开分享前请核对行情授权。
