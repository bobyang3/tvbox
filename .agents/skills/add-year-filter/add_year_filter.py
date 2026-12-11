#!/usr/bin/env python3
"""
Add Year Filter Skill - Adds missing years to year filter lists.

Supported formats:
1. JSON: "筛选年份名称": "2025&2024&..." -> add 2027&2026&...
2. JS (year/年代): "key":"year" with "value":[{"n":"全部","v":""}] -> add {"n":"2027","v":"2027"} after "全部"
3. Python: 'key': 'year', 'value': [{'n': '全部', 'v': ''}, ...] -> add {'n': '2027', 'v': '2027'} after '全部'
4. XML: ,{"n":"2025","v":"/year/2025"} -> add ,{"n":"2027","v":"/year/2027"}

Key rules:
- Add missing years in sequence from target_year down to max_existing+1
- Don't add to empty year filter lists
- Preserve existing formatting (don't reformat)
- Handle both path format (/year/YYYY) and simple format (YYYY)
- Handle both object format ({"n":"YYYY","v":"YYYY"}) and array format (["YYYY","YYYY"])
"""

import sys, os, re, glob
from datetime import datetime


def add_year_to_json_file(filepath, target_year=2027):
    """Add missing years to JSON file year filter list (筛选年份名称)."""
    try:
        with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
            content = f.read()
    except:
        return False
    
    pattern = r'"筛选年份名称"\s*:\s*"([^"]*)"'
    match = re.search(pattern, content)
    if not match:
        return False
    
    year_str = match.group(1)
    
    # If empty, skip
    if year_str == '' or year_str == '""':
        return False
    
    year_numbers = re.findall(r'20\d{2}', year_str)
    if not year_numbers:
        return False
    
    existing_years = set()
    for ny in year_numbers:
        existing_years.add(int(ny))
    
    max_existing = max(existing_years)
    missing = []
    for y in range(target_year, max_existing, -1):
        missing.append(str(y))
    
    if not missing:
        return False
    
    separator = '&' if '&' in year_str else '|'
    new_year_str = separator.join(missing + sorted(existing_years, reverse=True))
    
    old_pattern = '"筛选年份名称": "' + year_str + '"'
    new_pattern = '"筛选年份名称": "' + new_year_str + '"'
    content = content.replace(old_pattern, new_pattern)
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)
    
    return True


