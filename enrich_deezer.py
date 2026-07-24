#!/usr/bin/env python3
"""Fill artists with empty catalogues from Deezer's public catalogue.

Only exact artist-name matches are accepted. Existing non-empty catalogues are
never replaced, and the JSON file is saved after every successful artist.
"""

import json
import re
import subprocess
import time
import unicodedata
import urllib.parse
from pathlib import Path


OUT = Path(__file__).parent / "data" / "artists.json"
API = "https://api.deezer.com"
FORCED_IDS = {"บิ๊กแอส": 254376}
FALSE_MATCH_IDS = {
    1264367,   # US band The Impossibles
    304159,    # unrelated Nuvo catalogue
    186404737, # unrelated Nuvo namesake
    83321,     # unrelated Pause catalogue
    99170,     # unrelated Paradox catalogue
    97481,     # unrelated Potato catalogue
    8938,      # Italian/Brazilian Lula catalogue
    649519,    # Swedish Singular catalogue
    1448996,   # Korean artist Dept
    12191,     # unrelated Trinity catalogue
}


def norm(value):
    value = unicodedata.normalize("NFKC", value or "").casefold()
    return re.sub(r"[^a-z0-9ก-๙]", "", value).removesuffix("thailand")


def get(url, params=None):
    if params:
        url += "?" + urllib.parse.urlencode(params)
    command = [
        "curl", "-fsS", "--retry", "5", "--retry-all-errors",
        "--connect-timeout", "15", "--max-time", "90", url,
    ]
    result = subprocess.run(command, capture_output=True, text=True)
    if result.returncode:
        raise RuntimeError(result.stderr.strip())
    payload = json.loads(result.stdout)
    if isinstance(payload, dict) and payload.get("error"):
        raise RuntimeError(str(payload["error"]))
    time.sleep(0.18)
    return payload


def all_pages(url, params=None):
    payload = get(url, params)
    rows = list(payload.get("data", []))
    while payload.get("next"):
        payload = get(payload["next"])
        rows.extend(payload.get("data", []))
    return rows


def artist_match(artist):
    if artist["name"] in FORCED_IDS:
        return get(f"{API}/artist/{FORCED_IDS[artist['name']]}")
    names = {norm(artist["name"]), norm(artist.get("name_en"))}
    english = artist.get("name_en") or ""
    short_english = re.sub(r"\s+Thailand\s*$", "", english, flags=re.I)
    queries = list(dict.fromkeys([short_english, english, artist["name"]]))
    candidates = {}
    for query in filter(None, queries):
        for row in all_pages(f"{API}/search/artist", {"q": query, "limit": 25}):
            if row.get("id") not in FALSE_MATCH_IDS and norm(row.get("name")) in names:
                candidates[row["id"]] = row
        if len(candidates) == 1:
            break
    if not candidates:
        return None
    ranked = sorted(candidates.values(), key=lambda row: row.get("nb_fan") or 0, reverse=True)
    if len(ranked) == 1:
        return ranked[0]
    top_fans = ranked[0].get("nb_fan") or 0
    next_fans = ranked[1].get("nb_fan") or 0
    # Generic English names often have many unrelated exact matches. Accept a
    # candidate only when the catalogue's audience signal is overwhelmingly
    # stronger than every namesake.
    if top_fans >= 500 and top_fans >= max(10 * next_fans, next_fans + 500):
        return ranked[0]
    return None


def release_type(row):
    kind = (row.get("record_type") or "").lower()
    if kind == "single":
        return "single"
    if kind == "ep":
        return "ep"
    return "album"


def fetch_catalogue(artist):
    match = artist_match(artist)
    if not match:
        return None
    releases = all_pages(f"{API}/artist/{match['id']}/albums", {"limit": 100})
    albums = []
    songs = []
    seen_songs = set()
    seen_releases = set()
    for row in releases:
        release_id = row.get("id")
        title = (row.get("title") or "").strip()
        if not release_id or not title or release_id in seen_releases:
            continue
        seen_releases.add(release_id)
        kind = release_type(row)
        date = row.get("release_date") or ""
        tracks = []
        for track in all_pages(f"{API}/album/{release_id}/tracks", {"limit": 100}):
            track_title = (track.get("title") or "").strip()
            if not track_title:
                continue
            if kind != "single":
                tracks.append({"title": track_title})
            key = track_title.casefold()
            if key not in seen_songs:
                seen_songs.add(key)
                songs.append(track_title)
        albums.append({
            "title": title,
            "year": int(date[:4]) if date[:4].isdigit() else None,
            "release_type": kind,
            "artwork": row.get("cover_xl") or row.get("cover_big") or row.get("cover_medium"),
            "deezer_album_id": release_id,
            "tracks": tracks,
        })
    albums.sort(key=lambda x: (x["year"] or 9999, x["title"].casefold()))
    if not albums:
        return None
    result = dict(artist)
    result["mbid"] = f"deezer-{match['id']}"
    result["name_en"] = match.get("name") or artist.get("name_en") or artist["name"]
    result["albums"] = albums
    result["songs"] = songs
    return result


def main():
    artists = json.loads(OUT.read_text())
    for artist in artists:
        deezer_id = str(artist.get("mbid", "")).removeprefix("deezer-")
        if deezer_id.isdigit() and int(deezer_id) in FALSE_MATCH_IDS:
            artist["mbid"] = f"thai-manual-{norm(artist['name'])}"
            artist["albums"] = []
            artist["songs"] = []
    OUT.write_text(json.dumps(artists, ensure_ascii=False, indent=2) + "\n")
    targets = [
        a for a in artists
        if not a.get("albums") or a["name"] in FORCED_IDS and a.get("mbid") != f"deezer-{FORCED_IDS[a['name']]}"
    ]
    found = 0
    for index, artist in enumerate(targets, 1):
        try:
            enriched = fetch_catalogue(artist)
            if not enriched:
                print(f"[{index}/{len(targets)}] 未照合 {artist['name']}", flush=True)
                continue
            artists[artists.index(artist)] = enriched
            OUT.write_text(json.dumps(artists, ensure_ascii=False, indent=2) + "\n")
            found += 1
            print(
                f"[{index}/{len(targets)}] {artist['name']}: "
                f"{len(enriched['albums'])}作品 / {len(enriched['songs'])}曲",
                flush=True,
            )
        except Exception as error:
            print(f"[{index}/{len(targets)}] 失敗 {artist['name']}: {error}", flush=True)
    print(f"補完完了: {found}/{len(targets)}組")


if __name__ == "__main__":
    main()
