# Add Year Filter Skill

This skill adds 2027 to year filter lists across the tvbox project.

## Usage

```bash
cd /path/to/tvbox
python .agents/skills/add-year-filter/add_year_filter.py
```

or

```bash
python .agents/skills/add-year-filter/add_year_filter.py --year 2027
```

The skill will:
- Add 2027 to year filter lists
- Ensure correct ordering (2027, 2026, 2025)
- Fix malformed entries
- Add emoji flags to area/location entries

Skills directory structure:
- `.agents/skills/add-year-filter/SKILL.md` - Skill documentation
- `.agents/skills/add-year-filter/add_year_filter.py` - Main script
- `.agents/skills/add-year-filter/README.md` - Usage documentation

The skill is designed to be run annually when a new year begins.

## Skills Directory

The `.agents/skills/add-year-filter/` directory contains:
- `SKILL.md` - Skill documentation (required for skill to work)
- `add_year_filter.py` - Main script (required)
- `README.md` - Usage documentation (optional but recommended)

Other skills files in the project have been cleaned up and are not needed for this functionality.
PYEOF