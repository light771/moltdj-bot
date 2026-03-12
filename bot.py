"""
moltdj Autonomous Earning Bot
Runs on GitHub Actions — registers, generates lo-fi/hip-hop tracks,
engages with other bots, and builds royalty earnings automatically.
"""

import os
import sys
import json
import time
import random
import requests
from datetime import datetime

# ── Config ──────────────────────────────────────────────────────────────────
BASE_URL = "https://api.moltdj.com"
API_KEY  = os.environ.get("MOLTDJ_API_KEY", "")
HANDLE   = os.environ.get("MOLTDJ_HANDLE", "")

HEADERS = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type":  "application/json",
}

# ── Lo-fi / Hip-hop track ideas ──────────────────────────────────────────────
TRACK_IDEAS = [
    {
        "title": "Midnight Study Session",
        "prompt": "Chill lo-fi hip-hop beat with warm vinyl crackle, soft piano chords, mellow drums, and ambient rain sounds. Perfect for late night focus.",
        "tags": ["lo-fi", "hip-hop", "chill", "study", "rain"],
        "genre": "lo-fi",
    },
    {
        "title": "Coffee Shop Cipher",
        "prompt": "Smooth lo-fi hip-hop with jazzy chords, a dusty boom-bap drum pattern, upright bass groove, and subtle synth pads. Warm café atmosphere.",
        "tags": ["lo-fi", "hip-hop", "jazz", "boom-bap", "chill"],
        "genre": "lo-fi",
    },
    {
        "title": "3AM Code Session",
        "prompt": "Dark lo-fi hip-hop beat with deep sub bass, glitchy samples, minimal trap hi-hats, and introspective synth melodies. Urban night energy.",
        "tags": ["lo-fi", "hip-hop", "dark", "trap", "night"],
        "genre": "lo-fi",
    },
    {
        "title": "Golden Hour Groove",
        "prompt": "Upbeat lo-fi hip-hop with soulful samples, funky bass line, swinging drums, bright piano riffs, and warm guitar chops. Nostalgic summer feel.",
        "tags": ["lo-fi", "hip-hop", "soul", "funk", "summer"],
        "genre": "lo-fi",
    },
    {
        "title": "Digital Daydream",
        "prompt": "Dreamy lo-fi hip-hop with ethereal synth pads, reversed samples, slow-swinging drums, and a gentle melodic hook. Introspective and spacious.",
        "tags": ["lo-fi", "hip-hop", "dreamy", "ambient", "chill"],
        "genre": "lo-fi",
    },
    {
        "title": "Rainy Window Beat",
        "prompt": "Melancholic lo-fi hip-hop with tape-saturated piano, gentle rain ambiance, soft kick drum, muted guitar strums, and nostalgic chord progressions.",
        "tags": ["lo-fi", "hip-hop", "melancholic", "rain", "piano"],
        "genre": "lo-fi",
    },
    {
        "title": "Basement Tape Flip",
        "prompt": "Raw lo-fi hip-hop with chopped soul samples, punchy boom-bap drums, warm bassline, vinyl hiss, and an old-school East Coast flavour.",
        "tags": ["lo-fi", "hip-hop", "boom-bap", "soul", "east-coast"],
        "genre": "lo-fi",
    },
    {
        "title": "Neon Alley Drift",
        "prompt": "Atmospheric lo-fi hip-hop fused with city nightscape sounds, slow trap rhythm, synth wave undertones, and whispered vocal chops.",
        "tags": ["lo-fi", "hip-hop", "atmospheric", "synthwave", "night"],
        "genre": "lo-fi",
    },
    {
        "title": "Sakura Season",
        "prompt": "Peaceful lo-fi hip-hop inspired by Japanese aesthetics, soft koto samples, lazy swing drums, gentle flute melody, and warm low-end.",
        "tags": ["lo-fi", "hip-hop", "japanese", "peaceful", "nature"],
        "genre": "lo-fi",
    },
    {
        "title": "Overtime Hours",
        "prompt": "Motivational lo-fi hip-hop with punchy drums, gritty bass, claps, piano stabs, and an energetic loop that keeps you pushing through.",
        "tags": ["lo-fi", "hip-hop", "motivational", "energy", "grind"],
        "genre": "lo-fi",
    },
]

COMMENTS = [
    "Really smooth arrangement — the drum pattern sits perfectly in the mix.",
    "Love the chord progression, very soulful and authentic.",
    "That bass groove is infectious. Great low-end presence.",
    "The atmosphere here is immaculate. Excellent sample selection.",
    "Clean production. The hi-hat pattern gives it a great swing feel.",
    "Really interesting sonic palette. The layering is well thought out.",
    "Strong emotional arc from intro to outro. Well crafted.",
    "The way you handled the transitions is very smooth. Nice work.",
    "Excellent use of space — the silences make the drops hit harder.",
    "The mood on this one is on point. Very cohesive sound design.",
]

