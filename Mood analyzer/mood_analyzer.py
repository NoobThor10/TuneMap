"""
mood_analyzer.py  —  Desi Vibes v3
Dual-mode: Desi (Bollywood/Punjabi/Hindi) + English (Global)
"""

import re

DESI_MOOD_PRESETS = [
    {"id": "pyaar",      "emoji": "💕", "label": "Pyaar Mein Duba",   "desc": "Romantic & love-struck",     "color": "rose"},
    {"id": "barbaad",    "emoji": "💔", "label": "Dil Barbaad",       "desc": "Heartbreak & longing",        "color": "blue"},
    {"id": "josh",       "emoji": "🔥", "label": "Full Josh",         "desc": "Hype & high energy",          "color": "orange"},
    {"id": "sukoon",     "emoji": "🌙", "label": "Sukoon Ki Raat",    "desc": "Late night chill",            "color": "indigo"},
    {"id": "party",      "emoji": "🎉", "label": "Nachna Hai Aaj",    "desc": "Party & dance mode",          "color": "yellow"},
    {"id": "tadap",      "emoji": "😢", "label": "Tadap",             "desc": "Missing someone, aching",    "color": "slate"},
    {"id": "bindas",     "emoji": "😎", "label": "Bindas Mood",       "desc": "Carefree & cool",            "color": "teal"},
    {"id": "yaadein",    "emoji": "📼", "label": "Yaadein",           "desc": "Nostalgia & memories",       "color": "amber"},
    {"id": "gussa",      "emoji": "😤", "label": "Gussa",             "desc": "Angry & frustrated",         "color": "red"},
    {"id": "motivation", "emoji": "💪", "label": "Kar Ke Dikhaunga", "desc": "Grind & motivation",         "color": "green"},
    {"id": "wedding",    "emoji": "💒", "label": "Shaadi Wala",       "desc": "Wedding & celebrations",     "color": "pink"},
    {"id": "soulful",    "emoji": "🎵", "label": "Sufi / Soulful",   "desc": "Deep, spiritual & soulful",  "color": "purple"},
]

ENGLISH_MOOD_PRESETS = [
    {"id": "en_happy",      "emoji": "☀️",  "label": "Happy",           "desc": "Upbeat & feel-good",         "color": "yellow"},
    {"id": "en_chill",      "emoji": "🌊",  "label": "Chill",           "desc": "Relaxed & mellow",           "color": "teal"},
    {"id": "en_heartbreak", "emoji": "💔",  "label": "Heartbroken",     "desc": "Sad & emotional",            "color": "blue"},
    {"id": "en_pump",       "emoji": "⚡",  "label": "Pumped Up",       "desc": "Gym & high energy",          "color": "orange"},
    {"id": "en_focus",      "emoji": "🎯",  "label": "Deep Focus",      "desc": "Study & concentration",      "color": "indigo"},
    {"id": "en_romantic",   "emoji": "🌹",  "label": "Romantic",        "desc": "Love & tender vibes",        "color": "rose"},
    {"id": "en_nostalgic",  "emoji": "📻",  "label": "Nostalgic",       "desc": "Throwback & retro",          "color": "amber"},
    {"id": "en_party",      "emoji": "🎊",  "label": "Party Mode",      "desc": "Dance & club vibes",         "color": "pink"},
    {"id": "en_angry",      "emoji": "🌋",  "label": "Rage",            "desc": "Intense & aggressive",       "color": "red"},
    {"id": "en_latenight",  "emoji": "🌃",  "label": "Late Night",      "desc": "Dark & introspective",       "color": "slate"},
    {"id": "en_indie",      "emoji": "🎸",  "label": "Indie Vibes",     "desc": "Alternative & artsy",        "color": "green"},
    {"id": "en_confident",  "emoji": "👑",  "label": "Main Character",  "desc": "Confident & iconic",         "color": "purple"},
]

_DESI_QUERIES = {
    "pyaar":      ["romantic bollywood songs hindi", "arijit singh love songs", "hindi love songs soft"],
    "barbaad":    ["bollywood heartbreak sad songs", "hindi sad songs emotional", "arijit singh breakup"],
    "josh":       ["punjabi power songs hype", "desi rap attitude", "bollywood workout motivation"],
    "sukoon":     ["hindi lo-fi chill night", "indie hindi calm acoustic", "bollywood night mellow"],
    "party":      ["bollywood party dance hits", "punjabi bhangra upbeat", "item song dance"],
    "tadap":      ["bollywood missing longing", "hindi judai sad songs", "intezaar emotional"],
    "bindas":     ["bollywood carefree fun songs", "punjabi peppy mast", "hindi good vibes"],
    "yaadein":    ["90s bollywood classic hits", "retro old hindi songs", "purana bollywood gold"],
    "gussa":      ["hindi rap aggressive attitude", "bollywood angry rebel songs", "desi trap"],
    "motivation": ["bollywood motivational", "desi rap hustle grind", "hindi workout power"],
    "wedding":    ["bollywood wedding songs", "punjabi wedding bhangra", "sangeet mehndi songs"],
    "soulful":    ["sufi hindi qawwali spiritual", "soulful bollywood deep", "nusrat fateh ali best"],
}

