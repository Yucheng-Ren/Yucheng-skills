"""Build an offline US market report using Alpha Vantage's end-of-day feed."""
import argparse
import json
import math
import os
import re
import sys
import time
from datetime import datetime
from pathlib import Path
from urllib.parse import urlencode, urlsplit
from urllib.request import urlopen

from sorting import preview
from language import language

BOARDS = ("most_actively_traded", "top_gainers", "top_losers")


def request(function, **params):
    key = os.getenv("ALPHAVANTAGE_API_KEY", "").strip()
    if not key:
        raise ValueError("请设置 ALPHAVANTAGE_API_KEY，或使用 --snapshot")
    query = urlencode(dict(function=function, apikey=key, **params))
    try:
        with urlopen("https://www.alphavantage.co/query?" + query, timeout=20) as response:
            data = json.load(response)
    except (OSError, ValueError):
        raise ValueError("行情请求失败，请检查网络和服务状态") from None
    if not isinstance(data, dict) or any(k in data for k in ("Information", "Note", "Error Message")):
        raise ValueError("接口未返回数据，请检查密钥、权限或调用限额")
    return data


def session(stamp):
    match = re.match(r"^(\d{4}-\d\d-\d\d)(?:[ T]|$)", str(stamp))
    if not match:
        raise ValueError("缺少有效的行情日期")
    return datetime.fromisoformat(match[1]).date().isoformat()


def parse(feed):
    day = session(feed.get("last_updated"))
    boards = {}
    for name in BOARDS:
        rows = []
        if not isinstance(feed.get(name), list) or not feed[name]:
            raise ValueError("缺少榜单 " + name)
        for item in feed[name][:20]:
            ticker = item["ticker"]
            price = float(item["price"])
            change = float(str(item["change_percentage"]).removesuffix("%"))
            volume = int(item["volume"])
            if not ticker or volume < 0 or price < 0 or not all(map(math.isfinite, (price, change))):
                raise ValueError("行情数值无效")
            rows.append(dict(ticker=ticker, price=price, change=change, volume=volume))
        boards[name] = rows
    return dict(day=day, updated=feed["last_updated"], boards=boards, ratios={}, warnings=[])


def relative_volume(series, day, volume):
    # The current session may already be in the history response.
    dates = sorted((d for d in series if session(d) < day), reverse=True)[:20]
    if len(dates) < 20:
        return None
    volumes = [int(series[d]["5. volume"]) for d in dates]
    total = sum(volumes)
    return round(volume * 20 / total, 4) if min(volumes) >= 0 and total else None


def collect(limit):
    report = parse(request("TOP_GAINERS_LOSERS"))
    for row in report["boards"][BOARDS[0]][:limit]:
        symbol = row["ticker"]
        try:
            time.sleep(1)
            history = request("TIME_SERIES_DAILY", symbol=symbol, outputsize="compact")
            ratio = relative_volume(history["Time Series (Daily)"], report["day"], row["volume"])
        except (ValueError, KeyError, TypeError):
            report["warnings"].append(f"{symbol} 历史数据请求异常，已停止后续请求。")
            break
        if ratio is not None:
            report["ratios"][symbol] = ratio
    return report


def render(report, social, output, lang="zh"):
    if social and social["day"] != report["day"]:
        raise ValueError("X 样本与行情日期不一致")
    for item in social.get("items", {}).values():
        for link in item["links"]:
            url = urlsplit(link)
            if url.scheme != "https" or url.netloc not in ("x.com", "www.x.com", "twitter.com") or not re.fullmatch(r"/[\w]+/status/\d+/?", url.path):
                raise ValueError("需要有效的 X 帖子链接")
    if lang not in ("zh", "en"):
        raise ValueError("Invalid language")
    payload = json.dumps(dict(report, social=social), ensure_ascii=False, allow_nan=False)
    template = Path(__file__).with_name("report.html").read_text(encoding="utf-8")
    before, after = template.split("__DATA__")
    before = before.replace("__LANG__", lang).replace("__CHECKED__", "checked" if lang == "en" else "")
    page = before.replace("__PREVIEW__", preview(report, social, lang))
    output.write_text(page + payload.replace("<", r"\u003c") + after, encoding="utf-8")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--lang", choices=("zh", "en"))
    parser.add_argument("--prompt", default="")
    parser.add_argument("--history", type=int, choices=range(21), default=20)
    parser.add_argument("--snapshot", type=Path)
    parser.add_argument("--social", type=Path)
    parser.add_argument("--out", type=Path, default=Path("."))
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    if args.snapshot:
        report = json.loads(args.snapshot.read_text(encoding="utf-8"))
    else:
        report = collect(args.history)
        path = args.out / ("Stock-Radar-" + report["day"] + ".json")
        path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    social = json.loads(args.social.read_text(encoding="utf-8")) if args.social else {}
    output = args.out / ("Stock-Radar-" + session(report["day"]) + ".html")
    render(report, social, output, args.lang or language(args.prompt))
    print(output, *report["warnings"], sep="\n")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, KeyError, TypeError) as error:
        sys.exit(f"Stock Radar: {error}")
