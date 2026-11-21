"""CSV loading and server-side publication rules."""
import csv
from datetime import date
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


def render_card(day, entry, today, year, signup_url="", surprise_mode=False):
    publication = date(year, 12, day)
    reserved = bool(entry and entry.get("name"))
    released = publication <= today
    url = safe_url(entry.get("url", "")) if reserved and released else ""
    state = "published" if url else "reserved" if reserved else "available"
    label = "Unwrapped" if url else "Coming soon" if reserved and not released else "On its way" if reserved else "Open day"
    title = escape(entry.get("title") or "A community story is on its way") if reserved else "Introduce your community"
    if surprise_mode and reserved and not released:
        title = '<span class="surprise-icon" aria-hidden="true">✧</span>A little surprise awaits<span class="surprise-note">Unwrap this community story on December ' + str(day) + ".</span>"
    name = escape(entry["name"]) if reserved else "Share something with the community"
    country = escape(entry.get("country") or "Global community") if reserved else "Your country / region"
    community_name = escape(entry.get("community", "")) if reserved else ""
    community_html = f'<div class="community-name">{community_name}</div>' if community_name else ""
    if url:
        action = f'<a href="{escape(url, quote=True)}" target="_blank" rel="noopener noreferrer">{"Watch video" if entry.get("format") == "video" else "Read story"} <span aria-hidden="true">↗</span></a>'
    elif reserved:
        action = f'<span class="quiet">{"Opens December " + str(day) if not released else "Link coming soon"}</span>'
    elif safe_url(signup_url) and not released:
        action = f'<a href="{escape(signup_url, quote=True)}" target="_blank" rel="noopener noreferrer">Claim this day ↗</a>'
    else:
        action = '<span class="quiet">Ask the organizers in Slack</span>'
    return f'''<article class="day-card {state}"><div class="card-top"><span class="day-number">{day:02}</span><span class="state">{label}</span></div><div class="community"><span class="field-label">COMMUNITY · COUNTRY / REGION</span><div class="country">{country}</div>{community_html}</div><h3>{title}</h3><div class="author"><span class="field-label">{'AUTHOR' if reserved else 'GET INVOLVED'}</span><span class="author-name">{name}</span></div><div class="card-action">{action}</div></article>'''
