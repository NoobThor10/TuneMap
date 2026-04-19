"""
spotify_client.py — Desi Vibes v3
Dual mode: Desi (Indian iTunes IN + Spotify) / English (Spotify global + iTunes US)
Artist autocomplete via iTunes search API (no key needed)
"""

import os, time, random, json, urllib.parse, urllib.request
import spotipy
from spotipy.oauth2 import SpotifyClientCredentials, SpotifyOAuth

SCOPES = "playlist-modify-public playlist-modify-private user-read-private user-read-email"

def _oauth():
    return SpotifyOAuth(
        client_id=os.environ["SPOTIFY_CLIENT_ID"],
        client_secret=os.environ["SPOTIFY_CLIENT_SECRET"],
        redirect_uri=os.environ.get("SPOTIFY_REDIRECT_URI","http://127.0.0.1:5000/callback"),
        scope=SCOPES, cache_handler=spotipy.cache_handler.MemoryCacheHandler(),
    )

def get_auth_url():   return _oauth().get_authorize_url()
def exchange_code(c): return _oauth().get_access_token(c, as_dict=True)

def refresh_if_needed(token_info):
    if time.time() > token_info.get("expires_at",0) - 60:
        token_info = _oauth().refresh_access_token(token_info["refresh_token"])
    return token_info

def get_user(token_info):
    return spotipy.Spotify(auth=token_info["access_token"]).current_user()

def save_playlist(token_info, name, track_uris):
    sp   = spotipy.Spotify(auth=token_info["access_token"])
    user = sp.current_user()
    pl   = sp.user_playlist_create(user["id"], name, public=True, description="Made with Desi Vibes 🎵")
    sp.playlist_add_items(pl["id"], [u for u in track_uris if u][:100])
    return pl["external_urls"]["spotify"]

def _cc():
    cid, sec = os.environ.get("SPOTIFY_CLIENT_ID"), os.environ.get("SPOTIFY_CLIENT_SECRET")
    if not cid or not sec: raise RuntimeError("Missing Spotify credentials.")
    return spotipy.Spotify(auth_manager=SpotifyClientCredentials(client_id=cid, client_secret=sec))


# ── Artist autocomplete ────────────────────────────────────────────────────
def artist_autocomplete(query, lang="desi"):
    """Returns list of artist suggestions with name, genre, image."""
    if not query or len(query) < 2:
        return []
    country = "in" if lang == "desi" else "us"
    url = "https://itunes.apple.com/search?" + urllib.parse.urlencode({
        "term": query, "media": "music", "entity": "musicArtist",
        "limit": "8", "country": country,
    })
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "DesiVibes/3.0"})
        with urllib.request.urlopen(req, timeout=5) as resp:
            results = json.loads(resp.read().decode())["results"]
        artists = []
        seen = set()
        for r in results:
            name = r.get("artistName","").strip()
            if name and name not in seen:
                seen.add(name)
                artists.append({
                    "name":  name,
                    "genre": r.get("primaryGenreName",""),
                    "url":   r.get("artistLinkUrl",""),
                    "id":    str(r.get("artistId","")),
                })
        return artists[:6]
    except Exception as e:
        print(f"Artist autocomplete error: {e}")
        return []


# ── iTunes search ──────────────────────────────────────────────────────────
def _itunes_search(query, limit=20, era_hint="any", country="in"):
    url = "https://itunes.apple.com/search?" + urllib.parse.urlencode({
        "term": query, "media": "music", "entity": "song",
        "limit": str(min(limit*2, 50)), "country": country,
    })
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "DesiVibes/3.0"})
        with urllib.request.urlopen(req, timeout=8) as resp:
            results = json.loads(resp.read().decode())["results"]
    except Exception as e:
        print(f"iTunes error [{country}] '{query}': {e}")
        return []

    if era_hint and era_hint != "any":
        ranges = {"2020s":(2020,2026),"2010s":(2010,2019),"2000s":(2000,2009),
                  "90s":(1990,1999),"80s":(1980,1989),"70s":(0,1979)}
        rng = ranges.get(era_hint)
        if rng:
            filtered = [r for r in results
                        if rng[0] <= int((r.get("releaseDate","0")[:4]) or "0") <= rng[1]]
            if filtered: results = filtered

    return [_build_itunes(r) for r in results if r.get("trackName")][:limit]


