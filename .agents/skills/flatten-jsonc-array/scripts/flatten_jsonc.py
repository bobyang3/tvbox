import argparse
import json
import re


def extract_key(obj_line: str) -> str:
    """Extract the 'key' field from a single-line JSON object string."""
    cleaned = obj_line.strip().rstrip(",")
    try:
        data = json.loads(cleaned)
        if isinstance(data, dict) and "key" in data:
            return str(data["key"])
    except json.JSONDecodeError:
        pass
    match = re.search(r'"key"\s*:\s*"([^"]*)"', cleaned)
    return match.group(1) if match else ""


def fix_trailing_commas(array_lines: list[str]) -> list[str]:
    """Ensure all active objects have a trailing comma except the last active one."""
    last_active_idx = -1
    for idx, line in enumerate(array_lines):
        s = line.strip()
        if s and not s.startswith("//"):
            last_active_idx = idx

    fixed = []
    for idx, line in enumerate(array_lines):
        s = line.strip()
        if not s or s.startswith("//"):
            fixed.append(line)
            continue
        body = s.rstrip(",")
        if idx == last_active_idx:
            fixed.append(body + "\n")
        else:
            fixed.append(body + ",\n")
    return fixed


def flatten_jsonc_objects(
    input_path: str,
    output_path: str,
    array_key: str = "sites",
    dedupe: bool = False,
    sort_keys: bool = False,
) -> None:
    with open(input_path, "r", encoding="utf-8") as f:
        lines = f.readlines()

    out_lines = []
    array_items = []
    buffer = []
    brace_depth = 0
    in_target_array = False
    key_token = f'"{array_key}"'

    def flush_array_items():
        nonlocal array_items
        if dedupe:
            seen_keys = set()
            deduped_items = []
            for item in array_items:
                s = item.strip()
                if not s or s.startswith("//"):
                    deduped_items.append(item)
                    continue
                k = extract_key(s)
                if k and k in seen_keys:
                    deduped_items.append(f"// {s}\n")
                else:
                    if k:
                        seen_keys.add(k)
                    deduped_items.append(item)
            array_items = deduped_items

        if sort_keys:
            comments = [x for x in array_items if not x.strip() or x.strip().startswith("//")]
            actives = [x for x in array_items if x.strip() and not x.strip().startswith("//")]
            actives.sort(key=lambda x: extract_key(x).lower())
            array_items = comments + actives

        if dedupe or sort_keys:
            array_items = fix_trailing_commas(array_items)

        out_lines.extend(array_items)
        array_items = []

    for line in lines:
        stripped = line.strip()

        if not in_target_array:
            out_lines.append(line)
            if key_token in stripped and "[" in stripped:
                in_target_array = True
            continue

        if brace_depth == 0 and stripped.startswith("]"):
            if buffer:
                array_items.append(" ".join(buffer) + "\n")
                buffer = []
            flush_array_items()
            in_target_array = False
            out_lines.append(line)
            continue

        if brace_depth == 0 and (not stripped or stripped.startswith("//")):
            array_items.append(line)
            continue

        clean_chars = []
        in_str = False
        escape = False
        i = 0
        n = len(stripped)

        while i < n:
            ch = stripped[i]
            if escape:
                clean_chars.append(ch)
                escape = False
                i += 1
                continue
            if ch == "\\" and in_str:
                clean_chars.append(ch)
                escape = True
                i += 1
                continue
            if ch == '"':
                in_str = not in_str
                clean_chars.append(ch)
                i += 1
                continue
            if not in_str:
                if ch == "/" and i + 1 < n and stripped[i + 1] == "/":
                    break
                if ch == "{":
                    brace_depth += 1
                elif ch == "}":
                    brace_depth -= 1
            clean_chars.append(ch)
            i += 1

        code_part = "".join(clean_chars).strip()
        if not code_part:
            continue

        buffer.append(code_part)

        if brace_depth == 0 and buffer:
            joined = " ".join(buffer)
            array_items.append(joined + "\n")
            buffer = []

    if buffer:
        array_items.append(" ".join(buffer) + "\n")
    if array_items:
        flush_array_items()

    with open(output_path, "w", encoding="utf-8") as f:
        f.writelines(out_lines)


def main():
    parser = argparse.ArgumentParser(
        description="Flatten multi-line JSONC array objects into single lines."
    )
    parser.add_argument("input_file", help="Path to source JSON/JSONC file")
    parser.add_argument("output_file", help="Path to destination JSON/JSONC file")
    parser.add_argument("--key", default="sites", help="Target array key name (default: sites)")
    parser.add_argument(
        "--dedupe",
        action="store_true",
        default=False,
        help="Keep the first object per 'key' and comment out duplicates (default: False)",
    )
    parser.add_argument(
        "--sort",
        action="store_true",
        default=False,
        help="Sort active objects alphabetically by 'key' (default: False)",
    )
    args = parser.parse_args()

    flatten_jsonc_objects(
        args.input_file,
        args.output_file,
        array_key=args.key,
        dedupe=args.dedupe,
        sort_keys=args.sort,
    )
    print(
        f"Formatted '{args.key}' array from {args.input_file} -> {args.output_file} "
        f"(dedupe={args.dedupe}, sort={args.sort})"
    )


if __name__ == "__main__":
    main()
