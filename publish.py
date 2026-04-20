"""
Per-episode publishing script.

Usage:
    python publish.py raw_episode/my_recording.mp3

What it does:
  1. Renames file to [podcast-name]_[episode-number]_[date].mp3
  2. Sends audio to Gemini (free tier) to generate title + description
  3. Uploads audio to Internet Archive (free hosting)
  4. Appends new <item> to feed.xml
  5. Git commits and pushes so GitHub Pages serves the updated feed
"""

import json
import re
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from xml.sax.saxutils import escape

import google.generativeai as genai
import internetarchive as ia

CONFIG_PATH = Path(__file__).parent / "config.json"
FEED_PATH = Path(__file__).parent / "feed.xml"
EPISODES_DIR = Path(__file__).parent / "raw_episode"


def load_config():
    with open(CONFIG_PATH) as f:
        return json.load(f)


def next_episode_number():
    """Count existing <item> blocks in feed.xml to determine next episode number."""
    if not FEED_PATH.exists():
        return 1
    content = FEED_PATH.read_text(encoding="utf-8")
    return content.count("<item>") + 1


def rename_episode(src: Path, podcast_name: str, episode_num: int) -> Path:
    date_str = datetime.now().strftime("%Y%m%d")
    slug = podcast_name.lower().replace(" ", "-")
    new_name = f"{slug}_{episode_num:03d}_{date_str}.mp3"
    dest = src.parent / new_name
    if src != dest:
        shutil.move(str(src), str(dest))
        print(f"Renamed → {new_name}")
    return dest


def generate_metadata(audio_path: Path, api_key: str) -> dict:
    print("Sending audio to Gemini for title + description...")
    genai.configure(api_key=api_key)

    print("  Uploading to Gemini Files API (may take a moment)...")
    audio_file = genai.upload_file(path=str(audio_path), mime_type="audio/mpeg")

    # Wait for file to be ready
    while audio_file.state.name == "PROCESSING":
        time.sleep(3)
        audio_file = genai.get_file(audio_file.name)

    model = genai.GenerativeModel("gemini-1.5-flash")
    prompt = (
        "This is a podcast episode where the host critiques the interviewing techniques "
        "used in another published podcast episode. Listen carefully and return ONLY a "
        "valid JSON object with two fields:\n"
        '  "title": a punchy episode title under 70 characters (include the podcast/guest '
        "being critiqued if mentioned)\n"
        '  "description": 2-3 sentences summarizing which interview is being critiqued '
        "and the main feedback points raised.\n"
        "Return only the raw JSON — no markdown, no extra text."
    )

    response = model.generate_content([audio_file, prompt])
    raw = response.text.strip().strip("```json").strip("```").strip()

    try:
        metadata = json.loads(raw)
    except json.JSONDecodeError:
        print("  Warning: Gemini returned non-JSON. Using fallback metadata.")
        metadata = {
            "title": f"Episode {audio_path.stem}",
            "description": "Auto-generated episode.",
        }

    # Clean up the uploaded file from Gemini
    genai.delete_file(audio_file.name)

    print(f"  Title: {metadata['title']}")
    return metadata


def upload_to_archive(audio_path: Path, cfg: dict, episode_num: int, title: str, description: str) -> str:
    """Upload to Internet Archive and return the public audio URL."""
    date_str = datetime.now().strftime("%Y-%m-%d")
    identifier = f"{cfg['internet_archive_identifier_prefix']}-{episode_num:03d}-{date_str}"

    print(f"Uploading to Internet Archive (identifier: {identifier})...")
    ia.upload(
        identifier,
        files=[str(audio_path)],
        metadata={
            "title": title,
            "description": description,
            "mediatype": "audio",
            "subject": "podcast; interview critique",
            "creator": cfg["podcast_author"],
            "date": date_str,
        },
    )

    audio_url = f"https://archive.org/download/{identifier}/{audio_path.name}"
    print(f"  Available at: {audio_url}")
    return audio_url


def get_audio_duration_seconds(audio_path: Path) -> int:
    """Return duration in seconds using mutagen, or 0 on failure."""
    try:
        from mutagen.mp3 import MP3
        audio = MP3(str(audio_path))
        return int(audio.info.length)
    except Exception:
        return 0


def format_duration(seconds: int) -> str:
    h = seconds // 3600
    m = (seconds % 3600) // 60
    s = seconds % 60
    return f"{h:02d}:{m:02d}:{s:02d}"


def append_episode_to_feed(
    episode_num: int,
    title: str,
    description: str,
    audio_url: str,
    audio_path: Path,
    cfg: dict,
):
    content = FEED_PATH.read_text(encoding="utf-8")
    pub_date = datetime.now(timezone.utc).strftime("%a, %d %b %Y %H:%M:%S +0000")
    file_size = audio_path.stat().st_size
    duration_secs = get_audio_duration_seconds(audio_path)
    duration_str = format_duration(duration_secs)

    item = f"""
    <item>
      <title>{escape(title)}</title>
      <description>{escape(description)}</description>
      <enclosure url="{audio_url}" length="{file_size}" type="audio/mpeg"/>
      <guid isPermaLink="false">{audio_url}</guid>
      <pubDate>{pub_date}</pubDate>
      <itunes:duration>{duration_str}</itunes:duration>
      <itunes:episode>{episode_num}</itunes:episode>
      <itunes:author>{escape(cfg['podcast_author'])}</itunes:author>
    </item>"""

    # Insert before the closing </channel> comment marker or </channel>
    updated = content.replace("    <!-- EPISODES -->", f"    <!-- EPISODES -->{item}", 1)
    if updated == content:
        # Fallback: insert before </channel>
        updated = content.replace("  </channel>", f"{item}\n  </channel>", 1)

    FEED_PATH.write_text(updated, encoding="utf-8")
    print(f"feed.xml updated with episode {episode_num}.")


def git_push():
    print("Committing and pushing feed.xml to GitHub...")
    subprocess.run(["git", "add", "feed.xml"], check=True)
    subprocess.run(
        ["git", "commit", "-m", f"Add episode {datetime.now().strftime('%Y-%m-%d')}"],
        check=True,
    )
    subprocess.run(["git", "push"], check=True)
    print("Done — episode will appear in your podcast app shortly.")


def main():
    if len(sys.argv) < 2:
        print("Usage: python publish.py <path-to-raw-episode.mp3>")
        sys.exit(1)

    raw_path = Path(sys.argv[1])
    if not raw_path.exists():
        print(f"File not found: {raw_path}")
        sys.exit(1)

    cfg = load_config()

    if cfg["gemini_api_key"] == "YOUR_GEMINI_API_KEY_HERE":
        print("ERROR: Set your Gemini API key in config.json first.")
        sys.exit(1)

    episode_num = next_episode_number()
    print(f"\n--- Publishing Episode {episode_num:03d} ---\n")

    audio_path = rename_episode(raw_path, cfg["podcast_name"], episode_num)
    metadata = generate_metadata(audio_path, cfg["gemini_api_key"])
    audio_url = upload_to_archive(audio_path, cfg, episode_num, metadata["title"], metadata["description"])
    append_episode_to_feed(episode_num, metadata["title"], metadata["description"], audio_url, audio_path, cfg)
    git_push()

    print(f"\nEpisode {episode_num:03d} published successfully.")
    print(f"RSS Feed: {cfg['github_pages_base_url'].rstrip('/')}/feed.xml")


if __name__ == "__main__":
    main()
