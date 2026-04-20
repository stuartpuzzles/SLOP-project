# Gameplan: Private Podcast RSS Feed System

## Goal
Drop an audio episode into `raw_episode/`, run one command, and have it available in iPhone podcast apps via a private RSS feed — all free.

---

## Architecture Overview

```
raw_episode/          ← you drop .mp3 files here
     ↓
publish.py            ← one script to run per episode
     ↓
Internet Archive      ← free, permanent audio hosting (archive.org)
     ↓
rss/feed.xml          ← auto-generated RSS feed file
     ↓
GitHub Pages          ← free hosting for the RSS XML at a stable URL
     ↓
iPhone Podcast App    ← subscribes to that GitHub Pages URL
```

---

## One-Time Setup

### 1. Internet Archive Account
- Create a free account at archive.org
- This will host your audio files for free with no storage limits
- Each upload gets a stable public URL

### 2. GitHub Repo + Pages
- Create a private or public GitHub repo (e.g. `214-private-podcast`)
- Enable GitHub Pages on the `main` branch, `/docs` folder or root
- This gives you a stable URL like `https://yourusername.github.io/214-private-podcast/feed.xml`

### 3. Python Script (`publish.py`)
The script will:
1. Accept an episode file path, title, and description as arguments
2. Upload the audio file to Internet Archive via their S3-like API
3. Get the public audio URL back
4. Append a new `<item>` block to `feed.xml`
5. Commit and push `feed.xml` to GitHub

### 4. Subscribe in Podcast App
- Use the GitHub Pages RSS URL in any podcast app that supports custom RSS feeds
- Good free options: **Overcast**, **Pocket Casts**, **Castro**, or the built-in Apple Podcasts app (supports private feeds via direct RSS URL)

---

## Per-Episode Workflow

```bash
# 1. Drop your .mp3 into raw_episode/
# 2. Run:
python publish.py \
  --file raw_episode/episode_03.mp3 \
  --title "Critique: Lex Fridman interviews Elon Musk" \
  --description "Breaking down the interview technique used in EP #400"
# 3. Done — episode appears in your podcast app within minutes
```

---

## File Structure

```
214_private_podcast/
├── raw_episode/          ← drop new .mp3s here
├── config.json           ← your API keys, podcast name, GitHub URL
├── requirements.txt      ← pip dependencies
├── init_feed.py          ← run once to create feed.xml
├── publish.py            ← run per episode to publish
├── feed.xml              ← auto-managed RSS feed (committed to GitHub)
├── HOW_TO_USE.md         ← full step-by-step instructions
├── gameplan.md
└── initial_idea.md
```

---

## Key Decisions

| Choice | Reason |
|---|---|
| Gemini 1.5 Flash (free tier) | Supports audio input natively; 1,500 req/day free; generates title + description from audio content |
| Internet Archive for audio | Free, unlimited, permanent, no account throttling |
| GitHub Pages for RSS | Free, stable URL, version-controlled feed history |
| File naming: `[name]_[num]_[date].mp3` | Sortable, unambiguous, no manual renaming needed |
| Standard RSS 2.0 + iTunes namespace | Compatible with every podcast app on iPhone |

---

## Next Steps (in order)

1. [ ] `pip install -r requirements.txt`
2. [ ] Get Gemini API key from aistudio.google.com → paste into `config.json`
3. [ ] Create archive.org account → run `ia configure`
4. [ ] Create GitHub repo, enable Pages → fill in `config.json`
5. [ ] Run `python init_feed.py` → commit + push
6. [ ] Subscribe to feed URL in Overcast or Apple Podcasts on iPhone
7. [ ] Test: `python publish.py raw_episode/test.mp3`