def _build_itunes(item):
    art = (item.get("artworkUrl100") or "").replace("100x100bb","400x400bb")
    tid = item.get("trackId","")
    q   = urllib.parse.quote(f"{item.get('trackName','')} {item.get('artistName','')}")
    return {
        "spotify_id":      f"itunes_{tid}",
        "spotify_uri":     "",
        "title":           item.get("trackName",""),
        "artist":          item.get("artistName",""),
        "album":           item.get("collectionName",""),
        "album_art":       art,
        "spotify_url":     "",
        "apple_music_url": item.get("trackViewUrl", f"https://music.apple.com/search?term={q}"),
        "preview_url":     item.get("previewUrl",""),
        "duration_ms":     item.get("trackTimeMillis",0),
        "popularity":      0,
        "release_year":    (item.get("releaseDate") or "")[:4] or "—",
        "source":          "itunes",
        "lang":            "desi",
    }


def _build_spotify(item):
    images  = item["album"].get("images",[])
    artists = ", ".join(a["name"] for a in item.get("artists",[]))
    q       = urllib.parse.quote(f"{item['name']} {artists.split(',')[0]}")
    return {
        "spotify_id":      item["id"],
        "spotify_uri":     item["uri"],
        "title":           item["name"],
        "artist":          artists,
        "album":           item["album"]["name"],
        "album_art":       images[0]["url"] if images else None,
        "spotify_url":     item["external_urls"].get("spotify",""),
        "apple_music_url": f"https://music.apple.com/search?term={q}",
        "preview_url":     item.get("preview_url"),
        "duration_ms":     item.get("duration_ms",0),
        "popularity":      item.get("popularity",0),
        "release_year":    (item["album"].get("release_date") or "")[:4] or "—",
        "source":          "spotify",
        "lang":            "english",
    }


# ── Main recommendation engine ────────────────────────────────────────────
def get_recommendations(params, limit=12):
    artist   = params.get("artist")
    era_hint = params.get("era_hint","any")
    lang     = params.get("lang","desi")

    # Artist mode: search for specific artist
    if artist:
        queries = [f"{artist} songs", f"{artist} hits", f"{artist} best", f"{artist}"]
        params["search_queries"] = queries

    queries  = params.get("search_queries", ["popular music"])
    tracks   = []
    seen     = set()

    # Try Spotify first
    if os.environ.get("SPOTIFY_CLIENT_ID") and os.environ.get("SPOTIFY_CLIENT_SECRET"):
        try:
            tracks, seen = _spotify_search(queries, min(limit, 20), seen)
        except Exception as e:
            print(f"Spotify failed: {e}")

    # Fill with iTunes (country = IN for desi, US for english)
    if len(tracks) < limit:
        country = "in" if lang == "desi" else "us"
        needed  = limit - len(tracks)
        for q in queries:
            if needed <= 0: break
            batch = _itunes_search(q, limit=needed*2, era_hint=era_hint, country=country)
            # Also try other country as backup
            if len(batch) < 3:
                alt = "us" if country == "in" else "in"
                batch += _itunes_search(q, limit=needed, era_hint=era_hint, country=alt)
            for t in batch:
                if t["spotify_id"] not in seen:
                    seen.add(t["spotify_id"])
                    tracks.append(t)
                    needed -= 1
                if needed <= 0: break

    if not tracks:
        raise RuntimeError("No tracks found. Check your internet connection.")

    random.shuffle(tracks)
    return tracks[:limit]


def _spotify_search(queries, limit, seen=None):
    if seen is None: seen = set()
    sp, tracks = _cc(), []
    per = max(6, (limit*2) // max(len(queries),1))
    for q in queries:
        if len(tracks) >= limit: break
        try:
            items = sp.search(q=q, type="track", limit=min(per*2,50)).get("tracks",{}).get("items",[])
            random.shuffle(items)
            for item in items:
                if item["id"] not in seen:
                    seen.add(item["id"])
                    tracks.append(_build_spotify(item))
                if len(tracks) >= limit: break
        except Exception as e:
            print(f"Spotify query failed '{q}': {e}")
    return tracks[:limit], seen


def search_tracks(query, limit=10, lang="desi"):
    try:
        results = _cc().search(q=query, type="track", limit=limit)
        tracks  = [_build_spotify(i) for i in results["tracks"]["items"]]
        if tracks: return tracks
    except Exception as e:
        print(f"Spotify search failed: {e}")
    country = "in" if lang == "desi" else "us"
    return _itunes_search(query, limit=limit, country=country)


def format_duration(ms):
    s = (ms or 0) // 1000
    return f"{s//60}:{s%60:02d}"
