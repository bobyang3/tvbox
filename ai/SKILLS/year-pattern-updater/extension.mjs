// Extension: year-pattern-updater
// Updates year patterns in JS/JSON files by adding new years to existing arrays and configurations

import { joinSession } from "@microsoft/copilot-sdk/extension";
import { execSync } from "child_process";
import * as fs from "fs";
import * as path from "path";

const session = await joinSession({
    tools: {
        definitions: [
            {
                name: "year-pattern-update",
                description: "Update year patterns in JS/JSON files by adding current year to existing arrays",
                parameters: {
                    type: "object",
                    properties: {
                        "dryRun": {
                            "type": "boolean",
                            "description": "Preview changes without modifying files",
                            "default": false
                        }
                        
                    }
                },
                skipPermission: true,
                handler: async (args) => {
                    const dryRun = args.dryRun || false;
                    const currentYear = new Date().getFullYear().toString();
                    const previousYears = [];
                    let maxYear = parseInt(currentYear);
                    
                    // Find all JS and JSON files
                    const workspaceRoot = process.env.WORKSPACE_ROOT || ".";
                    const files = [];
                    
                    function walkDir(dir) {
                        const items = fs.readdirSync(dir);
                        for (const item of items) {
                            const fullPath = path.join(dir, item);
                            const stat = fs.statSync(fullPath);
                            if (stat.isDirectory() && !item.startsWith('.')) {
                                walkDir(fullPath);
                            } else if (item.endsWith('.js') || item.endsWith('.json')) {
                                files.push(fullPath);
                            }
                        }
                    }
                    
                    walkDir(workspaceRoot);
                    
                    const changes = [];
                    
                    for (const file of files) {
                        try {
                            let content = fs.readFileSync(file, 'utf8');
                            const originalContent = content;
                            let modified = false;
                            
                            // Pattern 1: Year arrays in JSON/objects
                            const arrayPattern = /\b(\d{4})\b/g;
                            const matches = content.match(arrayPattern);
                            if (matches) {
                                const uniqueYears = Array.from(new Set(matches.map(m => parseInt(m))))
                                    .sort((a, b) => b - a)
                                    .filter(y => y >= 2000 && y <= maxYear);
                                
                                if (uniqueYears.length > 0) {
                                    const existingYears = uniqueYears.map(y => y.toString());
                                    if (!existingYears.includes(currentYear)) {
                                        existingYears.unshift(currentYear);
                                        const pattern = new RegExp('\[\s*' + uniqueYears.map(y => escapeRegExp(y.toString())).join('|') + '\s*\]', 'g');
                                        content = content.replace(pattern, '[' + existingYears.join(', ') + ']');
                                        modified = true;
                                    }
                                }
                            }
                            
                            // Pattern 2: JSON filter objects with year arrays
                            const jsonPattern = /("year"|\byear\b)\s*:\s*\[([^\]]+)\]/g;
                            let match;
                            while ((match = jsonPattern.exec(content)) !== null) {
                                const fullMatch = match[0];
                                const bracketContent = match[2];
                                const years = bracketContent.split(/\s*,\s*/).filter(y => y.match(/^\d{4}$/)).map(y => parseInt(y));
                                
                                if (years.length > 0) {
                                    const uniqueYears = Array.from(new Set(years))
                                        .sort((a, b) => b - a)
                                        .filter(y => y >= 2000 && y <= maxYear);
                                    
                                    if (!uniqueYears.includes(maxYear)) {
                                        uniqueYears.unshift(maxYear);
                                        const newContent = '[' + uniqueYears.map(y => `'${y}'`).join(', ') + ']';
                                        content = content.replace(fullMatch, `"${match[1]}": ${newContent}`);
                                        modified = true;
                                    }
                                }
                            }
                            
                            // Pattern 3: Object arrays with year objects
                            const objPattern = /\b(\d{4})\b/g;
                            const objMatches = content.match(objPattern);
                            if (objMatches) {
                                const years = Array.from(new Set(objMatches.map(m => parseInt(m))))
                                    .sort((a, b) => b - a)
                                    .filter(y => y >= 2000 && y <= maxYear);
                                
                                if (years.length > 0 && !content.includes(`"year": "${currentYear}"`)) {
                                    // Find insertion point after existing years
                                    const lastYearMatch = content.lastIndexOf(years[0].toString());
                                    if (lastYearMatch > -1) {
                                        const insertPos = content.indexOf(']', lastYearMatch);
                                        if (insertPos > -1) {
                                            const before = content.substring(0, insertPos);
                                            const after = content.substring(insertPos);
                                            content = before + ', {"n": "' + currentYear + '", "v": "/year/' + currentYear + '"}' + after;
                                            modified = true;
                                        }
                                    }
                                }
                            }
                            
                            if (modified && content !== originalContent) {
                                changes.push({
                                    file,
                                    original: originalContent,
                                    modified: content,
                                });
                            }
                        } catch (e) {
                            // Skip files that can't be read
                            continue;
                        }
                    }
                    
                    if (dryRun) {
                        console.log('=== DRY RUN: Found potential changes ===');
                        for (const change of changes) {
                            console.log('File:', change.file);
                            console.log('Modified content snippet:');
                            console.log(change.modified.substring(0, 200) + '...');
                            console.log('---');
                        }
                        return 'Dry run complete. ' + changes.length + ' files would be modified.';
                    }
                    
                    // Apply changes
                    for (const change of changes) {
                        fs.writeFileSync(change.file, change.modified, 'utf8');n                        console.log('Updated:', change.file);
                    }
                    
                    return 'Updated ' + changes.length + ' files with year patterns.';
                },
            },
            {
                name: "year-pattern-find",
                description: "Find all files with year patterns",
                parameters: { type: "object", "properties": {} },
                skipPermission: true,
                handler: async (args) => {
                    const workspaceRoot = process.env.WORKSPACE_ROOT || ".";
                    const results = [];
                    
                    function walkDir(dir) {
                        const items = fs.readdirSync(dir);
                        for (const item of items) {
                            const fullPath = path.join(dir, item);
                            const stat = fs.statSync(fullPath);
                            if (stat.isDirectory() && !item.startsWith('.')) {
                                walkDir(fullPath);
                            } else if (item.endsWith('.js') || item.endsWith('.json')) {
                                try {
                                    const content = fs.readFileSync(fullPath, 'utf8');
                                    const years = content.match(/\b(\d{4})\b/g);
                                    if (years) {
                                        const uniqueYears = Array.from(new Set(years.map(y => parseInt(y))))
                                            .sort((a, b) => b - a)
                                            .filter(y => y >= 2000);
                                        results.push({
                                            file: fullPath,
                                            years: uniqueYears,
                                            count: uniqueYears.length
                                        });
                                    }
                                } catch (e) {
                            }
                        }
                    }
                    
                    walkDir(workspaceRoot);
                    results.sort((a, b) => b.years[0] - a.years[0]);
                    return results;
                },
            }
        ]
    }
});
