"""Read JSON from stdin. Use exact counts and timezone-aware ISO timestamps."""
import json
import sys
from datetime import datetime, timezone

FIELDS = ('views', 'likes', 'replies', 'reposts')


def time(value):
    dt = datetime.fromisoformat(value.replace('Z', '+00:00'))
    if dt.tzinfo is None:
        raise ValueError('Include timezone offsets')
    return dt.astimezone(timezone.utc).timestamp()


def count(row, key):
    value = row.get(key)
    if value is not None and (type(value) is not int or value < 0):
        raise ValueError('Use nonnegative exact integers or null')
    return value


def interactions(row):
    values = [count(row, k) for k in FIELDS[1:]]
    return sum(values) if None not in values else None


def analyze(data):
    now = time(data['as_of'])
    posts = {}
    for p in data['posts']:
        created, seen = time(p['created']), time(p['seen'])
        if not created <= seen <= now:
            raise ValueError('Expected created <= seen <= as_of')
        if now - created >= 86400:
            continue
        key = str(p['id'])
        if key not in posts or seen > time(posts[key]['seen']):
            posts[key] = p
    rows = list(posts.values())
    n = len(rows)
    totals = {}
    for field in FIELDS:
        values = [count(p, field) for p in rows if p.get(field) is not None]
        totals[field] = dict(total=sum(values) if values else None, covered=len(values))
    rates = {}
    for key, p in posts.items():
        age = now - time(p['created'])
        elapsed = time(p['seen']) - time(p['created'])
        value = interactions(p)
        average = value * 3600 / elapsed if elapsed and value is not None else None
        delta = interval = None
        old = p.get('prior')
        if old and str(old['id']) == key and time(p['created']) <= time(old['seen']) < time(p['seen']):
            previous = interactions(old)
            if value is not None and previous is not None:
                interval = time(p['seen']) - time(old['seen'])
                delta = (value - previous) * 3600 / interval
        followers, views, replies = (count(p, k) for k in ('followers','views','replies'))
        checks = [age <= 7200, None if followers is None else followers > 100000,
                  None if views is None else views > 10000, None if replies is None else replies < 100]
        status = 'excluded' if False in checks else 'unknown' if None in checks else 'eligible'
        rates[key] = dict(screen=status, age_seconds=age, average_per_hour=average,
                          measured_per_hour=delta, interval_seconds=interval)
    previous = count(data, 'comparable_prior_24h')
    return dict(sample=n, last_hour=sum(now-time(p['created']) < 3600 for p in rows),
                growth_pct=100*(n-previous)/previous if previous else None,
                language_pct={lang:100*sum(p.get('lang') == lang for p in rows)/n if n else None
                              for lang in ('en','zh')}, totals=totals, posts=rates)


if __name__ == '__main__':
    print(json.dumps(analyze(json.load(sys.stdin)), ensure_ascii=False))
