"""
database.py  —  SQLite for history + favorites
"""

import json
import os
import sqlite3
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "moodmusic.db")


def init_db():
    with _con() as c:
        c.execute("""CREATE TABLE IF NOT EXISTS history (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            mood        TEXT NOT NULL,
            mood_label  TEXT,
            color_theme TEXT,
            tracks_json TEXT NOT NULL,
            created_at  TEXT NOT NULL
        )""")
        c.execute("""CREATE TABLE IF NOT EXISTS favorites (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            spotify_id  TEXT UNIQUE NOT NULL,
            title       TEXT NOT NULL,
            artist      TEXT NOT NULL,
            album       TEXT,
            album_art   TEXT,
            spotify_url TEXT,
            preview_url TEXT,
            added_at    TEXT NOT NULL
        )""")


def save_history(mood, mood_label, color_theme, tracks):
    with _con() as c:
        c.execute(
            "INSERT INTO history (mood,mood_label,color_theme,tracks_json,created_at) VALUES(?,?,?,?,?)",
            (mood, mood_label, color_theme, json.dumps(tracks[:5]), _now())
        )


def get_history(limit=30):
    with _con() as c:
        rows = c.execute(
            "SELECT id,mood,mood_label,color_theme,tracks_json,created_at FROM history ORDER BY id DESC LIMIT ?",
            (limit,)
        ).fetchall()
    return [{"id": r[0], "mood": r[1], "mood_label": r[2], "color_theme": r[3],
             "tracks": json.loads(r[4]), "created_at": r[5]} for r in rows]


def delete_history(entry_id):
    with _con() as c:
        c.execute("DELETE FROM history WHERE id=?", (entry_id,))


def get_favorites():
    with _con() as c:
        rows = c.execute(
            "SELECT spotify_id,title,artist,album,album_art,spotify_url,preview_url,added_at "
            "FROM favorites ORDER BY added_at DESC"
        ).fetchall()
    return [{"spotify_id": r[0], "title": r[1], "artist": r[2], "album": r[3],
             "album_art": r[4], "spotify_url": r[5], "preview_url": r[6], "added_at": r[7]} for r in rows]


def get_favorite_ids():
    with _con() as c:
        rows = c.execute("SELECT spotify_id FROM favorites").fetchall()
    return {r[0] for r in rows}


def toggle_favorite(track):
    sid = track.get("spotify_id", "")
    if not sid:
        return {"error": "Missing spotify_id"}
    with _con() as c:
        ex = c.execute("SELECT id FROM favorites WHERE spotify_id=?", (sid,)).fetchone()
        if ex:
            c.execute("DELETE FROM favorites WHERE spotify_id=?", (sid,))
            return {"action": "removed", "spotify_id": sid}
        c.execute(
            "INSERT INTO favorites(spotify_id,title,artist,album,album_art,spotify_url,preview_url,added_at) "
            "VALUES(?,?,?,?,?,?,?,?)",
            (sid, track.get("title", ""), track.get("artist", ""), track.get("album", ""),
             track.get("album_art", ""), track.get("spotify_url", ""), track.get("preview_url", ""), _now())
        )
        return {"action": "added", "spotify_id": sid}


def _con():
    return sqlite3.connect(DB_PATH)

def _now():
    return datetime.now().isoformat(timespec="seconds")
