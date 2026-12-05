import argparse
from collections import OrderedDict
import json
import re

ALIAS_MAP = [
    ("奇珍异兽", "爱奇艺"),
    ("爱奇艺", "爱奇艺"),
    ("愛奇藝", "爱奇艺"),
    ("愛奇異", "爱奇艺"),
    ("itv", "爱奇艺"),
    ("腾云驾雾", "腾讯视频"),
    ("腾讯", "腾讯视频"),
    ("騰訊", "腾讯视频"),
    ("qtv", "腾讯视频"),
    ("百忙无果", "芒果TV"),
    ("百忙無果", "芒果TV"),
    ("芒果", "芒果TV"),
    ("mang.py", "芒果TV"),
    ("优酷", "优酷"),
    ("優酷", "优酷"),
    ("哔哩", "哔哩哔哩 (B站)"),
    ("嗶哩", "哔哩哔哩 (B站)"),
    ("b站", "哔哩哔哩 (B站)"),
    ("bili", "哔哩哔哩 (B站)"),
    ("olevod", "欧乐影院"),
    ("olelive", "欧乐影院"),
    ("欧乐", "欧乐影院"),
    ("歐樂", "欧乐影院"),
    ("if101", "欧乐影院"),
    ("ikanbot", "爱看机器人 (iKanbot)"),
    ("爱看机器人", "爱看机器人 (iKanbot)"),
    ("愛看機器人", "爱看机器人 (iKanbot)"),
    ("爱看", "爱看机器人 (iKanbot)"),
    ("量子", "量子资源"),
    ("非凡", "非凡资源"),
    ("暴风", "暴风资源"),
    ("暴風", "暴风资源"),
    ("索尼", "索尼资源"),
    ("率率", "索尼资源"),
    ("红牛", "红牛资源"),
    ("紅牛", "红牛资源"),
    ("无尽", "无尽资源"),
    ("無盡", "无尽资源"),
    ("极速", "极速资源"),
    ("極速", "极速资源"),
    ("u酷", "U酷资源"),
    ("尤酷", "U酷资源"),
    ("百度", "百度资源"),
    ("1080", "1080资源库"),
    ("建安", "建安资源"),
    ("艾旦", "艾旦影视"),
    ("新6v", "6V电影"),
    ("xb6v", "6V电影"),
    ("磁力熊", "磁力熊"),
    ("cilixiong", "磁力熊"),
    ("独播", "独播库"),
    ("duboku", "独播库"),
    ("骚火", "骚火影视"),
    ("騷火", "骚火影视"),
    ("瓜子影视", "瓜子影视"),
    ("gz360", "瓜子影视"),
    ("星辰", "星辰影视"),
    ("xingchen", "星辰影视"),
    ("一起看", "一起看"),
    ("一起影视", "一起看"),
    ("appyqk", "一起看"),
    ("快映", "快映"),
    ("玩偶", "玩偶哥哥"),
    ("wogg", "玩偶哥哥"),
    ("茉莉", "茉莉"),
    ("华谊", "华谊影视"),
    ("天堂", "电影天堂"),
    ("河马短剧", "河马短剧"),
    ("河馬短劇", "河马短剧"),
    ("anime1", "Anime1动漫"),
    ("异世界", "异世界动漫"),
    ("異世界", "异世界动漫"),
    ("异界", "异世界动漫"),
    ("異界", "异世界动漫"),
    ("ysj", "异世界动漫"),
    ("兔小贝", "兔小贝"),
    ("贝乐虎", "贝乐虎"),
    ("养生堂", "养生堂"),
    ("養生", "养生堂"),
    ("88看球", "88看球"),
    ("sir88", "88看球"),
    ("sports88", "88看球"),
    ("博看", "博看听书"),
    ("戏曲", "戏曲多多"),
    ("戲曲", "戏曲多多"),
    ("apply", "戏曲多多"),
    ("播客", "播客"),
    ("youtube", "YouTube"),
]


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


def detect_site_group(obj_line: str) -> str:
    """Map an object line to a canonical site group name."""
    cleaned = obj_line.strip().rstrip(",")
    key_val, name_val, api_val = "", "", ""
    try:
        data = json.loads(cleaned)
        key_val = str(data.get("key", ""))
        name_val = str(data.get("name", ""))
        api_val = str(data.get("api", ""))
    except json.JSONDecodeError:
        m_k = re.search(r'"key"\s*:\s*"([^"]*)"', cleaned)
        m_n = re.search(r'"name"\s*:\s*"([^"]*)"', cleaned)
        key_val = m_k.group(1) if m_k else ""
        name_val = m_n.group(1) if m_n else ""

    combined = f"{key_val} {name_val} {api_val}".lower()

    if key_val.lower() == "mtv" and "mango" not in combined and "芒果" not in combined:
        return "芒果TV"
    if "mtv" in key_val.lower() and ("明星" in name_val or "bili" in api_val.lower()):
        return "MTV音乐"

    for pattern, canonical in ALIAS_MAP:
        if pattern in combined:
            return canonical

    label = name_val or key_val
    label = re.sub(r"^\d+\.\s*", "", label)
    label = re.sub(r"^[^\w\u4e00-\u9fff]*[\u4e00-\u9fff]{2,3}\s*[\|┃丨]\s*", "", label)
    label = re.sub(r"[\(\[（【][^)\]）】]*[\)\]）】]", "", label)
    label = re.sub(r"\b(4k|app|js|py|jar|json|xb)\b", "", label, flags=re.IGNORECASE)
    label = re.sub(r"\.(py|js)$", "", label, flags=re.IGNORECASE)
    label = label.strip(" |┃丨-️")
    return label or key_val or "Other"


