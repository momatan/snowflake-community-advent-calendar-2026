"""CSV loading and server-side publication rules."""
import csv
from datetime import date, datetime, timezone
from html import escape
from urllib.parse import urlparse


def safe_url(value):
    value = value.strip()
    parsed = urlparse(value)
    return value if parsed.scheme in {"https", "http"} and parsed.netloc else ""


def load_entries(path, year):
    entries = {}
    with open(path, encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source)
        required = {"day", "name", "country", "title", "url", "format"}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError("CSV must include: " + ", ".join(sorted(required)))
        for row in reader:
            day = int(row["day"])
            if not 1 <= day <= 25 or day in entries:
                raise ValueError("Each day must be unique and between 1 and 25.")
            entries[day] = {key: (value or "").strip() for key, value in row.items()}
            entries[day]["date"] = date(year, 12, day)
    return entries


def is_released(day, year, now):
    """Use an aware timestamp so publication is independent of server timezone."""
    if now.tzinfo is None or now.utcoffset() is None:
        raise ValueError("Publication checks require a timezone-aware datetime.")
    return now >= datetime(year, 12, day, 10, tzinfo=timezone.utc)


def render_card(day, entry, now, year, surprise_mode=False):
    reserved = bool(entry and entry.get("name"))
    released = is_released(day, year, now)
    url = safe_url(entry.get("url", "")) if reserved and released else ""
    state = "published" if url else "reserved" if reserved else "available"
    label = "Unwrapped" if url else "Coming soon" if reserved and not released else "On its way" if reserved else "Open day"
    title = escape(entry.get("title") or "A community story is on its way") if reserved else "Introduce your community"
    if surprise_mode and reserved and not released:
        title = '<span class="surprise-icon" aria-hidden="true">✧</span>A little surprise awaits'
    name = escape(entry["name"]) if reserved else "Share something with the community"
    country = escape(entry.get("country") or "Global community") if reserved else "Your country / region"
    community_name = escape(entry.get("community", "")) if reserved else ""
    community_html = f'<div class="community-name">{community_name}</div>' if community_name else ""
    if url:
        action = f'<a href="{escape(url, quote=True)}" target="_blank" rel="noopener noreferrer">{"Watch video" if entry.get("format") == "video" else "Read story"} <span aria-hidden="true">↗</span></a>'
    elif reserved:
        action = f'<span class="quiet">{"Opens December " + str(day) + " at 10:00 UTC" if not released else "Link coming soon"}</span>'
    else:
        action = '<span class="quiet">Coming soon</span>'
    art = f"icon-{(day - 1) % 5 + 1}" if url else "gift" if not reserved else "mystery"
    badge = '<span class="card-badge" aria-hidden="true"></span>' if url else ""
    return f'''<article class="day-card {state}"><div class="card-top"><span class="day-number">{day:02}</span><span class="state">{label}</span></div><div class="card-art art-{art}" aria-hidden="true">{badge}</div><div class="community"><div class="country">{country}</div>{community_html}</div><h3>{title}</h3><div class="author"><span class="field-label">{'AUTHOR' if reserved else 'GET INVOLVED'}</span><span class="author-name">{name}</span></div><div class="card-action">{action}</div></article>'''
