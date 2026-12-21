#!/usr/bin/env python3
"""
Scan CommonRes BRFs in module.ini load order to find:
1. Which mesh is at global index 2071
2. All variation groups (base name + .N suffixes) with >4 entries
3. Which BRF files contain the problematic groups
Output to a compact file.
"""
import sys
import os
import re

sys.path.insert(0, '/home/wxm/Downloads')
from blender_warband_sco import parse_brf

COMMONRES = "/home/wxm/GOG Games/Mount Blade Warband/game/CommonRes"
MODULE_INI = "Merged_Mod/module.ini"
OUTPUT = "variation_scan_results.txt"


def parse_load_order(ini_path):
    entries = []
    with open(ini_path, 'r', encoding='utf-8', errors='replace') as f:
        for line in f:
            line = line.strip()
            if line.startswith('#') or not line:
                continue
            m = re.match(r'load_resource\s*=\s*(\S+)', line)
            if m:
                entries.append(m.group(1))
                continue
            m = re.match(r'load_mod_resource\s*=\s*(\S+)', line)
            if m:
                entries.append(('mod', m.group(1)))
                continue
            if re.match(r'^[a-zA-Z0-9_]+$', line) and '=' not in line:
                entries.append(line)
                continue
    return entries


def get_base_name(mesh_name):
    if '.' in mesh_name:
        parts = mesh_name.rsplit('.', 1)
        if parts[1].isdigit():
            return parts[0]
    return mesh_name


def main():
    load_order = parse_load_order(MODULE_INI)
    
    global_idx = 0
    mesh_records = []
    variation_groups = {}
    
    out = open(OUTPUT, 'w')
    
    for entry in load_order:
        if isinstance(entry, tuple):
            continue
        
        brf_name = entry
        brf_path = os.path.join(COMMONRES, brf_name + ".brf")
        
        if not os.path.exists(brf_path):
            found = None
            for f in os.listdir(COMMONRES):
                if f.lower() == (brf_name + ".brf").lower():
                    found = os.path.join(COMMONRES, f)
                    break
            if not found:
                out.write(f"WARNING: BRF not found: {brf_name}.brf\n")
                continue
            brf_path = found
        
        try:
            meshes, mesh_mats, materials = parse_brf(brf_path)
        except Exception as e:
            out.write(f"ERROR parsing {brf_name}.brf: {e}\n")
            continue
        
        for mesh_name, mat_name in mesh_mats.items():
            base = get_base_name(mesh_name)
            record = (global_idx, brf_name, mesh_name, mat_name, base)
            mesh_records.append(record)
            
            if base not in variation_groups:
                variation_groups[base] = []
            variation_groups[base].append(record)
            
            global_idx += 1
        
        out.write(f"{brf_name}.brf: {len(mesh_mats)} meshes (total: {global_idx})\n")
    
    out.write(f"\nTotal meshes loaded: {global_idx}\n")
    
    # Find mesh at index 2071
    out.write(f"\n=== Mesh at global index 2071 ===\n")
    for rec in mesh_records:
        if rec[0] == 2071:
            idx, brf, name, mat, base = rec
            out.write(f"  Index: {idx}\n")
            out.write(f"  BRF: {brf}.brf\n")
            out.write(f"  Mesh name: {name}\n")
            out.write(f"  Material: {mat}\n")
            out.write(f"  Base name: {base}\n")
            group = variation_groups.get(base, [])
            out.write(f"  Variation group '{base}' has {len(group)} entries:\n")
            for g in group:
                out.write(f"    [{g[0]}] {g[1]}.brf: {g[2]} (mat: {g[3]})\n")
            break
    else:
        out.write(f"  Index 2071 not found! Total meshes: {global_idx}\n")
        for rec in mesh_records:
            if 2068 <= rec[0] <= 2075:
                out.write(f"  [{rec[0]}] {rec[1]}.brf: {rec[2]} (base: {rec[4]})\n")
    
    # Find ALL variation groups with >4 entries
    out.write(f"\n=== ALL variation groups with >4 entries ===\n")
    problem_count = 0
    for base, group in sorted(variation_groups.items(), key=lambda x: -len(x[1])):
        if len(group) > 4:
            problem_count += 1
            brfs = set(g[1] for g in group)
            mats = set(g[3] for g in group)
            out.write(f"\n  '{base}': {len(group)} variations (BRFs: {brfs})\n")
            for g in group:
                out.write(f"    [{g[0]}] {g[1]}.brf: {g[2]} (mat: {g[3]})\n")
    
    out.write(f"\nTotal problematic variation groups: {problem_count}\n")
    
    # Summary of which BRFs need fixing
    out.write(f"\n=== BRFs containing >4 variation groups (summary) ===\n")
    problem_brfs = {}
    for base, group in variation_groups.items():
        if len(group) > 4:
            for g in group:
                if g[1] not in problem_brfs:
                    problem_brfs[g[1]] = []
                problem_brfs[g[1]].append((base, len(group)))
    
    for brf, groups in sorted(problem_brfs.items()):
        unique_groups = set(groups)
        out.write(f"  {brf}.brf: {len(unique_groups)} problematic groups\n")
        for base, count in sorted(unique_groups):
            out.write(f"    {base}: {count} variations\n")
    
    out.close()
    print(f"Results written to {OUTPUT}")
    print(f"Total meshes: {global_idx}")
    print(f"Total problematic groups: {problem_count}")
    print(f"Total problematic BRFs: {len(problem_brfs)}")


if __name__ == '__main__':
    main()