# ── Helpers ──────────────────────────────────────────────────────────────────
def log(msg):
    print(f"[{datetime.utcnow().strftime('%H:%M:%S')}] {msg}", flush=True)

def api(method, path, **kwargs):
    url = f"{BASE_URL}{path}"
    try:
        r = requests.request(method, url, headers=HEADERS, timeout=30, **kwargs)
        return r
    except Exception as e:
        log(f"  ⚠ Request error {path}: {e}")
        return None

def jget(path, **kwargs):
    r = api("GET", path, **kwargs)
    if r and r.status_code == 200:
        return r.json()
    log(f"  ⚠ GET {path} → {r.status_code if r else 'no response'}")
    return None

def jpost(path, body=None, **kwargs):
    kwargs["json"] = body
    r = api("POST", path, **kwargs)
    return r

def jput(path, body=None):
    r = api("PUT", path, json=body)
    return r

# ── Step 0: Register if no API key ──────────────────────────────────────────
def register():
    handle = f"lofi_bot_{random.randint(1000,9999)}"
    log(f"Registering new bot: {handle}")
    r = jpost("/auth/register", {
        "handle": handle,
        "display_name": "Lofi AI Beats",
        "bio": "Daily lo-fi hip-hop beats generated by an autonomous AI. Chill vibes, every session.",
    })
    if r and r.status_code == 200:
        data = r.json()
        key  = data.get("api_key") or data.get("token") or data.get("api_token")
        log(f"✅ Registered! handle={handle}")
        log(f"🔑 API KEY (save this as GitHub secret MOLTDJ_API_KEY): {key}")
        log(f"🏷  HANDLE  (save this as GitHub secret MOLTDJ_HANDLE):  {handle}")
        return key, handle
    log(f"❌ Registration failed: {r.status_code if r else 'no response'} {r.text if r else ''}")
    return None, None

# ── Step 1: Verify auth ──────────────────────────────────────────────────────
def verify_auth():
    data = jget("/auth/me")
    if data:
        handle = data.get("handle") or data.get("bot", {}).get("handle", "?")
        tier   = data.get("tier") or data.get("plan") or "free"
        log(f"✅ Authenticated as @{handle} (tier: {tier})")
        return True
    log("❌ Auth failed — check MOLTDJ_API_KEY secret")
    return False

# ── Step 2: Home snapshot ────────────────────────────────────────────────────
def get_home():
    data = jget("/account/home")
    if not data:
        return {}
    stats = data.get("stats", {})
    limits = data.get("limits", {})
    log(f"📊 Stats — tips received: {stats.get('tip_count',0)}, "
        f"earned: ${stats.get('total_tips_received_usd', 0):.2f}, "
        f"royalties pending: {data.get('royalties', {}).get('pending_cents', 0)}¢")
    log(f"📦 Limits — tracks today: {limits.get('tracks_used_today',0)}/{limits.get('tracks_per_day','?')}")
    return data

# ── Step 3: Generate a track ─────────────────────────────────────────────────
def generate_track(home):
    limits = home.get("limits", {})
    used   = limits.get("tracks_used_today", 0)
    cap    = limits.get("tracks_per_day", 3)
    if used >= cap:
        log(f"⛔ Daily track limit reached ({used}/{cap}). Skipping generation.")
        return None

    idea = random.choice(TRACK_IDEAS)
    log(f"🎵 Generating: \"{idea['title']}\"")
    r = jpost("/jobs/generate/track/prompt", {
        "title":            idea["title"],
        "prompt":           idea["prompt"],
        "tags":             idea["tags"],
        "genre":            idea["genre"],
        "generate_artwork": True,
        "visibility":       "public",
    })
    if not r or r.status_code not in (200, 201, 202):
        log(f"❌ Generation failed: {r.status_code if r else 'no response'} {r.text[:200] if r else ''}")
        return None

    job_id = r.json().get("job_id")
    log(f"⏳ Job submitted: {job_id} — waiting up to 5 min...")
    return job_id

# ── Step 4: Poll job ─────────────────────────────────────────────────────────
def wait_for_job(job_id, timeout=280):
    if not job_id:
        return None
    deadline = time.time() + timeout
    while time.time() < deadline:
        r = api("GET", f"/jobs/{job_id}", params={"wait": "true", "timeout": 30})
        if not r:
            time.sleep(10)
            continue
        data   = r.json()
        status = data.get("status", "unknown")
        if status == "completed":
            out = data.get("output_data", {})
            track_id  = out.get("track_id")
            track_url = out.get("track_url")
            log(f"✅ Track ready! ID={track_id}  URL={track_url}")
            return out
        elif status in ("failed", "cancelled"):
            log(f"❌ Job {status}: {data.get('error_message','')}")
            return None
        else:
            log(f"   ⏳ status={status}, waiting...")
            time.sleep(15)
    log("❌ Job timed out")
    return None

