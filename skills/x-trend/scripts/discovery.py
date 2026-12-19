"""Build the script-free X Trend reader from the same ordered topics as the UI."""
from html import escape
from math import isfinite, sqrt
from urllib.parse import urlsplit


def signals(topic):
    """Call only for qualified X topics. Hour counts require matched Latest samples."""
    tags = []
    if topic.get("hot"):
        tags.append("热门")
    now, prior = topic.get("hour"), topic.get("previous")
    if (topic.get("comparable") and type(now) is int and type(prior) is int
            and now >= 3 and now > prior >= 0):
        if prior:
            tags.append("飙升")
        elif topic.get("first_seen_this_hour") and topic.get("hour_authors", 0) >= 2:
            tags.append("新兴")
    if topic.get("active_replies") and topic.get("opposing_sources"):
        tags.append("争议")
    return tags


def reader(topics):
    """Return an HTML fragment. Each row has a brief, links and one shared weight scale."""
    rows = list(topics)
    if not rows:
        return '<p>暂无可核实的话题。</p>'
    weights = [row["weight"] for row in rows]
    if not all(isfinite(w) and w >= 0 for w in weights):
        raise ValueError("Invalid cloud weight")
    low, high = min(weights), max(weights)
    words, cards = [], []
    for i, row in enumerate(rows, 1):
        size = 16 + 16 * sqrt((row["weight"] - low) / (high - low)) if high > low else 19
        label = escape(row["label"])
        words.append(f'<a href="#xt-{i}" style="font-size:{size:.2f}px">{label}</a>')
        links = []
        for name, url in row["links"].items():
            parts = urlsplit(url)
            if parts.scheme != "https" or not parts.hostname or parts.username is not None:
                raise ValueError("Expected HTTPS source")
            links.append(f'<a href="{escape(url)}" target="_blank" rel="noopener noreferrer">'
                         f'{escape(name)}</a>')
        tags = escape(" · ".join(row.get("tags", [])))
        cards.append(f'<article id="xt-{i}"><h3>{i:02}　{escape(row["title"])}</h3>'
                     f'<small>{tags}</small><p>{escape(row["brief"])}</p>'
                     f'{" ".join(links)} <a href="#xt-words">↑ 词云</a></article>')
    return """<style>
#xt-reader{overflow-wrap:anywhere;line-height:1.55}
#xt-reader a{display:inline-block;color:inherit;padding:6px;max-width:100%}
#xt-words{text-align:center}
#xt-words a{font-weight:bold;text-decoration:none}
#xt-reader article{padding:12px 0;border-top:1px solid #8794a966}
#xt-reader article:target{outline:2px solid currentColor}
</style><div id="xt-reader"><nav><a href="#xt-words">词云</a>
<a href="#xt-list">列表</a></nav><div id="xt-words">""" + "".join(words) + (
        '</div><div id="xt-list">' + "".join(cards) + '</div></div>')
