# 🎵 Mood to Music

A Flask web app that turns your mood into a real Spotify playlist using AI.

---

## ✨ Features

| Feature | Details |
|---|---|
| 🤖 AI mood analysis | OpenAI GPT reads your mood → perfect Spotify audio params (keyword fallback included) |
| 🎧 Real Spotify songs | Uses Spotify Recommendations API — real tracks with album art |
| 🔐 Spotify OAuth | Log in and save playlists directly to your Spotify account |
| 🔄 Re-roll | Same mood, fresh songs — no page reload |
| ❤️ Favorites | Heart any track, persisted in SQLite |
| 🕓 History | Browse past searches, replay any mood in one click |
| 🔗 Share link | Copy a URL that encodes your mood |
| 📝 Lyrics | Fetch lyrics for any track (no API key needed) |
| 📊 Visualizer | Animated bar visualizer synced to the 30s preview player |
| 🎨 Dynamic theme | UI accent colour shifts based on detected mood |

---

## 📁 Project Structure

```
mood-to-music/
├── app.py                ← Flask routes + API endpoints
├── mood_analyzer.py      ← Mood → Spotify audio params (OpenAI + keyword fallback)
├── spotify_client.py     ← Spotify recommendations + OAuth + save playlist
├── database.py           ← SQLite: history + favorites
├── lyrics_client.py      ← Lyrics via lyrics.ovh (free, no key needed)
├── requirements.txt      ← Python dependencies
├── .env                  ← Your secret keys (copy from .env.example)
└── templates/
    └── index.html        ← Full frontend UI  ← MUST be in this folder!
```

---

## 🚀 Quick Setup

### 1. Get Spotify credentials

1. Go to [developer.spotify.com/dashboard](https://developer.spotify.com/dashboard)
2. Click **Create app**
3. Set **Redirect URI** to: `http://127.0.0.1:5000/callback`
4. Copy your **Client ID** and **Client Secret**

### 2. Configure `.env`

Copy `.env.example` to `.env` and fill in your values:

```env
SPOTIFY_CLIENT_ID=your_client_id_here
SPOTIFY_CLIENT_SECRET=your_client_secret_here
SPOTIFY_REDIRECT_URI=http://127.0.0.1:5000/callback
OPENAI_API_KEY=optional_if_you_have_one
SECRET_KEY=anyrandomstring123
```

> **OpenAI key is optional** — the app works great without it using keyword-based mood analysis.

### 3. Install & run

```bash
pip install -r requirements.txt
python app.py
```

Open: http://localhost:5000

### 4. Verify setup

Visit http://localhost:5000/api/debug — it will show you whether all keys loaded correctly.

---

## 🔧 Common Errors & Fixes

| Error | Fix |
|---|---|
| `ModuleNotFoundError: flask` | Run `pip install -r requirements.txt` |
| `KeyError: SPOTIFY_CLIENT_ID` | Make sure `.env` exists with your keys |
| `TemplateNotFound: index.html` | `index.html` **must** be inside `templates/` subfolder |
| `Spotify API 401` | Wrong Client ID or Secret in `.env` |
| `Invalid redirect URI` | Add `http://127.0.0.1:5000/callback` in Spotify Dashboard settings |
| No songs loading | Visit `/api/debug` to check env, then check browser console (F12) |

---

## 🐛 Bugs Fixed (v2 → v2.1)

- **Token refresh crash** — `SpotifyOAuth.is_token_expired()` used incorrectly as static method; fixed with direct timestamp check
- **Mood genres ignored** — `get_recommendations()` was hardcoding `seeds = ["pop"]`; now reads from mood analyzer
- **`index.html` location** — must be in `templates/` folder for Flask to find it
- **OpenAI key `"none"` string** — now properly skipped even if set to `"none"` in `.env`
- **Release year** — now extracted from Spotify data and shown on each track card

---

## 📄 License

MIT — free to use, modify, and share.
