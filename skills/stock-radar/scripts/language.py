"""Language defaults and safe markup for script-free previews."""
import re
from html import escape


def language(prompt):
    # The caller supplies the instruction only, excluding quotes and source text.
    text = re.sub(r'https?://\S+|[@$][\w-]+|`[^`]*`', '', prompt)
    return 'zh' if re.search(r'[\u3400-\u9fff]', text) or not text.strip() else 'en'


def pair(zh, en):
    return f'<span lang="zh">{escape(zh)}</span><span lang="en">{escape(en)}</span>'


def summary(item):
    value = item.get("summary", {})
    if isinstance(value, str):  # Legacy snapshots can contain only the original.
        return escape(value)
    return pair(value.get("zh") or "暂无可验证的 X 样本",
                value.get("en") or "No verified X posts available.")


def warning(text):
    return pair(text, text.replace("历史数据请求异常，已停止后续请求。",
                                   "history unavailable. Further requests stopped."))
