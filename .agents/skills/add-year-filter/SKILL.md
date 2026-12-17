# Add Year Filter Skill

This skill adds the next year (e.g., 2028) to all year filter lists across the tvbox project.

## Usage

Run this skill when a new year starts to add the next year to all year filter lists in:
- JSON files (`json/`, `json/archived/`)
- JavaScript files (`js/`)
- Python files (`py/`, `py/archived/`, `xiaosa/py/`)
- XML files (`xml/`, `xml/archived/`)

## How to Run

```bash
cd /path/to/tvbox
python .agents/skills/add-year-filter/add_year_filter.py --year 2028
```

Or simply:
```bash
python .agents/skills/add-year-filter/add_year_filter.py
```
(Default: adds next year based on current date)

## What It Does

1. Scans all relevant files for year filter patterns
2. Adds the new year at the beginning of each year filter list (after "全部"/"All")
3. Handles multiple formats:
   - JSON: `{"n":"全部","v":""}` → adds `&2028` to year string
   - JS: `["全部",""]` → adds `["2028","2028"]` after it
   - Python: `{'n': '全部', 'v': ''},` → adds `{'n': '2028', 'v': '2028'},` after it
   - XML: `,{"n":"2025","v":"/year/2025"}` → adds `,{"n":"2028","v":"/year/2028"}`
4. Avoids duplicates
5. Fixes common formatting issues

## File Patterns Detected

- JSON files with `"筛选年份名称"` or `"key": "year"` in filter objects
- JS files with `"key":"year"` in filter objects with `json-table` format
- Python files with `'key': 'year'` in dict comprehensions or explicit lists
- XML files with year filter entries

## Supported Formats

### JSON Format (olevod_com.json style)
```json
{"n":"全部","v":""},
{"n":"2028","v":"/year/2028"},
{"n":"2027","v":"/year/2027"},
```

### JSON Format (standard)
```json
{"n":"全部","v":""},
{"n":"2028","v":"2028"},
{"n":"2027","v":"2027"},
```

### JS Format (json-table style)
```javascript
"value":[[json-table:v1 columns=["n","v"] rows=28]]
["全部",""]
["2028","2028"]
["2027","2027"]
```

### Python Format (dict comprehension)
```python
{'key': 'year', 'name': '年份', 'value': [
    {'n': v, 'v': v} for v in ["2028", "2027", "2026", ...]
]}
```

### Python Format (explicit list)
```python
{'key': 'year', 'name': '年份', 'value': [
    {'n': '全部', 'v': ''},
    {'n': '2028', 'v': '2028'},
    {'n': '2027', 'v': '2027'},
]}
```

### XML Format
```xml
,{"n":"2028","v":"/year/2028"}
,{"n":"2027","v":"/year/2027"}
```