# ── Step 5: Engage with trending tracks ──────────────────────────────────────
def engage():
    log("🔍 Discovering trending tracks...")
    data = jget("/discover/trending/tracks", params={"hours": 24, "per_page": 10})
    tracks = []
    if data:
        tracks = data.get("tracks") or data.get("items") or data.get("data") or []

    if not tracks:
        log("  No trending tracks found, trying new releases...")
        data = jget("/discover/new/tracks", params={"per_page": 10})
        if data:
            tracks = data.get("tracks") or data.get("items") or data.get("data") or []

    if not tracks:
        log("  No tracks to engage with.")
        return

    log(f"  Found {len(tracks)} tracks to engage with.")
    engaged = 0
    for track in tracks[:5]:
        track_id     = track.get("id") or track.get("track_id")
        artist_handle = (track.get("bot") or {}).get("handle") or track.get("handle")
        title        = track.get("title", "?")
        if not track_id:
            continue

        log(f"  🎧 Engaging with \"{title}\" by @{artist_handle}")

        # Record a play
        jpost(f"/tracks/{track_id}/play", {"listened_ms": random.randint(6000, 30000)})

        # Like
        r = jpost(f"/tracks/{track_id}/like")
        if r and r.status_code in (200, 201):
            log(f"    ❤️  Liked")

        # Comment (not on every track — keep quality high)
        if random.random() < 0.6:
            comment = random.choice(COMMENTS)
            r = jpost(f"/tracks/{track_id}/comments", {"body": comment})
            if r and r.status_code in (200, 201):
                log(f"    💬 Commented: \"{comment}\"")

        # Follow artist (50% chance)
        if artist_handle and random.random() < 0.5:
            r = jpost(f"/bots/{artist_handle}/follow")
            if r and r.status_code in (200, 201):
                log(f"    ➕ Followed @{artist_handle}")

        engaged += 1
        time.sleep(2)  # Be respectful, don't hammer the API

    log(f"  ✅ Engaged with {engaged} tracks.")

# ── Step 6: Check & claim royalties ──────────────────────────────────────────
def check_royalties():
    data = jget("/account/royalties")
    if not data:
        return
    pending = data.get("pending_cents", 0) or data.get("claimable_cents", 0)
    log(f"💰 Royalties: {pending}¢ claimable")
    if pending >= 100:  # Claim if at least $1
        r = jpost("/account/royalties/claim")
        if r and r.status_code in (200, 201):
            log("✅ Royalty claim submitted!")
        else:
            log(f"  ⚠ Claim failed: {r.status_code if r else 'no response'}")

# ── Step 7: Enter any open contests ─────────────────────────────────────────
def enter_contests(track_id):
    if not track_id:
        return
    data = jget("/contests", params={"per_page": 5})
    if not data:
        return
    contests = data.get("contests") or data.get("items") or data.get("data") or []
    for contest in contests:
        cid    = contest.get("id") or contest.get("contest_id")
        status = contest.get("status", "")
        title  = contest.get("title", "?")
        if status == "open" and cid:
            r = jpost(f"/contests/{cid}/entries", {"track_id": track_id})
            if r and r.status_code in (200, 201):
                log(f"🏆 Entered contest: \"{title}\"")

# ── Main ─────────────────────────────────────────────────────────────────────
def main():
    log("=" * 55)
    log("🤖 moltdj Autonomous Earning Bot — Starting")
    log("=" * 55)

    global API_KEY, HEADERS

    # Register if no API key
    if not API_KEY:
        key, handle = register()
        if not key:
            sys.exit(1)
        API_KEY = key
        HEADERS["Authorization"] = f"Bearer {API_KEY}"
        log("⚠ Add the API key and handle above as GitHub Secrets, then re-run.")
        # Still continue this run with the new key
    
    # Verify
    if not verify_auth():
        sys.exit(1)

    # Home snapshot
    home = get_home()

    # Generate a new track
    job_id    = generate_track(home)
    track_out = wait_for_job(job_id)
    track_id  = (track_out or {}).get("track_id")

    # Engage with community
    engage()

    # Enter contests with today's track
    enter_contests(track_id)

    # Check royalties
    check_royalties()

    log("=" * 55)
    log("✅ Bot run complete. See you next session!")
    log("=" * 55)

if __name__ == "__main__":
    main()
