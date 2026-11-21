from datetime import datetime, timezone
from pathlib import Path
import tomllib

import streamlit as st

from calendar_data import is_released, load_entries, render_card, safe_url
from images import image_css

ROOT = Path(__file__).parent
with (ROOT / "settings.toml").open("rb") as source:
    settings = tomllib.load(source)
YEAR = settings["year"]

st.set_page_config(page_title="Snowflake community advent calendar", page_icon="❄️", layout="wide")
st.html("<style>" + image_css() + (ROOT / "style.css").read_text() + "</style>")
st.html(f'''<header class="hero"><div class="eyebrow">COMMUNITY MADE · GLOBALLY SHARED</div><div class="hero-flake hero-flake-large" aria-hidden="true"></div><div class="hero-flake hero-flake-small" aria-hidden="true"></div><h1>Local communities.<br><em>A world of stories.</em></h1><p>Discover the people bringing Snowflake communities together.<br>25 days of meetups, traditions, and local inspiration from around the world.</p><div class="hero-tag">❄ &nbsp; SNOWFLAKE COMMUNITY ADVENT · {YEAR}</div></header>''')

sample = settings["sample_data"]
now = datetime.now(timezone.utc)
calendar_area = st.container()

try:
    entries = load_entries(ROOT / ("data/sample_posts.csv" if sample else "data/posts.csv"), YEAR)
except (OSError, ValueError) as exc:
    st.error(f"The calendar could not be loaded: {exc}")
    st.stop()

def render_calendar(now):
    reserved = sum(bool(entry["name"]) for entry in entries.values())
    published = sum(bool(entry["name"] and safe_url(entry["url"]) and is_released(entry["date"].day, YEAR, now)) for entry in entries.values())
    st.html(f'''<section class="calendar-heading"><div><div class="eyebrow">AROUND THE WORLD, ONE COMMUNITY AT A TIME</div><h2>December {YEAR}</h2></div><div class="calendar-summary">{published} stories unwrapped <span> / </span> {25 - reserved} open days</div></section>''')
    st.caption("December 1–25 · Links open at 10:00 UTC on their scheduled day. Refresh to see newly opened stories.")
    st.html('<div class="ornament-divider" role="presentation"></div>')
    st.html('<section class="advent-grid" aria-label="December advent calendar">' + "".join(render_card(day, entries.get(day), now, YEAR, settings.get("surprise_mode", False)) for day in range(1, 26)) + '</section>')


st.html('<footer class="calendar-footer"><div class="footer-ornament" role="presentation"></div>Made by the community, for the community. <span>Happy sharing & happy holidays. ✧</span><br><small>An independent community initiative. Not an official Snowflake event.</small></footer>')

# Debug-only date preview: shown at the very bottom, and only with sample data.
if sample:
    with st.expander("Debug · Preview different dates"):
        st.caption("Only available while sample_data = true in settings.toml. Never shown in production.")
        preview_date = st.date_input("Preview date (UTC)", value=now.date())
        preview_time = st.time_input("Preview time (UTC)", value=now.time().replace(second=0, microsecond=0))
        now = datetime.combine(preview_date, preview_time, tzinfo=timezone.utc)

with calendar_area:
    render_calendar(now)
