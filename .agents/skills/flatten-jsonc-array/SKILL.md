---
name: flatten-jsonc-array
description: Flatten multi-line JSON objects inside a specified JSON/JSONC array into single-line objects while preserving // comments and nested structures, with optional non-destructive deduplication (--dedupe) and sorting (--sort). Use when formatting TVBox configs, site lists, or JSONC files with commented-out entries.
---

# Flatten JSONC Array Objects

Converts multi-line objects inside a target JSON or JSONC array (default: `"sites"`) into compact single-line entries while preserving standalone `//` comments, UTF-8 characters, and nested objects.

## When to Use
- The user wants to collapse multi-line objects inside a JSON array onto one line per object.
- The target file contains `//` comments (JSONC), where standard `jq` or `json.load()` parsers would fail or strip comments.
- The user asks to deduplicate (by commenting out duplicates) or sort entries in a JSONC array.

## Workflow
1. **Locate the target file** and confirm the target array key (defaults to `sites`).
2. **Run the bundled script** using Python 3:
   ```bash
   python .agents/skills/flatten-jsonc-array/scripts/flatten_jsonc.py "<input_file>" "<output_file>" --key "<array_key>"
   ```
   Optional flags (both **off** by default):
   - `--dedupe`: Keeps the first occurrence of each `"key"` active and comments out subsequent duplicate objects (`// {...}`) without deleting them.
   - `--sort`: Sorts active objects alphabetically by `"key"` (case-insensitive) and fixes trailing commas.
3. **Verify the output** by checking that:
   - All objects inside the target array sit on single lines.
   - Duplicate objects (if `--dedupe` was requested) are prefixed with `// ` rather than deleted.
   - The final active object before `]` does not have a trailing comma if `--sort` or `--dedupe` modified the last active item.

## Rules & Constraints
- Never use standard `json.dumps()` or `jq` directly on files containing `//` comments unless the user explicitly asks to strip comments.
- Keep `--dedupe` and `--sort` disabled unless the user explicitly asks for them.
- Always preserve UTF-8 encoding (`encoding="utf-8"`) so non-ASCII characters are not escaped to `\uXXXX`.