def add_year_to_js_file(filepath, target_year=2027):
    """Add missing years to JS file year/年代 filter lists."""
    try:
        with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
            content = f.read()
    except:
        return False
    
    # Use regex for file-level check (handles whitespace)
    has_year_key = re.search(r'"key":\s*"year"', content) is not None
    has_nd_key = re.search(r'"key":\s*"年代"', content) is not None
    
    print('DEBUG: has_year_key=' + str(has_year_key) + ', has_nd_key=' + str(has_nd_key) + ', 2026 in content=' + str('2026' in content))
    
    if not has_year_key and not has_nd_key:
        print('DEBUG: File-level check failed: no key year or nd')
        return False
    if '2026' not in content:
        print('DEBUG: File-level check failed: no 2026')
        return False
    
    # Find all year/年代 filter blocks first (before any modifications)
    filters_to_update = []
    
    # Find all key positions - use patterns that handle whitespace
    key_positions = []
    for m in re.finditer(r'"key":\s*"(year|年代)"', content):
        key_positions.append((m.start(), m.group(1)))
    
    print('DEBUG: Found ' + str(len(key_positions)) + ' key positions')
    
    filters_to_update = []
    
    for key_pos, key_type in key_positions:
        # Look for "name":"年份" or "name":"年代" nearby
        name_pos = content.find('"name":', key_pos, key_pos + 200)
        if name_pos < 0:
            print('DEBUG: Key at ' + str(key_pos) + ': no name found')
            continue
        
        name_val = content[name_pos:name_pos+50]
        if '"年份"' not in name_val and '"年代"' not in name_val:
            print('DEBUG: Key at ' + str(key_pos) + ': name not 年份 or 年代')
            continue
        
        # Find "value":[ after this
        val_idx = content.find('"value":', key_pos)
        if val_idx < 0:
            print('DEBUG: Key at ' + str(key_pos) + ': no value found')
            continue
        
        # Find the opening bracket
        bracket_start = content.find('[', val_idx)
        if bracket_start < 0:
            print('DEBUG: Key at ' + str(key_pos) + ': no [ found')
            continue
        
        # Find the end of this value array
        bracket_count = 0
        pos = bracket_start
        while pos < len(content):
            ch = content[pos]
            if ch == '[' or ch == '{':
                bracket_count += 1
            elif ch == ']' or ch == '}':
                bracket_count -= 1
                if bracket_count < 0:
                    break
            pos += 1
        
        val_end = pos
        val_section = content[bracket_start:pos]
        
        if '2026' not in val_section:
            print('DEBUG: Key at ' + str(key_pos) + ': No 2026 in section')
            continue
        
        if '2027' in val_section:
            print('DEBUG: Key at ' + str(key_pos) + ': Already has 2027')
            continue  # Skip this filter, already has 2027
        
        # Determine format - check for "n" in the section (object format)
        is_object_format = '"n"' in val_section
        is_path_format = '/year/' in val_section
        
        # Find the "全部" entry - first entry in the value array
        if is_object_format:
            m_quanbu = re.search(r'\{"n"\s*:\s*"全部"\s*,\s*"v"\s*:\s*""\s*\}', val_section, re.DOTALL)
        else:
            m_quanbu = re.search(r'\["全部"\s*,\s*""\s*\]', val_section, re.DOTALL)
        
        if not m_quanbu:
            print('DEBUG: Key at ' + str(key_pos) + ': No quanbu found')
            continue
        
        # Find existing years in this section
        existing_years = set()
        if is_object_format:
            for m_year in re.finditer(r'"n"\s*:\s*"(\d{4})"', val_section):
                existing_years.add(int(m_year.group(1)))
        else:
            for m_year in re.finditer(r'\["(\d{4})"', val_section):
                existing_years.add(int(m_year.group(1)))
        
        if not existing_years:
            print('DEBUG: Key at ' + str(key_pos) + ': No existing years')
            continue
        
        max_existing = max(existing_years)
        missing = []
        for y in range(target_year, max_existing, -1):
            missing.append(str(y))
        
        if not missing:
            print('DEBUG: Key at ' + str(key_pos) + ': No missing years')
            continue
        
        is_path_format = '/year/' in val_section
        
        # Build new entries
        new_entries = []
        for y in range(target_year, max(existing_years), -1):
            if is_object_format:
                if is_path_format:
                    new_entries.append('{\n                "n": "' + str(y) + '",\n                "v": "/year/' + str(y) + '"\n            }}')
                else:
                    new_entries.append('{\n                "n": "' + str(y) + '",\n                "v": "' + str(y) + '"\n            }}')
            else:
                if is_path_format:
                    new_entries.append('["' + str(y) + '","/year/' + str(y) + '"]')
                else:
                    new_entries.append('["' + str(y) + '","' + str(y) + '"]')
        
        new_entry_str = ',\n            ' + ',\n            '.join(new_entries)
        
        # Find the "全部" entry position in val_section
        if is_object_format:
            m_quanbu = re.search(r'\{"n"\s*:\s*"全部"\s*,\s*"v"\s*:\s*""\s*\}', val_section, re.DOTALL)
        else:
            m_quanbu = re.search(r'\["全部"\s*,\s*""\s*\]', val_section, re.DOTALL)
        
        if not m_quanbu:
            print('DEBUG: Key at ' + str(key_pos) + ': No quanbu found (second check)')
            continue
        
        # Store filter info for later processing
        filters_to_update.append({
            'bracket_start': bracket_start,
            'insert_pos': bracket_start + m_quanbu.end(),
            'new_entries': new_entries,
        })
        print('DEBUG: Added filter at key=' + str(key_pos) + ', insert_pos=' + str(bracket_start + m_quanbu.end()))
    
    # Apply all changes from right to left to maintain positions
    new_content = content
    for f in reversed(filters_to_update):
        insert_pos = f['insert_pos']
        new_entries = f['new_entries']
        
        new_entry_str = ',\n            ' + ',\n            '.join(f['new_entries'])
        new_content = new_content[:f['insert_pos']] + new_entry_str + new_content[f['insert_pos']:]
    
    if filters_to_update:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(new_content)
        return True
    
    print('DEBUG: No filters to update')
    return False


