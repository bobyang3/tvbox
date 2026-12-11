---
name: flatten-jsonc-array
description: Flatten multi-line JSON/JSONC array objects into single-line format while preserving comments, with optional non-destructive deduplication, canonical site grouping, alphabetical sorting, and 10-step re-indexing.
---

# Flatten JSONC Array Objects

Use this skill whenever the user wants to format, flatten, deduplicate, group, sort, or re-index multi-line objects inside an array (such as `"sites"` in TVBox JSON/JSONC config files) into clean single-line entries without losing `//` comments.

## How to Invoke This Skill

### 1. In Kilo Code (VS Code Extension)
Kilo Code automatically discovers skills located in `.agents/skills/flatten-jsonc-array/SKILL.md`.
* **Explicit Call (Most Reliable):** Reference the skill name directly in your prompt:
  > *"Use the `flatten-jsonc-array` skill to dedupe, group, and reindex `sites` in `jsm.json` and save to `jsm_out.json`."*
* **Auto-Discovery by Intent:** Describe the requested transformation using keywords from the YAML `description` (`flatten`, `dedupe`, `group`, `sort`, `reindex` JSON/JSONC arrays).
* **Slash Command (If Enabled):** Type `/flatten-jsonc-array` in the Kilo Code chat box followed by your file paths and flags.

### 2. In General Web AI Chat (Outside VS Code)
Web-based chats cannot read local project folders automatically.
* Upload or paste `SKILL.md` into the chat when starting a new session if you want the assistant to generate commands using your exact flags, or run the script directly in your local terminal.

### 3. Directly in VS Code Terminal (PowerShell)
Run the Python script directly without an AI round-trip:
```powershell
python .agents/skills/flatten-jsonc-array/scripts/flatten_jsonc.py <input_file> <output_file> [--key sites] [--dedupe] [--group] [--sort] [--reindex]
```

## Parameters Reference

| Parameter | Default | Description |
| :--- | :--- | :--- |
| `input_file` | *(required)* | Path to the source `.json` or `.jsonc` file. |
| `output_file` | *(required)* | Path to the destination file (can match `input_file` to overwrite in place). |
| `--key <name>` | `sites` | Target array key to flatten and transform; all other arrays (`lives`, `parses`, `rules`, etc.) remain untouched. |
| `--dedupe` | `False` | Keeps the first active object for each unique `"key"` value and comments out duplicates (`// {...}`) instead of deleting them. |
| `--group` | `False` | Groups active objects by canonical provider/site name (`// === Group (N) ===`), places singletons under `// === 独立站点 / Single Sources ===`, and moves existing commented items to `// === 注释站点 / Commented Out ===`. |
| `--sort` | `False` | Sorts canonical groups alphabetically (when combined with `--group`) or sorts individual active objects alphabetically by `"key"` (when used without `--group`). |
| `--reindex` | `False` | Strips old leading position prefixes (e.g., `290. `, `510. `) from every active object's `"name"` field and inserts a fresh 1-based index (`10. `, `20. `, `30. `, ...) on every 10th active object. |

## Single-Parameter Examples

1. **Default Flatten Only (No Flags):**
   Flattens multi-line objects in `"sites"` to single lines while keeping exact original order and inline comments.
   ```powershell
   python .agents/skills/flatten-jsonc-array/scripts/flatten_jsonc.py jsm.json jsm_flat.json
   ```

2. **Target a Different Array (`--key`):**
   Flattens objects inside `"lives"` or `"parses"` instead of `"sites"`.
   ```powershell
   python .agents/skills/flatten-jsonc-array/scripts/flatten_jsonc.py jsm.json jsm_lives.json --key lives
   ```

3. **Non-Destructive Deduplication Only (`--dedupe`):**
   Flattens `"sites"`, keeps the first active entry per `"key"`, and comments out duplicate `"key"` entries in place.
   ```powershell
   python .agents/skills/flatten-jsonc-array/scripts/flatten_jsonc.py jsm.json jsm_deduped.json --dedupe
   ```

4. **Canonical Provider Grouping Only (`--group`):**
   Flattens `"sites"` and clusters matching providers (e.g., 爱奇艺, 腾讯视频, 芒果TV, 哔哩哔哩, 欧乐影院) in first-seen group order, followed by singletons and commented-out entries.
   ```powershell
   python .agents/skills/flatten-jsonc-array/scripts/flatten_jsonc.py jsm.json jsm_grouped.json --group
   ```

5. **Alphabetical Key Sorting Only (`--sort`):**
   Flattens `"sites"` and sorts all active entries alphabetically by `"key"` without grouping.
   ```powershell
   python .agents/skills/flatten-jsonc-array/scripts/flatten_jsonc.py jsm.json jsm_sorted.json --sort
   ```

6. **Reset & Re-Number Every 10th Item Only (`--reindex`):**
   Strips stale index numbers from all active `"name"` values and adds `10. `, `20. `, `30. `, etc. at every 10th active position without changing item order.
   ```powershell
   python .agents/skills/flatten-jsonc-array/scripts/flatten_jsonc.py jsm_out.json jsm_out.json --reindex
   ```

## Combination Examples

1. **Standard TVBox Cleanup (`--dedupe --group --reindex`):**
   Deduplicates by `"key"`, groups providers while keeping your original top-to-bottom priority order, and applies fresh 10-step numbering.
   ```powershell
   python .agents/skills/flatten-jsonc-array/scripts/flatten_jsonc.py jsm.json jsm_out.json --dedupe --group --reindex
   ```

2. **Full Alphabetical Organization (`--dedupe --group --sort --reindex`):**
   Deduplicates by `"key"`, groups providers, sorts all groups alphabetically, and re-numbers every 10th active site.
   ```powershell
   python .agents/skills/flatten-jsonc-array/scripts/flatten_jsonc.py jsm.json jsm_out.json --dedupe --group --sort --reindex
   ```

3. **Flat Alphabetical List (`--dedupe --sort --reindex`):**
   Deduplicates and sorts all active sites alphabetically by `"key"` into a single ungrouped list with 10-step position markers.
   ```powershell
   python .agents/skills/flatten-jsonc-array/scripts/flatten_jsonc.py jsm.json jsm_out.json --dedupe --sort --reindex
   ```

4. **Group Without Commenting Out Duplicate Keys (`--group --reindex`):**
   Keeps all active entries (even if `"key"` values repeat), groups them by provider, and resets 10-step numbering.
   ```powershell
   python .agents/skills/flatten-jsonc-array/scripts/flatten_jsonc.py jsm.json jsm_out.json --group --reindex
   ```

## Maintenance Note
Keep the skill folder and `name` as `flatten-jsonc-array` so existing script paths and prompt references stay intact. Update the YAML `description` whenever new array operations are added so AI agents discover them automatically.