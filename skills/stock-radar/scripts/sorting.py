"""Generate offline column controls for HTML previews without JavaScript."""
from html import escape
from language import pair, summary, warning

COLUMNS = dict(ticker="代码", price="股价", change="涨跌幅", volume="成交股数",
               ratio="RVOL", posts="X 样本")


def ordered(rows, key, descending):
    present = [r for r in rows if r.get(key) is not None]
    missing = [r for r in rows if r.get(key) is None]
    return sorted(present, key=lambda r: r[key], reverse=descending) + missing


def sortable(rows, columns, prefix, row_html, lang="zh"):
    """Render each row once. Use raw values, not the formatted display strings."""
    rows = ordered(rows, "volume", True)
    css = [
        ".sr-grid{display:flex;flex-direction:column;position:relative}",
        ".sr-grid>input{position:absolute;width:1px;height:1px;opacity:0}",
        ".sr-head{display:grid;text-align:right;align-items:center}",
        ".sr-head>div:first-child{text-align:left}",
        ".sr-head label{display:block;cursor:pointer;padding:12px 0;white-space:nowrap}",
        ".sr-head label+label{display:none;color:#81e7c6;font-weight:bold}",
    ]
    controls, headers = [], []
    ranks = {id(r): [] for r in rows}
    for key, title in columns.items():
        labels = []
        for desc in (key != "ticker", key == "ticker"):
            name = f"{prefix}-{key}-{'desc' if desc else 'asc'}"
            checked = ' checked' if key == "volume" and desc else ''
            if lang == "en":
                hint = key + (" descending" if desc else " ascending")
            else:
                hint = COLUMNS.get(key, key) + ("降序" if desc else "升序")
            controls.append(f'<input type="radio" name="{prefix}" id="{name}"'
                            f' aria-label="{escape(hint)}"{checked}>')
            for pos, row in enumerate(ordered(rows, key, desc)):
                ranks[id(row)].append(f"--{name}:{pos}")
            target = f"#{name}:checked~.sr-head .{key}"
            css.extend([f"{target} label{{display:none}}",
                        f"{target} .reverse-{name}{{display:block}}",
                        f"#{name}:focus-visible~.sr-head .{key}{{outline:2px solid}}",
                        f"#{name}:checked~.sr-row{{order:var(--{name})}}"])
            opposite = f"{prefix}-{key}-{'asc' if desc else 'desc'}"
            if not labels:
                labels.append(f'<label for="{name}">{title} ↕</label>')
            arrow = "↓" if desc else "↑"
            labels.append(f'<label class="reverse-{name}" for="{opposite}">{title} {arrow}</label>')
        headers.append(f'<div class="{key}">{"".join(labels)}</div>')
    body = "".join(f'<div class="sr-row" style="{";".join(ranks[id(r)])}">'
                   f'{row_html(r)}</div>' for r in rows)
    return (f'<style>{"".join(css)}</style><div class="sr-grid">{"".join(controls)}'
            f'<div class="sr-head">{"".join(headers)}</div>{body}</div>')


def preview(report, social, lang="zh"):
    def row_html(row):
        ticker = row["ticker"]
        values = [ticker, str(row["price"]), f'{row["change"]:+.2f}%',
                  f'{row["volume"]:,}', "—" if row["ratio"] is None else f'{row["ratio"]:.2f}×',
                  "—" if row["posts"] is None else str(row["posts"])]
        cells = "".join(f"<span>{escape(v)}</span>" for v in values)
        item = social.get("items", {}).get(ticker, {})
        links = "".join(f'<a href="{escape(url)}"> {pair("原帖", "Post")} {i}</a>'
                        for i, url in enumerate(item.get("links", []), 1))
        description = summary(item)
        return f'<details><summary>{cells}</summary><p>{description}</p>{links}</details>'

    parts = [f'<small>Alpha Vantage · {escape(report["updated"])} · USD</small>']
    volume = report["boards"]["most_actively_traded"]
    ratios = report["ratios"]
    boards = [volume, report["boards"]["top_gainers"], report["boards"]["top_losers"],
              [r for r in volume if (ratios.get(r["ticker"]) or 0) >= 2]]
    columns = {key: pair(COLUMNS[key], title) for key, title in zip(
        COLUMNS, ("Ticker", "Price", "Change", "Volume", "RVOL", "X posts"))}
    names = [pair("成交量", "Most active"), pair("涨幅", "Gainers"),
             pair("跌幅", "Losers"), pair("放量 ≥2×", "RVOL ≥2×")]
    for i, (name, board) in enumerate(zip(names, boards)):
        rows = []
        for row in board:
            item = social.get("items", {}).get(row["ticker"])
            rows.append(dict(row, ratio=ratios.get(row["ticker"]),
                             posts=len(item["links"]) if item else None))
        grid = sortable(rows, columns, f"board{i}", row_html, lang) if rows else pair("暂无数据", "No data")
        opened = " open" if not i else ""
        parts.append(f'<details{opened}><summary>{name} · {len(rows)}</summary>'
                     f'<section>{grid}</section></details>')
    parts.append(f'<p>{pair("RVOL 覆盖", "RVOL coverage")} {len(ratios)}/{len(volume)} · '
                 f'{warning(" ".join(report["warnings"]))} {escape(social.get("window", ""))}</p>')
    return "".join(parts)
