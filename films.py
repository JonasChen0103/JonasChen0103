"""Put the latest Letterboxd posters into README.md. Run daily by .github/workflows/films.yml."""
import html
import re
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

FEED = "https://letterboxd.com/jonas_chen/rss/"
README = Path(__file__).with_name("README.md")
START, END = "<!-- films:start -->", "<!-- films:end -->"
COUNT = 6
LB = "{https://letterboxd.com}"


def posters(feed: bytes) -> str:
    cells = {}  # keyed by title and year, so a rewatch shows once
    for item in ET.fromstring(feed).iter("item"):
        title, year = item.findtext(LB + "filmTitle"), item.findtext(LB + "filmYear")
        link = item.findtext("link") or ""
        img = re.search(r'<img src="(https://a\.ltrbxd\.com/[^"]+)"', item.findtext("description") or "")
        if not (title and img and link.startswith("https://letterboxd.com/")):
            continue  # lists and entries without a poster
        rating = float(item.findtext(LB + "memberRating") or 0)
        stars = "★" * int(rating) + "½" * (rating % 1 > 0)
        label = html.escape(f"{title} ({year}) {stars}".strip())
        cells.setdefault((title, year), f'<a href="{html.escape(link)}"><img src="{html.escape(img[1])}" width="15.5%" alt="{label}" title="{label}"></a>')
    if len(cells) < COUNT:
        raise SystemExit(f"only {len(cells)} films in the feed, README left as it was")
    return "\n".join(list(cells.values())[:COUNT])


if __name__ == "__main__":
    request = urllib.request.Request(FEED, headers={"User-Agent": "Mozilla/5.0 (profile-readme)"})
    with urllib.request.urlopen(request, timeout=30) as response:
        row = posters(response.read())
    text = README.read_text(encoding="utf-8")
    head, rest = text.split(START)
    tail = rest.split(END)[1]
    README.write_text(f'{head}{START}\n<p align="center">\n{row}\n</p>\n{END}{tail}', encoding="utf-8", newline="\n")
