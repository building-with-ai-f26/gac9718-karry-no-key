"""Beat the Intro: hear the first few seconds of a song and pick the right title, fast.

Audio comes from Deezer's free public API (api.deezer.com), which gives an official 30-second preview
clip for most songs, with no key or account needed. We only send the browser the preview link; the
browser plays it straight from Deezer.
"""
import json
import random
import threading
import time
import urllib.error
import urllib.parse
import urllib.request

DEEZER_SEARCH = "https://api.deezer.com/search?"

# Well-known songs to fill the game when someone hasn't sung many songs yet (titles only, no audio).
POPULAR = [
    ("Dancing Queen", "ABBA"), ("Choosin' Texas", "Ella Langley"), ("Espresso", "Sabrina Carpenter"),
    ("Mr. Brightside", "The Killers"), ("Shut Up and Dance", "WALK THE MOON"), ("Levitating", "Dua Lipa"),
    ("Blinding Lights", "The Weeknd"), ("Shake It Off", "Taylor Swift"), ("Uptown Funk", "Mark Ronson"),
    ("Wannabe", "Spice Girls"), ("Africa", "Toto"), ("Valerie", "Amy Winehouse"),
    ("Don't Stop Me Now", "Queen"), ("Flowers", "Miley Cyrus"), ("Good 4 U", "Olivia Rodrigo"),
    ("Man I Need", "Olivia Dean"), ("Sweet Caroline", "Neil Diamond"), ("Bad Guy", "Billie Eilish"),
    ("Murder on the Dancefloor", "Sophie Ellis-Bextor"), ("I Wanna Dance with Somebody", "Whitney Houston"),
]

_preview_cache = {}   # (title, artist) -> (time, preview url or "")
_lock = threading.Lock()


def find_track(title, artist):
    """Deezer's match for a song: {"preview": 30-second clip link or "", "cover": album art link or ""}."""
    key = (title.lower(), artist.lower())
    with _lock:
        hit = _preview_cache.get(key)
    if hit and time.time() - hit[0] < 1800:   # Deezer preview links expire, so don't keep them long
        return hit[1]
    found = {"preview": "", "cover": ""}
    try:
        for q in (f'artist:"{artist}" track:"{title}"', f"{title} {artist}"):   # exact first, then looser
            url = DEEZER_SEARCH + urllib.parse.urlencode({"q": q, "limit": "1"})
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Karry-No-Key"}), timeout=8) as resp:
                data = json.loads(resp.read().decode()).get("data") or []
            if data:
                d = data[0]
                cover = (d.get("album") or {}).get("cover_medium", "")
                found = {"preview": d["preview"] if str(d.get("preview", "")).startswith("https://") else "",
                         "cover": cover if str(cover).startswith("https://") else ""}
                break
    except (urllib.error.URLError, ValueError, TimeoutError, KeyError) as e:
        print("Deezer lookup failed:", e)
        return found
    with _lock:
        if len(_preview_cache) > 2000:
            _preview_cache.clear()
        _preview_cache[key] = (time.time(), found)
    return found


def find_preview(title, artist):
    return find_track(title, artist)["preview"]


def next_round(my_songs, rng=random):
    """my_songs: [(title, artist)] the player has sung. Mixes in popular songs so there are always
    four choices. Returns {"preview", "answer", "choices": [{"title","artist"}...]} or None."""
    seen, pool = set(), []
    for t, a in list(my_songs) + POPULAR:
        k = t.lower()
        if k not in seen:
            seen.add(k); pool.append((t, a))
    mine = [s for s in pool if s in set(my_songs)]
    candidates = mine[:] if len(mine) >= 1 else []
    rng.shuffle(candidates)
    others = [s for s in pool if s not in candidates]
    rng.shuffle(others)
    for title, artist in (candidates + others)[:8]:   # try a few songs until one has a preview
        preview = find_preview(title, artist)
        if preview:
            wrong = [s for s in pool if s[0] != title]
            choices = [(title, artist)] + rng.sample(wrong, 3)
            rng.shuffle(choices)
            return {"preview": preview, "answer": title,
                    "choices": [{"title": t, "artist": a} for t, a in choices]}
    return None
