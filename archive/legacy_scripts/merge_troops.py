#!/usr/bin/env python3
"""
Merge troops.txt from CDA (base) + DD (with dd_ prefix for unique troops)
"""

import os
import sys

def parse_troops(filepath):
    """Parse troops.txt by grouping lines between trp_ boundaries"""
    with open(filepath, 'r', encoding='latin-1') as f:
        content = f.read()
    
    content = content.replace('\r\n', '\n').replace('\r', '\n')
    lines = content.split('\n')
    
    version_line = lines[0].strip()
    header_count = int(lines[1].strip())
    
    troops = []
    current_troop_id = None
    current_lines = []
    
    for line in lines[2:]:
        stripped = line.strip()
        parts = stripped.split()
        if parts and parts[0].startswith('trp_'):
            if current_troop_id is not None:
                troops.append((current_troop_id, current_lines))
            current_troop_id = parts[0]
            current_lines = [line]
        else:
            if current_troop_id is not None:
                current_lines.append(line)
                
    if current_troop_id is not None:
        troops.append((current_troop_id, current_lines))
        
    return version_line, header_count, troops

def write_troops(filepath, version_line, troops):
    """Write merged troops.txt"""
    with open(filepath, 'w', encoding='latin-1') as f:
        f.write(version_line + '\n')
        f.write(str(len(troops)) + '\n')
        for troop_id, entry_lines in troops:
            for line in entry_lines:
                f.write(line + '\n')

# ===== MERGE TROOPS =====
print("=== Merging troops.txt ===")
cda_version, cda_count, cda_troops = parse_troops("Calradia_Dark_Alleys_extracted/Calradia Dark Alleys/troops.txt")
dd_version, dd_count, dd_troops = parse_troops("Death_and_Disease_1003_Mod/troops.txt")

print(f"CDA: parsed {len(cda_troops)} troops (header says {cda_count})")
print(f"DD: parsed {len(dd_troops)} troops (header says {dd_count})")

cda_by_id = {troop_id: entry for troop_id, entry in cda_troops}

dd_only = []
common = 0
for troop_id, entry in dd_troops:
    if troop_id in cda_by_id:
        common += 1
    else:
        dd_only.append((troop_id, entry))

print(f"Common troops: {common}")
print(f"DD-only troops: {len(dd_only)}")

# Remap DD-only troops with dd_ prefix
remapped_dd = []
for troop_id, entry_lines in dd_only:
    new_id = 'dd_' + troop_id
    new_entry = entry_lines.copy()
    first_line = new_entry[0]
    indent = len(first_line) - len(first_line.lstrip())
    parts = first_line.strip().split()
    parts[0] = new_id
    new_entry[0] = ' ' * indent + ' '.join(parts)
    remapped_dd.append((new_id, new_entry))
    print(f"  {troop_id} -> {new_id}")

merged_troops = cda_troops + remapped_dd
print(f"Total merged troops: {len(merged_troops)}")

write_troops("Merged_Mod/troops.txt", cda_version, merged_troops)
print("Written Merged_Mod/troops.txt")

print("\n=== DONE ===")