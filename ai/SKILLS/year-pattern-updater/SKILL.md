# Year Pattern Updater

Updates year patterns in JS/JSON files by adding new years to existing arrays and configurations.

## Usage

The skill automatically scans all `.js` and `.json` files in the workspace for common year patterns and updates them to include the current year plus previous years.

## Features

- **Array Updates**: Converts `["2025", "2024"]` to `["2026", "2025", "2024"]`
- **JSON Filter Arrays**: Updates year filter options in configuration objects
- **URL Patterns**: Adds years to URL parameters and query strings
- **Smart Detection**: Identifies year patterns in various contexts

## Configuration

The skill looks for these common patterns:
- Year arrays in filter configurations
- URL parameters containing years
- Select option lists with years
- Object properties with year values

## Examples

Before:
```json
{"year": ["2025", "2024"]}
```

After:
```json
{"year": ["2026", "2025", "2024"]}
```

Before:
```js
filter: { "2": [{"n":"2025","v":"/year/2025"}] }
```

After:
```js
filter: { "2": [{"n":"2026","v":"/year/2026"}, {"n":"2025","v":"/year/2025"}] }
```

## Commands

- `year-pattern-update`: Run the year pattern updater on the current workspace
- `year-pattern-find`: Find all files with year patterns
- `year-pattern-preview`: Preview changes before applying