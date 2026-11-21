"""Embed the web-sized illustrations in the page as CSS custom properties.

st.html cannot reference local files, so each image is inlined once as a data URI
and cards refer to it through a CSS variable instead of repeating the bytes.
"""
import base64
from functools import lru_cache
from pathlib import Path

WEB_DIR = Path(__file__).parent / "assets" / "web"
IMAGES = [
    "winter_village_hero", "hero_snowflake_large", "hero_snowflake_small",
    "card_icon_01", "card_icon_02", "card_icon_03", "card_icon_04", "card_icon_05",
    "card_placeholder", "card_published_badge", "advent_gift",
    "divider_ornament", "footer_ornament",
]


@lru_cache(maxsize=1)
def image_css():
    """Return a :root rule defining --img-<name> for every available image."""
    rules = []
    for name in IMAGES:
        path = WEB_DIR / f"{name}.webp"
        if path.exists():
            encoded = base64.b64encode(path.read_bytes()).decode("ascii")
            rules.append(f'--img-{name.replace("_", "-")}: url("data:image/webp;base64,{encoded}");')
    return ":root{" + "".join(rules) + "}"
