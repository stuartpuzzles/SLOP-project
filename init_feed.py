"""
One-time script: generates the initial feed.xml from config.json.
Run this once before your first episode.
"""

import json
from datetime import datetime, timezone
from pathlib import Path

CONFIG_PATH = Path(__file__).parent / "config.json"
FEED_PATH = Path(__file__).parent / "feed.xml"


def main():
    if FEED_PATH.exists():
        print("feed.xml already exists. Delete it first if you want to regenerate.")
        return

    with open(CONFIG_PATH) as f:
        cfg = json.load(f)

    now_rfc = datetime.now(timezone.utc).strftime("%a, %d %b %Y %H:%M:%S +0000")
    feed_url = f"{cfg['github_pages_base_url'].rstrip('/')}/feed.xml"

    xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"
  xmlns:itunes="http://www.itunes.com/dtds/podcast-1.0.dtd"
  xmlns:content="http://purl.org/rss/1.0/modules/content/">
  <channel>
    <title>{cfg['podcast_title']}</title>
    <link>{cfg['github_pages_base_url']}</link>
    <description>{cfg['podcast_description']}</description>
    <language>{cfg['podcast_language']}</language>
    <itunes:author>{cfg['podcast_author']}</itunes:author>
    <itunes:explicit>false</itunes:explicit>
    <itunes:image href="{cfg['podcast_image_url']}"/>
    <atom:link href="{feed_url}" rel="self" type="application/rss+xml"
      xmlns:atom="http://www.w3.org/2005/Atom"/>
    <lastBuildDate>{now_rfc}</lastBuildDate>
    <!-- EPISODES -->
  </channel>
</rss>
"""

    FEED_PATH.write_text(xml, encoding="utf-8")
    print(f"Created feed.xml — commit it and push to GitHub Pages.")


if __name__ == "__main__":
    main()
