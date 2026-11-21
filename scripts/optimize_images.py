"""Create web-sized WebP copies of the illustrations in assets/web/.

Run from the project root: python scripts/optimize_images.py
"""
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "assets" / "images"
DST = ROOT / "assets" / "web"

# name: (max width, crop transparent margins, quality)
JOBS = {
    "winter_village_hero": (1600, False, 80),
    "hero_snowflake_large": (420, True, 85),
    "hero_snowflake_small": (240, True, 85),
    "card_icon_01": (300, True, 85),
    "card_icon_02": (300, True, 85),
    "card_icon_03": (300, True, 85),
    "card_icon_04": (300, True, 85),
    "card_icon_05": (300, True, 85),
    "card_placeholder": (300, True, 85),
    "card_published_badge": (200, True, 85),
    "advent_gift": (300, True, 85),
    "divider_ornament": (1200, True, 85),
    "footer_ornament": (900, True, 85),
}


def main():
    DST.mkdir(exist_ok=True)
    for name, (width, crop, quality) in JOBS.items():
        image = Image.open(SRC / f"{name}.png").convert("RGBA")
        if crop:
            # Ignore faint halo pixels so the crop hugs the visible artwork.
            box = image.getchannel("A").point(lambda v: 255 if v > 24 else 0).getbbox()
            if box:
                image = image.crop(box)
        if image.width > width:
            image = image.resize((width, round(image.height * width / image.width)), Image.LANCZOS)
        target = DST / f"{name}.webp"
        image.save(target, "WEBP", quality=quality, method=6)
        print(f"{name}: {image.size} {target.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
