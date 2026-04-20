# How to Use: Private Podcast System

## What This System Does

1. You drop a raw `.mp3` into `raw_episode/`
2. Run one command
3. It renames the file, generates a title + description using Gemini AI, uploads the audio to Internet Archive, updates your RSS feed, and pushes to GitHub
4. Your iPhone podcast app gets the new episode automatically

---

## One-Time Setup

### Step 1 — Install Python dependencies

```bash
pip install -r requirements.txt
```

### Step 2 — Get a free Gemini API key

1. Go to [aistudio.google.com](https://aistudio.google.com)
2. Sign in with a Google account
3. Click **Get API key** → **Create API key**
4. Copy the key and paste it into `config.json` under `"gemini_api_key"`

> Free tier: 1,500 requests/day, 1M tokens/min — more than enough.

### Step 3 — Set up Internet Archive

1. Create a free account at [archive.org](https://archive.org)
2. In your terminal, run:
   ```bash
   ia configure
   ```
3. Enter your archive.org email and password when prompted
4. That's it — credentials are saved locally

### Step 4 — Set up GitHub repo + Pages

1. Create a new GitHub repository (can be private or public)
2. Clone it into this folder **or** initialize git here:
   ```bash
   git init
   git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO.git
   ```
3. In GitHub repo settings → **Pages** → set source to `main` branch, `/ (root)`
4. Your RSS feed URL will be:
   `https://YOUR_USERNAME.github.io/YOUR_REPO/feed.xml`

### Step 5 — Edit `config.json`

Fill in all fields:

```json
{
  "podcast_name": "interview-critic",
  "podcast_title": "Interview Critic",
  "podcast_author": "Your Name",
  "podcast_description": "A podcast critiquing interviewer techniques.",
  "podcast_image_url": "",
  "podcast_language": "en",
  "gemini_api_key": "AIza...",
  "internet_archive_identifier_prefix": "interview-critic-podcast",
  "github_pages_base_url": "https://YOUR_USERNAME.github.io/YOUR_REPO"
}
```

### Step 6 — Generate the initial RSS feed

Run this **once only**:

```bash
python init_feed.py
```

Then commit and push:

```bash
git add feed.xml config.json
git commit -m "Initial feed setup"
git push -u origin main
```

### Step 7 — Subscribe on iPhone

1. Open **Overcast** (free, recommended) or **Apple Podcasts**
2. Add a podcast by URL
3. Paste your feed URL: `https://YOUR_USERNAME.github.io/YOUR_REPO/feed.xml`
4. Done — new episodes will appear automatically

---

## Per-Episode Workflow

```bash
# 1. Drop your recording into raw_episode/
#    e.g. raw_episode/my_recording.mp3

# 2. Run publish:
python publish.py raw_episode/my_recording.mp3

# 3. That's it. The script will:
#    ✓ Rename: interview-critic_001_20260419.mp3
#    ✓ Generate title + description via Gemini
#    ✓ Upload audio to Internet Archive
#    ✓ Update feed.xml
#    ✓ Push to GitHub Pages
```

The episode appears in your podcast app within a few minutes.

---

## File Naming Convention

Episodes are automatically renamed to:

```
[podcast-name]_[episode-number]_[YYYYMMDD].mp3
```

Example: `interview-critic_003_20260419.mp3`

---

## Troubleshooting

| Problem | Fix |
|---|---|
| Gemini returns bad JSON | Episode gets placeholder title — edit `feed.xml` manually |
| Internet Archive upload fails | Run `ia configure` again to refresh credentials |
| Git push fails | Check your remote is set: `git remote -v` |
| Episode not showing in app | Wait 5–10 min, then refresh the feed URL in your podcast app |

---

## Costs

| Service | Cost |
|---|---|
| Gemini API (1.5 Flash) | Free (1,500 req/day) |
| Internet Archive audio hosting | Free (unlimited) |
| GitHub Pages RSS hosting | Free |
| **Total** | **$0** |
