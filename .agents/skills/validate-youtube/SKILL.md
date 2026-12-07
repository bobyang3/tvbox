---
name: validate-youtube
description: Validate YouTube URLs in a TVBox line list (name,url per line) and remove lines whose video is deleted, private, or malformed. Uses YouTube oEmbed only — keeps embed-disabled and ambiguous entries instead of deleting on doubt. Use when asked to validate, check, or clean dead YouTube links in llist.txt or similar channel lists.
---

# Validate YouTube URLs

Use this skill whenever the user wants to check YouTube links in a TVBox-style text list (`channel name,https://www.youtube.com/...` per line), find dead ones, and delete the invalid lines — e.g. "validate the youtube urls in llist.txt and remove invalid lines", "清理失效的 YouTube 連結".

## How to Invoke This Skill

### 1. In Kilo Code (VS Code Extension)
Kilo automatically discovers skills in `.agents/skills/validate-youtube/SKILL.md`.
* **Explicit call:** Reference the skill name in your prompt:
  > *"Use the `validate-youtube` skill to validate the YouTube URLs in `TVBoxOSC/llist.txt` and remove invalid lines."*
* **Auto-discovery by intent:** Describe the task with keywords (`validate YouTube URLs`, `dead links`, `清理失效連結`).

### 2. Directly in Terminal (PowerShell)
```powershell
python .agents/skills/validate-youtube/scripts/validate_youtube.py <list_file>
```
Defaults to `llist.txt` in the current directory when no argument is given. The script rewrites the file in place and prints a removal report.

## Parameters Reference

| Parameter | Default | Description |
| :--- | :--- | :--- |
| `list_file` (positional) | `llist.txt` | Path to the line list to validate and clean (e.g. `TVBoxOSC\llist.txt`). |

## How Validation Works

Each unique 11-char video ID is checked once via the YouTube oEmbed endpoint (`https://www.youtube.com/oembed?url=...`), with up to 4 retries on transient errors:

| oEmbed result | Meaning | Action |
| :--- | :--- | :--- |
| `200` | Video exists | Keep line |
| `404` | Video deleted / private / never existed | Remove line |
| `401` / `403` | Embed-disabled, but the video exists | Keep line |
| network error / 5xx after retries | Unknown | Keep line (never delete on doubt) |

Additional rules:
- IDs are extracted from `watch?v=`, `/live/`, `/shorts/`, `/embed/`, and `youtu.be/` URLs on `youtube.com` / `m.youtube.com` / `music.youtube.com` / `youtu.be` hosts.
- Lines with no extractable 11-char ID (e.g. `watch?v=` empty) are removed as malformed — without a request.
- Genre headers (`#genre#`), blank lines, and non-YouTube lines (radio streams, `abc://...`, IP streams) are never touched.
- The script intentionally does **not** fall back to scraping watch pages: that produces false negatives (age-gated `LOGIN_REQUIRED` videos look dead), so oEmbed is the single source of truth.

## Examples

1. **Clean the main list in place:**
   ```powershell
   python .agents/skills/validate-youtube/scripts/validate_youtube.py TVBoxOSC\llist.txt
   ```

2. **Dry-check a copy first (recommended before first run on a new file):**
   ```powershell
   Copy-Item TVBoxOSC\llist.txt TVBoxOSC\llist_test.txt
   python .agents/skills/validate-youtube/scripts/validate_youtube.py TVBoxOSC\llist_test.txt
   ```

## Workflow Notes

1. **Back up first** when running on a file that matters: `Copy-Item <file> <file>.bak` (the script overwrites in place).
2. Read the printed report: it lists removed lines with their original line numbers and tags (`malformed` / `unavailable`), plus any ambiguous IDs kept.
3. Edge case: an ID with a trailing extra character (12 chars, e.g. `watch?v=78UnBnAidZ0-`) extracts nothing and is dropped as malformed. If the channel is still wanted, trim it to 11 chars and re-add the line manually.
4. Network access to `youtube.com` is required; a few hundred IDs take a couple of minutes (6 concurrent workers).

## Maintenance Note
Keep the skill folder and `name` as `validate-youtube` and the script as `scripts/validate_youtube.py` so existing paths and prompt references stay intact. Update the YAML `description` whenever the validation method changes so agents discover it correctly.
