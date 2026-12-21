#!/usr/bin/env python3
"""
Merge item_kinds1.txt and scene_props.txt from CDA (base) + DD (with dd_ prefix for unique items)
Fixed parser for Warband item_kinds1.txt format
"""

import re
import sys

def parse_item_kinds1(filepath):
    """Parse item_kinds1.txt into list of (id, entry_lines) tuples"""
    with open(filepath, 'r') as f:
        content = f.read()
    
    # Normalize line endings
    content = content.replace('\r\n', '\n').replace('\r', '\n')
    lines = content.split('\n')
    
    # First line: version, second line: count
    version_line = lines[0].strip()
    count = int(lines[1].strip())
    
    items = []
    i = 2
    while i < len(lines):
        line = lines[i].strip()
        if not line:
            i += 1
            continue
        # Item ID is first token
        parts = line.split()
        if parts and parts[0].startswith('itm_'):
            item_id = parts[0]
            # Read the full item entry (spans multiple lines, ends with a line containing just "0")
            entry_lines = [line]
            i += 1
            while i < len(lines):
                next_line = lines[i].strip()
                entry_lines.append(next_line)
                if next_line == '0':
                    break
                i += 1
            items.append((item_id, entry_lines))
            i += 1
        else:
            i += 1
    
    return version_line, count, items

def parse_scene_props(filepath):
    """Parse scene_props.txt into list of (id, line) tuples"""
    with open(filepath, 'r') as f:
        content = f.read()
    
    content = content.replace('\r\n', '\n').replace('\r', '\n')
    lines = content.split('\n')
    
    version_line = lines[0].strip()
    count = int(lines[1].strip())
    
    props = []
    i = 2
    while i < len(lines):
        line = lines[i].strip()
        if not line:
            i += 1
            continue
        parts = line.split()
        if parts and parts[0].startswith('spr_'):
            prop_id = parts[0]
            props.append((prop_id, line))
            i += 1
        else:
            i += 1
    
    return version_line, count, props

def write_item_kinds1(filepath, version_line, items):
    """Write merged item_kinds1.txt"""
    with open(filepath, 'w') as f:
        f.write(version_line + '\n')
        f.write(str(len(items)) + '\n')
        for item_id, entry_lines in items:
            for line in entry_lines:
                f.write(line + '\n')

def write_scene_props(filepath, version_line, props):
    """Write merged scene_props.txt"""
    with open(filepath, 'w') as f:
        f.write(version_line + '\n')
        f.write(str(len(props)) + '\n')
        for prop_id, entry in props:
            f.write(entry + '\n')

# ===== MERGE ITEMS =====
print("=== Merging item_kinds1.txt ===")
cda_version, cda_count, cda_items = parse_item_kinds1("Calradia_Dark_Alleys_extracted/Calradia Dark Alleys/item_kinds1.txt")
dd_version, dd_count, dd_items = parse_item_kinds1("Death_and_Disease_1003_Mod/item_kinds1.txt")

print(f"CDA: {len(cda_items)} items (header says {cda_count})")
print(f"DD: {len(dd_items)} items (header says {dd_count})")

# Build lookup for CDA items by ID
cda_by_id = {item_id: entry for item_id, entry in cda_items}

# Find DD-only items (not in CDA)
dd_only = []
common = 0
for item_id, entry in dd_items:
    if item_id in cda_by_id:
        common += 1
    else:
        dd_only.append((item_id, entry))

print(f"Common items: {common}")
print(f"DD-only items: {len(dd_only)}")

# Remap DD-only items with dd_ prefix
remapped_dd = []
for item_id, entry_lines in dd_only:
    new_id = 'dd_' + item_id
    # Replace the ID in the first line
    new_entry = entry_lines.copy()
    first_line = new_entry[0]
    parts = first_line.split()
    parts[0] = new_id
    new_entry[0] = ' '.join(parts)
    remapped_dd.append((new_id, new_entry))
    print(f"  {item_id} -> {new_id}")

# Merge: CDA items + remapped DD-only items
merged_items = cda_items + remapped_dd
print(f"Total merged items: {len(merged_items)}")

write_item_kinds1("Merged_Mod/item_kinds1.txt", cda_version, merged_items)
print("Written Merged_Mod/item_kinds1.txt")

# ===== MERGE SCENE PROPS =====
print("\n=== Merging scene_props.txt ===")
cda_sp_version, cda_sp_count, cda_props = parse_scene_props("Calradia_Dark_Alleys_extracted/Calradia Dark Alleys/scene_props.txt")
dd_sp_version, dd_sp_count, dd_props = parse_scene_props("Death_and_Disease_1003_Mod/scene_props.txt")

print(f"CDA: {len(cda_props)} props (header says {cda_sp_count})")
print(f"DD: {len(dd_props)} props (header says {dd_sp_count})")

cda_sp_by_id = {prop_id: entry for prop_id, entry in cda_props}

dd_only_props = []
common_props = 0
for prop_id, entry in dd_props:
    if prop_id in cda_sp_by_id:
        common_props += 1
    else:
        dd_only_props.append((prop_id, entry))

print(f"Common props: {common_props}")
print(f"DD-only props: {len(dd_only_props)}")

# Remap DD-only props with dd_ prefix
remapped_dd_props = []
for prop_id, entry in dd_only_props:
    new_id = 'dd_' + prop_id
    parts = entry.split()
    parts[0] = new_id
    new_entry = ' '.join(parts)
    remapped_dd_props.append((new_id, new_entry))
    print(f"  {prop_id} -> {new_id}")

merged_props = cda_props + remapped_dd_props
print(f"Total merged props: {len(merged_props)}")

write_scene_props("Merged_Mod/scene_props.txt", cda_sp_version, merged_props)
print("Written Merged_Mod/scene_props.txt")

print("\n=== DONE ===")