def reindex_names(array_lines: list[str], step: int = 10) -> list[str]:
    """Strip old leading 'NNN. ' prefixes and add a fresh position number every `step` active items."""
    out = []
    active_pos = 0
    for line in array_lines:
        s = line.strip()
        if not s or s.startswith("//"):
            out.append(line)
            continue
        active_pos += 1
        indent = line[: len(line) - len(line.lstrip())]
        has_comma = s.endswith(",")
        body = s.rstrip(",")
        try:
            data = json.loads(body)
            if isinstance(data, dict) and "name" in data:
                clean_name = re.sub(r"^\d+\.\s*", "", str(data["name"])).lstrip()
                data["name"] = f"{active_pos}. {clean_name}" if active_pos % step == 0 else clean_name
                new_body = json.dumps(data, ensure_ascii=False, separators=(", ", ": "))
                out.append(f"{indent}{new_body}{',' if has_comma else ''}\n")
                continue
        except json.JSONDecodeError:
            pass
        out.append(line)
    return out


def reindex_names(array_lines: list[str], step: int = 10) -> list[str]:
    """Strip old leading 'NNN. ' prefixes and add a fresh position number every `step` active items."""
    out = []
    active_pos = 0
    for line in array_lines:
        s = line.strip()
        if not s or s.startswith("//"):
            out.append(line)
            continue
        active_pos += 1
        indent = line[: len(line) - len(line.lstrip())]
        has_comma = s.endswith(",")
        body = s.rstrip(",")
        try:
            data = json.loads(body)
            if isinstance(data, dict) and "name" in data:
                clean_name = re.sub(r"^\d+\.\s*", "", str(data["name"])).lstrip()
                data["name"] = f"{active_pos}. {clean_name}" if active_pos % step == 0 else clean_name
                new_body = json.dumps(data, ensure_ascii=False, separators=(", ", ": "))
                out.append(f"{indent}{new_body}{',' if has_comma else ''}\n")
                continue
        except json.JSONDecodeError:
            pass
        out.append(line)
    return out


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
        indent = line[: len(line) - len(line.lstrip())]
        body = s.rstrip(",")
        if idx == last_active_idx:
            fixed.append(f"{indent}{body}\n")
        else:
            fixed.append(f"{indent}{body},\n")
    return fixed


def flatten_jsonc_objects(
    input_path: str,
    output_path: str,
    array_key: str = "sites",
    dedupe: bool = False,
    group_sites: bool = False,
    sort_keys: bool = False, reindex: bool = False,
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

        # 1. Non-destructive deduplication by 'key'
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
                    deduped_items.append(f"    // {s}\n")
                else:
                    if k:
                        seen_keys.add(k)
                    deduped_items.append(item)
            array_items = deduped_items

        # 2. Canonical site grouping (with optional group/item sorting)
        if group_sites:
            existing_comments = [x.strip() for x in array_items if x.strip().startswith("//")]
            actives = [x.strip() for x in array_items if x.strip() and not x.strip().startswith("//")]

            groups = OrderedDict()
            for item in actives:
                grp = detect_site_group(item)
                groups.setdefault(grp, []).append(item.rstrip(","))

            multi_groups = [(g, items) for g, items in groups.items() if len(items) > 1]
            single_groups = [(g, items) for g, items in groups.items() if len(items) == 1]

            if sort_keys:
                multi_groups.sort(key=lambda pair: pair[0].lower())
                single_groups.sort(key=lambda pair: pair[0].lower())

            grouped_lines = []
            for grp, items in multi_groups:
                grouped_lines.append(f"    // === {grp} ({len(items)}) ===\n")
                for it in items:
                    grouped_lines.append(f"    {it}\n")

            if single_groups:
                grouped_lines.append("    // === 独立站点 / Single Sources ===\n")
                for _, items in single_groups:
                    grouped_lines.append(f"    {items[0]}\n")

            if existing_comments:
                grouped_lines.append("\n    // === 注释站点 / Commented Out ===\n")

                for c in existing_comments:
                    grouped_lines.append(f"    {c}\n")

            array_items = grouped_lines

        elif sort_keys:
            comments = [x for x in array_items if not x.strip() or x.strip().startswith("//")]
            actives = [x for x in array_items if x.strip() and not x.strip().startswith("//")]
            actives.sort(key=lambda x: extract_key(x).lower())
            array_items = comments + actives

        if dedupe or group_sites or sort_keys:
            array_items = fix_trailing_commas(array_items)
        if reindex:
            array_items = reindex_names(array_items, step=10)
        if reindex:
            array_items = reindex_names(array_items, step=10)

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
    parser = argparse.ArgumentParser(description="Flatten multi-line JSONC array objects into single lines.")
    parser.add_argument("input_file", help="Path to source JSON/JSONC file")
    parser.add_argument("output_file", help="Path to destination JSON/JSONC file")
    parser.add_argument("--key", default="sites", help="Target array key name (default: sites)")
    parser.add_argument("--dedupe", action="store_true", default=False, help="Comment out duplicate keys")
    parser.add_argument("--group", action="store_true", default=False, help="Group by canonical site name")
    parser.add_argument("--sort", action="store_true", default=False, help="Sort items or groups alphabetically")
    parser.add_argument("--reindex", action="store_true", default=False, help="Strip old index numbers and re-number every 10th active item")
    args = parser.parse_args()

    flatten_jsonc_objects(args.input_file, args.output_file, args.key, args.dedupe, args.group, args.sort, args.reindex)
    print(f"Formatted '{args.key}' array from {args.input_file} -> {args.output_file}")


if __name__ == "__main__":
    main()