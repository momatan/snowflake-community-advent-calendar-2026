"""CSV loading and server-side publication rules."""
import csv
from datetime import date, datetime, timezone
from html import escape
from urllib.parse import urlparse


def safe_url(value):
    value = value.strip()
    parsed = urlparse(value)
    return value if parsed.scheme in {"https", "http"} and parsed.netloc else ""


MAX_PER_DAY = 2
FINAL_DAY = 25
FINAL_DAY_MAX = 3  # the grand finale has a full-width row of its own


def load_entries(path, year):
    """Return {day: [entry, ...]}. A day with several rows is a special multi-article day."""
    entries = {}
    with open(path, encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source)
        required = {"day", "name", "country", "title", "url", "format"}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError("CSV must include: " + ", ".join(sorted(required)))
        for row in reader:
            day = int(row["day"])
            if not 1 <= day <= 25:
                raise ValueError("Each day must be between 1 and 25.")
            limit = FINAL_DAY_MAX if day == FINAL_DAY else MAX_PER_DAY
            if len(entries.get(day, [])) >= limit:
                raise ValueError(f"Day {day} has more than {limit} entries.")
            entry = {key: (value or "").strip() for key, value in row.items()}
            entry["date"] = date(year, 12, day)
            entries.setdefault(day, []).append(entry)
    return entries


def is_released(day, year, now):
    """Use an aware timestamp so publication is independent of server timezone."""
    if now.tzinfo is None or now.utcoffset() is None:
        raise ValueError("Publication checks require a timezone-aware datetime.")
    return now >= datetime(year, 12, day, 10, tzinfo=timezone.utc)


TITLE_LIMIT = 70
DOUBLE_TITLE_LIMIT = 60  # double-article cards have less room per story
ACTION_LABELS = {"video": "Watch video", "slide": "View slides"}
DEFAULT_ACTION_LABEL = "Read story"


def truncate_title(title, limit=TITLE_LIMIT):
    """Shorten to at most `limit` characters (including the ellipsis), preferring a word boundary."""
    if len(title) <= limit:
        return title
    cut = title[: limit - 1]
    head, sep, _ = cut.rpartition(" ")
    if sep and len(head) >= limit // 2:
        cut = head
    return cut.rstrip() + "…"


def _entry_view(day, entry, now, year, surprise_mode, title_limit=TITLE_LIMIT):
    """Compute the display pieces shared by single and double cards."""
    entry = entry or {}
    reserved = bool(entry.get("name") or entry.get("country") or entry.get("community"))
    released = is_released(day, year, now)
    url = safe_url(entry.get("url", "")) if reserved and released else ""
    state = "published" if url else "reserved" if reserved else "available"
    label = "Unwrapped" if url else "Coming soon" if not reserved or not released else "On its way"
    full_title = entry.get("title") or "A community story is on its way"
    short_title = truncate_title(full_title, title_limit)
    title_attr = f' title="{escape(full_title, quote=True)}"' if short_title != full_title else ""
    title = escape(short_title) if reserved else ""
    if not reserved or (surprise_mode and not released):
        title = '<span class="surprise-icon" aria-hidden="true">✧</span>A little surprise awaits'
        title_attr = ""
    if url and not (surprise_mode and not released):
        title = f'<a class="title-link" href="{escape(url, quote=True)}" target="_blank" rel="noopener noreferrer">{title}</a>'
    name = escape(entry["name"]) if reserved else ""
    country = escape(entry.get("country") or "Global community") if reserved else ""
    community_name = escape(entry.get("community", "")) if reserved else ""
    community_html = f'<div class="community-name">{community_name}</div>' if community_name else ""
    if url:
        action = f'<a href="{escape(url, quote=True)}" target="_blank" rel="noopener noreferrer">{ACTION_LABELS.get(entry.get("format", "").lower(), DEFAULT_ACTION_LABEL)} <span aria-hidden="true">↗</span></a>'
    elif reserved:
        action = f'<span class="quiet">{"Opens December " + str(day) + " at 10:00 UTC" if not released else "Link coming soon"}</span>'
    else:
        action = f'<span class="quiet">{"Opens December " + str(day) + " at 10:00 UTC" if not released else "Stay tuned"}</span>'
    community_block = f'<div class="community"><div class="country">{country}</div>{community_html}</div>' if reserved else ""
    author_block = f'<div class="author"><span class="field-label">AUTHOR</span><span class="author-name">{name}</span></div>' if name else ""
    return {"reserved": reserved, "url": url, "state": state, "label": label, "title": title, "title_attr": title_attr,
            "action": action, "community_block": community_block, "author_block": author_block}


def render_card(day, entry, now, year, surprise_mode=False):
    view = _entry_view(day, entry, now, year, surprise_mode)
    url = view["url"]
    art = f"icon-{(day - 1) % 5 + 1}" if url else "mystery"
    badge = '<span class="card-badge" aria-hidden="true"></span>' if url else ""
    return f'''<article class="day-card {view["state"]}"><div class="card-top"><span class="day-number">{day:02}</span><span class="state">{view["label"]}</span></div><div class="card-art art-{art}" aria-hidden="true">{badge}</div>{view["community_block"]}<h3{view["title_attr"]}>{view["title"]}</h3>{view["author_block"]}<div class="card-action">{view["action"]}</div></article>'''