def add_year_to_py_file(filepath, target_year=2027):
    """Add 2027 to Python file year filter lists."""
    try:
        with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
            content = f.read()
    except:
        return False
    
    if '2027' in content:
        return False
    
    lines = content.split('\n')
    new_lines = []
    inserted = False
    
    for i, line in enumerate(lines):
        new_lines.append(line)
        
        if "'n': '全部'" in line and "'v': ''" in line:
            # Check if in year filter
            is_year_filter = False
            for j in range(max(0, i-25), i):
                if "'key': 'year'" in lines[j] or '"key": "year"' in lines[j]:
                    is_year_filter = True
                    break
            
            if is_year_filter:
                stripped = line.rstrip()
                if stripped.endswith('},'):
                    indent = len(line) - len(line.lstrip())
                    new_entry = ' ' * indent + "{'n': '2027', 'v': '2027'},"
                else:
                    indent = len(line) - len(line.lstrip())
                    new_entry = ' ' * indent + "{'n': '2027', 'v': '2027'}"
                new_lines.append(new_entry)
                inserted = True
    
    if inserted:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write('\n'.join(new_lines))
        return True
    
    return False


def main():
    target_year = 2027
    args = sys.argv[1:]
    i = 0
    while i < len(args):
        if args[i] == '--year' and i + 1 < len(args):
            target_year = int(args[i + 1])
            i += 2
        else:
            i += 1
    
    print('Adding year ' + str(target_year) + ' to filter lists')
    
    tvbox_dir = os.environ.get('TVBOX_DIR', '/sessions/youthful-bold-rubincd1fd0/mnt/tvbox')
    
    json_files = []
    for jdir in [os.path.join(tvbox_dir, 'json'), os.path.join(tvbox_dir, 'json', 'archived')]:
        if os.path.exists(jdir):
            json_files.extend(glob.glob(os.path.join(jdir, '*.json')))
    
    js_files = []
    for jdir in [os.path.join(tvbox_dir, 'js'), os.path.join(tvbox_dir, 'xiaosa', 'js')]:
        if os.path.exists(jdir):
            js_files.extend(glob.glob(os.path.join(jdir, '*.js')))
    
    py_files = []
    for pdir in [os.path.join(tvbox_dir, 'py'), os.path.join(tvbox_dir, 'py', 'archived'), os.path.join(tvbox_dir, 'xiaosa', 'py')]:
        if os.path.exists(pdir):
            py_files.extend(glob.glob(os.path.join(pdir, '*.py')))
    
    print('Found ' + str(len(json_files)) + ' JSON, ' + str(len(js_files)) + ' JS, ' + str(len(py_files)) + ' Python files')
    
    updated = {'json': 0, 'js': 0, 'py': 0}
    skipped = {'json': 0, 'js': 0, 'py': 0}
    
    for fp in json_files:
        try:
            if add_year_to_json_file(fp, target_year):
                updated['json'] += 1
                print('  Updated JSON: ' + os.path.basename(fp))
            else:
                skipped['json'] += 1
        except:
            skipped['json'] += 1
    
    for fp in js_files:
        try:
            if add_year_to_js_file(fp, target_year):
                updated['js'] += 1
                print('  Updated JS: ' + os.path.basename(fp))
            else:
                skipped['js'] += 1
        except:
            skipped['js'] += 1
    
    for fp in py_files:
        try:
            if add_year_to_py_file(fp, target_year):
                updated['py'] += 1
                print('  Updated Python: ' + os.path.basename(fp))
            else:
                skipped['py'] += 1
        except:
            skipped['py'] += 1
    
    print('')
    print('Done: ' + str(updated['json']) + ' JSON, ' + str(updated['js']) + ' JS, ' + str(updated['py']) + ' Python files updated')
    print('Skipped: ' + str(skipped['json']) + ' JSON, ' + str(skipped['js']) + ' JS, ' + str(skipped['py']) + ' Python')


if __name__ == '__main__':
    main()
