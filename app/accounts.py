"""Karry-No-Key accounts, using Supabase (sign-in + a Postgres database with Row Level Security).

How the pieces fit:
- The browser signs people in with Supabase directly (email + password) using the PUBLISHABLE key.
  That key is public by design: on its own it can only do what the Row Level Security rules allow,
  which is reading your own rows.
- The browser then sends its sign-in token to the Karry-No-Key server. The server checks that token
  with Supabase, finds out who you are, and reads or writes YOUR rows using the SECRET key. The secret
  key only lives on the server (.env / Render) and is never sent to the browser.
- Songs and points are only ever written by the server, so nobody can give themselves free points.
"""
import json
import threading
import time
import urllib.error
import urllib.parse
import urllib.request

import intro

WATCH_ID = "karry-no-key-watch"   # there's one watch for now; it can be linked to one account
SONG_POINTS = 100
GAME_POINTS = {"lyric_correct": 10, "lyric_perfect": 50, "intro_fast": 30, "intro_medium": 20, "intro_slow": 10}
GAME_POINTS_PER_HOUR = 600        # per account, so a script can't farm points


class AccountError(Exception):
    pass


def enabled(env):
    return all(env.get(k) for k in ("SUPABASE_URL", "SUPABASE_PUBLISHABLE_KEY", "SUPABASE_SECRET_KEY"))


def public_config(env):
    """What the browser needs to show the sign-in form. Both values are public by design."""
    if not enabled(env):
        return {"enabled": False}
    return {"enabled": True, "url": env["SUPABASE_URL"].rstrip("/"), "publishableKey": env["SUPABASE_PUBLISHABLE_KEY"]}


def _request(url, method="GET", headers=None, body=None, timeout=15):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method, headers=headers or {})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode()
            return json.loads(raw) if raw else None
    except urllib.error.HTTPError as e:
        raise AccountError(f"Supabase said {e.code}: {e.read().decode()[:200]}")


# ---------- who is this? ----------
_user_cache = {}   # token -> (time checked, user)
_cache_lock = threading.Lock()


def user_from_token(env, token):
    """Ask Supabase who owns this sign-in token. Returns {"id", "email"} or None."""
    if not token or not enabled(env):
        return None
    now = time.time()
    with _cache_lock:
        hit = _user_cache.get(token)
        if hit and now - hit[0] < 60:
            return hit[1]
    try:
        u = _request(env["SUPABASE_URL"].rstrip("/") + "/auth/v1/user",
                     headers={"apikey": env["SUPABASE_PUBLISHABLE_KEY"], "Authorization": "Bearer " + token})
    except (AccountError, urllib.error.URLError, TimeoutError):
        return None
    user = {"id": u["id"], "email": u.get("email", "")} if u and u.get("id") else None
    with _cache_lock:
        if len(_user_cache) > 2000:
            _user_cache.clear()
        _user_cache[token] = (now, user)
    return user


# ---------- database (server only, secret key) ----------
def _rest(env, method, table, query="", body=None, prefer=None):
    # New-style secret keys go in the "apikey" header only (they are not JWTs).
    headers = {"apikey": env["SUPABASE_SECRET_KEY"], "Content-Type": "application/json"}
    if prefer:
        headers["Prefer"] = prefer
    url = env["SUPABASE_URL"].rstrip("/") + "/rest/v1/" + table + ("?" + query if query else "")
    return _request(url, method, headers, body)


def _q(**params):
    return urllib.parse.urlencode(params)


def get_profile(env, user_id):
    rows = _rest(env, "GET", "profiles", _q(id="eq." + user_id, select="display_name")) or []
    return rows[0] if rows else {}


def set_display_name(env, user_id, name):
    name = (name or "").strip()[:30]
    _rest(env, "POST", "profiles", "on_conflict=id", {"id": user_id, "display_name": name},
          prefer="resolution=merge-duplicates,return=minimal")
    return name


def add_song(env, user_id, title, artist, spotify_url="", source="web"):
    _rest(env, "POST", "songs", "", {"user_id": user_id, "title": title[:200], "artist": artist[:200],
                                     "spotify_url": spotify_url or None, "source": source}, prefer="return=minimal")
    add_points(env, user_id, SONG_POINTS, "song_" + source)


def list_songs(env, user_id, limit=500):
    return _rest(env, "GET", "songs", _q(user_id="eq." + user_id, select="title,artist,spotify_url,source,created_at",
                                         order="created_at.desc", limit=str(limit))) or []


def add_points(env, user_id, amount, reason):
    _rest(env, "POST", "points", "", {"user_id": user_id, "amount": int(amount), "reason": reason[:40]},
          prefer="return=minimal")


def total_points(env, user_id):
    rows = _rest(env, "GET", "points", _q(user_id="eq." + user_id, select="amount", limit="100000")) or []
    return sum(r["amount"] for r in rows)


def game_points_last_hour(env, user_id):
    since = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() - 3600))
    rows = _rest(env, "GET", "points", _q(user_id="eq." + user_id, created_at="gte." + since,
                                          reason="like.game_*", select="amount")) or []
    return sum(r["amount"] for r in rows)


def award_game_points(env, user_id, kind):
    amount = GAME_POINTS.get(kind)
    if not amount:
        return 0   # not a real game result: no points
    if game_points_last_hour(env, user_id) + amount > GAME_POINTS_PER_HOUR:
        return 0
    add_points(env, user_id, amount, "game_" + kind)
    return amount


def link_watch(env, user_id):
    _rest(env, "POST", "watch_links", "on_conflict=watch", {"watch": WATCH_ID, "user_id": user_id},
          prefer="resolution=merge-duplicates,return=minimal")


def unlink_watch(env, user_id):
    _rest(env, "DELETE", "watch_links", _q(watch="eq." + WATCH_ID, user_id="eq." + user_id), prefer="return=minimal")


def watch_owner(env):
    """The account the watch is linked to, or None."""
    if not enabled(env):
        return None
    try:
        rows = _rest(env, "GET", "watch_links", _q(watch="eq." + WATCH_ID, select="user_id")) or []
    except (AccountError, urllib.error.URLError, TimeoutError):
        return None
    return rows[0]["user_id"] if rows else None


def summary(env, user):
    """Everything the home page shows for a signed-in person: name, points, songs, top song."""
    uid = user["id"]
    songs = list_songs(env, uid)
    counts = {}
    for s in reversed(songs):   # oldest first, so ties go to the song saved first
        key = (s["title"].lower(), s["artist"].lower())
        counts.setdefault(key, {"title": s["title"], "artist": s["artist"], "url": s.get("spotify_url") or "",
                                "image": "", "count": 0})["count"] += 1
    top = max(counts.values(), key=lambda s: s["count"]) if counts else None
    recent = [{"title": s["title"], "artist": s["artist"], "url": s.get("spotify_url") or "", "image": "",
               "source": s["source"]} for s in songs[:3]]
    for s in recent + ([top] if top else []):   # album art from Deezer (cached)
        s["image"] = intro.find_track(s["title"], s["artist"])["cover"]
    return {"ok": True, "signed_in": True, "email": user["email"],
            "name": get_profile(env, uid).get("display_name") or "",
            "points": total_points(env, uid), "song_count": len(songs), "songs": recent, "top_song": top,
            "watch_linked": watch_owner(env) == uid}