def render_double_card(day, entries, now, year, surprise_mode=False):
    """One grid cell holding two compact stories, so the grid keeps its shape.

    Slots omit the action row: the title is already the link and the 10:00 UTC rule is known, which frees room for larger text.
    """
    views = [_entry_view(day, entry, now, year, surprise_mode, DOUBLE_TITLE_LIMIT) for entry in entries]
    state = "published" if any(v["state"] == "published" for v in views) else "reserved"
    unwrapped = sum(v["state"] == "published" for v in views)
    label = f"{unwrapped}/{len(views)} unwrapped" if unwrapped else "Double day"
    slots = "".join(
        f'''<div class="slot {v["state"]}">{v["community_block"]}<h3{v["title_attr"]}>{v["title"]}</h3>{v["author_block"]}</div>'''
        for v in views
    )
    return f'''<article class="day-card double {state}"><div class="card-top"><span class="day-number">{day:02}</span><span class="state">{label}</span></div><div class="slots">{slots}</div></article>'''


def render_finale(entries, now, year, surprise_mode=False):
    """Full-width December 25: one to three stories side by side."""
    views = [_entry_view(FINAL_DAY, entry, now, year, surprise_mode) for entry in entries or [None]]
    unwrapped = sum(v["state"] == "published" for v in views)
    if unwrapped:
        label = f"{unwrapped}/{len(views)} unwrapped" if len(views) > 1 else "Unwrapped"
    else:
        label = views[0]["label"]
    stories = "".join(
        f'''<div class="finale-story {v["state"]}"><div class="card-art art-{f"icon-{i % 5 + 1}" if v["url"] else "mystery"}" aria-hidden="true"></div>{v["community_block"]}<h3{v["title_attr"]}>{v["title"]}</h3>{v["author_block"]}<div class="card-action">{v["action"]}</div></div>'''
        for i, v in enumerate(views)
    )
    return f'''<article class="finale"><div class="finale-head"><span class="finale-number">{FINAL_DAY}</span><div><div class="eyebrow">CHRISTMAS DAY</div><h2>Grand Finale</h2></div><span class="finale-state">{label}</span></div><div class="finale-stories count-{len(views)}">{stories}</div></article>'''


def render_day(day, entries, now, year, surprise_mode=False):
    """Pick the card layout for a day: the finale on December 25, otherwise the normal or the double card."""
    entries = entries or []
    if day == FINAL_DAY:
        return render_finale(entries, now, year, surprise_mode)
    if len(entries) > 1:
        return render_double_card(day, entries, now, year, surprise_mode)
    return render_card(day, entries[0] if entries else None, now, year, surprise_mode)


def render_grid(year, entries, now, surprise_mode=False):
    """Days 1-20 in the grid, days 21-24 on a row of their own, then the finale."""
    def cards(days):
        return "".join(render_day(day, entries.get(day), now, year, surprise_mode) for day in days)

    return (f'<section class="advent-grid" aria-label="December advent calendar">{cards(range(1, 21))}'
            f'<div class="final-week">{cards(range(21, FINAL_DAY))}</div>{cards([FINAL_DAY])}</section>')


def story_items(day, day_entries, now, year, surprise_mode=False):
    """Compact <li> per story of a day, and whether one of them is published."""
    released = is_released(day, year, now)
    items, published = [], False
    for entry in day_entries:
        if not (entry.get("name") or entry.get("country") or entry.get("community")):
            continue
        url = safe_url(entry.get("url", "")) if released else ""
        published = published or bool(url)
        place = escape(entry.get("community") or entry.get("country") or "Global community")
        region = escape(entry.get("country") or "") if entry.get("community") else ""
        region_html = f'<span class="row-region">{region}</span>' if region else ""
        if surprise_mode and not released:
            title = '<span class="row-surprise" aria-hidden="true">✧</span>A little surprise awaits'
        else:
            title = escape(entry.get("title") or "A community story is on its way")
            if url:
                title = f'<a href="{escape(url, quote=True)}" target="_blank" rel="noopener noreferrer">{title}</a>'
        author = escape(entry.get("name", ""))
        items.append(f'<li class="row-item"><div class="row-place">{place}{region_html}</div><div class="row-title">{title}</div><div class="row-author">{author}</div></li>')
    return items, published


def render_list(year, entries, now, surprise_mode=False):
    """One row per day, stacked vertically; the stories of a day sit side by side in the row."""
    rows = []
    for day in range(1, 26):
        released = is_released(day, year, now)
        items, published = story_items(day, entries.get(day, []), now, year, surprise_mode)
        state = "published" if published else "reserved" if items else "available"
        if items:
            body = f'<ul class="row-stories">{"".join(items)}</ul>'
        else:
            body = f'<div class="row-empty">{"Stay tuned" if released else "Opens 10:00 UTC"}</div>'
        note = "" if released or not items else '<div class="row-note">Opens 10:00 UTC</div>'
        count = f'<span class="row-count">{len(items)} stories</span>' if len(items) > 1 else ""
        art = f"icon-{(day - 1) % 5 + 1}" if published else "mystery"  # same present / unwrapped icons as the cards
        rows.append(f'<div class="day-row {state}"><div class="row-day"><span class="row-num">{day}</span><span class="row-month">Dec</span>{count}{note}<span class="row-art art-{art}" aria-hidden="true"></span></div>{body}</div>')
    return f'<section class="day-rows" aria-label="December {year} stories by day">{"".join(rows)}</section>'