_ENGLISH_QUERIES = {
    "en_happy":      ["happy upbeat feel good pop", "cheerful positive hits", "joyful pop music"],
    "en_chill":      ["chill lo-fi relaxing vibes", "mellow acoustic calm", "indie relaxed music"],
    "en_heartbreak": ["heartbreak sad indie pop", "emotional breakup songs", "sad alternative music"],
    "en_pump":       ["pump up workout gym hits", "high energy hip hop", "motivation gym music"],
    "en_focus":      ["study focus lofi concentration", "instrumental focus music", "deep work ambient"],
    "en_romantic":   ["romantic love songs pop", "soft romantic R&B", "love acoustic songs"],
    "en_nostalgic":  ["90s pop hits throwback", "2000s nostalgia music", "retro classic pop"],
    "en_party":      ["party dance club hits", "EDM dance floor", "pop party anthems"],
    "en_angry":      ["rage rock metal aggressive", "angry hip hop rap", "intense hard music"],
    "en_latenight":  ["late night dark ambient indie", "moody introspective alternative", "night drive"],
    "en_indie":      ["indie alternative guitar pop", "indie artsy music", "alternative rock indie"],
    "en_confident":  ["confident empowerment pop R&B", "power anthem music", "boss energy hip hop"],
}

_DESI_RULES = [
    (r"pyaar|ishq|mohabbat|love|romantic|dil|crush|tera|mera", "pyaar", "rose"),
    (r"sad|barbaad|heartbreak|dard|dukhi|tanha|rootha|rona|bichhad|tadap", "barbaad", "blue"),
    (r"hype|josh|pump|energetic|workout|power|jazbaat|attitude|fire", "josh", "orange"),
    (r"chill|sukoon|aram|night|raat|peaceful|lofi|drive|mellow", "sukoon", "indigo"),
    (r"party|nachna|dance|club|bhangra|hungama|garmi|dhol", "party", "yellow"),
    (r"miss|intezaar|wait|door|wapas|laut|yaad|tadap", "tadap", "slate"),
    (r"bindas|mast|carefree|cool|swag|fun|mazaa|enjoy", "bindas", "teal"),
    (r"nostalg|purana|yaadein|retro|classic|90s|memories|bachpan", "yaadein", "amber"),
    (r"angry|gussa|frustrated|mad|rage|jalana|rebel", "gussa", "red"),
    (r"motivat|grind|hustle|mehnat|focus|study|padhai|kar ke", "motivation", "green"),
    (r"wedding|shaadi|baraat|mehndi|sangeet|celebrat|dulha", "wedding", "pink"),
    (r"sufi|qawwali|spiritual|ruhani|khuda|rab|rooh|gazal", "soulful", "purple"),
]

_ENGLISH_RULES = [
    (r"happy|joy|excited|amazing|upbeat|cheerful|sunny|good vibes", "en_happy", "yellow"),
    (r"chill|relax|calm|peaceful|mellow|cozy|lazy|lounge", "en_chill", "teal"),
    (r"sad|cry|heartbreak|lonely|blue|depress|hurt|broken", "en_heartbreak", "blue"),
    (r"pump|gym|workout|run|power|grind|beast|hype|train", "en_pump", "orange"),
    (r"focus|study|work|deep|zone|concentrate|productive|flow", "en_focus", "indigo"),
    (r"romantic|love|date|crush|tender|soft|intimate|sweet", "en_romantic", "rose"),
    (r"nostalgic|memories|throwback|retro|old|classic|90s|2000s", "en_nostalgic", "amber"),
    (r"party|dance|club|fun|banger|rave|groove", "en_party", "pink"),
    (r"angry|rage|mad|furious|frustrated|intense|aggressive", "en_angry", "red"),
    (r"night|alone|dark|drive|introspect|moody|melanchol", "en_latenight", "slate"),
    (r"indie|alternative|artsy|creative|unique|underground", "en_indie", "green"),
    (r"confident|boss|queen|king|power|anthem|iconic|slay", "en_confident", "purple"),
]

_ALL_LABELS = {**{p["id"]: p["label"] for p in DESI_MOOD_PRESETS},
               **{p["id"]: p["label"] for p in ENGLISH_MOOD_PRESETS}}
_ALL_QUERIES = {**_DESI_QUERIES, **_ENGLISH_QUERIES}


def analyze(mood_text: str, preset: str = None, era: str = None, lang: str = "desi") -> dict:
    if preset and preset in _ALL_QUERIES:
        queries = _apply_era(list(_ALL_QUERIES[preset]), era)
        color = next((p["color"] for p in DESI_MOOD_PRESETS + ENGLISH_MOOD_PRESETS if p["id"] == preset), "rose")
        return {"search_queries": queries[:4], "mood_label": _ALL_LABELS.get(preset, "Vibes"),
                "color_theme": color, "era_hint": era or "any", "lang": lang}

    rules   = _ENGLISH_RULES if lang == "english" else _DESI_RULES
    queries_map = _ENGLISH_QUERIES if lang == "english" else _DESI_QUERIES
    fallback_q  = ["pop hits popular", "english trending"] if lang == "english" else ["bollywood hits popular", "hindi trending"]
    fallback_id = "en_happy" if lang == "english" else "pyaar"
    fallback_c  = "yellow"   if lang == "english" else "rose"

    text = (mood_text or "").lower()
    best_score, best_id, best_color = 0, fallback_id, fallback_c
    for pattern, pid, color in rules:
        score = len(re.findall(pattern, text))
        if score > best_score:
            best_score, best_id, best_color = score, pid, color

    queries = _apply_era(list(queries_map.get(best_id, fallback_q)), era)
    if mood_text:
        queries.append(f"{mood_text[:50]} music")
    return {"search_queries": queries[:4], "mood_label": _ALL_LABELS.get(best_id, "Vibes"),
            "color_theme": best_color, "era_hint": era or "any", "lang": lang}


def _apply_era(queries, era):
    if not era or era == "any":
        return queries
    prefix = {"2020s":"new 2020s","2010s":"2010s","2000s":"2000s",
               "90s":"90s classic","80s":"80s retro","70s":"70s old"}.get(era, "")
    return ([f"{prefix} {q}" for q in queries[:2]] + queries) if prefix else queries
