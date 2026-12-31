#!/usr/bin/env python3
"""Download city photographs and, optionally, album artwork for private visual reference.
No audio is retrieved. No project files are modified.
"""
import argparse
import hashlib
import json
import time
from pathlib import Path
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent
DATA = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))

def get(url):
    req = Request(url, headers={"User-Agent": "PersonalPortfolioAssetDownloader/1.0 (one-time asset retrieval)"})
    with urlopen(req, timeout=45) as response:
        return response.read()

def save_image(raw, path):
    if raw.startswith(b"\xff\xd8\xff"):
        suffix = ".jpg"
    elif raw.startswith(b"\x89PNG\r\n\x1a\n"):
        suffix = ".png"
    elif raw[:4] == b"RIFF" and raw[8:12] == b"WEBP":
        suffix = ".webp"
    else:
        raise ValueError("Response is not a supported image")
    dest = path.with_suffix(suffix)
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(raw)
    print(f"Saved {dest.relative_to(ROOT)} ({len(raw):,} bytes)")

def city_url(filename):
    name = filename.replace(" ", "_")
    digest = hashlib.md5(name.encode("utf-8")).hexdigest()
    return f"https://upload.wikimedia.org/wikipedia/commons/{digest[0]}/{digest[:2]}/{quote(name)}"

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--album-references", action="store_true",
        help="Also retrieve available Spotify oEmbed cover thumbnails for private review, not publication.")
    args = parser.parse_args()
    failures = []
    for city in DATA["cities"]:
        try:
            save_image(get(city_url(city["file"])), ROOT / "postcards" / city["slug"])
        except Exception as exc:
            failures.append(f'{city["slug"]}: {exc}')
        time.sleep(1)
    if args.album_references:
        for album in DATA["albums"]:
            try:
                album_url = "https://open.spotify.com/album/" + album["spotify_id"]
                metadata = json.loads(get("https://open.spotify.com/oembed?" + urlencode({"url":album_url})))
                thumbnail = metadata.get("thumbnail_url")
                if not thumbnail or not thumbnail.startswith("https://"):
                    raise ValueError("No available cover thumbnail")
                save_image(get(thumbnail), ROOT / "private-album-references" / album["slug"])
            except Exception as exc:
                failures.append(f'{album["slug"]}: {exc}')
            time.sleep(1)
    if failures:
        print("\nSome downloads failed; check SOURCES.md and download these manually:")
        for failure in failures:
            print(" -", failure)
        raise SystemExit(1)
    print("\nDone. Review images and licenses before moving approved assets into your project.")

if __name__ == "__main__":
    main()
