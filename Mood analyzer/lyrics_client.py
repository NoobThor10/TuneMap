"""
lyrics_client.py  —  Free lyrics via lyrics.ovh (no API key needed)
"""

import json
import urllib.parse
import urllib.request


def fetch(artist, title):
    # Clean up artist and title for better match rates
    artist = artist.split(",")[0].split(" feat")[0].split(" ft.")[0].strip()
    title  = title.split("(")[0].strip()

    url = f"https://api.lyrics.ovh/v1/{urllib.parse.quote(artist)}/{urllib.parse.quote(title)}"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "MoodToMusic/2.0"})
        with urllib.request.urlopen(req, timeout=6) as resp:
            data   = json.loads(resp.read().decode("utf-8"))
            lyrics = data.get("lyrics", "").strip()
            if lyrics:
                return {"found": True, "lyrics": lyrics}
            return {"found": False, "error": "Lyrics not found for this track."}
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return {"found": False, "error": "Lyrics not available for this track."}
        return {"found": False, "error": f"HTTP {e.code}"}
    except Exception as e:
        return {"found": False, "error": str(e)}
