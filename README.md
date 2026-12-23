# Snowflake community advent calendar

A Christmas-themed advent calendar in English. The content is managed in `data/posts.csv`, and the app focuses solely on introducing each post.

## Run locally

Python 3.12 is recommended.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run streamlit_app.py
```

## Data and modes

- `settings.toml` ships with `sample_data = false`, so the app reads `data/posts.csv`. It contains 25 empty days; fill in `name`, `country`, and the other columns as contributors sign up.
- Set `sample_data = true` to preview the design with fictional data from `data/sample_posts.csv` (15 contributors, 10 empty days). All its URLs are placeholders on example.com.
- With sample data, a `Debug · Preview different dates` section appears at the very bottom of the page. It lets you pick a UTC date and time, e.g. December 10, to see how published cards look. It is never shown when `sample_data = false`.
- Publication is always decided by the server's current UTC time unless the debug preview is used.
- Sample day 16 has no URL registered, so it shows `Link coming soon` from its publication time onward.

## Special double-article days

Add two rows with the same `day` to publish two stories on one date. The day renders as a single card of the normal size with two compact story slots, so the grid layout does not shift. A third row for the same day is rejected, except on day 25. Sample days 5 and 20 show this.

## Grand finale (day 25)

December 25 is shown as a full-width row below days 21-24 and accepts up to three rows, placed side by side (stacked on narrow screens). One or two rows also work.

## Updating the calendar

1. Edit `data/posts.csv` (UTF-8). Use `data/sample_posts.csv` as a reference for the format.
2. Deploy the change. From then on, updating the CSV is all you need to do.

CSV columns:

| Column | Description |
|---|---|
| day | Day of the month, 1 to 25. Up to two rows may share a day (special double-article day), and up to three on day 25 |
| name | Display name. If empty, the day is treated as open |
| country | Country or region |
| community | City or community name (optional), e.g. Boston. May be empty or omitted |
| title | Post title |
| url | Post URL. Can be added later. http/https only |
| format | `blog`, `video` or `slide` |

- The city or community name is shown under the country or region. If it is empty, only the country or region is shown. Several communities from the same country can be featured on different days.
- Name, country or region, and city or community name are shown before publication. The title and URL are unlocked at 10:00 UTC on the scheduled day.
- Set `surprise_mode = false` in `settings.toml` to show titles before publication again. The URL release date does not change.
- If the page is already open, reload it to see newly released links.
- Unreleased URLs are not included in the page HTML.
- CSV files in a public repository are readable by anyone. For production use with unreleased URLs, use a private repository.
- Set the publication date and time of the external blog or video on each publishing platform.
- Do not put private personal information such as email addresses in the CSV.

## Deploy to Streamlit Community Cloud

1. Push the files in this folder to a GitHub repository.
2. Go to https://share.streamlit.io/ and choose `Create app`.
3. Select the repository and branch, and set the entry point to `streamlit_app.py`.
4. Choose Python 3.12 and deploy. Check the sharing settings for viewers, then share the URL on Slack.

Changes pushed to GitHub update the app. No authentication, database, or external API is required.

Official guide: https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy

## Image assets

- The original images are in `assets/images/`, and the WebP versions used by the app are in `assets/web/`. After replacing an original image, run `python scripts/optimize_images.py`.
- Published cards use `card_icon_01` to `card_icon_05` in day order, with the published badge on top. Reserved and open days use `card_placeholder`.
- Each image is embedded in the page once as a CSS variable (see `images.py`).

## Polar bear

On every rerun (first load, switching Cards / List) a polar bear runs along the bottom of the screen. It comes from [streamlit-rerun-bear](https://github.com/gussan-me/streamlit_rerun_bear) (MIT). Remove the `streamlit_rerun_bear()` call in `streamlit_app.py` to turn it off.

## Testing

```bash
python -m unittest discover -s tests
```

- With `sample_data = true`, use the debug preview (UTC) at the bottom of the page. Pick 09:59 and 10:00 on the same day to check the switch to published.
