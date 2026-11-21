from datetime import datetime, timezone
from pathlib import Path
import tomllib

import streamlit as st

from calendar_data import load_entries, render_card, safe_url

ROOT = Path(__file__).parent
with (ROOT / "settings.toml").open("rb") as source:
    settings = tomllib.load(source)
YEAR = settings["year"]

st.set_page_config(page_title="Snowflake community advent calendar", page_icon="❄️", layout="wide")
st.html("<style>" + (ROOT / "style.css").read_text() + "</style>")
st.html(f'''<header class="hero"><div class="eyebrow">COMMUNITY MADE · GLOBALLY SHARED</div><div class="hero-star" aria-hidden="true">✧</div><h1>Local communities.<br><em>A world of stories.</em></h1><p>Discover the people bringing Snowflake communities together.<br>25 days of meetups, traditions, and local inspiration from around the world.</p><div class="hero-tag">❄ &nbsp; SNOWFLAKE COMMUNITY ADVENT · {YEAR}</div><svg class="snow-landscape" viewBox="0 0 1200 180" preserveAspectRatio="none" aria-hidden="true"><path fill="#b9d6e5" d="M0 110 Q180 30 360 110 T720 100 T1200 80 V180 H0Z"/><path fill="#e1eff5" d="M0 130 Q300 70 600 135 T1200 105 V180 H0Z"/><g fill="#719aa9"><path d="M60 130h60l-30-65z M130 140h80l-40-90z M1060 125h70l-35-90z M1140 135h50l-25-60z"/></g><path fill="#f1f7fb" d="M0 155 Q250 120 510 157 T1200 145 V180 H0Z"/></svg></header>''')

sample = settings["sample_data"]
today = datetime.now(timezone.utc).date()
if sample:
    with st.expander("Sample calendar · Preview different dates"):
        st.caption("Fictional contributors and example links. This date control is only available with sample data.")
        today = st.date_input("Preview date (UTC)", value=today)

try:
    entries = load_entries(ROOT / ("data/sample_posts.csv" if sample else "data/posts.csv"), YEAR)
except (OSError, ValueError) as exc:
    st.error(f"The calendar could not be loaded: {exc}")
    st.stop()

signup_url = safe_url(settings.get("signup_url", ""))
reserved = sum(bool(entry["name"]) for entry in entries.values())
published = sum(bool(entry["name"] and safe_url(entry["url"]) and entry["date"] <= today) for entry in entries.values())
st.html(f'''<section class="calendar-heading"><div><div class="eyebrow">AROUND THE WORLD, ONE COMMUNITY AT A TIME</div><h2>December {YEAR}</h2></div><div class="calendar-summary">{published} stories unwrapped <span> / </span> {25 - reserved} open days</div></section>''')
st.caption("December 1–25 · Links open at 00:00 UTC on their scheduled day. Refresh to see newly opened stories.")
st.html('<section class="advent-grid" aria-label="December advent calendar">' + "".join(render_card(day, entries.get(day), today, YEAR, signup_url, settings.get("surprise_mode", False)) for day in range(1, 26)) + '</section>')
st.html('''<section class="join"><span aria-hidden="true">✦</span><h2>Make someone’s December.</h2><p>What makes your local Snowflake community special?<br>Share your meetups, community projects, and the people behind them.<br>Pick an open day in our sign-up sheet and tell your story on your own blog or video channel.</p></section>''')
if signup_url:
    st.link_button("Join the calendar ↗", signup_url)
else:
    st.caption("Want to contribute? Ask the organizers in the community Slack for the sign-up sheet.")
st.caption("To change or cancel your day, update the sign-up sheet and let the organizers know in Slack.")
st.html('<footer class="calendar-footer">Made by the community, for the community. <span>Happy sharing & happy holidays. ✧</span><br><small>An independent community initiative. Not an official Snowflake event.</small></footer>')
