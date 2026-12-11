#!/usr/bin/env python3
"""Validate YouTube URLs in llist.txt (oEmbed-only, conservative).

Decision rule per unique video id, based solely on YouTube oEmbed:
  200       -> video exists                       -> KEEP
  404       -> video does not exist (deleted/private/invalid) -> REMOVE
  401/403   -> embed-disabled but exists          -> KEEP
  other/network errors after retries              -> KEEP (never delete on doubt)

Lines without an extractable 11-char video id (e.g. watch?v= empty) are removed.
Genre headers, blank lines, and non-YouTube lines are untouched.
"""
import concurrent.futures
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

if len(sys.argv) > 1 and sys.argv[1] in ("-h", "--help"):
    print(__doc__)
    print("Usage: python validate_youtube.py [list_file]   (default: llist.txt)")
    print("Rewrites the file in place with invalid YouTube lines removed.")
    sys.exit(0)

PATH = sys.argv[1] if len(sys.argv) > 1 else "llist.txt"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"

def extract_id(url):
    u = url.strip()
    m = re.search(r"(?:v=|/live/|/shorts/|/embed/)([A-Za-z0-9_-]{11})(?![A-Za-z0-9_-])", u)
    if m:
        return m.group(1)
    m = re.search(r"youtu\.be/([A-Za-z0-9_-]{11})(?![A-Za-z0-9_-])", u)
    if m:
        return m.group(1)
    return None

def is_youtube_url(url):
    try:
        host = urllib.parse.urlparse(url.strip()).netloc.lower()
    except Exception:
        return False
    return host in ("youtube.com", "www.youtube.com", "m.youtube.com",
                    "music.youtube.com", "youtu.be", "www.youtu.be")

def oembed_status(vid, retries=4):
    """Return HTTP status of oEmbed for vid, retrying transient failures."""
    url = "https://www.youtube.com/oembed?url=" + urllib.parse.quote(
        "https://www.youtube.com/watch?v=" + vid, safe="") + "&format=json"
    last = None
    for attempt in range(retries):
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                return r.status
        except urllib.error.HTTPError as e:
            if e.code in (401, 403, 404):
                return e.code
            last = e.code
        except Exception:
            last = None
        time.sleep(1.0 * (attempt + 1))
    return last

def main():
    with open(PATH, "rb") as f:
        raw = f.read()
    text = raw.decode("utf-8-sig", "replace")
    lines = text.splitlines()

    kept_seq = []          # (index, line) always kept
    pending = {}           # index -> vid
    malformed = []         # (index, line)
    ids = set()

    for i, line in enumerate(lines):
        if not line.strip() or "#genre#" in line:
            kept_seq.append((i, line))
            continue
        parts = line.split(",", 1)
        if len(parts) < 2:
            kept_seq.append((i, line))
            continue
        url = parts[1].strip()
        if not is_youtube_url(url):
            kept_seq.append((i, line))
            continue
        vid = extract_id(url)
        if vid is None:
            malformed.append((i, line))
            continue
        ids.add(vid)
        pending[i] = vid

    print(f"Total lines: {len(lines)}  YouTube lines: {len(pending)}  "
          f"unique ids: {len(ids)}  malformed: {len(malformed)}", flush=True)

    results = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
        futs = {ex.submit(oembed_status, v): v for v in ids}
        done = 0
        for fut in concurrent.futures.as_completed(futs):
            vid = futs[fut]
            try:
                results[vid] = fut.result()
            except Exception:
                results[vid] = None
            done += 1
            if done % 50 == 0 or done == len(ids):
                print(f"checked {done}/{len(ids)}", flush=True)

    from collections import Counter
    print("oEmbed status counts:", dict(Counter(results.values())), flush=True)

    invalid_ids = {v for v, s in results.items() if s == 404}
    kept_ids_ambig = sorted(v for v, s in results.items() if s not in (200, 404))
    print(f"Confirmed invalid (404): {len(invalid_ids)} ids", flush=True)
    print(f"Kept (exists 200 or embed-disabled/unknown): {len(ids) - len(invalid_ids)} ids", flush=True)
    if kept_ids_ambig:
        print("Ambiguous kept ids:", ", ".join(kept_ids_ambig), flush=True)

    removed = list(malformed)
    out = []
    kept_idx_set = {i for i, _ in kept_seq}
    for i, line in enumerate(lines):
        if i in kept_idx_set:
            out.append(line)
        elif i in pending:
            if pending[i] in invalid_ids:
                removed.append((i, line))
            else:
                out.append(line)

    with open(PATH, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(out) + "\n")

    print(f"\nKept: {len(out)} lines. Removed: {len(removed)} lines "
          f"({len(malformed)} malformed + {len(removed) - len(malformed)} unavailable).", flush=True)
    print("--- REMOVED ---", flush=True)
    for i, line in sorted(removed):
        tag = "malformed" if (i, line) in malformed else "unavailable"
        print(f"L{i+1} [{tag}] {line}", flush=True)

if __name__ == "__main__":
    main()
