#!/usr/bin/env python3
"""
Merge item_kinds1.txt and scene_props.txt from CDA (base) + DD (with dd_ prefix for unique items)
Strict block-based parsing by key prefixes (itm_, spr_)
"""

import os
import sys

def parse_item_kinds1(filepath):
    """Parse item_kinds1.txt by grouping lines between itm_ boundaries"""
    with open(filepath, 'r', encoding='latin-1') as f:
        content = f.read()
    
    content = content.replace('\r\n', '\n').replace('\r', '\n')
    lines = content.split('\n')
    
    version_line = lines[0].strip()
    header_count = int(lines[1].strip())
    
    items = []
    current_item_id = None
    current_lines = []
    
    for line in lines[2:]:
        stripped = line.strip()
        parts = stripped.split()
        if parts and parts[0].startswith('itm_'):
            if current_item_id is not None:
                items.append((current_item_id, current_lines))
            current_item_id = parts[0]
            current_lines = [line]
        else:
            if current_item_id is not None:
                current_lines.append(line)
                
    if current_item_id is not None:
        items.append((current_item_id, current_lines))
        
    return version_line, header_count, items

def parse_scene_props(filepath):
    """Parse scene_props.txt by grouping lines between spr_ boundaries"""
    with open(filepath, 'r', encoding='latin-1') as f:
        content = f.read()
    
    content = content.replace('\r\n', '\n').replace('\r', '\n')
    lines = content.split('\n')
    
    version_line = lines[0].strip()
    header_count = int(lines[1].strip())
    
    props = []
    current_prop_id = None
    current_lines = []
    
    for line in lines[2:]:
        stripped = line.strip()
        parts = stripped.split()
        if parts and parts[0].startswith('spr_'):
            if current_prop_id is not None:
                props.append((current_prop_id, current_lines))
            current_prop_id = parts[0]
            current_lines = [line]
        else:
            if current_prop_id is not None:
                current_lines.append(line)
                
    if current_prop_id is not None:
        props.append((current_prop_id, current_lines))
        
    return version_line, header_count, props

def write_item_kinds1(filepath, version_line, items):
    """Write merged item_kinds1.txt"""
    with open(filepath, 'w', encoding='latin-1') as f:
        f.write(version_line + '\n')
        f.write(str(len(items)) + '\n')
        for item_id, entry_lines in items:
            for line in entry_lines:
                f.write(line + '\n')

def write_scene_props(filepath, version_line, props):
    """Write merged scene_props.txt"""
    with open(filepath, 'w', encoding='latin-1') as f:
        f.write(version_line + '\n')
        f.write(str(len(props)) + '\n')
        for prop_id, entry_lines in props:
            for line in entry_lines:
                f.write(line + '\n')

# ===== MERGE ITEMS =====
print("=== Merging item_kinds1.txt (v3 strict boundary) ===")
cda_version, cda_count, cda_items = parse_item_kinds1("Calradia_Dark_Alleys_extracted/Calradia Dark Alleys/item_kinds1.txt")
dd_version, dd_count, dd_items = parse_item_kinds1("Death_and_Disease_1003_Mod/item_kinds1.txt")

print(f"CDA: parsed {len(cda_items)} items (header says {cda_count})")
print(f"DD: parsed {len(dd_items)} items (header says {dd_count})")

cda_by_id = {item_id: entry for item_id, entry in cda_items}

dd_only = []
common = 0
for item_id, entry in dd_items:
    if item_id in cda_by_id:
        common += 1
    else:
        dd_only.append((item_id, entry))

print(f"Common items: {common}")
print(f"DD-only items: {len(dd_only)}")

remapped_dd = []
for item_id, entry_lines in dd_only:
    new_id = 'dd_' + item_id
    new_entry = entry_lines.copy()
    first_line = new_entry[0]
    # Keep leading spaces if present
    indent = len(first_line) - len(first_line.lstrip())
    parts = first_line.strip().split()
    parts[0] = new_id
    new_entry[0] = ' ' * indent + ' '.join(parts)
    remapped_dd.append((new_id, new_entry))
    print(f"  {item_id} -> {new_id}")

merged_items = cda_items + remapped_dd
print(f"Total merged items: {len(merged_items)}")

write_item_kinds1("Merged_Mod/item_kinds1.txt", cda_version, merged_items)
print("Written Merged_Mod/item_kinds1.txt")

# ===== MERGE SCENE PROPS =====
print("\n=== Merging scene_props.txt (v3 strict boundary) ===")
cda_sp_version, cda_sp_count, cda_props = parse_scene_props("Calradia_Dark_Alleys_extracted/Calradia Dark Alleys/scene_props.txt")
dd_sp_version, dd_sp_count, dd_props = parse_scene_props("Death_and_Disease_1003_Mod/scene_props.txt")

print(f"CDA: parsed {len(cda_props)} props (header says {cda_sp_count})")
print(f"DD: parsed {len(dd_props)} props (header says {dd_sp_count})")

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

remapped_dd_props = []
for prop_id, entry_lines in dd_only_props:
    new_id = 'dd_' + prop_id
    new_entry = entry_lines.copy()
    first_line = new_entry[0]
    indent = len(first_line) - len(first_line.lstrip())
    parts = first_line.strip().split()
    parts[0] = new_id
    new_entry[0] = ' ' * indent + ' '.join(parts)
    remapped_dd_props.append((new_id, new_entry))
    print(f"  {prop_id} -> {new_id}")

merged_props = cda_props + remapped_dd_props
print(f"Total merged props: {len(merged_props)}")

write_scene_props("Merged_Mod/scene_props.txt", cda_sp_version, merged_props)
print("Written Merged_Mod/scene_props.txt")

print("\n=== DONE ===")