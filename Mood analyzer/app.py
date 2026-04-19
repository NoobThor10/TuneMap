"""
app.py — Desi Vibes v3
"""
from flask import Flask, render_template, request, jsonify, redirect, session
from dotenv import load_dotenv
import os

import mood_analyzer, spotify_client, lyrics_client, database

load_dotenv()
database.init_db()

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "changeme123")

@app.route("/")
def index(): return render_template("index.html")

@app.route("/api/debug")
def debug():
    return jsonify({
        "SPOTIFY_CLIENT_ID":     "✅" if os.environ.get("SPOTIFY_CLIENT_ID") else "❌ MISSING",
        "SPOTIFY_CLIENT_SECRET": "✅" if os.environ.get("SPOTIFY_CLIENT_SECRET") else "❌ MISSING",
        "SPOTIFY_REDIRECT_URI":  os.environ.get("SPOTIFY_REDIRECT_URI","http://127.0.0.1:5000/callback"),
    })

@app.route("/login")
def login(): return redirect(spotify_client.get_auth_url())

@app.route("/callback")
def callback():
    code = request.args.get("code")
    if not code: return redirect("/")
    try: session["token_info"] = spotify_client.exchange_code(code)
    except Exception as e: print(f"[callback]: {e}")
    return redirect("/")

@app.route("/api/logout", methods=["POST"])
def logout():
    session.clear()
    return jsonify({"ok": True})

@app.route("/api/me")
def me():
    token = session.get("token_info")
    if not token: return jsonify({"logged_in": False})
    try:
        token = spotify_client.refresh_if_needed(token)
        session["token_info"] = token
        user   = spotify_client.get_user(token)
        images = user.get("images") or []
        return jsonify({"logged_in": True, "name": user.get("display_name","User"),
                        "image": images[0]["url"] if images else None})
    except Exception as e:
        print(f"[/api/me]: {e}")
        session.clear()
        return jsonify({"logged_in": False})

@app.route("/api/moods")
def get_moods():
    return jsonify({
        "desi":    mood_analyzer.DESI_MOOD_PRESETS,
        "english": mood_analyzer.ENGLISH_MOOD_PRESETS,
    })

@app.route("/api/artist-suggest")
def artist_suggest():
    q    = request.args.get("q","").strip()
    lang = request.args.get("lang","desi")
    if not q: return jsonify({"artists": []})
    return jsonify({"artists": spotify_client.artist_autocomplete(q, lang=lang)})

@app.route("/api/recommend", methods=["POST"])
def recommend():
    data      = request.get_json(force=True)
    mood_text = (data.get("mood") or "").strip()
    preset    = data.get("preset") or None
    era       = data.get("era","any")
    lang      = data.get("lang","desi")
    artist    = (data.get("artist") or "").strip() or None
    limit     = min(int(data.get("limit",12)), 20)

    if not mood_text and not preset and not artist:
        return jsonify({"error": "Please describe your mood or pick one."}), 400

    params = mood_analyzer.analyze(mood_text, preset=preset, era=era, lang=lang)
    if artist: params["artist"] = artist

    try:
        tracks = spotify_client.get_recommendations(params, limit=limit)
    except RuntimeError as exc:
        return jsonify({"error": str(exc)}), 502
    except Exception as exc:
        return jsonify({"error": f"Could not fetch tracks: {exc}"}), 502

    fav_ids = database.get_favorite_ids()
    for t in tracks:
        t["duration"]    = spotify_client.format_duration(t["duration_ms"])
        t["is_favorite"] = t["spotify_id"] in fav_ids

    save_mood = mood_text or (artist and f"Artist: {artist}") or params["mood_label"]
    database.save_history(save_mood, params["mood_label"], params.get("color_theme","rose"), tracks)

    return jsonify({
        "tracks":      tracks,
        "mood_label":  params["mood_label"],
        "color_theme": params.get("color_theme","rose"),
        "era_hint":    params.get("era_hint","any"),
        "artist_mode": artist,
        "lang":        lang,
        "seed_genres": params.get("search_queries",[])[:2],
    })

@app.route("/api/save-playlist", methods=["POST"])
def save_playlist():
    token = session.get("token_info")
    if not token: return jsonify({"error": "Not logged in."}), 401
    data       = request.get_json(force=True)
    name       = (data.get("name") or "Desi Vibes Playlist").strip()
    track_uris = data.get("track_uris",[])
    if not track_uris: return jsonify({"error": "No tracks."}), 400
    try:
        token = spotify_client.refresh_if_needed(token)
        session["token_info"] = token
        url = spotify_client.save_playlist(token, name, track_uris)
        return jsonify({"url": url})
    except Exception as exc:
        return jsonify({"error": str(exc)}), 502

@app.route("/api/lyrics")
def get_lyrics():
    artist = request.args.get("artist","")
    title  = request.args.get("title","")
    if not artist or not title: return jsonify({"found":False,"error":"artist and title required"}),400
    return jsonify(lyrics_client.fetch(artist, title))

@app.route("/api/history")
def history(): return jsonify({"history": database.get_history(limit=30)})

@app.route("/api/history/<int:entry_id>", methods=["DELETE"])
def delete_history(entry_id):
    database.delete_history(entry_id)
    return jsonify({"ok": True})

@app.route("/api/favorites", methods=["GET"])
def get_favorites(): return jsonify({"favorites": database.get_favorites()})

@app.route("/api/favorites", methods=["POST"])
def toggle_favorite():
    return jsonify(database.toggle_favorite(request.get_json(force=True)))

@app.errorhandler(Exception)
def handle_exception(e):
    print(f"ERROR: {type(e).__name__}: {e}")
    return jsonify({"error": "Internal Server Error", "details": str(e)}), 500

if __name__ == "__main__":
    app.run(debug=True, port=5000)
